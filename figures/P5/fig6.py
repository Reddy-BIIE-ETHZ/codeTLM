#!/usr/bin/env python3
"""Figure 6 (package P5, gates 19 to 21; 1 December 2026, draft 1): virtual screening, a 2 x 2 grid, monochrome circles and thin lines (house style, figure_style.py).
Source: results/gate21/gate21_tables.md (tables of pools of 8, 16, 32, 64 and 112 programs, intervals over problems, 1,000 resamples), results/gate21/gate21_curves.csv (solved at 16 and 32 calls, no interval) and the projection table (same file). TLM = seed 0 of the three Lock heads (audit A4 items P5-SA-13 to P5-SA-18).
a: share of the problems with a correct program in the pool of 112 (1,150 of the 1,861 held-out problems, ceiling 0.618) solved within k verifier calls, random order, codeTLM with the statement of another problem (control), codeTLM with its own statement.
b: calls to the first correct program against pool size, random order and codeTLM.
c: share solved at the first call for six selectors of the pool of 112 in two regimes (without example tests: random, execution agreement, codeTLM; after the visible examples: examples only, then execution agreement, then agreement and codeTLM); bars with 95% intervals.
d: calls to the first passing program for the same six selectors. The post-example curves for k = 1 to 32 and the base-rate projection (constant likelihood ratio 4.88, assumption) moved to Figure S6 (rows marked plotted = S6 in the source data).
Source data: source_data/P5/fig6_data.csv.   python3 fig6.py [OUT_PREFIX]"""
import csv, math, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import figure_style as F
F.setup()
import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", "..")
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "final", "fig6")
GREY = "#8C8C8C"
txt = open(os.path.join(ROOT, "results", "gate21", "gate21_tables.md")).read()
def tri(s):
    m = re.match(r"\s*([\d.]+) \(([\d.]+) to ([\d.]+)\)", s); return tuple(float(x) for x in m.groups())
def table(pool):
    sec = txt.split("## Pool of %d programs:" % pool)[1].split("\n## ")[0]; T = {}
    for l in sec.split("\n"):
        c = [x for x in l.strip().strip("|").split("|")]
        if len(c) >= 6 and c[0].strip() in ("random", "tlm_s0", "tlm_wrong_statement_s0", "visible_A", "cascade", "tlm_behind_cascade", "agreement") and "(" in c[1]:
            T[c[0].strip()] = [tri(x) for x in c[1:6]]           # calls, solved at 1, 2, 4, 8
    return T
cur = {}
for r in csv.DictReader(open(os.path.join(ROOT, "results", "gate21", "gate21_curves.csv"))):
    if r["pool"] == "112": cur[r["selector"]] = {k: float(r["solved@%d" % k]) for k in (1, 2, 4, 8, 16, 32) if r.get("solved@%d" % k) not in (None, "")}
POOLS = [8, 16, 32, 64, 112]; TB = {p: table(p) for p in POOLS}; T112 = TB[112]
KS = [1, 2, 4, 8, 16, 32]
def series(sel):                                  # (k, value, lo, hi) with an interval for k <= 8 (gate21_tables.md) and the point value for 16 and 32 (gate21_curves.csv)
    o = []
    for i, k in enumerate(KS):
        if i < 4: v, lo, hi = T112[sel][i + 1]
        else: v = cur[sel][k]; lo = hi = None
        o.append((k, v, lo, hi))
    return o
# projection table
proj = None
for l in txt.split("## Projection to low base rates")[1].split("\n"):
    c = [x.strip() for x in l.strip().strip("|").split("|")]
    if c and c[0] == "0.05": proj = c
LR, CALLS = float(proj[3]), [float(x) for x in proj[4:8]]; RATES = [0.2, 0.05, 0.01, 0.001]
FW, FH = 7.6, 4.65; rows = []
fig = plt.figure(figsize=(FW, FH))
W, H = 2.40, 1.32
def mk(x0, y0, letter, head, xlabel, xticks, xlabels, xlim, ylim, yticks, ylabels, ylabel):
    ax = fig.add_axes([x0 / FW, y0 / FH, W / FW, H / FH]); ax.set_xlim(*xlim); ax.set_ylim(*ylim); ax.set_xticks(xticks); ax.set_xticklabels(xlabels, fontsize=F.FS_TICK - 0.4)
    ax.set_yticks(yticks); ax.set_yticklabels(ylabels, fontsize=F.FS_TICK); ax.set_xlabel(xlabel, fontsize=F.FS_LABEL, labelpad=2); ax.set_ylabel(ylabel, fontsize=F.FS_LABEL, labelpad=2)
    fig.text((x0 - 0.62) / FW, (y0 + H + 0.34) / FH, letter, fontsize=F.FS_LETTER, fontweight="bold", va="top", ha="left")
    fig.text((x0 - 0.30) / FW, (y0 + H + 0.10) / FH, head, fontsize=F.FS_LABEL, va="bottom", ha="left", linespacing=1.15)
    return ax
