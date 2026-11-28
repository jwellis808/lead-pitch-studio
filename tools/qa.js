// Step 7 — QA the built site (mobile-first). Must pass before the video step.
// usage: node tools/qa.js <lead_dir>
// Writes <lead_dir>/build/qa.json, build/qa-sheet.png, build/mark.png (if site/assets/mark.svg).
// Exit 1 on blocking problems.
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const lead = path.resolve(process.argv[2]);
const site = path.join(lead, 'site', 'index.html');
const build = path.join(lead, 'build');
fs.mkdirSync(build, { recursive: true });
const content = JSON.parse(fs.readFileSync(path.join(lead, 'content.json'), 'utf8'));
const url = 'file://' + site;

const blocking = [], warnings = [];

async function audit(browser, width, height, label, mobile) {
  const ctx = await browser.newContext({ viewport: { width, height }, deviceScaleFactor: 1, isMobile: mobile, hasTouch: mobile });
  const page = await ctx.newPage();
  const errors = [];
  page.on('pageerror', (e) => errors.push(e.message));
  await page.goto(url, { waitUntil: 'networkidle', timeout: 60000 });
  await page.waitForTimeout(800);
  await page.evaluate(() => document.documentElement.classList.add('still'));
  const r = await page.evaluate(({ mobile }) => {
    const W = document.documentElement.clientWidth;
    const inScroller = (el) => { for (let p = el.parentElement; p; p = p.parentElement) { const o = getComputedStyle(p).overflowX; if (o === 'auto' || o === 'scroll' || o === 'hidden') return true; } return false; };
    const desc = (el) => `${el.tagName.toLowerCase()} "${(el.innerText || el.alt || '').trim().slice(0, 40)}"`;
    const visible = (el) => { const b = el.getBoundingClientRect(); const s = getComputedStyle(el); return b.width > 0 && b.height > 0 && s.visibility !== 'hidden' && s.display !== 'none'; };
    const out = { overflow: [], broken: [], smallTargets: [], smallText: [], clipped: [], orphans: [] };
    out.pageWidth = document.documentElement.scrollWidth;
    document.querySelectorAll('#dc-root *').forEach((el) => {
      const b = el.getBoundingClientRect();
      if (b.width && b.right > W + 1 && !inScroller(el)) out.overflow.push(desc(el));
    });
    document.querySelectorAll('img').forEach((im) => { if (im.complete && im.naturalWidth === 0) out.broken.push(im.getAttribute('src')); });
    if (mobile) {
      document.querySelectorAll('a, button, select, input').forEach((el) => {
        if (!visible(el)) return;
        const b = el.getBoundingClientRect();
        const inline = el.tagName === 'A' && getComputedStyle(el).display === 'inline' && el.closest('p');
        if (!inline && b.height < 40 && !inScroller(el)) out.smallTargets.push(`${desc(el)} ${Math.round(b.width)}x${Math.round(b.height)}`);
      });
      const walker = document.createTreeWalker(document.getElementById('dc-root'), NodeFilter.SHOW_TEXT);
      const seen = new Set();
      while (walker.nextNode()) {
        const el = walker.currentNode.parentElement;
        if (!el || seen.has(el) || !walker.currentNode.nodeValue.trim() || !visible(el)) continue;
        seen.add(el);
        const fs = parseFloat(getComputedStyle(el).fontSize);
        if (fs < 11) out.smallText.push(`${desc(el)} ${fs}px`);
      }
      const h1 = document.querySelector('h1');
      const cta = document.querySelector('#top a[href="#quote"]');
      out.h1Bottom = h1 ? Math.round(h1.getBoundingClientRect().bottom) : null;
      out.ctaBottom = cta ? Math.round(cta.getBoundingClientRect().bottom + window.scrollY) : null;
    }
    // Header items must not collide (logo vs. CTA at phone widths).
    const hdr = document.querySelector('header > div');
    if (hdr) {
      const kids = [...hdr.children].filter(visible).map((k) => [k, k.getBoundingClientRect()]);
      for (let i = 0; i < kids.length; i++) for (let j = i + 1; j < kids.length; j++) {
        const a = kids[i][1], b = kids[j][1];
        if (a.left < b.right - 1 && b.left < a.right - 1 && a.top < b.bottom - 1 && b.top < a.bottom - 1) out.overlap = (out.overlap || []).concat(desc(kids[i][0]) + ' / ' + desc(kids[j][0]));
      }
      hdr.querySelectorAll('*').forEach((el) => { if (visible(el) && el.scrollWidth > el.clientWidth + 1 && getComputedStyle(el).textOverflow === 'ellipsis') out.overlap = (out.overlap || []).concat('wordmark truncated: ' + desc(el)); });
    }
    document.querySelectorAll('h1, h2, h3, button, a').forEach((el) => { if (visible(el) && el.scrollWidth > el.clientWidth + 2 && getComputedStyle(el).overflow !== 'visible') out.clipped.push(desc(el)); });
    document.querySelectorAll('.cards, .strip').forEach((g) => {
      const kids = [...g.children].filter(visible);
      if (kids.length < 3 || getComputedStyle(g).overflowX === 'auto') return;
      const rows = {};
      kids.forEach((k) => { const t = Math.round(k.getBoundingClientRect().top); rows[t] = (rows[t] || 0) + 1; });
      const counts = Object.keys(rows).sort((a, b) => a - b).map((k) => rows[k]);
      if (counts.length > 1 && counts[counts.length - 1] === 1 && counts[0] > 2) out.orphans.push(`${g.className} rows ${counts.join('+')}`);
    });
    out.text = document.body.innerText;
    return out;
  }, { mobile });
  r.errors = errors;
  r.label = label;
  if (r.pageWidth > width + 1) blocking.push(`${label}: page is ${r.pageWidth}px wide (viewport ${width}) — horizontal scroll. Offenders: ${r.overflow.slice(0, 5).join('; ')}`);
  if (r.broken.length) blocking.push(`${label}: broken images: ${[...new Set(r.broken)].join(', ')}`);
  if (r.errors.length) blocking.push(`${label}: script errors: ${r.errors.join(' | ')}`);
  if (r.overlap && r.overlap.length) blocking.push(`${label}: header items collide/truncate: ${r.overlap.join('; ')}`);
  if (r.clipped.length) warnings.push(`${label}: clipped text: ${r.clipped.slice(0, 5).join('; ')}`);
  if (r.orphans.length) warnings.push(`${label}: lone item on last grid row: ${r.orphans.join('; ')}`);
  if (mobile) {
    if (r.smallTargets.length) warnings.push(`${label}: ${r.smallTargets.length} tap targets under 40px tall: ${r.smallTargets.slice(0, 6).join('; ')}`);
    if (r.smallText.length) warnings.push(`${label}: ${r.smallText.length} text items under 12px: ${r.smallText.slice(0, 4).join('; ')}`);
    if (r.ctaBottom && r.ctaBottom > height * 1.15) warnings.push(`${label}: main CTA sits ${r.ctaBottom}px down — below the first phone screen`);
  }
  await ctx.close();
  return r;
}

