// Shared browser helpers for harvest.js, capture.js and qa.js.
const { execFile } = require('child_process');

// curl honours HTTPS_PROXY (Playwright's request client does not) and survives
// the proxy aborting large files that Chromium sometimes gives up on.
const cache = new Map();
function curl(url, timeout = 90) {
  if (cache.has(url)) return cache.get(url);
  const p = new Promise((resolve, reject) => {
    execFile('curl', ['-sSfL', '--compressed', '--retry', '4', '--retry-all-errors', '-m', String(timeout), '-A', 'Mozilla/5.0', url],
      { encoding: 'buffer', maxBuffer: 128 * 1024 * 1024 }, (err, out) => (err ? reject(err) : resolve(out)));
  });
  cache.set(url, p);
  return p;
}

// Serve a site's own CSS/JS/fonts through curl so pages render completely.
async function routeSameHostViaCurl(ctx, pageUrl) {
  if (!/^https?:/.test(pageUrl)) return;
  const host = new URL(pageUrl).host.replace(/^www\./, '');
  await ctx.route('**/*', async (route) => {
    const req = route.request();
    const type = req.resourceType();
    let h;
    try { h = new URL(req.url()).host.replace(/^www\./, ''); } catch (e) { return route.continue(); }
    if (h !== host || !['stylesheet', 'script', 'font'].includes(type)) return route.continue();
    try {
      const body = await curl(req.url());
      const ct = { stylesheet: 'text/css', script: 'application/javascript', font: 'font/woff2' }[type];
      return route.fulfill({ status: 200, body, headers: { 'content-type': ct, 'access-control-allow-origin': '*' } });
    } catch (e) {
      return route.continue();
    }
  });
}

// Hosts the network policy refused (tunnel failures), grouped with resource types.
function trackBlocked(page, blocked) {
  page.on('requestfailed', (r) => {
    const err = (r.failure() && r.failure().errorText) || '';
    if (!/TUNNEL|ERR_PROXY|ERR_NAME_NOT_RESOLVED/.test(err)) return;
    let host; try { host = new URL(r.url()).host; } catch (e) { return; }
    const e = blocked.get(host) || new Set();
    e.add(r.resourceType());
    blocked.set(host, e);
  });
}

async function walkPage(page, viewportH) {
  const h = await page.evaluate(() => document.documentElement.scrollHeight);
  for (let y = 0; y < h; y += Math.round(viewportH * 0.6)) {
    await page.evaluate((y) => window.scrollTo(0, y), y);
    await page.waitForTimeout(180);
  }
  await page.waitForTimeout(1000);
  await page.evaluate(() => window.scrollTo(0, 0));
  await page.waitForTimeout(600);
}

module.exports = { curl, routeSameHostViaCurl, trackBlocked, walkPage };
