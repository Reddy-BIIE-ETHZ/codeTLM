#!/usr/bin/env python3
"""P8 part 2, Part A (30 November 2026): level 3 of the TLM against the number of problems, pairs, training tokens and FLOPs, from the 30 cells (AB grid, mode steps, three seeds) of gate 16 of P4; no training.
Level 3 is that of gate 16: the mean over the 1,150 held-out problems of the pool of split v2, seeds as points, intervals by bootstrap over the held-out problems (1,000 resamples, seed 0, the same resample for every cell).
FLOPs, in two parts: feature extraction by the frozen Qwen2.5-Coder-7B, 2 x P x T with P = 7.61e9 (upper bound; 'used layers' = 0.64 of it, layer 18 of 28) and T the training tokens of the cell (results/gate18/cell_costs.csv); head training, 6 x N x D with N = 3,147,008 per head and D the vectors processed:
129 steps x 128 problems x (min(4, cap) passing + 16 failing programs through the program head, one statement through the statement head).
    python3 p8_scaling_a.py [GATE16_MAIN_DIR] [OUT_DIR]"""
import csv, glob, json, os, re, sys
import numpy as np
from scipy.optimize import curve_fit
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", "..")
rd = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "results", "gate16", "main"); od = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, "results", "gate31", "scaling"); os.makedirs(od, exist_ok=True)
cells = {c["id"]: c for c in json.load(open(os.path.join(ROOT, "results", "gate16", "cells.json")))["cells"] if c["axis"] == "AB"}
cost = {r["cell"]: r for r in csv.DictReader(open(os.path.join(ROOT, "results", "gate18", "cell_costs.csv")))}
P7B, NH = 7.61e9, 3147008; STEPS, BATCH = 129, 128
L = {}                                           # cell -> seeds x problems
for cid in cells:
    arr = [np.load(os.path.join(rd, "cell_%s_s%d_steps.npz" % (cid, s)))["l3"] for s in (0, 1, 2) if os.path.exists(os.path.join(rd, "cell_%s_s%d_steps.npz" % (cid, s)))]
    assert len(arr) == 3, cid; L[cid] = np.stack(arr)
ids = sorted(cells, key=lambda c: (cells[c]["problems"], cells[c]["kpos"])); NP = L[ids[0]].shape[1]
rows = []
for cid in ids:
    c = cells[cid]; k = c["kpos"]; T = float(cost[cid]["train_tokens"]); ext_full = 2 * P7B * T; ext_used = 0.64 * ext_full
    head = 6 * NH * STEPS * BATCH * (min(4, k) + 16 + 1)
    gpu_s = float(cost[cid]["total_s_7B"])
    rows.append(dict(cell=cid, problems=c["problems"], cap=k, pairs=c["pairs_pos"], tokens=T, flops_extract_full=ext_full, flops_extract_used=ext_used, flops_head=head, flops_total_full=ext_full + head, flops_total_used=ext_used + head,
                     gpu_seconds_7B=gpu_s, implied_flops_per_s=ext_full / float(cost[cid]["extract_s_7B"]), level3=float(np.nanmean(L[cid])), level3_sd_over_seeds=float(np.std([np.nanmean(s) for s in L[cid]], ddof=1))))
