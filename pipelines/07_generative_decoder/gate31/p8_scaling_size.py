#!/usr/bin/env python3
"""P8 part 2, Part B, size axis (30 November 2026): decoder A of three sizes (small 7.51 M, P7 27.63 M, large 91.84 M parameters) at 1/4 and all of the training clusters, three seeds, on the frozen set E; the middle size is the fraction arms f0.25 and f1 (not retrained).
Measures as Part B: pass@100 and pass@1000, equal-weight mean over the four strata of E. Reading fixed in SCALING_PLAN.md: pass@k against parameters at each fraction, against FLOPs 6 x N x D (D = training tokens x 10 epochs) for all arms together; interval by the bootstrap over the problems of E within each stratum (1,000 resamples, seed 0, the resamples of p8_scaling_b.py).
Added (not in the plan, stated as such): a joint fit y = a + b log2 N + c log2 D over all 9 cells x 3 seeds, and paired size differences at each fraction.
    python3 p8_scaling_size.py VERDICT_ROOT COUNTS_JSON E_JSON OUT_DIR"""
import json, math, os, sys
import numpy as np
root, countsf, ef, od = sys.argv[1:5]; os.makedirs(od, exist_ok=True)
E = json.load(open(ef)); strata = list(E.keys()); counts = json.load(open(countsf)); K = 1000; EPOCHS = 10
NP = {"small": 7514368.0, "mid": 27631104.0, "large": 91836672.0}      # exact parameter counts (CPU construction of the model; the first version used the rounded 7.51e6 and 91.84e6 of the logs, corrected after audit A5, item P8S-SA-17)
CELLS = [("small", "f0.25", "rscale_size_small_f0.25"), ("mid", "f0.25", "rscale_f0.25"), ("large", "f0.25", "rscale_size_large_f0.25"),
         ("small", "f1", "rscale_size_small_f1"), ("mid", "f1", "r0"), ("large", "f1", "rscale_size_large_f1")]
EXTRA = [("mid", "f0.0625", "rscale_f0.0625"), ("mid", "f0.125", "rscale_f0.125"), ("mid", "f0.5", "rscale_f0.5")]   # fraction arms of the middle size, for the joint fit and the FLOPs fit
ALL = CELLS + EXTRA
def passk(c, k):
    if K - c < k: return 1.0
    p = 1.0
    for i in range(k): p *= (K - c - i) / (K - i)
    return 1 - p
pp = {}
for sz, fr, d in ALL:
    pp[d] = {}
    for s in range(3):
        h = {}
        for l in open("%s/%s/verdicts_s%d.jsonl" % (root, d, s)):
            r = json.loads(l); h[r["uid"]] = sum(1 for x in r["cls"] if x == 3)
        pp[d][s] = h
PK = {k: {d: {s: {st: np.array([passk(pp[d][s][u], k) for u in E[st]]) for st in strata} for s in range(3)} for _, _, d in ALL} for k in (1, 10, 100, 1000)}
def eq(d, s, k, idx=None): return float(np.mean([PK[k][d][s][st].mean() if idx is None else PK[k][d][s][st][idx[st]].mean() for st in strata]))
rng = np.random.default_rng(0); NB = 1000; boots = [{st: rng.integers(0, len(E[st]), len(E[st])) for st in strata} for _ in range(NB)]
def band(f):          # point estimate and 95% interval over the bootstrap of the problems
    v0 = f(None); vs = np.array([f(b) for b in boots]); return float(v0), float(np.percentile(vs, 2.5)), float(np.percentile(vs, 97.5))
out = {"cells": [], "param_slopes": {}, "flops_fits": {}, "joint_fit": {}, "paired": {}}
for sz, fr, d in ALL:
    c = counts[fr]; N = NP[sz]; D = c["train_tokens"]
    row = dict(size=sz, fraction=fr, dir=d, params=N, train_tokens=D, train_problems=c["train_problems"], flops=6 * N * D * EPOCHS)
    for k in (1, 10, 100, 1000):
        v = [eq(d, s, k) for s in range(3)]; row["pass@%d" % k] = float(np.mean(v)); row["pass@%d_sd" % k] = float(np.std(v, ddof=1)); row["pass@%d_seeds" % k] = v
    row["problems_with_hit"] = float(np.mean([sum(1 for st in strata for u in E[st] if pp[d][s][u] > 0) for s in range(3)]))
    for st in strata: row["pass@100_" + st] = float(np.mean([PK[100][d][s][st].mean() for s in range(3)]))
    out["cells"].append(row)
