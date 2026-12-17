#!/usr/bin/env python3
"""Figure S8 (batch 3, redesign of 4 December 2026): generative codeTLM decoder analyses behind Figure 9 (6,222 training problems, split v3; 460 held-out problems E in four strata of 100 easy, 120 medium, 120 hard, 120 unsolved by the number of passing programs among the 112 of the open-LLM pool; unsolved = 0 of 112). 2 x 2, monochrome house style, one axis per panel.
a: problems solved with 16 samples per problem in each stratum (pass@16, within the stratum): codeTLM decoder (27.6M, 1,000 samples drawn, mean of three seeds), Qwen2.5-Coder-7B with the decoder's sampler (100 samples drawn), Sonnet 5.5 and Opus 5.5 (16 samples; results/gate31/scaling/fig9_numbers.json, all four audited per stratum).
b: sub-second synthesis window vs multi-second LLM sampling: the two head-to-head curves on the 460 problems of E, population-weighted pass@k (%) against the GPU-seconds spent per problem (k times the measured GPU-seconds per sample: decoder 0.00437, matched Qwen-7B 0.553): codeTLM decoder k = 1, 4, 16, 100, 1,000; Qwen-7B with the decoder's sampler k = 1, 4, 16, 100 (100 samples were drawn; there is no k = 112). The Qwen2.5-Coder 1.5B, 7B and 32B curves of the table (1,861 problems, another sampler and token limit) are in the source data with plotted = ST6.
c: the nine-run decoder grid on equal-weighted pass@100 (equal weights over the four strata of E, 1,000 samples drawn, mean of three seeds; the quantity of Figure 9b) on a linear axis against training FLOPs (6 N D, log axis): 27.6M parameters at 378, 1,163, 1,930, 3,387 and 6,222 training problems; 7.5M and 92M at 1,930 and 6,222; dotted lines join the three sizes at 1,930 and at 6,222 problems. The population-weighted pass@16 values, the matched Qwen-7B check (22.5% against 24.6%) and the Qwen sizes are in the source data with plotted = ST6.
d: calibration of four Claude generators on 20 training problems (10 hard, 10 unsolved), two samples per model, effort medium: percent of the problems of each stratum solved. Batch costs per program (Haiku 0.0007, Sonnet 0.0063, Opus 0.0181, Fable 0.0269 USD; estimates, no invoice) are in the source data and the caption only.
Source data: source_data/P7/fig9_data.csv, results/gate31/scaling/*.json, docs/packages/P8_recursive_sdml/gate30_report.md; every plotted value is in source_data/supp/figS8_data.csv.
    python3 figS8.py [OUT_PREFIX]"""
import os, sys, csv, json
import numpy as np
import sfig_common as C
F = C.F; plt = C.plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(C.HERE, "final", "figS8")
G = "#8C8C8C"; G1 = "#BDBDBD"; G3 = "#5E5E5E"
FW, FH = 7.2, 6.05
cv = C.Canvas(FW, FH); fig = cv.fig; rows = []
X1, X2, W1, W2 = 0.95, 4.65, 2.60, 2.30; H = 1.50; YB, YT = 0.80, 3.75
def hd(letter, x0, top, title, sub=None):
    dy = 0.30 if sub else 0.0
    cv.text(x0 - 0.78, top + 0.40 + dy, letter, fontsize=F.FS_LETTER, fontweight="bold", va="top", ha="left")
    cv.text(x0 - 0.45, top + 0.36 + dy, title, fontsize=F.FS_HEAD, va="top", ha="left", linespacing=1.15)
    if sub: cv.text(x0 - 0.45, top + 0.31, sub, fontsize=F.FS_NOTE, style="italic", va="top", ha="left", linespacing=1.2)
