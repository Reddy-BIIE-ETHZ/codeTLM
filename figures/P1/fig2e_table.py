#!/usr/bin/env python3
"""Figure 2, panel e, alternative to the plot (draft 3b, 30 November 2026): the same data as a table, rows the four ways of building the library, columns the number of edits, cells white, the value printed in every cell (no shading, 30 November 2026).
    python3 fig2e_table.py [OUT_PREFIX]"""
import csv, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import style_biayn as S
S.setup()
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", "..")
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "panels", "fig2e_table")
rows = {(r["arm"], r["edit_distance"]): float(r["pass_share"]) for r in csv.DictReader(open(os.path.join(ROOT, "source_data", "P1", "fig2f_passing_share_by_arm_and_edit_distance.csv")))}
COLS = ["2", "4", "8", "12", "16", "24", "full"]; ARMS = [("A", "DMS-guided combinatorial"), ("D", "DMS-guided plus one lethal substitution"), ("C", "random positions"), ("B", "same positions, any substitution")]
def fmt(v): return "0" if v == 0 else ("<0.001" if v < 0.001 else ("%.3f" % v if v < 0.1 else "%.2f" % v))
W, H = 0.46, 0.27
_f = plt.figure(figsize=(1, 1)); _r = _f.canvas.get_renderer()      # width of the label column from the longest label (bold header included), so that it has no spare white space
LW = max(_f.text(0, 0, t, fontsize=7.2, fontweight=("bold" if t == "Edits per variant" else "normal")).get_window_extent(_r).width / _f.dpi for t in [a[1] for a in ARMS] + ["Edits per variant"]) + 0.12; plt.close(_f); X0 = LW
FW = X0 + W * len(COLS) + 0.02; FH = 0.2 + H * (len(ARMS) + 1)
fig = plt.figure(figsize=(FW + 0.2, FH)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(-0.2, FW); ax.set_ylim(0, FH); ax.axis("off")
top = FH - 0.2; EC = "#9A9A9A"
ax.text(-0.2, FH - 0.01, "e", fontsize=11, fontweight="bold", va="top", ha="left")
ax.text(0.0, FH - 0.07, "Fraction of combinatorial library of variants that are binders (programs that pass all tests)", ha="left", va="center", fontsize=8.2)
# header row: the number of edits is a row of the table
y = top - H; ax.add_patch(Rectangle((0, y), LW, H, fc="white", ec=EC, lw=0.5)); ax.text(LW / 2, y + H / 2, "Edits per variant", ha="center", va="center", fontsize=7.2, fontweight="bold")
for j, c in enumerate(COLS):
    ax.add_patch(Rectangle((X0 + W * j, y), W, H, fc="white", ec=EC, lw=0.5)); ax.text(X0 + W * (j + 0.5), y + H / 2, c, ha="center", va="center", fontsize=7.2, fontweight="bold")
for i, (arm, lab) in enumerate(ARMS):
    y = top - H * (i + 2)
    ax.add_patch(Rectangle((0, y), LW, H, fc="white", ec=EC, lw=0.5)); ax.text(LW / 2, y + H / 2, lab, ha="center", va="center", fontsize=7.2)
    for j, c in enumerate(COLS):
        v = rows[(arm, c)]; ax.add_patch(Rectangle((X0 + W * j, y), W, H, fc="white", ec=EC, lw=0.5))
        ax.text(X0 + W * (j + 0.5), y + H / 2, fmt(v), ha="center", va="center", fontsize=7.0, color="black")
os.makedirs(os.path.dirname(out), exist_ok=True)
fig.savefig(out + ".pdf", facecolor="w", bbox_inches="tight", pad_inches=0.02); fig.savefig(out + ".png", facecolor="w", dpi=300, bbox_inches="tight", pad_inches=0.02); print("written", out)
fig.savefig(out + "_t.pdf", transparent=True, bbox_inches="tight", pad_inches=0.02)    # transparent copy for the vector assembly of Figure 2
