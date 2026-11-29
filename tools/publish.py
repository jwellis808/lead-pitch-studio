"""Step 9a — Publish a lead's preview.

usage: python3 -I tools/publish.py <lead_dir> [--path <short-name>]

Copies <lead_dir>/site/ (and the before/after video, if rendered) to previews/<path>/ (path defaults to the lead slug), adds a <base> tag,
noindex meta and saves the preview URL to lead.json. GitHub Pages publishes previews/ on every
push to main (.github/workflows/pages.yml), so after you commit + push, the link is live at
<preview_base>/<path>/ within about a minute. (preview_base is in studio.json.)
"""
import json, os, re, shutil, sys
from urllib.parse import urlparse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
lead_dir = os.path.abspath(sys.argv[1])
lead = json.load(open(os.path.join(lead_dir, 'lead.json')))
cfg = json.load(open(os.path.join(ROOT, 'studio.json')))
path = sys.argv[sys.argv.index('--path') + 1] if '--path' in sys.argv else lead.get('preview_path') or lead['slug']
path = re.sub(r'[^a-z0-9-]+', '-', path.lower()).strip('-')

base_path = urlparse(cfg['preview_base']).path.rstrip('/') + '/'
dst = os.path.join(ROOT, 'previews', path)
if os.path.exists(dst):
    shutil.rmtree(dst)
shutil.copytree(os.path.join(lead_dir, 'site'), dst, ignore=shutil.ignore_patterns('*.dc.html', 'mark.svg'))
idx = os.path.join(dst, 'index.html')
html = open(idx, encoding='utf-8').read()
if '<base ' not in html:
    html = html.replace('<meta charset="utf-8">', f'<meta charset="utf-8">\n<base href="{base_path}{path}/">\n<meta name="robots" content="noindex, nofollow">', 1)
open(idx, 'w', encoding='utf-8').write(html)

url = f"{cfg['preview_base'].rstrip('/')}/{path}/"
lead['preview_path'] = path
lead['preview_url'] = url
video = os.path.join(lead_dir, 'build', f"{lead['slug']}-before-after.mp4")
if os.path.exists(video):
    shutil.copy(video, os.path.join(dst, 'before-after.mp4'))
    lead['video_url'] = url + 'before-after.mp4'
    print('video:', lead['video_url'])
json.dump(lead, open(os.path.join(lead_dir, 'lead.json'), 'w'), indent=2)
print('copied to previews/' + path)
print('after commit + push, live at:', url)
