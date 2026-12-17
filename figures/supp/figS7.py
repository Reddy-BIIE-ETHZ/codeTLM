#!/usr/bin/env python3
"""Figure S7 (batch 3, redesign of 4 December 2026): filter composition and frontier judge cascades behind Figure 7. 2 x 2, monochrome house style, one axis per panel.
a: binder enrichment factor (likelihood ratio: share of correct programs kept over share of failing programs kept) at the top 5% of the programs kept, for the stronger of two screens alone (white bar) and the two screens combined (black bar, 95% interval), five pairs on a linear axis: adding the 1-body LLM (codeTLM + Qwen-7B, consensus + Qwen-7B; redundant) and combining 2-body and assay screens (codeTLM + consensus, consensus + 2 sample tests, codeTLM + 2 sample tests; orthogonal).
The top-50% rows and the independent-product values (LR1 x LR2) are in source_data/supp/figS7_data.csv with plotted = ST4. 'Consensus' is the output consensus (execution agreement); '2 sample tests' the public sample tests (the first two tests of the suite). Pool of 1,150 problems (results/gate22/gate22_tables.md).
b: codeTLM pre-filter before frontier LLM judges: problems with a verified binder at the judge's first call when the judge scores only the top k of 112 candidates (k = 8, 16, 32, 64) or all 112 (100%), Opus 5.5 and Fable 5.2 (effort low, 300 problems; results/gate23/gate23_tables.md).
c: frontier judge specificity control on the first 100 problems: first-call success with the true target problem (black) and with another problem's statement (grey), Sonnet 5.5, Opus 5.5 and Fable 5.2; dashed line = random order (0.201). The target values are those of the same 100 problems (0.787, 0.844, 0.862).
d: cascade on a pool of 16 candidates per problem, the first 16 of the 112 programs in the order of the program-key hash (a nested random subset over the seven generator LLMs, not one model; effort high, 222 problems): problems with a verified binder at the first call for the judge on all 16, codeTLM top 8 then the judge (50% fewer judge calls) and the judge with codeTLM breaking ties, on a zoomed axis (80 to 100%); whiskers are Wilson 95% intervals of a proportion over 222 problems, computed for the figure (gate 23 reports paired changes with intervals, in the source data).
Source data: results/gate22/gate22_tables.md, results/gate23/gate23_tables.md; every plotted value is in source_data/supp/figS7_data.csv.
    python3 figS7.py [OUT_PREFIX]"""
import os, re, sys
import numpy as np
import sfig_common as C
F = C.F; plt = C.plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(C.HERE, "final", "figS7")
G = "#8C8C8C"
FW, FH = 7.2, 7.00
cv = C.Canvas(FW, FH); fig = cv.fig; rows = []
def hd(letter, x0, top, title, sub=None, lx=None):
    dy = 0.30 if sub else 0.0
    cv.text((x0 - 0.78) if lx is None else lx, top + 0.40 + dy, letter, fontsize=F.FS_LETTER, fontweight="bold", va="top", ha="left")
    cv.text((x0 - 0.45) if lx is None else lx + 0.33, top + 0.36 + dy, title, fontsize=F.FS_HEAD, va="top", ha="left", linespacing=1.15)
    if sub: cv.text((x0 - 0.45) if lx is None else lx + 0.33, top + 0.31, sub, fontsize=F.FS_NOTE, style="italic", va="top", ha="left", linespacing=1.2)
g22 = open(os.path.join(C.ROOT, "results", "gate22", "gate22_tables.md")).read()
T = {}
for l in g22.splitlines():
    m = re.match(r"\| (tlm and agreement|tlm and onebody|tlm and visible|agreement and onebody|agreement and visible) \| ([0-9.]+) \| ([0-9.]+) \| ([0-9.]+) \| ([0-9.]+) \| ([0-9.]+) \(([0-9.]+) to ([0-9.]+)\) \| ([0-9.]+) \| (\d+) \|", l)
    if m: T[(m.group(1), float(m.group(2)))] = tuple(float(m.group(i)) for i in range(3, 9))
