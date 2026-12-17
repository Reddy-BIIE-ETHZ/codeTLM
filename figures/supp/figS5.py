#!/usr/bin/env python3
"""Figure S5 (batch 3, redesign of 3 December 2026): scaling analyses of the pair ranker behind Figure 5 (training problems up to 5,808, split v2). 1 x 3, monochrome house style, 9.3 in wide (as S3), one axis per panel. The metric of Figure 5 is the pass-vs-fail accuracy (lineage-matched: pairs of a passing and a failing program of the same generator and temperature), shown here as "binder vs non-binder accuracy (%, same-LLM pairs)"; pairing programs of the same generator prevents style shortcuts. It is not retrieval R@1.
a: the problem-scaling curve of codeTLM (cap of 4 passing programs per problem, same-optimiser-steps mode, six rungs of 251 to 5,808 verified training problems, 95% intervals over held-out problems; source_data/P4/fig5_data.csv) overlaid with the three functional forms of gate 16 fitted to the six rungs with the bounds of gate16_analyse.py: logarithm a + b ln N, saturating exponential a - b exp(-N/c), power law of the error 1 - (a N^-b + c).
The legend gives the mean leave-one-rung-out error of each form over the five caps (log 0.37, saturating exponential 0.49, power law 0.32 percentage points; results/gate16/gate16_tables.md). The fitted curves are drawn for the figure; the audited numbers are the errors.
b: regression of the pass-vs-fail accuracy on ln V (total verified binders, the passing programs used) and ln N (distinct training problems), 30 scaling-grid runs; the audited slopes per ln unit (b = 0.0042 volume, d = 0.0046 problems at matched volume, same steps; -0.0022 and 0.0297, same epochs) times 100 ln 2 give percentage points per doubling (derived), with 95% intervals.
c: pass-vs-fail accuracy against the end-to-end compute of the cell (assay generation and testing, feature extraction, head training; 7B encoder, cap 4, six rungs; results/gate18); dashed = the log-linear trend of gate 18 (0.531 + 0.0089 ln of the cost in GPU-seconds; +0.0062 per doubling).
Source data: results/gate16/gate16_cells_results.csv, gate16_tables.md, results/gate18/gate18_tables.md, cost_curve.csv; every plotted value is in source_data/supp/figS5_data.csv.
    python3 figS5.py [OUT_PREFIX]"""
import os, re, sys, csv
import numpy as np
from scipy.optimize import curve_fit
import sfig_common as C
F = C.F; plt = C.plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(C.HERE, "final", "figS5")
FW, FH = 9.3, 3.20; AY, AH = 0.80, 1.65; TOP = AY + AH
cv = C.Canvas(FW, FH); fig = cv.fig; rows = []
G = "#8C8C8C"
def head(letter, x0, title, sub):
    cv.text(x0 - 0.62, TOP + 0.66, letter, fontsize=F.FS_LETTER, fontweight="bold", va="top", ha="left")
    cv.text(x0 - 0.30, TOP + 0.62, title, fontsize=F.FS_HEAD, va="top", ha="left")
    cv.text(x0 - 0.30, TOP + 0.40, sub, fontsize=F.FS_NOTE, style="italic", va="top", ha="left", linespacing=1.2)
