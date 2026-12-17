#!/usr/bin/env python3
"""Figure S6 (batch 3, redesign of 3 December 2026): virtual screening, sensitivity and controls behind Figure 6. 2 x 2, monochrome house style, one axis per panel.
a: problems with a verified binder (a correct program) within the first k full test-suite evaluations, pool of 112 candidates per problem (7 LLMs x 16 programs), among the 1,150 held-out problems that have at least one binder; without any test run (random order, output consensus on unlabelled probes, codeTLM score) and after the programs passed the two visible example tests (the first two tests of the suite, rule A of DEFINITIONS.md): visible examples only, + output consensus, + consensus + codeTLM (gate 21, results/gate21/gate21_curves.csv; codeTLM = seed 0). 'Output consensus' is the execution agreement of gate 19 (programs grouped by the vector of output hashes on the visible and 20 generated inputs; no expected outputs).
b: test-suite runs per verified binder against the binder prevalence of the candidate pool, unscreened (closed form 1 / prevalence) against the top 5% by codeTLM score (measured true-positive rate 0.147, false-positive rate 0.030, enrichment / likelihood ratio 4.88). The point at 20% is measured; the others apply the same likelihood ratio at lower prevalence: runs per binder = (prevalence x 0.147 + (1 - prevalence) x 0.030) / (prevalence x 0.147) (gate 21 projection table; the constancy of the likelihood ratio is the assumption, stated here and in the caption).
c: mean codeTLM cosine similarity between problem and program (seed 0, held-out problems) by kind of candidate: verified binders, failing candidates of the same problem, candidates of unrelated problems (20 per problem), shuffled-token decoys (one per problem); gate 19 and 22. The within-problem AUC of verified binders against failing candidates is 0.837. Only the means were audited, so no interval is drawn.
d: as a for a pool of 16 candidates per problem: the first 16 of the 112 programs in the order of blake2b-4(p5pool|program key), a nested random subset over the seven generator LLMs, not one model (DEFINITIONS.md of P5, gate 19); 838 problems with at least one binder; line styles as in a.
Source data: results/gate21/gate21_curves.csv, gate21_tables.md, gate22_tables.md; every plotted value is in source_data/supp/figS6_data.csv.
    python3 figS6.py [OUT_PREFIX]"""
import os, sys, csv
import numpy as np
import sfig_common as C
F = C.F; plt = C.plt
from matplotlib.lines import Line2D
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(C.HERE, "final", "figS6")
FW, FH = 7.2, 5.75
cv = C.Canvas(FW, FH); fig = cv.fig; rows = []
X1, X2, W1, W2 = 0.95, 4.65, 2.60, 2.30; H = 1.50; YB, YT = 0.80, 3.75
def hd(letter, x0, top, title, sub=None, nsub=1):
    dy = (0.20 + 0.11 * nsub) if sub else 0.0
    cv.text(x0 - 0.78, top + 0.66 + dy - 0.38, letter, fontsize=F.FS_LETTER, fontweight="bold", va="top", ha="left")
    cv.text(x0 - 0.45, top + 0.62 + dy - 0.38, title, fontsize=F.FS_HEAD, va="top", ha="left", linespacing=1.15)
    if sub: cv.text(x0 - 0.45, top + 0.06 + 0.11 * nsub, sub, fontsize=F.FS_NOTE, style="italic", va="top", ha="left", linespacing=1.2)
cur = {}
for r in csv.DictReader(open(os.path.join(C.ROOT, "results", "gate21", "gate21_curves.csv"))):
    cur[(int(r["pool"]), r["selector"])] = {k: float(r["solved@%d" % k]) for k in (1, 2, 4, 8, 16, 32) if r.get("solved@%d" % k) not in (None, "")}