NAME = {"tlm and agreement": "codeTLM +\noutput consensus", "tlm and onebody": "codeTLM +\nQwen-7B (1-body)", "tlm and visible": "codeTLM +\npublic sample tests", "agreement and onebody": "output consensus +\nQwen-7B (1-body)", "agreement and visible": "output consensus +\npublic sample tests"}
Q05 = ["tlm and onebody", "tlm and agreement", "tlm and visible", "agreement and onebody", "agreement and visible"]; Q50 = ["tlm and onebody", "tlm and agreement", "agreement and onebody"]
# ------------------------------------------------------------ a
AX, AW, AH, AY = 1.30, 2.90, 2.00, 3.95
ax = cv.axes(AX, AY, AW, AH); hd("a", AX, AY + AH, "orthogonal vs redundant primary screens", "binder enrichment of the top 5% kept")
PAIRS = [("tlm and onebody", "codeTLM\n+ Qwen-7B"), ("agreement and onebody", "consensus\n+ Qwen-7B"), ("tlm and agreement", "codeTLM\n+ consensus"), ("agreement and visible", "consensus\n+ 2 sample\ntests"), ("tlm and visible", "codeTLM\n+ 2 sample\ntests")]
XP = [0, 1.7, 3.7, 5.4, 7.1]
for x, (key, lab) in zip(XP, PAIRS):
    la, lb, prod, obs, lo, hi = T[(key, 0.05)]; strong = max(la, lb)
    ax.bar(x - 0.3, strong, width=0.5, fc=F.WHITE, ec=F.INK, lw=0.8, zorder=2); ax.bar(x + 0.3, obs, width=0.5, fc=F.INK, ec=F.INK, lw=0.8, zorder=2); ax.plot([x + 0.3] * 2, [lo, hi], color=F.INK, lw=0.8, zorder=4)
    ax.text(x - 0.3, strong + 0.3, "%.1f×" % strong, ha="center", va="bottom", fontsize=F.FS_SMALL - 1.0); ax.text(x + 0.3, hi + 0.3, "%.1f×" % obs, ha="center", va="bottom", fontsize=F.FS_SMALL - 1.0)
    for nm, v in (("stronger screen alone", strong), ("both screens combined (95%% interval %.2f to %.2f)" % (lo, hi), obs)): rows.append(["a", "%s, top 5%%, %s" % (lab.replace("\n", " "), nm), "%.2f" % v, "gate22_tables.md (LR a %.2f, LR b %.2f)" % (la, lb), "yes"])
    rows.append(["a", "%s, top 5%%, independent-assay product (LR1 x LR2)" % lab.replace("\n", " "), "%.2f" % prod, "gate22_tables.md", "ST4"])
for key, lab in (("tlm and onebody", "codeTLM + Qwen-7B"), ("tlm and agreement", "codeTLM + consensus"), ("agreement and onebody", "consensus + Qwen-7B")):
    la, lb, prod, obs, lo, hi = T[(key, 0.5)]
    for nm, v in (("stronger screen alone", max(la, lb)), ("independent-assay product (LR1 x LR2)", prod), ("both screens combined (95%% interval %.2f to %.2f)" % (lo, hi), obs)): rows.append(["a", "%s, top 50%%, %s" % (lab, nm), "%.2f" % v, "gate22_tables.md (LR a %.2f, LR b %.2f)" % (la, lb), "ST4"])
ax.set_xlim(-0.9, 8.0); ax.set_ylim(0, 31); ax.set_yticks([0, 7, 14, 21, 28]); ax.set_yticklabels(["0×", "7×", "14×", "21×", "28×"]); ax.spines["bottom"].set_visible(False)
ax.set_xticks(XP); ax.set_xticklabels([p[1] for p in PAIRS], fontsize=F.FS_SMALL - 0.7, linespacing=1.05); ax.tick_params(axis="x", length=0, pad=2)
C.clean_axes(ax, None, "binder enrichment factor\n(top 5% kept)"); ax.yaxis.label.set_fontsize(F.FS_NOTE + 0.4)
def bracket(ax, xa, xb, y, text):
    tr = ax.get_xaxis_transform(); ax.plot([xa, xa, xb, xb], [y + 0.03, y, y, y + 0.03], color=F.INK, lw=0.7, transform=tr, clip_on=False); ax.text((xa + xb) / 2, y - 0.03, text, transform=tr, ha="center", va="top", fontsize=F.FS_NOTE - 0.3)
