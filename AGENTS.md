# AGENTS.md: Lead Pitch Studio (Codex and other coding agents)

This repo runs one workflow: turn a prospect's website into a pitch. **Follow `SOP.md` exactly.** It's the single source of truth: steps, commands, house rules and outreach style.

## When the user gives you a lead
- A URL (e.g. `https://example.com`) → run SOP steps 1–9 for it. Stop after step 7b and wait for the user to approve the website before making the video.
- A business with no website (name + city) → follow SOP "No-website leads".
- "resume <slug>" / "redo <step> for <slug>" → `python3 -I tools/lead.py status <slug>` and continue from that step.

## Setup (Codex cloud)
- **Environment setup script:** `bash scripts/setup.sh`. It installs Pillow, Playwright Chromium, ffmpeg and Inter fonts, and is idempotent.
- **Internet access for the agent phase:** the SOP must load the lead's website, its image servers, reference sites, Google Fonts and the preview host. Use "Enable all public internet access", or an allowlist that includes each lead's domain (`example.com`, `www.example.com`), their image hosts, `fonts.googleapis.com`, `fonts.gstatic.com`, `incompetech.com` and `logiclab-preview.netlify.app`.
- Check with `bash scripts/doctor.sh` before starting.

## Codex-specific notes
- There's no canvas mockup in Codex. Skip SOP step 6.3; the preview link is the deliverable.
- **Publishing:** `tools/publish.py` writes `previews/<path>/`, including the video. Push to `main`, or open a PR. Netlify publishes `previews/` from `main`, so the link goes live once it's merged. Give the user the preview link, the video link (`…/<path>/before-after.mp4`) and the outreach drafts in your final message.
- **Web research:** if web search isn't available, ask the user for 2–3 reference sites for a new industry instead of guessing.
- Never commit secrets. Respect bot protection (see SOP house rules).
- **Commits:** `Lead: <business> — pitch ready`.

## Testing
There's no unit test suite. The quality gate is `node tools/qa.js leads/<slug>`, which must report `BLOCKING: none`.
