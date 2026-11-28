"""Step 9a — Publish a lead's site to Cloudflare Pages as a private-ish preview.

usage: python3 -I tools/publish.py <lead_dir> [--deploy] [--project <name>]

Default: builds build/<slug>-preview.zip (noindex headers + robots.txt included) for the user to
drag into Cloudflare → Workers & Pages → Create → Pages → Upload assets. No token needed.
--deploy: also deploys automatically with wrangler (needs the token secret below; currently unreliable
through the session proxy, so manual upload is the default).

Needs:
  - studio.json at the repo root with {"cloudflare_account_id": "..."} (not secret)
  - the Cloudflare API token as a Network secret for api.cloudflare.com in the
    lead-pitch-studio environment (the proxy adds it; no token is stored in the repo)
Adds noindex headers + robots.txt so previews never show up in search results.
Prints the preview URL and saves it to lead.json as "preview_url".
"""
import json, os, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
lead_dir = os.path.abspath(sys.argv[1])
lead = json.load(open(os.path.join(lead_dir, 'lead.json')))
cfg = json.load(open(os.path.join(ROOT, 'studio.json')))
account = cfg.get('cloudflare_account_id')
if '--deploy' in sys.argv and not account:
    raise SystemExit('Set "cloudflare_account_id" in studio.json first.')
project = sys.argv[sys.argv.index('--project') + 1] if '--project' in sys.argv else (lead['slug'] + cfg.get('project_suffix', '-preview'))
project = project.lower()[:58].strip('-')

site = os.path.join(lead_dir, 'site')
out = os.path.join(lead_dir, 'build', 'publish')
if os.path.exists(out):
    shutil.rmtree(out)
shutil.copytree(site, out, ignore=shutil.ignore_patterns('*.dc.html', 'mark.svg'))
open(os.path.join(out, '_headers'), 'w').write('/*\n  X-Robots-Tag: noindex, nofollow\n')
open(os.path.join(out, 'robots.txt'), 'w').write('User-agent: *\nDisallow: /\n')
zip_base = os.path.join(lead_dir, 'build', f"{lead['slug']}-preview")
shutil.make_archive(zip_base, 'zip', out)
print('upload zip:', zip_base + '.zip')
print(f'suggested project name: {project}  ->  https://{project}.pages.dev')
if '--deploy' not in sys.argv:
    raise SystemExit(0)

env = dict(os.environ)
env['CLOUDFLARE_ACCOUNT_ID'] = account
env.setdefault('CLOUDFLARE_API_TOKEN', 'injected-by-proxy')  # the proxy replaces this with the saved secret
env['WRANGLER_SEND_METRICS'] = 'false'
W = ['npx', '--yes', 'wrangler@3.114.0']

# Create the project once (ignore "already exists").
r = subprocess.run(W + ['pages', 'project', 'create', project, '--production-branch', 'main'], env=env, capture_output=True, text=True)
if r.returncode and 'already exists' not in (r.stdout + r.stderr):
    sys.stderr.write(r.stdout[-1500:] + r.stderr[-1500:])
    raise SystemExit('Could not create the Pages project (check the token has Cloudflare Pages: Edit).')

r = subprocess.run(W + ['pages', 'deploy', out, '--project-name', project, '--branch', 'main', '--commit-dirty=true'],
                   env=env, capture_output=True, text=True)
sys.stdout.write(r.stdout[-1200:])
if r.returncode:
    sys.stderr.write(r.stderr[-2000:])
    raise SystemExit('Deploy failed.')
url = f'https://{project}.pages.dev'
lead['preview_url'] = url
json.dump(lead, open(os.path.join(lead_dir, 'lead.json'), 'w'), indent=2)
print('\npreview:', url)