G = "#8C8C8C"; G3 = "#5E5E5E"; G1 = "#BDBDBD"
SEL = [("random pick (0 test runs)", "random", G, "-", False), ("majority-vote output (0 test runs)", "agreement", G, "-", True), ("codeTLM ranker (0 test runs)", "tlm_s0", F.INK, "-", True),
       ("2-test filter → random", "visible_A", G, (0, (4, 2)), False), ("2-test filter → majority vote", "cascade", G, (0, (4, 2)), True), ("2-test filter → vote + codeTLM", "tlm_behind_cascade", F.INK, (0, (4, 2)), True)]
def mk(col, ls, filled): return Line2D([0], [0], color=col, ls=((0, (3, 1.6)) if ls != "-" else "-"), lw=F.LW, marker="o", ms=3.6, mfc=col if filled else F.WHITE, mec=col, mew=0.9)
def curves(x0, W, y0, letter, pool, title, sub, nsub, ks):
    ax = cv.axes(x0, y0, W, H); hd(letter, x0, y0 + H, title, sub, nsub)
    for nm, key, col, ls, filled in SEL:
        d = cur[(pool, key)]; xs = [k for k in ks if k in d]; ys = [100 * d[k] for k in xs]
        ax.plot(xs, ys, color=col, ls=ls, lw=F.LW, marker="o", ms=3.8, mfc=col if filled else F.WHITE, mec=col, mew=0.9, zorder=3)
        for k in xs: rows.append([letter, "%s, k = %d (pool of %d)" % (nm, k, pool), "%.4f" % d[k], "gate21_curves.csv (%s)" % key, "yes"])
    ax.set_xscale("log", base=2); ax.set_xticks(ks); ax.set_xticklabels([str(k) for k in ks]); ax.minorticks_off(); ax.set_xlim(ks[0] / 1.25, ks[-1] * 1.25)
    ax.set_ylim(0, 105); ax.set_yticks([0, 25, 50, 75, 100]); ax.set_yticklabels(["0%", "25%", "50%", "75%", "100%"]); ax.spines["left"].set_bounds(0, 100)
    C.clean_axes(ax, "full test-suite evaluations (k)", "problems with a verified\nbinder in top k (%)"); ax.xaxis.label.set_fontsize(F.FS_NOTE + 0.4); ax.yaxis.label.set_fontsize(F.FS_NOTE + 0.3)
    ax.legend([mk(c, l, f) for nm, key, c, l, f in SEL], [x_[0] for x_ in SEL], loc="lower right", bbox_to_anchor=(1.02, 0.0), frameon=False, fontsize=F.FS_SMALL - 0.9, handlelength=3.0, labelspacing=0.16, borderaxespad=0.1)
    return ax
axa = curves(X1, W1, YT, "a", 112, "virtual screening across k full test-suite\nruns: 112-program pool", "112 candidates / problem (7 LLMs × 16); 1,150 held-out problems with ≥1 binder;\nthe 2-test filter runs the 2 public example tests of the problem", 2, [1, 2, 4, 8, 16, 32])
axd = curves(X2, W2, YB, "d", 16, "small candidate pool:\n16 of the 112 programs per problem", "16 candidates drawn by program-key hash from the 112-program pool\n(838 problems with ≥1 binder); same methods and line styles as in a", 2, [1, 2, 4, 8, 16])
# ------------------------------------------------------------ b
ax = cv.axes(X2, YT, W2, H); hd("b", X2, YT + H, "assays required per hit at\nlow binder prevalence", "codeTLM top-5% pre-screen\n(4.88× measured enrichment / likelihood ratio)", 2)
BR = [0.2, 0.05, 0.01, 0.001]; RND = [5.0, 20.0, 100.0, 1000.0]; TLM = [1.8, 4.9, 21.3, 206.0]
ax.plot(range(4), RND, color=G, ls=(0, (4, 2)), lw=F.LW, marker="o", ms=4.2, mfc=F.WHITE, mec=G, mew=0.9, zorder=3); ax.plot(range(4), TLM, color=F.INK, lw=F.LW, marker="o", ms=4.2, mfc=F.INK, mec=F.INK, zorder=3)
for i, (r, t) in enumerate(zip(RND, TLM)):
    ax.text(i, r * 1.35, "%g" % r if r < 1000 else "1,000", ha="center", va="bottom", fontsize=F.FS_SMALL, color="#444444"); ax.text(i, t / 1.4, "%g" % t, ha="center", va="top", fontsize=F.FS_SMALL)
    rows.append(["b", "unscreened (random order), prevalence %g" % BR[i], r, "gate21_tables.md projection table (closed form 1 / prevalence)", "yes"]); rows.append(["b", "codeTLM top 5%%, prevalence %g%s" % (BR[i], " (measured)" if i == 0 else " (projected, likelihood ratio 4.88 held constant)"), t, "gate21_tables.md projection table (tpr 0.147, fpr 0.030)", "yes"])