def draw(ax, xs, ys, fill, lo=None, hi=None, ms=4.0, cap=0.07, lcolor=None, dashed=False):
    ax.plot(xs, ys, color=lcolor or (GREY if fill == F.WHITE else F.CHANCE), lw=0.8, zorder=2, ls=(0, (3, 2)) if dashed else "-")
    for i, (x, y) in enumerate(zip(xs, ys)):
        if lo is not None and lo[i] is not None:
            ax.plot([x, x], [lo[i], hi[i]], color=F.INK, lw=0.7, zorder=3)
            for v in (lo[i], hi[i]): ax.plot([x - cap, x + cap], [v, v], color=F.INK, lw=0.7, zorder=3)
        ax.plot([x], [y], marker="o", ms=ms, mfc=fill, mec=F.INK, mew=0.8, ls="none", zorder=4, clip_on=False)
def legend(ax, items, x, y, dy, dx_text, fs=F.FS_SMALL):
    for i, (name, fill) in enumerate(items):
        yy = y - dy * i; ax.plot([x], [yy], marker="o", ms=3.8, mfc=fill, mec=F.INK, mew=0.8, ls="none", clip_on=False); ax.text(x + dx_text, yy, name, fontsize=fs, ha="left", va="center")
L2, L10 = math.log2, math.log10
XA0, XB0 = 0.85, 4.55; YT, YB = 0.62 + H + 0.95, 0.62
# ---------------------------------------------------------------- a
ax = mk(XA0, YT, "a", "virtual screening: pool of 112", "verifier calls", [L2(k) for k in KS], [str(k) for k in KS], (-0.3, L2(32) + 0.3), (0, 1.0), [0, 0.2, 0.4, 0.6, 0.8, 1.0], ["0", "0.2", "0.4", "0.6", "0.8", "1.0"], "fraction of solvable\nproblems solved")
A = [("random order", F.WHITE, series("random")), ("codeTLM, unrelated problem", GREY, series("tlm_wrong_statement_s0")), ("codeTLM, target problem", F.INK, series("tlm_s0"))]
for name, fill, s in A:
    draw(ax, [L2(k) for k, *_ in s], [v for _, v, *_ in s], fill, [x[2] for x in s], [x[3] for x in s], cap=0.09)
    for k, v, lo, hi in s: rows.append(["a", name, k, "%.4f" % v, "" if lo is None else "%.4f" % lo, "" if hi is None else "%.4f" % hi, "yes", "gate21_tables.md (k <= 8), gate21_curves.csv (k = 16, 32; no interval); pool of 112, 1,150 problems; conditional on a correct program in the pool (ceiling 0.618 = 1,150 / 1,861)"])
legend(ax, [(n, f) for n, f, _ in A], L2(8) - 0.05, 0.30, 0.095, 0.2)
# ---------------------------------------------------------------- b
ax = mk(XB0, YT, "b", "scaling with candidate pool size", "candidate pool size (programs)", [L2(p) for p in POOLS], [str(p) for p in POOLS], (L2(8) - 0.3, L2(112) + 1.35), (0, 18), [0, 5, 10, 15], ["0", "5", "10", "15"], "verifier calls to first\npassing program")
for name, fill, sel in (("random order", F.WHITE, "random"), ("codeTLM", F.INK, "tlm_s0")):
    xs = [L2(p) for p in POOLS]; v = [TB[p][sel][0] for p in POOLS]
    draw(ax, xs, [x[0] for x in v], fill, [x[1] for x in v], [x[2] for x in v], cap=0.09)
    ax.text(xs[-1] + 0.2, v[-1][0], name, fontsize=F.FS_NOTE, ha="left", va="center", clip_on=False)
    for p, x in zip(POOLS, v): rows.append(["b", name + (", target problem" if sel == "tlm_s0" else ""), p, "%.3f" % x[0], "%.3f" % x[1], "%.3f" % x[2], "yes", "gate21_tables.md, calls to the first correct program, problems with a correct program in the pool (677, 838, 968, 1,070, 1,150)"])
# ---------------------------------------------------------------- S6 rows (not drawn): post-example curves k = 1..32 and the base-rate projection
for name, sel in (("visible examples", "visible_A"), ("+ execution agreement", "cascade"), ("+ execution agreement + codeTLM", "tlm_behind_cascade")):
    for k, v, lo, hi in series(sel): rows.append(["S6-c", name, k, "%.4f" % v, "" if lo is None else "%.4f" % lo, "" if hi is None else "%.4f" % hi, "S6", "gate21_tables.md (k <= 8), gate21_curves.csv (k = 16, 32; no interval); pool of 112"])
