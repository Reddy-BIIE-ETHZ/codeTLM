#!/usr/bin/env python3
"""Gate 1, step 3. Remove duplicate problems across and within APPS, TACO and CodeContests, and record each removal.

Statements are lower-cased, stripped of markup and reduced to words. Two problems are duplicates when the Jaccard similarity
of their sets of word 5-grams is at least 0.8, found by MinHash (128 permutations, 16 bands of 8 rows) and then verified
exactly on the sets. Duplicates form connected groups. One member is kept per group, in this order: has a Python 3
reference program, more tests, source (CodeContests, then TACO, then APPS), then uid. Only problems with no exclusion reason enter.
Writes problems_included.jsonl, dedup_record.jsonl (one row per removed problem: its uid, the kept uid, the similarity, both
sources) and dedup_summary.json.
    python3 dedup.py NORM_DIR OUT_DIR
"""
import collections, glob, hashlib, json, os, re, sys
import numpy as np

NGRAM, PERM, BANDS, ROWS, THRESH = 5, 128, 16, 8, 0.8
ORDER = {"code_contests": 0, "taco": 1, "apps": 2}

def words(text):
    text = re.sub(r"\$|\\[a-zA-Z]+|[{}^_]", " ", text.lower())
    return re.findall(r"[a-z0-9]+", text)

def shingles(w):
    if len(w) < NGRAM:
        return {hashlib.blake2b(" ".join(w).encode(), digest_size=8).digest()}
    return {hashlib.blake2b(" ".join(w[i:i + NGRAM]).encode(), digest_size=8).digest() for i in range(len(w) - NGRAM + 1)}

if __name__ == "__main__":
    norm, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    recs = []
    for fn in sorted(glob.glob(norm + "/*.jsonl")):
        for line in open(fn):
            r = json.loads(line)
            if not r["exclude"]:
                recs.append(r)
    print("included before deduplication", len(recs), flush=True)
    rng = np.random.RandomState(0)
    A = rng.randint(1, 2 ** 62, size=PERM, dtype=np.uint64) | np.uint64(1)
    B = rng.randint(0, 2 ** 62, size=PERM, dtype=np.uint64)
    sets, sigs = [], np.zeros((len(recs), PERM), dtype=np.uint64)
    for n, r in enumerate(recs):
        s = shingles(words(r["statement"]))
        sets.append(s)
        x = np.array([int.from_bytes(h, "little") for h in s], dtype=np.uint64)
        sigs[n] = (x[:, None] * A[None, :] + B[None, :]).min(axis=0)
    buckets = collections.defaultdict(list)
    for n in range(len(recs)):
        for b in range(BANDS):
            buckets[(b, sigs[n, b * ROWS:(b + 1) * ROWS].tobytes())].append(n)
    cand = set()
    for v in buckets.values():
        if 1 < len(v) <= 200:
            for i in range(len(v)):
                for j in range(i + 1, len(v)):
                    cand.add((v[i], v[j]))
    print("candidate pairs", len(cand), flush=True)
    parent = list(range(len(recs)))
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]; x = parent[x]
        return x
    sim = {}
    for i, j in cand:
        a, b = sets[i], sets[j]
        jac = len(a & b) / len(a | b)
        if jac >= THRESH:
            sim[(i, j)] = jac
            parent[find(i)] = find(j)
    groups = collections.defaultdict(list)
    for n in range(len(recs)):
        groups[find(n)].append(n)
    def key(n):
        r = recs[n]
        return (0 if r["refs"] else 1, -len(r["tests"]), ORDER[r["source"]], r["uid"])
    keep, removed = set(), []
    for g in groups.values():
        k = min(g, key=key)
        keep.add(k)
        for n in g:
            if n != k:
                pair = (min(n, k), max(n, k))
                removed.append({"removed": recs[n]["uid"], "kept": recs[k]["uid"], "jaccard": round(sim.get(pair, -1), 3), "removed_source": recs[n]["source"], "kept_source": recs[k]["source"], "group_size": len(g)})
    with open(out + "/problems_included.jsonl", "w") as f:
        for n in sorted(keep):
            f.write(json.dumps(recs[n]) + "\n")
    with open(out + "/dedup_record.jsonl", "w") as f:
        for r in removed:
            f.write(json.dumps(r) + "\n")
    pairs = collections.Counter((r["removed_source"], r["kept_source"]) for r in removed)
    summ = {"before": len(recs), "after": len(keep), "removed": len(removed), "groups_with_duplicates": sum(1 for g in groups.values() if len(g) > 1), "largest_group": max(len(g) for g in groups.values()),
            "removed_by_source_pair": {"%s->%s" % k: v for k, v in sorted(pairs.items())}, "kept_by_source": dict(collections.Counter(recs[n]["source"] for n in keep)),
            "kept_with_python_ref": sum(1 for n in keep if recs[n]["refs"]), "threshold": THRESH, "ngram": NGRAM, "minhash": {"perm": PERM, "bands": BANDS, "rows": ROWS}}
    json.dump(summ, open(out + "/dedup_summary.json", "w"), indent=1)
    print(json.dumps(summ, indent=1))
