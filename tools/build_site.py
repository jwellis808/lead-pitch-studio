"""Step 6 — Build the redesign from content.json.

usage: python3 -I tools/build_site.py <lead_dir> [--canvas <blobmap.json>]

Inputs : <lead_dir>/content.json, images in <lead_dir>/site/assets/
Outputs: <lead_dir>/site/index.html + dc-runtime.js   standalone, hostable site
         <lead_dir>/site/Main.dc.html                  design-component source (asset paths)
         <lead_dir>/site/assets/mark.svg               logo mark (used by the video)
 --canvas: also <lead_dir>/canvas/project/Main.dc.html and Brand.dc.html with /_blob/ URLs,
           where blobmap.json maps asset filename -> "/_blob/<id>" (from the Artifact upload results).
"""
import json, os, re, sys, copy, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
lead = os.path.abspath(sys.argv[1])
C = json.load(open(os.path.join(lead, 'content.json')))
blobmap = json.load(open(sys.argv[sys.argv.index('--canvas') + 1])) if '--canvas' in sys.argv else None
assets_dir = os.path.join(lead, 'site', 'assets')
asset_files = set(os.listdir(assets_dir)) if os.path.isdir(assets_dir) else set()

# ---------- color ----------
def hx(h):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def tohex(c):
    return '#%02X%02X%02X' % tuple(max(0, min(255, round(v))) for v in c)
def lum(c):
    def ch(v):
        v /= 255; return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = (ch(v) for v in c); return 0.2126 * r + 0.7152 * g + 0.0722 * b
def contrast(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True); return (la + 0.05) / (lb + 0.05)
def mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))
WHITE, INK, LINEN = (255, 255, 255), (23, 24, 27), (245, 244, 241)

def palette(accent_hex):
    a = hx(accent_hex)
    while contrast(WHITE, a) < 4.6:            # white text on buttons
        a = mix(a, (0, 0, 0), 0.06)
    t = a
    while contrast(WHITE, t) < 5.6 or contrast(LINEN, t) < 4.8:  # accent text on light grounds
        t = mix(t, (0, 0, 0), 0.06)
    deep = mix(t, (0, 0, 0), 0.25)
    tint = mix(a, WHITE, 0.9)
    od = hx(accent_hex)
    while contrast(INK, od) < 5.5:             # accent text on dark sections
        od = mix(od, WHITE, 0.08)
    return {'#C4262E': tohex(a), '#A81F26': tohex(t), '#7E161C': tohex(deep), '#FBEAEA': tohex(tint),
            '#FF8A84': tohex(od), 'rgba(196,38,46,': 'rgba(%d,%d,%d,' % tuple(round(v) for v in a)}

PAL = palette(C.get('brand', {}).get('accent', '#C4262E'))

# ---------- icons (24x24 stroke paths) ----------
ICONS = {
    'check': 'M5 12l5 5L20 7', 'building': 'M4 21V5a1 1 0 0 1 1-1h9a1 1 0 0 1 1 1v16M15 9h4a1 1 0 0 1 1 1v11M3 21h18M8 8h3M8 12h3M8 16h3',
    'clock': 'M12 7v5l3 2M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0z', 'sparkle': 'M12 3v4M12 17v4M3 12h4M17 12h4M6 6l2.5 2.5M15.5 15.5L18 18M6 18l2.5-2.5M15.5 8.5L18 6',
    'cross': 'M9 3h6v6h6v6h-6v6H9v-6H3V9h6z', 'hardhat': 'M3 18h18M5 18v-3a7 7 0 0 1 14 0v3M10 8V5h4v3', 'window': 'M4 4h16v16H4zM12 4v16M4 12h16',
    'carpet': 'M3 7h18v10H3zM7 7v10M11 7v10M15 7v10M19 7v10', 'spray': 'M3 20h7M6 20v-9l4-4h6l2 2-2 2h-6M19 14c0 1.6 1 2.4 1 3.5a1 1 0 0 1-2 0c0-1.1 1-1.9 1-3.5z',
    'leaf': 'M5 19C5 11 11 5 20 5c0 9-6 15-14 15M5 19l7-7', 'shield': 'M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z', 'truck': 'M3 6h11v10H3zM14 9h4l3 3v4h-7M7 19a2 2 0 1 0 0-4 2 2 0 0 0 0 4zM17 19a2 2 0 1 0 0-4 2 2 0 0 0 0 4z',
    'home': 'M3 11l9-7 9 7v9a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z', 'tools': 'M14.7 6.3a4 4 0 0 0-5.4 5.4L3 18l3 3 6.3-6.3a4 4 0 0 0 5.4-5.4l-2.6 2.6-2.4-.6-.6-2.4z',
    'star': 'M12 2.5l2.9 6 6.6.8-4.9 4.6 1.3 6.6L12 17.3l-5.9 3.2 1.3-6.6-4.9-4.6 6.6-.8z', 'phone': 'M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.7 2z',
    'calendar': 'M4 5h16v16H4zM4 9h16M8 3v4M16 3v4', 'users': 'M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2M9 11a4 4 0 1 0 0-8 4 4 0 0 0 0 8zM22 21v-2a4 4 0 0 0-3-3.9M16 3.1a4 4 0 0 1 0 7.8',
    'drop': 'M12 3c3 4 6 7 6 11a6 6 0 0 1-12 0c0-4 3-7 6-11z', 'bolt': 'M13 2L4 14h7l-1 8 9-12h-7z', 'trash': 'M4 7h16M10 11v6M14 11v6M5 7l1 13h12l1-13M9 7V4h6v3',
    'map': 'M9 4L3 6v14l6-2 6 2 6-2V4l-6 2zM9 4v14M15 6v14',
    'tire': 'M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18zM12 16a4 4 0 1 0 0-8 4 4 0 0 0 0 8zM12 3v5M12 16v5M3 12h5M16 12h5',
    'chat': 'M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12z', 'heart': 'M12 21s-8-5.5-8-11a4.5 4.5 0 0 1 8-2.8A4.5 4.5 0 0 1 20 10c0 5.5-8 11-8 11z',
}

