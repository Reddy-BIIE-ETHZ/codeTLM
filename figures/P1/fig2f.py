#!/usr/bin/env python3
"""Figure 2, panel f (draft 1, layout agreed with the expert on 30 November 2026): the split and the cross-binding between problems, one table. Rows: bins of the similarity of the other problem (statement cosine in the encoder of the TLM, layer 14, standardised).
Column 1: share of program-problem pairs (a reference binder and one of its 20 nearest other problems) in which the program passes every test of the other problem (source_data/P1/figS7_neighbour_panel.csv, kind cos, near bins).
Column 2: share of the 1,861 held-out problems of split v2 whose nearest training problem falls in the bin (binned from source_data/P1/fig2g_nearest_training_problem.csv). Writes source_data/P1/fig2f_split_and_cross_binding.csv.
    python3 fig2f.py [OUT_PREFIX]"""
import csv, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import style_biayn as S
S.setup()
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", ".."); SD = os.path.join(ROOT, "source_data", "P1")
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "panels", "fig2f")
s7 = {r["bin"]: r for r in csv.DictReader(open(os.path.join(SD, "figS7_neighbour_panel.csv"))) if r["kind"] == "cos" and r["bin"].startswith("near")}
nt = [float(r["nearest_train_cosine_tlm"]) for r in csv.DictReader(open(os.path.join(SD, "fig2g_nearest_training_problem.csv")))]
BINS = [("0.9 or more", "near, cosine 0.9 or more", 0.9, 9), ("0.8 to 0.9", "near, cosine 0.8 to 0.9", 0.8, 0.9), ("0.7 to 0.8", "near, cosine 0.7 to 0.8", 0.7, 0.8), ("0.6 to 0.7", "near, cosine 0.6 to 0.7", 0.6, 0.7), ("below 0.6", "near, cosine below 0.6", -9, 0.6)]
rows = []
for lab, key, lo, hi in BINS:
    r = s7[key]; k = sum(1 for x in nt if lo <= x < hi)
    rows.append((lab, int(r["runs"]), int(r["runs_passing_all_tests"]), float(r["share_passing_all"]), k, k / len(nt)))
with open(os.path.join(SD, "fig2f_split_and_cross_binding.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["cosine_bin", "pairs", "pairs_passing_every_test_of_other_problem", "share_pairs_passing", "heldout_problems_nearest_training_in_bin", "share_heldout_problems"]); [w.writerow(r) for r in rows]
def fmt(v): return "0" if v == 0 else ("<0.001" if v < 0.001 else ("%.3f" % v if v < 0.1 else "%.2f" % v))
HD = "Similarity of the other problem (cosine)"; C1 = "Programs that are binders of the other problem"; C2 = "Held-out problems whose nearest training problem is in the bin"
_f = plt.figure(figsize=(1, 1)); _r = _f.canvas.get_renderer()
LW = max(_f.text(0, 0, t, fontsize=7.2).get_window_extent(_r).width / _f.dpi for t, _ in [(r[0], 0) for r in rows]) + 0.14; plt.close(_f)
LW = max(LW, 1.0); CW = 1.3; H = 0.27; HH = 0.55; X0 = LW
FW = X0 + 2 * CW + 0.02; FH = 0.2 + HH + H * len(rows)
fig = plt.figure(figsize=(FW + 0.2, FH)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(-0.2, FW); ax.set_ylim(0, FH); ax.axis("off")
top = FH - 0.2; EC = "#9A9A9A"
ax.text(-0.2, FH - 0.01, "f", fontsize=11, fontweight="bold", va="top", ha="left")
ax.text(0.0, FH - 0.07, "Binders of other problems and held-out problems, by similarity of the other problem", ha="left", va="center", fontsize=8.2)
import textwrap
def cell(x, y, w, h, text, bold=False, ha="center", fc="white", color="black", fs=7.0):
    ax.add_patch(Rectangle((x, y), w, h, fc=fc, ec=EC, lw=0.5)); ax.text(x + (0.06 if ha == "left" else w / 2), y + h / 2, text, ha=ha, va="center", fontsize=fs, fontweight="bold" if bold else "normal", color=color, linespacing=1.25)
y = top - HH; cell(0, y, LW, HH, "\n".join(textwrap.wrap(HD, 17)), bold=True)
cell(X0, y, CW, HH, "\n".join(textwrap.wrap(C1, 21)), bold=True); cell(X0 + CW, y, CW, HH, "\n".join(textwrap.wrap(C2, 23)), bold=True)
for i, (lab, n, k, v1, kh, v2) in enumerate(rows):
    y = top - HH - H * (i + 1); cell(0, y, LW, H, lab, fs=7.2)
    for j, v in enumerate((v1, v2)):
        ax.add_patch(Rectangle((X0 + CW * j, y), CW, H, fc="white", ec=EC, lw=0.5))
        ax.text(X0 + CW * (j + 0.5), y + H / 2, fmt(v), ha="center", va="center", fontsize=7.0, color="black")
os.makedirs(os.path.dirname(out), exist_ok=True)
fig.savefig(out + ".pdf", facecolor="w", bbox_inches="tight", pad_inches=0.02); fig.savefig(out + ".png", facecolor="w", dpi=300, bbox_inches="tight", pad_inches=0.02); print("written", out)
fig.savefig(out + "_t.pdf", transparent=True, bbox_inches="tight", pad_inches=0.02)    # transparent copy for the vector assembly of Figure 2
