#!/usr/bin/env python3
"""Figure 2, panel b (draft 3): the verifier as a strip (candidate, verifier, verdict; molecular above and code below) and the binding table itself: each row is a problem, each column a program of that problem, and the shade is the verdict
(black = binder, passes every test; grey = partial binder, passes some tests; white = non-binder, fails every test). The sample is 24 training problems drawn by the smallest blake2b hash of `fig2b|` and the uid, and 20 of the 112 programs of each,
drawn by the smallest hash of `fig2b|prog|` and the program key, in that order; neither rows nor columns are sorted. Source data: source_data/P1/fig2b_table_sample.csv (the verdict of every cell), from the audited table of A1.
    python3 fig2b.py [A1_BUNDLE_DIR] [OUT_PREFIX]"""
import csv, gzip, hashlib, json, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import style_biayn as S
S.setup()
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Ellipse
from matplotlib.colors import ListedColormap
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", "..")
B = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "..", "data", "A1_bundle_v3", "bundle_v3")
out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "panels", "fig2b")
NTR, NPROG = 12, 12      # a smaller table on purpose (30 November 2026): the first 12 problems and 12 programs of the earlier 24 by 20 sample, same hash order
H = lambda s: int(hashlib.blake2b(s.encode(), digest_size=8).hexdigest(), 16)
split = json.load(open(B + "/split/split_v2.json")); role = {u: s["role"] for u, s in split.items()}
pick = {"train": sorted((u for u in role if role[u] == "train"), key=lambda u: H("fig2b|" + u))[:NTR]}
want = {u: r for r, us in pick.items() for u in us}; rows = {u: [] for u in want}
for r in csv.DictReader(gzip.open(B + "/tables/programs.csv.gz", "rt")):
    if r["uid"] in want:
        v = r["verdict"]; f = v.count("p") / len(v); rows[r["uid"]].append(("%s|%s|%s" % (r["uid"], r["lineage"], r["draw"]), f, len(v)))
def klass(f): return 2 if f == 1.0 else (1 if f > 0 else 0)          # 2 binder, 1 partial binder, 0 fails every test
for u in rows: rows[u] = sorted(rows[u], key=lambda t: H("fig2b|prog|" + t[0]))[:NPROG]
blocks = []
for rl in ("train",):
    us = list(pick[rl])                      # the order of the hash: rows are not sorted
    blocks.append((rl, us))
