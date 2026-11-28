"""Step 8 — Before/after website video.

usage: python3 -I tools/make_video.py <lead_dir> [--skip-capture] [--force]

Reads <lead_dir>/video.json (all keys optional except the outro text):
  intro_eyebrow, intro_title, intro_sub, before_caption, after_caption, after_domain,
  outro_eyebrow, outro_title, outro_points (3 short strings), outro_footer,
  music (path relative to repo, default music/Inspired.mp3), music_credit
Captures <lead.json url> (before) and <lead_dir>/site/index.html (after).
No-website leads (lead.json "no_site": true): the before scroll becomes a "Before" card built from
  before_title, before_points (2-4 short factual lines) and optional before_image (a listing or
  social-page screenshot in the lead folder); the phone section shows the new site alone.
Refuses to run unless build/qa.json has no blocking issues (override: --force).
Writes <lead_dir>/build/<slug>-before-after.mp4 (1920x1080, 30fps, H.264 + AAC).
"""
import json, math, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

Image.MAX_IMAGE_PIXELS = None
W, H, FPS = 1920, 1080, 30
TOOLS = os.path.dirname(os.path.abspath(__file__))
FONT = '/usr/share/fonts/opentype/inter/'
BG = (17, 18, 20)

REPO = os.path.dirname(TOOLS)
base = os.path.abspath(sys.argv[1])
skip_capture = '--skip-capture' in sys.argv
P = lambda *a: os.path.join(base, *a)
lead = json.load(open(P('lead.json')))
content = json.load(open(P('content.json')))
cfg = {
    'intro_eyebrow': 'Website redesign',
    'intro_title': content['business']['name'],
    'intro_sub': 'A modern site built to win more customers',
    'before_caption': 'Current website', 'after_caption': 'Redesign concept',
    'outro_eyebrow': 'What changed',
    'outro_footer': f"Redesign concept prepared for {content['business']['name']}",
    'music': 'music/Inspired.mp3',
    'music_credit': 'Music: "Inspired" by Kevin MacLeod (incompetech.com) · Licensed under Creative Commons: By Attribution 4.0',
}
NO_SITE = bool(lead.get('no_site') or not lead.get('url'))
if NO_SITE:
    cfg.update({'intro_eyebrow': 'New website concept', 'after_caption': 'Website concept',
                'before_title': 'No website today', 'outro_eyebrow': 'What they get',
                'outro_footer': f"Website concept prepared for {content['business']['name']}"})
cfg.update(json.load(open(P('video.json'))))
domain = lead['url'].split('://', 1)[-1].split('/')[0] if lead.get('url') else ''
cfg.setdefault('before_domain', domain)
cfg.setdefault('after_domain', f'{domain}  ·  redesign preview' if domain else 'website preview')
cfg['before_url'] = lead.get('url', '')
if NO_SITE and not cfg.get('before_points'):
    raise SystemExit('No-website lead: add "before_points" (2-4 factual lines) to video.json.')
cfg['after_url'] = 'file://' + P('site', 'index.html')
build = P('build'); os.makedirs(build, exist_ok=True)
shots = P('shots'); os.makedirs(shots, exist_ok=True)
qa = json.load(open(P('build', 'qa.json'))) if os.path.exists(P('build', 'qa.json')) else None
if '--force' not in sys.argv and (qa is None or qa['blocking']):
    raise SystemExit('QA has not passed (run node tools/qa.js first). Use --force to override.')
if '--force' not in sys.argv and not lead.get('site_approved'):
    raise SystemExit('The user has not approved the website yet. Share the preview link, wait for their OK, then run: python3 -I tools/lead.py set <slug> site_approved yes')
accent = tuple(int(content.get('brand', {}).get('accent', '#C4262E').lstrip('#')[i:i + 2], 16) for i in (0, 2, 4))
MARK_PNG = P('build', 'mark.png')
ON_DARK = tuple(int(accent[i] + (255 - accent[i]) * 0.45) for i in range(3))


def font(name, size):
    return ImageFont.truetype(FONT + name, size)


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.stderr.write(r.stderr[-3000:])
        raise SystemExit(f'failed: {cmd[0]}')


# ---------- capture ----------
if not skip_capture:
    for side in (('after',) if NO_SITE else ('before', 'after')):
        run(['node', os.path.join(TOOLS, 'capture.js'), cfg[f'{side}_url'], os.path.join(shots, side)])