SC = os.path.join(C.ROOT, "results", "gate31", "scaling")
lc = json.load(open(os.path.join(SC, "llm_comparison.json"))); fn = json.load(open(os.path.join(SC, "fig9_numbers.json")))
f9 = list(csv.DictReader(open(os.path.join(C.ROOT, "source_data", "P7", "fig9_data.csv"))))
# ------------------------------------------------------------ a
ax = cv.axes(X1, YT, W1, H); hd("a", X1, YT + H, "unseen problems solved across target difficulty", "460 held-out problems stratified by binder count in the\n112-program open-LLM pool; 16 samples per problem")
ST = [("easy", 100), ("medium", 120), ("hard", 120), ("unsolved", 120)]
dec = fn["arms"]["decoder-A-27.6M-r0"]["seeds"]
DEC = {st: float(np.mean([dec[sd]["pass@16_by_stratum"][st] for sd in dec])) for st, _ in ST}
ARMS = [("codeTLM decoder (27.6M)", DEC, F.INK), ("Qwen-7B, matched sampler", fn["arms"]["qwen2.5-coder-7b-matched"]["pass@16_by_stratum"], G), ("Sonnet 5.5", fn["arms"]["sonnet-5.5"]["pass@16_by_stratum"], F.WHITE), ("Opus 5.5", fn["arms"]["opus-5.5"]["pass@16_by_stratum"], "#BDBDBD")]
for gi, (st, n) in enumerate(ST):
    for k, (nm, vals, fc) in enumerate(ARMS):
        v = vals[st]; ax.bar(gi + (k - 1.5) * 0.2, 100 * v, width=0.19, fc=fc, ec=F.INK, lw=0.7, zorder=2); rows.append(["a", "%s, %s stratum (n = %d), pass@16" % (nm, st, n), "%.4f" % v, "fig9_numbers.json (pass@16_by_stratum%s)" % ("; mean of 3 seeds" if "decoder" in nm else ""), "yes"])
ax.set_xlim(-0.55, 3.55); ax.set_ylim(0, 115); ax.set_yticks([0, 25, 50, 75, 100]); ax.set_yticklabels(["0%", "25%", "50%", "75%", "100%"]); ax.spines["bottom"].set_visible(False)
ax.set_xticks(range(4)); ax.set_xticklabels(["easy\n(n = 100)", "medium\n(n = 120)", "hard\n(n = 120)", "unsolved\n(0/112)\n(n = 120)"], fontsize=F.FS_SMALL - 0.3, linespacing=1.05); ax.tick_params(axis="x", length=0, pad=3)
C.clean_axes(ax, None, "problems solved\nwith 16 samples (%)"); ax.yaxis.label.set_fontsize(F.FS_NOTE + 0.3)
ax.legend(handles=[Patch(fc=fc, ec=F.INK, lw=0.7, label=nm) for nm, _, fc in ARMS], loc="upper left", bbox_to_anchor=(0.0, 1.04), ncol=2, columnspacing=1.0, handlelength=1.2, handleheight=0.65, frameon=False, fontsize=F.FS_SMALL - 0.6, labelspacing=0.2, borderaxespad=0)
# ------------------------------------------------------------ b
ax = cv.axes(X2, YT, W2, H); hd("b", X2, YT + H, "unseen problems solved vs inference GPU time", "≈125 codeTLM samples run in the GPU time of 1 Qwen-7B\nsample (0.55 GPU-s)")
def fv(panel_sub, x_sub): 
    for r in f9:
        if r["panel"] == "d" and r["series"].startswith(panel_sub) and r["x"] == x_sub: return float(r["lo"])
    raise KeyError((panel_sub, x_sub))
DECK = [(k, fv("codeTLM decoder (27.6M)", "coverage at k = %d" % k)) for k in (1, 4, 16, 100, 1000)]
Q7M = [(k, fv("Qwen-7B (head-to-head", "coverage at k = %d" % k)) for k in (1, 4, 16, 100)]
ax.axvline(0.553, color=F.CHANCE, lw=0.8, ls=(0, (3, 2)), zorder=1)
ax.text(0.48, 21.0, "1 Qwen-7B sample (0.55 GPU-s)\n= 125 codeTLM samples", fontsize=F.FS_SMALL - 0.5, ha="right", va="center", color="#444444", linespacing=1.1)
CURVES = [("codeTLM decoder", [(k * 0.00437, 100 * v, k) for k, v in DECK], F.INK, "-", True, 0.00437), ("Qwen-7B matched", [(k * 0.553, 100 * v, k) for k, v in Q7M], G, "-", False, 0.553)]
for nm, pts, col, ls, filled, cost in CURVES:
    ax.plot([p[0] for p in pts], [p[1] for p in pts], color=col, ls=ls, lw=F.LW, marker="o", ms=4.2, mfc=col if filled else F.WHITE, mec=col, mew=0.9, zorder=3, label=nm)
    for x, y, k in pts:
        rows.append(["b", "%s, k = %d" % (nm, k), "%.4f" % (y / 100), "fig9_data.csv; GPU-s per problem %.4g (%.5g GPU-s per sample)" % (x, cost), "yes"])
        if col == F.INK and k in (1, 16, 1000): ax.text(x, y + 1.7, "k = %d" % k, ha="center", va="bottom", fontsize=F.FS_SMALL - 0.5)
        if col != F.INK and k in (16, 100): ax.text(x * 0.88, y + 1.7, "k = %d" % k, ha="right", va="bottom", fontsize=F.FS_SMALL - 0.5, color="#444444")
