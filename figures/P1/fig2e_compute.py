#!/usr/bin/env python3
"""Figure 2, panel e (2 December 2026): compute footprint, building the binding table against training codeTLM (moved from Figure 1c of draft 1). GPU-hours billed from ledger/spend_ledger.csv (audits A1 to A5 follow-up 1, F1-CL-3). No gate or package codes on the plot (they are in source_data/P1/fig2e_compute.csv, the caption and Table 3).
Building the binding and mutagenesis table (P1 gates 1 to 7): DMS single-token scan (gate 4b) 834.9; repertoire generation and verification (gate 2) 658.3; DMS-guided combinatorial library (gate 5) 379.1; operator and neighbour-problem assays (gates 1, 3, 4, 6, 7) 82.5; total 1,954.8. codeTLM training and workflows: pair ranker, ablations and screening (P2 to P7) 60.9; generative decoder scaling (P8) 38.9; total 99.8. P8 gate 31's other 1,003.9 GPU-hours (the recursive rounds: lineage generation and verification, the titration grids, round 0) are not included (Table 3).
Natural size 10.7 x 2.5 inches so that the assembly at the common scale spans the text width. python3 fig2e_compute.py [OUT_PREFIX]"""
import csv, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import figure_style as F
F.setup()
import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", "..")
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "panels", "fig2n_e"); INK = F.INK
FW, FH = float(os.environ.get("PANEL_W", "10.78")), 2.45
fig = plt.figure(figsize=(FW, FH))
ov = fig.add_axes([0, 0, 1, 1]); ov.set_xlim(0, FW); ov.set_ylim(0, FH); ov.axis("off"); ov.set_zorder(5); ov.patch.set_alpha(0)
F.panel_letter(fig, "e", 0.0, 0.995)
ov.text(0.38, FH - 0.12, "compute footprint: building the binding table vs training codeTLM", fontsize=F.FS_HEAD, ha="left", va="center")
AXL, AXB, AXW, AXH = 2.85, 0.55, 7.80, 1.50
ax = fig.add_axes([AXL / FW, AXB / FH, AXW / FW, AXH / FH]); YL = (0.45, 7.05); ax.set_ylim(*YL); ax.set_xlim(0, 950)
BARS = [("DMS single-token scan", 834.9, 6.30, "w", "P1 gate 4b"), ("repertoire generation & verification", 658.3, 5.60, "w", "P1 gate 2"), ("DMS-guided combinatorial library", 379.1, 4.90, "w", "P1 gate 5"),
        ("operator & neighbour-problem assays", 82.5, 4.20, "w", "P1 gates 1 (1.99), 3 (0.10), 4 (43.10), 6 (1.40), 7 (35.90)"),
        ("pair ranker, ablations & screening", 60.9, 2.50, "b", "P2 to P7 GPU-hour rows of the ledger (60.91)"), ("generative decoder scaling", 38.9, 1.80, "b", "P8 gate 31 rows 68 and 69: 24.76 (sizes) + 14.14 (fractions) = 38.90")]
rows = []
for lab, v, y, col, src in BARS:
    ax.barh([y], [v], height=0.50, color=INK if col == "b" else "white", edgecolor=INK, linewidth=0.8, zorder=2)
    ax.text(v + 12, y, "%.1f" % v, fontsize=F.FS_NOTE, va="center", ha="left"); rows.append(["e", lab, "%.1f" % v, "GPU-hours billed", src])
ax.set_yticks([b[2] for b in BARS]); ax.set_yticklabels([b[0] for b in BARS], fontsize=F.FS_TICK); ax.tick_params(axis="y", length=0, pad=3)
ax.set_xticks([0, 200, 400, 600, 800]); ax.set_xticklabels(["0", "200", "400", "600", "800"], fontsize=F.FS_TICK); ax.set_xlabel("GPU-hours billed", fontsize=F.FS_LABEL, labelpad=2); ax.spines["left"].set_visible(False)
def yin(v): return AXB + (v - YL[0]) / (YL[1] - YL[0]) * AXH
for (a_, b_, head, hy) in ((6.30, 4.20, "building the binding & mutagenesis table (1,954.8 GPU-h)", 6.88), (2.50, 1.80, "codeTLM training & workflows (99.8 GPU-h)", 3.20)):
    xb = 0.50
    ov.plot([xb, xb], [yin(b_ - 0.25), yin(a_ + 0.25)], color=INK, lw=0.8, zorder=2); ov.plot([xb, xb + 0.07], [yin(b_ - 0.25)] * 2, color=INK, lw=0.8); ov.plot([xb, xb + 0.07], [yin(a_ + 0.25)] * 2, color=INK, lw=0.8)
    ov.text(xb, yin(hy), head, fontsize=F.FS_NOTE + 0.4, ha="left", va="center", fontweight="bold")
rows.append(["e", "building the binding & mutagenesis table, total", "1954.8", "GPU-hours billed", "834.9 + 658.3 + 379.1 + 82.5 (P1 gates 1 to 7; 1,973.4 with calibration, lineage screen and audit)"])
rows.append(["e", "codeTLM training & workflows, total", "99.8", "GPU-hours billed", "60.9 + 38.9 = 99.8 (99.81); P8 gate 31's other 1,003.9 GPU-hours (the recursive rounds: lineage generation and verification, the titration grids, round 0) are not included, see Table 3"])
ov.text(AXL + AXW - 0.1, 1.05, "inference: 0.0186 GPU-s / program (ranker)\n0.0044 GPU-s / sample (decoder)", fontsize=F.FS_SMALL + 0.2, ha="right", va="center", linespacing=1.15)
rows.append(["e", "inference cost, ranker", "0.0186", "GPU-seconds per program", "gate21_report.md"]); rows.append(["e", "inference cost, decoder", "0.00437", "GPU-seconds per sample", "F1-SA-13 PASS"])
with open(os.path.join(ROOT, "source_data", "P1", "fig2e_compute.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["panel", "item", "value", "unit", "source"]); w.writerows(rows)
F.save(fig, out)
