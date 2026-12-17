#!/usr/bin/env python3
"""Figure S2 (batch 2, revision 3, 2 December 2026): the mutational scan and the combinatorial library. Monochrome house style.
a: outcomes of the 78.2 million single-token mutations of the scan (binder = passes every test; partial binder = passes some tests; non-binder = passes none) by test-suite type, in percent; the number of mutations of each row is printed right of its bar.
b: program sites (token positions of the 30,294 reference binder programs) classified by the outcomes of their single-token mutations, in percent of all 4,969,097 sites: essential (no mutation passes every test; split by whether all mutations fail every test or some pass some tests), mutable interface (some mutations pass every test),
neutral (all pass every test), unclassified (fewer than 5 compilable mutations); 4,171,438 sites are classified.
c: mutable interface sites per reference binder program (bins of 5; last bin 100 or more); dashed line = median (23).
d: verified binder programs (variants that pass every test) of the combinatorial library on a log axis against the edit distance (token mutations from the reference binder program): DMS-guided token mutations (arm A of the library, solid black) and random token mutations (arm C, open circles, dashed grey); a point is drawn only where the count is above zero (arm C has none at 24 edits).
The share of verified binders with token 3-gram Jaccard similarity below 0.8 to the reference and the counts of the other two arms are in source_data/supp/figS2_data.csv (plotted = no).
Source data: source_data/P1/figS_scan_outcome_by_test_source.csv, fig2e_position_classes.csv, fig2e_interface_positions_per_parent.csv, fig2f_basin_change.csv; class totals and median from docs/packages/P1_binding_table/gate4b_report.md. Written to source_data/supp/figS2_data.csv.
    python3 figS2.py [OUT_PREFIX]"""
import os, sys
import numpy as np
import sfig_common as C
F = C.F; plt = C.plt
from matplotlib.patches import Patch
LEG = dict(handlelength=1.2, handleheight=0.65, frameon=False, fontsize=F.FS_SMALL, borderaxespad=0)
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(C.HERE, "final", "figS2")
R = lambda f: list(C.csv.DictReader(open(os.path.join(C.SD, "P1", f))))
scan = R("figS_scan_outcome_by_test_source.csv"); pc = {r["class"]: int(r["positions"]) for r in R("fig2e_position_classes.csv")}; ip = R("fig2e_interface_positions_per_parent.csv"); bc = R("fig2f_basin_change.csv")
FW, FH = 7.2, 5.90
cv = C.Canvas(FW, FH); fig = cv.fig; rows = []
# ------------------------------------------------------------ a
NTOT = sum(int(r["alternatives"]) for r in scan); NPAR = sum(int(r["parents"]) for r in ip); assert abs(NTOT / 1e6 - 78.2) < 0.05 and NPAR == 30294
AX, AY, AW, AH = 1.05, 3.40, 2.30, 1.75
ax = cv.axes(AX, AY, AW, AH); cv.head("a", "outcomes of single-token mutations by test-suite type", 0.12, 0.35, AY + AH + 0.08, sub="%.1fM single-token mutations across %s reference binder programs" % (NTOT / 1e6, "{:,}".format(NPAR)))
SRC = {"generated": "generated", "generated+strengthened": "generated\n(strengthened)", "public": "public", "public+private": "public & private", "public+private+strengthened": "public & private\n(strengthened)", "unlabelled": "unlabelled", "unlabelled+strengthened": "unlabelled\n(strengthened)"}
for i, r in enumerate(scan):
    y = len(scan) - 1 - i; x0 = 0.0
    for key, fc in (("binder", F.INK), ("partial binder", C.GREY), ("non-binder", F.WHITE)):
        v = float(r[key]); ax.barh(y, v, left=x0, height=0.68, fc=fc, ec=F.INK, lw=0.7); x0 += v
        rows.append(["a", "%s, %s" % (SRC[r["test_source"]].replace("\n", " "), key), "%.4f" % v, "figS_scan_outcome_by_test_source.csv (%s mutations)" % "{:,}".format(int(r["alternatives"])), "yes"])
    ax.text(1.03, y, "%.1fM" % (int(r["alternatives"]) / 1e6), va="center", ha="left", fontsize=F.FS_SMALL)
