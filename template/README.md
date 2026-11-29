# Templates: one per industry

`index.json` maps each researched industry to its template (`*.dc.html`), example content and playbook.
A new industry gets researched once and its own design (SKILL step 3). Later leads in that industry reuse it.

## Template contract (what `tools/build_site.py` relies on)
- **Content:** the page reads everything from `var C = /*CONTENT*/{}/*END*/;` in its `data-dc-script`. Each section is wrapped in `<sc-if>` so a `null` section disappears.
- **Logo:** `<!--MARK-->` (header) and `<!--MARK_DARK-->` (footer) placeholders. The build swaps in their exact logo.
- **Brand color:** use these exact hexes for accent roles. The build swaps in an accessible palette derived from the lead's accent:
  `#C4262E` accent (buttons) · `#A81F26` accent text on light · `#7E161C` deep · `#FBEAEA` tint · `#FF8A84` accent on dark · `rgba(196,38,46,` glow.
  Neutrals (charcoal `#17181B`, linen `#F5F4F1`, etc.) are free to change per template.
- **Images:** `url(__HERO_BG__)` / `url(__GUARANTEE_BG__)` in helmet CSS if used; everything else via `{{…img}}` holes.
- **Motion:** put `/*MOTION*/` inside the helmet `<style>` (it injects `motion.css`), then use these classes:
  `in1`–`in4` hero entrance (staggered) · `infade` fade-in · `rv` reveal on scroll · `lift` card hover · `btn` button hover · `zoom` image hover zoom · `hdr` sticky-header shadow on scroll.
  Motion stays subtle: no autoplay carousels, no parallax, no looping animation. Reduced-motion users get none.
- **Mobile-first:** fluid widths, `clamp()` spacing, tap targets ≥ 44px, `.cards` (`--d` desktop / `--t` tablet columns) and `.strip` (horizontal scroller on small screens) to avoid lone grid items. QA must pass at 1440/820/390/360.
- **Format rules:** the Design canvas `.dc.html` rules (holes are dotted lookups only, every element closed, all UI in markup, `class Component extends DCLogic`).
- **Host badge:** fixed bottom bars add `var(--host-badge, 0px)` to their bottom padding. `publish.py` sets it on preview pages so the bar clears Netlify's "Powered by Netlify" badge; real sites keep 0.
