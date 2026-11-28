"""Step 6 prep — turn chosen harvested images into web-ready site assets.

usage: python3 -I tools/prep_assets.py <lead_dir>
Reads <lead_dir>/assets.json, a list of:
  {"id": "012", "as": "client-pepsi.png", "kind": "logo"}       logos/badges: trimmed, PNG, max 520px
  {"id": "004", "as": "hero.jpg", "kind": "photo"}               photos: JPEG q80, max 1800px (hero/bg) or 1100px
  {"id": "021", "as": "team-jane.jpg", "kind": "headshot"}       headshots: JPEG q80, max 640px wide
  optional: "max": <px>, "trim": false, "crop": [l, t, r, b] (fractions 0-1)
            "whiten": true  (product shots: push a light studio background to pure white so it blends on tinted tiles)
Writes <lead_dir>/site/assets/<as>.
"""
import json, os, sys
from PIL import Image, ImageChops

Image.MAX_IMAGE_PIXELS = None
lead = sys.argv[1]
raw = os.path.join(lead, 'raw', 'img')
out = os.path.join(lead, 'site', 'assets')
os.makedirs(out, exist_ok=True)
files = {f.split('.')[0]: f for f in os.listdir(raw) if not f.endswith('.svg.png')}


def trim(im):
    rgba = im.convert('RGBA')
    corner = rgba.getpixel((0, 0))
    if corner[3] < 20:  # transparent background
        bbox = rgba.getchannel('A').point(lambda p: 255 if p > 20 else 0).getbbox()
    else:
        bg = Image.new('RGB', rgba.size, corner[:3])
        comp = Image.alpha_composite(Image.new('RGBA', rgba.size, corner[:3] + (255,)), rgba).convert('RGB')
        bbox = ImageChops.difference(comp, bg).point(lambda p: 255 if p > 18 else 0).getbbox()
    return im.crop(bbox) if bbox else im


for a in json.load(open(os.path.join(lead, 'assets.json'))):
    f = files.get(a['id'])
    if not f:
        print('missing id', a['id']); continue
    src = os.path.join(raw, f)
    if f.endswith('.svg'):
        src += '.png'
    im = Image.open(src)
    if a.get('crop'):
        l, t, r, b = a['crop']
        im = im.crop((int(l * im.width), int(t * im.height), int(r * im.width), int(b * im.height)))
    kind = a.get('kind', 'photo')
    dst = os.path.join(out, a['as'])
    if kind in ('logo', 'badge', 'brand-logo'):
        im = im.convert('RGBA')
        if a.get('trim', True):
            im = trim(im)
        m = a.get('max', 520)
        im.thumbnail((m, m))
        im.save(os.path.splitext(dst)[0] + '.png', optimize=True)
    else:
        m = a.get('max', 640 if kind == 'headshot' else 1800 if a['as'].startswith(('hero', 'bg')) else 1100)
        im = im.convert('RGB')
        if a.get('whiten'):
            from PIL import ImageOps
            im = ImageOps.autocontrast(im, cutoff=(0, 1))
            lut = [min(255, int(v * 255 / 232)) if v > 200 else v for v in range(256)]
            im = im.point(lut * 3)
        im.thumbnail((m, m * 3))
        im.save(os.path.splitext(dst)[0] + '.jpg', quality=80, optimize=True, progressive=True)
    print('ok', a['as'], im.size)
