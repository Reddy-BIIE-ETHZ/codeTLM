#!/usr/bin/env python3
"""Figure 8 (package P6, gates 25 to 27; 1 December 2026, draft 1): edits and neighbour problems, a 2 x 2 grid of AUC bars on one axis (0.50 chance to 0.95), house style (figure_style.py).
a: single-token edits, survival of the suite (gate 26, results/gate26/gate26_tables.md first table; 4,907 parents, 1,150 problems, 98,136 variants).
b: combinatorial edits of the focused library, survival of the suite (gate 26 second table; 3,900 parents, 1,098 problems, 228,556 variants).
c: per-test head, which test of the suite an edit fails (gate 27, results/gate27/gate27_tables.md; 6,539 evaluation variants, 969 problems).
d: neighbour problems of a program, targets below cosine 0.8, some tests passed as the positive (gate 25, results/gate25/gate25_tables.md; 3,273 parents, 868 problems).
White = baseline without codeTLM, black = codeTLM or the per-test head (alone or combined), grey = negative control (wrong input). Intervals as printed in the tables (bootstrap over held-out problems in gates 26 and 27, over parents in gate 25). Seeds 1 and 2, the random-order rows, the pooled and parse-check rows are in source_data/P6/fig8_data.csv.   python3 fig8.py [OUT_PREFIX]"""
import csv, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import figure_style as F
F.setup()
import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", "..")
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "final", "fig8")
GREY = "#8C8C8C"; rows = []
def section(path, head):
    txt = open(os.path.join(ROOT, "results", path)).read(); sec = txt.split("## " + head)[1].split("\n## ")[0]; T = {}
    for l in sec.split("\n"):
        c = [x.strip() for x in l.strip().strip("|").split("|")]
        if len(c) >= 3 and re.match(r"[\d.]+ \([\d.]+ to [\d.]+\)", c[1] if path.startswith("gate27") else c[2] if path.startswith("gate25") else c[1]):
            cell = c[2] if path.startswith("gate25") else c[1]; m = re.match(r"([\d.]+) \(([\d.]+) to ([\d.]+)\)", cell); T[c[0]] = (float(m.group(1)), float(m.group(2)), float(m.group(3)))
    return T
G26S = section("gate26/gate26_tables.md", "single-token variants"); G26L = section("gate26/gate26_tables.md", "library variants"); G27 = section("gate27/gate27_tables.md", "Held-out") if False else None
txt27 = open(os.path.join(ROOT, "results", "gate27", "gate27_tables.md")).read(); G27 = {}
for l in txt27.split("\n"):
    c = [x.strip() for x in l.strip().strip("|").split("|")]
    if len(c) >= 3 and re.match(r"[\d.]+ \([\d.]+ to [\d.]+\)", c[1]): m = re.match(r"([\d.]+) \(([\d.]+) to ([\d.]+)\)", c[1]); G27[c[0]] = (float(m.group(1)), float(m.group(2)), float(m.group(3)))
