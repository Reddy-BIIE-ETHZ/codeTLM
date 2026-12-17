#!/usr/bin/env python3
"""Figure 7 (package P5, gates 22 and 23, audit A4 follow-up 2 for panel a; 1 December 2026, draft 2): filters and LLM judges, a 2 x 2 grid, house style (figure_style.py).
a: score correlation among the failing programs of each problem (Spearman median per problem, bars with the interquartile range over problems), the 300-problem sample of gate 23 (results/gate23/pairwise_spearman.json, audit A4 follow-up 2, F2-4): between judges (grey), codeTLM with each judge and with execution agreement (black).
b: enrichment (likelihood ratio, share of correct programs kept over the share of failing programs kept) at the top 5% of the pool of 112, 1,150 problems of gate 22 (results/gate22/gate22_tables.md): the partner filter alone (white) and with codeTLM (black, 95% interval over problems); dashed line at 1 (no enrichment), dotted line at the likelihood ratio of codeTLM alone (4.9).
c: Sonnet 5.5 at effort low, 300 problems of gate 23 (results/gate23/gate23_tables.md): solved at the first call when codeTLM keeps its top k programs and the judge reads only those (ties by codeTLM; 112 = the judge with codeTLM breaking ties), against the judge alone at 112 calls. The tables hold no interval of the absolute value, only of the paired change (panel d).
d: change in solved at the first call against the judge alone (112 calls), codeTLM top 64 and top 32 then the judge, ties by codeTLM, three judges, paired 95% intervals of gate23_tables.md.
Everything else (Opus 5.5 and Fable 5.2 curves, observed against independent product, the agreement and 1-body row, the other pairs, the 1,150-problem correlations of gate 22) is in source_data/P5/fig7_data.csv (plotted = S7, ST4 or no).   python3 fig7.py [OUT_PREFIX]"""
import csv, json, math, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import figure_style as F
F.setup()
import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", "..")
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "final", "fig7")
GREY = "#8C8C8C"; rows = []
def R(panel, series, value, lo="", hi="", plotted="yes", source=""): rows.append([panel, series, "%s" % value, lo, hi, plotted, source])
# ------------------------------------------------------------------ data
PW = json.load(open(os.path.join(ROOT, "results", "gate23", "pairwise_spearman.json")))["pairs"]
g22 = open(os.path.join(ROOT, "results", "gate22", "gate22_tables.md")).read(); LR = {}
for l in g22.split("## Likelihood ratios")[1].split("\n## ")[0].split("\n"):
    c = [x.strip() for x in l.strip().strip("|").split("|")]
    if len(c) == 8 and c[1] in ("0.05", "0.10", "0.20", "0.30", "0.50") and "(" in c[5]:
        m = re.match(r"([\d.]+) \(([\d.]+) to ([\d.]+)\)", c[5]); LR[(c[0], float(c[1]))] = (float(c[2]), float(c[3]), float(c[4]), float(m.group(1)), float(m.group(2)), float(m.group(3)), c[6], c[7])
g23 = open(os.path.join(ROOT, "results", "gate23", "gate23_tables.md")).read(); J = {}
for name in ("Sonnet 5.5", "Opus 5.5", "Fable 5.2"):
    sec = g23.split("## %s, effort low, pool 112" % name)[1].split("\n## ")[0]; T = {}
    for l in sec.split("\n"):
        c = [x.strip() for x in l.strip().strip("|").split("|")]
        if len(c) >= 6 and (c[0] in ("Judge alone (current practice)", "Judge, ties by TLM", "TLM alone (context)") or (c[0].startswith("TLM top") and c[0].endswith("ties by TLM"))):
            m = re.match(r"([+-][\d.]+) \(([+-][\d.]+) to ([+-][\d.]+)\)", c[4]); T[c[0]] = (int(c[1]), float(c[2]), float(c[3]), float(m.group(1)), float(m.group(2)), float(m.group(3)))
    J[name] = T; ctl = re.search(r"another problem's statement ([\d.]+)", sec); J[name]["ctl"] = float(ctl.group(1)) if ctl else None
# ------------------------------------------------------------------ frame
FW, FH = 7.6, 4.65; H = 1.32; W = 2.90; fig = plt.figure(figsize=(FW, FH))
XA0, XB0 = 0.85, 4.55; YT, YB = 0.62 + H + 0.95, 0.62
def mk(x0, y0, letter, head, ylabel, ylim, yticks, yticklabels):
    ax = fig.add_axes([x0 / FW, y0 / FH, W / FW, H / FH]); ax.set_ylim(*ylim); ax.set_yticks(yticks); ax.set_yticklabels(yticklabels, fontsize=F.FS_TICK); ax.set_ylabel(ylabel, fontsize=F.FS_LABEL, labelpad=2)
    fig.text((x0 - 0.62) / FW, (y0 + H + 0.34) / FH, letter, fontsize=F.FS_LETTER, fontweight="bold", va="top", ha="left"); fig.text((x0 - 0.30) / FW, (y0 + H + 0.10) / FH, head, fontsize=F.FS_LABEL, va="bottom", ha="left")
    return ax