# ---------- derive + normalise content ----------
def digits(p):
    d = re.sub(r'\D', '', p or '')
    return '+1' + d if len(d) == 10 else '+' + d if d else ''

b = C.setdefault('business', {})
b.setdefault('short', b.get('name', ''))
b.setdefault('legal_name', b.get('name', ''))
b['phone_href'] = digits(b.get('phone'))
b['address_one_line'] = ', '.join(x.strip() for x in (b.get('address') or '').split('\n') if x.strip())
areas = b.get('areas') or []
half = (len(areas) + 1) // 2
b['areas_lines'] = [' · '.join(areas[:half]), ' · '.join(areas[half:])] if len(areas) > 4 else [' · '.join(areas)] if areas else []
def map_icons(node):
    if isinstance(node, dict):
        if isinstance(node.get('icon'), str) and node['icon'] in ICONS:
            node['icon'] = ICONS[node['icon']]
        for v in node.values():
            map_icons(v)
    elif isinstance(node, list):
        for v in node:
            map_icons(v)
map_icons(C)
for x in (C.get('services', {}) or {}).get('cards', []) or []:
    x.setdefault('icon', ICONS['sparkle'])

def map_images(node, prefix_fn):
    if isinstance(node, dict):
        return {k: map_images(v, prefix_fn) for k, v in node.items()}
    if isinstance(node, list):
        return [map_images(v, prefix_fn) for v in node]
    if isinstance(node, str) and node in asset_files:
        return prefix_fn(node)
    return node

# ---------- logo mark ----------
brand = C.get('brand', {})
def mark_html(dark, url_fn):
    svg = brand.get('mark_svg_dark' if dark else 'mark_svg') or (brand.get('mark_svg') if dark else '')
    if svg and dark and not brand.get('mark_svg_dark'):
        svg = svg.replace(brand.get('mark_ink', '#17181B'), '#FFFFFF')
    if svg:
        svg = re.sub(r'<svg\b', '<svg aria-hidden="true"', svg, count=1)
        svg = re.sub(r'\swidth="[^"]*"|\sheight="[^"]*"', '', svg, count=2)
        h = 34 if dark else 38
        return re.sub(r'<svg\b', f'<svg height="{h}" style="flex: 0 0 auto; width: auto"', svg, count=1)
    logo = brand.get('logo_img_dark' if dark else 'logo_img') or brand.get('logo_img')
    if logo:
        chip = 'background: #FFFFFF; padding: 6px 10px; border-radius: 8px; ' if dark and not brand.get('logo_img_dark') else ''
        return f'<img src="{url_fn(logo)}" alt="{b.get("name", "")} logo" style="{chip}height: {40 if dark else 46}px; width: auto; max-width: 52vw; object-fit: contain; flex: 0 1 auto">'
    return ''

# ---------- render ----------
lead_meta = json.load(open(os.path.join(lead, 'lead.json'))) if os.path.exists(os.path.join(lead, 'lead.json')) else {}
TEMPLATES = json.load(open(os.path.join(ROOT, 'template', 'index.json')))
if '--template' in sys.argv:
    tpl_file = sys.argv[sys.argv.index('--template') + 1]
else:
    ind = lead_meta.get('industry', '')
    if ind not in TEMPLATES:
        raise SystemExit(f'No template for industry "{ind}". New industry: research it and design its template first (SKILL step 3), then register it in template/index.json.')
    tpl_file = TEMPLATES[ind]['template']
