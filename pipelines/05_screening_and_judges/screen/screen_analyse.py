#!/usr/bin/env python3
"""Analyse the lineage screen.

For every lineage: pass rate, coverage (share of problems with at least one passing program), tokens and cost.
Between lineages: mean token 3-gram Jaccard of programs written for the same problem, within a lineage and across lineages,
against the floor of programs written for different problems. Clonotypes (greedy leader clustering at a Jaccard threshold) and
the marginal clonotypes a lineage adds. Complementary coverage: problems solved by a lineage and by none of the existing ones.
Intervals are percentile bootstrap over problems, the independent unit.

    python3 screen_analyse.py OUT_DIR --existing qwen15b,qwen7b,... --candidates starcoder2_7b,... > report.md
"""
import argparse, glob, json, os, random, re, statistics

ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("--existing", required=True)
ap.add_argument("--candidates", required=True)
ap.add_argument("--threshold", type=float, default=0.8)
a = ap.parse_args()
E, C = a.existing.split(","), a.candidates.split(",")
LIN = E + C

def shingles(code, n=3):
    toks = re.findall(r"[A-Za-z_]\w*|\d+|\S", code)
    return frozenset(zip(*[toks[i:] for i in range(n)])) if len(toks) >= n else frozenset([tuple(toks)])

def jac(x, y):
    u = len(x | y)
    return len(x & y) / u if u else 1.0

S, summ = {}, {}
for l in LIN:
    S[l] = {}
    for line in open(os.path.join(a.out, "samples_%s.jsonl" % l)):
        s = json.loads(line)
        S[l].setdefault(s["id"], []).append({"sh": shingles(s["code"]), "sample": s["sample"], "tok": s["new_tokens"], "hit": s["hit_budget"]})
    summ[l] = json.load(open(os.path.join(a.out, "summary_%s.json" % l)))
V = {}
for line in open(os.path.join(a.out, "verdicts.jsonl")):
    v = json.loads(line)
    V[tuple(v["key"])] = all(x == "pass" for x in v["verdicts"])
pids_all = sorted(S[LIN[0]])
pids = [p for p in pids_all if V.get(("reference", p, 0), False)]
print("Certified problems (the reference program passes every test): %d of %d. The analysis uses these.\n" % (len(pids), len(pids_all)))
for l in LIN:
    for p in pids:
        for s in S[l][p]:
            s["ok"] = V[(l, p, s["sample"])]

def boot(vals, B=2000, seed=0):
    r = random.Random(seed)
    m = sorted(statistics.mean(r.choices(vals, k=len(vals))) for _ in range(B))
    return m[int(0.025 * B)], m[int(0.975 * B) - 1]

def leaders(progs, t):
    reps = []
    for x in progs:
        if not any(jac(x, r) >= t for r in reps):
            reps.append(x)
    return len(reps)

print("# Lineage screen report\n")
print("Problems: %d. Samples per problem per lineage: %d. Clonotype threshold: Jaccard of token 3-grams at %.2f.\n" % (len(pids), summ[LIN[0]]["k"], a.threshold))
print("## Per lineage\n")
print("| Lineage | Role | Samples | Pass rate | Coverage | Mean new tokens | Budget hit | GPU seconds | Samples per GPU-hour |")
print("|---|---|---|---|---|---|---|---|---|")
cov = {}
for l in LIN:
    allp = [s for p in pids for s in S[l][p]]
    cov[l] = {p for p in pids if any(s["ok"] for s in S[l][p])}
    print("| %s | %s | %d | %.3f | %.3f | %.0f | %.3f | %.0f | %.0f |" % (l, "existing" if l in E else "candidate", len(allp), sum(s["ok"] for s in allp) / len(allp), len(cov[l]) / len(pids),
          statistics.mean(s["tok"] for s in allp), sum(s["hit"] for s in allp) / len(allp), summ[l]["generation_gpu_seconds"], summ[l]["samples_per_gpu_hour"]))