def bar(ax, x, v, fill, lo=None, hi=None, w=0.72, cap=0.13):
    ax.bar([x], [v], width=w, color=fill, edgecolor=F.INK, linewidth=0.8, zorder=2)
    if lo is None: return
    if fill == F.INK and lo < v:                       # the part of the whisker inside a black bar is white
        ax.plot([x, x], [lo, v], color="white", lw=0.8, zorder=3); ax.plot([x - cap, x + cap], [lo, lo], color="white", lw=0.8, zorder=3)
        ax.plot([x, x], [v, hi], color=F.INK, lw=0.8, zorder=3); ax.plot([x - cap, x + cap], [hi, hi], color=F.INK, lw=0.8, zorder=3)
    else:
        ax.plot([x, x], [lo, hi], color=F.INK, lw=0.8, zorder=3); [ax.plot([x - cap, x + cap], [t, t], color=F.INK, lw=0.8, zorder=3) for t in (lo, hi)]
def groups(ax, spans):
    for x0_, x1_, t in spans:
        ax.plot([x0_, x1_], [-0.20, -0.20], color=F.INK, lw=0.7, transform=ax.get_xaxis_transform(), clip_on=False); ax.text((x0_ + x1_) / 2, -0.225, t, fontsize=F.FS_NOTE, ha="center", va="top", transform=ax.get_xaxis_transform())
TK = F.FS_SMALL - 0.7
# ------------------------------------------------------------------ a
ax = mk(XA0, YT, "a", "score correlation: failing programs", "Spearman correlation\n(median, interquartile range)", (0, 0.8), [0, 0.2, 0.4, 0.6, 0.8], ["0", "0.2", "0.4", "0.6", "0.8"])
PA = [("Sonnet 5.5|Opus 5.5", "Sonnet\n– Opus", GREY, 0), ("Sonnet 5.5|Fable 5.2", "Sonnet\n– Fable", GREY, 1), ("Opus 5.5|Fable 5.2", "Opus\n– Fable", GREY, 2),
      ("TLM|Sonnet 5.5", "Sonnet\n5.5", F.INK, 3.7), ("TLM|Opus 5.5", "Opus\n5.5", F.INK, 4.7), ("TLM|Fable 5.2", "Fable\n5.2", F.INK, 5.7), ("TLM|execution agreement", "execution\nagreement", F.INK, 6.7)]
for key, lab, col, x in PA:
    p = PW[key]; bar(ax, x, p["median"], col, p["q25"], p["q75"])
ax.set_xticks([x for *_, x in PA]); ax.set_xticklabels([l for _, l, _, _ in PA], fontsize=TK, linespacing=1.1); ax.tick_params(axis="x", length=0, pad=2); ax.set_xlim(-0.6, 7.3)
groups(ax, [(-0.45, 2.45, "between LLM judges"), (3.25, 7.15, "codeTLM paired with")])
shown = {k for k, *_ in PA}
for key, p in PW.items():
    R("a", key.replace("|", " – "), "%.4f" % p["median"], "%.4f" % p["q25"], "%.4f" % p["q75"], "yes" if key in shown else ("ST4" if key in ("TLM|one-body ratio", "TLM|visible examples") else "no"), "gate23 sample of 300 problems, %d with variation; interquartile range over problems; bootstrap 95%% interval of the median %.4f to %.4f; audit A4 follow-up 2, F2-4 PASS" % (p["problems"], p["ci95"][0], p["ci95"][1]))
for l in g22.split("## Rank correlation among the failing programs")[1].split("\n## ")[0].split("\n"):
    c = [x.strip() for x in l.strip().strip("|").split("|")]
    if len(c) == 4 and c[1] and c[1][0].isdigit():
        q = c[2].split(" to "); R("a", "gate 22: " + c[0], c[1], q[0], q[1], "no", "gate22_tables.md, 1,150-problem pool, %s problems with variation" % c[3])
