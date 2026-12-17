#!/usr/bin/env python3
"""Figure 3 (package P2, 1 December 2026, fourth draft): a 2 x 2 grid, one y axis per panel scaled to its range, solid fills only (no hatching).
White = frozen Qwen2.5-Coder-7B (no training), black = trained codeTLM, grey = trained codeTLM with another problem as the query (unrelated problem; the frozen unrelated-problem bar stays white); thin black outlines, a thin vertical 95% interval at each bar tip, dashed chance lines.
a: partner retrieval across problems, R@1: problem to program and program to problem among 512 held-out problems, problem to program among the 20 nearest problems. b: same-problem R@1 (all candidates), true and unrelated problem.
c: pass-vs-fail accuracy over all failing programs, true and unrelated problem. d: pass-vs-fail accuracy, lineage-matched (same generator and temperature, wrong-answer programs only), true and unrelated problem.
Values: gate 10 (results/gate10/final_results.json, held-out problems, epoch 3; trained = mean of three seeds, interval = bootstrap 95% over problems of seed 0; frozen = the no-training baseline with its interval); matched pairwise accuracy: gate 17 (7B, 5,808 problems: 0.652, 0.639 to 0.664; no training 0.568, interval from gate 13 ref_frozen 0.555 to 0.581)
and gate 13 for the unrelated-problem control of the matched pairwise accuracy ('shuffled level 3': full model 0.596, 0.587 to 0.606; frozen 0.492, 0.478 to 0.505). Everything that gate 10 measured and the figure does not draw (R@5, the pairwise accuracy among the 20 nearest problems) is in source_data/P2/fig3_data.csv with plotted = no.
    python3 fig3.py [OUT_PREFIX]"""
import csv, json, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import figure_style as F
F.setup()
import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", "..")
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "final", "fig3")
D = json.load(open(os.path.join(ROOT, "results", "gate10", "final_results.json"))); S = [D["seeds"][str(s)] for s in range(3)]
GREY = "#8C8C8C"
def trained(block, key): v = [s[block][key] for s in S]; return float(np.mean([x[0] for x in v])), v[0][1], v[0][2], [x[0] for x in v]
def frozen(block, key): v = D["baseline_no_training"][block][key]; return tuple(v)
RAND = S[0]["ood"]["random"]; NEAR_CH = S[0]["ood"]["near_random_r1"]
L3 = {"frozen": (0.568, 0.555, 0.581), "trained": (0.652, 0.639, 0.664, None)}; L3W = {"frozen": (0.492, 0.478, 0.505), "trained": (0.596, 0.587, 0.606, None)}
def g10(block, key): return frozen(block, key), trained(block, key)
V = {"p2a_512": g10("ood", "p2a_easy_r1") + (RAND["easy_or_a2p_r1"],), "a2p_512": g10("ood", "a2p_r1") + (RAND["easy_or_a2p_r1"],), "p2a_near": g10("ood", "p2a_near_r1") + (NEAR_CH,),
     "hard_true": g10("ood", "p2a_hard_r1") + (RAND["hard_r1"],), "hard_wrong": g10("ood_shuffled", "p2a_hard_r1") + (RAND["hard_r1"],),
     "pair_true": g10("ood", "p2a_hard_pair") + (0.5,), "pair_wrong": g10("ood_shuffled", "p2a_hard_pair") + (0.5,),
     "l3_true": (L3["frozen"], L3["trained"], 0.5), "l3_wrong": (L3W["frozen"], L3W["trained"], 0.5)}
csvrows = []
def rec(panel, label, plotted, fz, tr, ch, anchor, src):
    csvrows.append([panel, label, src, plotted, "%.5f" % ch, "%.4f" % fz[0], "%.4f" % fz[1], "%.4f" % fz[2], "%.4f" % tr[0], "%.4f" % tr[1], "%.4f" % tr[2], ";".join("%.4f" % x for x in tr[3]) if len(tr) > 3 and tr[3] else "", "anchor %.2f" % anchor])