# ---------- drawing helpers (2x supersampled) ----------
S = 2


def canvas():
    im = Image.new('RGBA', (W * S, H * S), BG + (255,))
    return im, ImageDraw.Draw(im)


def finish(im, path):
    im.resize((W, H), Image.LANCZOS).save(path)


def pill(d, x, y, text, fill, fg=(255, 255, 255), size=22):
    f = font('Inter-Bold.otf', size * S)
    tw = d.textlength(text, font=f)
    padx, h = 18 * S, 44 * S
    d.rounded_rectangle([x, y, x + tw + 2 * padx, y + h], radius=h // 2, fill=fill)
    d.text((x + padx, y + h / 2), text, font=f, fill=fg, anchor='lm')
    return x + tw + 2 * padx


def mark(d, x, y, scale, top=(255, 255, 255), base=(107, 110, 117)):
    # Simplified RCF building mark (34x38 units).
    pts = [(7, 7), (17, 1), (17, 37), (7, 37)]
    d.polygon([(x + px * scale, y + py * scale) for px, py in pts], fill=top)
    d.rectangle([x + 15 * scale, y + 10 * scale, x + 25 * scale, y + 37 * scale], fill=accent)
    d.rectangle([x + 1 * scale, y + 24 * scale, x + 13 * scale, y + 37 * scale], fill=base)


# ---------- title cards ----------
def intro_card(path):
    im, d = canvas()
    cx = W * S // 2
    logo = content.get('brand', {}).get('logo_img')
    logo_path = P('site', 'assets', logo) if logo else ''
    if logo_path and os.path.exists(logo_path):
        # Their exact logo, unaltered, on a white card so dark artwork stays visible.
        m = Image.open(logo_path).convert('RGBA')
        m.thumbnail((440 * S, 130 * S))
        pad = 26 * S
        x0, y0 = cx - m.width // 2 - pad, 370 * S - m.height - 2 * pad
        d.rounded_rectangle([x0, y0, x0 + m.width + 2 * pad, y0 + m.height + 2 * pad], radius=18 * S, fill=(255, 255, 255))
        im.alpha_composite(m, (x0 + pad, y0 + pad))
    elif os.path.exists(MARK_PNG):
        m = Image.open(MARK_PNG).convert('RGBA')
        m.thumbnail((360 * S, 130 * S))
        im.alpha_composite(m, (cx - m.width // 2, 360 * S - m.height))
    d.text((cx, 430 * S), cfg['intro_eyebrow'].upper(), font=font('Inter-SemiBold.otf', 26 * S), fill=ON_DARK, anchor='mm')
    d.text((cx, 530 * S), cfg['intro_title'], font=font('InterDisplay-ExtraBold.otf', 104 * S), fill=(255, 255, 255), anchor='mm')
    d.text((cx, 640 * S), cfg['intro_sub'], font=font('Inter-Medium.otf', 40 * S), fill=(185, 188, 194), anchor='mm')
    x = cx - 150 * S
    x2 = pill(d, x, 730 * S, 'BEFORE', (58, 61, 68))
    d.text((x2 + 22 * S, 752 * S), '→', font=font('Inter-Bold.otf', 34 * S), fill=(185, 188, 194), anchor='lm')
    pill(d, x2 + 72 * S, 730 * S, 'AFTER', accent)
    finish(im, path)


def outro_card(path):
    im, d = canvas()
    cx = W * S // 2
    d.text((cx, 250 * S), cfg['outro_eyebrow'].upper(), font=font('Inter-SemiBold.otf', 26 * S), fill=ON_DARK, anchor='mm')
    d.text((cx, 350 * S), cfg['outro_title'], font=font('InterDisplay-ExtraBold.otf', 80 * S), fill=(255, 255, 255), anchor='mm')
    pts = cfg['outro_points']
    colw, gap = 480 * S, 40 * S
    total = len(pts) * colw + (len(pts) - 1) * gap
    x0 = cx - total // 2
    for i, p in enumerate(pts):
        x = x0 + i * (colw + gap)
        d.rounded_rectangle([x, 470 * S, x + colw, 640 * S], radius=18 * S, fill=(30, 32, 36))
        d.rectangle([x + 32 * S, 505 * S, x + 72 * S, 509 * S], fill=accent)
        f = font('Inter-SemiBold.otf', 30 * S)
        words, lines, cur = p.split(), [], ''
        for wd in words:
            t = (cur + ' ' + wd).strip()
            if d.textlength(t, font=f) > colw - 64 * S:
                lines.append(cur); cur = wd
            else:
                cur = t
        lines.append(cur)
        for j, ln in enumerate(lines[:3]):
            d.text((x + 32 * S, 535 * S + j * 40 * S), ln, font=f, fill=(255, 255, 255))
    d.text((cx, 770 * S), cfg['outro_footer'], font=font('Inter-Medium.otf', 34 * S), fill=(185, 188, 194), anchor='mm')
    d.text((cx, 1020 * S), cfg['music_credit'], font=font('Inter-Regular.otf', 20 * S), fill=(120, 123, 130), anchor='mm')
    finish(im, path)


# ---------- browser-window overlay for desktop scrolls ----------
WIN = dict(x=160, y=150, w=1600, h=900, bar=44)


def desktop_overlay(path, side):
    im, d = canvas()
    x, y, w, h, bar = (WIN[k] * S for k in ('x', 'y', 'w', 'h', 'bar'))
    r = 18 * S
    # window chrome
    d.rounded_rectangle([x, y - bar, x + w, y + h], radius=r, fill=(236, 236, 234, 255))
    for i, c in enumerate([(255, 95, 87), (254, 188, 46), (40, 200, 64)]):
        cxp = x + 26 * S + i * 22 * S
        d.ellipse([cxp - 7 * S, y - bar / 2 - 7 * S, cxp + 7 * S, y - bar / 2 + 7 * S], fill=c)
    uw = 620 * S
    d.rounded_rectangle([x + w / 2 - uw / 2, y - bar + 9 * S, x + w / 2 + uw / 2, y - 9 * S], radius=8 * S, fill=(255, 255, 255))
    d.text((x + w / 2, y - bar / 2), cfg[f'{side}_domain'], font=font('Inter-Medium.otf', 17 * S), fill=(90, 93, 100), anchor='mm')
    # transparent page hole with rounded bottom corners
    hole = Image.new('L', im.size, 0)
    hd = ImageDraw.Draw(hole)
    hd.rounded_rectangle([x, y, x + w, y + h], radius=r, fill=255)
    hd.rectangle([x, y, x + w, y + r], fill=255)
    alpha = im.getchannel('A').point(lambda v: v)
    alpha.paste(0, mask=hole)
    im.putalpha(alpha)
    # label
    label = 'BEFORE' if side == 'before' else 'AFTER'
    x2 = pill(d, x, 40 * S, label, (58, 61, 68) if side == 'before' else accent)
    d.text((x2 + 20 * S, 62 * S), cfg[f'{side}_caption'], font=font('Inter-SemiBold.otf', 28 * S), fill=(255, 255, 255), anchor='lm')
    finish(im, path)


PH = dict(w=370, h=800, y=190, bezel=14, cx=(660, 1260))


def before_card(path):
    """No-website 'before': title, factual points, optional listing screenshot."""
    im, d = canvas()
    shot = cfg.get('before_image')
    has_img = bool(shot) and os.path.exists(P(shot))
    x0 = 160 * S
    textw = (760 if has_img else 1300) * S
    pill(d, x0, 210 * S, 'BEFORE', (58, 61, 68))
    d.text((x0, 300 * S), cfg['before_title'], font=font('InterDisplay-ExtraBold.otf', 84 * S), fill=(255, 255, 255), anchor='lt')
    y = 440 * S
    f = font('Inter-Medium.otf', 36 * S)
    for pt in cfg['before_points'][:4]:
        d.rounded_rectangle([x0, y + 14 * S, x0 + 14 * S, y + 28 * S], radius=3 * S, fill=(120, 123, 130))
        words, line, lines = pt.split(), '', []
        for wd in words:
            t = (line + ' ' + wd).strip()
            if d.textlength(t, font=f) > textw - 40 * S:
                lines.append(line); line = wd
            else:
                line = t
        lines.append(line)
        for ln in lines:
            d.text((x0 + 36 * S, y), ln, font=f, fill=(205, 207, 212))
            y += 50 * S
        y += 26 * S
    if has_img:
        sh = Image.open(P(shot)).convert('RGBA')
        bw, bh = 760 * S, 700 * S
        sh.thumbnail((bw, bh))
        bx, by = (1000 + 380) * S - sh.width // 2, 540 * S - sh.height // 2
        d.rounded_rectangle([bx - 12 * S, by - 12 * S, bx + sh.width + 12 * S, by + sh.height + 12 * S], radius=18 * S, fill=(44, 46, 51))
        im.alpha_composite(sh, (bx, by))
        d.text((bx + sh.width // 2, by + sh.height + 44 * S), cfg.get('before_image_caption', 'How customers find them today'),
               font=font('Inter-Medium.otf', 24 * S), fill=(150, 153, 160), anchor='mm')
    finish(im, path)


def mobile_overlay(path):
    im, d = canvas()
    hole = Image.new('L', im.size, 0)
    hd = ImageDraw.Draw(hole)
    w, h, y, b = (PH[k] * S for k in ('w', 'h', 'y', 'bezel'))
    d.text((W * S // 2, 70 * S), 'On mobile' if not NO_SITE else 'Built for phones', font=font('InterDisplay-ExtraBold.otf', 52 * S), fill=(255, 255, 255), anchor='mm')
    for side, cx in zip(SIDES, CXS):
        x = cx * S - w // 2
        d.rounded_rectangle([x - b, y - b, x + w + b, y + h + b], radius=54 * S, fill=(44, 46, 51, 255))
        hd.rounded_rectangle([x, y, x + w, y + h], radius=42 * S, fill=255)
        label = 'BEFORE' if side == 'before' else 'AFTER'
        f = font('Inter-Bold.otf', 22 * S)
        tw = d.textlength(label, font=f) + 36 * S
        pill(d, cx * S - tw / 2, 120 * S, label, (58, 61, 68) if side == 'before' else accent)
    alpha = im.getchannel('A')
    alpha.paste(0, mask=hole)
    im.putalpha(alpha)
    finish(im, path)


# ---------- segment renderers ----------
def ease(dur, hold_a=1.2, hold_b=1.4):
    m = dur - hold_a - hold_b
    return f"if(lt(t,{hold_a}),0,if(gt(t,{dur - hold_b}),1,0.5-0.5*cos(PI*(t-{hold_a})/{m})))"


def encode_args(out):
    return ['-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-r', str(FPS), out]


def still_segment(png, dur, out):
    run(['ffmpeg', '-y', '-loglevel', 'error', '-loop', '1', '-framerate', str(FPS), '-t', str(dur), '-i', png,
         '-vf', f'format=yuv420p'] + encode_args(out))


def desktop_segment(side, out, px_per_s=470):
    shot = os.path.join(shots, f'{side}-desktop.png')
    ih = Image.open(shot).height
    view_h = 810
    dur = round(min(max((ih - view_h) / px_per_s, 6), 22) + 2.6, 2)
    ov = os.path.join(build, f'ov-{side}.png'); desktop_overlay(ov, side)
    # Pre-slice a horizontal strip is unnecessary; crop moves through the tall still.
    fg = (f"[1:v]crop=1440:{view_h}:0:'(ih-{view_h})*({ease(dur)})',scale={WIN['w']}:{WIN['h']}:flags=lanczos[page];"
          f"color=c=0x111214:s={W}x{H}:r={FPS}:d={dur}[bg];"
          f"[bg][page]overlay={WIN['x']}:{WIN['y']}[a];[a][2:v]overlay=0:0,format=yuv420p[v]")
    script = os.path.join(build, f'fg-{side}.txt'); open(script, 'w').write(fg)
    run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'lavfi', '-i', f'nullsrc=s=16x16:d={dur}',
         '-loop', '1', '-framerate', str(FPS), '-t', str(dur), '-i', shot,
         '-loop', '1', '-framerate', str(FPS), '-t', str(dur), '-i', ov,
         '-filter_complex_script', script, '-map', '[v]', '-t', str(dur)] + encode_args(out))
    return dur


SIDES = ('after',) if NO_SITE else ('before', 'after')
CXS = (960,) if NO_SITE else PH['cx']


def mobile_segment(out, dur=11, max_css=4800):
    ov = os.path.join(build, 'ov-mobile.png'); mobile_overlay(ov)
    parts, inputs = [], []
    for i, side in enumerate(SIDES):
        shot = os.path.join(shots, f'{side}-mobile.png')
        im = Image.open(shot)
        scale = im.width / 390
        lim = min(im.height, int(max_css * scale))
        trimmed = os.path.join(build, f'm-{side}.png')
        im.crop((0, 0, im.width, lim)).save(trimmed)
        vh = int(844 * scale)
        inputs += ['-loop', '1', '-framerate', str(FPS), '-t', str(dur), '-i', trimmed]
        parts.append(f"[{i + 1}:v]crop={im.width}:{vh}:0:'(ih-{vh})*({ease(dur, 1.0, 1.2)})',scale={PH['w']}:{PH['h']}:flags=lanczos[p{i}]")
    chain, last = '', '[bg]'
    for i, cx in enumerate(CXS):
        chain += f"{last}[p{i}]overlay={cx - PH['w'] // 2}:{PH['y']}[o{i}];"
        last = f'[o{i}]'
    ov_idx = len(SIDES) + 1
    fg = ';'.join(parts) + (f";color=c=0x111214:s={W}x{H}:r={FPS}:d={dur}[bg];" + chain +
                            f"{last}[{ov_idx}:v]overlay=0:0,format=yuv420p[v]")
    script = os.path.join(build, 'fg-mobile.txt'); open(script, 'w').write(fg)
    run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'lavfi', '-i', f'nullsrc=s=16x16:d={dur}'] + inputs +
        ['-loop', '1', '-framerate', str(FPS), '-t', str(dur), '-i', ov,
         '-filter_complex_script', script, '-map', '[v]', '-t', str(dur)] + encode_args(out))
    return dur


# ---------- build ----------
intro_png, outro_png = os.path.join(build, 'intro.png'), os.path.join(build, 'outro.png')
intro_card(intro_png); outro_card(outro_png)
segs = []
segs.append((os.path.join(build, 's1-intro.mp4'), 4.0)); still_segment(intro_png, 4.0, segs[-1][0])
if NO_SITE:
    bpng = os.path.join(build, 'before-card.png'); before_card(bpng)
    segs.append((os.path.join(build, 's2-before.mp4'), 6.5)); still_segment(bpng, 6.5, segs[-1][0])
else:
    d = desktop_segment('before', os.path.join(build, 's2-before.mp4')); segs.append((os.path.join(build, 's2-before.mp4'), d))
d = desktop_segment('after', os.path.join(build, 's3-after.mp4')); segs.append((os.path.join(build, 's3-after.mp4'), d))
d = mobile_segment(os.path.join(build, 's4-mobile.mp4')); segs.append((os.path.join(build, 's4-mobile.mp4'), d))
segs.append((os.path.join(build, 's5-outro.mp4'), 6.0)); still_segment(outro_png, 6.0, segs[-1][0])

# Chain with crossfades: fade, wipe (before -> after), fade, fade.
trans = ['fade', 'wipeleft', 'fade', 'fade']
T = 0.7
inputs, chain, offset = [], '', 0.0
for p, _ in segs:
    inputs += ['-i', p]
label = '[0:v]'
for i in range(1, len(segs)):
    offset += segs[i - 1][1] - T
    out = f'[x{i}]'
    chain += f"{label}[{i}:v]xfade=transition={trans[i - 1]}:duration={T}:offset={offset:.3f}{out};"
    label = out
total = sum(dur for _, dur in segs) - T * (len(segs) - 1)
chain += f"{label}fade=t=in:st=0:d=0.8,fade=t=out:st={total - 1.0:.3f}:d=1.0[v];"
music_idx = len(segs)
chain += (f"[{music_idx}:a]atrim=0:{total:.3f},asetpts=PTS-STARTPTS,volume=0.85,"
          f"afade=t=in:st=0:d=1.2,afade=t=out:st={total - 3.0:.3f}:d=3.0[a]")
script = os.path.join(build, 'final.txt'); open(script, 'w').write(chain)
out = P('build', f"{lead['slug']}-before-after.mp4")
run(['ffmpeg', '-y', '-loglevel', 'error'] + inputs + ['-i', os.path.join(REPO, cfg['music']), '-filter_complex_script', script,
     '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p',
     '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-t', f'{total:.3f}', out])
print(f'done: {out} ({total:.1f}s)')
