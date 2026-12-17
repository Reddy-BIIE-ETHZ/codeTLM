#!/usr/bin/env python3
"""Figure 9 (package P7 and P8, audit A5 and A5 follow-up 1; 1 December 2026, draft 1): generation with decoder A, a 2 x 2 grid, house style (figure_style.py).
a: held-out problems with a verified hit (gate 29, pass@1000, 108 of 1,861), the specificity control (the same 100 held-out problems with their own statements and with the statement features of another problem; 355 hits against 0 in 100,000 samples) and the novelty of the 5,779 distinct hits (similarity to the nearest training program, novel <= 0.60) (results/gate29, audited A4 and A5 follow-up 1 F1-SA-18).
b: decoder A, pass@100 (equal weights over the four strata of E) against verified training tokens for three sizes (mean of three seeds, bars = 1 s.d. over seeds; audit A5, F1-SA-19).
c: population-weighted pass@16 against training FLOPs (6 N D): decoder A (nine arms), Qwen2.5-Coder 1.5B, 7B and 32B (table measurements on the 1,861 held-out problems; FLOPs from 5.5 trillion tokens, an external input from the Qwen technical report) and the matched Qwen2.5-Coder-7B (E, decoder sampler); frontier models as dashed ticks at their pass@16 (training compute undisclosed).
d: verified hits per GPU-second against the fraction of held-out problems solved (coverage at k samples), decoder A and the same Qwen models; the throughput does not depend on k, so each model is a horizontal line. API dollar estimates are in the caption and the source data only.
Source data: source_data/P7/fig9_data.csv.   python3 fig9.py [OUT_PREFIX]"""
import csv, json, math, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import figure_style as F
F.setup()
import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", "..")
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "final", "fig9")
GREY = "#8C8C8C"; rows = []
def R(panel, series, x, y, lo="", hi="", plotted="yes", source=""): rows.append([panel, series, x, y, lo, hi, plotted, source])
SC = os.path.join(ROOT, "results", "gate31", "scaling")
LLM = json.load(open(os.path.join(SC, "llm_comparison.json"))); FR = json.load(open(os.path.join(SC, "frontier_comparison.json"))); NUM = json.load(open(os.path.join(SC, "fig9_numbers.json")))
dec_rows = json.load(open(os.path.join(SC, "partB_decoder_scaling.json")))["rows"]; siz = json.load(open(os.path.join(SC, "partB_size_axis.json")))["cells"]
FW, FH = 7.6, 5.40; H, W = 1.32, 2.90; fig = plt.figure(figsize=(FW, FH))
POS = {"a": (0.85, 1.05 + H + 1.0), "b": (4.55, 1.05 + H + 1.0), "c": (0.85, 1.05), "d": (4.55, 1.05)}
def head(key, title, sub=None):
    x0, y0 = POS[key]; subs = sub if isinstance(sub, list) else ([sub] if sub else [])
    fig.text((x0 - 0.62) / FW, (y0 + H + 0.52 + 0.14 * max(len(subs) - 1, 0)) / FH, key, fontsize=F.FS_LETTER, fontweight="bold", va="top", ha="left")
    fig.text((x0 - 0.30) / FW, (y0 + H + (0.17 + 0.14 * len(subs))) / FH, title, fontsize=F.FS_LABEL, va="bottom", ha="left")
    for n, t in enumerate(subs): fig.text((x0 - 0.30) / FW, (y0 + H + 0.12 + 0.14 * (len(subs) - 1 - n)) / FH, t, fontsize=F.FS_NOTE, va="bottom", ha="left")
def axes(x, y, w, h=H): return fig.add_axes([x / FW, y / FH, w / FW, h / FH])
def whisk(ax, x, lo, hi, color=F.INK, cap=0.13, lw=0.8):
    ax.plot([x, x], [lo, hi], color=color, lw=lw, zorder=3); [ax.plot([x - cap, x + cap], [t, t], color=color, lw=lw, zorder=3) for t in (lo, hi)]