bracket(ax, -0.7, 2.4, -0.34, "adding 1-body LLM\n(redundant)"); bracket(ax, 3.0, 7.8, -0.34, "combining 2-body / assay screens\n(orthogonal)")
ax.legend([Patch(fc=F.WHITE, ec=F.INK, lw=0.8), Patch(fc=F.INK, ec=F.INK, lw=0.8)], ["stronger screen alone", "both screens combined"], loc="upper left", bbox_to_anchor=(0.0, 1.0), frameon=False, fontsize=F.FS_SMALL - 0.4, handlelength=1.2, handleheight=0.65, labelspacing=0.22, borderaxespad=0)
# ------------------------------------------------------------ b
BX, BW = 5.15, 1.80
ax = cv.axes(BX, AY, BW, AH); hd("b", BX, AY + AH, "codeTLM pre-filter before LLM judge", "codeTLM ranks all 112 candidates;\njudge scores only the top k")
JB = {"Opus 5.5": ([0.797, 0.830, 0.853, 0.867, 0.845], F.INK, True), "Fable 5.2": ([0.770, 0.823, 0.850, 0.867, 0.872], G, False)}
for nm, (v, col, filled) in JB.items():
    ax.plot(range(5), [100 * x for x in v], color=col, lw=F.LW, marker="o", ms=4.4, mfc=col if filled else F.WHITE, mec=col, mew=0.9, zorder=3, label=nm)
    for k, x in zip((8, 16, 32, 64, 112), v): rows.append(["b", "%s, judge scores %s of 112 (%s)" % (nm, k, "codeTLM top k then judge" if k < 112 else "no pre-filter, judge on all 112"), "%.3f" % x, "gate23_tables.md (effort low, 300 problems)", "yes"])
ax.set_xlim(-0.4, 4.4); ax.set_xticks(range(5)); ax.set_xticklabels(["8\n(7%)", "16\n(14%)", "32\n(29%)", "64\n(57%)", "112\n(100%)"], fontsize=F.FS_SMALL - 0.4, linespacing=1.05); ax.set_ylim(50, 100); ax.set_yticks([50, 60, 70, 80, 90, 100]); ax.set_yticklabels(["50%", "60%", "70%", "80%", "90%", "100%"])
C.clean_axes(ax, "candidates scored by LLM judge\n(% of 112-program pool)", "problems with a verified\nbinder at 1st call (%)"); ax.xaxis.label.set_fontsize(F.FS_NOTE + 0.2); ax.yaxis.label.set_fontsize(F.FS_NOTE + 0.3)
ax.legend([Line2D([0], [0], color=F.INK, lw=F.LW, marker="o", ms=4.2), Line2D([0], [0], color=G, lw=F.LW, marker="o", ms=4.2, mfc=F.WHITE, mec=G, mew=0.9)], ["Opus 5.5", "Fable 5.2"], loc="lower right", frameon=False, fontsize=F.FS_SMALL - 0.3, handlelength=2.4, labelspacing=0.25, borderaxespad=0.1)
# ------------------------------------------------------------ c
YB, H = 0.80, 1.50
ax = cv.axes(1.30, YB, 2.25, H); hd("c", 1.30, YB + H, "frontier judge specificity control", "first 100 problems; true target problem vs unrelated problem")
JC = [("Sonnet 5.5", 0.787, 0.179), ("Opus 5.5", 0.844, 0.192), ("Fable 5.2", 0.862, 0.189)]
for i, (nm, t, u) in enumerate(JC):
    for dx, v, fc in ((-0.19, t, F.INK), (0.19, u, G)):
        ax.bar(i + dx, 100 * v, width=0.36, fc=fc, ec=F.INK, lw=0.8, zorder=2); ax.text(i + dx, 100 * v + 2, "%.1f%%" % (100 * v), ha="center", va="bottom", fontsize=F.FS_SMALL - 0.3)
    rows.append(["c", "%s, true target problem (first 100 problems)" % nm, "%.3f" % t, "gate23_tables.md", "yes"]); rows.append(["c", "%s, unrelated problem (first 100 problems)" % nm, "%.3f" % u, "gate23_tables.md", "yes"])
