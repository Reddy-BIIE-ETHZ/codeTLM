#!/usr/bin/env python3
"""Figure S3 (batch 2, revision 3, 2 December 2026): geometry of the held-out split and cross-passing between neighbouring problems, as a 1 x 3 row (9.3 in wide so that every title and subtitle is one line). Monochrome house style.
a: cosine similarity of each of the 1,861 held-out problems to its nearest training problem in the encoder that built the split (Qwen2.5-Coder-7B, the problem encoder of codeTLM: layer 14 of 28, mean over tokens without the first, standardised per dimension, length-normalised; gate 6); dashed line = split limit 0.70. 25 bins, shown as percent of the held-out problems.
b: the same in the independent embedding check (BAAI/bge-base-en-v1.5, CLS embedding, 512 tokens), which was not used to build the split; same percent scale as a.
c: programs passing the tests of a neighbour problem (passing every test of the other problem), as percent of the runs of a program on the tests of the other problem, by rank of the neighbour by similarity (1st, 2nd to 5th, 6th to 10th, 11th to 20th closest problem); dashed line = random unrelated problem. Log axis.
The former panel b (share of held-out problems at or above a similarity threshold, both encoders) is not drawn; its rows are in source_data/supp/figS3_data.csv with plotted = no.
Source data: source_data/P1/fig2g_nearest_training_problem.csv, figS3_leakage_by_threshold_v2.csv, figS7_neighbour_panel.csv; encoder names from docs/packages/P1_binding_table/gate6_report.md. Written to source_data/supp/figS3_data.csv.
    python3 figS3.py [OUT_PREFIX]"""
import os, sys
import numpy as np
import sfig_common as C
F = C.F; plt = C.plt
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(C.HERE, "final", "figS3")
R = lambda f: list(C.csv.DictReader(open(os.path.join(C.SD, "P1", f))))
near = R("fig2g_nearest_training_problem.csv"); leak = R("figS3_leakage_by_threshold_v2.csv"); nb = R("figS7_neighbour_panel.csv")
tlm = np.array([float(r["nearest_train_cosine_tlm"]) for r in near]); bge = np.array([float(r["nearest_train_cosine_bge"]) for r in near]); N = len(near); assert N == 1861
FW, FH = 9.3, 2.72
cv = C.Canvas(FW, FH); fig = cv.fig; rows = []
AY, AH = 0.62, 1.70; TOP = AY + AH
def head(letter, x0, title, sub):
    cv.text(x0 - 0.62, TOP + 0.50, letter, fontsize=F.FS_LETTER, fontweight="bold", va="top", ha="left")
    cv.text(x0 - 0.30, TOP + 0.46, title, fontsize=F.FS_HEAD, va="top", ha="left")
    cv.text(x0 - 0.30, TOP + 0.28, sub, fontsize=F.FS_NOTE, style="italic", va="top", ha="left")
def hist(x0, W, vals, lo, hi, xt, enc, letter):
    ax = cv.axes(x0, AY, W, AH); edges = np.linspace(lo, hi, 26); h, _ = np.histogram(vals, bins=edges); pct = 100.0 * h / N
    ax.bar((edges[:-1] + edges[1:]) / 2, pct, width=edges[1] - edges[0], fc=F.WHITE, ec=F.INK, lw=0.7, zorder=2)
    for i, v in enumerate(h): rows.append([letter, "%s, nearest-training cosine %.4f to %.4f" % (enc, edges[i], edges[i + 1]), int(v), "fig2g_nearest_training_problem.csv (%.3f%% of %d)" % (100.0 * v / N, N), "yes"])
    rows.append([letter, "%s, nearest-training cosine: median / maximum" % enc, "%.4f / %.4f" % (np.median(vals), vals.max()), "fig2g_nearest_training_problem.csv", "no"])
    ax.set_xlim(lo, hi); ax.set_ylim(0, 10); ax.set_yticks([0, 2, 4, 6, 8, 10]); ax.set_yticklabels(["0%", "2%", "4%", "6%", "8%", "10%"]); ax.set_xticks(xt); ax.set_xticklabels(["%g" % t for t in xt])
    C.clean_axes(ax, "cosine similarity to nearest training problem", "held-out problems (%)"); ax.xaxis.label.set_fontsize(F.FS_NOTE + 0.4); return ax