tpl = open(os.path.join(ROOT, 'template', tpl_file), encoding='utf-8').read()
tpl = tpl.replace('/*MOTION*/', open(os.path.join(ROOT, 'template', 'motion.css'), encoding='utf-8').read())

def render(url_fn):
    content = map_images(copy.deepcopy(C), url_fn)
    html = tpl
    for k, v in PAL.items():
        html = html.replace(k, v)
    hero_bg = (C.get('hero') or {}).get('bg')
    g_bg = (C.get('guarantee') or {}).get('bg')
    html = html.replace('url(__HERO_BG__)', f'url({url_fn(hero_bg)})' if hero_bg else 'none')
    html = html.replace('url(__GUARANTEE_BG__)', f'url({url_fn(g_bg)})' if g_bg else 'none')
    html = html.replace('__TITLE__', C.get('seo_title') or b.get('name', 'Website'))
    html = html.replace('<!--MARK-->', mark_html(False, url_fn)).replace('<!--MARK_DARK-->', mark_html(True, url_fn))
    blob = json.dumps(content, ensure_ascii=False).replace('</', '<\\/')
    html = html.replace('/*CONTENT*/{}/*END*/', blob)
    return html

def standalone(dc_html, title):
    helmet = re.search(r'<helmet>(.*?)</helmet>', dc_html, re.S).group(1)
    body = re.sub(r'<helmet>.*?</helmet>', '', re.search(r'<x-dc>(.*?)</x-dc>', dc_html, re.S).group(1), flags=re.S)
    script = re.search(r'<script type="text/x-dc"[^>]*>(.*?)</script>', dc_html, re.S).group(1)
    return (f'<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
            f'<meta name="viewport" content="width=device-width, initial-scale=1">\n<title>{title}</title>\n'
            f'<meta name="description" content="{(C.get("hero") or {}).get("sub", "")}">\n'
            f'{helmet.strip()}\n<script src="dc-runtime.js"></script>\n</head>\n<body>\n'
            f'<template id="dc-template">{body}</template>\n<div id="dc-root"></div>\n'
            f'<script>\n{script.strip()}\ndcMount(Component);\n</script>\n</body>\n</html>\n')

site = os.path.join(lead, 'site')
os.makedirs(site, exist_ok=True)
local = render(lambda f: 'assets/' + f)
open(os.path.join(site, 'Main.dc.html'), 'w', encoding='utf-8').write(local)
open(os.path.join(site, 'index.html'), 'w', encoding='utf-8').write(standalone(local, C.get('seo_title') or b.get('name', '')))
shutil.copy(os.path.join(ROOT, 'tools', 'dc-runtime.js'), os.path.join(site, 'dc-runtime.js'))
if brand.get('mark_svg'):
    open(os.path.join(assets_dir, 'mark.svg'), 'w').write(brand['mark_svg'])
    os.makedirs(os.path.join(lead, 'build'), exist_ok=True)
    dark = brand.get('mark_svg_dark') or brand['mark_svg'].replace(brand.get('mark_ink', '#17181B'), '#FFFFFF')
    open(os.path.join(lead, 'build', 'mark-dark.svg'), 'w').write(dark)
print('site:', os.path.join(site, 'index.html'))

