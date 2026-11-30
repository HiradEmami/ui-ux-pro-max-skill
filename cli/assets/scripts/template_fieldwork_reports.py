"""Default page compositions for publications, public guides, and reports."""

KEYS = frozenset({
    "product-delivery-catalog",
    "content",
    "publish-newsroom",
    "publish-documentation",
    "publish-case-study",
    "publish-changelog",
    "publish-portfolio",
    "support-return-guide",
    "education-program-finder",
    "education-course-detail",
    "education-lesson",
    "education-cohort-calendar",
    "education-research-guide",
    "careers-interview-prep",
    "public-roadwork-notice",
    "stay-guest-guide",
    "nonprofit-impact-report",
    "property-move-in-guide",
    "research-paper",
    "research-dataset",
    "research-method-protocol",
    "research-lab-profile",
    "research-field-log",
    "library-catalog-record",
    "museum-exhibit-guide",
    "archive-finding-aid",
    "archive-reading-room-booking",
    "museum-conservation-case",
    "archive-digitization-guide",
    "environment-watershed-report",
    "environment-restoration-plan",
    "environment-energy-inventory",
    "environment-habitat-observations",
    "environment-compost-guide",
    "media-screening-guide",
    "media-podcast-episode",
    "media-release-calendar",
    "media-watchlist",
    "media-broadcast-guide",
    "media-game-discovery",
    "creative-case-study",
    "creative-exhibition-archive",
    "transit-route-timetable",
    "transit-service-advisory",
    "transit-trip-plan",
    "transit-station-guide",
    "transit-fares-pass",
    "recreation-campground-map",
    "dev-report-owner-weekly",
    "dev-report-scope-change",
    "dev-report-evidence-index",
    "dev-report-cycle-retro",
    "dev-report-effort-budget",
    "dev-report-backlog-reconciliation",
    "delivery-receipt",
    "delivery-product-acceptance",
})

