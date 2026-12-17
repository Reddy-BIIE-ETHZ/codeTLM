#!/usr/bin/env python3
"""Gate 29, step 2 (ALPS GPU): per-token features of the statements for the cross-attention of decoder A: Qwen2.5-Coder-7B (frozen, bf16), hidden state of layer 18 (hidden_states[18], as in the Lock features), at most 1,024 tokens, the first token dropped
(its state is a large outlier). Writes OUT/feats_SSS.npy (float16, all tokens of the shard) and OUT/index_SSS.json (uid -> [offset, length]).
    python3 gate29_featurize.py STATEMENTS_DIR OUT_DIR SHARD"""
import json, os, sys, time
import numpy as np, torch
from transformers import AutoModel, AutoTokenizer
sd, out, shard = sys.argv[1], sys.argv[2], int(sys.argv[3]); os.makedirs(out, exist_ok=True); MODEL, MAXTOK, LAYER, TOKBUDGET = "Qwen/Qwen2.5-Coder-7B", 1024, 18, 24000
recs = [json.loads(l) for l in open("%s/statements_%d.jsonl" % (sd, shard))]; tok = AutoTokenizer.from_pretrained(MODEL)
enc = [tok(r["statement"], truncation=True, max_length=MAXTOK)["input_ids"] for r in recs]; enc = [e if len(e) > 1 else e + e for e in enc]
lens = [len(e) - 1 for e in enc]; offs = np.cumsum([0] + lens); total = int(offs[-1]); print("shard", shard, "statements", len(recs), "tokens", total, flush=True)
model = AutoModel.from_pretrained(MODEL, dtype=torch.bfloat16, attn_implementation="sdpa").to("cuda").eval()
F = np.lib.format.open_memmap("%s/feats_%03d.npy" % (out, shard), mode="w+", dtype=np.float16, shape=(total, model.config.hidden_size))
order = sorted(range(len(recs)), key=lambda i: len(enc[i])); batches, cur, curmax = [], [], 0
for i in order:
    L = max(curmax, len(enc[i]))
    if cur and L * (len(cur) + 1) > TOKBUDGET: batches.append(cur); cur, curmax = [], 0; L = len(enc[i])
    cur.append(i); curmax = L
if cur: batches.append(cur)
t0 = time.time()
with torch.no_grad():
    for b, idx in enumerate(batches):
        L = max(len(enc[i]) for i in idx); ids = torch.full((len(idx), L), tok.pad_token_id or 0, dtype=torch.long); mask = torch.zeros((len(idx), L), dtype=torch.long)
        for r, i in enumerate(idx): ids[r, :len(enc[i])] = torch.tensor(enc[i]); mask[r, :len(enc[i])] = 1
        h = model(input_ids=ids.cuda(), attention_mask=mask.cuda(), output_hidden_states=True).hidden_states[LAYER].float().cpu().numpy().astype(np.float16)
        for r, i in enumerate(idx): F[offs[i]:offs[i + 1]] = h[r, 1:len(enc[i])]
        if b % 50 == 0: print("batch", b, "of", len(batches), "%.0f s" % (time.time() - t0), flush=True)
F.flush(); assert np.isfinite(np.asarray(F[::97]).astype(np.float32)).all()
json.dump({r["uid"]: [int(offs[i]), int(lens[i])] for i, r in enumerate(recs)}, open("%s/index_%03d.json" % (out, shard), "w")); print("finished %.0f s" % (time.time() - t0))
