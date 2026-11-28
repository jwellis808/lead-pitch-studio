"""Step 2 — Contact sheet(s) of harvested images, numbered for classification.

usage: python3 -I tools/sheet.py <lead_dir>
Writes raw/sheet-1.png, raw/sheet-2.png ... (30 images each, labelled with id and pixel size).
Includes harvested images and user uploads (raw/img/u001.jpg …). Skips files under 1.5 KB.
"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont

Image.MAX_IMAGE_PIXELS = None
lead = sys.argv[1]
raw = os.path.join(lead, 'raw')
F = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Bold.otf', 15)
items = []
imgdir = os.path.join(raw, 'img')
for f in sorted(os.listdir(imgdir)):
    if f.endswith('.svg.png'):
        continue
    im = {'id': f.split('.')[0], 'file': f}
    p = os.path.join(imgdir, f)
    if os.path.getsize(p) < 1500:
        continue
    src = p + '.png' if p.endswith('.svg') and os.path.exists(p + '.png') else p
    try:
        img = Image.open(src)
        img.load()
    except Exception:
        continue
    items.append((im['id'], img))

W, H, COLS, PER = 300, 220, 6, 30
for s in range(0, max(len(items), 1), PER):
    chunk = items[s:s + PER]
    if not chunk:
        break
    rows = (len(chunk) + COLS - 1) // COLS
    sheet = Image.new('RGB', (COLS * W, rows * (H + 24)), (205, 205, 205))
    d = ImageDraw.Draw(sheet)
    for i, (iid, img) in enumerate(chunk):
        x, y = (i % COLS) * W, (i // COLS) * (H + 24)
        size = f'{img.width}x{img.height}'
        t = img.convert('RGBA')
        t.thumbnail((W - 10, H - 10))
        bg = Image.new('RGBA', (W - 10, H - 10), (128, 128, 128, 255))
        bg.paste(t, ((W - 10 - t.width) // 2, (H - 10 - t.height) // 2), t)
        sheet.paste(bg.convert('RGB'), (x + 5, y + 5))
        d.text((x + 6, y + H + 2), f'#{iid}  {size}', font=F, fill=(0, 0, 0))
    out = os.path.join(raw, f'sheet-{s // PER + 1}.png')
    sheet.save(out)
    print(out, len(chunk))
