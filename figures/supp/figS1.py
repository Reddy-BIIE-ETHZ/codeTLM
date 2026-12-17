#!/usr/bin/env python3
"""Figure S1 (batch 2, 2 December 2026): construction of the binding table and structure of the repertoire. Drawn in the monochrome house style (figure_style.py); replaces the unapproved draft figures/P1/figS1.py.
a: inclusion and deduplication funnel, 50,053 downloaded records to the 11,065 problems used for generation; the last two bars split the problems into certified (a reference program passes every test), recovered and certified (+549), and with no reference program.
b: clonotypes per problem (112 programs: 7 lineages x 16 draws) by Jaccard threshold, three levels of abstraction (line style); black = all programs, grey = passing programs only.
c: failing programs by the fraction of tests they pass (10 bins; the first bin, under 10% of the tests, in grey). d: failing test runs by outcome (wrong output, runtime error, timeout) for each lineage.
Source data: source_data/P1/figS4_inclusion_funnel.csv, figS2_clonotypes_by_threshold.csv, fig2c_failing_fraction_of_tests_passed.csv, fig2d_failing_runs_by_letter.csv; certified counts: results/gate1/controls_report.md (6,961 certified, 3,555 with no reference), results/gate1/recover/recover_report.md (549 recovered), docs/packages/P1_binding_table/gate1_report.md (11,065 = 7,510 + 3,555).
The three outcomes of d are the letters w, r, t of the verdict strings (wrong output, runtime error, timeout) that audit A1 graded; the syntax-error class does not exist in the table. Written to source_data/supp/figS1_data.csv.
    python3 figS1.py [OUT_PREFIX]"""
import collections, os, sys
import numpy as np
import sfig_common as C
F = C.F; plt = C.plt
from matplotlib.patches import Patch
LEG = dict(handlelength=1.2, handleheight=0.65, frameon=False, fontsize=F.FS_SMALL, borderaxespad=0)
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(C.HERE, "final", "figS1")
R = lambda f: list(C.csv.DictReader(open(os.path.join(C.SD, "P1", f))))
fun = R("figS4_inclusion_funnel.csv"); clo = R("figS2_clonotypes_by_threshold.csv"); ff = R("fig2c_failing_fraction_of_tests_passed.csv"); let = R("fig2d_failing_runs_by_letter.csv")
CERT, REC, UNC = 6961, 549, 3555                          # gate 1: certified, recovered and certified, no reference program
assert int(fun[3]["problems"]) == CERT + UNC and int(fun[4]["problems"]) == CERT + REC + UNC, "funnel does not reconcile with the certified split"
FW, FH = 7.2, 5.30
cv = C.Canvas(FW, FH); fig = cv.fig; rows = []
# ------------------------------------------------------------ a
AX, AY, AW, AH = 1.55, 3.20, 2.10, 1.55
ax = cv.axes(AX, AY, AW, AH); cv.head("a", "from downloaded records to the table", 0.12, 0.35, AY + AH)
labels = ["downloaded records", "after inclusion rules", "after deduplication", "after controls", "used for generation"]
vals = [int(r["problems"]) for r in fun]; H = 0.62
for i, (lab, v) in enumerate(zip(labels, vals)):
    y = len(vals) - 1 - i
    if i < 3: ax.barh(y, v, height=H, fc=F.WHITE, ec=F.INK, lw=0.8)
    elif i == 3: ax.barh(y, CERT, height=H, fc=F.INK, ec=F.INK, lw=0.8); ax.barh(y, UNC, left=CERT, height=H, fc=F.WHITE, ec=F.INK, lw=0.8)
    else:
        ax.barh(y, CERT, height=H, fc=F.INK, ec=F.INK, lw=0.8); ax.barh(y, REC, left=CERT, height=H, fc=C.GREY, ec=F.INK, lw=0.8); ax.barh(y, UNC, left=CERT + REC, height=H, fc=F.WHITE, ec=F.INK, lw=0.8)
    ax.text(v + 1200, y, "{:,}".format(v), va="center", ha="left", fontsize=F.FS_TICK)
    rows.append(["a", lab, v, "figS4_inclusion_funnel.csv", "yes"])
