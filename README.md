# Lead Pitch Studio

Turn a prospect's website into a pitch in one session: a premium redesign built from their own content, a 55-second before/after video with music, and outreach drafts ready to paste.

## Use it
In a Claude Code session with this repo attached:

```
/lead-pitch https://prospect-site.com
```

No website? Give the name and city instead. Claude asks for any listing links or photos and builds from those:

```
/lead-pitch --no-site "Business Name" "Boise, ID"
```

Resume or redo a step: `/lead-pitch <slug> --from qa`. See every lead: `python3 -I tools/lead.py status`.

## Platforms
The SOP lives in **`SOP.md`**. Each tool has a thin entry point:

| Tool | Entry point | Setup |
|---|---|---|
| Claude Code | `/lead-pitch` skill (`.claude/skills/lead-pitch/SKILL.md`) | the `lead-pitch-studio` cloud environment (all tools preinstalled) |
| Codex | `AGENTS.md` (+ `.agents/skills/lead-pitch/SKILL.md`) | environment setup script `bash scripts/setup.sh`; agent internet access must allow lead sites |
| Perplexity Computer | custom skill text in `platforms/perplexity/skill.md` | GitHub connector; the skill runs `bash scripts/setup.sh` |

`bash scripts/doctor.sh` checks any machine. Every preview publishes to `https://jwellis808.github.io/lead-pitch-studio/<path>/` with the video at `…/<path>/before-after.mp4`, so any tool can hand over links.

## The SOP
| # | Step | Tool | Output |
|---|---|---|---|
| 1 | Intake | `tools/lead.py new` | `leads/<slug>/lead.json`, network access requested |
| 2 | Harvest | `tools/harvest.js`, `tools/sheet.py`, `tools/prep_assets.py` | page text, images, contact sheet, `facts.md`, web-ready assets |
| 3 | Industry | `template/index.json`, `playbooks/` | known industry: reuse its template · new industry: research the best 2–3 sites, design its own template |
| 4 | Audit | — | `audit.md`: weak / strong / three "what changed" points |
| 5 | Brand | — | their exact logo (unaltered) + accent color taken from it |
| 6 | Build | `tools/build_site.py` + the industry's template | `site/index.html` (hostable) + canvas mockup |
| 7 | QA | `tools/qa.js`, `tools/sheet_qa.py` | mobile-first checks at 1440/820/390/360; must pass |
| 8 | Video | `tools/capture.js`, `tools/make_video.py` | `build/<slug>-before-after.mp4` |
| 9 | Deliver | `tools/publish.py` | preview link (`jwellis808.github.io/lead-pitch-studio/<lead>/`, auto-published on push), canvas link, video, email + text drafts, confirm checklist |

## Requirements
Node 22 + Playwright (Chromium), Python 3 with Pillow, ffmpeg, Inter fonts. All are present in the Claude Code cloud container.

## Hosting a finished site
`leads/<slug>/site/` is a static site (`index.html`, `dc-runtime.js`, `assets/`). Drop it on Vercel, Netlify or any static host.

## Music
`music/Inspired.mp3` is "Inspired" by Kevin MacLeod (incompetech.com), CC BY 4.0. See `music/CREDITS.md`.
