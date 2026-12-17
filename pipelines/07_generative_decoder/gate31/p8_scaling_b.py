#!/usr/bin/env python3
"""P8 part 2, Part B (30 November 2026): decoder A on nested subsets of the training clusters (fractions 1/16, 1/8, 1/4, 1/2 and the whole set = the decoder of round 0), three seeds, on the frozen set E (460 problems, 1,000 samples).
Measures: pass@1, 10, 100 and 1000 per stratum and the equal-weight mean over the four strata (pass@100 primary). Axes: training problems, programs and tokens as realised, and FLOPs = 6 x N x D (N = 27,631,104 parameters, D = training tokens x 10 epochs).
Fit y = a + b log2(x) over the 15 points (5 fractions x 3 seeds), interval of b by a bootstrap over the problems of E within each stratum (1,000 resamples, seed 0); a saturating form is compared by the leave-one-fraction-out error of the seed means.
    python3 p8_scaling_b.py VERDICT_ROOT COUNTS_JSON E_JSON OUT_DIR"""
import json, math, os, sys
import numpy as np
from scipy.optimize import curve_fit
root, countsf, ef, od = sys.argv[1:5]; os.makedirs(od, exist_ok=True)
E = json.load(open(ef)); strata = list(E.keys()); counts = json.load(open(countsf)); K = 1000; NPAR = 27631104; EPOCHS = 10
ARMS = [("f0.0625", "rscale_f0.0625"), ("f0.125", "rscale_f0.125"), ("f0.25", "rscale_f0.25"), ("f0.5", "rscale_f0.5"), ("f1", "r0")]
def passk(c, k):
    if K - c < k: return 1.0
    p = 1.0
    for i in range(k): p *= (K - c - i) / (K - i)
    return 1 - p
pp = {}                                  # arm -> seed -> {uid: hits}
for name, d in ARMS:
    pp[name] = {}
    for s in range(3):
        h = {}
        for l in open("%s/%s/verdicts_s%d.jsonl" % (root, d, s)):
            r = json.loads(l); h[r["uid"]] = sum(1 for x in r["cls"] if x == 3)
        pp[name][s] = h
PK = {k: {n: {s: {st: np.array([passk(pp[n][s][u], k) for u in E[st]]) for st in strata} for s in range(3)} for n, _ in ARMS} for k in (1, 10, 100, 1000)}     # per-problem pass@k, computed once
def eq_pass(name, s, k, idx=None):
    return float(np.mean([PK[k][name][s][st].mean() if idx is None else PK[k][name][s][st][idx[st]].mean() for st in strata]))
rng = np.random.default_rng(0); NB = 1000; boots = [{st: rng.integers(0, len(E[st]), len(E[st])) for st in strata} for _ in range(NB)]
rows = []
for name, d in ARMS:
    c = counts[name]; row = dict(arm=name, train_problems=c["train_problems"], train_programs=c["train_programs"], train_tokens=c["train_tokens"], flops=6 * NPAR * c["train_tokens"] * EPOCHS)
    for k in (1, 10, 100, 1000):
        v = [eq_pass(name, s, k) for s in range(3)]; row["pass@%d" % k] = float(np.mean(v)); row["pass@%d_sd" % k] = float(np.std(v, ddof=1))
    row["problems_with_hit"] = float(np.mean([sum(1 for st in strata for u in E[st] if pp[name][s][u] > 0) for s in range(3)]))
    for st in strata: row["pass@100_" + st] = float(np.mean([np.mean([passk(pp[name][s][u], 100) for u in E[st]]) for s in range(3)]))
    rows.append(row)
AX = {"problems": "train_problems", "programs": "train_programs", "tokens": "train_tokens", "flops": "flops"}
def ys_for(k, idx=None): return np.array([eq_pass(r["arm"], s_, k, idx) for r in rows for s_ in range(3)])
def design(axis): return np.stack([np.ones(15), np.array([math.log2(r[AX[axis]]) for r in rows for _ in range(3)])], 1)
out = {"rows": rows, "fits": {}}
for k in (100, 1000):
    y0 = ys_for(k); bsy = [ys_for(k, bt) for bt in boots]
    for axis in AX:
        X = design(axis); pinv = np.linalg.pinv(X); b0 = pinv @ y0; bs = np.array([(pinv @ y)[1] for y in bsy]); res = y0 - X @ b0
        out["fits"]["pass@%d_vs_%s" % (k, axis)] = dict(slope_per_doubling=float(b0[1]), lo=float(np.percentile(bs, 2.5)), hi=float(np.percentile(bs, 97.5)), intercept=float(b0[0]), r2=float(1 - res.var() / y0.var()))
# forms along the tokens, leave-one-fraction-out, seed means
x = np.array([r["train_tokens"] for r in rows], float); y = np.array([r["pass@100"] for r in rows]); err = {}
F = {"log": (lambda t, a, b: a + b * np.log(t), [0.0, 0.02], (-np.inf, np.inf)), "saturating": (lambda t, a, b, c: a - b * np.exp(-t / c), [0.2, 0.2, x.max()], ([0, 0, x.max() * 1e-3], [1.0, 5.0, x.max() * 50]))}
for n, (fn, p0, bd) in F.items():
    e = []
    for j in range(len(x)):
        tr = np.arange(len(x)) != j
        try: popt, _ = curve_fit(fn, x[tr], y[tr], p0=p0, bounds=bd, maxfev=50000); e.append(abs(float(fn(x[j], *popt)) - y[j]))
        except Exception: e.append(float("nan"))
    err[n] = float(np.nanmean(e))
out["loo_error_pass@100_tokens"] = err
json.dump(out, open(os.path.join(od, "partB_decoder_scaling.json"), "w"), indent=1)
print("fraction\tproblems\tprograms\ttokens\tFLOPs\tpass@1\tpass@10\tpass@100 (sd)\tpass@1000\tproblems with a hit\tpass@100 by stratum")
for r in rows: print("%s\t%d\t%d\t%.2e\t%.2e\t%.4f\t%.4f\t%.4f (%.4f)\t%.4f\t%.1f\t%s" % (r["arm"], r["train_problems"], r["train_programs"], r["train_tokens"], r["flops"], r["pass@1"], r["pass@10"], r["pass@100"], r["pass@100_sd"], r["pass@1000"], r["problems_with_hit"], " ".join("%.4f" % r["pass@100_" + st] for st in strata)))
print("slopes per doubling, pass@100 / pass@1000 (95% interval by bootstrap over the problems of E; R2)")
for axis in AX:
    a = out["fits"]["pass@100_vs_" + axis]; b = out["fits"]["pass@1000_vs_" + axis]
    print("%s\t%+.4f (%+.4f to %+.4f) R2 %.2f\t%+.4f (%+.4f to %+.4f) R2 %.2f" % (axis, a["slope_per_doubling"], a["lo"], a["hi"], a["r2"], b["slope_per_doubling"], b["lo"], b["hi"], b["r2"]))
print("leave-one-fraction-out error of pass@100 against tokens, log / saturating:", err)
