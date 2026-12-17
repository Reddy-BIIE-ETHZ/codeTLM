"""Figure style of the BIAYN paper, used for the schematics and panels of codeTLM that the expert chose to match it (28 November 2026):
monochrome, Times-like serif (STIX where Times New Roman is absent), plain rounded boxes and arrows, no top or right spines, panel letters in bold.
Axes and labels only: the interpretation is in the caption."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

def setup():
    import os
    plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "STIXGeneral", "DejaVu Serif"], "mathtext.fontset": "stix", "font.size": 9,
                         "axes.linewidth": 0.8, "pdf.fonttype": 42, "savefig.dpi": 400, "axes.spines.top": False, "axes.spines.right": False})
    FONT = os.environ.get("FIG_FONT", "Arial")      # Arial is the default of the figures since 30 November 2026 (FIG_FONT=Times New Roman gives the BIAYN serif)
    if FONT: plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": [FONT], "mathtext.fontset": "custom", "mathtext.rm": FONT})   # FIG_FONT=Arial or Helvetica for the sans-serif variant of the figures

def box(ax, x, y, w, h, fc="white", lw=0.9, ls="-", rounding=0.12, pad=0.04):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=%g,rounding_size=%g" % (pad, rounding), linewidth=lw, edgecolor="black", facecolor=fc, linestyle=ls))

def arrow(ax, p, q, lw=0.9, shrink=0, ms=9):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=ms, lw=lw, color="k", shrinkA=shrink, shrinkB=shrink))

def panel_letter(ax, s, x, y, fs=11):
    ax.text(x, y, s, fontsize=fs, fontweight="bold", va="top", ha="left")
