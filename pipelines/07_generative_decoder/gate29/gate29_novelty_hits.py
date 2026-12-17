#!/usr/bin/env python3
"""Gate 29, step 8 (ALPS CPU): novelty of the verified hits of decoder A, by the similarity defined in gate 28 (5-gram shingles of normalised tokens, 128 MinHash values, same seed): for every distinct hit, the similarity to the nearest passing program of the training side (LSH, as in gate 28) and
to the nearest passing program of the table of the same problem (held-out problems: the held-out passing programs; training-side problems: the training passing programs of the problem).
    python3 gate29_novelty_hits.py VERDICTS_GLOB OUT_JSON"""
import collections, glob, json, multiprocessing as mp, re, sys, keyword
import numpy as np
C = "/path/to/codetlm_root"; pat, out = sys.argv[1:3]
split = json.load(open(C + "/gate6/out_v2/split_v2.json")); role = {u: s["role"] for u, s in split.items()}
KW = {k: i + 10 for i, k in enumerate(keyword.kwlist)}; OPS = {}
TOK = re.compile(r"'(?:[^'\\\n]|\\.)*'|\"(?:[^\"\\\n]|\\.)*\"|[A-Za-z_]\w*|\d+(?:\.\d+)?|\S")
rng = np.random.default_rng(12345); NH = 128; A = (rng.integers(1, 2**31, NH, dtype=np.uint64) * 2 + 1); B = rng.integers(0, 2**31, NH, dtype=np.uint64)
def shingles(code):
    ids = []
    for t in TOK.findall(code):
        c = t[0]
        if c in "'\"": ids.append(3)
        elif c.isdigit(): ids.append(2)
        elif c.isalpha() or c == "_": ids.append(KW.get(t, 1))
        else: ids.append(1000 + ord(c))
    if len(ids) < 5: return None
    a = np.array(ids, dtype=np.uint64); P = np.uint64(1000003); h = np.zeros(len(a) - 4, dtype=np.uint64)
    for j in range(5): h = h * P + a[j:len(a) - 4 + j]
    return np.unique((h ^ (h >> np.uint64(32))) & np.uint64(0xFFFFFFFF))
def minhash(sh): return ((A[:, None] * sh[None, :] + B[:, None]) & np.uint64(0xFFFFFFFF)).min(1).astype(np.uint32)
passing = set()
for fn in sorted(glob.glob(C + "/gate2/verdicts/verdicts_*.jsonl")):
    for line in open(fn):
        r = json.loads(line)
        if set(r["v"]) == {"p"} and role.get(r["uid"]) in ("train", "heldout"): passing.add((r["uid"], r["lineage"], r["draw"]))
def work(fn):
    keys, sigs = [], []
    for line in open(fn):
        if '"code"' not in line: continue
        r = json.loads(line); k = (r["uid"], r["lineage"], r["draw"])
        if k in passing:
            sh = shingles(r["code"])
            if sh is not None: keys.append(k); sigs.append(minhash(sh))
    return keys, np.array(sigs, np.uint32) if sigs else np.zeros((0, NH), np.uint32)
if __name__ == "__main__":
    keys = []; sigs = []
    with mp.Pool(64) as p:
        for k, s in p.imap_unordered(work, sorted(glob.glob(C + "/gate2/queue/out/*.jsonl"))): keys += k; sigs.append(s)
    S = np.concatenate(sigs); uid = np.array([k[0] for k in keys]); isheld = np.array([role[u] == "heldout" for u in uid]); print("table passing programs", len(S), flush=True)
    byp = collections.defaultdict(list)
    for i, u in enumerate(uid): byp[u].append(i)
    BANDS, R = 32, 4; buckets = [collections.defaultdict(list) for _ in range(BANDS)]
    for i in np.nonzero(~isheld)[0]:
        for b in range(BANDS): buckets[b][S[i, b * R:(b + 1) * R].tobytes()].append(i)
    def near_train(sig):
        cand = set()
        for b in range(BANDS):
            for j in buckets[b].get(sig[b * R:(b + 1) * R].tobytes(), ()): cand.add(j)
        return float((S[np.fromiter(cand, int)] == sig).mean(1).max()) if cand else 0.0
    res = []
    for fn in sorted(glob.glob(pat)):
        for line in open(fn):
            v = json.loads(line)
            for h in v["hits"]:
                sh = shingles(h)
                if sh is None: continue
                sig = minhash(sh); same = byp.get(v["uid"], []); ss = float((S[same] == sig).mean(1).max()) if same else None
                res.append({"uid": v["uid"], "pop": v["pop"], "seed": v["seed"], "sim_train": near_train(sig), "sim_same_problem": ss})
    json.dump(res, open(out, "w")); print("hits", len(res), flush=True)