with open(os.path.join(od, "partA_cells.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); [w.writerow(r) for r in rows]
AX = {"problems": lambda r: r["problems"], "pairs": lambda r: r["pairs"], "tokens": lambda r: r["tokens"], "flops_extract_used": lambda r: r["flops_extract_used"], "flops_total_full": lambda r: r["flops_total_full"], "gpu_seconds_7B": lambda r: r["gpu_seconds_7B"]}
rng = np.random.default_rng(0); NB = 1000; boots = [rng.choice(NP, NP) for _ in range(NB)]
def fit(sel_cells, axis, idx=None):
    xs, ys = [], []
    for r in rows:
        if r["cell"] not in sel_cells: continue
        for s in range(3): v = L[r["cell"]][s]; ys.append(float(np.nanmean(v if idx is None else v[idx]))); xs.append(np.log2(AX[axis](r)))
    X = np.stack([np.ones(len(xs)), np.array(xs)], 1); b = np.linalg.lstsq(X, np.array(ys), rcond=None)[0]; res = np.array(ys) - X @ b
    return b, float(1 - res.var() / np.var(ys))
out = {}
allcells = {r["cell"] for r in rows}
for axis in AX:
    b0, r2 = fit(allcells, axis); bs = np.array([fit(allcells, axis, i)[0][1] for i in boots]); out["pooled_" + axis] = dict(slope_per_doubling=float(b0[1]), lo=float(np.percentile(bs, 2.5)), hi=float(np.percentile(bs, 97.5)), intercept=float(b0[0]), r2=r2)
for K in (1, 2, 4, 8, 16):
    sel = {r["cell"] for r in rows if r["cap"] == K}; b0, r2 = fit(sel, "problems"); bs = np.array([fit(sel, "problems", i)[0][1] for i in boots])
    out["problems_cap%d" % K] = dict(slope_per_doubling=float(b0[1]), lo=float(np.percentile(bs, 2.5)), hi=float(np.percentile(bs, 97.5)), r2=r2)
# the forms of the curve along each axis: leave-one-cell-out absolute error of the cell means, log against saturating
FORMS = {"log": (lambda x, a, b: a + b * np.log(x), [0.5, 0.02], (-np.inf, np.inf)), "saturating": (lambda x, a, b, c: a - b * np.exp(-x / c), [0.66, 0.1, 1.0], ([0.4, 0.0, 1e-3], [1.0, 1.0, 1e30]))}
for axis in AX:
    x = np.array([AX[axis](r) for r in rows], float); y = np.array([r["level3"] for r in rows]); sc = x.max(); err = {}
    for name, (fn, p0, bd) in FORMS.items():
        e = []
        for j in range(len(x)):
            tr = np.arange(len(x)) != j
            try:
                pp = list(p0); pp[-1] = pp[-1] * (sc if name == "saturating" else 1.0)
                bds = bd if name == "log" else ([bd[0][0], bd[0][1], bd[0][2] * sc], [bd[1][0], bd[1][1], 10 * sc])
                popt, _ = curve_fit(fn, x[tr], y[tr], p0=pp, bounds=bds, maxfev=20000); e.append(abs(float(fn(x[j], *popt)) - y[j]))
            except Exception: e.append(np.nan)
        err[name] = float(np.nanmean(e))
    out["pooled_" + axis]["loo_error"] = err
json.dump(out, open(os.path.join(od, "partA_fits.json"), "w"), indent=1)
print("cells:", len(rows), " held-out problems:", NP)
print("axis\tslope per doubling (95% interval)\tR2\tleave-one-cell-out error log / saturating")
for axis in AX: o = out["pooled_" + axis]; print("%s\t%+.4f (%+.4f to %+.4f)\t%.2f\t%.4f / %.4f" % (axis, o["slope_per_doubling"], o["lo"], o["hi"], o["r2"], o["loo_error"]["log"], o["loo_error"]["saturating"]))
for K in (1, 2, 4, 8, 16): o = out["problems_cap%d" % K]; print("problems, cap %d\t%+.4f (%+.4f to %+.4f)\t%.2f" % (K, o["slope_per_doubling"], o["lo"], o["hi"], o["r2"]))
print("FLOPs range of the cells: extraction (full) %.2e to %.2e; head %.2e to %.2e; implied FLOP/s %.2e to %.2e" % (min(r["flops_extract_full"] for r in rows), max(r["flops_extract_full"] for r in rows), min(r["flops_head"] for r in rows), max(r["flops_head"] for r in rows), min(r["implied_flops_per_s"] for r in rows), max(r["implied_flops_per_s"] for r in rows)))
print("head share of total FLOPs: %.2e to %.2e" % (min(r["flops_head"] / r["flops_total_full"] for r in rows), max(r["flops_head"] / r["flops_total_full"] for r in rows)))
