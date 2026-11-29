"""Purpose-specific visual defaults for the public catalog."""

KEYS = frozenset("""
landing
shop-catalog shop-product shop-cart shop-checkout shop-order-status shop-returns shop-collections
account-sign-in account-sign-up account-recovery
product-launch product-feature product-pricing product-compare product-onboarding product-integrations product-demo
support-help-center support-ticket
community-event-detail community-forum-index community-volunteer community-member-profile
careers-job-board careers-job-detail careers-application careers-internship-program
public-service-finder public-transit-status public-library-membership public-town-hall public-recreation-registration
event-conference-agenda event-workshop-registration event-festival-lineup event-venue-guide event-speaker-directory
event-webinar event-waitlist
stay-retreat-home stay-room-detail stay-dining-menu stay-reservation-request stay-trip-itinerary
nonprofit-campaign nonprofit-donation nonprofit-volunteer-match nonprofit-membership nonprofit-resource-directory
nonprofit-partners
wellness-class-timetable wellness-visit-planning wellness-session-request wellness-access-directory
wellness-center-programs wellness-space-guide
property-listing-browser property-listing-detail property-viewing-request property-building-overview
creative-portfolio creative-studio-services creative-project-inquiry creative-asset-brief
recreation-park-guide recreation-pool-sessions recreation-sports-facility recreation-equipment-reserve
""".split())


def _scope(keys, rules):
    selectors = ", ".join(f'[data-fieldwork-page="{key}"]' for key in keys.split())
    return rules.replace("PUBLIC_PAGE", f"main:is({selectors})")