rows += [["a", "certified by a reference program (in the last two bars)", CERT, "results/gate1/controls_report.md", "yes"], ["a", "recovered and certified (last bar only)", REC, "results/gate1/recover/recover_report.md", "yes"], ["a", "no reference program (last two bars)", UNC, "results/gate1/controls_report.md", "yes"]]
ax.set_yticks(range(len(vals))); ax.set_yticklabels(labels[::-1], fontsize=F.FS_TICK); ax.set_xlim(0, 66000); ax.set_ylim(-0.6, len(vals) - 0.4)
ax.set_xticks([0, 20000, 40000, 60000]); ax.set_xticklabels(["0", "20,000", "40,000", "60,000"]); ax.tick_params(axis="y", length=0); C.clean_axes(ax, "problems")
ax.legend(handles=[Patch(fc=F.INK, ec=F.INK, lw=0.7, label="certified by a reference program"), Patch(fc=C.GREY, ec=F.INK, lw=0.7, label="recovered and certified (+549)"), Patch(fc=F.WHITE, ec=F.INK, lw=0.7, label="no reference program")], loc="center right", bbox_to_anchor=(1.02, 0.36), labelspacing=0.45, **LEG)
# ------------------------------------------------------------ b
BX, BY, BW_, BH = 4.70, 3.20, 2.25, 1.55
ax = cv.axes(BX, BY, BW_, BH); cv.head("b", "clonotype programs per problem", 3.85, 3.85 + 0.32, BY + BH, sub="112 programs generated per problem (7 LLMs × 16 programs per problem)")
LV = collections.OrderedDict([("token", ("raw tokens", "-")), ("names", ("normalised identifiers", (0, (4, 2)))), ("tree", ("AST syntax tree", (0, (1, 1.4))))]); TH = ["0.5", "0.7", "0.8"]; c = {(r["level"], r["threshold"]): r for r in clo}
for lv, (nm, ls) in LV.items():
    for key, col in (("all", F.INK), ("passing", C.GREY)):
        ys = [float(c[(lv, t)][key]) for t in TH]; ax.plot(range(3), ys, color=col, ls=ls, lw=F.LW, marker="o", ms=3.4, mfc=col, mec=col, zorder=3, label=nm if key == "all" else None)
        for t, y in zip(TH, ys): rows.append(["b", "%s, %s programs, Jaccard %s" % (nm, key, t), "%.3f" % y, "figS2_clonotypes_by_threshold.csv", "yes"])
        for t in TH: rows.append(["b", "%s, failing programs, Jaccard %s" % (nm, t), "%.3f" % float(c[(lv, t)]["failing"]), "figS2_clonotypes_by_threshold.csv", "no"])
ax.set_xticks(range(3)); ax.set_xticklabels(TH); ax.set_xlim(-0.25, 2.25); ax.set_ylim(0, 128); ax.set_yticks([0, 30, 60, 90, 120]); C.clean_axes(ax, "Jaccard similarity threshold", "clonotype programs\n(distinct clusters)")
ax.text(-0.2, 114, "all programs", fontsize=F.FS_NOTE, ha="left", va="bottom"); ax.text(1.0, 24, "passing programs only", fontsize=F.FS_NOTE, ha="center", va="bottom", color="#444444")
ax.legend(loc="center right", bbox_to_anchor=(1.02, 0.50), handlelength=2.2, handleheight=0.65, labelspacing=0.3, frameon=False, fontsize=F.FS_SMALL, borderaxespad=0.1)
# ------------------------------------------------------------ c
CX, CY, CW, CH = 0.62, 0.62, 2.85, 1.50
ax = cv.axes(CX, CY, CW, CH); cv.head("c", "failing programs by percentage of tests passed", 0.12, 0.35, CY + CH + 0.08, sub="{:,} failing candidate programs".format(sum(int(r["failing_programs"]) for r in ff)))
pool = [0] * 10
for r in ff: pool[int(r["bin"])] += int(r["failing_programs"])
T = sum(pool)
for i, p in enumerate(pool): rows.append(["c", "failing programs passing %d%% to under %d%% of tests (decile bin)" % (i * 10, i * 10 + 10), p, "fig2c_failing_fraction_of_tests_passed.csv (pooled over the strata)", "no (summed into five bars)"])
GROUPS = [("<10%\npassed", [0]), ("10–<30%\npassed", [1, 2]), ("30–<50%\npassed", [3, 4]), ("50–<70%\npassed", [5, 6]), ("70–<100%\npassed", [7, 8, 9])]
for k, (lab, idx) in enumerate(GROUPS):
    n = sum(pool[i] for i in idx); v = n / T
    ax.bar(k, v, width=0.62, fc=C.GREY if k == 0 else F.WHITE, ec=F.INK, lw=0.8, zorder=2); ax.text(k, v + 0.015, "%.1f%%" % (100 * v), ha="center", va="bottom", fontsize=F.FS_TICK)
    rows.append(["c", lab.replace("\n", " ") + (" (all fail at least one test)" if k == 4 else ""), n, "fig2c_failing_fraction_of_tests_passed.csv; share %.4f" % v, "yes"])
