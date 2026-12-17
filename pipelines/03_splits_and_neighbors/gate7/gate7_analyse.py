#!/usr/bin/env python3
"""Gate 7, analysis. Passing share of parent programs against the tests of neighbouring and random problems, by rank, by statement cosine and by statement Jaccard, with intervals over parents (95% percentile bootstrap).
Also the verdict profile: the share of test runs that pass, give a wrong answer, a runtime error or a timeout.
    python3 gate7_analyse.py VERDICT_DIR OUT_DIR
"""
import collections, glob, json, os, random, sys
vdir, out = sys.argv[1:3]
os.makedirs(out, exist_ok=True)
def rbin(r): return "random" if r["role"] == "rand" else "rank 1" if r["rank"] == 1 else "rank 2 to 5" if r["rank"] <= 5 else "rank 6 to 10" if r["rank"] <= 10 else "rank 11 to 20"
def cbin(r):
    c = r["cos"]
    return ("near, " if r["role"] == "near" else "random, ") + ("cosine 0.9 or more" if c >= 0.9 else "cosine 0.8 to 0.9" if c >= 0.8 else "cosine 0.7 to 0.8" if c >= 0.7 else "cosine 0.6 to 0.7" if c >= 0.6 else "cosine below 0.6")
def jbin(r): return None if r["j"] is None else "Jaccard 0.3 or more" if r["j"] >= 0.3 else "Jaccard 0.1 to 0.3" if r["j"] >= 0.1 else "Jaccard below 0.1"
cells = {"rank": collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0, 0, 0])), "cos": collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0, 0, 0])), "jac": collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0, 0, 0]))}
letters = collections.defaultdict(collections.Counter); parents = set()
for fn in sorted(glob.glob(vdir + "/g7_verdicts_*.jsonl")):
    for line in open(fn):
        r = json.loads(line); parents.add(r["pid"]); v = r["v"]
        allp = set(v) == {"p"}; some = (not allp) and "p" in v
        for kind, b in (("rank", rbin(r)), ("cos", cbin(r)), ("jac", jbin(r))):
            if b is None: continue
            c = cells[kind][b][r["pid"]]; c[0] += 1; c[1] += allp; c[2] += some; c[3] += (not allp and not some)
            if kind == "rank": letters[b].update(v)
def boot(pm, B=300, seed=0):
    rng = random.Random(seed); ps = list(pm.values())
    est = lambda S: sum(x[1] for x in S) / max(1, sum(x[0] for x in S))
    bs = sorted(est([ps[rng.randrange(len(ps))] for _ in ps]) for _ in range(B))
    return est(ps), bs[int(0.025 * B)], bs[int(0.975 * B)]
w = ["# Gate 7: the neighbour-problem panel\n", "Parents: %d. Pairs (parent program, target problem): %d.\n" % (len(parents), sum(sum(c[0] for c in pm.values()) for pm in cells["rank"].values()))]
for kind, title in (("rank", "by rank among the 20 nearest problems, and random problems"), ("cos", "by statement cosine of the target to the parent's own problem"), ("jac", "by word 3-gram Jaccard of the statements (near problems only)")):
    w.append("\n## Passing share %s\n\n| stratum | parents | pairs | pass every test (95%% interval over parents) | pass some tests | pass none |\n|---|---|---|---|---|---|" % title)
    for b in sorted(cells[kind], key=lambda s: (s.startswith("random"), s)):
        pm = cells[kind][b]; n = sum(c[0] for c in pm.values()); e, lo, hi = boot(pm)
        w.append("| %s | %d | %d | %.4f (%.4f to %.4f) | %.4f | %.4f |" % (b, len(pm), n, e, lo, hi, sum(c[2] for c in pm.values()) / n, sum(c[3] for c in pm.values()) / n))
w.append("\n## Verdict profile: share of test runs\n\n| stratum | pass | wrong answer | runtime error | timeout | worker failure |\n|---|---|---|---|---|---|")
for b in sorted(letters, key=lambda s: (s == "random", s)):
    t = sum(letters[b].values()); w.append("| %s | %.4f | %.4f | %.4f | %.4f | %.4f |" % (b, letters[b]["p"] / t, letters[b]["w"] / t, letters[b]["r"] / t, letters[b]["t"] / t, letters[b]["f"] / t))
open(out + "/report.md", "w").write("\n".join(w) + "\n"); print("\n".join(w))