os.makedirs(os.path.join(ROOT, "source_data", "P1"), exist_ok=True)
with open(os.path.join(ROOT, "source_data", "P1", "fig2b_table_sample.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["role", "row", "uid", "rank_in_problem", "program_key", "fraction_of_tests_passed", "n_tests", "class"])
    k = 0
    for rl, us in blocks:
        for u in us:
            k += 1
            for j, (key, f, n) in enumerate(rows[u]): w.writerow([rl, k, u, j, key, "%.4f" % f, n, {2: "binder", 1: "partial binder", 0: "non-binder"}[klass(f)]])
nprog = NPROG
# ---------------------------------------------------------------- figure
fig, ax = plt.subplots(figsize=(7.2, 4.7)); ax.set_xlim(0, 18); ax.set_ylim(0.3, 11.6); ax.axis("off")
S.panel_letter(ax, os.environ.get("PANEL_LETTER", "b"), 0.0, 11.6)
MONO = {"family": "monospace", "fontsize": 5.4}
def dot(x, y, kind, r=0.12):
    fc = {"binder": "black", "partial": "#A8A8A8", "non": "white"}[kind]; ax.add_patch(Ellipse((x, y), 2 * r, 2 * r * 0.75, fc=fc, ec="black", lw=0.7, zorder=5))
# column headings of the strip
for x, t in ((1.15, "candidate"), (3.9, "verifier"), (6.5, "verdict")): ax.text(x, 10.95, t, ha="center", va="center", fontsize=8.2)
ax.plot([0.1, 7.3], [10.55, 10.55], color="#D6D6D6", lw=0.6)
ax.text(0.1, 10.15, "molecular", ha="left", va="center", fontsize=8.2)
ax.text(0.1, 6.75, "code", ha="left", va="center", fontsize=8.2)
# molecular: one antibody, one readout against a threshold
def readout(y, level, label):
    ax.text(0.1, y, label, ha="left", va="center", **MONO)
    x0, x1 = 2.6, 5.3; ax.plot([x0, x1], [y - 0.28, y - 0.28], color="black", lw=0.6)
    ax.add_patch(Rectangle((x0, y - 0.18), (x1 - x0) * level, 0.36, fc="black", ec="none", zorder=2))
    ax.plot([x0 + (x1 - x0) * 0.5] * 2, [y - 0.42, y + 0.42], color="black", lw=0.8, ls=(0, (2, 1.5)), zorder=3)
    S.arrow(ax, (1.95, y), (2.45, y), ms=6); S.arrow(ax, (5.55, y), (6.05, y), ms=6)
readout(9.5, 0.82, "EVQLVESGGG"); dot(6.55, 9.5, "binder")
readout(8.3, 0.27, "DIQMTQSPSS"); dot(6.55, 8.3, "non")
ax.text(3.95, 7.5, "one readout against a threshold", ha="center", va="center", fontsize=5.9, style="italic")
# code: one program run against the tests of one problem
def tests(y, passes, label):
    ax.text(0.1, y, label, ha="left", va="center", **MONO)
    for k, ok in enumerate(passes): ax.add_patch(Rectangle((2.62 + k * 0.52, y - 0.17), 0.36, 0.34, fc="black" if ok else "white", ec="black", lw=0.7, zorder=3))
    S.arrow(ax, (1.95, y), (2.45, y), ms=6); S.arrow(ax, (5.3 + 0.2, y), (6.05, y), ms=6)
tests(5.75, [1, 1, 1, 1, 1], "s = a + b*2"); dot(6.55, 5.75, "binder")
tests(4.55, [1, 1, 0, 1, 0], "s = a - b*2"); dot(6.55, 4.55, "partial")
tests(3.35, [0, 0, 0, 0, 0], "print(a)"); dot(6.55, 3.35, "non")
ax.text(3.95, 2.45, "one test suite, each test passes or fails", ha="center", va="center", fontsize=5.9, style="italic")
for y, t, t2 in ((5.75, "binder", "(passes every test)"), (4.55, "partial binder", "(passes some tests)"), (3.35, "non-binder", "(fails every test)")):
    ax.text(7.05, y + 0.14, t, ha="left", va="center", fontsize=5.9); ax.text(7.05, y - 0.16, t2, ha="left", va="center", fontsize=5.3)
for y, t in ((9.5, "binder"), (8.3, "non-binder")): ax.text(7.05, y, t, ha="left", va="center", fontsize=5.9)
# ---- the table, drawn cell by cell with faint lines
TX0, TYT = 9.7, 10.3; GAP = 0.4
# the table is smaller than the schematic on purpose (30 November 2026, the expert: the earlier one was very dense), cells square
RH = 0.40; cw = RH * 1.03; TX1 = TX0 + cw * nprog      # cells of 0.4 units: the table is smaller than the schematic on purpose
cw = (TX1 - TX0) / nprog; cmap = ListedColormap(["white", "#A8A8A8", "black"]); EC, LW = "#9A9A9A", 0.35
y_top = TYT; ybounds = []
for bi, (rl, us) in enumerate(blocks):
    Mb = np.array([[klass(f) for _, f, _ in rows[u]] for u in us])
    n = len(us); ys = y_top - RH * np.arange(n + 1); xs = TX0 + cw * np.arange(nprog + 1)
    ax.pcolormesh(xs, ys, Mb, cmap=cmap, vmin=0, vmax=2, edgecolors=EC, linewidth=LW, zorder=1)
    ax.add_patch(Rectangle((TX0, ys[-1]), TX1 - TX0, ys[0] - ys[-1], fc="none", ec="black", lw=0.8, zorder=4))
    pass
    ybounds.append(ys[-1]); y_top = ys[-1] - GAP
TY0 = ybounds[-1]
ax.text(TX0 + (TX1 - TX0) / 2, 10.95, "binding table", ha="center", va="center", fontsize=8.2)
ax.text(TX0 + (TX1 - TX0) / 2, TY0 - 0.45, "programs", ha="center", va="center", fontsize=8.2)
ax.text(TX0 - 0.45, (TYT + TY0) / 2, "problems", rotation=90, ha="center", va="center", fontsize=8.2)
for k, (lab, kind) in enumerate((("binder", "binder"), ("partial binder", "partial"), ("non-binder", "non"))):
    fc = {"binder": "black", "partial": "#A8A8A8", "non": "white"}[kind]; x = TX0 + (0.0, 1.55, 3.95)[k] * 0.9
    ax.add_patch(Rectangle((x, TY0 - 1.05), 0.3, 0.3, fc=fc, ec="black", lw=0.6, zorder=3)); ax.text(x + 0.42, TY0 - 0.9, lab, ha="left", va="center", fontsize=6.5)
os.makedirs(os.path.dirname(out), exist_ok=True)
fig.savefig(out + ".pdf", bbox_inches="tight", facecolor="w"); fig.savefig(out + ".png", bbox_inches="tight", facecolor="w", dpi=300); print("written", out)
fig.savefig(out + "_t.pdf", transparent=True, bbox_inches="tight")    # transparent copy for the vector assembly of Figure 2
