#!/usr/bin/env python3
"""Figure S4 (batch 2, redesign of 3 December 2026): reverse target deconvolution (program -> problem), the specification test of gates 12b and 13b. 1 x 3, monochrome house style, 9.6 in wide so that every title and subtitle is one line (S3 is 9.3 in).
The test (docs/packages/P3_ablation/gate13b_report.md): a program p of a held-out target problem A that passes every test of A was run against the tests of a decoy problem B (the 20 problems most similar to A and 20 random problems). For each pair (p, B) in which p does not pass every test of B (and B is not a hidden positive of A), the statistic is the share of pairs in which the
score of p with problem A is above its score with problem B (ties one half); mean over the pairs of a program, then over programs, then over problems; 95% bootstrap intervals over problems. Chance 0.5. Epoch 3, mean of three seeds (one for the Qwen-7B references).
a: non-binding decoys (the program fails every test of the decoy problem), by similarity of the decoy problem to the target problem: codeTLM and Qwen-7B as dual-tower cosine scores (O(N + M): every program and every problem is encoded once) and the Qwen-7B joint pass (the conditional log P(program given problem), O(N x M): one pass of the language model per pair); the 50% line is chance and the 1-body program-only head.
b: partial-binder decoys (the program passes some tests of the decoy problem and fails at least one), same layout. The band at similarity 0.8 or more (7 problems primary, 10 secondary) is not read as a result, as decided in the package, and is in the source data only.
c: close-decoy selectivity (similarity 0.6 to 0.7, non-binding decoys, 418 problems), bars anchored at 50%, grouped by compute regime: the six dual-tower scores (codeTLM, Qwen-7B cosine and the four alternative objectives of Figure 4), then the joint 7B pass. The eight internal ablations of the ranker (91% to 95%) are in source_data/supp/figS4_data.csv with plotted = ST2.
The slot-swap control (the candidate problem replaced by an unrelated problem; 98.9% against 29.3% for codeTLM and 97.6% against 30.0% for Qwen-7B cosine) is not drawn; its rows are in the source data with plotted = ST2. It lies below 50% because the decoy is closer to the program than a random problem is, so it is not a null; the program-only head at 50.0% is the specificity control.
Source data: results/gate13/gate13b_tables.md (parsed here; every value of the epoch 3 tables is written to source_data/supp/figS4_data.csv).
    python3 figS4.py [OUT_PREFIX]"""
import os, re, sys
import numpy as np
import sfig_common as C
F = C.F; plt = C.plt
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(C.HERE, "final", "figS4")
TXT = open(os.path.join(C.ROOT, "results", "gate13", "gate13b_tables.md")).read()
CELL = re.compile(r"([0-9.]+) \(([0-9.]+) to ([0-9.]+); (\d+) problems\)")
def section(title):
    i = TXT.index(title); j = TXT.index("\n## ", i + 5) if "\n## " in TXT[i + 5:] else len(TXT); return TXT[i:j]
def parse(title):
    sec = section(title); lines = [l for l in sec.splitlines() if l.startswith("|")]; hdr = [c.strip() for c in lines[0].strip("|").split("|")]; res = {}
    for l in lines[2:]:
        cells = [c.strip() for c in l.strip("|").split("|")]; arm = cells[0]; res[arm] = {}
        for h, c in zip(hdr[2:], cells[2:]):
            m = CELL.match(c)
            if m: res[arm][h] = (float(m.group(1)), float(m.group(2)), float(m.group(3)), int(m.group(4)))
    return res, hdr