# ------------------------------------------------------------------ a
x0, y0 = POS["a"]; head("a", "generative decoder: novelty of synthesized programs", ["codeTLM decoder (27.6M): 5,779 passing programs across 108 unseen problems", "specificity control: 355 target-problem hits vs 0 unrelated-problem hits"])
ax = axes(x0, y0, W)
NOV = [(2016, "novel code\n(≤60% match)", F.INK, 0.0), (3482, "recombined\n(60–90% match)", GREY, 1.0), (281, "near-copy\n(>90% match)", F.WHITE, 2.35)]
for n, lab, col, x in NOV:
    v = 100 * n / 5779; ax.bar([x], [v], width=0.72, color=col, edgecolor=F.INK, linewidth=0.8, zorder=2); ax.text(x, v + 1.2, "%.1f%%" % v, fontsize=F.FS_SMALL, ha="center", va="bottom")
    R("a", "distinct passing programs: " + lab.replace("\n", " "), "", "%.4f" % (n / 5779), "", "", "yes", "gate29_report.md and F1-SA-18 PASS; %d of 5,779 distinct passing programs of the held-out problems; Jaccard similarity of 5-gram shingles of normalised tokens to the nearest training program" % n)
ax.set_ylim(0, 75); ax.set_yticks([0, 25, 50, 75]); ax.set_yticklabels(["0%", "25%", "50%", "75%"], fontsize=F.FS_TICK); ax.set_xticks([x for *_, x in NOV]); ax.set_xticklabels([n[1] for n in NOV], fontsize=F.FS_SMALL, linespacing=1.1); ax.tick_params(axis="x", length=0, pad=2); ax.set_xlim(-0.6, 2.95)
ax.set_ylabel("generated passing programs (%)", fontsize=F.FS_LABEL, labelpad=2)
ax.plot([-0.4, 1.4], [-0.235, -0.235], color=F.INK, lw=0.7, transform=ax.get_xaxis_transform(), clip_on=False); ax.text(0.5, -0.265, "non-copied solutions (95.1%)", fontsize=F.FS_NOTE, ha="center", va="top", transform=ax.get_xaxis_transform())
for k, v, lo, hi in ((1, 0.0053, 0.0030, 0.0081), (10, 0.0149, "", ""), (100, 0.0329, "", ""), (1000, 0.0580, 0.0467, 0.0693)): R("a", "held-out problems with a verified hit, pass@%d (1,861 problems)" % k, k, v, lo, hi, "caption", "gate29_report.md; 108 of 1,861 at 1,000 samples (5.8%); seed 0")
R("a", "target problem: hits in 100,000 samples (100 held-out problems)", "target", 355, "", "", "caption", "gate29_report.md; hits in 12 problems; F1-SA-18 PASS"); R("a", "unrelated problem: hits in 100,000 samples", "unrelated", 0, "", "", "caption", "gate29_report.md; rule of three below 0.003% per sample; F1-SA-18 PASS")
# ------------------------------------------------------------------ b
x0, y0 = POS["b"]; head("b", "generative decoder: scaling with verified problems"); ax = axes(x0, y0, W)
L10 = math.log10; arms = {}
for e in LLM["decoder"]:
    nm = {"small": "7.5M", "mid": "27.6M", "large": "92M"}[e["size"]]
    sd_key = {"mid": None}
    arms.setdefault(nm, []).append((e["train_problems"], e["train_tokens"], e["train_programs"], e["fraction"]))
vals = {}
for r in dec_rows: vals[("27.6M", r["train_tokens"])] = (r["pass@100"], r["pass@100_sd"])
for c in siz:
    if c["size"] in ("small", "large"): vals[({"small": "7.5M", "large": "92M"}[c["size"]], c["train_tokens"])] = (c["pass@100"], c["pass@100_sd"])
