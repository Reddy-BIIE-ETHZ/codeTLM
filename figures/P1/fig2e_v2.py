#!/usr/bin/env python3
"""Figure 2, panel e (draft 1 of the revision of 1 December 2026): survival of combinatorial libraries. Fraction of variants that are binders (programs that pass every test) against the number of edits per variant, for four libraries:
DMS-guided combinatorial (A), same positions with any substitution (B), random positions (C) and DMS-guided plus one lethal substitution (D); 95% Wilson intervals as in the source table. The y axis is linear; the three controls, which are at the baseline (0.001 to 0.009 for D, below 0.001 for B and C beyond a few edits), are drawn as markers without lines and shifted sideways, and keyed beside the plot;
the exact values are in the source data. Right, per-edit survival of the DMS-guided library, share^(1/edits). Source data: source_data/P1/fig2e_curves.csv, from fig2f_passing_share_by_arm_and_edit_distance.csv.
    python3 fig2e_v2.py [OUT_PREFIX]"""
import csv, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import figure_style as F
F.setup()
import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", "..")
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "panels", "fig2e_draft1")
SD = os.path.join(ROOT, "source_data", "P1")
NAME = {"A": "DMS-guided combinatorial", "D": "DMS-guided plus one lethal substitution", "B": "same positions, any substitution", "C": "random positions"}
D = {k: {} for k in NAME}
for r in csv.DictReader(open(os.path.join(SD, "fig2f_passing_share_by_arm_and_edit_distance.csv"))):
    D[r["arm"]][r["edit_distance"]] = (int(r["variants"]), int(r["passing"]), float(r["pass_share"]), float(r["lo"]), float(r["hi"]))
XS = ["2", "3", "4", "6", "8", "12", "16", "24", "full"]; XI = {x: i for i, x in enumerate(XS)}; XI["full"] = len(XS) - 1 + 0.6          # a small gap before "full"
with open(os.path.join(SD, "fig2e_curves.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["library", "edits_per_variant", "variants", "binders", "share", "ci_lo", "ci_hi", "per_edit_survival", "per_edit_lo", "per_edit_hi"])
    for k in ("A", "D", "B", "C"):
        for x in XS:
            n, c, s, lo, hi = D[k][x]; pe = ("%.5f" % s ** (1 / int(x)), "%.5f" % lo ** (1 / int(x)), "%.5f" % hi ** (1 / int(x))) if (x != "full" and s > 0) else ("", "", "")
            w.writerow([NAME[k], x, n, c, "%.6f" % s, "%.6f" % lo, "%.6f" % hi, *pe])
FW, FH = 5.85, 2.4
fig = plt.figure(figsize=(FW, FH))
ax = fig.add_axes([0.52 / FW, 0.46 / FH, 3.50 / FW, 1.62 / FH]); ax2 = fig.add_axes([4.85 / FW, 0.46 / FH, 0.82 / FW, 1.62 / FH])
F.panel_letter(fig, os.environ.get("PANEL_LETTER", "e"), 0.0, 0.995)
STY = {"A": dict(color=F.INK, filled=True, dx=0.0), "D": dict(color=F.MID, filled=True, dx=0.20), "B": dict(color=F.INK, filled=False, dx=-0.20), "C": dict(color=F.MID, filled=False, dx=0.0)}
for k in ("B", "C", "D", "A"):
    s = STY[k]; xs = [XI[x] for x in XS]
    if k == "A": ax.plot(xs[:-1], [D[k][x][2] for x in XS[:-1]], color=s["color"], lw=0.8, zorder=2)      # a line only for the library that survives; the controls are at the baseline (markers only); the full library is a separate point
    for x_ in XS:
        n, c, sh, lo, hi = D[k][x_]; x = XI[x_] + (s["dx"] if k != "A" else 0.0)
        if hi > lo: ax.plot([x, x], [lo, hi], color=s["color"], lw=0.8, zorder=2)
        ax.plot([x], [sh], zorder=3, clip_on=False, **F.marker(s["filled"], s["color"], ms=F.MS if k == "A" else 4.4))
# key inside the plot, lower left (free below the curve): symbols as in the plot; the three controls overlap at the baseline, so they are keyed and shifted sideways by 0.2 category widths
KX = 0.3
for k, y, txt in (("A", 0.50, "DMS-guided combinatorial"), ("D", 0.42, "DMS-guided plus one lethal substitution"), ("C", 0.34, "random positions"), ("B", 0.26, "same positions, any substitution")):
    s = STY[k]; ax.plot([KX], [y], clip_on=False, zorder=3, **F.marker(s["filled"], s["color"], ms=F.MS if k == "A" else 4.4)); ax.text(KX + 0.3, y, txt, ha="left", va="center", fontsize=F.FS_NOTE, clip_on=False)
ax.set_ylim(0, 1.0); ax.set_xlim(-0.4, XI["full"] + 0.4); ax.set_xticks([XI[x] for x in XS]); ax.set_xticklabels(XS, fontsize=F.FS_TICK)
ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0]); ax.set_yticklabels(["0", "0.25", "0.5", "0.75", "1"], fontsize=F.FS_TICK)
ax.set_xlabel("edits per variant", fontsize=F.FS_LABEL); ax.set_ylabel("fraction of variants that are binders", fontsize=F.FS_LABEL)
# per-edit survival of the DMS-guided library
xs2 = [XI[x] for x in XS[:-1]]; ps = [D["A"][x][2] ** (1 / int(x)) for x in XS[:-1]]; lo = [D["A"][x][3] ** (1 / int(x)) for x in XS[:-1]]; hi = [D["A"][x][4] ** (1 / int(x)) for x in XS[:-1]]
ax2.plot(xs2, ps, color=F.INK, lw=0.8, zorder=2)
for x, p, l, h in zip(xs2, ps, lo, hi): ax2.plot([x, x], [l, h], color=F.INK, lw=0.8, zorder=2); ax2.plot([x], [p], zorder=3, clip_on=False, **F.marker(True, F.INK, ms=4.2))
ax2.set_ylim(0.95, 1.0); ax2.set_xlim(-0.4, 7.4); ax2.set_xticks([0, 2, 4, 6]); ax2.set_xticklabels(["2", "4", "8", "16"], fontsize=F.FS_TICK)
ax2.set_yticks([0.95, 0.975, 1.0]); ax2.set_yticklabels(["0.95", "0.975", "1"], fontsize=F.FS_TICK); ax2.set_xlabel("edits", fontsize=F.FS_LABEL); ax2.set_title("per-edit survival", fontsize=F.FS_NOTE + 0.4, pad=4)
ax2.text(0.04, 0.05, "0.996 to 0.959", transform=ax2.transAxes, fontsize=F.FS_SMALL, ha="left", va="bottom")
F.save(fig, out)
