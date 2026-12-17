#!/usr/bin/env python3
"""Gate 1, recovery of problems excluded by the statement rules, on evidence from the data.

The statement rules for special judges and tolerances are patterns. A problem they flagged has a unique, exactly comparable answer when
at least two independent reference programs both reproduce every expected output. This step takes the problems whose only exclusion
reasons were `special_judge_hint` and `float_output` and that have at least two Python 3 references, removes those that duplicate a
problem already in the set (word 5-gram Jaccard 0.8, as in dedup.py) or an earlier candidate, and writes them for the controls.
Acceptance is in recover_apply.py after the controls have run.
    python3 recover.py NORM_DIR PROBLEMS_GATE1.jsonl OUT.jsonl
"""
import collections, glob, json, sys
import numpy as np
sys.path.insert(0, "/path/to/codetlm_root/gate1")
from dedup import words, shingles, PERM, BANDS, ROWS, THRESH

norm, existing, out = sys.argv[1:4]
OK = {"special_judge_hint", "float_output"}
cands = []
for fn in sorted(glob.glob(norm + "/*.jsonl")):
    for line in open(fn):
        r = json.loads(line)
        if r["exclude"] and set(r["exclude"]) <= OK and len(r["refs"]) >= 2:
            cands.append(r)
print("candidates with at least two references", len(cands), collections.Counter(tuple(sorted(r["exclude"])) for r in cands), flush=True)
old = [json.loads(l)["statement"] for l in open(existing)]
rng = np.random.RandomState(0)
A = rng.randint(1, 2 ** 62, size=PERM, dtype=np.uint64) | np.uint64(1)
B = rng.randint(0, 2 ** 62, size=PERM, dtype=np.uint64)
def sig(s):
    x = np.array([int.from_bytes(h, "little") for h in s], dtype=np.uint64)
    return (x[:, None] * A[None, :] + B[None, :]).min(axis=0)
sets, sigs = [], []
for t in old + [c["statement"] for c in cands]:
    s = shingles(words(t)); sets.append(s); sigs.append(sig(s))
n_old = len(old)
buckets = collections.defaultdict(list)
dup = {}
keep = []
for n in range(len(sets)):
    hit = None
    keys = [(b, sigs[n][b * ROWS:(b + 1) * ROWS].tobytes()) for b in range(BANDS)]
    cand_ids = {m for k in keys for m in buckets[k]}
    for m in cand_ids:
        if len(sets[n] & sets[m]) / len(sets[n] | sets[m]) >= THRESH:
            hit = m; break
    if n >= n_old:
        if hit is None:
            keep.append(n - n_old)
        else:
            dup[n - n_old] = hit
    if n < n_old or hit is None:
        for k in keys:
            buckets[k].append(n)
print("duplicates of an existing problem or an earlier candidate", len(dup), "kept for the controls", len(keep), flush=True)
with open(out, "w") as f:
    for i in keep:
        r = cands[i]
        r["recovered_reasons"] = r["exclude"]; r["exclude"] = []
        f.write(json.dumps(r) + "\n")
