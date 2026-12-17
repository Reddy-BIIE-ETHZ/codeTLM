#!/usr/bin/env python3
"""Figure S1 (draft 1, 30 November 2026): the table. a, the inclusion and deduplication funnel (white table); b, clonotypes per problem by Jaccard threshold and level of abstraction (white table); c, the share of failing programs by the fraction of tests they pass (histogram);
d, the failing test runs by outcome for each lineage (stacked bars). Drawn at its final size (type as in Figure 2 after scaling).
Source data: source_data/P1/figS4_inclusion_funnel.csv, figS2_clonotypes_by_threshold.csv, fig2c_failing_fraction_of_tests_passed.csv, fig2d_failing_runs_by_letter.csv.
    python3 figS1.py [OUT_PREFIX]"""
import collections, csv, math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import style_biayn as S
S.setup()
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
HERE = os.path.dirname(os.path.abspath(__file__)); SD = os.path.join(HERE, "..", "..", "source_data", "P1"); out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "figS1")
R = lambda f: list(csv.DictReader(open(os.path.join(SD, f))))
fun = R("figS4_inclusion_funnel.csv"); clo = R("figS2_clonotypes_by_threshold.csv"); ff = R("fig2c_failing_fraction_of_tests_passed.csv"); let = R("fig2d_failing_runs_by_letter.csv")
TIT, LAB, TICK, CELL, LET = 6.4, 5.6, 5.4, 5.5, 8.5
W, Hh = 7.67, 3.3; EC = "#9A9A9A"
fig = plt.figure(figsize=(W, Hh))
def letter(x, y, t): fig.text(x, y, t, fontsize=LET, fontweight="bold", va="center", ha="left")
def title(x, y, t): fig.text(x, y, t, fontsize=TIT, ha="left", va="center")
tab_ax = fig.add_axes([0, 0, 1, 1]); tab_ax.set_xlim(0, 1); tab_ax.set_ylim(0, 1); tab_ax.axis("off"); tab_ax.patch.set_alpha(0)
RH = 0.165 / Hh
def cellbox(x, y, w, h, t, bold=False):
    tab_ax.add_patch(Rectangle((x, y), w, h, fc="white", ec=EC, lw=0.4)); tab_ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=CELL, fontweight="bold" if bold else "normal", linespacing=1.1)
def table(x0, ytop, widths, headers, rows):
    """headers: list of header rows, each a list of (text, span) cells"""
    y = ytop
    for hr in headers:
        y -= RH; x = x0; ci = 0
        for t, sp in hr: w = sum(widths[ci:ci + sp]); cellbox(x, y, w, RH, t, True); x += w; ci += sp
    for row in rows:
        y -= RH; x = x0
        for wd, t in zip(widths, row): cellbox(x, y, wd, RH, t); x += wd
    return y
# ---- a: funnel
letter(0.0, 0.975, "a"); title(0.02, 0.975, "Inclusion and deduplication of the problems")
base = float(fun[0]["problems"])
ya = table(0.02, 0.935, [0.25, 0.085, 0.115], [[("Step", 1), ("Problems", 1), ("Share of downloaded", 1)]], [["downloaded" if r["stage"] == "records" else r["stage"], "{:,}".format(int(r["problems"])), "%.2f" % (int(r["problems"]) / base)] for r in fun])
# ---- b: clonotypes
letter(0.52, 0.975, "b"); title(0.54, 0.975, "Clonotypes per problem by Jaccard similarity threshold"); fig.text(0.54, 0.935, "112 programs per problem: 7 lineages, 16 draws each", fontsize=TICK, ha="left", va="center", color="#444444")
LV = {"token": "tokens", "names": "names normalised", "tree": "syntax tree"}; c = {(r["level"], r["threshold"]): r for r in clo}
rows = [[LV[l]] + sum(([("%.1f" % float(c[(l, t)]["all"])), ("%.1f" % float(c[(l, t)]["passing"]))] for t in ("0.5", "0.7", "0.8")), []) for l in ("token", "names", "tree")]
yb = table(0.54, 0.915, [0.11, 0.055, 0.055, 0.055, 0.055, 0.055, 0.055], [[("Level of abstraction", 1), ("0.5", 2), ("0.7", 2), ("0.8", 2)], [("", 1)] + [("all", 1), ("passing", 1)] * 3], rows)
# ---- c: failing programs by fraction of tests passed
letter(0.0, 0.56, "c"); title(0.02, 0.56, "Failing programs by the fraction of tests they pass")
pool = [0] * 10
for r in ff: pool[int(r["bin"])] += int(r["failing_programs"])
T = sum(pool); ax = fig.add_axes([0.075, 0.12, 0.40, 0.37])
ax.bar([(i + 0.5) / 10 for i in range(10)], [p / T for p in pool], width=0.1, fc="white", ec="black", lw=0.6)
ax.set_xlim(0, 1); ax.set_ylim(0, 0.75); ax.tick_params(labelsize=TICK, length=2); ax.set_xlabel("fraction of tests passed", fontsize=LAB); ax.set_ylabel("share of failing programs", fontsize=LAB)
ax.text(0.98, 0.7, "{:,} failing programs".format(T), fontsize=TICK, ha="right", va="center", color="#444444")
# ---- d: failing test runs by outcome, per lineage
letter(0.52, 0.56, "d"); title(0.54, 0.56, "Failing test runs by outcome, for each lineage")
by = collections.OrderedDict()
for r in let: by.setdefault(r["lineage"], {})[r["letter"]] = int(r["runs"])
ax = fig.add_axes([0.64, 0.12, 0.34, 0.33]); names = list(by)
for i, nme in enumerate(names):
    y = len(names) - 1 - i; t = sum(by[nme].values()); x = 0.0
    for k, fc in (("w", "black"), ("r", "#A8A8A8"), ("t", "white")):
        v = by[nme][k] / t; ax.add_patch(Rectangle((x, y - 0.32), v, 0.64, fc=fc, ec="black", lw=0.5)); x += v
ax.set_xlim(0, 1); ax.set_ylim(-0.6, len(names) - 0.4); ax.set_yticks(range(len(names))); ax.set_yticklabels(names[::-1], fontsize=LAB)
ax.set_xticks([0, 0.25, 0.5, 0.75, 1]); ax.set_xticklabels(["0", "0.25", "0.5", "0.75", "1"]); ax.tick_params(labelsize=TICK, length=2); ax.tick_params(axis="y", labelsize=LAB); ax.set_xlabel("share of failing test runs", fontsize=LAB)
for k, (lab, fc) in enumerate((("wrong answer", "black"), ("runtime error", "#A8A8A8"), ("timeout", "white"))):
    fig.add_artist(Rectangle((0.645 + k * 0.105, 0.505), 0.01, 0.025, transform=fig.transFigure, fc=fc, ec="black", lw=0.5)); fig.text(0.659 + k * 0.105, 0.517, lab, fontsize=TICK, va="center")
os.makedirs(os.path.dirname(out), exist_ok=True)
fig.savefig(out + ".pdf", facecolor="w"); fig.savefig(out + ".png", facecolor="w", dpi=200); print("written", out, "failing programs", T, "first bin %.3f" % (pool[0] / T))
