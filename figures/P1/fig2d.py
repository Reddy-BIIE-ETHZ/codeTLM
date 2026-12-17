#!/usr/bin/env python3
"""Figure 2, panel d (draft 1, agreed layout of 28 November 2026): what the single-token scan recovered. One vertical stacked bar of the alternatives at every position of the 30,294 reference binders: binder (passes every test), partial binder (passes some
tests), non-binder (passes none); shades as in panel b. Source data: source_data/P1/fig2d_scan_outcome.csv (from results/gate4b/alt_split.json, scripts/gate4/dms_alt_split.py).
    python3 fig2d.py [OUT_PREFIX]"""
import csv, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import style_biayn as S
S.setup()
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", "..")
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "panels", "fig2d")
share = {r["outcome"]: float(r["share"]) for r in csv.DictReader(open(os.path.join(ROOT, "source_data", "P1", "fig2d_scan_outcome.csv"))) if r["share"]}
nref = json.load(open(os.path.join(ROOT, "results", "gate4b", "alt_split.json")))["parents"]
nalt = int([r for r in csv.DictReader(open(os.path.join(ROOT, "source_data", "P1", "fig2d_scan_outcome.csv"))) if r["outcome"] == "total"][0]["alternatives"])
ORDER = [("binder", "black"), ("partial binder", "#A8A8A8"), ("non-binder", "white")]
fig = plt.figure(figsize=(2.6, 2.3)); ax = fig.add_axes([0.25, 0.08, 0.34, 0.68])      # a little smaller since 30 November 2026 (it was 2.9 by 2.6 inches; 2.1 by 1.85 was too small)
fig.text(0.0, 0.995, "d", fontsize=11, fontweight="bold", va="top", ha="left")
XC = 0.26 + 0.26 * 0.5
XL = 0.085      # title and counts left-aligned after the panel letter (30 November 2026)
fig.text(XL, 0.955, "deep mutational scanning (DMS)", ha="left", va="center", fontsize=8.2)
fig.text(XL, 0.875, "{:,} reference binders".format(nref), ha="left", va="center", fontsize=6.2)
fig.text(XL, 0.82, "{:,} variants".format(nalt), ha="left", va="center", fontsize=6.2)
y = 0.0
for k, fc in ORDER:
    ax.add_patch(Rectangle((0, y), 1, share[k], fc=fc, ec="black", lw=0.8, zorder=2)); y += share[k]
ax.set_xlim(-0.1, 1.1); ax.set_ylim(0, 1); ax.set_xticks([]); ax.spines["bottom"].set_visible(False)
ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0]); ax.set_yticklabels(["0", "0.25", "0.5", "0.75", "1"]); ax.tick_params(axis="y", labelsize=7, length=2.5)
ax.set_ylabel("share of variants", fontsize=7.6)
y = 0.0
for k, fc in ORDER:
    ax.text(1.12, y + share[k] / 2, k, ha="left", va="center", fontsize=7.4, clip_on=False); y += share[k]
os.makedirs(os.path.dirname(out), exist_ok=True)
fig.savefig(out + ".pdf", facecolor="w", bbox_inches="tight", pad_inches=0.02); fig.savefig(out + ".png", facecolor="w", dpi=300, bbox_inches="tight", pad_inches=0.02); print("written", out)
fig.savefig(out + "_t.pdf", transparent=True, bbox_inches="tight", pad_inches=0.02)    # transparent copy for the vector assembly of Figure 2