ax.text(0.62, 2.2, "k = 100", fontsize=F.FS_SMALL - 0.5, ha="left", va="top"); ax.text(0.50, 9.6, "k = 1", fontsize=F.FS_SMALL - 0.5, ha="right", va="bottom", color="#444444")
QS = {"Qwen2.5-Coder-1.5B": "qwen15b", "Qwen2.5-Coder-7B": "qwen7b", "Qwen2.5-Coder-32B": "qwen32b"}
for nm, key in QS.items():
    g = lc["generators"][key]; c = g["gpu_s_per_sample"]
    for k in (1, 4, 16): rows.append(["b", "%s (table, 1,861 problems), k = %d" % (nm, k), "%.4f" % g["pass@%d" % k], "llm_comparison.json; GPU-s per problem %.4g (%.4g GPU-s per sample)" % (k * c, c), "ST6"])
ax.set_xscale("log"); ax.set_xlim(0.002, 120); ax.set_xticks([0.01, 0.1, 1, 10, 100]); ax.set_xticklabels(["0.01", "0.1", "1", "10", "100"]); ax.minorticks_off(); ax.set_ylim(0, 35); ax.set_yticks([0, 10, 20, 30]); ax.set_yticklabels(["0%", "10%", "20%", "30%"])
C.clean_axes(ax, "GPU-seconds per problem", "problems solved\nwith k samples (%)"); ax.xaxis.label.set_fontsize(F.FS_NOTE + 0.4); ax.yaxis.label.set_fontsize(F.FS_NOTE + 0.3)
ax.legend(loc="upper left", bbox_to_anchor=(0.0, 1.0), frameon=False, fontsize=F.FS_SMALL - 0.6, handlelength=2.0, labelspacing=0.22, borderaxespad=0.1)
# ------------------------------------------------------------ c
ax = cv.axes(X1, YB, W1, H); hd("c", X1, YB + H, "decoder scaling across training FLOPs", "378 to 6,222 verified training problems (equal-weighted pass@100)")
b9 = {}
for r in f9:
    if r["panel"] == "b": b9[(r["series"], int(float(r["x"])))] = float(r["y"])
pbd = json.load(open(os.path.join(SC, "partB_decoder_scaling.json")))["rows"]; psz = json.load(open(os.path.join(SC, "partB_size_axis.json")))["cells"]
NP = [378, 1163, 1930, 3387, 6222]
D276 = sorted([(r["flops"], 100 * b9[("codeTLM decoder, 27.6M parameters", r["train_problems"])], r["train_problems"]) for r in pbd]); assert [d_[2] for d_ in D276] == NP
D75 = sorted([(c["flops"], 100 * b9[("7.5M parameters", c["train_problems"])], c["train_problems"]) for c in psz if c["size"] == "small"]); D92 = sorted([(c["flops"], 100 * b9[("92M parameters", c["train_problems"])], c["train_problems"]) for c in psz if c["size"] == "large"])
assert len(D75) == 2 and len(D92) == 2
for pts, nm, col, ls, filled in ((D276, "27.6M parameters", F.INK, "-", True), (D75, "7.5M parameters", G, (0, (4, 2)), False), (D92, "92M parameters", G, (0, (4, 2)), True)):
    ax.plot([p[0] for p in pts], [p[1] for p in pts], color=col, ls=ls, lw=F.LW, marker="o", ms=4.4, mfc=col if filled else F.WHITE, mec=col, mew=0.9, zorder=3, label=nm)
    for x, y, npb in pts: rows.append(["c", "%s, %d problems, %.3g FLOPs" % (nm, npb, x), "%.4f" % (y / 100), "fig9_data.csv panel b (equal-weighted pass@100) and the FLOPs of partB json", "yes"])