# ------------------------------------------------------------ a
cells = {r["cell"]: r for r in csv.DictReader(open(os.path.join(C.ROOT, "results", "gate16", "gate16_cells_results.csv"))) if r["mode"] == "steps"}
ids = ["A250_K4", "A500_K4", "A1000_K4", "A2000_K4", "A4000_K4", "Aall_K4"]
x = np.array([float(cells[i]["problems"]) for i in ids]); y = np.array([float(cells[i]["level3"]) for i in ids]); lo = np.array([float(cells[i]["lo"]) for i in ids]); hi = np.array([float(cells[i]["hi"]) for i in ids])
FORMS = {"log": (lambda x, a, b: a + b * np.log(x), [0.5, 0.05], (-np.inf, np.inf)), "saturating": (lambda x, a, b, c: a - b * np.exp(-x / c), [0.66, 0.1, 1000.0], ([0.5, 0.0, 10.0], [1.0, 1.0, 1e5])), "power": (lambda x, a, b, c: 1 - (a * x ** (-b) + c), [1.0, 0.3, 0.3], ([0.0, 0.0, 0.0], [100.0, 3.0, 0.5]))}
LOO = {"log": 0.37, "saturating": 0.49, "power": 0.32}
STY = {"log": (F.INK, "-", "logarithm"), "saturating": (G, (0, (4, 2)), "saturating exponential"), "power": (F.INK, (0, (1, 1.5)), "power law")}
ax = cv.axes(0.95, AY, 2.10, AH); head("a", 0.95, "scaling curve with three fitted forms", "each form predicts a left-out rung\nwithin 0.32–0.49 points")
g = np.logspace(np.log10(251), np.log10(5808), 80)
for nm, (fn, p0, bd) in FORMS.items():
    popt, _ = curve_fit(fn, x, y, p0=p0, bounds=bd, maxfev=20000); col, ls, lab = STY[nm]
    ax.plot(g, 100 * fn(g, *popt), color=col, ls=ls, lw=1.1, zorder=2, label="%s (error %.2f)" % (lab, LOO[nm]))
    rows.append(["a", "fitted %s, parameters" % lab, "; ".join("%.5g" % p for p in popt), "fitted here to the six rungs with the bounds of gate16_analyse.py; mean leave-one-rung-out error %.4f (gate16_tables.md)" % (LOO[nm] / 100), "yes (curve)"])
for xi, yi, l, h in zip(x, y, lo, hi):
    ax.plot([xi, xi], [100 * l, 100 * h], color=F.INK, lw=0.8, zorder=3); ax.plot([xi], [100 * yi], marker="o", ms=4.6, mfc=F.INK, mec=F.INK, ls="none", zorder=4); rows.append(["a", "codeTLM, %d training problems (cap 4, 95%% interval %.3f to %.3f)" % (xi, l, h), "%.4f" % yi, "gate16_cells_results.csv (steps mode)", "yes"])
ax.set_xscale("log"); ax.set_xlim(200, 7500); ax.set_xticks([250, 500, 1000, 2000, 5000]); ax.set_xticklabels(["250", "500", "1,000", "2,000", "5,000"]); ax.minorticks_off(); ax.set_ylim(60, 66.6); ax.set_yticks([60, 62, 64, 66]); ax.set_yticklabels(["60%", "62%", "64%", "66%"]); ax.spines["left"].set_bounds(60, 66.6)
C.clean_axes(ax, "verified training problems", "binder vs non-binder accuracy\n(%, same-LLM pairs)"); ax.xaxis.label.set_fontsize(F.FS_NOTE + 0.4); ax.yaxis.label.set_fontsize(F.FS_NOTE + 0.4)
leg = ax.legend(loc="lower right", frameon=False, fontsize=F.FS_SMALL - 0.4, handlelength=2.4, labelspacing=0.25, borderaxespad=0.1, title="fitted form (mean error, points)", title_fontsize=F.FS_SMALL - 0.4); leg._legend_box.align = "left"
for l in ax.get_legend().get_title().get_children() if False else []: pass
# ------------------------------------------------------------ b
X2 = 3.95; ax = cv.axes(3.95, AY, 2.10, AH); head("b", X2, "problem diversity vs total binders", "joint regression across 30 scaling-grid runs\n(percentage-point gain per doubling)")
K = 100 * np.log(2)
GROUPS = [("matched training\nepochs", (-0.0022, -0.0036, -0.0007), (0.0297, 0.0261, 0.0334)), ("matched gradient\nsteps", (0.0042, 0.0023, 0.0060), (0.0046, 0.0016, 0.0077))]
for gi, (gname, bvol, dprob) in enumerate(GROUPS):
    for dx, (v, l, h), fc, lab in ((-0.2, dprob, F.INK, "distinct problems (fixed total binders)"), (0.2, bvol, F.WHITE, "total binders (fixed problem count)")):
        ax.bar(gi + dx, v * K, width=0.34, fc=fc, ec=F.INK, lw=0.8, zorder=2); ax.plot([gi + dx] * 2, [l * K, h * K], color=F.INK, lw=0.9, zorder=4)
        rows.append(["b", "%s: %s" % (gname.replace("\n", " "), lab), "%.3f points per doubling (95%% interval %.3f to %.3f); slope per ln unit %.4f" % (v * K, l * K, h * K, v), "gate16_tables.md slopes x 100 ln 2 (derived from the rounded slopes)", "yes"])
