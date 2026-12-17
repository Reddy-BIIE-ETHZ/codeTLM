#!/usr/bin/env python3
"""Gate 12 of package P3, step 2: the one-body references. For every candidate, from Qwen2.5-Coder-7B (frozen, bf16, no chat template):
  cond  = sum of the log-probabilities of the program tokens given the statement and a newline (statement at most 1,024 tokens, program at most 1,024 tokens)
  unc   = sum of the log-probabilities of the program tokens given only the end-of-text token
  n     = number of program tokens.
The likelihood ratio is cond - unc. One process per GPU, shard = blake2b(key) % NSHARDS.
    python3 gate12_score.py CAND_DIR OUT_DIR SHARD NSHARDS [LIMIT]
"""
import glob, hashlib, json, os, sys, time
import numpy as np, torch
cdir, out, shard, nshards = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); limit = int(sys.argv[5]) if len(sys.argv) > 5 else None
MODEL, MAXS, MAXP, TOKBUDGET = "Qwen/Qwen2.5-Coder-7B", 1024, 1024, int(os.environ.get("TOKBUDGET", "20000"))
os.makedirs(out, exist_ok=True)
H = lambda s: int(hashlib.blake2b(s.encode(), digest_size=4).hexdigest(), 16)
stm = json.load(open(cdir + "/statements.json")); items = []
for fn in sorted(glob.glob(cdir + "/cand_*.jsonl")):
    for line in open(fn):
        r = json.loads(line)
        if H(r["key"]) % nshards == shard: items.append(r)
if limit: items = items[:limit]
print("shard", shard, "items", len(items), flush=True)
from transformers import AutoModelForCausalLM, AutoTokenizer
tok = AutoTokenizer.from_pretrained(MODEL)
model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.bfloat16, attn_implementation="sdpa").to("cuda").eval()
eot = tok.convert_tokens_to_ids("<|endoftext|>"); nl = tok("\n")["input_ids"]
sids = {u: tok(s, truncation=True, max_length=MAXS)["input_ids"] for u, s in stm.items()}
enc = []
for r in items:
    pid_ = tok(r["code"], truncation=True, max_length=MAXP)["input_ids"] or [eot]
    enc.append((sids[r["uid"]] + nl, pid_))
res = {}; t0 = time.time()
def run(batch_items, kind):
    """kind 'cond': prefix = statement + newline; 'unc': prefix = [eot]. Returns the sum of log-probabilities of the program tokens per item."""
    seqs = [((pre if kind == "cond" else [eot]), prog) for pre, prog in batch_items]
    L = max(len(a) + len(b) for a, b in seqs)
    ids = torch.zeros((len(seqs), L), dtype=torch.long); mask = torch.zeros((len(seqs), L), dtype=torch.long)
    for i, (a, b) in enumerate(seqs):
        t = a + b; ids[i, :len(t)] = torch.tensor(t); mask[i, :len(t)] = 1
    ids, mask = ids.cuda(), mask.cuda()
    with torch.no_grad():
        h = model.model(input_ids=ids, attention_mask=mask).last_hidden_state
        sums = []
        for i, (a, b) in enumerate(seqs):
            hh = h[i, len(a) - 1:len(a) + len(b) - 1]; tgt = ids[i, len(a):len(a) + len(b)]; tot = 0.0
            for s in range(0, len(b), 512):
                lg = model.lm_head(hh[s:s + 512]).float(); lp = lg.gather(1, tgt[s:s + 512].unsqueeze(1)).squeeze(1) - torch.logsumexp(lg, 1); tot += float(lp.sum())
            sums.append(tot)
    return sums
for kind in (("cond",) if os.environ.get("SKIP_UNC") == "1" else ("cond", "unc")):      # SKIP_UNC=1 (gate 12b): the likelihood of the program alone is the one of gate 12
    order = sorted(range(len(items)), key=lambda i: len(enc[i][0]) + len(enc[i][1]) if kind == "cond" else len(enc[i][1]))
    cur, curmax, done = [], 0, 0
    def flush():
        global cur, curmax, done
        if not cur: return
        s = run([enc[i] for i in cur], kind)
        for i, v in zip(cur, s): res.setdefault(items[i]["key"], {})[kind] = v
        done += len(cur); cur, curmax = [], 0
        if done % 2000 < 16: print(kind, "done", done, "of", len(items), "%.0f s" % (time.time() - t0), flush=True)
    for i in order:
        n = (len(enc[i][0]) if kind == "cond" else 1) + len(enc[i][1])
        if cur and max(curmax, n) * (len(cur) + 1) > TOKBUDGET: flush()
        cur.append(i); curmax = max(curmax, n)
    flush()
with open("%s/scores_%03d.jsonl" % (out, shard), "w") as f:
    for r, (a, b) in zip(items, enc): f.write(json.dumps({"key": r["key"], "kind": r["kind"], "cond": res[r["key"]]["cond"], "unc": res[r["key"]].get("unc"), "n": len(b)}) + "\n")
print("finished", len(items), "items in %.0f s" % (time.time() - t0), flush=True)
