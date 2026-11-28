// Step 8 — Full-page screenshots for the before/after video.
// usage: node tools/capture.js <url_or_file> <out_prefix>
// Writes <out_prefix>-desktop.png (1440 wide, ≤15000px) and <out_prefix>-mobile.png (390 @2x, ≤7000 css px).
const path = require('path');
const { chromium } = require('playwright');
const { routeSameHostViaCurl, walkPage } = require('./lib');

const MAX_CSS_HEIGHT = { desktop: 15000, mobile: 7000 };

async function shoot(browser, url, out, viewport, dpr, kind) {
  const mobile = kind === 'mobile';
  const ctx = await browser.newContext({ viewport, deviceScaleFactor: dpr, isMobile: mobile, hasTouch: mobile });
  await routeSameHostViaCurl(ctx, url);
  const page = await ctx.newPage();
  await page.goto(url, { waitUntil: 'networkidle', timeout: 120000 }).catch(() => {});
  await page.waitForTimeout(1200);
  await walkPage(page, viewport.height);
  await page.addStyleTag({ content: '[class*="cookie" i],[id*="cookie" i]{display:none!important} html{scroll-behavior:auto!important}' });
  await page.evaluate(() => document.documentElement.classList.add('still'));  // freeze our motion layer for stills
  const full = await page.evaluate(() => ({ w: document.documentElement.clientWidth, h: document.documentElement.scrollHeight }));
  const clipH = Math.min(full.h, MAX_CSS_HEIGHT[kind]);
  await page.screenshot({ path: out, fullPage: true, clip: { x: 0, y: 0, width: full.w, height: clipH } });
  console.log(`${kind}: page ${full.w}x${full.h}, captured ${clipH}`);
  await ctx.close();
}

(async () => {
  let [url, prefix] = process.argv.slice(2);
  if (!/^(https?|file):/.test(url)) url = 'file://' + path.resolve(url);
  const browser = await chromium.launch();
  await shoot(browser, url, `${prefix}-desktop.png`, { width: 1440, height: 810 }, 1, 'desktop');
  await shoot(browser, url, `${prefix}-mobile.png`, { width: 390, height: 844 }, 2, 'mobile');
  await browser.close();
})();