# ------------------------------------------------------------------ b
ax = mk(XB0, YT, "b", "combining screens: top-5% enrichment", "likelihood ratio\n(top 5% of the pool)", (0, 28), [0, 5, 10, 15, 20, 25], ["0", "5", "10", "15", "20", "25"])
PB = [("agreement and onebody", "tlm and onebody", "Qwen-7B\n(1-body)", 0.0), ("tlm and agreement", "tlm and agreement", "execution\nagreement", 3.0), ("tlm and visible", "tlm and visible", "visible\nexamples", 6.0)]
for _, key, lab, x in PB:
    a, b, prod, ob, lo, hi, ratio, kept = LR[(key, 0.05)]; partner = b            # LR a is codeTLM (4.90), LR b the partner filter
    bar(ax, x, partner, F.WHITE); bar(ax, x + 1, ob, F.INK, lo, hi)
    R("b", lab.replace("\n", " ") + ", partner filter alone", "%.2f" % partner, "", "", "yes", "gate22_tables.md, q = 0.05")
    R("b", lab.replace("\n", " ") + ", + codeTLM", "%.2f" % ob, "%.2f" % lo, "%.2f" % hi, "yes", "gate22_tables.md, q = 0.05; observed over predicted %s; correct programs kept %s" % (ratio, kept))
    R("b", lab.replace("\n", " ") + ", independent product", "%.2f" % prod, "", "", "S7", "gate22_tables.md, q = 0.05")
a, b, prod, ob, lo, hi, ratio, kept = LR[("agreement and onebody", 0.05)]; R("b", "execution agreement + Qwen-7B (1-body), observed", "%.2f" % ob, "%.2f" % lo, "%.2f" % hi, "S7", "gate22_tables.md, q = 0.05; product %.2f; observed over predicted %s" % (prod, ratio))
for (key, q), v in LR.items():
    if q != 0.05: R("b", "%s at q = %.2f, observed" % (key, q), "%.2f" % v[3], "%.2f" % v[4], "%.2f" % v[5], "S7", "gate22_tables.md; product %.2f; observed over predicted %s" % (v[2], v[6]))
ax.axhline(1.0, color=F.CHANCE, lw=0.7, ls=(0, (3, 2)), zorder=1); ax.axhline(LR[("tlm and agreement", 0.05)][0], color=F.CHANCE, lw=0.8, ls=(0, (1, 1.6)), zorder=1)
ax.text(1.45, LR[("tlm and agreement", 0.05)][0] + 0.7, "codeTLM alone, 4.9", fontsize=F.FS_SMALL - 0.6, ha="left", va="bottom")
ax.set_xticks([0.5, 3.5, 6.5]); ax.set_xticklabels([l for _, _, l, _ in PB], fontsize=F.FS_SMALL - 0.3, linespacing=1.1); ax.tick_params(axis="x", length=0, pad=2); ax.set_xlim(-0.7, 8.1)
for i, (t, f) in enumerate((("partner filter alone", F.WHITE), ("+ codeTLM", F.INK))):
    yy = 26.5 - 2.4 * i; ax.add_patch(plt.Rectangle((-0.55, yy - 0.7), 0.5, 1.4, facecolor=f, edgecolor=F.INK, linewidth=0.7, clip_on=False)); ax.text(0.15, yy, t, fontsize=F.FS_SMALL, ha="left", va="center")
