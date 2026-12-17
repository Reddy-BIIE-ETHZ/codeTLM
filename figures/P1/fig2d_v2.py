#!/usr/bin/env python3
"""Figure 2, panel d (draft 1 of the revision of 1 December 2026): two stacked bars side by side. Left, the alternatives at every position of the 30,294 reference binders (78,184,337 variants): binder, partial binder, non-binder.
Right, the classified positions (4,171,438 of 4,969,097): essential (every substitution fails some test; two source classes merged), interface, neutral. Shades: black, grey, white as in panel b.
Source data: source_data/P1/fig2d_bars.csv, from fig2d_scan_outcome.csv and fig2e_position_classes.csv.
    python3 fig2d_v2.py [OUT_PREFIX]"""
import csv, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import figure_style as F
F.setup()
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", "..")
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "panels", "fig2d_draft1")
SD = os.path.join(ROOT, "source_data", "P1")
sc = {r["outcome"]: r for r in csv.DictReader(open(os.path.join(SD, "fig2d_scan_outcome.csv")))}
pc = {r["class"]: int(r["positions"]) for r in csv.DictReader(open(os.path.join(SD, "fig2e_position_classes.csv")))}
nalt = int(sc["total"]["alternatives"]); nref = 30294                                   # reference binders: gate4b/alt_split.json (as fig2d.py)
ess = pc["n_essential_every_test_fails"] + pc["n_essential_some_tests_pass"]; itf = pc["n_interface"]; neu = pc["n_neutral"]; classified = ess + itf + neu; allpos = classified + pc["n_unclassified"]
var = [("binder", int(sc["binder"]["alternatives"]), F.INK), ("partial binder", int(sc["partial binder"]["alternatives"]), F.MID), ("non-binder", int(sc["non-binder"]["alternatives"]), F.WHITE)]
pos = [("essential", ess, F.INK), ("interface", itf, F.MID), ("neutral", neu, F.WHITE)]
with open(os.path.join(SD, "fig2d_bars.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["bar", "segment", "count", "share_of_bar", "denominator", "note"])
    for n, c, _ in var: w.writerow(["variants", n, c, "%.4f" % (c / nalt), nalt, "alternatives at every position of %d reference binders" % nref])
    for n, c, _ in pos: w.writerow(["positions", n, c, "%.4f" % (c / classified), classified, "classified positions of %d; essential = every substitution fails every test (%d) + some tests pass (%d)" % (allpos, pc["n_essential_every_test_fails"], pc["n_essential_some_tests_pass"])])
    w.writerow(["positions", "unclassified (not drawn)", pc["n_unclassified"], "%.4f" % (pc["n_unclassified"] / allpos), allpos, "fewer than 5 alternatives classified"])
FW, FH = 3.9, 2.45
fig = plt.figure(figsize=(FW, FH)); ax = fig.add_axes([0.14, 0.07, 0.84, 0.62])
F.panel_letter(fig, os.environ.get("PANEL_LETTER", "d"), 0.0, 0.995)
fig.text(0.085, 0.965, "deep mutational scanning (DMS)", ha="left", va="center", fontsize=F.FS_HEAD)
X0, X1, BW = 0.0, 3.0, 1.0
for x0, segs, tot in ((X0, var, nalt), (X1, pos, classified)):
    y = 0.0
    for n, c, fc in segs:
        s = c / tot; ax.add_patch(Rectangle((x0, y), BW, s, fc=fc, ec=F.INK, lw=0.8, zorder=2))
        ax.text(x0 + BW + 0.12, y + s / 2, "%s  %.1f%%" % (n, 100 * s), ha="left", va="center", fontsize=F.FS_LABEL, clip_on=False); y += s
ax.set_xlim(-0.35, 4.9); ax.set_ylim(0, 1); ax.set_xticks([]); ax.spines["bottom"].set_visible(False)
ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0]); ax.set_yticklabels(["0", "0.25", "0.5", "0.75", "1"]); ax.tick_params(axis="y", labelsize=F.FS_TICK, length=2.5); ax.set_ylabel("share", fontsize=F.FS_LABEL)
# headings of the two bars (in axes coordinates, above the bars)
ax.text(X0 + BW / 2, 1.27, "variants", ha="center", va="center", fontsize=F.FS_HEAD, clip_on=False)
ax.text(X0 + BW / 2, 1.115, "{:,} variants of\n{:,} reference binders".format(nalt, nref), ha="center", va="center", fontsize=F.FS_SMALL + 0.3, clip_on=False, linespacing=1.15)
ax.text(X1 + BW / 2, 1.27, "positions", ha="center", va="center", fontsize=F.FS_HEAD, clip_on=False)
ax.text(X1 + BW / 2, 1.115, "{:.2f}M classified\n(of {:.2f}M positions)".format(classified / 1e6, allpos / 1e6), ha="center", va="center", fontsize=F.FS_SMALL + 0.3, clip_on=False, linespacing=1.15)
F.save(fig, out)
print({n: "%.3f" % (c / nalt) for n, c, _ in var}, {n: "%.3f" % (c / classified) for n, c, _ in pos}, classified, allpos)