ax.axhline(20.1, color=F.CHANCE, lw=0.8, ls=(0, (3, 2)), zorder=3); rows.append(["c", "random order, first-call success", "0.201", "gate23_tables.md", "yes (dashed)"])
ax.set_xlim(-0.55, 2.65); ax.set_ylim(0, 118); ax.set_yticks([0, 25, 50, 75, 100]); ax.set_yticklabels(["0%", "25%", "50%", "75%", "100%"]); ax.spines["bottom"].set_visible(False)
ax.set_xticks(range(3)); ax.set_xticklabels([j[0] for j in JC], fontsize=F.FS_SMALL); ax.tick_params(axis="x", length=0, pad=3); C.clean_axes(ax, None, "problems with a verified\nbinder at 1st call (%)"); ax.yaxis.label.set_fontsize(F.FS_NOTE + 0.3)
ax.legend(handles=[Patch(fc=F.INK, ec=F.INK, lw=0.7, label="true target problem"), Patch(fc=G, ec=F.INK, lw=0.7, label="unrelated problem"), Line2D([0], [0], color=F.CHANCE, lw=0.8, ls=(0, (3, 2)), label="random order (20.1%)")], loc="upper left", bbox_to_anchor=(-0.02, 1.03), ncol=2, columnspacing=0.8, handlelength=2.6, handleheight=0.65, frameon=False, fontsize=F.FS_SMALL - 0.7, labelspacing=0.2, borderaxespad=0)
# ------------------------------------------------------------ d
DX = 5.15
ax = cv.axes(DX, YB, 1.80, H); hd("d", DX, YB + H, "cascade on a 16-of-112 candidate pool", "16 candidates drawn by program-key hash; 222 held-out\nproblems; 95% Wilson intervals")
PD = {"Sonnet 5.5": (0.930, 0.925, 0.946), "Opus 5.5": (0.934, 0.923, 0.946), "Fable 5.2": (0.928, 0.918, 0.946)}
def wilson(p, n, z=1.96):
    d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d; return c - h, c + h
ARR = ["judge alone (all 16)", "codeTLM top-8 → judge (50% fewer calls)", "judge + codeTLM tie-break"]; FILL = [F.WHITE, G, F.INK]
for i, (nm, vals) in enumerate(PD.items()):
    for k, (v, fc, a) in enumerate(zip(vals, FILL, ARR)):
        xk = i + (k - 1) * 0.27; lo, hi = wilson(v, 222); ax.bar(xk, 100 * v - 80, bottom=80, width=0.25, fc=fc, ec=F.INK, lw=0.8, zorder=2); ax.plot([xk, xk], [100 * lo, 100 * hi], color=F.INK, lw=0.8, zorder=4)
        rows.append(["d", "%s, %s (Wilson 95%% interval %.3f to %.3f, derived)" % (nm, a, lo, hi), "%.3f" % v, "gate23_tables.md (effort high, pool 16, 222 problems)", "yes"])
ax.set_xlim(-0.55, 2.55); ax.set_ylim(80, 105); ax.set_yticks([80, 85, 90, 95, 100]); ax.set_yticklabels(["80%", "85%", "90%", "95%", "100%"]); ax.spines["bottom"].set_visible(False)
ax.set_xticks(range(3)); ax.set_xticklabels(list(PD), fontsize=F.FS_SMALL); ax.tick_params(axis="x", length=0, pad=3); C.clean_axes(ax, None, "problems with a verified\nbinder at 1st call (%)"); ax.yaxis.label.set_fontsize(F.FS_NOTE + 0.3)
ax.legend(handles=[Patch(fc=fc, ec=F.INK, lw=0.7, label=a) for fc, a in zip(FILL, ARR)], loc="upper left", bbox_to_anchor=(-0.02, 1.03), handlelength=1.2, handleheight=0.65, frameon=False, fontsize=F.FS_SMALL - 0.6, labelspacing=0.2, borderaxespad=0)
C.write_csv(os.path.join(C.SD, "supp", "figS7_data.csv"), ["panel", "item", "value", "source", "plotted"], rows)
F.save(fig, out)