STY = {"7.5M": (F.WHITE, GREY, (0, (3, 2)), 0.96), "27.6M": (F.INK, F.INK, "-", 1.0), "92M": (GREY, GREY, (0, (3, 2)), 1.04)}
YMIN = 0.025
for name in ("7.5M", "92M", "27.6M"):
    pts = sorted(arms[name]); fill, lc, ls, jit = STY[name]; xs = [L10(p[0] * jit) for p in pts]; ys = [100 * vals[(name, p[1])][0] for p in pts]
    ax.plot(xs, ys, color=lc, lw=0.9 if name == "27.6M" else 0.7, ls=ls, zorder=2)
    for p, x in zip(pts, xs):
        y, sd = 100 * vals[(name, p[1])][0], 100 * vals[(name, p[1])][1]
        whisk(ax, x, max(y - sd, YMIN), y + sd, cap=0.025, lw=0.7); ax.plot([x], [y], marker="o", ms=4.4, mfc=fill, mec=F.INK, mew=0.8, ls="none", zorder=4)
        R("b", ("codeTLM decoder, 27.6M parameters" if name == "27.6M" else "%s parameters" % name), p[0], "%.4f" % (y / 100), "%.4f" % (max(y - sd, 0) / 100), "%.4f" % ((y + sd) / 100), "yes", "partB json (A5, F1-SA-19 PASS); x = verified training problems of split v3 (nested subsets of whole clusters; %d programs, %d tokens; plotted with a log-jitter of x%.2f for the size arms); pass@100 equal weights over the four strata of E, mean of 3 seeds, bars = 1 s.d. over seeds" % (p[2], p[1], jit))
ax.set_xlim(L10(280), L10(8500)); ax.set_xticks([L10(v) for v in (300, 1000, 3000, 6222)]); ax.set_xticklabels(["300", "1,000", "3,000", "6,222"], fontsize=F.FS_TICK)
ax.set_yscale("log"); ax.set_ylim(YMIN, 25); ax.set_yticks([0.03, 0.1, 0.3, 1, 3, 10, 25]); ax.set_yticklabels(["0.03%", "0.1%", "0.3%", "1%", "3%", "10%", "25%"], fontsize=F.FS_TICK); ax.minorticks_off(); ax.spines["left"].set_bounds(YMIN, 25)
ax.set_xlabel("verified training problems (log scale)", fontsize=F.FS_LABEL, labelpad=2); ax.set_ylabel("unseen problems solved\n(equal-weighted pass@100)", fontsize=F.FS_LABEL, labelpad=2)
for i, (name, label) in enumerate((("27.6M", "27.6M parameters"), ("92M", "92M parameters"), ("7.5M", "7.5M parameters"))):
    yy = 10 ** (math.log10(15) - 0.2 * i); ax.plot([L10(310)], [yy], marker="o", ms=4.0, mfc=STY[name][0], mec=F.INK, mew=0.8, ls="none"); ax.text(L10(345), yy, label, fontsize=F.FS_SMALL, va="center", ha="left")
# ------------------------------------------------------------------ c: one unbroken log-log frame, same height as panel d
x0, y0 = POS["c"]; head("c", "generative decoder vs LLMs: training compute"); ax = axes(x0, y0, W)
dec = LLM["decoder"]; mid = sorted([e for e in dec if e["size"] == "mid"], key=lambda e: e["flops"])
ax.plot([L10(e["flops"]) for e in mid], [100 * e["pop_pass@16"] for e in mid], color=F.INK, lw=0.9, zorder=2)
for e in mid: ax.plot([L10(e["flops"])], [100 * e["pop_pass@16"]], marker="o", ms=4.2, mfc=F.INK, mec=F.INK, mew=0.8, ls="none", zorder=4)
for e in dec:
    plotted = "yes" if e["size"] == "mid" else "S8"
    R("c", "codeTLM decoder, %.1fM parameters, %s of the data" % (e["params"] / 1e6, e["fraction"]), "%.3e" % e["flops"], "%.5f" % e["pop_pass@16"], "", "", plotted, "llm_comparison.json (A5 follow-up 1 F1-SA-16 PASS); population-weighted pass@16 of 1,000 samples per problem on E, mean of 3 seeds (s.d. %.5f); fixed-data size arms are not part of the data-scaling curve" % e["pop_pass@16_sd"])