ax.set_xlim(-0.55, 4.55); ax.set_ylim(0, 0.75); ax.set_yticks([0, 0.25, 0.5, 0.75]); ax.set_yticklabels(["0%", "25%", "50%", "75%"]); ax.set_xticks(range(5)); ax.set_xticklabels([g[0] for g in GROUPS], fontsize=F.FS_SMALL)
ax.tick_params(axis="x", length=0, pad=3); C.clean_axes(ax, None, "share of failing programs (%)"); ax.tick_params(axis="x", labelsize=F.FS_SMALL)
# ------------------------------------------------------------ d
DX, DY, DW, DH = 5.35, 0.62, 1.60, 1.50
ax = cv.axes(DX, DY, DW, DH); cv.head("d", "failing test runs across the 7 generator LLMs", 3.85, 3.85 + 0.32, DY + DH + 0.08, sub="16 programs generated per problem each")
NAMES = collections.OrderedDict([("qwen15b", "Qwen2.5-Coder-1.5B"), ("qwen7b", "Qwen2.5-Coder-7B"), ("qwen32b", "Qwen2.5-Coder-32B"), ("deepseek67b", "DeepSeek-Coder-6.7B"), ("granite8b", "Granite-8B-Code"), ("phi4", "Phi-4"), ("yicoder9b", "Yi-Coder-9B")])
by = collections.defaultdict(dict)
for r in let: by[r["lineage"]][r["letter"]] = int(r["runs"])
MODES = (("w", "wrong output", F.INK), ("r", "runtime error", C.GREY), ("t", "timeout", F.WHITE))
for i, (key, nm) in enumerate(NAMES.items()):
    y = len(NAMES) - 1 - i; tot = sum(by[key].values()); x0 = 0.0
    for k, lab, fc in MODES:
        v = by[key][k] / tot; ax.barh(y, v, left=x0, height=0.66, fc=fc, ec=F.INK, lw=0.7); x0 += v
        rows.append(["d", "%s, %s" % (nm, lab), by[key][k], "fig2d_failing_runs_by_letter.csv (share %.4f)" % v, "yes"])
ax.set_xlim(0, 1); ax.set_ylim(-0.6, len(NAMES) - 0.4); ax.set_yticks(range(len(NAMES))); ax.set_yticklabels(list(NAMES.values())[::-1], fontsize=F.FS_SMALL); ax.tick_params(axis="y", length=0)
ax.set_xticks([0, 0.5, 1]); ax.set_xticklabels(["0%", "50%", "100%"]); C.clean_axes(ax, "share of failing test runs (%)")
ax.legend(handles=[Patch(fc=fc, ec=F.INK, lw=0.7, label=lab) for _, lab, fc in MODES], loc="lower right", bbox_to_anchor=(1.0, 1.02), ncol=3, columnspacing=0.9, **LEG)
C.write_csv(os.path.join(C.SD, "supp", "figS1_data.csv"), ["panel", "item", "value", "source", "plotted"], rows)
F.save(fig, out)
