#!/usr/bin/env python3
"""Figure 2, panel a (draft 8): three ways of making a library of candidates, one row each. Left, the molecular library (antibody sequences); middle, the same library as microstates in a map of sequence space, screened for binding
(filled circle: binder, open circle: non-binder, shaded: the binding macrostate, a basin); right, the code library (programs). The map is the one picture that serves both vocabularies.
Design of 28 November 2026 (docs/packages/P1_binding_table/figure_design.md): no verifier box, no antigen, circles only in the maps, a map for each library. Glyphs are schematic and carry no scale.
    python3 fig2a.py [OUT_PREFIX]"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import style_biayn as S
S.setup()
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Ellipse
HERE = os.path.dirname(os.path.abspath(__file__))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "panels", "fig2a")
MONO = {"family": "monospace", "fontsize": 5.4}; CW = 0.1441
FAINT, HILITE, BASIN = "#D6D6D6", "#CFCFCF", "#E1E1E1"
fig, ax = plt.subplots(figsize=(7.2, 4.0)); ax.set_xlim(0, 18); ax.set_ylim(0.95, 10.9); ax.axis("off")
S.panel_letter(ax, os.environ.get("PANEL_LETTER", "a"), 0.0, 10.9)
def mono(x, y, t, **kw): ax.text(x, y, t, ha="left", va="center", **{**MONO, **kw}, zorder=3)
def shade(x0, y, idx): [ax.add_patch(Rectangle((x0 + k * CW - 0.005, y - 0.15), CW + 0.01, 0.30, fc=HILITE, ec="none", zorder=1)) for k in idx]
def dot(x, y, fill, r=0.085): ax.add_patch(Ellipse((x, y), 2 * r, 2 * r * 0.75, fc="black" if fill else "white", ec="black", lw=0.7, zorder=5))
DM, DC = -0.5, -1.6      # narrowing of the panel (30 November 2026): the map moves 0.5 and the code column 1.0 units to the left
for x, t in ((3.65, "molecular library"), (8.6 + DM, "binding in sequence space"), (14.3 + DC, "code library")): ax.text(x, 10.45, t, ha="center", va="center", fontsize=8.2)
# ---- sequences
ref = "EVQLVESGGGLVQP"
def sub(seq, idx, letters): s_ = list(seq); [s_.__setitem__(i, c) for i, c in zip(idx, letters)]; return "".join(s_)
rep = ["EVQLVESGGGLVQP", "QVQLQESGPGLVKP", "DIQMTQSPSSLSAS", "EIVLTQSPGTLSLS"]
scan = [(ref, [])] + [(sub(ref, [i], [c]), [i]) for i, c in [(3, "M"), (7, "A"), (11, "A")]]
comb = [(sub(ref, list(i), c), list(i)) for i, c in [((3, 5, 7), "MQA"), ((5, 11, 12), "QAE"), ((3, 7, 11), "MAA")]]
crep = ["f = lambda n: n*2", "s = sum(a)/len(a)", "for i in a: p(i)", "print(max(a))"]
rc = "s = a + b * 2"
def csub(seq, idx, letters): return sub(seq, idx, letters)
cscan = [(rc, [])] + [(csub(rc, [i], [c]), [i]) for i, c in [(0, "t"), (6, "-"), (12, "3")]]
ccomb = [(t_, [k for k in range(len(rc)) if t_[k] != rc[k]]) for t_ in ["t = a - b * 3", "s = c + a * 2", "t = c + b * 3"]]
ROWS = {1: 8.88, 2: 6.08, 3: 3.28}                                             # vertical centre of each row
SP = 0.46; XM, XC = 2.95, 13.1 + DC
for r, lines_m, lines_c in ((1, [(t, []) for t in rep], [(t, []) for t in crep]), (2, scan, cscan), (3, comb, ccomb)):
    yc = ROWS[r]; n = len(lines_m); y0 = yc + (n - 1) * SP / 2
    for k, (t, idx) in enumerate(lines_m): shade(XM, y0 - k * SP, idx); mono(XM, y0 - k * SP, t)
    n2 = len(lines_c); y2 = yc + (n2 - 1) * SP / 2
    for k, (t, idx) in enumerate(lines_c): shade(XC, y2 - k * SP, idx); mono(XC, y2 - k * SP, t)
    S.arrow(ax, (5.2, yc), (6.1 + DM, yc), ms=7); S.arrow(ax, (12.6 + DC, yc), (11.1 + DM, yc), ms=7)
for r in (2,):
    ax.text(XM, ROWS[2] + 3 * SP / 2 + 0.33, "reference binder", ha="left", va="center", fontsize=5.4, style="italic"); ax.text(XC, ROWS[2] + 3 * SP / 2 + 0.33, "reference binder", ha="left", va="center", fontsize=5.4, style="italic")
for r, (name, subc) in ((1, ("repertoire", "new clones")), (2, ("DMS", "one residue changed")), (3, ("combinatorial", "several at once"))):
    ax.text(0.15, ROWS[r] + 0.2, name, ha="left", va="center", fontsize=8.2); ax.text(0.15, ROWS[r] - 0.22, subc, ha="left", va="center", fontsize=5.9, style="italic")
for y in (7.5, 4.7): ax.plot([0.1, 17.6 + DC], [y, y], color=FAINT, lw=0.6, zorder=0)
# ---- the maps of sequence space: the same landscape sampled by each library; circles only
PX0, PX1, PH = 6.4 + DM, 10.8 + DM, 2.25
bas = [(9.55 + DM, 0.12, 2.5, 1.45, 14), (7.6 + DM, 0.58, 1.1, 0.7, -20)]                 # centre x, centre y offset from the row centre, width, height, angle
def inside(p, yc):
    for (cx_, dy, w, h, a) in bas:
        t = np.deg2rad(a); dx, dyy = p[0] - cx_, p[1] - (yc + dy); xr = dx * np.cos(t) + dyy * np.sin(t); yr = -dx * np.sin(t) + dyy * np.cos(t)
        if (xr / (w / 2)) ** 2 + (yr / (h / 2)) ** 2 <= 1: return True
    return False
rg = np.random.default_rng(21)
for r in (1, 2, 3):
    yc = ROWS[r]; ax.add_patch(Rectangle((PX0, yc - PH / 2), PX1 - PX0, PH, fc="white", ec="black", lw=0.8, zorder=0))
    for (cx_, dy, w, h, a) in bas: ax.add_patch(Ellipse((cx_, yc + dy), w, h, angle=a, fc=BASIN, ec="none", zorder=1))
    placed = []
    def put(n, cxp, cyp, sx, sy, uniform=False, force=None):
        k = 0
        while k < n:
            p = (rg.uniform(PX0 + 0.2, PX1 - 0.2), rg.uniform(yc - PH / 2 + 0.2, yc + PH / 2 - 0.2)) if uniform else (cxp + rg.normal(0, sx), cyp + rg.normal(0, sy))
            if not (PX0 + 0.15 < p[0] < PX1 - 0.15 and yc - PH / 2 + 0.15 < p[1] < yc + PH / 2 - 0.15): continue
            if any((p[0] - q[0]) ** 2 + ((p[1] - q[1]) * 0.8) ** 2 < 0.2 ** 2 for q in placed): continue
            placed.append(p); dot(p[0], p[1], inside(p, yc)); k += 1
    if r == 1:
        put(10, 0, 0, 0, 0, uniform=True)
        for p in ((7.5 + DM, yc + 0.62), (7.8 + DM, yc + 0.5)): placed.append(p); dot(p[0], p[1], True)
    elif r == 2:
        put(11, 9.55 + DM, yc + 0.12, 0.34, 0.26)
    else:
        put(14, 9.55 + DM, yc + 0.12, 0.85, 0.52)
    if r in (2, 3):
        ax.add_patch(Ellipse((9.55 + DM, yc + 0.12), 0.34, 0.34 * 0.75, fc="none", ec="black", lw=0.6, zorder=6))        # ring around the reference binder
# ---- legend, two rows
for k, (lab, fill) in enumerate((("binder (a microstate)", True), ("non-binder", False))): dot(6.5 + DM + k * 3.7, 1.85, fill); ax.text(6.68 + DM + k * 3.7, 1.85, lab, ha="left", va="center", fontsize=5.9)
ax.add_patch(Rectangle((6.4 + DM, 1.28), 0.2, 0.17, fc=BASIN, ec="black", lw=0.4)); ax.text(6.68 + DM, 1.37, "binding macrostate (basin)", ha="left", va="center", fontsize=5.9)
ax.add_patch(Ellipse((10.2 + DM, 1.37), 0.34, 0.34 * 0.75, fc="none", ec="black", lw=0.6)); ax.text(10.45 + DM, 1.37, "reference binder", ha="left", va="center", fontsize=5.9)
os.makedirs(os.path.dirname(out), exist_ok=True)
fig.savefig(out + ".pdf", bbox_inches="tight", facecolor="w"); fig.savefig(out + ".png", bbox_inches="tight", facecolor="w", dpi=300); print("written", out)
fig.savefig(out + "_t.pdf", transparent=True, bbox_inches="tight")    # transparent copy for the vector assembly of Figure 2
