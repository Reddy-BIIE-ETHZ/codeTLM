"""Figure style of codeTLM: A4 page, Arial 7 pt, axes and legends only (the interpretation is in the caption), no top or right spines,
one colour per quantity across figures. Colours are the Okabe-Ito set, which stays distinguishable under the common forms of colour blindness."""
import matplotlib as mpl
import matplotlib.pyplot as plt
A4 = (8.27, 11.69)
C = {"blue": "#0072B2", "orange": "#E69F00", "green": "#009E73", "red": "#D55E00", "purple": "#CC79A7", "sky": "#56B4E9", "yellow": "#F0E442", "black": "#000000", "grey": "#7F7F7F"}
ARM = {"A": C["blue"], "B": C["orange"], "C": C["green"], "D": C["red"]}
def setup():
    mpl.rcParams.update({"font.family": ["Arial", "Helvetica", "DejaVu Sans"], "font.size": 7, "axes.labelsize": 7, "axes.titlesize": 7, "xtick.labelsize": 6.5, "ytick.labelsize": 6.5,
                         "legend.fontsize": 6.5, "legend.frameon": False, "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
                         "lines.linewidth": 1.0, "pdf.fonttype": 42, "savefig.dpi": 300, "figure.dpi": 150})
def label(ax, s, dx=-0.14, dy=1.06):
    ax.text(dx, dy, s, transform=ax.transAxes, fontsize=9, fontweight="bold", va="bottom", ha="left")
