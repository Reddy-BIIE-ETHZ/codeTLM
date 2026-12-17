#!/usr/bin/env python3
"""Figure 1, panels a and b (2 December 2026, second redesign; template: Figure 1 of the dtSFM paper in monochrome). White cards: inputs and outputs; light grey (#F2F2F2): frozen pretrained backbones; mid-light grey (#DCDCDC, heavier border): trainable codeTLM modules.
a: 1-body LLM, problem -> LLM (Qwen-7B, frozen, d = 3,584) -> program (sequence likelihood).
b: 2-body codeTLM in four columns. The two frozen encoders plug into one container of trainable two-body heads (program encoder into its upper left edge, problem encoder into its lower left edge: no bus, no crossings); the container holds the two heads, each a pair of two-layer towers. The problem encoder also runs straight under the container to the decoder (generation conditions on the problem alone), which writes the generated program.
Verified against the code (not a guess): the pair head is two towers 3584-768-512 (GELU, dropout 0.1) with a cosine score, one learned temperature, symmetric InfoNCE, 3,147,008 parameters per tower, 6,294,016 together (lock/LOCK_RECORD.md); there is NO joint embedding or fusion block. The per-test head (gate 27, scripts/gate27/gate27_train.py) is a SEPARATE pair of towers of the same shape, a program (edited variant) tower and a test tower on the frozen features of the test text (input and output), with a learned temperature and bias, binary cross-entropy per (variant, test) pair: 6,294,018 trainable parameters; it does not read the pair towers. The decoder (DEFINITIONS_DECODER_A.md): cross-attentive autoregressive Transformer, 4 layers, model dimension 512, 8 heads, feed-forward 2,048, vocabulary 16,000, a linear projection 3,584 -> 512 of the frozen per-token features of the problem (Qwen2.5-Coder-7B, layer 18, at most 1,024 tokens) as the cross-attention memory, 27,631,104 trainable parameters, trained from random initialisation.
Natural sizes 2.45 x 3.25 and 7.20 x 3.25 inches (assembled at the common scale of Figure 1). python3 fig1ab.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import figure_style as F
F.setup()
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
HERE = os.path.dirname(os.path.abspath(__file__)); INK = F.INK; H = 3.25
WHITE, FROZEN, TRAIN = "#FFFFFF", "#F2F2F2", "#DCDCDC"; FT, FS = F.FS_LABEL - 0.6, F.FS_SMALL + 0.1
def canvas(w):
    fig = plt.figure(figsize=(w, H)); ov = fig.add_axes([0, 0, 1, 1]); ov.set_xlim(0, w); ov.set_ylim(0, H); ov.axis("off")
    ov.plot([0.02], [H - 0.02], marker="s", ms=0.6, mfc="#FDFDFD", mec="#FDFDFD", mew=0)    # near-white mark: both panels are trimmed to the same top edge in the assembly
    return fig, ov
def card(ov, x0, y0, w, h, title, lines=(), fc=WHITE, lw=0.9, ls="-", titlesize=FT):
    ov.add_patch(FancyBboxPatch((x0, y0), w, h, boxstyle="round,pad=0,rounding_size=0.06", linewidth=lw, edgecolor=INK, facecolor=fc, linestyle=ls, zorder=3))
    n = 1 + len(lines); lh = 0.125; top = y0 + h / 2 + (n - 1) * lh / 2
    ov.text(x0 + w / 2, top, title, ha="center", va="center", fontsize=titlesize, fontweight="bold", color=INK, zorder=4)
    for i, t in enumerate(lines): ov.text(x0 + w / 2, top - (i + 1) * lh - 0.01, t, ha="center", va="center", fontsize=FS, color=INK, zorder=4)
def arrow(ov, p, q, ms=6.5): ov.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=ms, lw=0.9, color=INK, shrinkA=0, shrinkB=0, zorder=2))
# ------------------------------------------------------------------ a
fig, ov = canvas(2.45); F.panel_letter(fig, "a", 0.0, 0.995); ov.text(0.38, H - 0.12, "1-body LLM", fontsize=F.FS_HEAD, ha="left", va="center")
X0, W0 = 0.25, 1.95
card(ov, X0, 2.30, W0, 0.50, "Problem", ["specification"]); arrow(ov, (X0 + W0 / 2, 2.30), (X0 + W0 / 2, 2.03))
card(ov, X0, 1.25, W0, 0.78, "LLM", ["(Qwen-7B, frozen)", "d = 3,584"], fc=FROZEN); arrow(ov, (X0 + W0 / 2, 1.25), (X0 + W0 / 2, 0.98))
card(ov, X0, 0.48, W0, 0.50, "Program", ["(sequence likelihood)"])
F.save(fig, os.path.join(HERE, "panels", "fig1n_a"))
# ------------------------------------------------------------------ b
fig, ov = canvas(7.20); F.panel_letter(fig, "b", 0.0, 0.995); ov.text(0.38, H - 0.12, "2-body codeTLM", fontsize=F.FS_HEAD, ha="left", va="center")
C1, C2, C3, C4 = (0.05, 1.10), (1.40, 1.55), (3.30, 2.20), (5.85, 1.30)           # (x0, width) of the four columns
YP, YQ = 2.60, 1.10
card(ov, C1[0], YP - 0.26, C1[1], 0.52, "Program", ["Candidate code"]); card(ov, C1[0], YQ - 0.26, C1[1], 0.52, "Problem", ["Specification & tests"])
card(ov, C2[0], YP - 0.42, C2[1], 0.84, "Program Encoder", ["LLM (Qwen-7B, frozen)", "layer 18, mean pool", "d = 3,584"], fc=FROZEN)
card(ov, C2[0], 0.45, C2[1], 1.30, "Problem Encoder", ["LLM (Qwen-7B, frozen)", "layer 18, d = 3,584", "reads the problem and", "each test case"], fc=FROZEN)
arrow(ov, (C1[0] + C1[1], YP), (C2[0], YP)); arrow(ov, (C1[0] + C1[1], YQ), (C2[0], YQ))
# container of the trainable two-body heads
CY0, CY1 = 1.25, 3.12
ov.add_patch(FancyBboxPatch((C3[0], CY0), C3[1], CY1 - CY0, boxstyle="round,pad=0,rounding_size=0.07", linewidth=0.9, edgecolor=INK, facecolor=WHITE, linestyle=(0, (4, 2.5)), zorder=2))
ov.text(C3[0] + C3[1] / 2, CY1 - 0.11, "trainable two-body heads", ha="center", va="center", fontsize=FS, style="italic", zorder=4)
HX, HW = C3[0] + 0.08, C3[1] - 0.16
card(ov, HX, 2.28, HW, 0.66, "Global Pair Head", ["Problem ↔ Program: cosine similarity", "two towers 3584→768→512; 6.3M", "symmetric InfoNCE, learned temperature"], fc=TRAIN, lw=1.3)
card(ov, HX, 1.40, HW, 0.66, "Per-Test Head", ["Program ↔ Test case: failure score", "separate towers 3584\u2192768\u2192512; 6.3M", "binary cross-entropy per test"], fc=TRAIN, lw=1.3)
arrow(ov, (C2[0] + C2[1], YP), (C3[0], YP)); arrow(ov, (C2[0] + C2[1], 1.62), (C3[0], 1.62))     # program encoder -> upper left edge; problem encoder -> lower left edge
# outputs of the heads
card(ov, C4[0], 2.37, C4[1], 0.46, "Pair score", ["cosine similarity"]); card(ov, C4[0], 1.49, C4[1], 0.46, "Test failure score", ["per test case"])
arrow(ov, (HX + HW, 2.60), (C4[0], 2.60)); arrow(ov, (HX + HW, 1.72), (C4[0], 1.72))
# decoder: ONE straight arrow from the problem encoder, underneath the container
card(ov, C4[0], 0.62, C4[1], 0.72, "Cross-Attention Decoder", ["Autoregressive program", "4 layers, 8 heads, d = 512", "27.6M trainable parameters"], fc=TRAIN, lw=1.3, titlesize=FT - 0.2)
arrow(ov, (C2[0] + C2[1], 0.98), (C4[0], 0.98))
arrow(ov, (C4[0] + C4[1] / 2, 0.62), (C4[0] + C4[1] / 2, 0.48)); card(ov, C4[0], 0.06, C4[1], 0.42, "Generated Program", ["Decoder-generated code"])
F.save(fig, os.path.join(HERE, "panels", "fig1n_b"))
