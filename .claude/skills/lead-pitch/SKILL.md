---
name: lead-pitch
description: Run the lead-to-pitch SOP for a prospect, with or without an existing website. Harvest their current site, apply the industry playbook (researching and designing a new template for a new industry), audit, use their exact logo and brand color, build a premium redesign (canvas + hostable site), QA it mobile-first, render a before/after video, publish a preview link, and draft outreach. Use when the user gives a lead's URL or a business with no website, says "/lead-pitch", "new lead", "next lead", "no website", or asks to resume a lead's step.
---

# /lead-pitch (Claude Code)

**Follow `SOP.md` at the repo root.** It is the canonical procedure, house rules and outreach style shared with Codex and Perplexity Computer. This file only adds what is specific to Claude Code.

Arguments: `<url>`; `--no-site "<Business Name>" [city]`; or `<slug> --from <step>`.

## Claude Code specifics
- **Network:** this session runs in the `lead-pitch-studio` cloud environment. When a lead's domain, image servers or reference sites are blocked, call `get_environment` and then **one** `update_environment` with every host needed (the user approves a card). Builder CDNs are already pre-approved: Shopify, Squarespace, Wix, GoDaddy, Webflow, WordPress, Duda. Never switch to unrestricted.
- **Research:** use WebSearch (standard mode, parallel queries) for new industries.
- **Canvas (SOP 6.3):**
  1. `Artifact` quickstart (intent `design`, `design_systems: false`).
  2. Create from the Design type, titled `"<Business> Website"`, with `auto_open: "after_first_write"`.
  3. Upload `site/assets/*` except `mark.svg` (`publish asset:true file_paths`, ≤ 25 per call) and write `canvas/blobmap.json`.
  4. Run `build_site.py leads/<slug> --canvas leads/<slug>/canvas/blobmap.json`.
  5. Publish with `root` = `leads/<slug>/canvas`, `file_path` = `…/project/canvas.json`, `files` = `{"project/Main.dc.html": "project/Main.dc.html"}`. Adjust the board height in `canvas.json` to the template's `$preview` height if it differs.
  6. On rebuilds, republish only the changed `.dc.html`.
- **Approval gate:** after QA, publish the site, share the preview + canvas links and stop. Render the video only after the user approves (`lead.py set <slug> site_approved yes`).
- **Video:** after `make_video.py`, send the MP4 with `SendUserFile` (display `render`), and give its preview link after publishing.
- **Verify** the live preview with Playwright at 390px before sharing it. The preview host is on the allowlist.
- **Commit and push** after each finished lead. The repo's stop hook also asks for this.
