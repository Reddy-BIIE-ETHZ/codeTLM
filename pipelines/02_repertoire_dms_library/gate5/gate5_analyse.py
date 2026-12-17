#!/usr/bin/env python3
"""Gate 5, stage 1 analysis. Passing share against edit distance for the four arms, with intervals over parents, additivity, and basin change.

For every arm and edit distance k: variants, share passing every test, share passing some tests but not all, share passing none, and the share of passing variants whose
token 3-gram Jaccard to the parent is below 0.8 (a different clonotype by the rule of gate 3), 0.7 and 0.5. Intervals: 95% percentile bootstrap over parents (the independent unit).
Additivity: for variants of arms B, C, D, the passing share by the number of edits that passed alone. Balance: minority share (the smaller of passing and failing) per k pooled over arms.
Edit distance is binned: 2, 3, 4, 6, 8, 12, 16, 24, and 'full' for the largest interface level of the parent (other k values come from the full level).
    python3 gate5_analyse.py VERDICT_DIR OUT_DIR
"""
import collections, glob, json, os, random, sys
vdir, out = sys.argv[1:3]
os.makedirs(out, exist_ok=True)
BINS = (2, 3, 4, 6, 8, 12, 16, 24)
cell = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0, 0, 0, 0, 0, 0]))   # (arm, level) -> parent -> n, pass, some, none, j<0.8, j<0.7, j<0.5
add = collections.defaultdict(lambda: [0, 0])                                                      # (arm, k_bin, na) -> n, pass
nparents = set()
for fn in sorted(glob.glob(vdir + "/g5*_verdicts_*.jsonl")):
    for line in open(fn):
        r = json.loads(line); nparents.add(r["pid"])
        lvl = r["k"] if (r["k"] in BINS and not r["full"]) else "full"
        v = r["v"]; allp = set(v) == {"p"}; some = (not allp) and "p" in v
        c = cell[(r["arm"], lvl)][r["pid"]]
        c[0] += 1; c[1] += allp; c[2] += some; c[3] += (not allp and not some)
        if allp:
            j = r["j"]; c[4] += j < 0.8; c[5] += j < 0.7; c[6] += j < 0.5
        if r["arm"] != "A":
            a = add[(r["arm"], lvl, "%d/%d" % (r["na"], r["k"]) if lvl == "full" else r["na"])]; a[0] += 1; a[1] += allp
def boot(pm, idx, B=500, seed=0):
    rng = random.Random(seed); ps = list(pm.values())
    est = lambda S: sum(x[idx] for x in S) / max(1, sum(x[0] for x in S))
    bs = sorted(est([ps[rng.randrange(len(ps))] for _ in ps]) for _ in range(B))
    return est(ps), bs[int(0.025 * B)], bs[int(0.975 * B)]
order = list(BINS) + ["full"]
w = ["# Gate 5, stage 1: passing share against edit distance\n", "Parents: %d. Variants: %d.\n" % (len(nparents), sum(sum(c[0] for c in pm.values()) for pm in cell.values()))]
for arm, name in (("A", "A scan-guided"), ("B", "B positions only"), ("C", "C no map"), ("D", "D essential position")):
    w.append("\n## Arm %s\n\n| edit distance | parents | variants | pass every test (95%% interval over parents) | pass some tests | pass none | passing and clonotype below 0.8 | below 0.7 | below 0.5 |\n|---|---|---|---|---|---|---|---|---|" % name)
    for lvl in order:
        pm = cell.get((arm, lvl))
        if not pm: continue
        n = sum(c[0] for c in pm.values()); npass = sum(c[1] for c in pm.values())
        e, lo, hi = boot(pm, 1)
        d = lambda i: "%.3f" % (sum(c[i] for c in pm.values()) / npass) if npass else "NA"
        w.append("| %s | %d | %d | %.3f (%.3f to %.3f) | %.3f | %.3f | %s | %s | %s |" % (lvl, len(pm), n, e, lo, hi, sum(c[2] for c in pm.values()) / n, sum(c[3] for c in pm.values()) / n, d(4), d(5), d(6)))
w.append("\n## Balance: minority share per edit distance, pooled over the arms\n\n| edit distance | variants | passing share | minority share |\n|---|---|---|---|")
for lvl in order:
    n = sum(c[0] for (a, l), pm in cell.items() if l == lvl for c in pm.values()); p = sum(c[1] for (a, l), pm in cell.items() if l == lvl for c in pm.values())
    if n: w.append("| %s | %d | %.3f | %.3f |" % (lvl, n, p / n, min(p, n - p) / n))
w.append("\n## Additivity: passing share by the number of edits that passed alone (arms B, C, D)\n\n| arm | edit distance | edits that passed alone | variants | pass every test |\n|---|---|---|---|---|")
for key in sorted(add, key=lambda x: (x[0], order.index(x[1]), str(x[2]))):
    if key[1] != "full" and add[key][0] >= 30:
        w.append("| %s | %s | %s | %d | %.3f |" % (key[0], key[1], key[2], add[key][0], add[key][1] / add[key][0]))
open(out + "/report.md", "w").write("\n".join(w) + "\n")
print("\n".join(w))