ax.set_yscale("log"); ax.set_ylim(0.55, 2200); ax.set_yticks([1, 10, 100, 1000]); ax.set_yticklabels(["1", "10", "100", "1,000"]); ax.minorticks_off(); ax.set_xlim(-0.4, 3.4); ax.set_xticks(range(4)); ax.set_xticklabels(["20%\n(measured)", "5%", "1%", "0.1%"], fontsize=F.FS_SMALL, linespacing=1.05)
C.clean_axes(ax, "binder prevalence in candidate pool", "test-suite runs required\nper verified binder"); ax.xaxis.label.set_fontsize(F.FS_NOTE + 0.4); ax.yaxis.label.set_fontsize(F.FS_NOTE + 0.3)
ax.legend([Line2D([0], [0], color=G, ls=(0, (3, 1.6)), lw=F.LW, marker="o", ms=4, mfc=F.WHITE, mec=G, mew=0.9), Line2D([0], [0], color=F.INK, lw=F.LW, marker="o", ms=4, mfc=F.INK, mec=F.INK)], ["unscreened (random)", "codeTLM top-5% screen"], loc="upper left", frameon=False, fontsize=F.FS_SMALL, handlelength=3.0, labelspacing=0.25, borderaxespad=0.1)
# ------------------------------------------------------------ c
ax = cv.axes(X1, YB, 2.85, H); hd("c", X1, YB + H, "codeTLM cosine similarity\nacross candidate classes", "problem–program cosine similarity on held-out problems (mean)", 1)
KINDS = [("verified\nbinders", 0.614, F.INK), ("same-problem\nnon-binders", 0.400, G3), ("unrelated-\nproblem\ncandidates", -0.113, G1), ("shuffled-token\ndecoys", -0.187, F.WHITE)]
for i, (lab, v, fc) in enumerate(KINDS):
    ax.bar(i, v, width=0.5, fc=fc, ec=F.INK, lw=0.8, zorder=2); ax.text(i, v + (0.03 if v > 0 else -0.03), ("+%.3f" % v) if v > 0 else ("−%.3f" % abs(v)), ha="center", va="bottom" if v > 0 else "top", fontsize=F.FS_SMALL)
    rows.append(["c", lab.replace("\n", " "), "%.3f" % v, "gate19_report.md / gate22_tables.md (mean codeTLM score, seed 0)", "yes"])
ax.axhline(0, color=F.INK, lw=0.8, zorder=3); ax.set_xlim(-0.5, 3.5); ax.set_ylim(-0.32, 0.72); ax.set_yticks([-0.3, 0, 0.3, 0.6]); ax.set_yticklabels(["−0.3", "0", "+0.3", "+0.6"]); ax.spines["bottom"].set_visible(False)
ax.set_xticks(range(4)); ax.set_xticklabels([k[0] for k in KINDS], fontsize=F.FS_SMALL - 0.3, linespacing=1.05); ax.tick_params(axis="x", length=0, pad=3)
ax.xaxis.set_ticks_position("bottom"); C.clean_axes(ax, None, "mean codeTLM cosine similarity"); ax.yaxis.label.set_fontsize(F.FS_NOTE + 0.3)
C.write_csv(os.path.join(C.SD, "supp", "figS6_data.csv"), ["panel", "item", "value", "source", "plotted"], rows)
F.save(fig, out)
