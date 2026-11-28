# Playbook: Coffee roaster / specialty coffee (DTC e-commerce + wholesale)

First built from the Harbor City Coffee & Records pitch (Medford, OR, Nov 2026).
Research: Webcitz "11 Best Coffee & Tea Website Designs of 2026", Colorlib, ecomm.design (Stumptown, Union), DesignRush (Origin), Blend Commerce's Stone Creek Coffee CRO case study, Recharge, Ordergroove and Bellwether subscription guides. References studied directly: **Stumptown** (stumptowncoffee.com), **Ceremony** (ceremonycoffee.com), **Onyx Coffee Lab** (onyxcoffeelab.com).

## How the industry sells
- The brand and the bag are the product. Best sites lead with brand imagery, then go straight to the shop.
- Turn origin and flavor data into an easy choice: tasting notes, roast level and origin on every card; filters (blend / single origin, or roast).
- Product page and checkout: subscription terms plain and visible (only if they offer subscriptions), short checkout, Shop Pay or Apple Pay. Stone Creek's clearer product page lifted conversion 41% (Blend Commerce case study).
- Social proof near the choice: a customer quote on the featured coffee.
- Wholesale is a second funnel: cafés and restaurants need a clear "apply for wholesale" path with the espresso blend called out.
- Buyer doubts: freshness, "will I like it?" (tasting notes), shipping cost (free-shipping threshold), whole bean vs ground.

## Reference patterns
- **Stumptown:** announcement bar; split hero (copy + lifestyle image); promo tiles; full-width featured-coffee band in the bag's color; product cards on colored squares with notes, size and add-to-cart; big serif footer navigation.
- **Ceremony:** restraint, white space, pastel product tiles, one press quote, Instagram grid.
- **Onyx:** dark, editorial, dramatic photography.

## Design notes (template/coffee-roaster.dc.html)
- Cream paper ground (#F6F1E9), ink black, accent = the brand's logo color. Anton display caps, Inter body, DM Mono labels.
- Sections: announcement → sticky header (shop button + cart count) → split hero with sticker → shop grid with filter chips (cards: tinted tile, bag image multiplied onto the tile, name, price, roast · origin, notes, add-to-cart toggle) → featured-coffee band → story band over a dark photo → wholesale → merch → FAQ → big-type footer.
- Product photos: prep with `"whiten": true` so studio backgrounds blend into the tiles.
- Interactions: filter chips; add-to-cart toggles update the header cart count (a preview only, with no real checkout).

## Standard content
- Filters: group products as "Blends" / "Single origin" (or by roast when the roast is stated for every coffee).
- FAQ: free shipping threshold, whole bean vs ground, bag sizes, organic or Fair Trade, decaf, wholesale.

## Audit checklist
- Homepage is only a product grid (no story, no brand intro)
- Tasting notes and roast hidden on product pages
- No wholesale path or a hidden one
- Broken social/map links, missing café address/hours
- No customer quotes anywhere

## Outreach angles
- Compliment the bag art and the coffees by name; quote their own tasting notes.
- "Your bags tell a story; the homepage doesn't yet."
- Offer: a free redesign preview and the before/after video.
