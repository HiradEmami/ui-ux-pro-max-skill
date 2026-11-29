"""Offline styles for commerce, accounts and transactional catalog templates."""

CSS = """
.catalog-redesign-commerce {
  --commerce-line: color-mix(in srgb, var(--ui-text) 22%, var(--ui-canvas));
  --commerce-control-line: color-mix(in srgb, var(--ui-text) 60%, var(--ui-canvas));
  --commerce-tint: color-mix(in srgb, var(--ui-action) 10%, var(--ui-canvas));
  --commerce-wash: color-mix(in srgb, var(--ui-action) 5%, var(--ui-canvas));
  --commerce-serif: Iowan Old Style, Palatino Linotype, Book Antiqua, Georgia, serif;
  --commerce-gap: var(--presentation-gap, clamp(1.35rem, 3.5vw, 3.75rem));
  --commerce-pad: clamp(1rem, 3vw, 2rem);
  inline-size: min(76rem, 100% - clamp(2rem, 7vw, 6rem));
  gap: var(--commerce-gap);
  padding-block: clamp(1.25rem, 3vw, 2.75rem) clamp(3rem, 7vw, 6rem);
  container: commerce-page / inline-size;
}
.catalog-redesign-commerce .commerce-heading {
  inline-size: auto;
  margin: 0;
  padding: 0;
  border: 0;
}
.catalog-redesign-commerce .commerce-heading h1 {
  max-inline-size: 24ch;
  margin-block: 0 .65rem;
  font-size: clamp(2.15rem, 1.5rem + 3.15vw, 4.5rem);
  line-height: 1.03;
  hyphens: auto;
  text-wrap: balance;
}
.catalog-redesign-commerce .commerce-heading p {
  max-inline-size: 49ch;
  margin-block: .75rem 0;
  font-size: 1.04rem;
}
.commerce-heading .catalog-button { margin-block-start: 1.1rem; }
.catalog-redesign-commerce .catalog-nav {
  display: flex;
  flex-wrap: wrap;
  column-gap: .85rem;
  row-gap: .1rem;
  align-items: center;
  padding-block: .2rem;
  border-block-end: 1px solid var(--commerce-line);
}
.catalog-redesign-commerce .catalog-nav a {
  padding-inline: .25rem;
  text-underline-offset: .24em;
  font-size: .9rem;
}
.catalog-redesign-commerce [data-section-kind]:not([data-preset]) {
  padding: 0;
  border: 0;
  border-radius: 0;
  background: transparent;
  color: inherit;
}
.catalog-redesign-commerce [data-section-kind] > h2 {
  margin-block: 0 .9rem;
  font-size: clamp(1.25rem, 1.1rem + .8vw, 1.85rem);
  line-height: 1.16;
  text-wrap: pretty;
}
.catalog-redesign-commerce .catalog-card {
  padding: 0;
  border: 0;
  border-radius: 0;
  background: transparent;
  color: inherit;
}
.catalog-redesign-commerce .catalog-grid { gap: clamp(.8rem, 2vw, 1.6rem); }
.catalog-redesign-commerce :is(.catalog-facts, .catalog-timeline) { margin-block: 0; }
.catalog-redesign-commerce .catalog-facts > div {
  gap: .9rem;
  border-color: var(--commerce-line);
  padding-block: .74rem;
}
.catalog-redesign-commerce .catalog-form { max-inline-size: 100%; }
.catalog-redesign-commerce .catalog-form > p { margin-block: 0; }
.catalog-redesign-commerce .catalog-form input { min-block-size: 48px; }
.catalog-redesign-commerce .catalog-field :is(input, textarea) {
  border-color: var(--commerce-control-line);
  border-radius: .27rem;
}
.catalog-redesign-commerce .catalog-field [aria-invalid="true"] { border-color: var(--ui-danger); }
.catalog-redesign-commerce .catalog-form button { min-block-size: 48px; }
.catalog-redesign-commerce :is([data-section-kind="steps"], [data-section-kind="navigation"]) > :is(ol,ul) {
  display: grid;
  gap: .75rem;
  margin-block: 0;
  padding-inline-start: 1.4em;
}
.catalog-redesign-commerce :is([data-section-kind="steps"], [data-section-kind="navigation"]) li p {
  margin-block: .15rem 0;
}
.catalog-redesign-commerce .catalog-table table { min-inline-size: 0; }
.catalog-redesign-commerce .catalog-table table:has(thead th:nth-child(5)) { min-inline-size: 34rem; }
.catalog-redesign-commerce :is(th, td) {
  overflow-wrap: break-word;
  border-color: var(--commerce-line);
  padding-inline: clamp(.35rem, 1.5vw, 1rem);
}
.catalog-redesign-commerce th[scope="row"] { min-inline-size: 5rem; }
.catalog-redesign-commerce thead { background: var(--commerce-tint); }
.catalog-redesign-commerce :is(.commerce-extras, .commerce-ordered) {
  display: grid;
  gap: var(--commerce-gap);
}
.catalog-redesign-commerce .commerce-extras {
  border-block-start: 1px solid var(--commerce-line);
  padding-block-start: var(--commerce-pad);
}
.catalog-redesign-commerce [data-section-kind="faq"] details { border-block-end: 1px solid var(--commerce-line); }
.catalog-redesign-commerce [data-section-kind="faq"] summary { font-weight: 650; }
.catalog-redesign-commerce [data-section-kind="faq"] details p { max-inline-size: 68ch; }
.catalog-redesign-commerce [data-section-kind="callout"] .catalog-card {
  border-inline-start: 2px solid var(--commerce-line);
  padding-inline-start: .85rem;
}
.catalog-redesign-commerce [data-section-kind="timeline"] li {
  border-color: var(--commerce-line);
  padding-block: .15rem 1.1rem;
}
.catalog-redesign-commerce [data-section-kind="timeline"] li > p:first-child {
  margin-block: 0 .3rem;
  font-variant-numeric: tabular-nums;
  font-weight: 650;
}
.catalog-redesign-commerce [data-section-kind="timeline"] li:last-child { border-inline-start-color: var(--ui-action); }
.catalog-redesign-commerce :is(.commerce-checkout-heading, .commerce-checkout-grid, .commerce-cart-review,
  .commerce-tracking-cover, .commerce-tracking-log, .commerce-return-guide, .commerce-return-desk,
  .commerce-signup-spread, .commerce-recovery-guide, .commerce-settings-grid, .commerce-invitation-desk,
  .commerce-workshop-desk, .commerce-waitlist-header, .commerce-waiting-options, .commerce-stay-desk,
  .commerce-donation-top, .commerce-donation-account, .commerce-membership-contact, .commerce-orientation-top,
  .commerce-orientation-desk, .commerce-property-brief, .commerce-viewing-appointment, .commerce-reading-spread,
  .commerce-archive-desk, .commerce-permit-preflight, .commerce-permit-desk, .commerce-library-guide,
  .commerce-recreation-desk, .commerce-application-cover, .commerce-application-desk, .commerce-gear-desk,
  .commerce-dock-head, .commerce-dock-desk, .commerce-collection-guide) {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  align-items: start;
  gap: var(--commerce-gap);
}
.catalog-redesign-commerce :is(.commerce-application-guide, .commerce-reading-column, .commerce-return-help,
  .commerce-settings-content, .commerce-settings-rail, .commerce-orientation-note,
  .commerce-stay-estimate, .commerce-dock-notes) {
  display: grid;
  gap: clamp(1.15rem, 2.6vw, 2.15rem);
  min-inline-size: 0;
}

/* Merchandise is presented as a photographic spread with flat item labels. */
.catalog-redesign-commerce:is([data-template-key="shop-catalog"], [data-template-key="shop-product"],
  [data-template-key="shop-collections"]) {
  gap: var(--presentation-gap, clamp(1.45rem, 3vw, 2.8rem));
}
.catalog-redesign-commerce:is([data-template-key="shop-catalog"], [data-template-key="shop-product"],
  [data-template-key="shop-collections"], [data-template-key="public-library-membership"],
  [data-template-key="stay-reservation-request"], [data-template-key="nonprofit-donation"],
  [data-template-key="nonprofit-membership"], [data-template-key="wellness-session-request"],
  [data-template-key="archive-reading-room-booking"]) :is(.commerce-heading h1, h2) {
  font-family: var(--commerce-serif);
  font-weight: 400;
}
.catalog-redesign-commerce[data-template-key="shop-catalog"] .catalog-nav {
  margin-block-end: calc(-1 * clamp(.5rem, 1.2vw, 1.15rem));
  border-block-end: 0;
}
.commerce-storefront {
  display: grid;
  align-items: start;
  gap: var(--commerce-gap);
}
.catalog-redesign-commerce .commerce-storefront > .commerce-heading {
  padding: clamp(1.45rem, 3.15vw, 3.15rem);
  background: var(--commerce-tint);
  border-radius: .7rem;
}
.catalog-redesign-commerce .commerce-storefront .commerce-heading h1 {
  font-size: clamp(2.55rem, 4.6cqi, 4.1rem);
}
.commerce-store-products { display: grid; gap: 1.25rem; min-inline-size: 0; }
.catalog-redesign-commerce [data-section-kind="products"] > h2 {
  margin-block-end: 1.2rem;
  font-size: clamp(1.65rem, 1.15rem + 1.7vw, 2.75rem);
}
.catalog-redesign-commerce [data-section-kind="products"] .catalog-card {
  overflow: visible;
  background: transparent;
}
.catalog-redesign-commerce [data-section-kind="products"] .catalog-raster {
  aspect-ratio: 4 / 3;
  border: 0;
  border-radius: .38rem;
  object-fit: contain;
}
.catalog-redesign-commerce .catalog-product-info { padding: .8rem 0 0; }
.catalog-redesign-commerce [data-section-kind="products"] .catalog-card h3 {
  font-size: 1.05rem;
  font-family: var(--font-body);
}
.catalog-redesign-commerce [data-section-kind="products"] .catalog-price {
  margin-block: .25rem 0;
  font-size: 1.05rem;
}
.commerce-product-stage { display: grid; align-items: start; gap: var(--commerce-gap); }
.commerce-product-stage .discovery-product-summary { min-inline-size: 0; }
.commerce-product-stage .discovery-product-summary > section { margin-block-start: 1.5rem; }
.commerce-product-stage .catalog-photo-gallery {
  grid-template-columns: minmax(0, 1fr);
  gap: .85rem;
}
.catalog-redesign-commerce .commerce-product-stage :is(figure, article) {
  border: 0;
  overflow: visible;
  background: transparent;
  color: inherit;
}
.commerce-product-stage .catalog-raster { border-radius: .35rem; }
.catalog-redesign-commerce .commerce-product-stage figcaption { padding: .6rem 0; }
@container commerce-page (width < 45rem) {
  .commerce-product-stage:has(> [data-section-kind="gallery"]) > .discovery-product-summary {
    display: contents;
  }
  .commerce-product-stage > [data-section-kind="gallery"] { grid-row: 2; }
  .commerce-product-stage:has(> [data-section-kind="gallery"]) > .discovery-product-summary > section {
    grid-row: 3;
    margin-block-start: 0;
  }
}
.commerce-collection-heading {
  padding-block: clamp(1.25rem, 4vw, 3rem) 0;
  border-block-start: 1px solid var(--commerce-line);
}
.commerce-collection-heading .commerce-heading { margin-block-end: 1rem; }
.commerce-collection-spread { background: var(--commerce-wash); padding: var(--commerce-pad); }
.commerce-collection-guide [data-section-kind="cards"] .catalog-grid { grid-template-columns: minmax(0, 1fr); }
.commerce-collection-guide .catalog-card { padding-block: .7rem; border-block-end: 1px solid var(--commerce-line); }
.catalog-redesign-commerce[data-template-key="shop-catalog"] .template-preset-collection-controls {
  align-self: start;
  border-radius: .3rem;
}

/* Review, confirmation and return layouts. */
.commerce-checkout-heading { padding-block-end: 1.15rem; border-block-end: 1px solid var(--commerce-line); }
.commerce-checkout-heading > .checkout-summary-link {
  display: inline-flex;
  align-items: center;
  min-block-size: 44px;
  justify-self: start;
  color: inherit;
  font-weight: 700;
  text-underline-offset: .23em;
}
.catalog-redesign-commerce :is(.commerce-cart-review, .commerce-checkout-grid) > [data-section-kind="order"] {
  padding: var(--commerce-pad);
  border: 1px solid var(--commerce-line);
  border-radius: .4rem;
  background: var(--commerce-wash);
}
.commerce-cart-review .catalog-order dd, .commerce-checkout-grid .catalog-order dd { text-align: end; }
.commerce-cart-review .catalog-order > div:last-child, .commerce-checkout-grid .catalog-order > div:last-child {
  border-block-end: 0;
  font-size: 1.1rem;
}
.commerce-checkout-progress {
  padding: .95rem var(--commerce-pad);
  background: var(--commerce-wash);
  border-block: 1px solid var(--commerce-line);
}
.catalog-redesign-commerce .commerce-checkout-progress h2 { font-size: 1rem; }
.catalog-redesign-commerce .commerce-checkout-progress ol {
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 13rem), 1fr));
  column-gap: 2rem;
  padding-inline-start: 1.2em;
}
.commerce-checkout-progress li::marker { font-weight: 700; }
.commerce-tracking-cover {
  padding: var(--commerce-pad);
  border-inline-start: .4rem solid var(--ui-action);
  background: var(--commerce-wash);
}
.commerce-tracking-cover .catalog-facts { padding-block-end: .05rem; }
.commerce-tracking-log ol { padding-inline-start: .35rem; }
.catalog-redesign-commerce .commerce-tracking-log .catalog-timeline li {
  position: relative;
  padding-inline-start: 1.35rem;
}
.commerce-tracking-log .catalog-timeline li::before {
  content: "";
  position: absolute;
  inset-block-start: .4rem;
  inset-inline-start: -.37rem;
  inline-size: .64rem;
  block-size: .64rem;
  border: 2px solid var(--ui-action);
  border-radius: 50%;
  background: var(--ui-canvas);
}
.commerce-return-guide {
  padding: var(--commerce-pad);
  background: var(--commerce-tint);
  border-radius: .4rem;
}
.commerce-return-desk { padding-inline: clamp(0rem, 2vw - .75rem, 1rem); }
.catalog-redesign-commerce .commerce-return-guide ol { list-style-type: decimal-leading-zero; }

/* Authentication and profile tools. */
.catalog-redesign-commerce[data-template-key="account-sign-in"] { inline-size: min(100% - 2rem, 40rem); }
.commerce-signin {
  padding: clamp(1.1rem, 5vw, 3rem);
  border: 1px solid var(--commerce-line);
  border-block-start: .35rem solid var(--ui-action);
  border-radius: .4rem;
  background: var(--commerce-wash);
}
.commerce-signin .commerce-heading { padding-block-end: 1rem; border-block-end: 1px solid var(--commerce-line); }
.commerce-signin > section { margin-block-start: 1.25rem; }
.catalog-redesign-commerce .commerce-signin .commerce-heading h1 { font-size: clamp(2rem, 1.55rem + 2vw, 3.5rem); }
.commerce-signin .catalog-form button { inline-size: 100%; }
.commerce-signin-help { padding-inline: .3rem; }
.commerce-signin-help .catalog-nav { margin-block-start: 1rem; }
.commerce-signup-spread { border: 1px solid var(--commerce-line); }
.commerce-signup-intro { padding: var(--commerce-pad); }
.commerce-signup-intro > section { margin-block-start: 1.85rem; }
.commerce-signup-intro .catalog-grid article { border-block-start: 1px solid var(--commerce-line); padding-block-start: .6rem; }
.catalog-redesign-commerce .commerce-signup-spread > section {
  padding: var(--commerce-pad);
  background: var(--commerce-wash);
}
.commerce-signup-next > section + section { margin-block-start: 1.5rem; }
.commerce-recovery-start {
  inline-size: min(100%, 42rem);
  justify-self: center;
  padding-block-end: var(--commerce-pad);
  border-block-end: 1px solid var(--commerce-line);
}
.catalog-redesign-commerce .commerce-recovery-start > section {
  margin-block-start: 1.4rem;
  padding: var(--commerce-pad);
  background: var(--commerce-wash);
}
.commerce-recovery-guide { max-inline-size: 58rem; margin-inline: auto; }
.commerce-settings-rail {
  padding: 1rem;
  border-inline-start: .2rem solid var(--ui-action);
  background: var(--commerce-wash);
}
.commerce-settings-content { padding-block-start: .2rem; }
.commerce-settings-content .commerce-heading { padding-block-end: 1rem; border-block-end: 1px solid var(--commerce-line); }
.catalog-redesign-commerce .commerce-settings-rail h2 { font-size: 1.1rem; }
.catalog-redesign-commerce .commerce-settings-rail .catalog-nav { padding-block: 0 .75rem; }
.commerce-access-table { padding-block-end: 1.25rem; border-block-end: 1px solid var(--commerce-line); }
.catalog-redesign-commerce .commerce-invitation-desk > [data-section-kind="form"] {
  padding: var(--commerce-pad);
  background: var(--commerce-wash);
  border-radius: .4rem;
}

/* Registrations, contributions, availability and application workflows. */
.commerce-ticket {
  padding: var(--commerce-pad);
  border: 1px solid var(--commerce-line);
  border-radius: .65rem;
  background: var(--commerce-tint);
}
.catalog-redesign-commerce .commerce-ticket > section {
  margin-block-start: 1.5rem;
  padding-block-start: 1.2rem;
  border-block-start: 1px dashed var(--commerce-line);
}
.catalog-redesign-commerce .commerce-ticket .catalog-facts > div { gap: .55rem; }
.commerce-workshop-desk > [data-section-kind="form"] { margin-block-start: .2rem; }
.commerce-waitlist-header {
  align-items: end;
  padding-block-end: 1.15rem;
  border-block-end: 1px solid var(--commerce-line);
}
.catalog-redesign-commerce .commerce-waitlist-form {
  inline-size: min(100%, 42rem);
  justify-self: center;
  padding: var(--commerce-pad);
  border: 1px solid var(--commerce-line);
  border-radius: .4rem;
}
.commerce-stay-heading {
  padding: var(--commerce-pad);
  background: var(--commerce-tint);
  border-radius: .55rem;
}
.catalog-redesign-commerce .commerce-stay-heading .catalog-nav { margin-block-start: 1rem; border: 0; }
.catalog-redesign-commerce .commerce-stay-estimate > [data-section-kind="order"] {
  padding: var(--commerce-pad);
  border-block-start: .25rem solid var(--ui-action);
  background: var(--commerce-wash);
}
.commerce-donation-appeal {
  padding: var(--commerce-pad);
  background: var(--commerce-tint);
  border-start-end-radius: .75rem;
  border-end-end-radius: .75rem;
  border-inline-start: .35rem solid var(--ui-action);
}
.commerce-donation-appeal > section { margin-block-start: 1.6rem; }
.commerce-donation-top > [data-section-kind="form"] { margin-block-start: .75rem; }
.commerce-donation-account { padding-block-start: var(--commerce-pad); border-block-start: 1px solid var(--commerce-line); }
.commerce-membership-heading .commerce-heading { text-align: center; }
.commerce-membership-heading :is(h1, p) { margin-inline: auto; }
.commerce-membership-plans { padding: var(--commerce-pad); background: var(--commerce-wash); }
.catalog-redesign-commerce .commerce-membership-plans .catalog-card {
  min-block-size: 100%;
  padding: var(--commerce-pad);
  border: 1px solid var(--commerce-line);
  border-radius: .27rem;
  background: var(--ui-canvas);
}
.commerce-membership-contact [data-section-kind="quote"] {
  align-self: center;
}
.commerce-membership-contact figure { margin-inline: 0; }
.commerce-membership-contact blockquote {
  font-family: var(--commerce-serif);
  font-size: clamp(1.22rem, 1rem + .8vw, 1.9rem);
}
.commerce-orientation-top { border-block-end: 1px solid var(--commerce-line); padding-block-end: var(--commerce-pad); }
.catalog-redesign-commerce .commerce-orientation-desk > [data-section-kind="form"] {
  padding: var(--commerce-pad);
  background: var(--commerce-wash);
  border-radius: .65rem;
}
.commerce-property-brief {
  padding: var(--commerce-pad);
  border: 1px solid var(--commerce-line);
  border-inline-start: .4rem solid var(--ui-action);
}
.commerce-viewing-appointment > [data-section-kind="timeline"] { align-self: center; }
.commerce-reading-spread {
  padding-block-end: var(--commerce-pad);
  border-block-end: 1px solid var(--commerce-line);
}
.commerce-reading-column { padding-inline-start: 1rem; border-inline-start: 1px solid var(--commerce-line); }
.commerce-permit-heading {
  padding: var(--commerce-pad);
  border-block-start: .35rem solid var(--ui-action);
  background: var(--commerce-wash);
}
.catalog-redesign-commerce .commerce-permit-preflight > [data-section-kind="order"] {
  padding: var(--commerce-pad);
  background: var(--commerce-tint);
}
.commerce-permit-desk { border-block-start: 1px solid var(--commerce-line); padding-block-start: var(--commerce-pad); }
.commerce-library-cover {
  padding: var(--commerce-pad);
  border: 1px solid var(--commerce-line);
  border-radius: .55rem;
  background: var(--commerce-tint);
}
.commerce-library-cover > section { margin-block-start: clamp(1rem, 2vw, 2rem); }
.catalog-redesign-commerce .commerce-library-cover .catalog-facts {
  display: grid;
  gap: 1rem;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 10.5rem), 1fr));
}
.catalog-redesign-commerce .commerce-library-cover .catalog-facts > div {
  display: block;
  padding-block: .55rem 0;
  border-block-start: 1px solid var(--commerce-line);
  border-block-end: 0;
}
.commerce-library-cover .catalog-facts dd { margin-block-start: .3rem; font-weight: 700; }
.commerce-recreation-banner {
  padding: var(--commerce-pad);
  background: var(--commerce-tint);
  border-radius: .55rem .55rem 0 0;
}
.commerce-recreation-banner .catalog-nav { margin-block-start: 1rem; }
.commerce-recreation-agenda { padding-block-end: .75rem; border-block-end: 1px solid var(--commerce-line); }
.commerce-application-cover { border-block-end: 1px solid var(--commerce-line); padding-block-end: var(--commerce-pad); }
.commerce-application-cover > [data-section-kind="facts"] { align-self: end; }
.commerce-application-desk { padding-block-start: .25rem; }
.commerce-application-guide { padding-inline-start: 1rem; border-inline-start: 1px solid var(--commerce-line); }
.commerce-gear-inventory {
  padding: var(--commerce-pad);
  background: var(--commerce-tint);
  border-radius: .35rem;
}
.commerce-gear-inventory > section { margin-block-start: 1.5rem; }
.catalog-redesign-commerce .commerce-gear-inventory .catalog-card {
  padding: .8rem;
  border: 1px solid var(--commerce-line);
  background: var(--ui-canvas);
}
.commerce-dock-head {
  padding-block-start: 1rem;
  border-block-start: 2px solid var(--ui-text);
}
.catalog-redesign-commerce .commerce-dock-head > [data-section-kind="facts"] {
  padding-inline-start: 1rem;
  border-inline-start: 2px solid var(--commerce-line);
}
.commerce-dock-schedule thead { font-variant-numeric: tabular-nums; }

@container commerce-page (min-width: 45rem) {
  .commerce-storefront:has(.commerce-store-products) {
    grid-template-columns: minmax(0, .9fr) minmax(0, 1.65fr);
  }
  .commerce-store-products .catalog-grid--products:has(> :nth-child(3 of :not([hidden]))):not(:has(> :nth-child(4 of :not([hidden])))) {
    grid-template-columns: minmax(0, 1.7fr) minmax(0, 1fr);
    align-items: start;
  }
  .commerce-store-products .catalog-grid--products:has(> :nth-child(3 of :not([hidden]))):not(:has(> :nth-child(4 of :not([hidden]))))
    > :nth-child(1 of :not([hidden])) {
    grid-row: span 2;
  }
  .commerce-product-stage:has(> section) { grid-template-columns: minmax(0, 1.3fr) minmax(0, 1fr); }
  .commerce-product-stage > section { grid-column: 1; grid-row: 1; }
  .commerce-product-stage:has(> section) .discovery-product-summary { grid-column: 2; grid-row: 1; }
  .commerce-product-stage .catalog-photo-gallery { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .commerce-product-stage .catalog-photo-gallery > :first-child { grid-column: 1 / -1; }
  .catalog-redesign-commerce :is(.commerce-checkout-grid, .commerce-cart-review, .commerce-tracking-log,
    .commerce-return-desk, .commerce-waitlist-header, .commerce-stay-desk, .commerce-property-brief,
    .commerce-reading-spread, .commerce-archive-desk, .commerce-permit-preflight, .commerce-permit-desk,
    .commerce-recreation-desk, .commerce-application-cover, .commerce-application-desk,
    .commerce-dock-head, .commerce-dock-desk):has(> :nth-child(2)) {
    grid-template-columns: minmax(0, 1.6fr) minmax(0, 1fr);
  }
  .catalog-redesign-commerce :is(.commerce-tracking-cover, .commerce-return-guide, .commerce-signup-spread,
    .commerce-recovery-guide, .commerce-invitation-desk, .commerce-workshop-desk, .commerce-waiting-options,
    .commerce-donation-top, .commerce-donation-account, .commerce-membership-contact, .commerce-orientation-top,
    .commerce-orientation-desk, .commerce-viewing-appointment, .commerce-library-guide,
    .commerce-gear-desk, .commerce-collection-guide):has(> :nth-child(2)) {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
  .commerce-collection-guide { grid-template-columns: minmax(0, 1.6fr) minmax(0, 1fr); }
  .catalog-redesign-commerce .commerce-checkout-heading { grid-template-columns: minmax(0, 1fr) auto; align-items: end; }
  .commerce-stay-desk .catalog-field-group, .commerce-checkout-grid .catalog-field-group {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
  .commerce-stay-desk .catalog-field:has(textarea), .commerce-checkout-grid .catalog-field:has(textarea) { grid-column: 1 / -1; }
  .catalog-redesign-commerce .commerce-settings-grid:has(> :nth-child(2)) {
    grid-template-columns: minmax(0, .8fr) minmax(0, 1.65fr);
  }
  .commerce-settings-grid:has(> .commerce-settings-rail) .commerce-settings-content { grid-column: 2; grid-row: 1; }
  .commerce-settings-grid .commerce-settings-rail { grid-column: 1; grid-row: 1; }
}

@media (max-width: 29rem) {
  .catalog-redesign-commerce :is([data-section-kind="products"], .commerce-membership-plans) .catalog-grid {
    grid-template-columns: minmax(0, 1fr);
  }
}
"""
