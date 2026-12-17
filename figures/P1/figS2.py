#!/usr/bin/env python3
"""Figure S2 (draft 1, 30 November 2026): the DMS and the library. a, the outcome of the DMS by source of the tests (stacked bars as in panel d of Figure 2); b, the position classes (white table); c, interface positions per reference binder (histogram); d, the share of passing variants of the DMS-guided library that are far from the reference binder, by number of edits (white table).
Drawn at its final size (type as in Figure 2 after scaling). Source data: source_data/P1/figS_scan_outcome_by_test_source.csv, fig2e_position_classes.csv, fig2e_interface_positions_per_parent.csv, fig2f_basin_change.csv.
    python3 figS2.py [OUT_PREFIX]"""
import csv, math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import style_biayn as S
S.setup()
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
HERE = os.path.dirname(os.path.abspath(__file__)); SD = os.path.join(HERE, "..", "..", "source_data", "P1"); out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "figS2")
R = lambda f: list(csv.DictReader(open(os.path.join(SD, f))))
src = R("figS_scan_outcome_by_test_source.csv"); pc = {r["class"]: int(r["positions"]) for r in R("fig2e_position_classes.csv")}; ip = [(int(r["n_interface"]), int(r["parents"])) for r in R("fig2e_interface_positions_per_parent.csv")]
bc = [r for r in R("fig2f_basin_change.csv") if r["arm"] == "A"]
TIT, LAB, TICK, CELL, LET = 6.4, 5.6, 5.4, 5.5, 8.5
W, Hh = 7.67, 4.0; EC = "#9A9A9A"
fig = plt.figure(figsize=(W, Hh))
def letter(x, y, t): fig.text(x, y, t, fontsize=LET, fontweight="bold", va="center", ha="left")
def title(x, y, t): fig.text(x, y, t, fontsize=TIT, ha="left", va="center")
def fs(v):
    if v == 0: return "0"
    if v >= 0.1: return "%.2f" % v
    return "%.*f" % (1 - int(math.floor(math.log10(v))), v)
tab_ax = fig.add_axes([0, 0, 1, 1]); tab_ax.set_xlim(0, 1); tab_ax.set_ylim(0, 1); tab_ax.axis("off"); tab_ax.patch.set_alpha(0)
def table(x0, ytop, widths, header, rows):
    RH = 0.165 / Hh; HRH = RH * 1.7 if any("\n" in h for h in header) else RH      # a header of two lines is taller
    y = ytop
    for r, row in enumerate([header] + rows):
        h = HRH if r == 0 else RH; y -= h; x = x0
        for wd, t in zip(widths, row):
            tab_ax.add_patch(Rectangle((x, y), wd, h, fc="white", ec=EC, lw=0.4)); tab_ax.text(x + wd / 2, y + h / 2, t, ha="center", va="center", fontsize=CELL, fontweight="bold" if r == 0 else "normal", linespacing=1.1); x += wd
    return y
# ---- a: outcome of the DMS by source of the tests
letter(0.0, 0.975, "a"); title(0.02, 0.975, "Outcome of the DMS by source of the tests"); fig.text(0.02, 0.935, "{:,} variants of the DMS of 30,294 reference binders".format(sum(int(r["alternatives"]) for r in src)), fontsize=TICK, ha="left", va="center", color="#444444")
NAMES = {"generated": "generated, as published", "generated+strengthened": "generated, strengthened", "public": "public", "public+private": "public and private, as published", "public+private+strengthened": "public and private, strengthened", "unlabelled": "unlabelled, as published", "unlabelled+strengthened": "unlabelled, strengthened"}
ax = fig.add_axes([0.205, 0.585, 0.29, 0.31])
for i, r in enumerate(src):
    y = len(src) - 1 - i; x = 0.0
    for k, fc in (("binder", "black"), ("partial binder", "#A8A8A8"), ("non-binder", "white")):
        v = float(r[k]); ax.add_patch(Rectangle((x, y - 0.32), v, 0.64, fc=fc, ec="black", lw=0.5)); x += v
