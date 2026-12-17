#!/usr/bin/env python3
"""Figure 4 (package P3, 1 December 2026, draft 1): the component ablation, a 2 x 2 grid, one y axis per panel, solid fills. White = frozen Qwen2.5-Coder-7B features (no training), black = the full codeTLM, grey = an ablation or an alternative architecture; thin black outlines, a vertical 95% interval at each bar tip.
a: two-body architectures (pass-vs-fail accuracy (lineage-matched)). b: data design (pass-vs-fail accuracy (lineage-matched)). c: objective and interaction components, local measure (pass-vs-fail accuracy (lineage-matched)); d: the same bars, global measure (program to problem R@1 among 512 held-out problems).
Values: gate 13, epoch 3, mean of three seeds, 95% bootstrap interval over the 1,150 held-out problems (results/gate13/gate13_tables.md, first table); the frozen features are the arm ref_frozen (one run). The program-only score cannot rank problems for a program: its program to problem R@1 is 0.000 by the tie rule of the evaluation (a hit needs a score strictly above every decoy), not a measured ranking.
Source data: source_data/P3/fig4_data.csv.
    python3 fig4.py [OUT_PREFIX]"""
import csv, os, re, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import figure_style as F
F.setup()
import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", "..")
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "final", "fig4")
GREY = "#8C8C8C"
txt = open(os.path.join(ROOT, "results", "gate13", "gate13_tables.md")).read().split("\n## ")
tab = [s for s in txt if s.startswith("Primary epoch")][0]; A = {}
num = lambda s: tuple(float(v) for v in re.findall(r"-?\d+\.\d+", s)[:3])
lines = tab.split("\n"); h = [i for i, l in enumerate(lines) if l.startswith("| Arm")][0]
for l in lines[h + 2:]:
    if not l.startswith("|"): break
    c = [x.strip() for x in l.strip("|").split("|")]
    if len(c) < 10: continue                      # the reference rows (random order, oracle) have no measure of this kind
    A[c[0]] = {"seeds": c[1], "l3": num(c[2]), "a2p": num(c[8])}
L3 = lambda k: A[k]["l3"]; R1 = lambda k: A[k]["a2p"]
FW, FH = 7.2, 5.05
fig = plt.figure(figsize=(FW, FH))
csvrows = []
def bars(rect, letter, title, items, ylim, yticks, ylabel, anchor, measure, sub=None, note=None):
    x0, y0, w, h = rect; ax = fig.add_axes([x0 / FW, y0 / FH, w / FW, h / FH]); n = len(items); ax.set_ylim(*ylim); ax.set_xlim(-0.6, n - 0.4)
    ax.set_yticks(yticks); ax.set_yticklabels([("%g" % v) for v in yticks], fontsize=F.FS_TICK); ax.set_xticks(range(n)); ax.set_xticklabels([it[0] for it in items], fontsize=5.2); ax.tick_params(axis="x", length=0, pad=1.5)
    ax.spines["bottom"].set_visible(False); ax.set_ylabel(ylabel, fontsize=F.FS_LABEL)
    if anchor == 0.0: ax.axhline(0, color=F.INK, lw=0.8, zorder=1)
    else: ax.axhline(anchor, color=F.CHANCE, lw=0.9, ls=(0, (3, 2)), zorder=1); ax.spines["left"].set_bounds(anchor, yticks[-1])
    for i, (lab, key, kind) in enumerate(items):
        v, lo, hi = measure(key); fc = {"frozen": F.WHITE, "full": F.INK, "other": GREY}[kind]
        ax.bar(i, v - anchor, bottom=anchor, width=0.62, facecolor=fc, edgecolor=F.INK, linewidth=0.8, zorder=2)
        if hi > lo: ax.plot([i, i], [lo, hi], color=F.INK, lw=0.8, zorder=4); ax.plot([i - 0.07, i + 0.07], [lo, lo], color=F.INK, lw=0.8, zorder=4); ax.plot([i - 0.07, i + 0.07], [hi, hi], color=F.INK, lw=0.8, zorder=4)
        csvrows.append([letter, lab.replace("\n", " "), key, kind, "%.4f" % v, "%.4f" % lo, "%.4f" % hi, A[key]["seeds"], "anchor %.2f" % anchor])
    fig.text((x0 - 0.62) / FW, (y0 + h + 0.46) / FH, letter, fontsize=F.FS_LETTER, fontweight="bold", va="top", ha="left")
    fig.text((x0 - 0.30) / FW, (y0 + h + 0.42) / FH, title, fontsize=F.FS_HEAD, va="top", ha="left")
    if sub: fig.text((x0 - 0.30) / FW, (y0 + h + 0.26) / FH, sub, fontsize=F.FS_NOTE, style="italic", va="top", ha="left")
    return ax
PW, PH = 2.7, 1.45; X1, X2 = 0.95, 4.50; YB, YT = 0.95, 3.40
P3 = lambda k: L3(k); P4 = lambda k: R1(k)
a_items = [("frozen\\nQwen-7B", "ref_frozen", "frozen"), ("full\\ncodeTLM", "full", "full"), ("CLIP-\\nlike", "clip_like", "other"), ("CLM-\\nlike", "clm_like", "other"), ("JEPA-\\nlike", "jepa_like", "other"), ("EBT-\\nlike", "ebt_like", "other")]
b_items = [("full\\ncodeTLM", "full", "full"), ("no failing\\nnegatives", "minus6_no_competitors", "other"), ("no verifier\\nlabels", "minus10_no_verifier", "other"), ("no certified\\nfilter", "minus11_uncertified_pool", "other"), ("no variant\\npositives", "minus_variants", "other")]
c_items = [("full\\ncodeTLM", "full", "full"), ("no\\nbasin", "minus9_no_basin", "other"), ("fixed\\ntemp.", "minus8_fixed_temperature", "other"), ("one\\ndirection", "minus7_one_direction", "other"), ("pointwise\\nhead", "minus5_pointwise_pair", "other"), ("program\\nonly", "program_only", "other")]
fix = lambda items: [(a.replace("\\n", "\n"), b, c) for a, b, c in items]
PT3 = [0.5, 0.55, 0.6, 0.65, 0.7]
axa = bars([X1, YT, PW, PH], "a", "architectures", fix(a_items), (0.475, 0.70), PT3, "pass-vs-fail accuracy\n(lineage-matched)", 0.5, L3)
axb = bars([X2, YT, PW, PH], "b", "data design", fix(b_items), (0.475, 0.70), PT3, "pass-vs-fail accuracy\n(lineage-matched)", 0.5, L3)
axc = bars([X1, YB, PW, PH], "c", "components: local measure", fix(c_items), (0.475, 0.70), PT3, "pass-vs-fail accuracy\n(lineage-matched)", 0.5, L3)
axd = bars([X2, YB, PW, PH], "d", "components: global measure", fix(c_items), (0, 1.0), [0, 0.25, 0.5, 0.75, 1.0], "program → problem R@1\n(among 512 problems)", 0.0, R1)
axd.plot([5 - 0.31, 5 + 0.31], [0.002, 0.002], color=F.CHANCE, lw=1.2, ls=(0, (2, 1.2)), zorder=5); axd.text(5, 0.03, "0", ha="center", va="bottom", fontsize=F.FS_NOTE)
with open(os.path.join(ROOT, "source_data", "P3", "fig4_data.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["panel", "bar", "gate13_arm", "kind", "value", "ci_lo", "ci_hi", "seeds", "bar_anchor"]); w.writerows(csvrows)
F.save(fig, out)
