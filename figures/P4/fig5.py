#!/usr/bin/env python3
"""Figure 5 (package P4, audit A3; 1 December 2026, draft 2): three panels on one y axis (pass-vs-fail accuracy, lineage-matched, 0.50 to 0.68, chance 0.50 dashed), monochrome circles and thin lines.
The decoder panels of draft 1 moved to Figure 9.
a: diversity, verified training problems (gate 16 of P4, results/gate16/gate16_tables.md, first table): caps of 1, 4 and 16 passing programs per problem (caps 2 and 8 are in the source data); dotted line = frozen Qwen-7B without training (reference arm of gate 13, 0.568).
b: the same cells against the total number of verified training programs (passing programs used, the 'pairs' column of gate 16 = pairs_pos of gate 15), log scale: diversity against volume.
c: germline scale, frozen encoder parameters (1.5B, 7B, 32B; log10 axis): no training, codeTLM at 251 and at 5,808 problems (gate 17, results/gate17/gate17_tables.md; cap 4; the 7B value without training is the reference arm of gate 13, 0.568, 95% 0.555 to 0.581); the 1,000 and 4,000 problem rows are in the source data with plotted=no.
Intervals are 95% intervals over the held-out problems. Source data: source_data/P4/fig5_data.csv.   python3 fig5.py [OUT_PREFIX]"""
import csv, math, os, re, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import figure_style as F
F.setup()
import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", "..")
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "final", "fig5")
GREY = "#8C8C8C"
num = lambda s: tuple(float(v) for v in re.findall(r"-?\d+\.\d+", s)[:3])
# ---- gate 16: first table, cells A{n}_K{k}: problems, pairs (passing programs used), level 3 with 95% interval
g16 = open(os.path.join(ROOT, "results", "gate16", "gate16_tables.md")).read().split("\n## ")[1].split("\n"); C = {}
for l in g16:
    m = re.match(r"\| A(\w+)_K(\d+) \| (\d+) \| (\d+) \| (\d) \| ([^|]+)\|", l)
    if m: C[(int(m.group(3)), int(m.group(2)))] = (int(m.group(4)),) + num(m.group(6))      # (programs, value, lo, hi)
NS = sorted({k[0] for k in C}); KS = sorted({k[1] for k in C}); PLOT_K = (1, 4, 16)
# ---- gate 17
g17 = open(os.path.join(ROOT, "results", "gate17", "gate17_tables.md")).read().split("\n## ")[1].split("\n"); E = {}
for l in g17:
    if l.startswith("| 1.5B") or l.startswith("| 7B") or l.startswith("| 32B"):
        c = [x.strip() for x in l.strip("|").split("|")]; E[c[0].split()[0]] = {"none": (float(c[1]),) if re.match(r"^\d", c[1]) else None, "pts": [num(c[i]) for i in (2, 3, 4, 5)]}
E["7B"]["none"] = (0.568, 0.555, 0.581); NE = [251, 1000, 4000, 5808]; FROZEN7B = 0.568
FW, FH = 7.3, 2.45
fig = plt.figure(figsize=(FW, FH)); rows = []
YL, YT = (0.50, 0.68), [0.50, 0.55, 0.60, 0.65]
def mk(x0, letter, head, xlabel, xticks, xlabels, xlim, ylabel=None):
    y0, h, w = 0.62, 1.38, 1.62
    ax = fig.add_axes([x0 / FW, y0 / FH, w / FW, h / FH]); ax.set_xlim(*xlim); ax.set_ylim(*YL); ax.set_yticks(YT); ax.set_yticklabels(["%.2f" % v for v in YT], fontsize=F.FS_TICK)
    ax.set_xticks(xticks); ax.set_xticklabels(xlabels, fontsize=F.FS_TICK - 0.6); ax.set_xlabel(xlabel, fontsize=F.FS_LABEL, labelpad=2)
    if ylabel: ax.set_ylabel(ylabel, fontsize=F.FS_LABEL)
    ax.spines["bottom"].set_position(("outward", 4)); ax.axhline(0.50, color=F.CHANCE, lw=0.7, ls=(0, (3, 2)), zorder=0)
    ax.xaxis.set_label_coords(0.5, -0.31)
    fig.text((x0 - 0.62) / FW, (y0 + h + 0.36) / FH, letter, fontsize=F.FS_LETTER, fontweight="bold", va="top", ha="left")
    fig.text((x0 - 0.30) / FW, (y0 + h + 0.10) / FH, head, fontsize=F.FS_LABEL, va="bottom", ha="left", linespacing=1.15)
    return ax
