# Playbook: Auto repair / tire shop

First built from the Hometown Tire & Auto pitch (Medford, OR, Nov 2026; a no-website lead).
Research: Freshysites "Top 25 auto repair websites of 2026", Webcitz, Colorlib, Xenon Studio's booking guide, O Trucking (Tekmetric/Shopmonkey booking widgets); consumer studies (AutoZone/Endeavor 2025 DIFM survey: cost first, then expertise; Meineke: 70% rate transparency "very important"; CDK: 26% of dealer customers book online vs 10% at independents). References studied directly: **Les Schwab** (lesschwab.com), **Firestone Complete Auto Care** (firestonecompleteautocare.com), **Big O Tires** (bigotires.com).

## How the industry sells
- The action is **"Book service" / "Request appointment"**, on every page, plus click-to-call. Independents lag dealers on online booking; offering it is a real edge.
- Buyers choose on **price fairness, trust and transparency**, then expertise. Word of mouth leads discovery. Show honest-pricing language, warranty (if offered), real reviews, real shop and staff photos.
- Distinct services (tires, brakes, oil, alignment, diagnostics) beat one generic form; ask what the vehicle needs plus year/make/model.
- The local store card (address, hours, map/directions, phone) is a core section for every reference.

## Reference patterns
- **Les Schwab:** "Book an appointment" in the header; hero + "find the right tire" widget; "Your local store" card with address/hours/map; offers band; "Real people, great experiences" reviews.
- **Firestone:** tire/service finder in the hero, offers with tabs, three trust icons (since 1926, certified techs, locations).
- **Big O:** bold "Request appointment" button, quick-action cards (shop tires / request appointment), specials carousel, warranty band.

## Design notes (template/auto-repair.dc.html)
- Rugged dark "tread" texture (CSS stripes) with the brand red; Oswald condensed caps + Inter.
- Sections: slim dark top bar → dark sticky header (logo, Book service, phone) → full-bleed photo hero (`hero.bg`, dark gradient; tread texture without a photo) with headline + booking widget → quick-action bar overlapping the hero → numbered service cards with photos (`services.items[].img`, icon panel without one) → values band over a photo (`values.bg`) → optional "how booking works" steps (`process`) → visit split with shop photo (`visit.img`; `img_kind: "logo"` shows a logo instead) → FAQ → red closing CTA → footer. Phones get a sticky Call / Book bar.
- Works with zero photos (no-website leads); every image key is optional. AI images only with the user's OK, listed as `[confirm AI images …]` in `_confirm`.

## Standard content
- Booking needs: Tires · Repair · Something's not right · Not sure (add Brakes / Oil change / Alignment only if the shop offers them).
- FAQ: location, how to book, hours, warranty, who runs the shop.

## Audit checklist
- No website, or no online booking (phone only)
- Services, hours and prices not listed
- No reviews or photos of the shop and team
- Hard to find the address or directions on a phone

## Outreach angles
- New shops: "Congrats on opening. Here's a site so people searching for tires in <city> can find you and book."
- Lead with their own words (tagline, "honest work, fair prices").
- Free preview, no strings.
