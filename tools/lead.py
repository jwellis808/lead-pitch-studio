"""Lead bookkeeping.

usage:
  python3 -I tools/lead.py new <url> [--name "Business Name"] [--industry slug]
  python3 -I tools/lead.py new --no-site --name "Business Name" [--city "Boise, ID"] [--phone "..."] [--source <listing-url>]...
  python3 -I tools/lead.py done <slug> <step>      # mark a step complete
  python3 -I tools/lead.py status [<slug>]          # one lead, or all leads
Steps: intake harvest playbook audit brand build qa video deliver
"""
import json, os, re, sys, datetime
from urllib.parse import urlparse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEADS = os.path.join(ROOT, 'leads')
STEPS = ['intake', 'harvest', 'playbook', 'audit', 'brand', 'build', 'qa', 'review', 'video', 'deliver']


def slug_for(url):
    host = urlparse(url if '://' in url else 'https://' + url).netloc.lower()
    host = re.sub(r'^www\.', '', host).split(':')[0]
    return re.sub(r'[^a-z0-9]+', '-', host.rsplit('.', 1)[0]).strip('-')


def load(slug):
    return json.load(open(os.path.join(LEADS, slug, 'lead.json')))


def save(lead):
    json.dump(lead, open(os.path.join(LEADS, lead['slug'], 'lead.json'), 'w'), indent=2)


def arg(flag):
    return sys.argv[sys.argv.index(flag) + 1] if flag in sys.argv else None


cmd = sys.argv[1] if len(sys.argv) > 1 else 'status'
if cmd == 'new' and '--no-site' in sys.argv:
    name = arg('--name')
    if not name:
        raise SystemExit('--no-site needs --name "Business Name"')
    slug = re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-')[:40]
    d = os.path.join(LEADS, slug)
    for sub in ('raw/img', 'site/assets', 'shots', 'build'):
        os.makedirs(os.path.join(d, sub), exist_ok=True)
    sources = [sys.argv[i + 1] for i, a in enumerate(sys.argv) if a == '--source']
    if os.path.exists(os.path.join(d, 'lead.json')):
        print(f'exists: leads/{slug}')
    else:
        save({'slug': slug, 'url': '', 'no_site': True, 'name': name, 'city': arg('--city') or '', 'phone': arg('--phone') or '',
              'sources': sources, 'industry': arg('--industry') or '', 'created': datetime.date.today().isoformat(),
              'canvas_url': '', 'steps': {'intake': True}})
        print(f'created: leads/{slug} (no website)')
    for s in sources:
        print('source host:', urlparse(s).netloc)
elif cmd == 'new':
    url = sys.argv[2]
    if '://' not in url:
        url = 'https://' + url
    slug = slug_for(url)
    d = os.path.join(LEADS, slug)
    for sub in ('raw', 'site/assets', 'shots', 'build'):
        os.makedirs(os.path.join(d, sub), exist_ok=True)
    if os.path.exists(os.path.join(d, 'lead.json')):
        print(f'exists: leads/{slug}')
    else:
        save({'slug': slug, 'url': url, 'name': arg('--name') or '', 'industry': arg('--industry') or '',
              'created': datetime.date.today().isoformat(), 'canvas_url': '', 'steps': {'intake': True}})
        print(f'created: leads/{slug}')
    print(f'host: {urlparse(url).netloc}')
elif cmd == 'done':
    lead = load(sys.argv[2])
    lead['steps'][sys.argv[3]] = True
    save(lead)
    print('ok')
elif cmd == 'set':
    lead = load(sys.argv[2])
    lead[sys.argv[3]] = sys.argv[4]
    save(lead)
    print('ok')
else:
    slugs = [sys.argv[2]] if len(sys.argv) > 2 else sorted(s for s in os.listdir(LEADS) if os.path.isdir(os.path.join(LEADS, s)))
    for s in slugs:
        try:
            lead = load(s)
        except FileNotFoundError:
            continue
        marks = ' '.join(('✓' if lead['steps'].get(st) else '·') + st for st in STEPS)
        nxt = next((st for st in STEPS if not lead['steps'].get(st)), 'complete')
        tag = ' (no site)' if lead.get('no_site') else ''
        print(f"{s:28} {(lead.get('name') or '') + tag:38} next: {nxt:9} {marks}")
