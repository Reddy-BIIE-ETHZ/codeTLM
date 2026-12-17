#!/usr/bin/env python3
"""Gate 6, independent view of leakage. The split is built on the TLM's own encoder and a lexical Jaccard. This script measures leakage of the locked split again with an encoder that is not part of the model,
BAAI/bge-base-en-v1.5 (CLS pooling, normalised, at most 512 tokens), as the sequence identity of the molecular case is independent of the protein language model.
Reports, for every held-out problem, the largest cosine to any training problem, the fraction at or above each threshold, and the rank correlation between this largest cosine and the one of the TLM encoder.
    python3 gate6b_independent_leakage.py PROBLEMS_GATE1_ALL.jsonl GATE6_OUT_DIR
"""
import json, sys
import numpy as np
import torch
problems_path, g6 = sys.argv[1:3]
MODEL = "BAAI/bge-base-en-v1.5"
THR = [0.95, 0.90, 0.85, 0.80, 0.75, 0.70]
uids = json.load(open(g6 + "/uids.json")); split = json.load(open(g6 + "/split.json"))
st = {}
for line in open(problems_path):
    r = json.loads(line); st[r["uid"]] = r["statement"]
from transformers import AutoModel, AutoTokenizer
tok = AutoTokenizer.from_pretrained(MODEL); model = AutoModel.from_pretrained(MODEL, dtype=torch.float16).to("cuda").eval()
texts = [st[u] for u in uids]; E = []
with torch.no_grad():
    for b in range(0, len(texts), 64):
        x = tok(texts[b:b + 64], truncation=True, max_length=512, padding=True, return_tensors="pt").to("cuda")
        h = model(**x).last_hidden_state[:, 0].float(); E.append(torch.nn.functional.normalize(h, dim=1))
E = torch.cat(E)
held = torch.tensor([split[u]["role"] == "heldout" for u in uids]).cuda()
C = E @ E.T
mx = C[held][:, ~held].max(1).values.cpu().numpy()
# TLM-encoder largest cosine, for the rank correlation
Q = torch.tensor(np.load(g6 + "/embeddings_standardised_fp16.npy")).float().cuda()
mq = (Q[held] @ Q[~held].T).max(1).values.cpu().numpy()
rk = lambda x: np.argsort(np.argsort(x)).astype(np.float64)
rho = float(np.corrcoef(rk(mx), rk(mq))[0, 1])
# calibration: where do random pairs and linked pairs sit in this encoder's cosine scale?
import random
CQ = Q @ Q.T
tau = json.load(open(g6 + "/lock.json"))["tau"]
li = torch.nonzero(torch.triu(CQ >= tau, 1))
linked = C[li[:, 0], li[:, 1]].cpu().numpy()
g = torch.Generator(device="cuda").manual_seed(0); n = len(uids)
a = torch.randint(0, n, (2000000,), generator=g, device="cuda"); b = torch.randint(0, n, (2000000,), generator=g, device="cuda"); keep = a != b
rnd = C[a[keep], b[keep]].cpu().numpy()
pr = lambda arr, qs: {q: float(np.percentile(arr, q)) for q in qs}
rp = pr(rnd, [50, 90, 99, 99.9]); lp = pr(linked, [5, 10, 25, 50])
cal_thr = [("random pairs, 99th percentile", rp[99]), ("random pairs, 99.9th percentile", rp[99.9]), ("linked pairs, 5th percentile", lp[5]), ("linked pairs, 10th percentile", lp[10]), ("linked pairs, 25th percentile", lp[25]), ("linked pairs, median", lp[50])]
w = ["# Gate 6: leakage of the locked split with an independent encoder\n",
     "Encoder: %s. Held-out problems: %d; training problems: %d. Split file hash is in `split_sha256.txt` of gate 6.\n" % (MODEL, int(held.sum()), int((~held).sum())),
     "| statement cosine (independent encoder) | fraction of held-out problems at or above |\n|---|---|"]
for t in THR: w.append("| %.2f | %.4f |" % (t, float((mx >= t).mean())))
w.append("\n## Calibration of the scale\n\nCosines of this encoder, over random pairs of problems: median %.3f, 90th percentile %.3f, 99th %.3f, 99.9th %.3f (%d pairs). Over the %d pairs linked by the TLM encoder at tau %.2f: 5th percentile %.3f, 10th %.3f, 25th %.3f, median %.3f.\n" % (rp[50], rp[90], rp[99], rp[99.9], int(keep.sum()), len(linked), tau, lp[5], lp[10], lp[25], lp[50]))
w.append("| threshold in this encoder | cosine | fraction of held-out problems at or above |\n|---|---|---|")
for name, t in cal_thr: w.append("| %s | %.3f | %.4f |" % (name, t, float((mx >= t).mean())))
w.append("\nSpearman correlation between the largest cosine to training in this encoder and in the TLM encoder, over held-out problems: %.3f." % rho)
ok = [t for t in THR if (mx >= t).mean() < 0.10]
w.append("Thresholds with leakage below 10%%: %s." % (", ".join("%.2f" % t for t in ok) if ok else "none"))
open(g6 + "/report_independent_encoder.md", "w").write("\n".join(w) + "\n"); print("\n".join(w))