PRIM, hp = parse("## Primary epoch (3), primary: negatives that fail every test"); SEC, hs = parse("## Primary epoch (3), negatives that fail some tests")
assert hp[2] == "all neighbours" and "random problems" in hp and "shuffled (all neighbours)" in hp
BANDS = ["random problems", "near, cosine below 0.6", "near, cosine 0.6 to 0.7", "near, cosine 0.7 to 0.8"]; BLAB = ["random", "<0.6", "0.6–0.7", "0.7–0.8"]
SER = [("codeTLM", "full", F.INK, "o", True, "-", F.INK), ("Qwen-7B embedding cosine", "ref_frozen", C.GREY, "o", False, "-", C.GREY), ("Qwen-7B prompt likelihood", "ref_ar_cond", F.INK, "s", False, (0, (3, 2)), F.INK)]
ABL = ["minus6_no_competitors", "minus10_no_verifier", "minus11_uncertified_pool", "minus_variants", "minus9_no_basin", "minus8_fixed_temperature", "minus7_one_direction", "minus5_pointwise_pair"]
USED_AB = {"full", "ref_frozen", "ref_ar_cond"}; C_ARMS = ["ref_ar_cond", "ref_frozen", "full", "clip_like", "clm_like", "jepa_like", "ebt_like"]
rows = []
for setname, D in (("primary: program fails all decoy tests", PRIM), ("secondary: program fails some decoy tests", SEC)):
    for arm, d in D.items():
        for band, v in d.items():
            if arm in ABL: pl = "ST2"
            elif arm == "program_only": pl = "chance line (0.5 by construction)"
            elif arm in USED_AB and band in BANDS: pl = "yes (a/b)" + (" and c" if (D is PRIM and band == BANDS[2]) else "")
            elif D is PRIM and arm in C_ARMS and band == BANDS[2]: pl = "yes (c)"
            elif D is PRIM and arm in ("full", "ref_frozen") and band in ("all neighbours", "shuffled (all neighbours)"): pl = "ST2"
            else: pl = "no"
            rows.append([setname, arm, band, "%.3f" % v[0], "%.3f" % v[1], "%.3f" % v[2], v[3], pl])
FW, FH = 9.6, 3.05; AY, AH = 0.95, 1.65; TOP = AY + AH
cv = C.Canvas(FW, FH); fig = cv.fig
def hd(letter, x0, title, sub):
    cv.text(x0 - 0.62, TOP + 0.50, letter, fontsize=F.FS_LETTER, fontweight="bold", va="top", ha="left")
    cv.text(x0 - 0.30, TOP + 0.46, title, fontsize=F.FS_HEAD, va="top", ha="left")
    cv.text(x0 - 0.30, TOP + 0.28, sub, fontsize=F.FS_NOTE, style="italic", va="top", ha="left")
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
def trajectory(x0, W, letter, D, title, sub):
    ax = cv.axes(x0, AY, W, AH); hd(letter, x0, title, sub)
    for k, (nm, arm, col, mk, filled, ls, mec) in enumerate(SER):
        off = (k - 1) * 0.13; xs = np.arange(4) + off; v = [D[arm][b][0] for b in BANDS]; lo = [D[arm][b][1] for b in BANDS]; hi = [D[arm][b][2] for b in BANDS]
        ax.plot(xs, v, color=col, ls=ls, lw=F.LW if ls == "-" else 0.7, zorder=2)
        for x, a, l, h in zip(xs, v, lo, hi):
            ax.plot([x, x], [l, h], color=col, lw=0.8, zorder=2)
            ax.plot([x], [a], marker=mk, ms=4.4 if mk == "o" else 4.0, mfc=col if filled else F.WHITE, mec=mec, mew=0.9, ls="none", zorder=4, clip_on=False)
    ax.axhline(0.5, color=F.CHANCE, lw=0.8, ls=(0, (3, 2)), zorder=0)
    ax.set_xlim(-0.4, 3.55); ax.set_ylim(0.48, 1.02); ax.set_yticks([0.5, 0.6, 0.7, 0.8, 0.9, 1.0]); ax.set_yticklabels(["50%", "60%", "70%", "80%", "90%", "100%"]); ax.spines["left"].set_bounds(0.5, 1.0)
    ax.set_xticks(range(4)); ax.set_xticklabels(["%s\n(n = %s)" % (BLAB[i], "{:,}".format(D["full"][BANDS[i]][3])) for i in range(4)], fontsize=F.FS_SMALL - 0.4, linespacing=1.05)
    ax.set_xlabel("similarity of decoy problem to target problem", fontsize=F.FS_NOTE + 0.4); ax.set_ylabel("target problem scored above decoy (%)", fontsize=F.FS_NOTE + 0.3); ax.tick_params(axis="y", labelsize=F.FS_TICK)
    ax.text(3.5, 0.515, "chance / 1-body program-only (50%)", fontsize=F.FS_NOTE - 0.3, ha="right", va="bottom", color="#444444")
    return ax