def line(ax, xs, ys, fill, lo=None, hi=None, ms=4.4, cap=0.04, intervals=True):
    ax.plot(xs, ys, color=GREY if fill == F.WHITE else F.CHANCE, lw=0.8, zorder=2)
    for i, (x, y) in enumerate(zip(xs, ys)):
        if intervals and lo is not None and hi[i] > lo[i]:
            ax.plot([x, x], [lo[i], hi[i]], color=F.INK, lw=0.7, zorder=3)
            for v in (lo[i], hi[i]): ax.plot([x - cap, x + cap], [v, v], color=F.INK, lw=0.7, zorder=3)
        ax.plot([x], [y], marker="o", ms=ms, mfc=fill, mec=F.INK, mew=0.8, ls="none", zorder=4, clip_on=False)
FILL = {1: F.WHITE, 4: GREY, 16: F.INK}
L2 = math.log2; L10 = math.log10
# ---------------------------------------------------------------- a
X0 = 0.85
ax = mk(X0, "a", "diversity:\nverified training problems", "verified training problems", [L2(n) for n in (251, 500, 1000, 2000, 5808)], ["251", "500", "1,000", "2,000", "5,808"], (L2(251) - 0.3, L2(5808) + 0.3), "pass-vs-fail accuracy\n(lineage-matched)")
ax.axhline(FROZEN7B, color=F.CHANCE, lw=0.7, ls=(0, (1, 1.6)), zorder=0)
ax.text(L2(251) - 0.2, FROZEN7B + 0.004, "frozen Qwen-7B, no training", fontsize=F.FS_SMALL, ha="left", va="bottom")
ends = {}
for k in PLOT_K:
    xs = [L2(n) for n in NS]; ys = [C[(n, k)][1] for n in NS]
    line(ax, xs, ys, FILL[k], intervals=False, ms=3.8); ends[k] = (xs[-1], ys[-1])
    if k in (1, 16):                                  # 95% interval at the first and last number of problems of the two extreme caps
        for j in ((0,) if k == 1 else (-1,)):
            dx = -0.14 if k == 1 else 0.14; lo, hi = C[(NS[j], k)][2], C[(NS[j], k)][3]; col = GREY if k == 1 else F.INK
            ax.plot([xs[j] + dx] * 2, [lo, hi], color=col, lw=0.8, zorder=1)
            for v in (lo, hi): ax.plot([xs[j] + dx - 0.045, xs[j] + dx + 0.045], [v, v], color=col, lw=0.8, zorder=1)
lx0 = L2(251) - 0.05
ax.text(lx0, 0.545, "programs per problem", fontsize=F.FS_SMALL, style="italic", ha="left", va="center")
for i, k in enumerate((1, 4, 16)):
    x = lx0 + 0.20 + i * 1.25; ax.plot([x], [0.527], marker="o", ms=3.8, mfc=FILL[k], mec=F.INK, mew=0.8, ls="none", clip_on=False); ax.text(x + 0.2, 0.527, str(k), fontsize=F.FS_NOTE, ha="left", va="center")
for k in KS:
    for n in NS: rows.append(["a", "cap %d" % k, n, C[(n, k)][0], "%.4f" % C[(n, k)][1], "%.4f" % C[(n, k)][2], "%.4f" % C[(n, k)][3], "yes" if k in PLOT_K else "no", "gate16"])
