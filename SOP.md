# Lead-to-pitch SOP (canonical: every agent follows this file)

Turn a prospect's website (or a business with **no** website) into a pitch: a premium redesign, a before/after video, a live preview link and outreach drafts.
This file is the single source of truth. Tool-specific entry points only point here:
`.claude/skills/lead-pitch/SKILL.md` (Claude Code) · `AGENTS.md` and `.agents/skills/lead-pitch/SKILL.md` (Codex and other agents) · `platforms/perplexity/skill.md` (Perplexity Computer).

## 0. Platform notes (the only things that differ per tool)

| Need | Claude Code | Codex | Perplexity Computer |
|---|---|---|---|
| Tools installed | already present | environment setup script: `bash scripts/setup.sh` | run `bash scripts/setup.sh` once per task |
| Reach a lead's website | ask the user to approve an environment card (`update_environment`) for the domain + image hosts, all in one card | environment **Internet access** must allow the domain (allowlist it, or use "all public internet") | open web, nothing to do |
| Web research | WebSearch tool | web search if enabled; otherwise ask the user for 2–3 reference URLs | built-in search |
| Editable canvas mockup | yes (step 6.3) | skip | skip |
| Give the user the video | send the file in chat **and** the preview link | the preview link (video is published next to the site) | the preview link; also attach the file in chat if possible |
| Publish the preview | commit + push to `main` | push to `main`, or open a PR (it goes live when merged) | commit + push with GitHub CLI/connector |

Check the machine first with `bash scripts/doctor.sh` (Python + Pillow, Node + Playwright Chromium, ffmpeg, Inter fonts).

## House rules (non-negotiable)
- **Real content only.** Use the business's own facts, photos, team, clients, credentials and testimonials, as harvested. Never invent stats, years, review counts, star ratings, awards, prices or guarantees.
- **Their exact logo, always.** Use the business's own logo file unaltered. A logo refresh happens only if the user explicitly asks.
- **Testimonials word for word.** Trimming with "…" is fine; rewording is not.
- **Unverified = `[confirm …]`.** Anything inferred is marked so it lands on the confirm-with-client checklist.
- **Omit, don't pad.** A section with no real content is `null` in content.json.
- **No copying other companies.** References inform structure and funnel only.
- **Mobile first.** `tools/qa.js` must pass with no blocking items before a video is rendered.
- **No-website leads:** every fact carries its source. No stock photos unless the user agrees (`[confirm stock photo]`).
- **Music credit** stays on the video's closing card and in any posting.
- **Cost discipline:** scripts do the mechanical work. Read one contact sheet / one QA sheet per step, not individual images. Write `content.json`; never hand-write page markup. One template per industry.
- **Respect bot protection.** If a site blocks automated visitors (e.g. a "Performing security verification" page), stop and ask the user for screenshots and files instead. Never try to get around it.

## Commands at a glance
Run everything from the repo root. Lead files live in `leads/<slug>/`.
Steps: **intake → harvest → playbook → audit → brand → build → qa → review (user approves the site) → video → deliver**.
After each step: `python3 -I tools/lead.py done <slug> <step>`. `python3 -I tools/lead.py status` lists every lead.
Arguments: `<url>` for a new lead; `--no-site "<Name>" [city]` for a business without a website; `<slug> --from <step>` to resume.

---

## 1. Intake
1. `python3 -I tools/lead.py new <url>`. Prints the slug and host.
2. **Network:** `curl -sS -m 20 -o /dev/null -w "%{http_code}" <url>`. If it's blocked, get the domain (plus `www.`) allowed. See the platform table.
3. After step 2, set `python3 -I tools/lead.py set <slug> industry <industry-slug>` and `… set <slug> name "<Business Name>"`. Tell the user the business and industry in one line.

## 2. Harvest (scripted)
1. `node tools/harvest.js leads/<slug>` crawls up to 10 key pages, saves text to `raw/pages/`, images to `raw/img/`, and writes `raw/harvest.json`.
2. If it prints **BLOCKED** hosts for images, stylesheets or fonts, get them all allowed in one go, then re-run. Ignore analytics or tracker hosts.
3. If the only page captured is a bot check, stop (see house rules).
4. Shopify stores: also fetch `https://<domain>/products.json?limit=250` for real product names, prices and descriptions.
5. `python3 -I tools/sheet.py leads/<slug>`, then read `raw/sheet-*.png`.
6. Read the page text files. Write `leads/<slug>/facts.md`:
   - business details
   - **every testimonial, word for word**
   - team with roles and headshot ids
   - services and products
   - slogans, guarantees, awards, certifications, client names
   - which image ids are the logo, client logos, badges, usable photos, headshots or junk
7. Write `leads/<slug>/assets.json` (format in `tools/prep_assets.py`; product shots can use `"whiten": true`), then `python3 -I tools/prep_assets.py leads/<slug>`. Always include their **exact logo** as `logo.png` (kind `brand-logo`).

## 3. Industry: playbook + template
Look up the industry in `template/index.json`.
- **Known industry:** read its playbook and use its template. No new research.
- **New industry (first lead of its kind):**
  1. Research how the industry sells, the funnel, buyer fears, and the **2–3 best websites/funnels**.
  2. Capture the references: `node tools/capture.js <ref-url> leads/<slug>/refs/<name>`. If a site scrolls inside a container, take viewport screenshots while scrolling. Combine them into one sheet and read it once. Model on structure and feel only.
  3. Write `playbooks/<industry>.md` (same headings as `playbooks/commercial-cleaning.md`, plus "Design notes").
  4. Design `template/<industry>.dc.html` following `template/README.md`: the content contract, palette hexes and motion classes, mobile-first. Write `examples/<industry>.content.json`.
  5. Register it in `template/index.json`, build and pass QA.
  6. Tell the user which references it's modeled on.

