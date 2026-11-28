"""Combine QA screenshots into one image Claude reviews (cheap: one image read).

usage: python3 -I tools/sheet_qa.py <lead_dir>   -> build/qa-sheet.png
Desktop page split into 3 columns (scaled), phone page split into 4 columns.
"""
import os, sys
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
build = os.path.join(sys.argv[1], 'build')


def columns(img, ncol, colw):
    scale = colw / img.width
    im = img.resize((colw, int(img.height * scale)))
    seg = (im.height + ncol - 1) // ncol
    out = Image.new('RGB', (ncol * colw + (ncol - 1) * 12, seg), (200, 200, 200))
    for i in range(ncol):
        out.paste(im.crop((0, i * seg, colw, min((i + 1) * seg, im.height))), (i * (colw + 12), 0))
    return out


d = columns(Image.open(os.path.join(build, 'qa-desktop.png')).convert('RGB'), 3, 520)
m = columns(Image.open(os.path.join(build, 'qa-mobile.png')).convert('RGB'), 5, 230)
H = max(d.height, m.height)
sheet = Image.new('RGB', (d.width + 40 + m.width, H), (120, 120, 120))
sheet.paste(d, (0, 0))
sheet.paste(m, (d.width + 40, 0))
if sheet.height > 2400:
    r = 2400 / sheet.height
    sheet = sheet.resize((int(sheet.width * r), 2400))
sheet.save(os.path.join(build, 'qa-sheet.png'))
print(os.path.join(build, 'qa-sheet.png'), sheet.size)