CSS = "".join((
    _scope(" ".join(sorted(KEYS)), """
/* Use the site's tokens for legible surfaces in both themes and with authored brands. */
PUBLIC_PAGE {
  --public-line: color-mix(in srgb, var(--ui-text) 22%, var(--ui-canvas));
  --public-paper: color-mix(in srgb, var(--ui-text) 4%, var(--ui-canvas));
  --public-tint: color-mix(in srgb, var(--ui-action) 9%, var(--ui-canvas));
  --public-serif: Iowan Old Style, Palatino Linotype, Palatino, Georgia, serif;
  --public-pad: clamp(1rem, 2.6vw, 2rem);
}
PUBLIC_PAGE :is(h1, h2, h3) {
  overflow-wrap: anywhere;
  word-break: normal;
  hyphens: none;
}
@media print {
  PUBLIC_PAGE {
    --public-paper: transparent;
    --public-tint: transparent;
  }
}
"""),
    _scope("shop-catalog", """
/* Give product photography a larger field and make the sales introduction compact. */
PUBLIC_PAGE .commerce-storefront > .commerce-heading {
  padding: clamp(1.25rem, 4vw, 2.85rem);
  border: 1px solid var(--public-line);
  border-radius: .65rem;
  background: var(--public-tint);
}
PUBLIC_PAGE .commerce-heading h1 {
  max-inline-size: none;
  font-size: clamp(1.95rem, 1.3rem + 2.5vw, 3.65rem);
  text-wrap: pretty;
}
@media (min-width: 60rem) {
  PUBLIC_PAGE .commerce-storefront {
    grid-template-columns: minmax(15rem, .8fr) minmax(0, 1.65fr);
  }
  PUBLIC_PAGE .commerce-storefront > .commerce-heading { align-self: start; }
}
"""),
    _scope("shop-catalog shop-collections shop-product", """
PUBLIC_PAGE :is([data-section-kind="products"], [data-section-kind="gallery"]) img {
  border-radius: .45rem;
}
PUBLIC_PAGE [data-section-kind="products"] .catalog-card h3 { font-weight: 715; }
"""),
    _scope("shop-collections", """
PUBLIC_PAGE .commerce-collection-heading {
  border-block-end: 1px solid var(--public-line);
  padding-block-end: var(--public-pad);
}
PUBLIC_PAGE .commerce-collection-spread [data-section-kind="products"] > h2 {
  font-size: clamp(1.65rem, 3vw, 2.6rem);
}
"""),
    _scope("shop-product", """
PUBLIC_PAGE .discovery-product-summary {
  align-content: start;
  gap: clamp(1.25rem, 3vw, 2.4rem);
}
PUBLIC_PAGE .discovery-product-summary [data-section-kind="facts"] {
  border-block-start: 1px solid var(--public-line);
  padding-block-start: var(--public-pad);
}
@media (min-width: 60rem) {
  PUBLIC_PAGE .commerce-product-stage {
    grid-template-columns: minmax(16rem, .85fr) minmax(0, 1.3fr);
  }
}
"""),
    _scope("shop-cart shop-checkout", """
/* A separate totals area stays adjacent to the basket or shipping form. */
PUBLIC_PAGE :is(.commerce-cart-review, .commerce-checkout-grid) > [data-section-kind="order"] {
  padding: var(--public-pad);
  border: 1px solid var(--public-line);
  border-radius: .55rem;
  background: var(--public-paper);
}
PUBLIC_PAGE .commerce-heading h1 {
  font-size: clamp(2rem, 1.4rem + 2vw, 3.35rem);
}
PUBLIC_PAGE .commerce-checkout-progress {
  border-block: 1px solid var(--public-line);
  padding-block: .45rem;
}
@media (min-width: 23rem) and (max-width: 40rem) {
  PUBLIC_PAGE .commerce-checkout-progress [data-section-kind="steps"] > ol {
    grid-template-columns: repeat(auto-fit, minmax(min(100%, 8rem), 1fr));
    column-gap: 1.4rem;
  }
}
@media (min-width: 60rem) {
  PUBLIC_PAGE :is(.commerce-cart-review, .commerce-checkout-grid) {
    grid-template-columns: minmax(0, 1.75fr) minmax(17rem, .9fr);
  }
}
"""),
    _scope("shop-order-status", """
PUBLIC_PAGE .commerce-tracking-cover > [data-section-kind="facts"] {
  padding: var(--public-pad);
  border-block-start: .2rem solid var(--ui-action);
  background: var(--public-tint);
}
PUBLIC_PAGE .commerce-tracking-log [data-section-kind="timeline"] {
  border-block-start: 1px solid var(--public-line);
  padding-block-start: var(--public-pad);
}
"""),
    _scope("account-sign-in", """
PUBLIC_PAGE .commerce-signin {
  padding: var(--public-pad);
  border-color: var(--public-line);
  border-radius: .65rem;
  background: var(--public-paper);
}
PUBLIC_PAGE .commerce-signin .commerce-heading h1 {
  max-inline-size: none;
  font-size: clamp(1.8rem, 5vw, 2.85rem);
  text-wrap: pretty;
}
"""),
    _scope("account-sign-up account-recovery", """
PUBLIC_PAGE .commerce-signup-intro {
  padding: var(--public-pad);
  border-inline-start: .2rem solid var(--ui-action);
  background: var(--public-tint);
}
PUBLIC_PAGE :is(.commerce-signup-spread, .commerce-recovery-start) > [data-section-kind="form"] {
  padding: var(--public-pad);
  border: 1px solid var(--public-line);
  border-radius: .55rem;
}
PUBLIC_PAGE .commerce-recovery-guide {
  border-block-start: 1px solid var(--public-line);
  padding-block-start: var(--public-pad);
}
"""),
    _scope("landing", """
/* Let actual product benefits occupy the feature panel on the landing page. */
PUBLIC_PAGE.landing-specimen {
  display: grid;
  align-content: start;
  gap: clamp(1.5rem, 5vw, 4rem);
}
PUBLIC_PAGE.landing-specimen .landing-hero {
  display: block;
  align-self: start;
  padding: clamp(1.35rem, 4vw, 3.35rem);
  border: 1px solid var(--public-line);
  border-radius: .65rem;
  background: var(--public-tint);
}
PUBLIC_PAGE.landing-specimen .landing-hero::after { content: none; }
PUBLIC_PAGE.landing-specimen .landing-hero #landing-title {
  font-size: clamp(2.55rem, 7vw, 5.35rem);
  max-inline-size: 12ch;
  text-wrap: pretty;
}
PUBLIC_PAGE.landing-specimen #landing-features {
  min-inline-size: 0;
  border-block: 1px solid var(--public-line);
  padding-block: clamp(.8rem, 3vw, 1.55rem);
}
PUBLIC_PAGE.landing-specimen :is(.landing-features, .landing-card) { display: block; }
PUBLIC_PAGE.landing-specimen .landing-card {
  padding: .8rem 0;
  border-radius: 0;
  border-block-start: 1px solid var(--public-line);
}
PUBLIC_PAGE.landing-specimen .landing-card p { max-inline-size: 48ch; }
@media (min-width: 54rem) {
  PUBLIC_PAGE.landing-specimen {
    grid-template-columns: minmax(0, 1.3fr) minmax(15rem, .8fr);
    align-items: center;
  }
}
"""),
    _scope("product-launch product-feature", """
PUBLIC_PAGE .editorial-layout .editorial-stage:has(> [data-section-kind="stats"]) {
  border-radius: .6rem;
  background: var(--public-paper);
}
PUBLIC_PAGE .editorial-layout .editorial-stage > [data-section-kind="stats"] { background: var(--public-tint); }
PUBLIC_PAGE .editorial-layout .editorial-stage > [data-section-kind="steps"] {
  border-inline-start: .18rem solid var(--ui-action);
  padding-inline-start: var(--public-pad);
}
"""),
    _scope("product-pricing product-compare nonprofit-membership creative-studio-services", """
PUBLIC_PAGE :is(.editorial-flow, .commerce-membership-plans) > [data-section-kind="pricing"] {
  padding-block: var(--public-pad);
  border-block: 1px solid var(--public-line);
}
PUBLIC_PAGE [data-section-kind="pricing"] .catalog-card {
  padding: clamp(.9rem, 2vw, 1.35rem);
  border: 1px solid var(--public-line);
  border-radius: .45rem;
}
PUBLIC_PAGE :is([data-section-kind="pricing"], .catalog-table) {
  font-variant-numeric: tabular-nums;
}
"""),
    _scope("product-compare", """
PUBLIC_PAGE .editorial-header {
  max-inline-size: 75ch;
  margin-inline: auto;
}
"""),
    _scope("product-compare careers-job-board recreation-park-guide", """
PUBLIC_PAGE .catalog-table tbody tr:nth-child(even) { background: var(--public-paper); }
"""),
    _scope("""
product-demo support-ticket careers-application event-workshop-registration event-waitlist
stay-reservation-request nonprofit-donation wellness-session-request property-viewing-request
creative-project-inquiry recreation-equipment-reserve
""", """
/* Give the requested form a clear boundary while retaining its normal reading and tab order. */
PUBLIC_PAGE :is(.editorial-stage, .commerce-workshop-desk, .commerce-stay-desk,
  .commerce-donation-top, .commerce-orientation-desk, .commerce-viewing-appointment, .commerce-application-desk,
  .commerce-gear-desk) > [data-section-kind="form"] {
  padding: var(--public-pad);
  border: 1px solid var(--public-line);
  border-radius: .65rem;
  background: var(--public-paper);
}
PUBLIC_PAGE [data-section-kind="form"] :is(.catalog-field input, .catalog-field textarea, .catalog-field select, button) {
  min-block-size: 2.875rem;
}
"""),
    _scope("event-workshop-registration event-waitlist nonprofit-donation stay-reservation-request", """
PUBLIC_PAGE :is(.commerce-ticket, .commerce-donation-account > [data-section-kind="order"],
  .commerce-stay-estimate > [data-section-kind="order"]) {
  padding: var(--public-pad);
  border-block-start: .18rem solid var(--ui-action);
  background: var(--public-tint);
}
PUBLIC_PAGE .commerce-waitlist-header [data-section-kind="callout"] {
  border-inline-start: .18rem solid var(--ui-action);
  padding-inline-start: var(--public-pad);
}
"""),
    _scope("property-viewing-request careers-application", """
PUBLIC_PAGE :is(.commerce-property-brief, .commerce-application-cover) > [data-section-kind="facts"] {
  padding: var(--public-pad);
  border-inline-start: 1px solid var(--public-line);
  background: var(--public-paper);
}
"""),
    _scope("support-ticket", """
PUBLIC_PAGE [data-section-kind="list"] {
  border-block-start: .18rem solid var(--ui-action);
  padding-block-start: var(--public-pad);
}
"""),
    _scope("creative-project-inquiry", """
PUBLIC_PAGE .editorial-layout .editorial-header { align-content: start; }
"""),

    _scope("""
product-integrations support-help-center community-forum-index public-service-finder nonprofit-resource-directory
wellness-access-directory property-listing-browser event-speaker-directory wellness-center-programs
""", """
/* Directories make each entry a scan target and preserve native linked lists. */
PUBLIC_PAGE [data-section-kind="navigation"] a { text-underline-offset: .22em; }
PUBLIC_PAGE [data-section-kind="cards"] .catalog-grid { gap: clamp(.6rem, 1.65vw, 1rem); }
PUBLIC_PAGE [data-section-kind="cards"] .catalog-card {
  border: 1px solid var(--public-line);
  border-radius: .42rem;
  padding: clamp(.8rem, 1.55vw, 1.2rem);
  background: var(--public-paper);
}
"""),
    _scope("product-integrations careers-job-detail", """
PUBLIC_PAGE [data-section-kind="facts"] {
  padding-inline-start: var(--public-pad);
  border-inline-start: .18rem solid var(--ui-action);
}
"""),
    _scope("support-help-center", """
PUBLIC_PAGE .editorial-layout .editorial-header {
  border-block: 1px solid var(--public-line);
  padding-inline: var(--public-pad);
  background: var(--public-tint);
}
"""),
    _scope("community-forum-index", """
PUBLIC_PAGE [data-section-kind="table"] .catalog-table { border-block-end: 1px solid var(--public-line); }
"""),
    _scope("event-speaker-directory", """
PUBLIC_PAGE [data-section-kind="cards"] .catalog-card { border-block-start: .18rem solid var(--ui-action); }
"""),
    _scope("property-listing-browser", """
PUBLIC_PAGE [data-section-kind="cards"] .catalog-card:has(img) { padding: 0 0 1rem; }
PUBLIC_PAGE [data-section-kind="cards"] .catalog-card:has(img) > :not(img, a:has(img)) {
  margin-inline: 1rem;
}
"""),
    _scope("""
public-town-hall event-conference-agenda event-festival-lineup stay-trip-itinerary
wellness-class-timetable recreation-pool-sessions public-recreation-registration
""", """
/* Schedules keep times aligned at the point of comparison. */
PUBLIC_PAGE :is([data-section-kind="table"], [data-section-kind="timeline"]) {
  font-variant-numeric: tabular-nums;
}
PUBLIC_PAGE .catalog-table :is(th, td) { border-color: var(--public-line); }
PUBLIC_PAGE .catalog-table thead { background: var(--public-tint); }
PUBLIC_PAGE [data-section-kind="timeline"] li { border-inline-start-color: var(--ui-action); }
"""),
    _scope("event-festival-lineup", """
PUBLIC_PAGE .editorial-layout .editorial-header {
  padding-inline: var(--public-pad);
  border-block-start: .25rem solid var(--ui-action);
}
"""),
    _scope("public-transit-status property-building-overview", """
PUBLIC_PAGE :is(.editorial-flow [data-section-kind="timeline"], [data-section-kind="stats"]) {
  padding: var(--public-pad);
  border-block-start: .2rem solid var(--ui-action);
  background: var(--public-tint);
}
PUBLIC_PAGE [data-section-kind="table"] .catalog-table thead { background: var(--public-paper); }
"""),
    _scope("""
stay-retreat-home stay-room-detail wellness-space-guide property-listing-detail
recreation-park-guide recreation-sports-facility creative-portfolio
""", """
/* Local media has a clear visual sequence. Text descriptions stay useful with sparse inputs. */
PUBLIC_PAGE [data-section-kind="gallery"] :is(figure, .catalog-card) { min-inline-size: 0; }
PUBLIC_PAGE [data-section-kind="gallery"] img { border-radius: .45rem; }
PUBLIC_PAGE [data-section-kind="gallery"] figcaption {
  margin-block-start: .55rem;
  line-height: 1.45;
}
PUBLIC_PAGE [data-section-kind="gallery"] .catalog-card:not(:has(img)) {
  border: 0;
  border-block-start: 1px solid var(--public-line);
  border-radius: 0;
  background: transparent;
}
"""),
    _scope("stay-retreat-home stay-room-detail creative-portfolio stay-dining-menu", """
PUBLIC_PAGE .editorial-layout .editorial-header h1 {
  font-family: var(--public-serif);
  font-weight: 400;
}
"""),
    _scope("stay-dining-menu", """
PUBLIC_PAGE [data-section-kind="list"] > ul > li {
  border-color: var(--public-line);
  padding-block: .8rem;
}
PUBLIC_PAGE .editorial-flow [data-section-kind="table"] { border-block-start-color: var(--public-line); }
"""),
    _scope("creative-portfolio", """
PUBLIC_PAGE .editorial-layout .editorial-flow > :is([data-section-kind="gallery"], [data-section-kind="articles"]) {
  border-block-start: 1px solid var(--public-line);
  padding-block-start: var(--public-pad);
}
"""),
    _scope("shop-returns product-onboarding public-library-membership event-venue-guide wellness-visit-planning creative-asset-brief", """
PUBLIC_PAGE [data-section-kind="steps"] > ol { padding-inline-start: 1.6rem; }
PUBLIC_PAGE [data-section-kind="steps"] > ol > li::marker { font-weight: 750; }
PUBLIC_PAGE [data-section-kind="steps"] > ol > li { padding-inline-start: .35rem; }
"""),
    _scope("product-onboarding wellness-visit-planning", """
PUBLIC_PAGE [data-section-kind="steps"] {
  border-block-start: .18rem solid var(--ui-action);
  padding-block-start: var(--public-pad);
}
"""),
    _scope("public-library-membership", """
PUBLIC_PAGE .commerce-library-guide > [data-section-kind="facts"] {
  padding: var(--public-pad);
  border: 1px solid var(--public-line);
  background: var(--public-tint);
}
"""),
    _scope("creative-asset-brief", """
PUBLIC_PAGE [data-section-kind="list"] > ul > li {
  border-inline-start: .15rem solid var(--public-line);
  padding-inline-start: 1rem;
}
"""),
    _scope("community-volunteer nonprofit-volunteer-match nonprofit-partners careers-internship-program", """
PUBLIC_PAGE [data-section-kind="cards"] .catalog-card {
  padding: clamp(.85rem, 1.8vw, 1.4rem);
  border-block-start: .18rem solid var(--ui-action);
  background: var(--public-paper);
}
"""),
    _scope("community-event-detail event-webinar", """
PUBLIC_PAGE .editorial-layout .editorial-stage {
  align-items: center;
  padding: var(--public-pad);
  border-radius: .55rem;
  background: var(--public-tint);
}
@media (max-width: 42rem) {
  PUBLIC_PAGE .editorial-layout .editorial-stage { gap: 1rem; }
}
"""),
    _scope("community-member-profile nonprofit-campaign", """
PUBLIC_PAGE :is([data-section-kind="quote"], [data-section-kind="callout"]) {
  padding: var(--public-pad);
  border-inline-start: .18rem solid var(--ui-action);
  background: var(--public-tint);
}
PUBLIC_PAGE [data-section-kind="stats"] .catalog-grid { border-block: 1px solid var(--public-line); }
"""),
    _scope("recreation-equipment-reserve", """
PUBLIC_PAGE [data-section-kind="cards"] .catalog-card {
  border-block-start: 1px solid var(--public-line);
  padding-block: 1rem;
}
"""),
))