## 4. Audit (short, shown in chat, saved to `leads/<slug>/audit.md`)
- **Weak (3–6 bullets)** and **Strong, keep (2–4 bullets)**. Factual, never insulting. Broken links are good, concrete findings.
- **Three "what changed" points** for the video (≤ 45 characters each).

## 5. Brand (exact logo, no redesign)
- `brand.logo_img: "logo.png"`, exactly as harvested. Add `brand.logo_img_dark` if they have a light version; otherwise reuse the same file if it reads on dark backgrounds, or leave it out to get a white chip.
- `brand.wordmark` and `descriptor` stay empty when the logo shows the name.
- `brand.accent` = the logo's strongest color. Never set `brand.mark_svg` unless the user asks for a logo refresh.

## 6. Build
1. Write `leads/<slug>/content.json` following the industry's example file. Only harvested facts, verbatim testimonials, `[confirm …]` for anything inferred, `null` for empty sections.
2. `python3 -I tools/build_site.py leads/<slug>` writes the standalone site to `site/index.html`.
3. **Claude Code only: canvas mockup.**
   - Create a Design artifact titled "<Business> Website".
   - Upload `site/assets/*` (except `mark.svg`) as assets and write `canvas/blobmap.json`.
   - Run `build_site.py leads/<slug> --canvas leads/<slug>/canvas/blobmap.json`.
   - Publish `canvas/project/canvas.json` and `Main.dc.html`.
   - Save the URL: `lead.py set <slug> canvas_url <url>`.

## 7. QA (must pass before the video)
1. `node tools/qa.js leads/<slug>` checks 1440, 820, 390 and 360px widths. Fix every blocking item, and every warning you can, in `content.json`. Rebuild and re-run.
2. `python3 -I tools/sheet_qa.py leads/<slug>`, then read `build/qa-sheet.png`. In the phone columns, check for a cramped header, giant images, awkward wrapping, empty sections, and that the hero and CTA show on the first screen. Also watch for the same photo used twice.
3. Template fixes stay generic for that industry and are re-QA'd.

## 7b. Review: the user approves the website (required before the video)
1. Publish the site only: `python3 -I tools/publish.py leads/<slug> --path <short-name>`, then commit and push. No video exists yet, so none is published.
2. Share the preview link (and the canvas on Claude Code) with a 2–3 line summary of the design. Ask the user to approve it or say what to change.
3. Apply the changes, re-QA and republish until they approve. Then record it: `python3 -I tools/lead.py set <slug> site_approved yes`.
4. **Never render the video before this.** `make_video.py` refuses to run until `site_approved` is set.

## 8. Video (scripted, only after approval)
1. Write `leads/<slug>/video.json`: `outro_title`, `outro_points` (the three audit points), optionally `intro_sub`. No-website leads also need `before_points` (and optionally `before_image`).
2. `python3 -I tools/make_video.py leads/<slug>` renders `build/<slug>-before-after.mp4` in about 2–3 minutes. It refuses to run until QA has passed.
3. Spot-check 4 frames in one sheet. Use the real video length when describing it in the outreach.

## 9. Deliver
1. Re-run `python3 -I tools/publish.py leads/<slug> --path <short-name>`; it now adds the video to `previews/<path>/`. Commit and push (see the platform table). GitHub Pages publishes `previews/` from `main` within about a minute:
   - site: `https://jwellis808.github.io/lead-pitch-studio/<path>/`
   - video: `https://jwellis808.github.io/lead-pitch-studio/<path>/before-after.mp4`
2. Open the preview link in a browser at phone width to confirm it loads before sharing it.
3. Give the user:
   - the preview link
   - the video (file in chat where possible, plus its link)
   - the canvas link (Claude Code only)
   - the outreach drafts
   - the confirm-with-client list (every `[confirm]` item from `build/qa.json`)
4. **Outreach style (the user's standing preferences):**
   - personal and simple; open with something specific and true about them
   - say plainly that the redesign is **completely free**, "no cost and no catch"
   - use a soft, relevant subject line, never cheesy or salesy
   - no call request and no phone number; end with "Take a look whenever you have a minute. I'd love to hear what you think."
   - sign off `[Your name]`
   - also give a ≤ 300-character text/DM version
   - save both to `leads/<slug>/outreach.md`
5. `python3 -I tools/lead.py done <slug> deliver`, then commit `Lead: <business> — pitch ready` and push.

---

## No-website leads (changes to steps 1, 2, 4, 5, 6, 8 and 9)
- **Intake:** ask once for the name and city (required), phone, listing or social URLs, and optionally photos, logo and reviews. Run `python3 -I tools/lead.py new --no-site --name "<Name>" --city "<City, ST>" [--phone "<…>"] [--source <url>]…`. With no URLs, search for public listings and use only the ones the user confirms.
- **Harvest:** `harvest.js` crawls each source as a single page. User uploads go in `raw/img/` as `u001.jpg` and so on. Every fact in `facts.md` records its source.
- **Audit:** what customers can't do today, factually. Those lines become `before_points`.
- **Brand:** use their exact logo if they have one anywhere. If they have none, show the name in plain type and ask before designing a logo.
- **Build:** photos are optional. Cards fall back to icons, and the hero becomes a solid band.
- **Video:** the "Before" becomes a card built from `before_points`, and the phone section shows the new site alone (about 40 s).
- **Outreach:** "You don't have a website yet, so I built you one."
