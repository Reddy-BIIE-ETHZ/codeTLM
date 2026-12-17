#!/usr/bin/env python3
"""Gate 28 of package P7, step 1 (ALPS CPU): what the data looks like for the novelty rule. Counts only; no model.
Similarity of programs: the Jaccard similarity of the sets of 5-gram shingles of normalised tokens, estimated by 128 MinHash values. Normalisation: strings -> S, numbers -> D, identifiers that are not Python keywords -> N, every other character is a token.
For the passing programs (every test passes) of the table (split v2, training and held-out sides) it reports the distributions of
  a) held-out passing program -> most similar passing program of a training problem (the analogue of the Tanimoto of a held-out drug to its nearest training compound, Fig. S2 of the drug-target paper);
  b) held-out passing program -> most similar other passing program of the same problem (how different independently sampled correct solutions are: the analogue of the similarity to the approved drug);
  c) training passing program -> most similar other passing program of the same problem;
  d) training passing program -> most similar passing program of a different training problem (sample of 30,000), the reference for a);
plus the error of the MinHash estimate against the exact Jaccard on 400 pairs.
Nearest neighbours across problems by locality-sensitive hashing (32 bands of 4 values): a neighbour with similarity below about 0.3 may be missed and is reported as 'below 0.3'.
    python3 gate28_novelty.py OUT_JSON"""
import collections, glob, hashlib, json, multiprocessing as mp, re, sys, keyword
import numpy as np
C = "/path/to/codetlm_root"; out = sys.argv[1]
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
passing = {}
for fn in sorted(glob.glob(C + "/gate2/verdicts/verdicts_*.jsonl")):
    for line in open(fn):
        r = json.loads(line)
        if set(r["v"]) == {"p"} and role.get(r["uid"]) in ("train", "heldout"): passing.setdefault(fn.split("verdicts_")[1], set()).add((r["uid"], r["lineage"], r["draw"]))
allp = set().union(*passing.values()); print("passing programs", len(allp), flush=True)
def work(fn):
    keys, sigs = [], []; chk = []
    for line in open(fn):
        if '"code"' not in line: continue
        r = json.loads(line); k = (r["uid"], r["lineage"], r["draw"])
        if k not in allp: continue
        sh = shingles(r["code"])
        if sh is None: continue
        keys.append(k); sigs.append(minhash(sh))
        if len(chk) < 40 and len(keys) % 7 == 0: chk.append((len(keys) - 1, set(sh.tolist())))
    est = []
    for i in range(0, len(chk) - 1, 2):
        (a, sa), (b, sb) = chk[i], chk[i + 1]; ex = len(sa & sb) / len(sa | sb); es = float((sigs[a] == sigs[b]).mean()); est.append((ex, es))
    return keys, np.array(sigs, np.uint32) if sigs else np.zeros((0, NH), np.uint32), est
if __name__ == "__main__":
    files = sorted(glob.glob(C + "/gate2/queue/out/*.jsonl")); keys = []; sigs = []; est = []
    with mp.Pool(64) as p:
        for k, s, e in p.imap_unordered(work, files): keys += k; sigs.append(s); est += e
    S = np.concatenate(sigs); print("signatures", S.shape, flush=True); uid = np.array([k[0] for k in keys]); isheld = np.array([role[u] == "heldout" for u in uid])
    err = [abs(a - b) for a, b in est]; print("MinHash error on %d pairs: mean absolute %.4f" % (len(est), np.mean(err)) if err else "no check pairs", flush=True)
    # same-problem nearest other (exact over the signatures of the problem)
    byp = collections.defaultdict(list)
    for i, u in enumerate(uid): byp[u].append(i)
    same = np.full(len(S), np.nan, np.float32)
    for u, idx in byp.items():
        if len(idx) < 2: continue
        M = S[idx]; sim = np.zeros((len(idx), len(idx)), np.float32)
        for j in range(len(idx)): sim[j] = (M == M[j]).mean(1)
        np.fill_diagonal(sim, -1); same[idx] = sim.max(1)
    # across problems by LSH, only training programs are indexed
    BANDS, R = 32, 4; tr_idx = np.nonzero(~isheld)[0]; buckets = [collections.defaultdict(list) for _ in range(BANDS)]
    for i in tr_idx:
        for b in range(BANDS): buckets[b][S[i, b * R:(b + 1) * R].tobytes()].append(i)
    def nearest(i, exclude_problem):
        cand = set()
        for b in range(BANDS):
            for j in buckets[b].get(S[i, b * R:(b + 1) * R].tobytes(), ()):
                if uid[j] != exclude_problem: cand.add(j)
        if not cand: return 0.0
        c = np.fromiter(cand, int); return float((S[c] == S[i]).mean(1).max())
    held_idx = np.nonzero(isheld)[0]; near_h = np.array([nearest(i, None) for i in held_idx]); sample_tr = np.random.default_rng(1).choice(tr_idx, min(30000, len(tr_idx)), replace=False)
    near_t = np.array([nearest(i, uid[i]) for i in sample_tr]); print("neighbour searches done", flush=True)
    bins = np.linspace(0, 1, 21); H = lambda x: np.histogram(x[~np.isnan(x)], bins)[0].tolist(); Q = lambda x: {str(q): float(np.nanquantile(x, q)) for q in (0.05, 0.25, 0.5, 0.75, 0.9, 0.95, 0.99)}
    res = {"passing_programs": int(len(S)), "heldout_passing": int(isheld.sum()), "train_passing": int((~isheld).sum()), "minhash_abs_error": float(np.mean(err)) if err else None, "bins": bins.tolist(),
           "a_heldout_to_nearest_training": {"hist": H(near_h), "q": Q(near_h), "share_below_0.3": float((near_h < 0.3).mean())}, "b_heldout_to_same_problem": {"hist": H(same[isheld]), "q": Q(same[isheld])},
           "c_train_to_same_problem": {"hist": H(same[~isheld]), "q": Q(same[~isheld])}, "d_train_to_other_training_problem": {"hist": H(near_t), "q": Q(near_t), "share_below_0.3": float((near_t < 0.3).mean())},
           "problems_with_two_passing": {"heldout": int(sum(1 for u, idx in byp.items() if role[u] == "heldout" and len(idx) >= 2)), "train": int(sum(1 for u, idx in byp.items() if role[u] == "train" and len(idx) >= 2))},
           "passing_per_problem_median": {"heldout": float(np.median([len(i) for u, i in byp.items() if role[u] == "heldout"])), "train": float(np.median([len(i) for u, i in byp.items() if role[u] == "train"]))}, "problems": {"heldout": int(sum(1 for u in byp if role[u] == "heldout")), "train": int(sum(1 for u in byp if role[u] == "train"))}}
    json.dump(res, open(out, "w"), indent=1); print(json.dumps({k: v for k, v in res.items() if k not in ("bins",)}, indent=1)[:3000])