ax.set_yticks(range(len(scan))); ax.set_yticklabels([SRC[r["test_source"]] for r in scan][::-1], fontsize=F.FS_SMALL, linespacing=1.0); ax.tick_params(axis="y", length=0)
ax.set_xlim(0, 1.22); ax.set_ylim(-0.6, len(scan) - 0.4); ax.set_xticks([0, 0.5, 1]); ax.set_xticklabels(["0%", "50%", "100%"]); ax.spines["bottom"].set_bounds(0, 1.0); C.clean_axes(ax, None)
ax.set_xlabel("single-token mutations (%)", fontsize=F.FS_LABEL, x=0.41)
ax.legend(handles=[Patch(fc=fc, ec=F.INK, lw=0.7, label=lab) for lab, fc in (("binder", F.INK), ("partial binder", C.GREY), ("non-binder", F.WHITE))], loc="lower left", bbox_to_anchor=(-0.05, 1.02), ncol=3, columnspacing=1.2, **LEG)
# ------------------------------------------------------------ b
NALL = sum(pc.values()); NCLS = NALL - pc["n_unclassified"]; assert NALL == 4969097 and NCLS == 4171438
BX, BY, BW_, BH = 5.45, 3.40, 1.50, 1.75
ax = cv.axes(BX, BY, BW_, BH); cv.head("b", "program sites classified by single-token mutations", 3.60, 3.60 + 0.32, BY + BH + 0.08, sub="%.2fM program sites across %s reference binder programs (%.2fM classified)" % (NALL / 1e6, "{:,}".format(NPAR), NCLS / 1e6))
CLS = [("essential\n(all token mutations fail all tests)", pc["n_essential_every_test_fails"], F.INK), ("essential\n(none pass all tests, some pass ≥1)", pc["n_essential_some_tests_pass"], "#4D4D4D"), ("mutable interface\n(some token mutations pass all tests)", pc["n_interface"], C.GREY), ("neutral\n(all token mutations pass all tests)", pc["n_neutral"], F.WHITE), ("unclassified\n(fewer than 5 compilable mutations)", pc["n_unclassified"], F.LIGHT)]
for i, (lab, v, fc) in enumerate(CLS):
    y = len(CLS) - 1 - i; ax.barh(y, v / NALL, height=0.68, fc=fc, ec=F.INK, lw=0.7); ax.text(v / NALL + 0.008, y, "%.1f%%" % (100 * v / NALL), va="center", ha="left", fontsize=F.FS_SMALL)
    rows.append(["b", lab.replace("\n", " "), v, "fig2e_position_classes.csv; share of all token positions %.4f" % (v / NALL), "yes"])
ax.set_yticks(range(len(CLS))); ax.set_yticklabels([c[0] for c in CLS][::-1], fontsize=F.FS_SMALL, linespacing=1.0); ax.tick_params(axis="y", length=0); ax.set_xlim(0, 0.40); ax.set_ylim(-0.6, len(CLS) - 0.4)
ax.set_xticks([0, 0.1, 0.2, 0.3]); ax.set_xticklabels(["0%", "10%", "20%", "30%"]); ax.spines["bottom"].set_bounds(0, 0.35); C.clean_axes(ax, "share of all program sites (%)")
# ------------------------------------------------------------ c
CX, CY, CW, CH = 1.05, 0.62, 2.35, 1.83
ax = cv.axes(CX, CY, CW, CH); cv.head("c", "mutable interface sites per reference binder program", 0.12, 0.35, CY + CH + 0.08, sub="sets maximum DMS-guided edit distance per program (median: 23 sites)")
cnt = {int(r["n_interface"]): int(r["parents"]) for r in ip}; tot = sum(cnt.values())
edges = list(range(0, 100, 5)) + [100]; vals = []
for lo, hi in zip(edges[:-1], edges[1:]): vals.append(sum(v for k, v in cnt.items() if lo <= k < hi))
vals.append(sum(v for k, v in cnt.items() if k >= 100))
for i, v in enumerate(vals):
    ax.bar(i, v, width=1.0, fc=F.WHITE, ec=F.INK, lw=0.7, zorder=2); rows.append(["c", "reference binder programs with %s mutable interface sites" % (("%d to %d" % (i * 5, i * 5 + 4)) if i < 20 else "100 or more"), v, "fig2e_interface_positions_per_parent.csv", "yes"])
