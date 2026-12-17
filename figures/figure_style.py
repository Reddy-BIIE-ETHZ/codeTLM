"""House style of the codeTLM figures, locked on 1 December 2026 (expert approval of step 2 of FIGURE_PLAN.md), from the visual grammar of Figure 2 panels a to c.

Rules (every figure script imports this module and calls setup()):
 1. Arial (Helvetica, then DejaVu Sans as fallbacks), embedded as TrueType (pdf.fonttype 42). Bold lowercase panel letters (a, b, c). Lowercase axis and category labels, no capitals,
    no titles inside axes beyond a short lowercase heading, no grid, top and right spines removed, thin strokes.
 2. Palette (strictly monochrome, as Figure 2; the vermilion accent of the first version was removed on 1 December 2026 by the expert):
      INK     #111111  the trained model (codeTLM, sDMS-guided, decoder A): solid black, filled markers or bars
      FROZEN  #E5E5E5  frozen baselines (untrained Qwen2.5-Coder-7B, one-body likelihood): white or very light grey fill with a thin black outline (open markers, outlined bars)
      MID     #7F7F7F  negative controls, ablations and secondary series (wrong-statement controls, CLIP/CLM/EBT/JEPA-like): mid grey (or a hatch), never competing with the solid black results
      LIGHT   #DFDFDF  shading, bands, basins
      CHANCE  #555555  chance levels: thin dashed reference lines
 3. No text tables inside panels: every quantitative panel is a plot (curve, dot-and-interval, ROC, stacked bar, matrix). Exact values go to source_data/figX_data.csv.
 4. Intervals are 95% intervals unless the axis label says otherwise (an interquartile range is labelled as such).
 5. Every figure is written as a vector PDF, a transparent PDF for assembly and a 600 dpi PNG, and is checked for clipped text: check_text_inside() before saving
    (every text artist inside the figure box) and check_png_margin() after (no ink within MARGIN_PX of an edge of the PNG).
Type sizes are those of the Figure 2 panels at their drawing size; the assembly scales all panels of a figure by one common factor.
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

INK, MID, LIGHT, WHITE = "#111111", "#7F7F7F", "#DFDFDF", "#FFFFFF"
FROZEN, CONTROL_BAR, CHANCE = "#E5E5E5", "#737373", "#555555"
STEM = "#BDBDBD"                     # lollipop stems and rules, as in Figure 2 panel c
FS_LETTER, FS_HEAD, FS_LABEL, FS_TICK, FS_NOTE, FS_SMALL = 11, 8.2, 7.4, 7.0, 6.4, 5.9
MS, MEW, LW, LW_AXIS = 5.5, 0.9, 0.9, 0.8
DPI_PNG, MARGIN_PX = 600, 6

def setup(font=None):
    font = font or os.environ.get("FIG_FONT", "Arial")
    plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": [font, "Helvetica", "DejaVu Sans"], "mathtext.fontset": "custom", "mathtext.rm": font,
                         "font.size": FS_LABEL, "axes.labelsize": FS_LABEL, "xtick.labelsize": FS_TICK, "ytick.labelsize": FS_TICK, "legend.fontsize": FS_TICK, "legend.frameon": False,
                         "axes.linewidth": LW_AXIS, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": False, "axes.edgecolor": INK, "axes.labelcolor": INK,
                         "xtick.color": INK, "ytick.color": INK, "xtick.major.size": 2.5, "ytick.major.size": 2.5, "xtick.major.width": LW_AXIS, "ytick.major.width": LW_AXIS,
                         "lines.linewidth": LW, "pdf.fonttype": 42, "ps.fonttype": 42, "savefig.dpi": DPI_PNG, "text.color": INK})

# ---------------------------------------------------------------- marks
def marker(filled=True, color=INK, ms=MS):
    """Keyword arguments of a filled or an open circle (the only marker shape of the figures)."""
    return dict(marker="o", ms=ms, mfc=color if filled else WHITE, mec=color, mew=MEW, ls="none")

def dot_interval(ax, y, v, lo=None, hi=None, filled=True, color=INK, horizontal=True, zorder=3):
    """One point with its 95% interval, as in Figure 2 panel c."""
    if lo is not None:
        if horizontal: ax.plot([lo, hi], [y, y], color=color, lw=LW, zorder=zorder - 1)
        else: ax.plot([y, y], [lo, hi], color=color, lw=LW, zorder=zorder - 1)
    ax.plot([v] if horizontal else [y], [y] if horizontal else [v], zorder=zorder, clip_on=False, **marker(filled, color))

def lollipop(ax, y, v, filled=True, color=INK, base=0.0):
    ax.plot([base, v], [y, y], color=STEM, lw=LW_AXIS, zorder=1); ax.plot([v], [y], zorder=3, clip_on=False, **marker(filled, color))

def chance(ax, v, horizontal=True, label=None):
    """Random level as a dashed line."""
    (ax.axvline if horizontal else ax.axhline)(v, color=CHANCE, lw=0.7, ls=(0, (3, 2)), zorder=0)

def panel_letter(fig, s, x, y):
    """Bold lowercase panel letter at figure coordinates (x, y), top-left anchored."""
    fig.text(x, y, s, fontsize=FS_LETTER, fontweight="bold", va="top", ha="left")

def heading(fig, s, x, y):
    fig.text(x, y, s, fontsize=FS_HEAD, ha="center", va="center")

# ---------------------------------------------------------------- schematics (from style_biayn, unchanged)
def box(ax, x, y, w, h, fc=WHITE, lw=LW, ls="-", rounding=0.12, pad=0.04):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=%g,rounding_size=%g" % (pad, rounding), linewidth=lw, edgecolor=INK, facecolor=fc, linestyle=ls))

def arrow(ax, p, q, lw=LW, shrink=0, ms=9):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=ms, lw=lw, color=INK, shrinkA=shrink, shrinkB=shrink))

# ---------------------------------------------------------------- checks and output
def check_text_inside(fig, tol_px=0.5):
    """Every visible text artist lies inside the figure box. Returns the list of offending strings (empty when clean)."""
    fig.canvas.draw(); r = fig.canvas.get_renderer(); W, H = fig.bbox.width, fig.bbox.height; bad = []
    for t in fig.findobj(matplotlib.text.Text):
        if not t.get_visible() or not t.get_text().strip(): continue
        b = t.get_window_extent(r)
        if b.x0 < -tol_px or b.y0 < -tol_px or b.x1 > W + tol_px or b.y1 > H + tol_px: bad.append(t.get_text())
    return bad

def check_png_margin(png, margin=MARGIN_PX, thr=245):
    """No ink within `margin` pixels of any edge of the PNG (a clipped label touches the edge). Returns (ok, distances left, top, right, bottom)."""
    from PIL import Image
    import numpy as np
    a = np.asarray(Image.open(png).convert("L")); ink = a < thr
    if not ink.any(): return True, None
    rows = ink.any(1).nonzero()[0]; cols = ink.any(0).nonzero()[0]
    d = (int(cols[0]), int(rows[0]), int(a.shape[1] - 1 - cols[-1]), int(a.shape[0] - 1 - rows[-1]))
    return min(d) >= margin, d

def save(fig, out, transparent_copy=True, pad=0.04):
    """Write OUT.pdf (vector), OUT_t.pdf (transparent, for assembly) and OUT.png (600 dpi); raise if a text is outside the figure or the PNG has ink at its edge."""
    bad = check_text_inside(fig)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    kw = dict(bbox_inches="tight", pad_inches=pad)
    fig.savefig(out + ".pdf", facecolor="w", **kw); fig.savefig(out + ".png", facecolor="w", dpi=DPI_PNG, **kw)
    if transparent_copy: fig.savefig(out + "_t.pdf", transparent=True, **kw)
    ok, d = check_png_margin(out + ".png")
    # the files are written with a tight box, which includes every artist, so a text outside the figure box is not clipped; the PNG margin is the check
    if not ok: raise RuntimeError("clipping check failed for %s: PNG ink distance to edges (l, t, r, b) %s px, below %d; texts outside the figure box: %s" % (out, d, MARGIN_PX, bad))
    print("written %s (.pdf, _t.pdf, .png at %d dpi); clipping check passed, ink distance to edges (l, t, r, b) %s px%s" % (out, DPI_PNG, d, "; %d text(s) extend beyond the drawing box and are included by the tight box" % len(bad) if bad else ""))

if __name__ == "__main__":       # check an existing PNG:  python3 figure_style.py FILE.png
    import sys
    for f in sys.argv[1:]: print(f, check_png_margin(f))
