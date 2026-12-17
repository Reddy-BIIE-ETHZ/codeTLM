#!/usr/bin/env python3
"""Gate 17 of package P4: frozen features of another size of the encoder (Qwen2.5-Coder-1.5B or 32B), as gate 8 for the 7B, at one layer and with mean pooling only.
Same recipe as gate8_extract.py: at most 1,024 tokens, no prompt, bf16, the hidden states of the layer (index of transformers' hidden_states) mean-pooled over the tokens without the first token. Differences: one layer and one pooling are stored
(shape (n, 1, 1, hidden)), the programs are limited to those of KEYS (the programs of problems that have a passing program), and with TRUNC=1 only the first LAYER+1 layers are run (the hidden state of index LAYER is the output of the
LAYER-th layer, before the final norm, as in the full model; the model with fewer layers is only a faster way to the same state, checked against the 7B features of gate 8 in the smoke run).
    python3 gate17_extract.py KIND INPUT OUT_DIR SHARD NSHARDS [LIMIT]
Environment: MODEL (Hugging Face id), LAYER, TOKBUDGET (default 24000), TRUNC (default 1), KEYS (json list of program keys to keep)."""
import glob, hashlib, json, os, sys, time
import numpy as np, torch
kind, inp, out, shard, nshards = sys.argv[1:6]; shard, nshards = int(shard), int(nshards); limit = int(sys.argv[6]) if len(sys.argv) > 6 else None
MODEL = os.environ.get("MODEL", "Qwen/Qwen2.5-Coder-32B"); LAYER = int(os.environ["LAYER"]); TOKBUDGET = int(os.environ.get("TOKBUDGET", "24000")); TRUNC = os.environ.get("TRUNC", "1") == "1"; MAXTOK = 1024
KEEP = set(json.load(open(os.environ["KEYS"]))) if os.environ.get("KEYS") and kind == "programs" else None
os.makedirs(out, exist_ok=True)
H = lambda s: int(hashlib.blake2b(s.encode(), digest_size=4).hexdigest(), 16)
keys, texts = [], []
if kind == "problems":
    for line in open(inp):
        r = json.loads(line)
        if H(r["uid"]) % nshards == shard: keys.append(r["uid"]); texts.append(r["statement"])
else:
    for fn in sorted(glob.glob(inp + "/*.jsonl")):
        for line in open(fn):
            r = json.loads(line); k = "%s|%s|%d" % (r["uid"], r["lineage"], r["draw"])
            if H(k) % nshards == shard and (KEEP is None or k in KEEP): keys.append(k); texts.append(r["code"])
if limit: keys, texts = keys[:limit], texts[:limit]
print("shard", shard, "of", nshards, "records", len(keys), "model", MODEL, "layer", LAYER, flush=True)
from transformers import AutoModel, AutoTokenizer
tok = AutoTokenizer.from_pretrained(MODEL)
model = AutoModel.from_pretrained(MODEL, dtype=torch.bfloat16, attn_implementation="sdpa")
if TRUNC: model.layers = model.layers[:LAYER + 1]       # indices 0..LAYER of hidden_states are before the final norm; the last entry (index LAYER + 1, after the norm) is not used
model = model.to("cuda").eval()
enc = [tok(t, truncation=True, max_length=MAXTOK)["input_ids"] or [tok.pad_token_id or 0, tok.pad_token_id or 0] for t in texts]
order = sorted(range(len(keys)), key=lambda i: len(enc[i]))
F = np.zeros((len(keys), 1, 1, model.config.hidden_size), dtype=np.float16); ntok = [len(e) for e in enc]
batches, cur, curmax = [], [], 0
for i in order:
    L = max(curmax, len(enc[i]))
    if cur and L * (len(cur) + 1) > TOKBUDGET: batches.append(cur); cur, curmax = [], 0; L = len(enc[i])
    cur.append(i); curmax = L
if cur: batches.append(cur)
t0 = time.time(); done = 0
with torch.no_grad():
    for b, idx in enumerate(batches):
        L = max(len(enc[i]) for i in idx)
        ids = torch.full((len(idx), L), tok.pad_token_id or 0, dtype=torch.long); mask = torch.zeros((len(idx), L), dtype=torch.long)
        for r, i in enumerate(idx): ids[r, :len(enc[i])] = torch.tensor(enc[i]); mask[r, :len(enc[i])] = 1
        ids, mask = ids.cuda(), mask.cuda()
        hs = model(input_ids=ids, attention_mask=mask, output_hidden_states=True).hidden_states
        m = mask.float(); m[:, 0] = 0; h = hs[LAYER].float()
        F[idx, 0, 0] = ((h * m.unsqueeze(-1)).sum(1) / m.sum(1, keepdim=True).clamp(min=1)).cpu().numpy().astype(np.float16)
        done += len(idx)
        if b % 50 == 0: print("batch", b, "of", len(batches), "records", done, "%.0f s" % (time.time() - t0), flush=True)
assert np.isfinite(F.astype(np.float32)).all(), "non-finite features"
np.save("%s/feats_%03d.npy" % (out, shard), F); json.dump(keys, open("%s/keys_%03d.json" % (out, shard), "w")); json.dump(ntok, open("%s/ntok_%03d.json" % (out, shard), "w"))
print("finished", len(keys), "records,", sum(ntok), "tokens in %.0f s" % (time.time() - t0), flush=True)
