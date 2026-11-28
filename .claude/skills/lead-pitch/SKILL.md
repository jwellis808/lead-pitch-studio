---
name: lead-pitch
description: Run the lead-to-pitch SOP for a prospect, with or without an existing website. Harvest their current site, apply the industry playbook, audit, apply their exact logo and brand color, build a premium redesign (canvas + hostable site), QA it mobile-first, render a before/after video, and draft outreach. Use when the user gives a lead's URL or a business with no website, says "/lead-pitch", "new lead", "next lead", "no website", or asks to resume a lead's step.
---

# /lead-pitch: lead-to-pitch SOP

Arguments: `<url>` for a new lead; `--no-site "<Business Name>" [city]` (or no URL at all) for a business without a website; or `<slug> [--from <step>] [--only <step>]` to resume or redo.
**No URL given?** Follow the "No-website leads" section at the end. It changes steps 1, 2, 4, 5, 6, 8 and 9 only.
Steps, in order: **intake → harvest → playbook → audit → brand → build → qa → video → deliver**.
After each step: `python3 -I tools/lead.py done <slug> <step>`. `python3 -I tools/lead.py status` lists every lead.
Run all commands from the repo root. Lead files live in `leads/<slug>/`.

Keep the AI cost low. Scripts do the mechanical work. Read **contact sheets and QA sheets (one image each)**, not individual images. Read harvested page **text files**, not HTML. Never hand-write page markup; write `content.json` only.

Follow `CLAUDE.md` house rules at every step (real content only, `[confirm]` for anything unverified).

---

## 1. Intake
1. `python3 -I tools/lead.py new <url>`. Prints the slug and host.
2. **Network (Option A, per-lead approval).** Test the host with `curl -sS -m 20 -o /dev/null -w "%{http_code}" <url>`. If the proxy refuses it (403 / CONNECT failed), call `get_environment`, then `update_environment` to add **both** `<domain>` and `www.<domain>` in one request (reason: "Allow <business>'s website for the lead pitch"). The user approves a card. Never switch the network to unrestricted.
3. Skim the homepage text later in step 2 to identify the industry, then `python3 -I tools/lead.py set <slug> industry <slug-of-industry>` and `... set <slug> name "<Business Name>"`. Tell the user the business name and industry in one line.

## 2. Harvest (scripted)
1. `node tools/harvest.js leads/<slug>`. It crawls up to 10 key pages (about, reviews, services, team, contact …), saves text to `raw/pages/`, downloads every image to `raw/img/`, and writes `raw/harvest.json`.
2. If it prints **BLOCKED** hosts for images, stylesheets or fonts (often an image CDN), add them all in **one** `update_environment` request, then re-run harvest. Ignore analytics or tracker hosts (googletagmanager, ahrefs, hotjar, jotform, …).
3. `python3 -I tools/sheet.py leads/<slug>`, then read `raw/sheet-*.png` (numbered `#id`).
4. Read the page text files. Extract and **write to `leads/<slug>/facts.md`**:
   - business: name, phone, email (watch for reversed or obfuscated emails), address, service areas, years or founding year, owners, legal name
   - **every testimonial, word for word**, with name and company
   - team members with roles, and which image id is each headshot (map by page order with `harvest.json` if needed)
   - services list, slogans or acronyms, guarantees or promises, awards, certifications, memberships, client names
   - which image ids are: brand logo, client logos, badges, usable photos, headshots, junk
5. Write `leads/<slug>/assets.json` (format in `tools/prep_assets.py`) choosing what the redesign will use, then `python3 -I tools/prep_assets.py leads/<slug>`. Always include their **exact logo** as `logo.png` (kind `brand-logo`). Pick the best-quality version found (largest, transparent background preferred), and a light or white version too if one exists (`logo-dark.png`).

## 3. Industry: playbook + template
Look up the lead's industry in `template/index.json`.

**Known industry:** read its playbook and use its template. No new research.

**New industry (first lead of its kind): research it and design its own template.**
1. **Research** (WebSearch, standard mode, searches sent in parallel): how the industry sells, the funnel, buyer fears, and the **2–3 best websites/funnels** in it (premium independents and category leaders).
2. **Look at the references:** request their hosts in **one** `update_environment` card, then run `node tools/capture.js <ref-url> leads/<slug>/refs/<name>` for each. Combine them into one sheet and read it once. Note structure, funnel, section order, type and motion. Model on structure and feel only; never copy branding, copy or imagery.
3. **Write** `playbooks/<industry>.md` (same headings as `playbooks/commercial-cleaning.md`, plus a "Design notes" section describing the template).
4. **Design** `template/<industry>.dc.html`: a new design modeled on the references and following `template/README.md` (content contract, palette hexes, motion classes, mobile-first). Write `examples/<industry>.content.json` with fictional demo content that fills every section.
5. **Register** it in `template/index.json`, then build the example (`build_site.py <dir> --template <file>`) and pass QA before using it for the lead.
6. Tell the user in one line which references the design is modeled on.