# ------------------------------------------------------------------ c
ax = mk(XA0, YB, "c", "codeTLM pre-screening before Sonnet 5.5: pool of 112", "solved at first test run", (0.75, 0.90), [0.75, 0.80, 0.85, 0.90], ["0.75", "0.80", "0.85", "0.90"])
S = J["Sonnet 5.5"]; CUT = [(8, "TLM top 8, then judge, ties by TLM"), (16, "TLM top 16, then judge, ties by TLM"), (32, "TLM top 32, then judge, ties by TLM"), (64, "TLM top 64, then judge, ties by TLM")]
xs = list(range(4)); ys = [S[k][1] for _, k in CUT]; base = S["Judge alone (current practice)"][1]
ax.axhline(base, color=F.CHANCE, lw=0.8, ls=(0, (3, 2)), zorder=1); ax.plot(xs, ys, color=F.CHANCE, lw=0.8, zorder=2)
for x, y in zip(xs, ys): ax.plot([x], [y], marker="o", ms=4.4, mfc=F.INK, mec=F.INK, mew=0.8, ls="none", zorder=4)
ax.text(3.45, base - 0.0025, "no pre-screen: Sonnet 5.5\non all 112 programs (%.3f)" % base, fontsize=F.FS_SMALL, ha="right", va="top", linespacing=1.15)
ax.set_xticks(xs); ax.set_xticklabels(["8\n(\u221293%)", "16\n(\u221286%)", "32\n(\u221271%)", "64\n(\u221243%)"], fontsize=F.FS_TICK - 0.4, linespacing=1.1); ax.set_xlim(-0.45, 3.45); ax.set_xlabel("top programs from codeTLM sent to Sonnet 5.5 (of 112)", fontsize=F.FS_LABEL, labelpad=2)
for (calls, k), x in zip(CUT, xs): R("c", "codeTLM top %d, then Sonnet 5.5" % calls, "%.4f" % S[k][1], "", "", "yes", "gate23_tables.md, effort low, 300 problems; no interval of the absolute value in the tables; paired change %+.3f (%+.3f to %+.3f)" % (S[k][3], S[k][4], S[k][5]))
R("c", "Sonnet 5.5 with codeTLM breaking ties (112 programs)", "%.4f" % S["Judge, ties by TLM"][1], "", "", "no", "gate23_tables.md; paired change %+.3f (%+.3f to %+.3f); in the caption" % S["Judge, ties by TLM"][3:6])
R("c", "no pre-screen: Sonnet 5.5 on all 112 programs", "%.4f" % base, "", "", "yes", "gate23_tables.md")
for name in J:
    R("c", "%s, TLM alone (context)" % name, "%.4f" % J[name]["TLM alone (context)"][1], "", "", "no", "gate23_tables.md; stated in the caption")
    R("S7", "%s, unrelated-problem control (first 100 problems)" % name, "%.3f" % J[name]["ctl"], "", "", "S7", "gate23_tables.md")
    if name != "Sonnet 5.5":
        R("c", "%s on all 112 programs" % name, "%.4f" % J[name]["Judge alone (current practice)"][1], "", "", "S7", "gate23_tables.md")
        for calls, k in CUT + [(112, "Judge, ties by TLM")]: R("c", "%s, codeTLM top %d then judge" % (name, calls) if calls < 112 else "%s with codeTLM breaking ties (112 programs)" % name, "%.4f" % J[name][k][1], "", "", "S6", "gate23_tables.md; paired change %+.3f (%+.3f to %+.3f)" % J[name][k][3:6])
# ------------------------------------------------------------------ d
ax = mk(XB0, YB, "d", "codeTLM pre-screening across frontier judges", "change in solved at\nthe first test run", (-0.06, 0.06), [-0.06, -0.03, 0, 0.03, 0.06], ["\u22120.06", "\u22120.03", "0", "+0.03", "+0.06"])
GR = ["Sonnet 5.5", "Opus 5.5", "Fable 5.2"]; XG = [0.0, 2.6, 5.2]
for g, name in enumerate(GR):
    for s_, (calls, fill, dx) in enumerate(((64, F.INK, -0.16), (32, F.WHITE, 0.16))):
        k = "TLM top %d, then judge, ties by TLM" % calls; v = J[name][k]; x = XG[g] + dx
        ax.plot([x, x], [v[4], v[5]], color=F.INK, lw=0.9, zorder=2); [ax.plot([x - 0.07, x + 0.07], [t, t], color=F.INK, lw=0.9, zorder=2) for t in (v[4], v[5])]
        ax.plot([x], [v[3]], marker="o", ms=4.6, mfc=fill, mec=F.INK, mew=0.9, ls="none", zorder=3, clip_on=False)
        R("d", "%s, codeTLM top %d then judge (%d%% fewer judge calls)" % (name, calls, round(100 * (1 - calls / 112))), "%+.3f" % v[3], "%+.3f" % v[4], "%+.3f" % v[5], "yes", "gate23_tables.md, paired change against the judge on all 112 programs (%.3f); solved at the first call %.3f" % (J[name]["Judge alone (current practice)"][1], v[1]))
ax.axhline(0, color=F.CHANCE, lw=0.8, ls=(0, (3, 2)), zorder=1); ax.text(5.95, 0.0035, "judge on all\n112 programs", fontsize=F.FS_SMALL, ha="left", va="bottom", linespacing=1.15)
ax.set_xlim(-0.8, 7.5); ax.set_xticks(XG); ax.set_xticklabels(["%s\n(alone: %.3f)" % (n, J[n]["Judge alone (current practice)"][1]) for n in GR], fontsize=F.FS_SMALL, linespacing=1.15); ax.tick_params(axis="x", length=0, pad=2)
for i, (t, f) in enumerate((("codeTLM top 64 (\u221243% calls)", F.INK), ("codeTLM top 32 (\u221271% calls)", F.WHITE))):
    yy = 0.052 - 0.0125 * i; ax.plot([3.55], [yy], marker="o", ms=4.2, mfc=f, mec=F.INK, mew=0.9, ls="none"); ax.text(3.8, yy, t, fontsize=F.FS_SMALL, ha="left", va="center")
with open(os.path.join(ROOT, "source_data", "P5", "fig7_data.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["panel", "series", "value_or_median", "lo_or_q25", "hi_or_q75", "plotted", "source"]); w.writerows(rows)
F.save(fig, out)
