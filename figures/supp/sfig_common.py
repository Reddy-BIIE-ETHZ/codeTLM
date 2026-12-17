"""Shared helpers of the supplementary figures S1 to S4 (batch 2, 2 December 2026). Monochrome house style from figures/figure_style.py; every panel is placed in inches so that the four figures share one type size.
Rules held here: bold lowercase panel letters, no gate or package codes on axes, `problem` / `unrelated problem` terminology, source data of every plotted value written to source_data/supp/."""
import csv, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(HERE, ".."))
import figure_style as F
F.setup()
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
GREY = "#8C8C8C"
SD = os.path.join(ROOT, "source_data")

class Canvas:
    def __init__(self, fw, fh):
        self.fw, self.fh = fw, fh; self.fig = plt.figure(figsize=(fw, fh))
    def axes(self, x, y, w, h):
        return self.fig.add_axes([x / self.fw, y / self.fh, w / self.fw, h / self.fh])
    def text(self, x, y, s, **kw):
        return self.fig.text(x / self.fw, y / self.fh, s, **kw)
    def head(self, letter, title, lx, tx, ytop, sub=None):
        """Panel letter at x = lx, title at x = tx, both with their top 0.12 in above `ytop` (inches from the bottom)."""
        self.text(lx, ytop + 0.46, letter, fontsize=F.FS_LETTER, fontweight="bold", va="top", ha="left")
        self.text(tx, ytop + 0.42, title, fontsize=F.FS_HEAD, va="top", ha="left")
        if sub: self.text(tx, ytop + 0.26, sub, fontsize=F.FS_NOTE, style="italic", va="top", ha="left")
    def legend(self, items, x, y, dx, fs=None):
        """items: (label, facecolor); patches 0.11 in square starting at (x, y) in inches, one every dx inches (a list of widths or a number)."""
        fs = fs or F.FS_NOTE
        for i, (lab, fc) in enumerate(items):
            xi = x + (dx[i] if isinstance(dx, (list, tuple)) else i * dx)
            self.fig.add_artist(Rectangle((xi / self.fw, (y - 0.055) / self.fh), 0.11 / self.fw, 0.11 / self.fh, transform=self.fig.transFigure, fc=fc, ec=F.INK, lw=0.7))
            self.text(xi + 0.16, y, lab, fontsize=fs, va="center", ha="left")

def write_csv(path, header, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(header); w.writerows(rows)

def clean_axes(ax, xlabel=None, ylabel=None):
    if xlabel: ax.set_xlabel(xlabel, fontsize=F.FS_LABEL)
    if ylabel: ax.set_ylabel(ylabel, fontsize=F.FS_LABEL)
    ax.tick_params(labelsize=F.FS_TICK)