X1, X2, X3 = 0.95, 3.95, 7.20
ax = hist(X1, 2.05, tlm, 0.25, 0.72, [0.3, 0.4, 0.5, 0.6, 0.7], "Qwen2.5-Coder-7B (split encoder)", "a")
ax.axvline(0.70, color=F.CHANCE, lw=0.8, ls=(0, (3, 2)), zorder=3); ax.text(0.693, 9.6, "split limit (0.70)", fontsize=F.FS_NOTE, ha="right", va="top")
head("a", X1, "nearest training problem: Qwen2.5-Coder-7B", "encoder used for 0.70 split cutoff (%s held-out problems)" % "{:,}".format(N))
hist(X2, 2.05, bge, 0.70, 0.97, [0.7, 0.8, 0.9], "BAAI/bge-base-en-v1.5", "b")
head("b", X2, "nearest training problem: bge-base-en-v1.5", "independent embedding check (%s held-out problems)" % "{:,}".format(N))
for r in leak: rows.append(["old b (not drawn)", "%s, share of held-out problems at or above cosine %.2f" % ("Qwen2.5-Coder-7B" if r["encoder"] == "tlm" else "BAAI/bge-base-en-v1.5", float(r["threshold"])), "%.4f" % float(r["share_heldout_above"]), "figS3_leakage_by_threshold_v2.csv", "no"])
# ------------------------------------------------------------ c
ax = cv.axes(X3, AY, 1.95, AH); head("c", X3, "cross-reactivity on similar problems", "passing programs tested on top-20 similar problems")
rk = {r["bin"]: r for r in nb if r["kind"] == "rank"}; ORD = [("rank 1", "1st"), ("rank 2 to 5", "2nd–5th"), ("rank 6 to 10", "6th–10th"), ("rank 11 to 20", "11th–20th")]
def fmt(p): return "%.1f%%" % p if p >= 10 else ("%.2f%%" % p if p >= 0.1 else "%.3f%%" % p) if p >= 0.01 else "%.4f%%" % p
ys = [100 * float(rk[k]["share_passing_all"]) for k, _ in ORD]
ax.plot(range(4), ys, color=F.INK, lw=F.LW, marker="o", ms=4.5, mfc=F.INK, mec=F.INK, zorder=3)
for i, ((k, lab), y) in enumerate(zip(ORD, ys)):
    ax.text(i + 0.12, y * 1.3, fmt(y), ha="left", va="bottom", fontsize=F.FS_TICK)
    rows.append(["c", "similar-problem rank %s: runs passing every test of the other problem / runs" % lab.replace("\n", " "), "%s / %s = %.6f" % (rk[k]["runs_passing_all_tests"], rk[k]["runs"], y / 100), "figS7_neighbour_panel.csv", "yes"])
rv = 100 * float(rk["random"]["share_passing_all"]); ax.axhline(rv, color=F.CHANCE, lw=0.8, ls=(0, (3, 2)), zorder=1)
ax.text(0.0, rv * 1.45, "random unrelated problem (%s)" % fmt(rv), fontsize=F.FS_NOTE, ha="left", va="bottom")
rows.append(["c", "random unrelated problem: runs passing every test of the other problem / runs", "%s / %s = %.6f" % (rk["random"]["runs_passing_all_tests"], rk["random"]["runs"], rv / 100), "figS7_neighbour_panel.csv", "yes"])
ax.set_yscale("log"); ax.set_ylim(7e-4, 300); ax.set_yticks([1e-3, 1e-2, 1e-1, 1, 10, 100]); ax.set_yticklabels(["0.001%", "0.01%", "0.1%", "1%", "10%", "100%"]); ax.minorticks_off()
ax.set_xlim(-0.5, 3.95); ax.set_xticks(range(4)); ax.set_xticklabels([l for _, l in ORD], fontsize=F.FS_SMALL); C.clean_axes(ax, "problem similarity rank", "programs passing other problem's tests (%)"); ax.tick_params(axis="x", labelsize=F.FS_SMALL); ax.xaxis.label.set_fontsize(F.FS_NOTE + 0.4); ax.yaxis.label.set_fontsize(F.FS_NOTE + 0.3)
C.write_csv(os.path.join(C.SD, "supp", "figS3_data.csv"), ["panel", "item", "value", "source", "plotted"], rows)
F.save(fig, out)