QF = {"qwen15b": ("Qwen2.5-Coder-1.5B", 5.094e22), "qwen7b": ("Qwen2.5-Coder-7B", 2.513e23), "qwen32b": ("Qwen2.5-Coder-32B", 1.081e24)}
qx = [L10(v[1]) for v in QF.values()]; qy = [100 * LLM["generators"][k]["pass@16"] for k in QF]
ax.plot(qx, qy, color=GREY, lw=0.9, zorder=2)
for (k, (nm, fl)), x, y in zip(QF.items(), qx, qy):
    ax.plot([x], [y], marker="o", ms=4.6, mfc=F.WHITE, mec=F.INK, mew=0.9, ls="none", zorder=4)
    R("c", nm + " (table)", "%.3e" % fl, "%.4f" % (y / 100), "", "", "yes", "llm_comparison.json, 1,861 held-out problems, 16 samples (8 at temperature 0.6, 8 at 1.0), up to 1,024 tokens; FLOPs 6 N D with 5.5 trillion tokens (external input from the Qwen technical report, not verified by the auditor)")
R("c", "Qwen2.5-Coder-7B, matched sampler on E", "%.3e" % 2.513e23, "0.2249", "0.2077", "0.2436", "S8", "fig9_numbers.md (A5 follow-up 1 PASS); 100 samples per problem at the decoder's sampler, population weights; in the caption (the table 7B point lies at 0.246)")
fv = [100 * FR["arms"][k]["pass@16"]["pop"] for k in ("sonnet", "opus")]; yv = sum(fv) / 2
ax.plot([L10(4e22), L10(2e24)], [yv, yv], color=F.CHANCE, lw=0.8, ls=(0, (3, 2)), zorder=2)
for lab, key in (("Sonnet 5.5", "sonnet"), ("Opus 5.5", "opus")):
    v = FR["arms"][key]["pass@16"]; R("c", lab + " (frontier API, training FLOPs undisclosed)", "", "%.4f" % v["pop"], "%.4f" % v["lo"], "%.4f" % v["hi"], "yes", "frontier_comparison.json; 16 samples per problem on E, effort low, population weights, first fenced block of each response; estimated API cost %s USD (prices reconstructed, no invoice)" % ("31.86" if key == "sonnet" else "64.02"))
ax.annotate("", xy=(L10(2e22), 2.2), xytext=(L10(8e16), 2.2), arrowprops=dict(arrowstyle="<->", color=GREY, lw=0.8, shrinkA=0, shrinkB=0))
ax.text((L10(8e16) + L10(2e22)) / 2, 0.65, r"$10^{6}$–$10^{7}\times$ FLOPs", fontsize=F.FS_SMALL, ha="center", va="center")
LEGC = [("o", F.INK, F.INK, "codeTLM decoder (27.6M, verified pairs)", 79), ("o", F.WHITE, F.INK, "Qwen2.5-Coder (1.5B\u201332B, 5.5T tokens)", 40), ("-", None, None, "Sonnet 5.5 / Opus 5.5 (FLOPs undisclosed)", 20)]
for mk_, fc, ec, t, yy in LEGC:
    if mk_ == "o": ax.plot([14.95], [yy], marker="o", ms=4.0, mfc=fc, mec=ec, mew=0.8, ls="none")
    else: ax.plot([14.75, 15.15], [yy, yy], color=F.CHANCE, lw=0.8, ls=(0, (3, 2)))
    ax.text(15.35, yy, t, fontsize=F.FS_SMALL, va="center", ha="left")
ax.set_yscale("log"); ax.set_ylim(0.008, 135); ax.spines["left"].set_bounds(0.01, 100); ax.set_yticks([0.01, 0.1, 1, 10, 100]); ax.set_yticklabels(["0.01%", "0.1%", "1%", "10%", "100%"], fontsize=F.FS_TICK); ax.minorticks_off()
ax.set_xlim(14.6, 25.4); ax.set_xticks([15, 17, 19, 21, 23, 25]); ax.set_xticklabels([r"$10^{%d}$" % t for t in (15, 17, 19, 21, 23, 25)], fontsize=F.FS_TICK)
ax.set_xlabel("training compute (FLOPs)", fontsize=F.FS_LABEL, labelpad=2); ax.set_ylabel("unseen problems solved (pass@16)", fontsize=F.FS_LABEL, labelpad=2)
R("c", "codeTLM decoder, 92M parameters, full data (fixed-data size arm)", "%.3e" % [e for e in dec if e["size"] == "large" and e["fraction"] == "f1"][0]["flops"], "%.5f" % [e for e in dec if e["size"] == "large" and e["fraction"] == "f1"][0]["pop_pass@16"], "", "", "S8", "llm_comparison.json; shown in panel b")
# ------------------------------------------------------------------ d
x0, y0 = POS["d"]; head("d", "generative decoder vs Qwen: solutions per GPU-second"); ax = axes(x0, y0, W)
dA = [e for e in dec if e["size"] == "mid" and e["fraction"] == "f1"][0]
SERD = [("codeTLM\ndecoder\n(27.6M)", dA["pop_pass@1"] / dA["gpu_s_per_sample"], F.INK, 0, [(1, dA["pop_pass@1"]), (4, dA["pop_pass@4"]), (16, dA["pop_pass@16"]), (100, dA["pop_pass@100"]), (1000, dA["pop_pass@1000"])], "head-to-head setup (460 problems)"),
        ("Qwen-7B", 0.0770 / 0.5528434782608695, GREY, 0, [(1, 0.0770), (4, 0.1527), (16, 0.2249), (100, 0.3143)], "head-to-head setup (460 problems)")]