ax.axhline(0, color=F.CHANCE, lw=0.8, ls=(0, (3, 2)), zorder=3)
ax.set_xlim(-0.55, 1.55); ax.set_ylim(-0.5, 3.0); ax.set_yticks([-0.5, 0, 1, 2, 3]); ax.set_yticklabels(["−0.5", "0", "1", "2", "3"]); ax.spines["left"].set_bounds(-0.5, 3.0)
ax.set_xticks([0, 1]); ax.set_xticklabels([g[0] for g in GROUPS], fontsize=F.FS_SMALL); ax.tick_params(axis="x", length=0, pad=3)
C.clean_axes(ax, None, "accuracy gain per doubling\n(percentage points)"); ax.yaxis.label.set_fontsize(F.FS_NOTE + 0.4)
ax.legend(handles=[Patch(fc=F.INK, ec=F.INK, lw=0.7, label="distinct problems (fixed total binders)"), Patch(fc=F.WHITE, ec=F.INK, lw=0.8, label="total binders (fixed problem count)")], loc="upper right", bbox_to_anchor=(1.0, 0.99), frameon=False, fontsize=F.FS_SMALL - 1.0, handlelength=1.2, handleheight=0.65, labelspacing=0.25, borderaxespad=0)
# ------------------------------------------------------------ c
X3 = 6.95; ax = cv.axes(6.95, AY, 2.10, AH); head("c", X3, "scaling with total campaign compute", "99.8% assay testing (15–350 GPU-h); codeTLM\ntraining <0.8 GPU-h; chance = 50%")
cc = list(csv.DictReader(open(os.path.join(C.ROOT, "results", "gate18", "cost_curve.csv"))))
sel = [r for r in cc if r["encoder"] == "7B" and r["kpos"] == "4" and r["cneg"] == ""]; sel.sort(key=lambda r: int(r["problems"])); assert len(sel) == 6
cx = [float(r["total_gpu_s"]) / 3600 for r in sel]; cy = [float(r["level3"]) for r in sel]; lo = [float(r["lo"]) for r in sel]; hi = [float(r["hi"]) for r in sel]
for xx, yy, l, h, r in zip(cx, cy, lo, hi, sel):
    ax.plot([xx, xx], [l, h], color=F.INK, lw=0.8, zorder=2); rows.append(["c", "%s problems: GPU-hours / accuracy (95%% interval %.3f to %.3f)" % (r["problems"], l, h), "%.2f / %.4f" % (xx, yy), "gate18 cost_curve.csv (cap 4, 7B)", "yes"])
ax.plot(cx, cy, color=F.INK, lw=F.LW, marker="o", ms=4.4, mfc=F.INK, mec=F.INK, zorder=3)
gg = np.logspace(np.log10(12), np.log10(420), 50); ax.plot(gg, 0.531 + 0.0089 * np.log(gg * 3600), color=G, lw=0.9, ls=(0, (4, 2)), zorder=1)
rows.append(["c", "log-linear trend of gate 18: 0.531 + 0.0089 ln(cost in GPU-seconds)", "+0.0062 per doubling of the cost", "gate18_tables.md", "yes (dashed)"])
ax.set_xscale("log"); ax.set_xlim(11, 480); ax.set_xticks([15, 30, 60, 120, 240]); ax.set_xticklabels(["15", "30", "60", "120", "240"]); ax.minorticks_off(); ax.set_ylim(0.60, 0.666); ax.set_yticks([0.60, 0.62, 0.64, 0.66]); ax.set_yticklabels(["60%", "62%", "64%", "66%"]); ax.spines["left"].set_bounds(0.60, 0.666)
C.clean_axes(ax, "end-to-end assay + training\ncompute (GPU-hours)", "binder vs non-binder accuracy\n(%, same-LLM pairs)"); ax.xaxis.label.set_fontsize(F.FS_NOTE + 0.3); ax.yaxis.label.set_fontsize(F.FS_NOTE + 0.4)
ax.text(0.40, 0.04, "dashed: log-linear trend\n(+0.62 pts / doubling)", transform=ax.transAxes, fontsize=F.FS_NOTE, ha="left", va="bottom", color="#444444", linespacing=1.1)
C.write_csv(os.path.join(C.SD, "supp", "figS5_data.csv"), ["panel", "item", "value", "source", "plotted"], rows)
F.save(fig, out)