G25 = section("gate25/gate25_tables.md", "P-restricted (cos below 0.8), positive: some tests passed (s > 0)")
W_, K_, G_ = F.WHITE, F.INK, GREY
PANELS = {
 "a": ("single-token edits: passing all tests", "4,907 parents, 98,136 variants", G26S, "gate26 single-token", ["without codeTLM", "codeTLM"], [
     ("One-body likelihood ratio", "Qwen-7B\n(1-body)", W_, 0), ("Practice (edit features, fitted on training parents)", "edit-site\nmetadata", W_, 0),
     ("Control: TLM with another problem's statement", "unrelated\nproblem", G_, 1), ("TLM, seed 0", "target\nproblem", K_, 1)], ["Language model rank of the replacement"]),
 "b": ("multi-token edits: passing all tests", "3,900 parents, 228,556 variants", G26L, "gate26 library", ["sequence only", "with library metadata"], [
     ("One-body likelihood ratio", "Qwen-7B\n(1-body)", W_, 0), ("Control: TLM with another problem's statement", "codeTLM,\nunrelated", G_, 0), ("TLM, seed 0", "codeTLM,\ntarget", K_, 0),
     ("Practice (edit features, fitted on training parents)", "metadata\nonly", W_, 1), ("Practice with the TLM, cross-validated", "metadata\n+ codeTLM", K_, 1)], []),
 "c": ("edited programs: predicting which test fails", "6,539 variants, 969 problems", G27, "gate27", ["sequence & test text only", "with history & test structure"], [
     ("Control: head with the tests of another problem", "unrelated\ntests", G_, 0), ("Head, seed 0", "codeTLM\nper-test head", K_, 0),
     ("Practice (history and structure, fitted on training parents)", "history &\nstructure", W_, 1), ("Practice with the head, cross-validated", "+ codeTLM\nper-test head", K_, 1)],
     ["Structure (position and size of the test)", "History (failure rate of the test on the same parent)"]),
 "d": ("related problems: passing a neighbour's tests", "3,273 parents, 868 problems, cosine < 0.8", G25, "gate25", ["sequence & text only", "with neighbour pass rates"], [
     ("Statement similarity", "problem\nsimilarity", W_, 0), ("Control: TLM with the program of another parent", "codeTLM,\nother program", G_, 0), ("TLM, seed 0", "codeTLM,\ntarget", K_, 0),
     ("Practice, cross-validated on held-out parents", "pass-rate\nbaseline", W_, 1), ("Practice with the TLM, cross-validated on held-out parents", "baseline\n+ codeTLM", K_, 1)], ["Target prior"]),
}
FW, FH = 7.6, 5.25; Wd, H = 2.90, 1.32; fig = plt.figure(figsize=(FW, FH))
YB0 = 0.95; POS = {"a": (0.85, YB0 + H + 1.30), "b": (4.55, YB0 + H + 1.30), "c": (0.85, YB0), "d": (4.55, YB0)}
for key, (title, nline, T, src, brk, bars, s7) in PANELS.items():
    x0, y0 = POS[key]; ax = fig.add_axes([x0 / FW, y0 / FH, Wd / FW, H / FH]); ax.set_ylim(0.48, 0.95); ax.set_yticks([0.5, 0.6, 0.7, 0.8, 0.9]); ax.set_yticklabels(["0.5", "0.6", "0.7", "0.8", "0.9"], fontsize=F.FS_TICK)
    ax.spines["left"].set_bounds(0.5, 0.95); ax.set_ylabel("AUC", fontsize=F.FS_LABEL, labelpad=2)
    fig.text((x0 - 0.62) / FW, (y0 + H + 0.45) / FH, key, fontsize=F.FS_LETTER, fontweight="bold", va="top", ha="left")
    fig.text((x0 - 0.30) / FW, (y0 + H + 0.19) / FH, title, fontsize=F.FS_LABEL, va="bottom", ha="left"); fig.text((x0 - 0.30) / FW, (y0 + H + 0.05) / FH, nline, fontsize=F.FS_NOTE, va="bottom", ha="left")
    ax.axhline(0.5, color=F.CHANCE, lw=0.7, ls=(0, (3, 2)), zorder=1)
    used = set(); xs = []; x = 0.0; prev = bars[0][3]
    for label, short, fill, grp in bars:
        if grp != prev: x += 0.55
        xs.append(x); x += 1.0; prev = grp
    for xx, (label, short, fill, grp) in zip(xs, bars):
        v, lo, hi = T[label]; used.add(label)
        ax.bar([xx], [v - 0.5], bottom=0.5, width=0.72, color=fill, edgecolor=F.INK, linewidth=0.8, zorder=2)
        if fill == K_ and lo < v: ax.plot([xx, xx], [lo, v], color="white", lw=0.8, zorder=3); ax.plot([xx - 0.13, xx + 0.13], [lo, lo], color="white", lw=0.8, zorder=3); ax.plot([xx, xx], [v, hi], color=F.INK, lw=0.8, zorder=3); ax.plot([xx - 0.13, xx + 0.13], [hi, hi], color=F.INK, lw=0.8, zorder=3)
        else: ax.plot([xx, xx], [lo, hi], color=F.INK, lw=0.8, zorder=3); [ax.plot([xx - 0.13, xx + 0.13], [t, t], color=F.INK, lw=0.8, zorder=3) for t in (lo, hi)]
        rows.append([key, short.replace("\n", " "), "%.3f" % v, "%.3f" % lo, "%.3f" % hi, "yes", "%s table, label \"%s\"; regime: %s" % (src, label, brk[grp])])
    ax.set_xticks(xs); ax.set_xticklabels([b[1] for b in bars], fontsize=F.FS_SMALL - 0.8, linespacing=1.1); ax.tick_params(axis="x", length=0, pad=2); ax.set_xlim(-0.6, xs[-1] + 0.6)
    for g in (0, 1):
        gx = [xx for xx, b in zip(xs, bars) if b[3] == g]; a_, b_ = min(gx) - 0.42, max(gx) + 0.42
        ax.plot([a_, b_], [-0.255, -0.255], color=F.INK, lw=0.7, transform=ax.get_xaxis_transform(), clip_on=False); ax.text((a_ + b_) / 2, -0.285, brk[g], fontsize=F.FS_NOTE, ha="center", va="top", transform=ax.get_xaxis_transform())
    for label, (v, lo, hi) in T.items():
        if label not in used: rows.append([key, label, "%.3f" % v, "%.3f" % lo, "%.3f" % hi, "ST5" if label in s7 else "no", "%s table (all rows kept: baseline sub-components (ST5), other seeds, random order, pooled, centred and parse-check rows)" % src])
# one compact legend tucked into the empty upper left of panel a (swatches of Figure 3 size)
axa = fig.axes[0]; LEG = [("baseline without codeTLM", F.WHITE), ("codeTLM (suite or per-test head)", F.INK), ("negative control", GREY)]
for i, (t, f) in enumerate(LEG):
    yy = 0.92 - 0.055 * i; axa.add_patch(plt.Rectangle((-0.45, yy - 0.011), 0.16, 0.022, facecolor=f, edgecolor=F.INK, linewidth=0.8, clip_on=False)); axa.text(-0.12, yy, t, fontsize=5.6, va="center", ha="left")
yy = 0.92 - 0.055 * 3; axa.plot([-0.45, -0.29], [yy, yy], color=F.CHANCE, lw=0.9, ls=(0, (2, 1.5)), clip_on=False); axa.text(-0.12, yy, "chance (0.50)", fontsize=5.6, va="center", ha="left")
with open(os.path.join(ROOT, "source_data", "P6", "fig8_data.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["panel", "series", "auc", "lo", "hi", "plotted", "source"]); w.writerows(rows)
F.save(fig, out)