for k, nm in (("qwen15b", "Qwen-1.5B"), ("qwen7b", "Qwen-7B"), ("qwen32b", "Qwen-32B")):
    g = LLM["generators"][k]; SERD.append((nm, g["pass@1"] / g["gpu_s_per_sample"], F.WHITE, 1, [(1, g["pass@1"]), (4, g["pass@4"]), (16, g["pass@16"])], "across Qwen sizes (1,861 problems)"))
XD = [0, 1, 2.6, 3.6, 4.6]
for (nm, thr, col, grp, pts, regime), x in zip(SERD, XD):
    ax.bar([x], [thr], width=0.74, color=col, edgecolor=F.INK, linewidth=0.8, zorder=2); ax.text(x, thr + 0.02, "%.3g" % thr if thr >= 0.1 else "%.3f" % thr, fontsize=F.FS_SMALL, ha="center", va="bottom")
    R("d", nm.replace("\n", " ") + " (" + regime + ")", regime, "%.5f" % thr, "", "", "yes", "fig9_numbers.md and llm_comparison.json; verified hits per GPU-second = pass@1 (population weights) / GPU-seconds per sample; the throughput does not depend on k")
    for kk, v in pts: R("d", nm.replace("\n", " ") + " (" + regime + ")", "coverage at k = %d" % kk, "%.5f" % thr, "%.4f" % v, "", "S8", "population-weighted pass@k (fraction of held-out problems solved) at the same throughput")
ax.set_ylim(0, 1.4); ax.set_yticks([0, 0.35, 0.7, 1.05, 1.4]); ax.set_yticklabels(["0", "0.35", "0.70", "1.05", "1.40"], fontsize=F.FS_TICK); ax.set_xticks(XD); ax.set_xticklabels([s_[0] for s_ in SERD], fontsize=F.FS_SMALL - 0.5, linespacing=1.1); ax.tick_params(axis="x", length=0, pad=2); ax.set_xlim(-0.6, 5.2)
ax.set_ylabel("verified solutions per GPU-second", fontsize=F.FS_LABEL, labelpad=2)
for a_, b_, t in ((-0.45, 1.45, "head-to-head setup\n(460 problems)"), (2.15, 5.05, "across Qwen sizes\n(1,861 problems)")):
    ax.plot([a_, b_], [-0.30, -0.30], color=F.INK, lw=0.7, transform=ax.get_xaxis_transform(), clip_on=False); ax.text((a_ + b_) / 2, -0.33, t, fontsize=F.FS_NOTE, ha="center", va="top", transform=ax.get_xaxis_transform(), linespacing=1.1)
for k, v in NUM["cost"]["api_frontier"].items():
    R("S-cost", k + " estimated API cost (USD, caption only)", "", "%.2f" % v["usd_estimate"], "", "", "no", "fig9_numbers.json; prices reconstructed from gate 23 spend fields, no invoice (A5 follow-up 1 F1-SA-11)")
with open(os.path.join(ROOT, "source_data", "P7", "fig9_data.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["panel", "series", "x", "y", "lo", "hi", "plotted", "source"]); w.writerows(rows)
F.save(fig, out)