ax.set_xlim(0, 1); ax.set_ylim(-0.6, len(src) - 0.4); ax.set_yticks(range(len(src))); ax.set_yticklabels([NAMES[r["test_source"]] for r in src][::-1], fontsize=LAB)
ax.set_xticks([0, 0.25, 0.5, 0.75, 1]); ax.set_xticklabels(["0", "0.25", "0.5", "0.75", "1"]); ax.tick_params(labelsize=TICK, length=2); ax.tick_params(axis="y", labelsize=LAB); ax.set_xlabel("share of variants", fontsize=LAB)
for k, (lab, fc) in enumerate((("binder", "black"), ("partial binder", "#A8A8A8"), ("non-binder", "white"))):
    fig.add_artist(Rectangle((0.21 + k * 0.1, 0.485), 0.01, 0.022, transform=fig.transFigure, fc=fc, ec="black", lw=0.5)); fig.text(0.224 + k * 0.1, 0.496, lab, fontsize=TICK, va="center")
# ---- c: interface positions per reference binder
letter(0.0, 0.43, "c"); title(0.02, 0.43, "Interface positions per reference binder")
ax = fig.add_axes([0.075, 0.095, 0.42, 0.27])
xs = [a for a, _ in ip]; ys = [b for _, b in ip]; ax.bar(xs, ys, width=1.0, fc="white", ec="black", lw=0.5)
mean = sum(a * b for a, b in ip) / sum(b for _, b in ip)
nover = sum(b for a, b in ip if a > 150); ax.set_xlim(-1, 151); ax.tick_params(labelsize=TICK, length=2); ax.set_xlabel("interface positions per reference binder", fontsize=LAB); ax.set_ylabel("reference binders", fontsize=LAB)
ax.axvline(mean, color="#8A8A8A", lw=0.6, ls=(0, (3, 2))); ax.text(mean + 1, max(ys) * 0.93, "mean %.1f" % mean, fontsize=TICK, color="#555555", va="center"); ax.text(150, max(ys) * 0.5, "%d reference binders\nwith more than 150" % nover, fontsize=TICK, color="#555555", va="center", ha="right")
# ---- b: position classes
letter(0.52, 0.975, "b"); title(0.54, 0.975, "Positions of the DMS by class")
tot = sum(pc.values()); clsd = tot - pc["n_unclassified"]
ROWS = [("essential, all fail every test", "n_essential_every_test_fails"), ("essential, some pass some tests", "n_essential_some_tests_pass"), ("neutral, all pass every test", "n_neutral"), ("interface, some pass every test", "n_interface"), ("too few alternatives (fewer than 5)", "n_unclassified")]
rows = [[lab, "{:,}".format(pc[k]), fs(pc[k] / tot), "-" if k == "n_unclassified" else fs(pc[k] / clsd)] for lab, k in ROWS]
yb = table(0.54, 0.93, [0.2, 0.07, 0.07, 0.115], ["Class", "Positions", "Share of\nall positions", "Share of positions\nwith 5+ alternatives"], rows)
# ---- d: basin change
letter(0.52, yb - 0.065, "d"); title(0.54, yb - 0.065, "Passing variants far from the reference binder: share with token similarity (Jaccard) below")
rowsd = [[r["edit_distance"], fs(float(r["basin_share_below_0.8"])), fs(float(r["basin_share_below_0.7"])), fs(float(r["basin_share_below_0.5"]))] for r in bc]
table(0.54, yb - 0.095, [0.11, 0.11, 0.11, 0.11], ["Edits", "0.8", "0.7", "0.5"], rowsd)
os.makedirs(os.path.dirname(out), exist_ok=True)
fig.savefig(out + ".pdf", facecolor="w"); fig.savefig(out + ".png", facecolor="w", dpi=200); print("written", out, "mean interface positions %.2f" % mean, "positions", tot, "classified", clsd)
