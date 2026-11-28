// Step 2 — Harvest a lead's current website.
// usage: node tools/harvest.js <lead_dir>
// Reads <lead_dir>/lead.json (url). For no-website leads, harvests each lead.sources URL
// (Google Business / Facebook / Yelp / BBB / directory pages) as a single page instead. Writes:
//   raw/pages/<n>-<slug>.txt   visible text of each page
//   raw/img/NNN.<ext>          every image found (svg also rendered to NNN.svg.png)
//   raw/harvest.json           pages, images (with page/alt/size), links, phones, emails, socials, blocked hosts
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');
const { curl, routeSameHostViaCurl, trackBlocked, walkPage } = require('./lib');

const KEYWORDS = /about|review|testimonial|service|team|contact|industr|faq|who-we|our-story|clients|portfolio|work|gallery|why/i;
const MAX_PAGES = 10;

(async () => {
  const leadDir = path.resolve(process.argv[2]);
  const lead = JSON.parse(fs.readFileSync(path.join(leadDir, 'lead.json'), 'utf8'));
  const raw = path.join(leadDir, 'raw');
  fs.mkdirSync(path.join(raw, 'pages'), { recursive: true });
  fs.mkdirSync(path.join(raw, 'img'), { recursive: true });

  const noSite = !!lead.no_site || !lead.url;
  const starts = noSite ? (lead.sources || []) : [lead.url];
  if (!starts.length) {
    fs.writeFileSync(path.join(raw, 'harvest.json'), JSON.stringify({ url: '', pages: [], phones: [], emails: [], socials: [], images: [], blocked_hosts: [] }, null, 2));
    console.log('No website and no source URLs: nothing to crawl. Add uploads to raw/img as u001.jpg … and write facts.md from what the user provides.');
    return;
  }
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 }, userAgent: 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36' });
  if (!noSite) await routeSameHostViaCurl(ctx, lead.url);
  const page = await ctx.newPage();
  const blocked = new Map();
  trackBlocked(page, blocked);

  const baseHost = noSite ? '' : new URL(lead.url).host.replace(/^www\./, '');
  const queue = [...starts];
  const seen = new Set();
  const pages = [];
  const images = new Map();
  const phones = new Set(), emails = new Set(), socials = new Set(), allLinks = new Set();

  while (queue.length && pages.length < (noSite ? starts.length : MAX_PAGES)) {
    const url = queue.shift().split('#')[0];
    if (seen.has(url)) continue;
    seen.add(url);
    try {
      await page.goto(url, { waitUntil: 'networkidle', timeout: 90000 });
    } catch (e) {
      console.log('warn: slow/failed load', url);
    }
    await walkPage(page, 900);
    const data = await page.evaluate(() => {
      const abs = (u) => { try { return new URL(u, location.href).href; } catch (e) { return null; } };
      const imgs = [];
      document.querySelectorAll('img').forEach((im) => {
        let best = im.currentSrc || im.src;
        if (im.srcset) {
          const c = im.srcset.split(',').map((s) => s.trim().split(/\s+/)).filter((p) => p[0]);
          c.sort((a, b) => parseFloat(b[1] || '0') - parseFloat(a[1] || '0'));
          if (c[0]) best = c[0][0];
        }
        imgs.push({ url: abs(best), alt: im.alt || '', w: im.naturalWidth, h: im.naturalHeight, kind: 'img' });
      });
      document.querySelectorAll('*').forEach((el) => {
        const bg = getComputedStyle(el).backgroundImage;
        if (bg && bg.startsWith('url(')) {
          const m = bg.match(/url\(["']?([^"')]+)["']?\)/);
          if (m && !m[1].startsWith('data:')) imgs.push({ url: abs(m[1]), alt: el.getAttribute('aria-label') || '', w: el.clientWidth, h: el.clientHeight, kind: 'background' });
        }
      });
      document.querySelectorAll('meta[property="og:image"],link[rel*="icon"]').forEach((m) => {
        const u = m.content || m.href; if (u) imgs.push({ url: abs(u), alt: m.getAttribute('property') || m.rel, w: 0, h: 0, kind: 'meta' });
      });
      const links = [...document.querySelectorAll('a[href]')].map((a) => ({ href: abs(a.getAttribute('href')), text: (a.innerText || '').trim().slice(0, 80) }));
      return {
        title: document.title,
        description: (document.querySelector('meta[name="description"]') || {}).content || '',
        text: document.body.innerText,
        headings: [...document.querySelectorAll('h1,h2,h3')].map((h) => h.tagName + ': ' + h.innerText.trim()).filter((t) => t.length > 4).slice(0, 80),
        imgs, links,
      };
    });
    const n = pages.length;
    const slug = (new URL(page.url()).pathname.replace(/\/+$/, '').split('/').pop() || 'home').replace(/[^a-z0-9-]/gi, '-').slice(0, 40);
    const file = `${String(n).padStart(2, '0')}-${slug}.txt`;
    fs.writeFileSync(path.join(raw, 'pages', file),
      `URL: ${page.url()}\nTITLE: ${data.title}\nMETA: ${data.description}\n\nHEADINGS:\n${data.headings.join('\n')}\n\nTEXT:\n${data.text}\n`);
    pages.push({ url: page.url(), file, title: data.title });
    for (const im of data.imgs) {
      if (!im.url || im.url.startsWith('data:')) continue;
      const e = images.get(im.url) || { url: im.url, alts: new Set(), pages: new Set(), w: 0, h: 0, kinds: new Set() };
      if (im.alt) e.alts.add(im.alt);
      e.pages.add(file); e.kinds.add(im.kind);
      e.w = Math.max(e.w, im.w || 0); e.h = Math.max(e.h, im.h || 0);
      images.set(im.url, e);
    }
    for (const l of data.links) {
      if (!l.href) continue;
      allLinks.add(l.href);
      if (l.href.startsWith('tel:')) phones.add(decodeURIComponent(l.href.slice(4)));
      else if (l.href.startsWith('mailto:')) emails.add(decodeURIComponent(l.href.slice(7).split('?')[0]));
      else if (/facebook|instagram|linkedin|twitter|x\.com|youtube|tiktok|yelp|google\.com\/maps|maps\.app|g\.page/i.test(l.href)) socials.add(l.href);
      else {
        let u; try { u = new URL(l.href); } catch (e) { continue; }
        if (!noSite && u.host.replace(/^www\./, '') === baseHost && KEYWORDS.test(u.pathname) && !seen.has(u.href.split('#')[0]) && !/\.(pdf|jpg|png|zip)$/i.test(u.pathname)) queue.push(u.href);
      }
    }
    console.log(`page ${n}: ${page.url()} (${data.imgs.length} images)`);
  }

  // Download images.
  const list = [...images.values()];
  let i = 0;
  const imgOut = [];
  for (const e of list) {
    const ext = (e.url.split('?')[0].match(/\.(png|jpe?g|webp|gif|svg|avif)$/i) || [, 'img'])[1].toLowerCase();
    const id = String(i++).padStart(3, '0');
    const file = `${id}.${ext}`;
    try {
      const buf = await curl(e.url, 60);
      fs.writeFileSync(path.join(raw, 'img', file), buf);
      imgOut.push({ id, file, url: e.url, alts: [...e.alts], pages: [...e.pages], kinds: [...e.kinds], display_w: e.w, display_h: e.h, bytes: buf.length });
    } catch (err) {
      let host = ''; try { host = new URL(e.url).host; } catch (x) {}
      const s = blocked.get(host) || new Set(); s.add('image-download'); blocked.set(host, s);
      imgOut.push({ id, file: null, url: e.url, error: 'download failed' });
    }
  }
  // Render SVGs to PNG so they appear on the contact sheet.
  const svgPage = await ctx.newPage();
  for (const im of imgOut.filter((x) => x.file && /\.svg$/.test(x.file))) {
    try {
      const p = path.join(raw, 'img', im.file);
      await svgPage.setViewportSize({ width: 600, height: 600 });
      await svgPage.goto('file://' + p);
      await svgPage.screenshot({ path: p + '.png', omitBackground: true });
    } catch (e) { /* ignore */ }
  }
  await browser.close();

  const out = {
    url: lead.url || '', sources: starts, harvested_at: new Date().toISOString(), pages,
    phones: [...phones], emails: [...emails], socials: [...socials],
    images: imgOut,
    blocked_hosts: [...blocked.entries()].map(([host, types]) => ({ host, types: [...types] })),
  };
  fs.writeFileSync(path.join(raw, 'harvest.json'), JSON.stringify(out, null, 2));
  console.log(`\npages: ${pages.length}  images: ${imgOut.filter((x) => x.file).length}/${imgOut.length}`);
  console.log(`phones: ${out.phones.join(', ') || '-'}  emails: ${out.emails.join(', ') || '-'}`);
  const important = out.blocked_hosts.filter((b) => b.types.some((t) => ['image', 'stylesheet', 'font', 'image-download', 'document'].includes(t)));
  if (important.length) console.log('BLOCKED (allow these, then re-run):', important.map((b) => `${b.host} [${b.types.join(',')}]`).join('  '));
})();