CSS = """
.catalog-page[data-fieldwork-page],
.product-delivery-book[data-fieldwork-page],
.content-specimen[data-fieldwork-page] {
  --fieldwork-reading-face: Georgia, Cambria, 'Times New Roman', serif;
  --fieldwork-reading-tint: color-mix(in srgb, var(--color-card) 95%, var(--color-foreground));
  --fieldwork-reading-rule: color-mix(in srgb, var(--color-border) 78%, var(--color-foreground));
  --fieldwork-reading-accent: color-mix(in srgb, var(--color-card) 89%, var(--color-primary));
  --fieldwork-reading-inset: clamp(1rem, 3vw, 2.4rem);
}

[data-fieldwork-page]:dir(rtl):not(:lang(en)) {
  --fieldwork-reading-face: var(--font-heading, system-ui);
}

[data-fieldwork-page] :is(.report-design, .editorial-layout, .product-delivery-book, .content-specimen),
[data-fieldwork-page]:is(.product-delivery-book, .content-specimen) {
  min-inline-size: 0;
}

[data-fieldwork-page] :is(.report-masthead, .editorial-header, .book-cover) h1 {
  overflow-wrap: break-word;
  word-break: normal;
  hyphens: manual;
  text-wrap: balance;
}

[data-fieldwork-page] :is(.report-design, .editorial-layout, .book-pages) :where(a, h2, h3) {
  overflow-wrap: anywhere;
}

[data-fieldwork-page] :is(.report-design, .editorial-layout) a:not(.catalog-button, .report-action, .weekly-report-action) {
  text-underline-offset: .18em;
}

[data-fieldwork-page] :is(.report-design, .editorial-layout) section:target {
  outline: 2px solid var(--ui-focus, var(--color-primary));
  outline-offset: .16rem;
}

/* Editorial entry points and the delivery book */

[data-fieldwork-page="product-delivery-catalog"] .book-cover {
  padding: clamp(1.25rem, 6vw, 4.5rem);
  background: var(--fieldwork-reading-tint);
  color: var(--color-foreground);
}

[data-fieldwork-page="product-delivery-catalog"] .book-cover h1 {
  max-inline-size: 17ch;
  font-family: var(--fieldwork-reading-face);
  font-size: clamp(2.25rem, 1.1rem + 4vw, 5rem);
  font-weight: 500;
  line-height: 1.04;
}

[data-fieldwork-page="product-delivery-catalog"] .book-cover:not(:has(.book-cover-image)) > [dir="auto"]:not(h1) {
  max-inline-size: 51ch;
  line-height: 1.6;
}

[data-fieldwork-page="product-delivery-catalog"] .book-sheet .book-meta {
  text-transform: none;
  letter-spacing: normal;
}

[data-fieldwork-page="product-delivery-catalog"] :is(.book-cover-image, .book-cover-copy) {
  min-inline-size: 0;
}

[data-fieldwork-page="content"] .content-featured {
  padding: clamp(1.15rem, 4.6vw, 3.4rem);
  border-radius: .15rem;
  border-color: var(--fieldwork-reading-rule);
  background: var(--fieldwork-reading-tint);
}

[data-fieldwork-page="content"] :is(h1, h2) {
  font-family: var(--fieldwork-reading-face);
  overflow-wrap: break-word;
  text-wrap: balance;
}

[data-fieldwork-page="content"] > header {
  border-block: 3px double var(--fieldwork-reading-rule);
}

[data-fieldwork-page="content"] .content-card {
  border-block-start-color: var(--fieldwork-reading-rule);
}

[data-fieldwork-page="publish-newsroom"] .editorial-layout .editorial-header {
  padding-block: clamp(1.4rem, 5vw, 3.5rem);
  border-block: 3px double var(--fieldwork-reading-rule);
  background: transparent;
}

[data-fieldwork-page="publish-newsroom"] :is(.editorial-header h1, [data-section-kind="articles"] h3) {
  font-family: var(--fieldwork-reading-face);
}

[data-fieldwork-page="publish-newsroom"] .editorial-layout .editorial-flow > [data-section-kind="callout"] {
  padding: var(--fieldwork-reading-inset);
  background: var(--fieldwork-reading-tint);
}

[data-fieldwork-page="publish-changelog"] .editorial-layout .editorial-header {
  padding-block: clamp(.75rem, 2vw, 1.5rem);
  border-block-start: 0;
  border-block-end: 3px solid var(--fieldwork-reading-rule);
  background: transparent;
}

[data-fieldwork-page="publish-changelog"] .catalog-timeline li {
  border-inline-start-color: var(--fieldwork-reading-rule);
}

:is([data-fieldwork-page="publish-case-study"], [data-fieldwork-page="creative-case-study"])
  :is(.editorial-header h1, blockquote) {
  font-family: var(--fieldwork-reading-face);
}

[data-fieldwork-page="creative-case-study"] .editorial-layout :is([data-section-kind="facts"], [data-section-kind="quote"]) {
  padding: var(--fieldwork-reading-inset);
  border-radius: 0;
  background: var(--fieldwork-reading-tint);
}

:is([data-fieldwork-page="publish-portfolio"], [data-fieldwork-page="creative-exhibition-archive"])
  .editorial-layout .editorial-header {
  padding-block: clamp(1.5rem, 4.5vw, 3.5rem);
  border-block: 1px solid var(--fieldwork-reading-rule);
  background: none;
}

[data-fieldwork-page="creative-exhibition-archive"] .editorial-layout .catalog-photo-gallery .catalog-raster {
  aspect-ratio: 4 / 5;
  object-fit: contain;
  background: var(--fieldwork-reading-tint);
}

/* Task-first guides, course material, and schedules */

:is([data-fieldwork-page="publish-documentation"], [data-fieldwork-page="education-research-guide"],
  [data-fieldwork-page="stay-guest-guide"]) .editorial-layout .catalog-nav a {
  min-block-size: 44px;
}

[data-fieldwork-page="publish-documentation"] .editorial-layout [data-section-kind="navigation"] {
  border-block-start: .18rem solid var(--color-primary);
}

[data-fieldwork-page="publish-documentation"] .editorial-layout .catalog-nav a {
  padding-inline: .7rem;
}

[data-fieldwork-page="education-research-guide"] .editorial-layout [data-section-kind="navigation"] {
  padding: var(--fieldwork-reading-inset);
  background: var(--fieldwork-reading-accent);
}

[data-fieldwork-page="stay-guest-guide"] .editorial-layout [data-section-kind="facts"] {
  padding: var(--fieldwork-reading-inset);
  background: var(--fieldwork-reading-tint);
}

:is([data-fieldwork-page="support-return-guide"], [data-fieldwork-page="education-course-detail"],
  [data-fieldwork-page="property-move-in-guide"], [data-fieldwork-page="archive-digitization-guide"])
  [data-section-kind="steps"] > ol {
  max-inline-size: 70ch;
}

[data-fieldwork-page="support-return-guide"] .editorial-layout [data-section-kind="facts"] {
  border: 1px solid var(--fieldwork-reading-rule);
  padding: var(--fieldwork-reading-inset);
}

[data-fieldwork-page="education-program-finder"] .editorial-layout [data-section-kind="cards"] .catalog-card {
  border-block-start: 3px solid var(--color-primary);
  box-shadow: none;
  background: var(--fieldwork-reading-tint);
}

[data-fieldwork-page="education-course-detail"] .editorial-layout [data-section-kind="steps"] {
  border-inline-start: 3px solid var(--color-primary);
  padding-inline-start: var(--fieldwork-reading-inset);
}

[data-fieldwork-page="education-lesson"] .editorial-layout [data-section-kind="articles"] :is(h2, h3) {
  font-family: var(--fieldwork-reading-face);
  line-height: 1.2;
}

[data-fieldwork-page="education-lesson"] .editorial-layout [data-section-kind="steps"] {
  padding: var(--fieldwork-reading-inset);
  border: 1px solid var(--fieldwork-reading-rule);
  background: var(--fieldwork-reading-tint);
}

:is([data-fieldwork-page="education-cohort-calendar"], [data-fieldwork-page="media-release-calendar"],
  [data-fieldwork-page="transit-route-timetable"], [data-fieldwork-page="archive-reading-room-booking"])
  .catalog-table-region td {
  font-variant-numeric: tabular-nums;
}

[data-fieldwork-page="education-cohort-calendar"] .editorial-layout .catalog-table-region {
  border-block-start: 3px solid var(--color-primary);
}

[data-fieldwork-page="media-release-calendar"] .editorial-layout .catalog-table-region {
  border-block: 2px solid var(--fieldwork-reading-rule);
}

[data-fieldwork-page="careers-interview-prep"] .editorial-layout [data-section-kind="timeline"] {
  padding: var(--fieldwork-reading-inset);
  background: var(--fieldwork-reading-tint);
}

[data-fieldwork-page="public-roadwork-notice"] .editorial-layout [data-section-kind="callout"] {
  border: 1px solid var(--fieldwork-reading-rule);
  border-inline-start: .35rem solid var(--color-primary);
  border-radius: 0;
  background: var(--fieldwork-reading-accent);
}

/* Library and environmental material */

[data-fieldwork-page="nonprofit-impact-report"] .report-design [data-section-kind="stats"] .catalog-stat {
  padding: var(--fieldwork-reading-inset);
  border-block: 1px solid var(--fieldwork-reading-rule);
  background: var(--fieldwork-reading-tint);
}

[data-fieldwork-page="nonprofit-impact-report"] .report-design [data-section-kind="stats"] dd {
  font-family: var(--fieldwork-reading-face);
  font-weight: 500;
}

[data-fieldwork-page="property-move-in-guide"] .report-design [data-section-kind="steps"] {
  padding: var(--fieldwork-reading-inset);
  background: var(--fieldwork-reading-tint);
}

[data-fieldwork-page="research-paper"] .report-design .report-masthead {
  padding-inline: var(--fieldwork-reading-inset);
  background: var(--fieldwork-reading-tint);
}

[data-fieldwork-page="research-paper"] .report-design .report-companion {
  padding-inline-start: clamp(.65rem, 2.25vw, 1.5rem);
  border-inline-start: 1px solid var(--fieldwork-reading-rule);
}

[data-fieldwork-page="research-dataset"] .report-design [data-section-kind="facts"] {
  padding: var(--fieldwork-reading-inset);
  border: 1px solid var(--fieldwork-reading-rule);
}

[data-fieldwork-page="research-method-protocol"] .report-design [data-section-kind="list"] {
  padding: var(--fieldwork-reading-inset);
  background: var(--fieldwork-reading-accent);
}

[data-fieldwork-page="research-lab-profile"] .report-design .report-primary .catalog-grid {
  gap: 0 clamp(1rem, 3vw, 2rem);
}

[data-fieldwork-page="research-lab-profile"] .report-design .report-primary .catalog-card {
  padding-block: clamp(1rem, 2.5vw, 1.75rem);
}

[data-fieldwork-page="research-field-log"] .report-design :is(.report-masthead h1, .catalog-timeline h3) {
  font-family: var(--fieldwork-reading-face);
}

[data-fieldwork-page="environment-habitat-observations"] .report-design .report-opening .report-companion {
  padding: var(--fieldwork-reading-inset);
  background: var(--fieldwork-reading-tint);
}

[data-fieldwork-page="library-catalog-record"] .report-design [data-section-kind="facts"] {
  border-block: 1px solid var(--fieldwork-reading-rule);
  padding: var(--fieldwork-reading-inset);
  background: var(--fieldwork-reading-tint);
}

[data-fieldwork-page="library-catalog-record"] .report-design .report-masthead h1 {
  font-family: var(--fieldwork-reading-face);
  font-weight: 500;
}

[data-fieldwork-page="museum-exhibit-guide"] .report-design .report-primary .catalog-photo-gallery
  > :first-child .catalog-raster {
  aspect-ratio: 16 / 9;
  object-fit: contain;
}

[data-fieldwork-page="museum-exhibit-guide"] .report-design .report-primary .catalog-photo-gallery > article {
  padding: var(--fieldwork-reading-inset);
  background: var(--fieldwork-reading-tint);
}

[data-fieldwork-page="archive-finding-aid"] .report-design .report-companion {
  padding: var(--fieldwork-reading-inset);
  background: var(--fieldwork-reading-tint);
}

[data-fieldwork-page="archive-reading-room-booking"] :is([data-section-kind="table"], [data-section-kind="form"]) {
  border-block-start: 3px solid var(--color-primary);
}

[data-fieldwork-page="museum-conservation-case"] .report-design .report-opening {
  padding-block: clamp(1rem, 3vw, 2.25rem);
  padding-inline: var(--fieldwork-reading-inset);
  background: var(--fieldwork-reading-tint);
}

[data-fieldwork-page="archive-digitization-guide"] .report-design [data-section-kind="table"] thead {
  border-block-end: .18rem solid var(--fieldwork-reading-rule);
}

[data-fieldwork-page="environment-watershed-report"] .report-design .report-primary .catalog-table {
  border-block: .2rem solid var(--fieldwork-reading-rule);
}

[data-fieldwork-page="environment-energy-inventory"] .report-design .report-companion {
  padding: var(--fieldwork-reading-inset);
  background: var(--fieldwork-reading-accent);
}

[data-fieldwork-page="environment-restoration-plan"] .report-design [data-section-kind="list"] > ul {
  list-style: square;
  padding-inline-start: 1.25rem;
}

[data-fieldwork-page="environment-compost-guide"] .report-design .report-primary [data-section-kind="navigation"] {
  border-block: .18rem solid var(--fieldwork-reading-rule);
  padding-block: var(--fieldwork-reading-inset);
}

/* Media, transit, and recreation */

[data-fieldwork-page="media-screening-guide"] .editorial-layout .catalog-photo-gallery .catalog-raster {
  aspect-ratio: 16 / 9;
}

[data-fieldwork-page="media-podcast-episode"] .editorial-layout [data-section-kind="quote"] {
  padding-inline-start: var(--fieldwork-reading-inset);
  border-inline-start: .2rem solid var(--color-primary);
}

[data-fieldwork-page="media-watchlist"] .editorial-layout [data-section-kind="cards"] .catalog-card {
  border-block-start: 2px solid var(--fieldwork-reading-rule);
  border-radius: 0;
  background: var(--fieldwork-reading-tint);
}

[data-fieldwork-page="media-broadcast-guide"] .editorial-layout .editorial-stage > [data-section-kind="timeline"] {
  padding: var(--fieldwork-reading-inset);
  background: var(--fieldwork-reading-accent);
}

[data-fieldwork-page="media-game-discovery"] .editorial-layout .catalog-grid--products .catalog-card {
  border: 1px solid var(--fieldwork-reading-rule);
  box-shadow: none;
}

[data-fieldwork-page="transit-route-timetable"] .report-design .report-primary .catalog-table {
  border-block: .2rem solid var(--fieldwork-reading-rule);
}

[data-fieldwork-page="transit-route-timetable"] .report-design .report-primary .catalog-table th[scope="row"] {
  font-weight: 750;
}

[data-fieldwork-page="transit-service-advisory"] .report-design .report-primary [data-section-kind="callout"] {
  border: 1px solid var(--fieldwork-reading-rule);
  border-inline-start: .35rem solid var(--color-primary);
  border-radius: 0;
}

[data-fieldwork-page="transit-trip-plan"] .report-design [data-section-kind="form"] {
  padding: var(--fieldwork-reading-inset);
  border: 1px solid var(--fieldwork-reading-rule);
  background: var(--fieldwork-reading-tint);
}

[data-fieldwork-page="transit-station-guide"] .report-design [data-section-kind="navigation"] {
  padding: var(--fieldwork-reading-inset);
  background: var(--fieldwork-reading-accent);
}

[data-fieldwork-page="transit-fares-pass"] .report-design .report-primary [data-section-kind="pricing"] {
  border-block-start: .2rem solid var(--color-primary);
}

[data-fieldwork-page="recreation-campground-map"] .report-design [data-section-kind="gallery"] .catalog-raster {
  aspect-ratio: 4 / 3;
  object-fit: contain;
  background: var(--fieldwork-reading-tint);
}

/* Decisions, closeout, and evidence */

[data-fieldwork-page="dev-report-owner-weekly"] .report-design .report-primary {
  border-inline-start: .3rem solid var(--color-primary);
}

[data-fieldwork-page="dev-report-scope-change"] .report-design .report-primary [data-section-kind="facts"] {
  padding: var(--fieldwork-reading-inset);
  border-inline-start: .25rem solid var(--color-primary);
  background: var(--fieldwork-reading-tint);
}

[data-fieldwork-page="dev-report-evidence-index"] .report-design .report-primary .catalog-table {
  border-block: .18rem solid var(--fieldwork-reading-rule);
}

[data-fieldwork-page="dev-report-cycle-retro"] .report-design .report-primary [data-section-kind="quote"] {
  padding: var(--fieldwork-reading-inset);
  background: var(--fieldwork-reading-tint);
}

[data-fieldwork-page="dev-report-effort-budget"] .report-design .catalog-order {
  margin-block-end: 0;
  padding: var(--fieldwork-reading-inset);
  background: var(--fieldwork-reading-tint);
}

[data-fieldwork-page="dev-report-backlog-reconciliation"] .report-design .report-primary .catalog-table thead {
  border-block-end: .2rem solid var(--color-primary);
}

[data-fieldwork-page="delivery-receipt"] .report-design .report-primary [data-section-kind="facts"] {
  padding: var(--fieldwork-reading-inset);
  border-block: 3px double var(--fieldwork-reading-rule);
  background: var(--fieldwork-reading-tint);
}

[data-fieldwork-page="delivery-product-acceptance"] .report-design [data-section-kind="callout"] {
  padding: var(--fieldwork-reading-inset);
  border-inline-start: .25rem solid var(--color-primary);
  background: var(--fieldwork-reading-accent);
}

@media (min-width: 48rem) {
  [data-fieldwork-page="product-delivery-catalog"] .book-cover:has(.book-cover-image) {
    display: grid;
    grid-template-columns: minmax(0, 1.12fr) minmax(0, 1fr);
    align-items: center;
    gap: var(--fieldwork-reading-inset);
  }

  [data-fieldwork-page="product-delivery-catalog"] .book-cover-image { margin: 0; }
  [data-fieldwork-page="product-delivery-catalog"] .book-cover-image img { aspect-ratio: 4 / 5; }

  [data-fieldwork-page="publish-newsroom"] .editorial-layout .editorial-flow {
    display: grid;
    grid-template-columns: minmax(0, 2fr) minmax(14rem, 1fr);
    align-items: start;
  }

  [data-fieldwork-page="publish-newsroom"] .editorial-layout .editorial-flow > [data-section-kind="articles"] {
    grid-row: span 2;
  }

  [data-fieldwork-page="research-lab-profile"] .report-design .report-primary .catalog-grid {
    grid-template-columns: repeat(auto-fit, minmax(min(15rem, 100%), 1fr));
  }
}

@media (min-width: 62rem) {
  [data-fieldwork-page="media-broadcast-guide"] .editorial-layout .editorial-stage {
    grid-template-columns: minmax(0, 1.18fr) minmax(0, 1fr);
  }

  [data-fieldwork-page="media-broadcast-guide"] .editorial-layout .editorial-header h1 {
    max-inline-size: 18ch;
    font-size: clamp(2.5rem, 3.6vw, 3.6rem);
  }
}

@media (max-width: 47.99rem) {
  [data-fieldwork-page="product-delivery-catalog"] .book-cover-image img { aspect-ratio: 4 / 3; }
}

@media screen and (max-width: 24rem) {
  [data-fieldwork-page="research-paper"] .report-design .report-masthead {
    grid-template-columns: minmax(0, 1fr);
  }

  [data-fieldwork-page="research-paper"] .report-design .report-masthead h1 {
    min-inline-size: 0;
    font-size: clamp(1.85rem, 9.35vw, 2.25rem);
  }
}

@media print {
  [data-fieldwork-page] :is(.report-design, .editorial-layout) {
    --fieldwork-reading-tint: white;
    --fieldwork-reading-accent: white;
    --fieldwork-reading-rule: #777;
  }

  [data-fieldwork-page] :is(.report-design, .editorial-layout) :is(th, td, .catalog-card, .catalog-stat) {
    break-inside: avoid;
  }

  [data-fieldwork-page] :is(.report-design, .editorial-layout) .catalog-table {
    overflow: visible;
  }

  [data-fieldwork-page] :is(.report-design, .editorial-layout) .catalog-table table {
    min-inline-size: 0;
  }

  [data-fieldwork-page="product-delivery-catalog"] .book-cover {
    display: block;
    padding: 0;
    background: none;
    color: black;
  }
}
"""
