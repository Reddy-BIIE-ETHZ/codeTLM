#!/usr/bin/env python3
"""Figure S3 (draft 1, layout agreed with the expert on 30 November 2026): the split and cross-binding. a, the nearest training problem of each of the 1,861 held-out problems of split v2, in the encoder of the TLM and in an independent sentence encoder (histograms);
b, the share of held-out problems at or above a cosine threshold, both encoders (table); c, cross-binding by rank of the neighbour (table). Drawn at its final size (type as in Figure 2 after scaling: 6.4 pt titles, 5.6 pt labels, 5.4 pt table cells).
Source data: source_data/P1/fig2g_nearest_training_problem.csv, figS3_leakage_by_threshold_v2.csv, figS7_neighbour_panel.csv.
    python3 figS3.py [OUT_PREFIX]"""
import csv, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import style_biayn as S
S.setup()
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
HERE = os.path.dirname(os.path.abspath(__file__)); SD = os.path.join(HERE, "..", "..", "source_data", "P1"); out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "figS3")
nt = list(csv.DictReader(open(os.path.join(SD, "fig2g_nearest_training_problem.csv")))); tl = np.array([float(r["nearest_train_cosine_tlm"]) for r in nt]); bg = np.array([float(r["nearest_train_cosine_bge"]) for r in nt])
s3 = list(csv.DictReader(open(os.path.join(SD, "figS3_leakage_by_threshold_v2.csv")))); s7 = {r["bin"]: r for r in csv.DictReader(open(os.path.join(SD, "figS7_neighbour_panel.csv"))) if r["kind"] == "rank"}
TIT, LAB, TICK, CELL, LET = 6.4, 5.6, 5.4, 5.5, 8.5
W, Hh = 7.67, 3.5
fig = plt.figure(figsize=(W, Hh)); EC = "#9A9A9A"
# ---- a: histogram of the encoder of the split (draft 3: the independent encoder only in table b)
fig.text(0.0, 0.995, "a", fontsize=LET, fontweight="bold", va="top", ha="left")
fig.text(0.02, 0.965, "Nearest training problem of each held-out problem", fontsize=TIT, ha="left", va="center")
QW, BG = "Qwen2.5-Coder-7B", "bge-base-en-v1.5"
ax = fig.add_axes([0.075, 0.17, 0.40, 0.68])
ax.hist(tl, bins=np.arange(0.15, 0.7201, 0.02), histtype="step", color="black", lw=0.7, label="held-out problems")
ax.axvline(0.70, color="#9A9A9A", lw=0.6, ls=(0, (3, 2)), label="limit of the split (0.70)")
ax.set_xlim(0.2, 0.75); ax.tick_params(labelsize=TICK, length=2); ax.set_xlabel("cosine to the nearest training problem (%s)" % QW, fontsize=LAB); ax.set_ylabel("held-out problems", fontsize=LAB)
ax.legend(fontsize=TICK, frameon=False, loc="upper left", handlelength=1.6, borderaxespad=0.2)
# ---- tables on the right
def table(x0, ytop, widths, header, rows, title, letter):
    fig.text(x0 - 0.005, ytop + 0.045, letter, fontsize=LET, fontweight="bold", va="center", ha="right")
    fig.text(x0, ytop + 0.045, title, fontsize=TIT, ha="left", va="center")
    RH = 0.165 / Hh; x = x0; ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off"); ax.patch.set_alpha(0)
    for r, row in enumerate([header] + rows):
        x = x0
        for c, (wd, t) in enumerate(zip(widths, row)):
            y = ytop - (r + 1) * RH
            ax.add_patch(Rectangle((x, y), wd, RH, fc="white", ec=EC, lw=0.4)); ax.text(x + wd / 2, y + RH / 2, t, ha="center", va="center", fontsize=CELL, fontweight="bold" if r == 0 else "normal"); x += wd
    return ytop - (len(rows) + 1) * RH
import math
def fs(v):      # two significant digits below 0.1, two decimals from 0.1 (values are never printed as "<")
    if v == 0: return "0"
    if v >= 0.1: return "%.2f" % v
    return "%.*f" % (1 - int(math.floor(math.log10(v))), v)
rowsb = [[QW, "%.2f" % float(r["threshold"]), fs(float(r["share_heldout_above"]))] for r in s3 if r["encoder"] == "tlm"] + [[BG, "%.2f" % float(r["threshold"]), fs(float(r["share_heldout_above"]))] for r in s3 if r["encoder"] == "bge"]
yb = table(0.54, 0.925, [0.17, 0.115, 0.155], ["Encoder", "Cosine at or above", "Held-out problems"], rowsb, "Held-out problems with a training problem at or above a cosine", "b")
ORDER = [("rank 1", "nearest problem"), ("rank 2 to 5", "2nd to 5th"), ("rank 6 to 10", "6th to 10th"), ("rank 11 to 20", "11th to 20th"), ("random", "random problems")]
rowsc = [[lab, "{:,}".format(int(s7[k]["runs"])), fs(float(s7[k]["share_passing_all"]))] for k, lab in ORDER]
table(0.54, yb - 0.095, [0.17, 0.115, 0.155], ["Other problem", "Pairs", "Programs that are binders"], rowsc, "Binders of other problems, by rank of the other problem", "c")
os.makedirs(os.path.dirname(out), exist_ok=True)
fig.savefig(out + ".pdf", facecolor="w"); fig.savefig(out + ".png", facecolor="w", dpi=200); print("written", out)