LEGN = ["codeTLM (dual-tower cosine)", "Qwen-7B (dual-tower cosine)", "Qwen-7B joint pass (O(N×M) cross-attn)"]
a1 = trajectory(0.95, 2.05, "a", PRIM, "target deconvolution: non-binding decoys", "program → problem; program fails all decoy tests")
a2 = trajectory(3.95, 2.05, "b", SEC, "target deconvolution: partial-binder decoys", "program → problem; program passes some decoy tests, fails ≥1")
h = [Line2D([0], [0], color=col, ls=ls, lw=F.LW if ls == "-" else 0.7, marker=mk, ms=4.2, mfc=col if filled else F.WHITE, mec=mec, mew=0.9) for nm, arm, col, mk, filled, ls, mec in SER]
a1.legend(h, LEGN, loc="lower left", bbox_to_anchor=(0.0, 0.14), handlelength=2.4, frameon=False, fontsize=F.FS_SMALL - 0.4, labelspacing=0.3, borderaxespad=0.2)
# ------------------------------------------------------------ c
BAND = BANDS[2]; X3 = 6.95; ax = cv.axes(X3, AY, 2.45, AH); hd("c", X3, "close-decoy selectivity (0.6–0.7 similarity)", "%s problems; program fails all decoy tests" % "{:,}".format(PRIM["full"][BAND][3]))
ARMC = ["full", "ref_frozen", "clip_like", "clm_like", "jepa_like", "ebt_like", "ref_ar_cond"]; CX = [0, 1.25, 2.4, 3.4, 4.4, 5.4, 7.0]
LAB = ["codeTLM", "Qwen-7B\ncosine", "CLIP-\nlike", "CLM-\nlike", "JEPA-\nlike", "EBT-\nlike", "Qwen-7B\nlog P(prog\n| prob)"]; FCS = [F.INK, F.WHITE, C.GREY, C.GREY, C.GREY, C.GREY, F.WHITE]
for x, arm, fc in zip(CX, ARMC, FCS):
    v, lo, hi, n = PRIM[arm][BAND]; ax.bar(x, v - 0.5, bottom=0.5, width=0.72, fc=fc, ec=F.INK, lw=0.8, zorder=2); ax.plot([x, x], [lo, hi], color=F.INK, lw=0.8, zorder=4)
    ax.text(x, hi + 0.012, "%.1f%%" % (100 * v), ha="center", va="bottom", fontsize=F.FS_SMALL - 0.4)
ax.axhline(0.5, color=F.CHANCE, lw=0.8, ls=(0, (3, 2)), zorder=3)
ax.set_xlim(-0.6, 7.65); ax.set_ylim(0.5, 1.07); ax.set_yticks([0.5, 0.6, 0.7, 0.8, 0.9, 1.0]); ax.set_yticklabels(["50%", "60%", "70%", "80%", "90%", "100%"]); ax.spines["left"].set_bounds(0.5, 1.0); ax.spines["bottom"].set_visible(False)
ax.set_xticks(CX); ax.set_xticklabels(LAB, fontsize=F.FS_SMALL - 0.4, linespacing=1.05); ax.tick_params(axis="x", length=0, pad=2); ax.set_ylabel("target problem scored above decoy (%)", fontsize=F.FS_NOTE + 0.3); ax.tick_params(axis="y", labelsize=F.FS_TICK)
def bracket(ax, xa, xb, y, text):
    tr = ax.get_xaxis_transform(); ax.plot([xa, xa, xb, xb], [y + 0.03, y, y, y + 0.03], color=F.INK, lw=0.7, transform=tr, clip_on=False); ax.text((xa + xb) / 2, y - 0.03, text, transform=tr, ha="center", va="top", fontsize=F.FS_NOTE - 0.2)
bracket(ax, -0.4, 5.8, -0.34, "dual-tower vector cosine, O(N + M)"); bracket(ax, 6.55, 7.45, -0.34, "joint 7B pass,\nO(N × M)")
C.write_csv(os.path.join(C.SD, "supp", "figS4_data.csv"), ["set", "arm", "band", "value", "ci_lo", "ci_hi", "problems", "plotted"], rows)
F.save(fig, out)