## 4. Audit (shown in chat, short)
Using the contact sheet, page text and playbook checklist, list in chat (and save to `leads/<slug>/audit.md`):
- **Weak (3–6 bullets):** branding, buried or generic CTA, hidden trust signals, mobile issues, page speed, stock imagery
- **Strong, keep (2–4 bullets):** real photos, reviews, clients, credentials, story
- **Three "what changed" points** for the video's closing card (≤ 45 characters each)

Optionally run `node tools/capture.js <url> leads/<slug>/shots/before` now and look at `shots/before-mobile.png` to confirm mobile issues. The video step re-captures anyway.

## 5. Brand (exact logo, no redesign)
1. **Use their exact logo, unaltered.** Prepare it in step 2 as `logo.png` (kind `brand-logo`; set `"trim": false` if trimming would cut intentional padding) and set `brand.logo_img: "logo.png"`. Never redraw, simplify, recolor or "clean up" a logo, and never replace it with a new mark. If they have a white or light version for dark backgrounds, add it as `brand.logo_img_dark`; otherwise the footer shows the logo on a white chip automatically.
2. Leave `brand.wordmark` and `brand.descriptor` **empty** when the logo already shows the business name (the usual case). Fill them only if the logo is an icon with no name.
3. Pick the **accent** color from their logo (its strongest brand color). The build derives accessible tints, so the site matches the logo without touching it.
4. Do **not** set `brand.mark_svg`. That field (and the brand before/after board) is only for when the user explicitly asks for a logo refresh.
5. Tell the user in one line which logo file and accent color you're using.

## 6. Build
1. Write `leads/<slug>/content.json`, following the industry's example file (from `template/index.json`). Rules:
   - Only harvested facts, testimonials **verbatim** (trim with "…" only), real team and clients. Omit (`null`) any section without real content. Never pad.
   - Mark inferred or unverified claims `[confirm …]`. Never invent stats, ratings, star counts, awards or prices. Set `reviews.stars` to true only if their reviews are star-rated.
   - Quote form: use the playbook's standard options, adapted to their verticals.
   - Image values are filenames from `site/assets/`.
2. `python3 -I tools/build_site.py leads/<slug>`. This writes the standalone site `site/index.html`.
3. **Canvas** (the editable mockup the user shares):
   - First time: `Artifact` quickstart (intent `design`), then create from the Design type with title `"<Business> Website"` and `auto_open: "after_first_write"`. Save the URL: `python3 -I tools/lead.py set <slug> canvas_url <url>`.
   - Upload every file in `site/assets/` except `mark.svg` with `Artifact publish asset:true file_paths:[…]` (≤ 25 per call). Write `leads/<slug>/canvas/blobmap.json` as `{ "<filename>": "/_blob/<id>" }` from the results.
   - `python3 -I tools/build_site.py leads/<slug> --canvas leads/<slug>/canvas/blobmap.json`. This writes `canvas/project/{canvas.json, Main.dc.html}`.
   - Publish with `url` = canvas URL, `root` = `leads/<slug>/canvas`, `file_path` = `…/project/canvas.json`, `files` = `{"project/Main.dc.html": "project/Main.dc.html"}`.
   - On later rebuilds, republish only the changed `.dc.html` files.

## 7. QA (mobile-first, must pass before the video)
1. `node tools/qa.js leads/<slug>`. It checks 1440 / 820 / 390 / 360 widths for:
   - horizontal scroll, header collisions, broken images, script errors (blocking)
   - leftover placeholders other than `[confirm]` (blocking)
   - small tap targets, small text, clipped text, lone grid items, heavy images (warnings)
2. Fix every **blocking** item and every warning you can by editing `content.json` (shorter copy, different counts, smaller images). Rebuild and re-run until there is no blocking item.
3. `python3 -I tools/sheet_qa.py leads/<slug>` and read `build/qa-sheet.png`. Look specifically at the **phone columns** for:
   - cramped header
   - giant images
   - awkward wrapping
   - empty sections
   - hero headline and CTA visible on the first screen

   Fix and repeat. If you changed the template to fix something, the change must be generic (it applies to every lead), and you re-run QA.
4. Republish the canvas files if anything changed.

