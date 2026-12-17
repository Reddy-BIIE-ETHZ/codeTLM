#!/usr/bin/env python3
"""Figure 2, panel e (draft 1, layout agreed with the expert on 30 November 2026): the focused library. Share of variants that are binders (pass every test of their problem) against the number of token edits, for four ways of choosing the positions and substitutions:
the tolerance map (interface positions with the alternatives that passed alone, arm A), any alternative at the interface positions (arm B), random positions (arm C), the map plus one essential position (arm D). Log y axis; open marker where fewer than 30 variants passed (no interval drawn);
a point with no passing variant is not drawn. Source data: source_data/P1/fig2f_passing_share_by_arm_and_edit_distance.csv (old numbering, renamed at assembly), from results/gate5.
    python3 fig2e.py [OUT_PREFIX]"""
import csv, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import style_biayn as S
S.setup()
import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", "..")
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "panels", "fig2e")
rows = list(csv.DictReader(open(os.path.join(ROOT, "source_data", "P1", "fig2f_passing_share_by_arm_and_edit_distance.csv"))))
XFULL = 28
def xv(e): return XFULL if e == "full" else int(e)
STYLE = {"A": dict(c="black", lw=0.7, lab="tolerance map"), "B": dict(c="#B0B0B0", lw=0, lab="any alternative"),
         "C": dict(c="#808080", lw=0, lab="random positions"), "D": dict(c="#404040", lw=0, lab="map plus one essential position")}
fig = plt.figure(figsize=(3.0, 2.75)); ax = fig.add_axes([0.2, 0.16, 0.76, 0.75])
fig.text(0.0, 0.99, "e", fontsize=11, fontweight="bold", va="top", ha="left")
fig.text(0.2 + 0.76 * 0.5, 0.975, "focused library", ha="center", va="center", fontsize=8.2)
for arm in "BCDA":
    st = STYLE[arm]; pts = [(xv(r["edit_distance"]), float(r["pass_share"]), float(r["lo"]), float(r["hi"]), int(r["passing"])) for r in rows if r["arm"] == arm]
    pts.sort(); inner = [p for p in pts if p[0] != XFULL]
    if st["lw"]: ax.plot([p[0] for p in inner], [p[1] for p in inner], color=st["c"], lw=st["lw"], zorder=2)
    for x, y, lo, hi, n in pts:
        solid = n >= 30
        ax.plot([x], [y], marker="o", ms=3.6, mfc=st["c"] if solid else "white", mec=st["c"], mew=0.8, ls="none", zorder=3)
        if solid: ax.plot([x, x], [lo, hi], color=st["c"], lw=0.6, zorder=2)
ax.set_ylim(0, 1.0); ax.set_xlim(0.5, 29.0)
ax.set_xticks([2, 4, 8, 12, 16, 24, XFULL]); ax.set_xticklabels(["2", "4", "8", "12", "16", "24", "full"]); ax.tick_params(axis="both", labelsize=7, length=2.5)
ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0]); ax.set_yticklabels(["0", "0.25", "0.5", "0.75", "1"])
ax.set_xlabel("edits per variant", fontsize=7.6); ax.set_ylabel("share of variants that are binders", fontsize=7.6)
ax.spines["bottom"].set_bounds(0.5, 25.0)      # gap in the axis before the full-interface point
ax.plot([27.0, 29.0], [0, 0], color="black", lw=0.8, clip_on=False)
# legend: line weights and grey levels as drawn, circles only
y0 = 0.30
for i, arm in enumerate("ABCD"):
    st = STYLE[arm]; yy = y0 - 0.075 * i
    ax.plot([11.5], [yy], marker="o", ms=3.4, mfc=st["c"], mec=st["c"], ls="none")
    ax.text(12.5, yy, st["lab"], ha="left", va="center", fontsize=6.8)
os.makedirs(os.path.dirname(out), exist_ok=True)
fig.savefig(out + ".pdf", facecolor="w", bbox_inches="tight", pad_inches=0.02); fig.savefig(out + ".png", facecolor="w", dpi=300, bbox_inches="tight", pad_inches=0.02); print("written", out)