FW, FH = 7.2, 5.55
fig = plt.figure(figsize=(FW, FH))
BW = 0.38
def pair(ax, x, fz, tr, ch, anchor, wrong=False):
    for dx, (v, lo, hi), fc in ((-BW / 2, fz[:3], F.WHITE), (BW / 2, tr[:3], F.INK)):
        ax.bar(x + dx, v - anchor, bottom=anchor, width=BW, facecolor=fc, edgecolor=F.INK, linewidth=0.8, zorder=2)
        c = x + dx; ax.plot([c, c], [lo, hi], color=F.INK, lw=0.8, zorder=4); ax.plot([c - 0.06, c + 0.06], [lo, lo], color=F.INK, lw=0.8, zorder=4); ax.plot([c - 0.06, c + 0.06], [hi, hi], color=F.INK, lw=0.8, zorder=4)
    if abs(ch - anchor) > 1e-9: ax.plot([x - BW, x], [ch, ch], color=F.CHANCE, lw=1.2, ls=(0, (2, 1.2)), zorder=5); ax.plot([x, x + BW], [ch, ch], color="#E0E0E0", lw=1.2, ls=(0, (2, 1.2)), zorder=5)      # dark dashes over the white bar, light dashes over the black one
def panel(rect, letter, title, xs, xlabels, ylim, yticks, ylabel, anchor, sub=None, spine_lo=None):
    x0, y0, w, h = rect; ax = fig.add_axes([x0 / FW, y0 / FH, w / FW, h / FH]); ax.set_ylim(*ylim); ax.set_xlim(min(xs) - 0.65, max(xs) + 0.65)
    ax.set_yticks(yticks); ax.set_yticklabels([("%g" % v) for v in yticks], fontsize=F.FS_TICK); ax.set_xticks(xs); ax.set_xticklabels(xlabels, fontsize=F.FS_TICK); ax.tick_params(axis="x", length=0, pad=3)
    ax.spines["bottom"].set_visible(False); ax.set_ylabel(ylabel, fontsize=F.FS_LABEL)
    if anchor == 0.0: ax.axhline(0, color=F.INK, lw=0.8, zorder=1)
    else: ax.axhline(anchor, color=F.CHANCE, lw=0.9, ls=(0, (3, 2)), zorder=1); ax.spines["left"].set_bounds(anchor, yticks[-1])
    fig.text((x0 - 0.62) / FW, (y0 + h + 0.46) / FH, letter, fontsize=F.FS_LETTER, fontweight="bold", va="top", ha="left")
    fig.text((x0 - 0.30) / FW, (y0 + h + 0.42) / FH, title, fontsize=F.FS_HEAD, va="top", ha="left")
    if sub: fig.text((x0 - 0.30) / FW, (y0 + h + 0.26) / FH, sub, fontsize=F.FS_NOTE, style="italic", va="top", ha="left")
    return ax
PW, PH = 2.55, 1.45; X1, X2 = 0.95, 4.55; YB, YT = 0.85, 3.75
# a
axa = panel([X1, YT, PW, PH], "a", "partner retrieval across problems (R@1)", [0, 1, 2.25], ["problem →\nprogram", "program →\nproblem", "problem →\nprogram"], (0, 1.0), [0, 0.25, 0.5, 0.75, 1.0], "fraction retrieved (R@1)", 0.0)
for x, k, lab, src in ((0, "p2a_512", "among 512 problems, problem to program, R@1", "ood:p2a_easy_r1"), (1, "a2p_512", "among 512 problems, program to problem, R@1", "ood:a2p_r1"), (2.25, "p2a_near", "among 20 nearest problems, problem to program, R@1", "ood:p2a_near_r1")):
    fz, tr, ch = V[k]; pair(axa, x, fz, tr, ch, 0.0); rec("a", lab, "yes", fz, tr, ch, 0.0, src)
for lab, key, src in (("among 512 problems, problem to program, R@5", "p2a_easy_r5", "ood:p2a_easy_r5"), ("among 512 problems, program to problem, R@5", "a2p_r5", "ood:a2p_r5")):
    fz, tr = g10("ood", key); rec("a", lab, "no", fz, tr, RAND["r5"], 0.0, src)
fz, tr = g10("ood", "p2a_near_pair"); rec("a", "among 20 nearest problems, pairwise accuracy", "no", fz, tr, 0.5, 0.5, "ood:p2a_near_pair")
def span(ax, xa, xb, y, text, rule=True):
    bb = ax.get_position(); x0, x1 = ax.get_xlim(); X = lambda xd: (bb.x0 + (xd - x0) / (x1 - x0) * bb.width)
    if rule: fig.add_artist(plt.Line2D([X(xa), X(xb)], [y + 0.015, y + 0.015], color=F.STEM, lw=0.7, transform=fig.transFigure))
    fig.text((X(xa) + X(xb)) / 2, y, text, ha="center", va="top", fontsize=F.FS_NOTE + 0.4)