## 8. Video (scripted, near-zero AI)
1. Write `leads/<slug>/video.json`: `outro_title`, `outro_points` (the three audit points), and optionally `intro_sub`. Defaults cover the rest (music: `music/Inspired.mp3` with its required credit).
2. `python3 -I tools/make_video.py leads/<slug>`. It refuses to run if QA has not passed. It captures the before (live site) and after (built site) at desktop and phone size, then renders `build/<slug>-before-after.mp4` (~55 s, about 2–3 min).
3. Spot-check: extract 4 frames (`ffmpeg -ss <t> -frames:v 1`) into one sheet and read it once. Send the MP4 with SendUserFile.

## 9. Deliver (in chat)
First publish the preview: `python3 -I tools/publish.py leads/<slug> [--path <short-name>]` (use a short, client-friendly path, e.g. `rcf`). It copies the site into `previews/<path>/`. Then commit and push. Netlify is connected to this repo and publishes `previews/` on every push, so the link (`<preview_base>/<path>/`, printed by the script and saved in lead.json) is live within about a minute. Open it with Playwright to confirm it loads before giving it to the user. Nothing for the user to do.

Give the user, in this order:
1. **Preview link** (use it in place of `[preview link]` in the drafts). Then the canvas link, with a reminder that it is private until shared.
2. The video, already sent.
3. Standalone site location: `leads/<slug>/site/` (hostable as-is).
4. **Outreach drafts** in chat, ready to copy (also saved to `leads/<slug>/outreach.md`):
   - **Email**: subject line plus about 120 words. Open with something specific and true about their business (years, a review, a client). Name 2–3 audit findings plainly and without insults. Say you mocked up a redesign. Mention the attached 50-second before/after video and a `[preview link]`. End with a low-friction ask (a 10-minute call). Sign off with `[Your name]`.
   - **Text/DM**: ≤ 300 characters, same hook, `[preview link]`.
5. **Confirm-with-client checklist**: every `[confirm]` item from `build/qa.json`.

Then `python3 -I tools/lead.py done <slug> deliver`, commit and push (see `CLAUDE.md`).

---

## No-website leads
Same SOP, built from what the business **does** have online plus what the user knows. Changes per step:

**1. Intake.** Ask the user, in one message and only for what they didn't already give:
- business name and city (required)
- phone, and any listing or social URLs (Google Business Profile, Facebook, Yelp, BBB, Nextdoor, Instagram, directories)
- optionally: photos, their logo, and review text or screenshots they can upload

Then run `python3 -I tools/lead.py new --no-site --name "<Name>" --city "<City, ST>" [--phone "<…>"] [--source <url>]…`. Request each source host in **one** `update_environment` card. If no URLs were given, use WebSearch (standard) for `"<Name>" <city>` to find public listings, show the user what you found, and add only ones they confirm are this business.

**2. Harvest.**
- `node tools/harvest.js leads/<slug>` crawls each source URL as a single page. Many social sites hide content behind a login (Facebook, Instagram, Google Maps). If a page comes back empty, say so and rely on uploads and the user's details. Never guess.
- Copy user uploads into `leads/<slug>/raw/img/` as `u001.jpg`, `u002.png` … then run `tools/sheet.py`, which includes them.
- `facts.md` records each fact's **source** (a listing URL, "user", or "upload"). Reviews come only from a public listing or from the user, word for word, with the platform noted.

**4. Audit becomes the opportunity audit.** No site to criticise, so list factually what customers can't do today: request a quote, see services, see photos or reviews in one place, find them on search. Use only things you verified. Save the three video points as `before_points` (2–4 short factual lines). If you have a screenshot of their main listing (harvest `shots/` or an upload), set `before_image`.

**5. Brand.** If they have a logo anywhere (listing photo, Facebook profile image, truck or sign photo you upload), use that **exact** logo file, unaltered, the same as a normal lead. If there is no logo at all, set `logo_img` empty and `wordmark` to the business name in plain type, and ask the user whether they want a logo designed. Don't create one unasked.

**6. Build.** Photos are optional everywhere: service cards without `img` show an icon (`icon` name from `build_site.py` ICONS); industries, story and final CTA drop their image; the hero becomes a solid dark band. Never use stock photos without asking the user; if they agree, mark them `[confirm stock photo]`. More facts will be `[confirm …]` than usual (address, hours, service areas). That's expected.

**8. Video.** `video.json` must include `before_points` (and `before_image` if available). `make_video.py` detects `no_site` automatically: the "Before" becomes a card, and the phone section shows the new site alone ("Built for phones"). It runs about 40 s.

**9. Outreach angle.** "You don't have a website yet, so I built you one." Open with something specific and true (their reviews or rating on a listing, years in business). Say what customers can't do today, in one line. Attach the video and add a `[preview link]`. Low-friction ask. Text version ≤ 300 characters.
