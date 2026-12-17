#!/usr/bin/env python3
"""Figure 2, vector assembly (30 November 2026): the six locked panels, from their transparent PDFs (panels/*_t.pdf), at one common scale (so that the type of every panel shrinks by the same factor), the white margin of every panel trimmed (the trim box is read from a 300 dpi rendering of the panel PDF),
rows [a, b], [c, d], [e, f], the first panel of a row at the left edge and the second at the right edge of the page less 0.3 inch margins (in row [c, d] the second follows the first at 0.2 inch), top-aligned. Needs pypdf (venv ~/venvs/codetlm-fig).
    ~/venvs/codetlm-fig/bin/python make_fig2.py [PANEL_DIR] [OUT_PREFIX]"""
import os, subprocess, sys, tempfile
from PIL import Image, ImageChops
from pypdf import PageObject, PdfReader, PdfWriter, Transformation
HERE = os.path.dirname(os.path.abspath(__file__)); P = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "panels"); out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "fig2")
NAMES = {"a": "fig2a", "b": "fig2b", "c": "fig2c", "d": "fig2d", "e": "fig2e_table", "f": "fig2f"}; ROWS = [["a", "b"], ["c", "d"], ["e", "f"]]; PACK_LEFT = {1}      # row 1 (c, d): the second panel follows the first at a short distance instead of sitting at the right edge
PADPX = 6; G = 0.08 * 72; W = (8.27 - 0.6) * 72
pg = {}; box = {}
for k, f in NAMES.items():
    tmp = os.path.join(tempfile.gettempdir(), "fig2_trim_" + f); subprocess.check_call(["pdftocairo", "-png", "-singlefile", "-r", "300", os.path.join(P, f + "_t.pdf"), tmp])     # the trim box is read from a rendering of the transparent PDF itself, so that it matches the PDF exactly
    im = Image.open(tmp + ".png").convert("RGB"); bb = ImageChops.difference(im, Image.new("RGB", im.size, (255, 255, 255))).getbbox()
    x0, y0, x1, y1 = max(bb[0] - PADPX, 0), max(bb[1] - PADPX, 0), min(bb[2] + PADPX, im.width), min(bb[3] + PADPX, im.height)
    page = PdfReader(os.path.join(P, f + "_t.pdf")).pages[0]; Hpt = float(page.mediabox.height)
    assert abs(float(page.mediabox.width) - im.width * 72 / 300) < 1.5, (f, float(page.mediabox.width), im.width * 72 / 300)
    pg[k] = page; box[k] = (x0 * 72 / 300, Hpt - y1 * 72 / 300, (x1 - x0) * 72 / 300, (y1 - y0) * 72 / 300)     # left, bottom (pdf), width, height in points
s = min((W - G) / sum(box[k][2] for k in r) for r in ROWS)
H = sum(max(box[k][3] for k in r) * s for r in ROWS) + G * (len(ROWS) - 1)
page = PageObject.create_blank_page(width=W, height=H); y = H; used = 0.0
for r in ROWS:
    rh = max(box[k][3] for k in r) * s
    for i, k in enumerate(r):
        l, b, w, h = box[k]; X = 0.0 if i == 0 else (box[r[0]][2] * s + 0.2 * 72 if ROWS.index(r) in PACK_LEFT else W - w * s); Y = y - h * s
        page.merge_transformed_page(pg[k], Transformation().translate(-l, -b).scale(s, s).translate(X, Y)); used += w * h * s * s
    y -= rh + G
wr = PdfWriter(); wr.add_page(page); wr.write(out + ".pdf")
subprocess.check_call(["pdftocairo", "-png", "-singlefile", "-r", "170", out + ".pdf", out])
print("scale %.3f; figure %.2f by %.2f in; panels cover %.0f%% of it" % (s, W / 72, H / 72, 100 * used / (W * H)))
print("type after scaling: panel titles 8.2 pt -> %.1f, labels 7.2 pt -> %.1f, smallest 6.2 pt -> %.1f" % (8.2 * s, 7.2 * s, 6.2 * s))
for r in ROWS: print("row", r, "natural width %.2f in" % (sum(box[k][2] for k in r) / 72))