ya = (YT - 0.40) / FH
span(axa, -0.45, 1.45, ya, "among 512 problems"); span(axa, 1.8, 2.7, ya, "among 20 nearest")
# b
axb = panel([X2, YT, PW, PH], "b", "within one problem: top-ranked candidate (R@1)", [0, 1.1], ["target\nproblem", "unrelated\nproblem"], (0, 0.25), [0, 0.05, 0.10, 0.15, 0.20, 0.25], "fraction retrieved (R@1)", 0.0)
for x, k, lab, wr, src in ((0, "hard_true", "same-problem R@1 (all candidates), target problem", False, "ood:p2a_hard_r1"), (1.1, "hard_wrong", "same-problem R@1 (all candidates), unrelated problem", True, "ood_shuffled:p2a_hard_r1")):
    fz, tr, ch = V[k]; pair(axb, x, fz, tr, ch, 0.0, wrong=wr); rec("b", lab, "yes", fz, tr, ch, 0.0, src)
# c
axc = panel([X1, YB, PW, PH], "c", "within one problem: pass-vs-fail, all failing programs", [0, 1.1], ["target\nproblem", "unrelated\nproblem"], (0.475, 0.90), [0.5, 0.6, 0.7, 0.8, 0.9], "pass-vs-fail accuracy", 0.5)
for x, k, lab, wr, src in ((0, "pair_true", "pass-vs-fail accuracy, all failing programs, target problem", False, "ood:p2a_hard_pair"), (1.1, "pair_wrong", "pass-vs-fail accuracy, all failing programs, unrelated problem", True, "ood_shuffled:p2a_hard_pair")):
    fz, tr, ch = V[k]; pair(axc, x, fz, tr, ch, 0.5, wrong=wr); rec("c", lab, "yes", fz, tr, ch, 0.5, src)
# d
axd = panel([X2, YB, PW, PH], "d", "within one problem: pass-vs-fail, lineage-matched", [0, 1.1], ["target\nproblem", "unrelated\nproblem"], (0.475, 0.70), [0.5, 0.55, 0.6, 0.65, 0.7], "pass-vs-fail accuracy", 0.5, sub="same generator and temperature, wrong-answer programs only")
for x, k, lab, wr, src in ((0, "l3_true", "pass-vs-fail accuracy, lineage-matched, target problem", False, "gate17 (7B, 5,808 problems) and gate13 ref_frozen"), (1.1, "l3_wrong", "pass-vs-fail accuracy, lineage-matched, unrelated problem", True, "gate13 shuffled level 3 (full model, ref_frozen)")):
    fz, tr, ch = V[k]; pair(axd, x, fz, tr, ch, 0.5, wrong=wr); rec("d", lab, "yes", fz, tr, ch, 0.5, src)
# one compact legend above the grid
ky = (YT + PH + 0.11) / FH
def sw(x, fc, label):
    fig.add_artist(plt.Rectangle((x, ky - 0.0065), 0.012, 0.013, transform=fig.transFigure, facecolor=fc, edgecolor=F.INK, lw=0.8)); fig.text(x + 0.020, ky, label, fontsize=5.6, va="center")
lx = X1 / FW - 0.10
sw(lx + 0.10, F.WHITE, "frozen Qwen2.5-Coder-7B"); sw(lx + 0.30, F.INK, "trained codeTLM")
fig.add_artist(plt.Line2D([lx + 0.43, lx + 0.455], [ky, ky], color=F.CHANCE, lw=0.9, ls=(0, (2, 1.5)), transform=fig.transFigure)); fig.text(lx + 0.461, ky, "chance", fontsize=5.6, va="center")
with open(os.path.join(ROOT, "source_data", "P2", "fig3_data.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["panel", "row", "source_metric", "plotted", "chance", "frozen", "frozen_ci_lo", "frozen_ci_hi", "trained", "trained_ci_lo", "trained_ci_hi", "trained_seeds", "bar_anchor"]); w.writerows(csvrows)
F.save(fig, out)