(async () => {
  const browser = await chromium.launch();
  const desk = await audit(browser, 1440, 900, 'desktop 1440', false);
  const tab = await audit(browser, 820, 1180, 'tablet 820', true);
  const m390 = await audit(browser, 390, 844, 'phone 390', true);
  const m360 = await audit(browser, 360, 780, 'phone 360', true);

  // Content checks.
  const text = desk.text;
  const scan = text + '\n' + JSON.stringify(content);
  const placeholders = [...new Set((scan.match(/\[[^\]\n"]{2,80}\]/g) || []))].filter((p) => !/^\[\s*\{/.test(p));
  const confirms = placeholders.filter((p) => /confirm/i.test(p));
  const others = placeholders.filter((p) => !/confirm/i.test(p));
  if (others.length) blocking.push(`placeholders left in copy: ${others.join(' ')}`);
  const phone = (content.business || {}).phone || '';
  if (phone && !text.includes(phone)) blocking.push(`business phone "${phone}" not found on page`);
  const assetsDir = path.join(lead, 'site', 'assets');
  let total = 0;
  for (const f of fs.existsSync(assetsDir) ? fs.readdirSync(assetsDir) : []) {
    const s = fs.statSync(path.join(assetsDir, f)).size; total += s;
    if (s > 650 * 1024) warnings.push(`heavy image ${f}: ${Math.round(s / 1024)} KB (aim < 400 KB)`);
  }
  if (total > 8 * 1024 * 1024) warnings.push(`total images ${(total / 1048576).toFixed(1)} MB — slow on mobile data`);

  // Screenshot sheet: desktop (scaled) + phone first screens.
  const ctxD = await browser.newContext({ viewport: { width: 1440, height: 900 } });
  const pD = await ctxD.newPage(); await pD.goto(url, { waitUntil: 'networkidle' }); await pD.waitForTimeout(500); await pD.evaluate(() => document.documentElement.classList.add('still'));
  await pD.screenshot({ path: path.join(build, 'qa-desktop.png'), fullPage: true });
  const ctxM = await browser.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 1, isMobile: true, hasTouch: true });
  const pM = await ctxM.newPage(); await pM.goto(url, { waitUntil: 'networkidle' }); await pM.waitForTimeout(500); await pM.evaluate(() => document.documentElement.classList.add('still'));
  const mh = await pM.evaluate(() => document.documentElement.scrollHeight);
  await pM.screenshot({ path: path.join(build, 'qa-mobile.png'), fullPage: true, clip: { x: 0, y: 0, width: 390, height: Math.min(mh, 14000) } });
  // Mark → PNG for the video intro.
  const markSvg = path.join(build, 'mark-dark.svg');
  if (fs.existsSync(markSvg)) {
    const pS = await ctxD.newPage();
    await pS.setContent(`<html><body style="margin:0;background:transparent">${fs.readFileSync(markSvg, 'utf8').replace('<svg', '<svg id="m" height="360"')}</body></html>`);
    await pS.locator('#m').screenshot({ path: path.join(build, 'mark.png'), omitBackground: true });
  }
  await browser.close();

  const result = { blocking, warnings, confirm_items: confirms, mobile_page_height: mh, checked: [desk.label, tab.label, m390.label, m360.label] };
  fs.writeFileSync(path.join(build, 'qa.json'), JSON.stringify(result, null, 2));
  console.log(blocking.length ? `BLOCKING (${blocking.length}):\n - ` + blocking.join('\n - ') : 'BLOCKING: none');
  console.log(warnings.length ? `WARNINGS (${warnings.length}):\n - ` + warnings.join('\n - ') : 'WARNINGS: none');
  console.log(`[confirm] items: ${confirms.length}${confirms.length ? ' → ' + confirms.join(' ') : ''}`);
  console.log('screens: build/qa-desktop.png, build/qa-mobile.png  (run tools/sheet_qa.py for a combined view)');
  process.exit(blocking.length ? 1 : 0);
})();