# ---------- canvas versions ----------
def brand_board(url_fn):
    orig = brand.get('original_logo')
    sw = [('Brand', PAL['#C4262E'], 'Buttons, highlights'), ('Brand text', PAL['#A81F26'], 'Links, labels'),
          ('Charcoal', '#17181B', 'Text, dark bands'), ('Linen', '#F5F4F1', 'Section ground')]
    swatches = ''.join(
        f'<div style="border-radius: 12px; overflow: hidden; border: 1px solid #E7E6E3; display: flex; flex-direction: column">'
        f'<div style="height: 80px; background: {c}"></div><div style="padding: 10px 12px; font-size: 13px"><strong>{n}</strong><br>'
        f'<span style="color: #5A5D64">{c} · {u}</span></div></div>' for n, c, u in sw)
    before = (f'<img src="{url_fn(orig)}" alt="Original logo" style="max-width: 360px; max-height: 220px">' if orig
              else '<span style="color: #5A5D64">Original logo not captured</span>')
    after_mark = mark_html(False, url_fn).replace('height="38"', 'height="100"').replace('height: 46px', 'height: 120px')
    word = (f'<span style="font-family: \'Manrope\', sans-serif; font-weight: 800; font-size: 64px; letter-spacing: -0.03em; line-height: 1">{brand.get("wordmark", "")}</span>' if brand.get('wordmark') else '')
    desc = (f'<span style="width: 2px; height: 72px; background: #D3D2CE"></span><span style="font-size: 16px; font-weight: 600; letter-spacing: 0.2em; line-height: 1.4; color: #4B4E55; white-space: pre-line">{brand.get("descriptor", "")}</span>' if brand.get('descriptor') else '')
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{b.get("short", "")} Brand Refresh</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&amp;family=Manrope:wght@700;800&amp;display=swap" rel="stylesheet">
<style>body{{margin:0}}</style>
</helmet>
<div style="width: 1200px; height: 720px; box-sizing: border-box; padding: 56px; background: #FFFFFF; font-family: 'Inter', sans-serif; color: #17181B; display: flex; flex-direction: column; gap: 32px">
<div style="display: flex; justify-content: space-between; align-items: baseline">
<h1 style="margin: 0; font-family: 'Manrope', sans-serif; font-size: 32px; font-weight: 800; letter-spacing: -0.02em">{b.get("short", "")} brand refresh</h1>
<span style="font-size: 14px; color: #5A5D64">{brand.get("refresh_note", "Same recognisable mark. Cleaner execution.")}</span>
</div>
<div style="display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 24px; height: 340px">
<div style="background: #F5F4F1; border-radius: 16px; padding: 28px; display: flex; flex-direction: column; gap: 16px">
<span style="font-size: 12px; font-weight: 600; letter-spacing: 0.16em; color: #5A5D64">BEFORE</span>
<div style="flex: 1; display: flex; align-items: center; justify-content: center">{before}</div>
<span style="font-size: 14px; color: #43464C">{brand.get("before_note", "")}</span>
</div>
<div style="background: #F5F4F1; border-radius: 16px; padding: 28px; display: flex; flex-direction: column; gap: 16px">
<span style="font-size: 12px; font-weight: 600; letter-spacing: 0.16em; color: {PAL["#A81F26"]}">AFTER</span>
<div style="flex: 1; display: flex; align-items: center; justify-content: center; gap: 22px">{after_mark}{word}{desc}</div>
<span style="font-size: 14px; color: #43464C">{brand.get("after_note", "")}</span>
</div>
</div>
<div style="display: flex; gap: 24px; align-items: stretch">
<div style="flex: 2; display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 12px">{swatches}</div>
<div style="flex: 1; border: 1px solid #E7E6E3; border-radius: 12px; padding: 18px 20px; display: flex; flex-direction: column; gap: 6px; justify-content: center">
<span style="font-family: 'Manrope', sans-serif; font-weight: 800; font-size: 30px; letter-spacing: -0.02em">Manrope</span>
<span style="font-size: 13px; color: #5A5D64">Headlines and wordmark</span>
<span style="font-size: 18px; margin-top: 6px">Inter</span>
<span style="font-size: 13px; color: #5A5D64">Body and UI</span>
</div>
</div>
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":1200,"height":720}}}}'>
class Component extends DCLogic {{
  renderVals() {{ return {{}}; }}
}}
</script>
</body>
</html>
'''

if blobmap is not None:
    missing = sorted({f for f in asset_files if f not in blobmap and f != 'mark.svg'})
    if missing:
        print('WARNING: not uploaded yet (upload, then add to blobmap):', ', '.join(missing))
    url = lambda f: blobmap.get(f, 'assets/' + f)
    proj = os.path.join(lead, 'canvas', 'project')
    os.makedirs(proj, exist_ok=True)
    open(os.path.join(proj, 'Main.dc.html'), 'w', encoding='utf-8').write(render(url))
    # Brand board only when the user explicitly asked for a logo refresh (brand.mark_svg set).
    with_board = bool(brand.get('mark_svg'))
    if with_board:
        open(os.path.join(proj, 'Brand.dc.html'), 'w', encoding='utf-8').write(brand_board(url))
    idx = os.path.join(proj, 'canvas.json')
    created = json.load(open(idx)).get('createdOnFiles') if os.path.exists(idx) else None
    import datetime
    canvas = {'v': 3, 'createdOnFiles': created or {'v': 1, 'at': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')},
              'title': f'{b.get("name", "")} Website', 'launch': {'view': 'focused', 'file': 'Main.dc.html'}, 'pages': [],
              'boards': {'Main.dc.html': {'x': 0, 'y': 0, 'w': 1440, 'h': 8400, 'title': 'Homepage — desktop', 'expand': 'fill', 'is_interactive': True}},
              'order': ['Main.dc.html'], 'notes': {}, 'designSystems': []}
    if with_board:
        canvas['boards']['Brand.dc.html'] = {'x': 1520, 'y': 0, 'w': 1200, 'h': 720, 'title': 'Brand refresh — before / after'}
        canvas['order'].append('Brand.dc.html')
    json.dump(canvas, open(idx, 'w'), indent=1)
    print('canvas:', proj)