ax.text(D92[1][0] * 1.12, D92[1][1], "%.1f%%" % D92[1][1], fontsize=F.FS_SMALL - 0.3, ha="left", va="center"); ax.text(D276[4][0] * 1.10, D276[4][1] - 0.5, "%.1f%%" % D276[4][1], fontsize=F.FS_SMALL - 0.3, ha="left", va="top"); ax.text(D75[1][0] * 1.12, D75[1][1] - 0.15, "%.1f%%" % D75[1][1], fontsize=F.FS_SMALL - 0.3, ha="left", va="center")
for nm, x, y in (("Qwen2.5-Coder 1.5B", 5.094e22, 12.90), ("Qwen2.5-Coder 7B", 2.513e23, 24.61), ("Qwen2.5-Coder 32B", 1.081e24, 33.32)): rows.append(["c", "%s (table, population-weighted pass@16), %.3g FLOPs" % (nm, x), "%.4f" % (y / 100), "fig9_data.csv panel c", "ST6"])
rows.append(["c", "Qwen2.5-Coder-7B, matched sampler on E, population-weighted pass@16 (95% interval 0.2077 to 0.2436)", "0.2249", "fig9_data.csv panel c", "ST6"])
for r in f9:
    if r["panel"] == "c" and r["series"].startswith("codeTLM decoder"): rows.append(["c", "%s, population-weighted pass@16" % r["series"], r["y"], "fig9_data.csv panel c", "ST6"])
ax.set_xscale("log"); ax.set_xlim(5e14, 3e17); ax.set_ylim(0, 10.5); ax.set_xticks([1e15, 1e16, 1e17]); ax.set_xticklabels(["$10^{15}$", "$10^{16}$", "$10^{17}$"]); ax.set_yticks([0, 2, 4, 6, 8, 10]); ax.set_yticklabels(["0%", "2%", "4%", "6%", "8%", "10%"]); ax.minorticks_off()
C.clean_axes(ax, "training FLOPs", "unseen problems solved\n(equal-weighted pass@100, %)"); ax.xaxis.label.set_fontsize(F.FS_NOTE + 0.4); ax.yaxis.label.set_fontsize(F.FS_NOTE + 0.2)
ax.legend(loc="upper left", bbox_to_anchor=(0.0, 1.02), frameon=False, fontsize=F.FS_SMALL - 0.6, handlelength=2.0, labelspacing=0.2, borderaxespad=0.1)
# ------------------------------------------------------------ d
ax = cv.axes(X2, YB, W2, H); hd("d", X2, YB + H, "generator calibration on hard and unsolved problems", "20 training problems; 2 samples per problem; effort medium")
CL = [("Haiku 5.5", 4, 8, 0.0007), ("Sonnet 5.5", 4, 8, 0.0063), ("Opus 5.5", 3, 7, 0.0181), ("Fable 5.2", 3, 7, 0.0269)]
for i, (nm, u, h, cost) in enumerate(CL):
    for dx, v, fc, lab in ((-0.19, 10 * h, G, "hard stratum"), (0.19, 10 * u, F.INK, "unsolved (0/112) stratum")):
        ax.bar(i + dx, v, width=0.34, fc=fc, ec=F.INK, lw=0.8, zorder=2); ax.text(i + dx, v + 2, "%d%%" % v, ha="center", va="bottom", fontsize=F.FS_SMALL - 0.3)
        rows.append(["d", "%s, %s (n = 10): problems solved" % (nm, lab), "%d of 10" % (v // 10), "gate30_report.md", "yes"])
    rows.append(["d", "%s: batch cost per program (USD, estimate, not an invoice)" % nm, "%.4f" % cost, "gate30_report.md", "no (caption only)"])
ax.set_xlim(-0.55, 3.55); ax.set_ylim(0, 105); ax.set_yticks([0, 25, 50, 75, 100]); ax.set_yticklabels(["0%", "25%", "50%", "75%", "100%"]); ax.spines["bottom"].set_visible(False)
ax.set_xticks(range(4)); ax.set_xticklabels([c[0] for c in CL], fontsize=F.FS_SMALL); ax.tick_params(axis="x", length=0, pad=3)
C.clean_axes(ax, None, "problems solved (%)"); ax.yaxis.label.set_fontsize(F.FS_NOTE + 0.4)
ax.legend(handles=[Patch(fc=G, ec=F.INK, lw=0.7, label="hard (n = 10)"), Patch(fc=F.INK, ec=F.INK, lw=0.7, label="unsolved, 0/112 (n = 10)")], loc="upper right", bbox_to_anchor=(1.02, 1.01), frameon=False, fontsize=F.FS_SMALL - 0.3, handlelength=1.2, handleheight=0.65, labelspacing=0.25, borderaxespad=0)
C.write_csv(os.path.join(C.SD, "supp", "figS8_data.csv"), ["panel", "item", "value", "source", "plotted"], rows)
F.save(fig, out)
