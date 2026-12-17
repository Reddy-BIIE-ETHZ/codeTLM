#!/usr/bin/env python3
"""Figure 2, panel f (draft 1 of the revision of 1 December 2026): cross-binding against the split. Five bins of the statement cosine between a program's own problem and another problem, from low to high. Grey bars: share of held-out problems whose nearest training problem falls
in the bin (zero from 0.7 up: the split limit). Black circles joined by a line: share of programs that are binders of the other problem (pass every one of its tests), with 95% Wilson intervals. The dashed line marks the split limit, cosine 0.70.
Source data: source_data/P1/fig2f_curves.csv, from fig2f_split_and_cross_binding.csv (audited table of A1).
    python3 fig2f_v2.py [OUT_PREFIX]"""
import csv, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import figure_style as F
F.setup()
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", "..")
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "panels", "fig2f_draft1")
SD = os.path.join(ROOT, "source_data", "P1")
rows = {r["cosine_bin"]: r for r in csv.DictReader(open(os.path.join(SD, "fig2f_split_and_cross_binding.csv")))}
BINS = [("below 0.6", "<0.6"), ("0.6 to 0.7", "0.6–0.7"), ("0.7 to 0.8", "0.7–0.8"), ("0.8 to 0.9", "0.8–0.9"), ("0.9 or more", "≥0.9")]
def wilson(k, n, z=1.96):
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d; return c - h, c + h
with open(os.path.join(SD, "fig2f_curves.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["cosine_bin", "pairs", "pairs_binding_every_test_of_other_problem", "share_pairs", "ci_lo", "ci_hi", "heldout_problems_nearest_training_in_bin", "share_heldout_problems"])
    for key, _ in BINS:
        r = rows[key]; n, k = int(r["pairs"]), int(r["pairs_passing_every_test_of_other_problem"]); lo, hi = wilson(k, n)
        w.writerow([key, n, k, "%.6f" % (k / n), "%.6f" % lo, "%.6f" % hi, r["heldout_problems_nearest_training_in_bin"], "%.6f" % float(r["share_heldout_problems"])])
FW, FH = 4.65, 2.35
fig = plt.figure(figsize=(FW, FH)); ax = fig.add_axes([0.58 / FW, 0.62 / FH, 3.90 / FW, 1.45 / FH])
F.panel_letter(fig, os.environ.get("PANEL_LETTER", "f"), 0.0, 0.995)
xs = np.arange(len(BINS))
for i, (key, lab) in enumerate(BINS):
    r = rows[key]; s = float(r["share_heldout_problems"])
    if s > 0: ax.add_patch(Rectangle((i - 0.32, 0), 0.64, s, fc=F.LIGHT, ec=F.MID, lw=0.7, zorder=1))
    else: ax.text(i, 0.012, "0", ha="center", va="bottom", fontsize=F.FS_NOTE, color=F.MID, zorder=1)
ys = []; 
for i, (key, lab) in enumerate(BINS):
    r = rows[key]; n, k = int(r["pairs"]), int(r["pairs_passing_every_test_of_other_problem"]); lo, hi = wilson(k, n); ys.append(k / n)
    ax.plot([i, i], [lo, hi], color=F.INK, lw=F.LW, zorder=3)
ax.plot(xs, ys, color=F.INK, lw=0.8, zorder=2)
for i, y in enumerate(ys): ax.plot([i], [y], zorder=4, clip_on=False, **F.marker(True, F.INK))
ax.axvline(1.5, color=F.INK, lw=0.7, ls=(0, (3, 2)), zorder=0); ax.text(1.5, 1.045, "split limit, cosine 0.70", ha="center", va="bottom", fontsize=F.FS_NOTE, clip_on=False)
ax.set_xlim(-0.55, len(BINS) - 0.45); ax.set_ylim(0, 1.0); ax.set_xticks(xs); ax.set_xticklabels([l for _, l in BINS], fontsize=F.FS_TICK)
ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0]); ax.set_yticklabels(["0", "0.25", "0.5", "0.75", "1"], fontsize=F.FS_TICK)
ax.set_xlabel("cosine similarity to the other problem", fontsize=F.FS_LABEL); ax.set_ylabel("share", fontsize=F.FS_LABEL)
# key (symbols as in the plot), upper left, above the first bar and left of the split limit
ax.add_patch(Rectangle((-0.50, 0.905), 0.14, 0.045, fc=F.LIGHT, ec=F.MID, lw=0.7, clip_on=False)); ax.text(-0.31, 0.93, "held-out problems, nearest\ntraining problem in the bin", ha="left", va="center", fontsize=6.2, linespacing=1.1)
ax.plot([-0.43], [0.78], clip_on=False, **F.marker(True, F.INK, ms=4.4)); ax.text(-0.31, 0.78, "programs that are binders\nof the other problem", ha="left", va="center", fontsize=6.2, linespacing=1.1)
F.save(fig, out)
print([round(y, 4) for y in ys])
