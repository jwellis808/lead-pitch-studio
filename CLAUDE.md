# lead-pitch-studio

The SOP for turning a prospect's website (or a business with **no** website) into a pitch: a premium redesign mockup, a before/after video and outreach drafts. The canonical procedure is **`SOP.md`**, shared with Codex (`AGENTS.md`) and Perplexity Computer (`platforms/perplexity/skill.md`). In Claude Code, run it with the `/lead-pitch` skill (`.claude/skills/lead-pitch/SKILL.md`), which adds the Claude-specific steps. **Change the SOP in `SOP.md`** so every tool stays in sync.

## House rules (non-negotiable)
- **Real content only.** Use the business's own facts, photos, team, clients, credentials and testimonials, as harvested. Never invent stats, years, review counts, star ratings, awards, prices or guarantees.
- **Their exact logo, always.** Use the business's own logo file unaltered: no redrawing, simplifying, recoloring or new marks. Brand color is taken *from* the logo. A logo refresh happens only if the user explicitly asks. (The RCF pitch used a refreshed mark; that was a one-off and is not the standard.)
- **Testimonials word for word.** Trimming with "…" is fine; rewording is not. Keep the reviewer's name and company exactly as written.
- **Unverified = `[confirm …]`.** Anything inferred (industries served, contract terms, insurance) is marked so it lands on the confirm-with-client checklist.
- **Omit, don't pad.** A section with no real content is removed (`null` in content.json), never filled with placeholder copy.
- **No copying other companies.** Reference sites inform structure and funnel only, never their branding, copy or imagery.
- **Mobile first.** QA (`tools/qa.js`) must pass with no blocking items before a video is rendered. Check the phone columns of the QA sheet, not just the desktop view.
- **No-website leads:** every fact carries its source (a listing URL, "user" or "upload"). Reviews come only from a public listing or the user, word for word. No stock photos unless the user agrees; then mark them `[confirm stock photo]`.
- **Music credit.** The bundled track is CC-BY. The closing card carries the credit; keep it there and in any posting.

## Cost discipline
- Scripts do mechanical work: harvest, image prep, build, QA, capture, video.
- Review **one contact sheet / one QA sheet** per step, not individual images.
- **One template per industry** (`template/index.json`). A new industry gets fresh research (the best 2–3 sites and funnels) and its own design, built to `template/README.md`. Later leads in that industry reuse it.
- Per lead, write `content.json`; never hand-write page markup. Template changes must stay generic for that industry and be re-QA'd.
- **Motion:** every template uses the shared `template/motion.css` classes. Subtle and premium, never distracting; off for reduced-motion users.

## Network (per-lead approval)
Run lead sessions in the **lead-pitch-studio** cloud environment (not Default). It allows only approved hosts. For each lead, request the lead's domain (plus `www.`) and any image or CDN hosts that harvest reports as BLOCKED, all in **one** `update_environment` request. Never switch to unrestricted access.

## Hosting previews (GitHub Pages, free)
GitHub Pages (`https://jwellis808.github.io/lead-pitch-studio`, set in `studio.json`) publishes the `previews/` folder on every push to `main`, via `.github/workflows/pages.yml`. It's free with no credits (soft limit 100 GB bandwidth a month); it needs the repo to stay public. `tools/publish.py` copies a lead's `site/` to `previews/<path>/`; commit and push, and it's live at `https://jwellis808.github.io/lead-pitch-studio/<path>/` in about a minute. Everything is noindex, and the root page lists nothing. This is the only hosting method. Don't send the user to any host dashboard per lead.

## Layout
- `tools/`: scripts, listed in order of use in `README.md`
- `template/`: one template per industry (`index.json`), the shared `motion.css`, and the template contract (`README.md`)
- `examples/`: example content per template (fictional demo)
- `playbooks/<industry>.md`: industry knowledge, references, quote-form options, audit checklist, outreach angles
- `music/`: licensed tracks and `CREDITS.md`
- `leads/<slug>/`: one folder per lead. Raw images, shots, build output and videos are git-ignored; facts, content, audit, outreach, the hostable `site/` and the canvas files are committed.

## Git
Work on `main` unless told otherwise. Commit after each finished lead (`Lead: <business> — pitch ready`) and push with `git push -u origin main`.
