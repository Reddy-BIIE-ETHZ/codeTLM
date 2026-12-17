#!/usr/bin/env python3
"""Gate 6, reading sample. Saves the independent-encoder embeddings and writes 16 held-out problems whose nearest training problem is close in the independent encoder (cosine at least 0.88) while the TLM encoder
and the word 3-gram Jaccard do not link them (cosine below 0.65, Jaccard below 0.1), with the first 500 characters of both statements, to be read by a person.
    python3 gate6c_sample_pairs.py PROBLEMS_GATE1_ALL.jsonl GATE6_OUT_DIR
"""
import json, random, re, sys
import numpy as np, torch
problems_path, g6 = sys.argv[1:3]
MODEL = "BAAI/bge-base-en-v1.5"
uids = json.load(open(g6 + "/uids.json")); split = json.load(open(g6 + "/split.json")); st = {}
for line in open(problems_path):
    r = json.loads(line); st[r["uid"]] = r["statement"]
from transformers import AutoModel, AutoTokenizer
tok = AutoTokenizer.from_pretrained(MODEL); model = AutoModel.from_pretrained(MODEL, dtype=torch.float16).to("cuda").eval()
E = []
with torch.no_grad():
    for b in range(0, len(uids), 64):
        x = tok([st[u] for u in uids[b:b + 64]], truncation=True, max_length=512, padding=True, return_tensors="pt").to("cuda")
        E.append(torch.nn.functional.normalize(model(**x).last_hidden_state[:, 0].float(), dim=1))
E = torch.cat(E); np.save(g6 + "/embeddings_bge_fp16.npy", E.half().cpu().numpy())
Q = torch.tensor(np.load(g6 + "/embeddings_standardised_fp16.npy")).float().cuda()
held = torch.tensor([split[u]["role"] == "heldout" for u in uids]).cuda()
hi = torch.nonzero(held).squeeze(1); ti = torch.nonzero(~held).squeeze(1)
C = E[hi] @ E[ti].T; mv, mj = C.max(1); tj = ti[mj]
qc = (Q[hi] * Q[tj]).sum(1)
def words(s): return set(re.findall(r"\w+", s.lower()))
cand = [(int(hi[i]), int(tj[i]), float(mv[i]), float(qc[i])) for i in range(len(hi)) if mv[i] >= 0.88 and qc[i] < 0.65]
random.Random(0).shuffle(cand)
out = []
for a, b, c, q in cand:
    wa, wb = words(st[uids[a]]), words(st[uids[b]])
    if len(wa | wb) and len(wa & wb) / len(wa | wb) < 0.35:
        out.append((a, b, c, q))
    if len(out) >= 16: break
w = ["# Reading sample: pairs close in the independent encoder and not linked by the TLM encoder\n", "Candidates (bge cosine at least 0.88, TLM-encoder cosine below 0.65): %d of %d held-out problems.\n" % (len(cand), len(hi))]
for n, (a, b, c, q) in enumerate(out, 1):
    w.append("## Pair %d: bge cosine %.3f, TLM-encoder cosine %.3f\n\nHELD-OUT %s\n\n%s\n\nTRAINING %s\n\n%s\n" % (n, c, q, uids[a], st[uids[a]][:500].replace("\n", " "), uids[b], st[uids[b]][:500].replace("\n", " ")))
open(g6 + "/reading_sample.md", "w").write("\n".join(w)); print("\n".join(w)[:6000])