ax.axvline(23 / 5 - 0.5, color=F.CHANCE, lw=0.8, ls=(0, (3, 2)), zorder=3); ax.text(23 / 5 - 0.5 + 0.4, max(vals) * 0.98, "median: 23", fontsize=F.FS_NOTE, ha="left", va="top")
ax.set_xlim(-0.6, len(vals) - 0.4); xt = [-0.5, 3.5, 7.5, 11.5, 15.5, 19.5]; ax.set_xticks(xt); ax.set_xticklabels(["0", "20", "40", "60", "80", "100+"])
ax.set_ylim(0, max(vals) * 1.05); ax.set_yticks([0, 1000, 2000, 3000, 4000]); ax.set_yticklabels(["0", "1,000", "2,000", "3,000", "4,000"]); C.clean_axes(ax, "mutable interface sites per reference binder program", "reference binder programs"); ax.xaxis.label.set_fontsize(F.FS_NOTE + 0.2)
rows.append(["c", "reference binder programs in the histogram", tot, "fig2e_interface_positions_per_parent.csv", "no"])
# ------------------------------------------------------------ d
DX, DY, DW, DH = 3.98, 0.78, 2.97, 1.67
ax = cv.axes(DX, DY, DW, DH); cv.head("d", "verified binders across token edit distance", 3.60, 3.60 + 0.32, DY + DH + 0.08, sub="verified binder programs of the combinatorial library")
ORDER = ["2", "3", "4", "6", "8", "12", "16", "24", "full"]
ARMS = {"A": ("DMS-guided token mutations", F.INK, "-", F.INK), "B": ("same positions, any substitution (arm B)", C.GREY, "-", C.GREY), "C": ("random token mutations", C.GREY, (0, (4, 2)), F.WHITE), "D": ("DMS-guided plus one lethal substitution (arm D)", F.INK, "-", F.WHITE)}
by = {(r["arm"], r["edit_distance"]): r for r in bc}
for arm, (nm, col, ls, mfc) in ARMS.items():
    for e in ORDER:
        if (arm, e) in by:
            r = by[(arm, e)]; rows.append(["d", "%s, %s edits: verified binder programs (of %s variants)" % (nm, e, r["variants"]), r["passing"], "fig2f_basin_change.csv", "yes" if arm in "AC" and int(r["passing"]) > 0 else "no (%s)" % ("arm not drawn" if arm not in "AC" else "zero on a log axis")])
            if r["basin_share_below_0.8"] != "": rows.append(["d", "%s, %s edits: share of verified binders with token Jaccard to the reference below 0.8" % (nm, e), "%.4f" % float(r["basin_share_below_0.8"]), "fig2f_basin_change.csv (%s verified binders)" % r["passing"], "no (not drawn)"])
for arm in "AC":
    nm, col, ls, mfc = ARMS[arm]; xs = [i for i, e in enumerate(ORDER) if (arm, e) in by and int(by[(arm, e)]["passing"]) > 0]; ys = [int(by[(arm, ORDER[i])]["passing"]) for i in xs]
    segs = [[]]
    for x, y in zip(xs, ys):
        if segs[-1] and x != segs[-1][-1][0] + 1: segs.append([])
        segs[-1].append((x, y))
    for k, sg in enumerate(segs): ax.plot([p[0] for p in sg], [p[1] for p in sg], color=col, ls=ls, lw=F.LW, marker="o", ms=4.0, mfc=mfc, mec=col, mew=0.9, zorder=3, label=nm if k == 0 else None)
ax.set_yscale("log"); ax.set_ylim(0.6, 4e6); ax.set_yticks([1, 1e2, 1e4, 1e6]); ax.set_yticklabels(["1", "$10^{2}$", "$10^{4}$", "$10^{6}$"]); ax.minorticks_off()
ax.set_xlim(-0.4, 8.4); ax.set_xticks(range(9)); ax.set_xticklabels(["2", "3", "4", "6", "8", "12", "16", "24", "all\nmutable"], fontsize=F.FS_TICK)
C.clean_axes(ax, "edit distance (token mutations from reference)", "verified binder programs"); ax.xaxis.label.set_fontsize(F.FS_NOTE + 0.3)
ax.text(7.0, 1.7, "none at\n24 edits", fontsize=F.FS_NOTE, ha="center", va="bottom", color="#444444", linespacing=1.05)
ax.legend(loc="center", bbox_to_anchor=(0.42, 0.745), handlelength=2.2, handleheight=0.65, frameon=False, fontsize=F.FS_SMALL, labelspacing=0.3, borderaxespad=0)
C.write_csv(os.path.join(C.SD, "supp", "figS2_data.csv"), ["panel", "item", "value", "source", "plotted"], rows)
F.save(fig, out)
