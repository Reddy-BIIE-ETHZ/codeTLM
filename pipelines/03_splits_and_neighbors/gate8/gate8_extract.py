#!/usr/bin/env python3
"""Gate 8, frozen features of problems and programs.

One process per GPU. The records are the statements of the problems (kind "problems") or the generated programs (kind "programs"); a record belongs to shard blake2b(key) % NSHARDS and this process takes one shard.
Qwen2.5-Coder-7B (frozen, bf16), at most 1,024 tokens, no prompt. For each record the hidden states of layers LAYERS (the index of transformers' hidden_states, as in gate 6 where layer 14 is hidden_states[14]) are pooled two ways:
mean over the tokens without the first token (the first token takes a large share of the attention), and the state of the last token. Output per shard: feats_SSS.npy, float16, shape (n, 2, len(LAYERS), 3584) with axis 1 = (mean, last),
keys_SSS.json (key of each row) and ntok_SSS.json (token count of each row).
    python3 gate8_extract.py KIND INPUT OUT_DIR SHARD NSHARDS [LIMIT]
Environment: LAYERS (default "10,14,18,22"), TOKBUDGET (default 24000 tokens per batch).
"""
import glob, hashlib, json, os, sys, time
import numpy as np
import torch

kind, inp, out, shard, nshards = sys.argv[1:6]
shard, nshards = int(shard), int(nshards)
limit = int(sys.argv[6]) if len(sys.argv) > 6 else None
LAYERS = [int(x) for x in os.environ.get("LAYERS", "10,14,18,22").split(",")]
TOKBUDGET = int(os.environ.get("TOKBUDGET", "24000"))
MODEL, MAXTOK = "Qwen/Qwen2.5-Coder-7B", 1024
os.makedirs(out, exist_ok=True)
H = lambda s: int(hashlib.blake2b(s.encode(), digest_size=4).hexdigest(), 16)

keys, texts = [], []
if kind == "problems":
    for line in open(inp):
        r = json.loads(line)
        if H(r["uid"]) % nshards == shard:
            keys.append(r["uid"]); texts.append(r["statement"])
else:
    for fn in sorted(glob.glob(inp + "/*.jsonl")):
        for line in open(fn):
            r = json.loads(line); k = "%s|%s|%d" % (r["uid"], r["lineage"], r["draw"])
            if H(k) % nshards == shard:
                keys.append(k); texts.append(r["code"])
if limit: keys, texts = keys[:limit], texts[:limit]
print("shard", shard, "of", nshards, "records", len(keys), flush=True)

from transformers import AutoModel, AutoTokenizer
tok = AutoTokenizer.from_pretrained(MODEL)
model = AutoModel.from_pretrained(MODEL, dtype=torch.bfloat16, attn_implementation="sdpa").to("cuda").eval()
enc = [tok(t, truncation=True, max_length=MAXTOK)["input_ids"] or [tok.pad_token_id or 0, tok.pad_token_id or 0] for t in texts]
order = sorted(range(len(keys)), key=lambda i: len(enc[i]))
F = np.zeros((len(keys), 2, len(LAYERS), model.config.hidden_size), dtype=np.float16)
ntok = [len(e) for e in enc]
batches, cur, curmax = [], [], 0
for i in order:
    L = max(curmax, len(enc[i]))
    if cur and L * (len(cur) + 1) > TOKBUDGET:
        batches.append(cur); cur, curmax = [], 0; L = len(enc[i])
    cur.append(i); curmax = L
if cur: batches.append(cur)
t0 = time.time(); done = 0
with torch.no_grad():
    for b, idx in enumerate(batches):
        L = max(len(enc[i]) for i in idx)
        ids = torch.full((len(idx), L), tok.pad_token_id or 0, dtype=torch.long); mask = torch.zeros((len(idx), L), dtype=torch.long)
        for r, i in enumerate(idx):
            ids[r, :len(enc[i])] = torch.tensor(enc[i]); mask[r, :len(enc[i])] = 1
        ids, mask = ids.cuda(), mask.cuda()
        hs = model(input_ids=ids, attention_mask=mask, output_hidden_states=True).hidden_states
        m = mask.float(); m[:, 0] = 0
        last = mask.sum(1) - 1
        for li, l in enumerate(LAYERS):
            h = hs[l].float()
            mean = (h * m.unsqueeze(-1)).sum(1) / m.sum(1, keepdim=True).clamp(min=1)
            lastv = h[torch.arange(len(idx), device="cuda"), last]
            F[idx, 0, li] = mean.cpu().numpy().astype(np.float16); F[idx, 1, li] = lastv.cpu().numpy().astype(np.float16)
        done += len(idx)
        if b % 50 == 0: print("batch", b, "of", len(batches), "records", done, "%.0f s" % (time.time() - t0), flush=True)
assert np.isfinite(F.astype(np.float32)).all(), "non-finite features"
np.save("%s/feats_%03d.npy" % (out, shard), F)
json.dump(keys, open("%s/keys_%03d.json" % (out, shard), "w")); json.dump(ntok, open("%s/ntok_%03d.json" % (out, shard), "w"))
print("finished", len(keys), "records,", sum(ntok), "tokens in %.0f s" % (time.time() - t0), flush=True)