for r_, rv, cv in zip(RATES, [1 / r for r in RATES], CALLS):
    rows.append(["S6-d", "random order", r_, "%.1f" % rv, "", "", "S6", "closed form 1 / base rate; 0.2 = base rate of the pool of 112 (measured)"])
    rows.append(["S6-d", "codeTLM, top 5%", r_, "%.1f" % cv, "", "", "S6", "gate21_tables.md projection table, q = 0.05 (tpr 0.147, fpr 0.030, LR %.2f); 0.2 measured, others projected with constant LR (assumption)" % LR])
# ---------------------------------------------------------------- c and d: the six selectors of the pool of 112, in two regimes
SEL = [("random", "random", F.WHITE, 0), ("agreement", "execution\nagreement", GREY, 0), ("tlm_s0", "codeTLM", F.INK, 0),
       ("visible_A", "examples\nonly", F.WHITE, 1), ("cascade", "+ agreement", GREY, 1), ("tlm_behind_cascade", "+ agreement\n+ codeTLM", F.INK, 1)]
XPOS = [0, 1, 2, 3.5, 4.5, 5.5]
def bars(ax, idx, ymax, title_y):
    for (sel, lab, fill, grp), x in zip(SEL, XPOS):
        v, lo, hi = T112[sel][idx]
        ax.bar([x], [v], width=0.72, color=fill, edgecolor=F.INK, linewidth=0.8, zorder=2)
        ax.plot([x, x], [lo, hi], color=F.INK, lw=0.8, zorder=3); [ax.plot([x - 0.14, x + 0.14], [y, y], color=F.INK, lw=0.8, zorder=3) for y in (lo, hi)]
    ax.set_xticks(XPOS); ax.set_xticklabels([l for _, l, _, _ in SEL], fontsize=F.FS_SMALL - 0.7, linespacing=1.1); ax.tick_params(axis="x", length=0, pad=2)
    for x0_, x1_, t in ((-0.42, 2.42, "without example tests"), (3.08, 5.92, "after visible examples")):
        ax.plot([x0_, x1_], [-0.20, -0.20], color=F.INK, lw=0.7, transform=ax.get_xaxis_transform(), clip_on=False); ax.text((x0_ + x1_) / 2, -0.225, t, fontsize=F.FS_NOTE, ha="center", va="top", transform=ax.get_xaxis_transform())
WC = 2.90
ax = mk(XA0, YB, "c", "single-pick selection: solved at the first call", "", XPOS, [""] * 6, (-0.55, 6.05), (0, 1.0), [0, 0.2, 0.4, 0.6, 0.8, 1.0], ["0", "0.2", "0.4", "0.6", "0.8", "1.0"], "fraction of solvable\nproblems solved")
ax.set_position([XA0 / FW, YB / FH, WC / FW, H / FH]); bars(ax, 1, 1.0, None)
ax2 = mk(XB0, YB, "d", "verifier calls to first passing program: pool of 112", "", XPOS, [""] * 6, (-0.55, 6.05), (0, 18), [0, 5, 10, 15], ["0", "5", "10", "15"], "verifier calls to first\npassing program")
ax2.set_position([XB0 / FW, YB / FH, WC / FW, H / FH]); bars(ax2, 0, 18, None)
for panel, idx in (("c", 1), ("d", 0)):
    for (sel, lab, fill, grp), x in zip(SEL, XPOS):
        v, lo, hi = T112[sel][idx]
        rows.append([panel, lab.replace("\n", " "), ["without example tests", "after visible examples"][grp], "%.4f" % v, "%.4f" % lo, "%.4f" % hi, "yes", "gate21_tables.md, pool of 112, seed 0 for codeTLM, 1,150 problems with a correct program; " + ("solved at the first call" if panel == "c" else "calls to the first correct program") + "; 95% interval over problems"])
# ---------------------------------------------------------------- source data
sm = {}
for r in csv.DictReader(open(os.path.join(ROOT, "results", "gate21", "gate21_curves.csv"))):
    if r["pool"] == "112" and r["selector"] in ("tlm_s0", "tlm_s1", "tlm_s2"): sm[r["selector"]] = r
ceil = 1150 / 1861
with open(os.path.join(ROOT, "source_data", "P5", "fig6_data.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["panel", "series", "x", "value", "lo", "hi", "plotted", "source", "unconditional_derived_(value x 1150/1861)", "three_seed_mean_(codeTLM target problem)"])
    for r in rows:
        unc = "%.4f" % (float(r[3]) * ceil) if r[0] in ("a", "c") else ""
        tsm = ""
        if r[0] == "a" and r[1] == "codeTLM, target problem": tsm = "%.4f" % (sum(float(sm[s]["solved@%d" % int(r[2])]) for s in sm) / 3)
        w.writerow(r + [unc, tsm])
F.save(fig, out)
