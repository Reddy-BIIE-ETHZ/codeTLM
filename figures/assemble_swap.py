#!/usr/bin/env python3
"""Vector assembly of Figures 1 and 2 after the swap of 2 December 2026 (same method as P1/make_fig2_v2.py, locked on 1 December 2026: panels trimmed to their ink, one common scale per figure, page margin PAD, edge check of figure_style).
Figure 1 (redesign of 2 December 2026): row [a, b] = the 1-body LLM and the 2-body codeTLM (P0/panels/fig1n_a, fig1n_b), row [c, d] = the former panels a and b of Figure 2 (P1/panels/fig1n_c, fig1n_d: sequence space and the verifier with the binding table).
Figure 2: row [a, b] = the former panels c and d (P1/panels/fig2n_a, fig2n_b), row [c, d] = the former e and f (fig2n_c, fig2n_d), row [e] = P1/panels/fig2n_e (compute footprint, full width).
    ~/venvs/codetlm-fig/bin/python assemble_swap.py fig1|fig2"""
import os, subprocess, sys, tempfile
from PIL import Image, ImageChops
from pypdf import PageObject, PdfReader, PdfWriter, Transformation
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import figure_style as F
CFG = {"fig1": dict(names={"a": "P0/panels/fig1n_a", "b": "P0/panels/fig1n_b", "c": "P1/panels/fig1n_c", "d": "P1/panels/fig1n_d"}, rows=[["a", "b"], ["c", "d"]], pack=set(), shift={}, out="P0/final/fig1"),
       "fig2": dict(names={"a": "P1/panels/fig2n_a", "b": "P1/panels/fig2n_b", "c": "P1/panels/fig2n_c", "d": "P1/panels/fig2n_d", "e": "P1/panels/fig2n_e"}, rows=[["a", "b"], ["c", "d"], ["e"]], pack={0}, shift={}, out="P1/final/fig2")}
cfg = CFG[sys.argv[1]]; out = os.path.join(HERE, cfg["out"]); NAMES, ROWS, PACK_LEFT, SHIFT = cfg["names"], cfg["rows"], cfg["pack"], cfg["shift"]
PADPX = 6; G = 0.10 * 72; PAD = 0.10 * 72; W = (8.27 - 0.6) * 72
pg = {}; box = {}
for k, f in NAMES.items():
    pdf = os.path.join(HERE, f + "_t.pdf"); tmp = os.path.join(tempfile.gettempdir(), "swap_trim_" + os.path.basename(f)); subprocess.check_call(["pdftocairo", "-png", "-singlefile", "-r", "300", pdf, tmp])
    im = Image.open(tmp + ".png").convert("RGB"); bb = ImageChops.difference(im, Image.new("RGB", im.size, (255, 255, 255))).getbbox()
    x0, y0, x1, y1 = max(bb[0] - PADPX, 0), max(bb[1] - PADPX, 0), min(bb[2] + PADPX, im.width), min(bb[3] + PADPX, im.height)
    page = PdfReader(pdf).pages[0]; Hpt = float(page.mediabox.height)
    pg[k] = page; box[k] = (x0 * 72 / 300, Hpt - y1 * 72 / 300, (x1 - x0) * 72 / 300, (y1 - y0) * 72 / 300)
def gap(ri): return 0.2 * 72 if ri in PACK_LEFT else G
s = min((W - (gap(ri) if len(r) > 1 else 0.0)) / sum(box[k][2] for k in r) for ri, r in enumerate(ROWS))
H = sum(max(box[k][3] for k in r) * s for r in ROWS) + G * (len(ROWS) - 1)
page = PageObject.create_blank_page(width=W + 2 * PAD, height=H + 2 * PAD); y = H + PAD; used = 0.0
for ri, r in enumerate(ROWS):
    rh = max(box[k][3] for k in r) * s
    for i, k in enumerate(r):
        l, b, w, h = box[k]; X = PAD + (0.0 if i == 0 else (box[r[0]][2] * s + 0.2 * 72 if ri in PACK_LEFT else W - w * s)) + SHIFT.get(k, 0.0); Y = y - h * s
        page.merge_transformed_page(pg[k], Transformation().translate(-l, -b).scale(s, s).translate(X, Y)); used += w * h * s * s
    y -= rh + G
os.makedirs(os.path.dirname(out), exist_ok=True)
wr = PdfWriter(); wr.add_page(page); wr.write(out + ".pdf")
subprocess.check_call(["pdftocairo", "-png", "-singlefile", "-r", str(F.DPI_PNG), out + ".pdf", out])
ok, d = F.check_png_margin(out + ".png", margin=int(0.05 * F.DPI_PNG))
print("scale %.3f; figure %.2f by %.2f in; panels cover %.0f%% of the text area" % (s, (W + 2 * PAD) / 72, (H + 2 * PAD) / 72, 100 * used / (W * H)))
print("type after scaling: headings 8.2 pt -> %.1f, labels 7.4 pt -> %.1f, ticks 7.0 -> %.1f, smallest 5.4 pt -> %.1f" % (8.2 * s, 7.4 * s, 7.0 * s, 5.4 * s))
for r in ROWS: print("row", r, "natural width %.2f in" % (sum(box[k][2] for k in r) / 72))
print("edge check:", "passed" if ok else "FAILED", d)
if not ok: sys.exit(1)