# similarity
sim = {}
for x in LIN:
    for y in LIN:
        vals = []
        for p in pids:
            if x == y:
                pr = [jac(u["sh"], w["sh"]) for i, u in enumerate(S[x][p]) for w in S[x][p][i + 1:]]
            else:
                pr = [jac(u["sh"], w["sh"]) for u in S[x][p] for w in S[y][p]]
            vals.append(statistics.mean(pr))
        sim[(x, y)] = statistics.median(vals)
rr = random.Random(1)
allsh = [(p, s["sh"]) for l in LIN for p in pids for s in S[l][p]]
floor_vals = []
while len(floor_vals) < 20000:
    (p1, s1), (p2, s2) = rr.sample(allsh, 2)
    if p1 != p2:
        floor_vals.append(jac(s1, s2))
floor = statistics.median(floor_vals)
print("\n## Similarity of programs written for the same problem (median over problems of the mean pairwise Jaccard)\n")
print("Floor, programs written for different problems: %.3f.\n" % floor)
print("| | " + " | ".join(LIN) + " |")
print("|---|" + "---|" * len(LIN))
for x in LIN:
    print("| %s | " % x + " | ".join("%.3f" % sim[(x, y)] for y in LIN) + " |")
within_e = statistics.mean(sim[(x, x)] for x in E)
cross_e = statistics.mean(sim[(x, y)] for i, x in enumerate(E) for y in E[i + 1:])
print("\nExisting lineages: mean within-lineage %.3f, mean across lineages %.3f." % (within_e, cross_e))
print("\n| Candidate | Mean similarity to the existing lineages | Difference from the existing across-lineage mean |")
print("|---|---|---|")
for c in C:
    m = statistics.mean(sim[(c, e)] for e in E)
    print("| %s | %.3f | %+.3f |" % (c, m, m - cross_e))

# clonotypes
t = a.threshold
def progs(ls, p, ok_only=False):
    return [s["sh"] for l in ls for s in S[l][p] if (s["ok"] or not ok_only)]
base_all = {p: leaders(progs(E, p), t) for p in pids}
base_ok = {p: leaders(progs(E, p, True), t) for p in pids}
print("\n## Marginal clonotypes at threshold %.2f (mean per problem, 95%% interval over problems)\n" % t)
print("Existing five together: %.2f clonotypes per problem among all programs, %.2f among passing programs.\n" % (statistics.mean(base_all.values()), statistics.mean(base_ok.values())))
print("| Lineage | Added to | Marginal clonotypes, all programs | Marginal clonotypes, passing programs | Problems solved by it and by no existing lineage |")
print("|---|---|---|---|---|")
for l in E:
    rest = [e for e in E if e != l]
    m_all = [leaders(progs(E, p), t) - leaders(progs(rest, p), t) for p in pids]
    m_ok = [leaders(progs(E, p, True), t) - leaders(progs(rest, p, True), t) for p in pids]
    only = [1.0 if p in cov[l] and not any(p in cov[e] for e in rest) else 0.0 for p in pids]
    print("| %s | the other four existing | %.2f (%.2f to %.2f) | %.2f (%.2f to %.2f) | %d |" % (l, statistics.mean(m_all), *boot(m_all), statistics.mean(m_ok), *boot(m_ok), sum(only)))
for c in C:
    m_all = [leaders(progs(E + [c], p), t) - base_all[p] for p in pids]
    m_ok = [leaders(progs(E + [c], p, True), t) - base_ok[p] for p in pids]
    only = [1.0 if p in cov[c] and not any(p in cov[e] for e in E) else 0.0 for p in pids]
    print("| %s | the five existing | %.2f (%.2f to %.2f) | %.2f (%.2f to %.2f) | %d |" % (c, statistics.mean(m_all), *boot(m_all), statistics.mean(m_ok), *boot(m_ok), sum(only)))
u0 = set().union(*[cov[e] for e in E])
print("\nProblems with at least one passing program among the existing five: %d of %d (%.3f). With each candidate added: " % (len(u0), len(pids), len(u0) / len(pids)) + "; ".join("%s %d" % (c, len(u0 | cov[c])) for c in C) + ".")