def ys(cells, k, idx=None): return np.array([eq(d, s, k, idx) for _, _, d in cells for s in range(3)])
def fit(X, y): return np.linalg.pinv(X) @ y
for k in (100, 1000):
    for fr in ("f0.25", "f1"):
        cs = [c for c in CELLS if c[1] == fr]; Nn = [NP[c[0]] for c in cs]
        X = np.stack([np.ones(9), np.array([math.log2(n) for n in Nn for _ in range(3)])], 1)
        y0 = ys(cs, k); b0 = fit(X, y0); bs = np.array([fit(X, ys(cs, k, bt))[1] for bt in boots])
        out["param_slopes"]["pass@%d_%s" % (k, fr)] = dict(slope_per_doubling_of_parameters=float(b0[1]), lo=float(np.percentile(bs, 2.5)), hi=float(np.percentile(bs, 97.5)), by_size={c[0]: float(np.mean(y0[3 * i:3 * i + 3])) for i, c in enumerate(cs)})
    cs = ALL
    Fl = np.array([math.log2(6 * NP[a] * counts[b]["train_tokens"] * EPOCHS) for a, b, _ in cs for _ in range(3)])
    X = np.stack([np.ones(len(Fl)), Fl], 1); y0 = ys(cs, k); b0 = fit(X, y0); bs = np.array([fit(X, ys(cs, k, bt))[1] for bt in boots]); res = y0 - X @ b0
    out["flops_fits"]["pass@%d" % k] = dict(slope_per_doubling_of_flops=float(b0[1]), lo=float(np.percentile(bs, 2.5)), hi=float(np.percentile(bs, 97.5)), r2=float(1 - res.var() / y0.var()), n_points=len(Fl))
    lN = np.array([math.log2(NP[a]) for a, _, _ in cs for _ in range(3)]); lD = np.array([math.log2(counts[b]["train_tokens"]) for _, b, _ in cs for _ in range(3)])
    X = np.stack([np.ones(len(lN)), lN, lD], 1); b0 = fit(X, y0); bs = np.array([fit(X, ys(cs, k, bt)) for bt in boots])
    out["joint_fit"]["pass@%d" % k] = dict(per_doubling_N=float(b0[1]), N_lo=float(np.percentile(bs[:, 1], 2.5)), N_hi=float(np.percentile(bs[:, 1], 97.5)), per_doubling_D=float(b0[2]), D_lo=float(np.percentile(bs[:, 2], 2.5)), D_hi=float(np.percentile(bs[:, 2], 97.5)))
    for fr in ("f0.25", "f1"):
        dd = {sz: d for sz, f, d in CELLS if f == fr}
        for a, b in (("large", "mid"), ("mid", "small"), ("large", "small")):
            f = lambda idx, a=a, b=b: np.mean([eq(dd[a], s, k, idx) for s in range(3)]) - np.mean([eq(dd[b], s, k, idx) for s in range(3)])
            v, lo, hi = band(f); out["paired"]["pass@%d_%s_%s-%s" % (k, fr, a, b)] = dict(diff=v, lo=lo, hi=hi)
json.dump(out, open(os.path.join(od, "partB_size_axis.json"), "w"), indent=1)
print("size\tfrac\tparams\ttokens\tFLOPs\tpass@1\tpass@10\tpass@100 (sd)\tpass@1000 (sd)\thit\tpass@100 by stratum")
for r in out["cells"]: print("%s\t%s\t%.2e\t%.2e\t%.2e\t%.4f\t%.4f\t%.4f (%.4f)\t%.4f (%.4f)\t%.1f\t%s" % (r["size"], r["fraction"], r["params"], r["train_tokens"], r["flops"], r["pass@1"], r["pass@10"], r["pass@100"], r["pass@100_sd"], r["pass@1000"], r["pass@1000_sd"], r["problems_with_hit"], " ".join("%.4f" % r["pass@100_" + st] for st in strata)))
for n, v in out["param_slopes"].items(): print("params slope", n, "%+.4f (%+.4f to %+.4f)" % (v["slope_per_doubling_of_parameters"], v["lo"], v["hi"]), v["by_size"])
for n, v in out["flops_fits"].items(): print("FLOPs", n, "%+.4f (%+.4f to %+.4f) R2 %.2f n=%d" % (v["slope_per_doubling_of_flops"], v["lo"], v["hi"], v["r2"], v["n_points"]))
for n, v in out["joint_fit"].items(): print("joint", n, "N %+.4f (%+.4f to %+.4f) D %+.4f (%+.4f to %+.4f)" % (v["per_doubling_N"], v["N_lo"], v["N_hi"], v["per_doubling_D"], v["D_lo"], v["D_hi"]))
for n, v in out["paired"].items(): print("paired", n, "%+.4f (%+.4f to %+.4f)" % (v["diff"], v["lo"], v["hi"]))
