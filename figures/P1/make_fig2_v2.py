#!/usr/bin/env python3
"""Figure 2, assembly of the revised version (1 December 2026, locked by the expert; replaces the assembly of make_fig2.py): vector assembly of the panels a, b, c (as locked), d, e and f (revised drafts), from their transparent PDFs, at one common scale, the white margin of every panel trimmed (trim box read from a 300 dpi
rendering of the panel PDF), rows [a, b], [c, d], [e, f]; the first panel of a row at the left edge and the second at the right edge of the text width (in row [c, d] the second follows the first at 0.2 inch); the page carries a margin of PAD inches on every side so that no ink touches an edge
(the right margin that cut the legend of panel b in the first assembly). Writes OUT.pdf and OUT.png at 600 dpi and runs the edge check of figure_style. Needs pypdf (venv ~/venvs/codetlm-fig).
    ~/venvs/codetlm-fig/bin/python make_fig2_v2.py [OUT_PREFIX]"""
import os, subprocess, sys, tempfile
from PIL import Image, ImageChops
from pypdf import PageObject, PdfReader, PdfWriter, Transformation
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, ".."))
import figure_style as F
P = os.path.join(HERE, "panels"); out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "final", "fig2")
NAMES = {"a": "fig2a", "b": "fig2b", "c": "fig2c", "d": "fig2d_draft1", "e": "fig2e_draft1", "f": "fig2f_draft1"}; ROWS = [["a", "b"], ["c", "d"], ["e", "f"]]; PACK_LEFT = {1}
SHIFT = {"b": -0.25 * 72}      # panel b moved to the left of its right-edge position (1 December 2026, the expert)
PADPX = 6; G = 0.10 * 72; PAD = 0.10 * 72; W = (8.27 - 0.6) * 72
pg = {}; box = {}
for k, f in NAMES.items():
    tmp = os.path.join(tempfile.gettempdir(), "fig2v2_trim_" + f); subprocess.check_call(["pdftocairo", "-png", "-singlefile", "-r", "300", os.path.join(P, f + "_t.pdf"), tmp])
    im = Image.open(tmp + ".png").convert("RGB"); bb = ImageChops.difference(im, Image.new("RGB", im.size, (255, 255, 255))).getbbox()
    x0, y0, x1, y1 = max(bb[0] - PADPX, 0), max(bb[1] - PADPX, 0), min(bb[2] + PADPX, im.width), min(bb[3] + PADPX, im.height)
    page = PdfReader(os.path.join(P, f + "_t.pdf")).pages[0]; Hpt = float(page.mediabox.height)
    assert abs(float(page.mediabox.width) - im.width * 72 / 300) < 1.5, (f, float(page.mediabox.width), im.width * 72 / 300)
    pg[k] = page; box[k] = (x0 * 72 / 300, Hpt - y1 * 72 / 300, (x1 - x0) * 72 / 300, (y1 - y0) * 72 / 300)
s = min((W - (0.2 * 72 if ri in PACK_LEFT else G)) / sum(box[k][2] for k in r) for ri, r in enumerate(ROWS))      # the gap inside a packed row is 0.2 inch, the others sit at the two edges with a gap of at least G
H = sum(max(box[k][3] for k in r) * s for r in ROWS) + G * (len(ROWS) - 1)
page = PageObject.create_blank_page(width=W + 2 * PAD, height=H + 2 * PAD); y = H + PAD; used = 0.0
for r in ROWS:
    rh = max(box[k][3] for k in r) * s
    for i, k in enumerate(r):
        l, b, w, h = box[k]; X = PAD + (0.0 if i == 0 else (box[r[0]][2] * s + 0.2 * 72 if ROWS.index(r) in PACK_LEFT else W - w * s)) + SHIFT.get(k, 0.0); Y = y - h * s
        page.merge_transformed_page(pg[k], Transformation().translate(-l, -b).scale(s, s).translate(X, Y)); used += w * h * s * s
    y -= rh + G
os.makedirs(os.path.dirname(out), exist_ok=True)
wr = PdfWriter(); wr.add_page(page); wr.write(out + ".pdf")
subprocess.check_call(["pdftocairo", "-png", "-singlefile", "-r", str(F.DPI_PNG), out + ".pdf", out])
ok, d = F.check_png_margin(out + ".png", margin=int(0.05 * F.DPI_PNG))
print("scale %.3f; figure %.2f by %.2f in; panels cover %.0f%% of the text area" % (s, (W + 2 * PAD) / 72, (H + 2 * PAD) / 72, 100 * used / (W * H)))
print("type after scaling: headings 8.2 pt -> %.1f, labels 7.4 pt -> %.1f, ticks 7.0 -> %.1f, smallest 5.4 pt -> %.1f" % (8.2 * s, 7.4 * s, 7.0 * s, 5.4 * s))
for r in ROWS: print("row", r, "natural width %.2f in" % (sum(box[k][2] for k in r) / 72))
print("edge check (ink at least 0.05 in from every edge):", "passed" if ok else "FAILED", "distances l,t,r,b in px at 600 dpi:", d)
if not ok: sys.exit(1)