rows.append(["a", "frozen Qwen-7B, no training", 0, "", "0.5680", "0.5550", "0.5810", "yes (dotted line)", "gate13 reference arm"])
# ---------------------------------------------------------------- b
X1 = X0 + 1.62 + 0.80
ax = mk(X1, "b", "diversity vs volume:\ntotal verified training programs", "verified training programs (log scale)", [L10(250), 3, 4, L10(60000)], ["250", "1,000", "10,000", "60,000"], (L10(190), L10(61514) + 0.12))
ax.axhline(FROZEN7B, color=F.CHANCE, lw=0.7, ls=(0, (1, 1.6)), zorder=0)
for k in PLOT_K:
    xs = [L10(C[(n, k)][0]) for n in NS]; ys = [C[(n, k)][1] for n in NS]
    line(ax, xs, ys, FILL[k], intervals=False, ms=3.8)
for k in KS:
    for n in NS: rows.append(["b", "cap %d" % k, n, C[(n, k)][0], "%.4f" % C[(n, k)][1], "%.4f" % C[(n, k)][2], "%.4f" % C[(n, k)][3], "yes" if k in PLOT_K else "no", "gate16; x = programs"])
# ---------------------------------------------------------------- c
X2 = X1 + 1.62 + 0.80
PAR = {"1.5B": 1.5e9, "7B": 7e9, "32B": 32e9}; xp = {k: L10(v) for k, v in PAR.items()}
ax = mk(X2, "c", "germline scale:\nfrozen encoder parameters", "frozen encoder parameters", [xp[k] for k in PAR], list(PAR), (xp["1.5B"] - 0.22, xp["32B"] + 0.22))
SER = [("no training (frozen encoder)", F.WHITE, "none"), ("codeTLM, 251 problems", GREY, 0), ("codeTLM, 5,808 problems", F.INK, 3)]
for name, fill, key in SER:
    ys, lo, hi = [], [], []
    for enc in PAR:
        v = E[enc]["none"] if key == "none" else E[enc]["pts"][key]; ys.append(v[0]); lo.append(v[1] if len(v) > 1 else v[0]); hi.append(v[2] if len(v) > 1 else v[0])
    line(ax, [xp[k] for k in PAR], ys, fill, lo, hi, ms=4.0, cap=0.045)
for i, (name, fill, key) in enumerate(SER):
    y = 0.540 - 0.0155 * i; ax.plot([xp["1.5B"] + 0.40], [y], marker="o", ms=3.8, mfc=fill, mec=F.INK, mew=0.8, ls="none", clip_on=False); ax.text(xp["1.5B"] + 0.47, y, name, fontsize=F.FS_SMALL, ha="left", va="center")
for enc in PAR:
    n = E[enc]["none"]; rows.append(["c", "no training (frozen encoder)", 0, "", int(PAR[enc]), "%.4f" % n[0], "%.4f" % (n[1] if len(n) > 1 else n[0]), "%.4f" % (n[2] if len(n) > 1 else n[0]), "yes", "gate17 (7B: gate13 reference arm; 1.5B and 32B: no interval)"])
    for idx, nn in enumerate(NE):
        pnt = E[enc]["pts"][idx]; rows.append(["c", "codeTLM, %s problems" % format(nn, ","), nn, "", int(PAR[enc]), "%.4f" % pnt[0], "%.4f" % pnt[1], "%.4f" % pnt[2], "yes" if nn in (251, 5808) else "no", "gate17, cap 4; 3 seeds"])
with open(os.path.join(ROOT, "source_data", "P4", "fig5_data.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["panel", "series", "problems", "programs", "encoder_params", "value", "lo", "hi", "plotted", "source"]); w.writerows([r[:4] + [""] + r[4:] if len(r) == 9 else r for r in rows])
F.save(fig, out)
