"""Local CSS for the report, reference, and practical guide layouts."""

CSS = """
.catalog-page.catalog-redesign-reports {
  --report-pad: clamp(1.05rem, 2.75vw, 2.5rem);
  --report-gap: clamp(1rem, 2.5vw, 2.15rem);
  --report-wash: color-mix(in srgb, var(--color-background) 93%, var(--color-primary));
  --report-leaf: color-mix(in srgb, var(--color-card) 95%, var(--color-primary));
  --report-rule: color-mix(in srgb, var(--color-border) 72%, var(--color-foreground));
  --report-serif: Georgia, Cambria, 'Times New Roman', serif;
  --report-mono: 'Cascadia Mono', Consolas, monospace;
  display: block;
  inline-size: min(calc(100% - clamp(1.5rem, 6vw, 6rem)), 77rem);
  max-inline-size: none;
  margin-inline: auto;
  padding-block: clamp(1.2rem, 3vw, 3.15rem) clamp(2rem, 6vw, 6rem);
}
.catalog-redesign-reports:dir(rtl):not(:lang(en)) { --report-serif: var(--font-heading, system-ui); }
.catalog-redesign-reports .report-design,
.catalog-redesign-reports .report-opening,
.catalog-redesign-reports .report-briefing,
.catalog-redesign-reports .report-reading,
.catalog-redesign-reports .report-reference,
.catalog-redesign-reports .report-property-stage,
.catalog-redesign-reports :is(.report-primary, .report-companion, .report-metrics, .report-continuation) {
  display: grid;
  gap: var(--report-gap);
  min-inline-size: 0;
  align-items: start;
  align-content: start;
}
.catalog-redesign-reports .report-design { margin-block: .3rem var(--report-gap); }
.catalog-redesign-reports .report-masthead {
  box-sizing: border-box;
  display: grid;
  justify-items: start;
  gap: .8rem;
  inline-size: 100%;
  min-inline-size: 0;
  padding: clamp(.4rem, 2.2vw, 1.6rem) 0;
  border: 0;
  color: var(--color-foreground);
}
.catalog-redesign-reports .report-masthead h1 {
  margin: 0;
  max-inline-size: 21ch;
  font-size: clamp(2.25rem, 1.5rem + 3vw, 4.55rem);
  font-weight: 670;
  letter-spacing: -.057em;
  line-height: 1.03;
  text-wrap: balance;
}
.catalog-redesign-reports:dir(rtl):not(:lang(en)) .report-masthead h1 { letter-spacing: normal; }
.catalog-redesign-reports .report-masthead > p {
  max-inline-size: 62ch;
  margin: 0;
  font-size: clamp(1rem, .95rem + .3vw, 1.2rem);
  line-height: 1.55;
}
.catalog-redesign-reports .report-masthead :is(.report-action, .weekly-report-action) {
  display: inline-flex;
  gap: .55rem;
  align-items: center;
  min-block-size: 44px;
  padding: .55rem .92rem;
  background: var(--color-primary);
  color: var(--color-on-primary);
  border: 1px solid transparent;
  border-radius: .28rem;
  font-size: .96rem;
  font-weight: 700;
  line-height: 1.3;
  text-decoration: none;
}
.catalog-redesign-reports .report-masthead :is(.report-action, .weekly-report-action)::after {
  content: '';
  flex: 0 0 .35rem;
  inline-size: .35rem;
  block-size: .35rem;
  transform: translateY(-.1rem) rotate(45deg);
  border-inline-end: 1px solid currentColor;
  border-block-end: 1px solid currentColor;
}
.catalog-redesign-reports .report-masthead :is(.report-action, .weekly-report-action):dir(rtl)::after {
  transform: translateY(-.1rem) rotate(-45deg);
}
.catalog-redesign-reports .report-masthead a:hover { text-decoration: underline; text-underline-offset: .16em; }
.catalog-redesign-reports .report-design .catalog-nav {
  gap: 0 clamp(.7rem, 2.3vw, 1.45rem);
  padding-inline: .15rem;
  border-block: 1px solid var(--report-rule);
}
.catalog-redesign-reports .report-design .catalog-nav a {
  padding-inline: .1rem;
  font-size: .875rem;
  font-weight: 660;
  text-underline-offset: .2em;
}
.catalog-redesign-reports .report-design section[data-section-kind] {
  --report-section-bg: transparent;
  display: block;
  min-inline-size: 0;
  max-inline-size: none;
  margin: 0;
  padding: 1rem 0 0;
  border: 0;
  border-block-start: 1px solid var(--report-rule);
  border-radius: 0;
  background: var(--report-section-bg);
  color: var(--color-foreground);
}
.catalog-redesign-reports .report-design section > h2 {
  margin-block: 0 .65rem;
  font-size: clamp(1.35rem, 1.1rem + .9vw, 2rem);
  font-weight: 680;
  letter-spacing: -.023em;
  line-height: 1.14;
  text-wrap: balance;
}
.catalog-redesign-reports:dir(rtl):not(:lang(en)) .report-design section > h2 { letter-spacing: normal; }
.catalog-redesign-reports .report-design section :is(p, dd, blockquote) { white-space: pre-wrap; }
.catalog-redesign-reports .report-design section > :last-child { margin-block-end: 0; }
.catalog-redesign-reports .report-design .catalog-grid { gap: clamp(.65rem, 1.8vw, 1.15rem); }
.catalog-redesign-reports .report-design :is(.catalog-card, .catalog-stat) {
  padding: .8rem 0;
  border: 0;
  border-block-start: 1px solid var(--report-rule);
  border-radius: 0;
  background: transparent;
  color: inherit;
}
.catalog-redesign-reports .report-design .catalog-card h3 { margin: 0; font-size: clamp(1rem, .93rem + .45vw, 1.3rem); }
.catalog-redesign-reports .report-design .catalog-card p { line-height: 1.55; }
.catalog-redesign-reports .report-design .catalog-stat {
  display: flex;
  flex-direction: column-reverse;
  justify-content: flex-end;
  gap: .42rem;
}
.catalog-redesign-reports .report-design .catalog-stat dd {
  margin: 0;
  font-size: clamp(1.65rem, 1.3rem + 1.45vw, 3rem);
  font-weight: 620;
  letter-spacing: -.04em;
  line-height: 1;
}
.catalog-redesign-reports .report-design .catalog-stat dt { font-weight: 600; }
.catalog-redesign-reports .report-design .catalog-facts { margin: 0; }
.catalog-redesign-reports .report-design .catalog-facts > div { padding-block: .7rem; }
.catalog-redesign-reports .report-design .catalog-facts dt { font-weight: 700; }
.catalog-redesign-reports .report-design .catalog-table-region { container-type: inline-size; }
.catalog-redesign-reports .report-design .catalog-table-hint { display: none; }
@container (max-width: 23.99rem) {
  .catalog-redesign-reports .report-design .catalog-table-hint { display: block; }
}
.catalog-redesign-reports .report-design .catalog-table { border-block-end: 1px solid var(--report-rule); }
.catalog-redesign-reports .report-design table { margin: 0; background: var(--color-card); color: var(--color-card-foreground); }
.catalog-redesign-reports .report-design :is(th, td) { padding: .65rem clamp(.45rem, 1.4vw, 1rem); overflow-wrap: break-word; }
.catalog-redesign-reports .report-design thead { background: var(--report-wash); color: var(--color-foreground); }
.catalog-redesign-reports .report-design tbody tr:nth-child(even) { background: var(--report-leaf); }
.catalog-redesign-reports .report-design tbody tr:last-child > * { border-block-end: 0; }
.catalog-redesign-reports .report-design [data-section-kind="faq"] details {
  padding-inline: .6rem;
  border: 1px solid var(--color-border);
  border-radius: .28rem;
}
.catalog-redesign-reports .report-design [data-section-kind="steps"] ol {
  margin: .5rem 0 0;
  padding-inline-start: 1.6rem;
}
.catalog-redesign-reports .report-design [data-section-kind="steps"] li { padding: .65rem 0 .65rem .18rem; }
.catalog-redesign-reports .report-design [data-section-kind="steps"] li + li { border-block-start: 1px solid var(--color-border); }
.catalog-redesign-reports .report-design [data-section-kind="steps"] li::marker {
  font-family: var(--report-mono);
  font-weight: 700;
}
.catalog-redesign-reports .report-design :is([data-section-kind="steps"], [data-section-kind="navigation"]) li > p { margin-block: .2rem 0; }
.catalog-redesign-reports .report-design [data-section-kind="navigation"] ul {
  display: grid;
  gap: 0;
  margin: 0;
  padding: 0;
  list-style: none;
}
.catalog-redesign-reports .report-design [data-section-kind="navigation"] li {
  padding: .7rem 0;
  border-block-end: 1px solid var(--color-border);
}
.catalog-redesign-reports .report-design .catalog-timeline { margin: .4rem 0 0; }
.catalog-redesign-reports .report-design .catalog-timeline li {
  position: relative;
  padding: .3rem 1rem 1.15rem;
  padding-inline-start: 1.25rem;
  border-inline-start: 2px solid var(--report-rule);
}
.catalog-redesign-reports .report-design .catalog-timeline li::before {
  content: '';
  position: absolute;
  inset-block-start: .7rem;
  inset-inline-start: -.35rem;
  inline-size: .57rem;
  block-size: .57rem;
  border: 2px solid var(--color-background);
  border-radius: 50%;
  background: var(--color-primary);
}
.catalog-redesign-reports .report-design .catalog-timeline li > :first-child {
  font-size: .875rem;
  font-weight: 650;
  font-variant-numeric: tabular-nums;
}
.catalog-redesign-reports .report-design .catalog-timeline li :is(h3, p) { margin: 0; }
.catalog-redesign-reports .report-design .catalog-timeline li h3 { margin-block: .15rem .2rem; font-size: 1.15rem; }
.catalog-redesign-reports .report-design [data-section-kind="quote"] figure { margin: 0; }
.catalog-redesign-reports .report-design [data-section-kind="quote"] blockquote {
  margin-block: .55rem .8rem;
  padding-inline-start: .85rem;
  border-inline-start: 3px solid var(--color-primary);
  font-family: var(--report-serif);
  font-size: clamp(1.25rem, 1rem + .85vw, 2rem);
  line-height: 1.35;
}
.catalog-redesign-reports .report-design [data-section-kind="quote"] figcaption { font-size: .925rem; }
.catalog-redesign-reports .report-design :is(.catalog-photo-gallery figure, .catalog-photo-gallery article) { border-radius: .2rem; }
.catalog-redesign-reports .report-design .catalog-photo-gallery .catalog-raster {
  aspect-ratio: 3 / 2;
  border-block-end: 1px solid var(--color-border);
  background: var(--report-wash);
}

/* Reading: publication pages keep a stable text measure and separate citation details. */
.catalog-redesign-reports [data-redesign-layout="publication"] .report-masthead,
.catalog-redesign-reports [data-redesign-layout="exhibition"] .report-masthead {
  padding-block: clamp(1.2rem, 3.8vw, 3rem);
  border-block: .16rem solid var(--color-foreground);
}
.catalog-redesign-reports :is([data-redesign-layout="publication"], [data-redesign-layout="exhibition"]) .report-masthead h1 {
  font-family: var(--report-serif);
  font-size: clamp(2.4rem, 1rem + 4.5vw, 5.4rem);
  font-weight: 500;
  letter-spacing: -.035em;
}
.catalog-redesign-reports [data-redesign-layout="publication"] .report-primary .catalog-grid { display: block; max-inline-size: 66ch; }
.catalog-redesign-reports [data-redesign-layout="publication"] .report-primary .catalog-card { padding-block: 1rem; }
.catalog-redesign-reports [data-redesign-layout="publication"] .report-primary .catalog-card h3 { font-family: var(--report-serif); font-size: 1.45rem; }
.catalog-redesign-reports [data-redesign-layout="publication"] .report-primary .catalog-card p { line-height: 1.7; }
.catalog-redesign-reports [data-redesign-layout="exhibition"] .report-primary section { padding-block-start: 0; border: 0; }
.catalog-redesign-reports [data-redesign-layout="exhibition"] .report-primary .catalog-photo-gallery { grid-template-columns: repeat(2, minmax(0, 1fr)); }
.catalog-redesign-reports [data-redesign-layout="exhibition"] .report-primary .catalog-photo-gallery > :first-child { grid-column: 1 / -1; }
.catalog-redesign-reports [data-redesign-layout="exhibition"] .report-primary .catalog-photo-gallery > :first-child .catalog-raster { aspect-ratio: 5 / 2; }
.catalog-redesign-reports [data-redesign-layout="conservation"] .report-masthead h1 { font-family: var(--report-serif); font-weight: 535; }
.catalog-redesign-reports [data-redesign-layout="conservation"] .report-opening { border-block: 1px solid var(--report-rule); padding-block: 1rem; }
.catalog-redesign-reports [data-redesign-layout="conservation"] .report-opening section { border: 0; padding: 0; }

/* Decisions: the directive or constraint stays adjacent to the evidence that supports it. */
.catalog-redesign-reports :is([data-redesign-layout="weekly"], [data-redesign-layout="decision"], [data-redesign-layout="investigation"]) .report-masthead {
  border-block-start: .3rem solid var(--color-primary);
}
.catalog-redesign-reports :is([data-redesign-layout="weekly"], [data-redesign-layout="decision"], [data-redesign-layout="investigation"]) .report-primary section {
  padding: var(--report-pad);
  border: 0;
  background: var(--color-primary);
  color: var(--color-on-primary);
}
.catalog-redesign-reports :is([data-redesign-layout="weekly"], [data-redesign-layout="decision"], [data-redesign-layout="investigation"]) .report-primary .catalog-card {
  border-color: color-mix(in srgb, currentColor 38%, transparent);
}
.catalog-redesign-reports [data-redesign-layout="weekly"] .report-primary .catalog-card:first-child { grid-column: 1 / -1; }
.catalog-redesign-reports [data-redesign-layout="weekly"] .report-primary .catalog-card:nth-last-child(2):first-child { grid-column: auto; }
.catalog-redesign-reports [data-redesign-layout="weekly"] .report-primary .catalog-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
.catalog-redesign-reports [data-redesign-layout="investigation"] .report-primary .catalog-grid { grid-template-columns: 1fr; }
.catalog-redesign-reports [data-redesign-layout="compare"] .report-companion section {
  padding: var(--report-pad);
  border: 0;
  border-inline-start: .28rem solid var(--color-primary);
  background: var(--report-wash);
}
.catalog-redesign-reports [data-redesign-layout="compare"] .report-companion :is(.catalog-grid, .catalog-facts) { display: block; }
.catalog-redesign-reports [data-redesign-layout="compare"] .report-companion [data-section-kind="order"] .catalog-facts > :last-child { border-color: var(--report-rule); font-size: 1.12rem; }
.catalog-redesign-reports [data-redesign-layout="acceptance"] .report-companion section {
  padding: var(--report-pad);
  border-block: 3px double var(--report-rule);
  background: var(--report-leaf);
}
.catalog-redesign-reports [data-redesign-layout="acceptance"] .report-companion .catalog-grid { grid-template-columns: 1fr; }

/* Chronology and evidence: scan timestamps, measurements, then follow-up work. */
.catalog-redesign-reports :is([data-redesign-layout="incident"], [data-redesign-layout="calendar"], [data-redesign-layout="fieldnotes"], [data-redesign-layout="field-plan"]) .report-masthead {
  padding: var(--report-pad);
  background: var(--report-wash);
  border-inline-start: .3rem solid var(--color-primary);
}
.catalog-redesign-reports [data-redesign-layout="incident"] .report-masthead {
  background: var(--color-primary);
  color: var(--color-on-primary);
}
.catalog-redesign-reports [data-redesign-layout="incident"] .report-masthead .report-action {
  background: var(--color-on-primary);
  color: var(--color-primary);
}
.catalog-redesign-reports [data-redesign-layout="incident"] .report-masthead .report-action:focus-visible { outline-color: var(--color-on-primary); }
.catalog-redesign-reports [data-redesign-layout="incident"] .report-companion section,
.catalog-redesign-reports [data-redesign-layout="fieldnotes"] .report-companion section {
  background: var(--report-wash);
  border: 0;
  padding: var(--report-pad);
}
.catalog-redesign-reports [data-redesign-layout="incident"] .report-companion .catalog-stat dd { font-family: var(--report-mono); letter-spacing: -.045em; }
.catalog-redesign-reports [data-redesign-layout="calendar"] .report-primary .catalog-timeline li { border: 0; padding-block: 1rem; }
.catalog-redesign-reports [data-redesign-layout="calendar"] .report-primary .catalog-timeline li + li { border-block-start: 1px solid var(--color-border); }
.catalog-redesign-reports [data-redesign-layout="calendar"] .report-primary .catalog-timeline li::before { inset-block-start: 1.35rem; inset-inline-start: 0; }
.catalog-redesign-reports [data-redesign-layout="fieldnotes"] .report-masthead h1 { font-family: var(--report-serif); font-weight: 500; }
.catalog-redesign-reports [data-redesign-layout="field-plan"] .report-companion .catalog-grid { grid-template-columns: 1fr; }
.catalog-redesign-reports :is([data-redesign-layout="readings"], [data-redesign-layout="ledger"], [data-redesign-layout="evidence"], [data-redesign-layout="dataset"]) .report-masthead {
  border-block-end: 1px solid var(--report-rule);
}
.catalog-redesign-reports :is([data-redesign-layout="readings"], [data-redesign-layout="ledger"], [data-redesign-layout="evidence"], [data-redesign-layout="dataset"]) .report-primary section {
  padding: var(--report-pad);
  border: 1px solid var(--report-rule);
  background: var(--report-leaf);
}
.catalog-redesign-reports [data-redesign-layout="evidence"] .report-primary section { border-block-start: .3rem solid var(--color-primary); }
.catalog-redesign-reports [data-redesign-layout="dataset"] .report-companion section { padding-inline: 1rem; border-block-start: .28rem solid var(--color-primary); background: var(--report-wash); }
.catalog-redesign-reports [data-redesign-layout="dataset"] .report-primary tbody th { font-family: var(--report-mono); font-size: .9rem; }
.catalog-redesign-reports [data-redesign-layout="budget"] .report-primary section { padding: var(--report-pad); border-block: 3px double var(--report-rule); background: var(--report-wash); }
.catalog-redesign-reports [data-redesign-layout="budget"] .report-primary .catalog-facts > div { grid-template-columns: minmax(0, 1fr) minmax(0, auto); }
.catalog-redesign-reports [data-redesign-layout="budget"] .report-primary .catalog-facts dd { font-family: var(--report-mono); }
.catalog-redesign-reports [data-redesign-layout="budget"] .report-primary .catalog-facts > div:last-child { padding-block: .9rem; border-block-end: 0; font-size: 1.2rem; }

/* Handoffs and instructions: put the first concrete task within reach. */
.catalog-redesign-reports :is([data-redesign-layout="manual"], [data-redesign-layout="handoff"], [data-redesign-layout="arrival"], [data-redesign-layout="reproduction"], [data-redesign-layout="review"], [data-redesign-layout="contract"]) .report-masthead h1 {
  max-inline-size: 24ch;
  font-size: clamp(2.1rem, 1.4rem + 2.85vw, 3.9rem);
}
.catalog-redesign-reports :is([data-redesign-layout="manual"], [data-redesign-layout="handoff"], [data-redesign-layout="arrival"], [data-redesign-layout="reproduction"], [data-redesign-layout="review"]) .report-primary section {
  padding: var(--report-pad);
  border: 0;
  background: var(--report-wash);
}
.catalog-redesign-reports [data-redesign-layout="manual"] .report-primary section { border-inline-start: .28rem solid var(--color-primary); }
.catalog-redesign-reports [data-redesign-layout="handoff"] .report-masthead { border-block-start: .25rem solid var(--color-foreground); }
.catalog-redesign-reports [data-redesign-layout="arrival"] .report-masthead { border-block-end: 1px solid var(--report-rule); }
.catalog-redesign-reports [data-redesign-layout="arrival"] .report-primary ol { display: grid; gap: 0 1.75rem; }
.catalog-redesign-reports [data-redesign-layout="arrival"] .report-primary [data-section-kind="steps"] li { border-block-start: 1px solid var(--report-rule); }
.catalog-redesign-reports [data-redesign-layout="reproduction"] .report-primary section { border-block-start: .3rem solid var(--color-primary); }
.catalog-redesign-reports [data-redesign-layout="review"] .report-companion section { padding: var(--report-pad); border: 1px solid var(--report-rule); }
.catalog-redesign-reports [data-redesign-layout="review"] .report-companion [data-section-kind="form"] { border-block-start: .28rem solid var(--color-primary); }
.catalog-redesign-reports [data-redesign-layout="review"] .report-companion .catalog-field-group { padding-inline: 0; border: 0; }
.catalog-redesign-reports [data-redesign-layout="contract"] .report-masthead { border-block: 3px double var(--report-rule); }
.catalog-redesign-reports [data-redesign-layout="contract"] .report-opening { gap: .85rem; }
.catalog-redesign-reports [data-redesign-layout="contract"] .report-opening section { padding: var(--report-pad); border: 1px solid var(--report-rule); }
.catalog-redesign-reports [data-redesign-layout="contract"] .report-companion section { background: var(--report-wash); }
.catalog-redesign-reports [data-redesign-layout="receipt"] .report-masthead {
  padding: var(--report-pad);
  background: var(--report-leaf);
  border-block: 3px double var(--report-rule);
}
.catalog-redesign-reports [data-redesign-layout="receipt"] .report-masthead h1 { font-family: var(--report-serif); font-weight: 500; }
.catalog-redesign-reports [data-redesign-layout="receipt"] .report-primary .catalog-facts { font-variant-numeric: tabular-nums; }

/* Transit and schedules: dense information with strong orientation and a clear time column. */
.catalog-redesign-reports :is([data-redesign-layout="schedule"], [data-redesign-layout="transit-board"], [data-redesign-layout="station"]) .report-masthead {
  padding-block: .85rem;
  border-block-start: 1px solid var(--report-rule);
}
.catalog-redesign-reports :is([data-redesign-layout="schedule"], [data-redesign-layout="transit-board"], [data-redesign-layout="station"]) .report-masthead h1 {
  font-size: clamp(2.2rem, 1.5rem + 3vw, 4rem);
}
.catalog-redesign-reports :is([data-redesign-layout="schedule"], [data-redesign-layout="transit-board"], [data-redesign-layout="station"]) .report-primary > section { padding: 0; border: 0; }
.catalog-redesign-reports :is([data-redesign-layout="schedule"], [data-redesign-layout="transit-board"], [data-redesign-layout="station"]) .report-primary > section > h2 {
  margin: 0;
  padding: .6rem clamp(.65rem, 1.8vw, 1.1rem);
  background: var(--color-primary);
  color: var(--color-on-primary);
}
.catalog-redesign-reports :is([data-redesign-layout="schedule"], [data-redesign-layout="transit-board"], [data-redesign-layout="station"]) .report-primary .catalog-table-hint { margin: .3rem .5rem; }
.catalog-redesign-reports [data-redesign-layout="transit-board"] .report-primary :is(thead, tbody th) { font-family: var(--report-mono); }
.catalog-redesign-reports [data-redesign-layout="transit-board"] .report-primary tbody th { font-size: clamp(.95rem, .8rem + .45vw, 1.25rem); }
.catalog-redesign-reports [data-redesign-layout="station"] .report-companion section { padding: var(--report-pad); border: 0; background: var(--report-wash); }
.catalog-redesign-reports [data-redesign-layout="alert"] .report-masthead { padding-block-start: 0; }
.catalog-redesign-reports [data-redesign-layout="alert"] .report-primary section {
  padding: var(--report-pad);
  border: 0;
  border-inline-start: .55rem solid var(--color-accent);
  background: var(--color-accent);
  color: var(--color-on-accent);
}
.catalog-redesign-reports [data-redesign-layout="alert"] .report-primary .catalog-card { border-color: color-mix(in srgb, currentColor 40%, transparent); }
.catalog-redesign-reports [data-redesign-layout="alert"] .report-primary h2 { font-size: clamp(1.55rem, 1.05rem + 1.5vw, 2.6rem); }
.catalog-redesign-reports [data-redesign-layout="trip"] .report-masthead { border-block-end: 1px solid var(--report-rule); }
.catalog-redesign-reports [data-redesign-layout="trip"] .report-primary section {
  padding: var(--report-pad);
  border: 1px solid var(--report-rule);
  background: var(--report-leaf);
}
.catalog-redesign-reports [data-redesign-layout="trip"] .report-primary .catalog-field-group { padding-inline: 0; border: 0; }
.catalog-redesign-reports [data-redesign-layout="trip"] .report-companion .catalog-timeline li::before { inline-size: .75rem; block-size: .75rem; inset-inline-start: -.45rem; }
.catalog-redesign-reports [data-redesign-layout="fare"] .report-primary .catalog-card {
  padding: var(--report-pad);
  border: 1px solid var(--report-rule);
  border-block-start: .3rem solid var(--color-primary);
  background: var(--report-leaf);
}
.catalog-redesign-reports [data-redesign-layout="fare"] .report-primary .catalog-price { font-size: clamp(1.6rem, 1rem + 1.8vw, 2.8rem); }

/* Places and reference records are suited to short lookups, then deeper reading. */
.catalog-redesign-reports :is([data-redesign-layout="venue"], [data-redesign-layout="program"], [data-redesign-layout="routes"], [data-redesign-layout="property"], [data-redesign-layout="listings"]) .report-masthead {
  padding: var(--report-pad);
  background: var(--report-wash);
}
.catalog-redesign-reports :is([data-redesign-layout="property"], [data-redesign-layout="listings"]) .report-masthead h1 {
  font-family: var(--report-serif);
  font-weight: 500;
}
.catalog-redesign-reports [data-redesign-layout="listings"] .report-primary .catalog-card {
  padding: var(--report-pad);
  border: 1px solid var(--report-rule);
  background: var(--report-leaf);
}
.catalog-redesign-reports [data-redesign-layout="property"] .report-primary .catalog-photo-gallery { grid-template-columns: repeat(2, minmax(0, 1fr)); }
.catalog-redesign-reports [data-redesign-layout="property"] .report-primary .catalog-photo-gallery > :first-child { grid-column: 1 / -1; }
.catalog-redesign-reports [data-redesign-layout="property"] .report-primary section { border: 0; padding: 0; }
.catalog-redesign-reports [data-redesign-layout="property"] .report-companion section { padding: var(--report-pad); border: 1px solid var(--report-rule); }
.catalog-redesign-reports [data-redesign-layout="venue"] .report-primary .catalog-photo-gallery { grid-template-columns: repeat(auto-fit, minmax(min(100%, 11rem), 1fr)); }
.catalog-redesign-reports [data-redesign-layout="venue"] .report-companion section { padding: var(--report-pad); border: 0; background: var(--report-wash); }
.catalog-redesign-reports [data-redesign-layout="program"] .report-masthead { border-start-start-radius: clamp(.6rem, 4vw, 3rem); }
.catalog-redesign-reports [data-redesign-layout="program"] .report-primary .catalog-card { padding: 1rem; background: var(--report-leaf); border-block-start: .25rem solid var(--color-primary); }
.catalog-redesign-reports [data-redesign-layout="routes"] .report-primary table tbody th { font-weight: 750; }
.catalog-redesign-reports [data-redesign-layout="routes"] .report-companion .catalog-photo-gallery { grid-template-columns: 1fr; }
.catalog-redesign-reports [data-redesign-layout="campground"] .report-masthead { padding: var(--report-pad); border-block: 1px solid var(--report-rule); background: var(--report-leaf); }
.catalog-redesign-reports [data-redesign-layout="campground"] .report-masthead h1 { font-family: var(--report-serif); font-weight: 500; }
.catalog-redesign-reports [data-redesign-layout="campground"] .report-primary section { padding: var(--report-pad); border: 0; border-inline-start: .25rem solid var(--color-primary); background: var(--report-wash); }
.catalog-redesign-reports [data-redesign-layout="campground"] .report-companion :is(.catalog-grid, .catalog-photo-gallery) { grid-template-columns: minmax(0, 1fr); }
.catalog-redesign-reports [data-redesign-layout="directory"] .report-masthead { border-inline-start: .28rem solid var(--color-primary); padding-inline-start: var(--report-pad); }
.catalog-redesign-reports [data-redesign-layout="directory"] .report-primary ul { grid-template-columns: repeat(auto-fit, minmax(min(100%, 13rem), 1fr)); gap: .75rem; }
.catalog-redesign-reports [data-redesign-layout="directory"] .report-primary li { padding: .85rem; background: var(--report-wash); border-block-end-color: var(--report-rule); }
.catalog-redesign-reports [data-redesign-layout="record"] .report-masthead h1,
.catalog-redesign-reports [data-redesign-layout="finding-aid"] .report-masthead h1 { font-family: var(--report-serif); font-weight: 500; }
.catalog-redesign-reports [data-redesign-layout="record"] .report-primary section { padding: var(--report-pad); border: 1px solid var(--report-rule); background: var(--report-leaf); }
.catalog-redesign-reports [data-redesign-layout="finding-aid"] .report-masthead { border-block-start: 3px double var(--report-rule); }
.catalog-redesign-reports [data-redesign-layout="finding-aid"] section > h2 { font-family: var(--report-serif); font-weight: 500; }
.catalog-redesign-reports [data-redesign-layout="finding-aid"] .report-reference { padding: var(--report-pad); border: 1px solid var(--report-rule); background: var(--color-card); }
.catalog-redesign-reports [data-redesign-layout="finding-aid"] .report-reference section { border: 0; padding: 0; color: var(--color-card-foreground); }
.catalog-redesign-reports [data-redesign-layout="finding-aid"] .report-companion section > h2 { border-block-end: 3px double var(--report-rule); padding-block-end: .6rem; }
.catalog-redesign-reports [data-redesign-layout="finding-aid"] .report-primary tbody th { font-family: var(--report-serif); font-size: 1.08rem; }

/* Briefings: an at-a-glance read, with longer context available in real sections. */
.catalog-redesign-reports :is([data-redesign-layout="impact"], [data-redesign-layout="retrospective"], [data-redesign-layout="digest"], [data-redesign-layout="resident"]) .report-masthead h1 {
  font-family: var(--report-serif);
  font-weight: 500;
}
.catalog-redesign-reports [data-redesign-layout="impact"] .report-masthead { padding-block: var(--report-pad); border-block: .22rem solid var(--color-foreground); }
.catalog-redesign-reports [data-redesign-layout="impact"] .report-primary section { padding: var(--report-pad); border: 0; background: var(--report-wash); }
.catalog-redesign-reports [data-redesign-layout="impact"] .report-primary .catalog-stat dd { font-family: var(--report-serif); font-size: clamp(2.15rem, 1.3rem + 2.2vw, 4.2rem); }
.catalog-redesign-reports [data-redesign-layout="retrospective"] .report-primary section { padding: var(--report-pad); background: var(--report-wash); border: 0; }
.catalog-redesign-reports [data-redesign-layout="retrospective"] .report-primary blockquote { max-inline-size: 38ch; font-size: clamp(1.5rem, 1.1rem + 1.6vw, 2.9rem); }
.catalog-redesign-reports [data-redesign-layout="digest"] .report-primary .catalog-card:first-child { border-block-start: .23rem solid var(--color-primary); }
.catalog-redesign-reports [data-redesign-layout="digest"] .report-companion section { padding: 1rem; background: var(--report-wash); }
.catalog-redesign-reports [data-redesign-layout="resident"] .report-primary section { padding: var(--report-pad); border: 0; background: var(--report-wash); }
.catalog-redesign-reports [data-redesign-layout="brief"] .report-briefing {
  gap: 1.4rem;
  padding: var(--report-pad);
  border-block: 1px solid var(--report-rule);
  background: var(--report-wash);
}
.catalog-redesign-reports [data-redesign-layout="brief"] .report-masthead { padding: 0; }
.catalog-redesign-reports [data-redesign-layout="brief"] .report-masthead h1 { font-size: clamp(2rem, 1.45rem + 2.2vw, 3.65rem); }
.catalog-redesign-reports [data-redesign-layout="brief"] .report-primary section { padding: 0; border: 0; }
.catalog-redesign-reports [data-redesign-layout="brief"] .report-primary .catalog-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
.catalog-redesign-reports [data-redesign-layout="brief"] .report-companion section { padding-inline-start: 1rem; border-inline-start: .24rem solid var(--color-primary); }

@media (min-width: 52rem) {
  .catalog-redesign-reports .report-opening { grid-template-columns: minmax(0, 1.85fr) minmax(0, 1fr); }
  .catalog-redesign-reports .report-reading { grid-template-columns: minmax(0, .82fr) minmax(0, 1.8fr); }
  .catalog-redesign-reports :is(.report-opening, .report-reading):not(:has(> .report-primary + .report-companion, > .report-companion + .report-continuation)) { grid-template-columns: minmax(0, 1fr); }
  .catalog-redesign-reports .report-reference:has(.report-companion) { grid-template-columns: minmax(0, .85fr) minmax(0, 1.9fr); }
  .catalog-redesign-reports .report-property-stage {
    grid-template-columns: minmax(0, 1fr) minmax(0, 1.65fr);
    grid-template-rows: auto 1fr;
  }
  .catalog-redesign-reports .report-property-stage .report-primary { grid-column: 2; grid-row: 1 / span 2; }
  .catalog-redesign-reports .report-property-stage :is(.report-masthead, .report-companion) { grid-column: 1; }
  .catalog-redesign-reports .report-continuation {
    grid-template-columns: repeat(2, minmax(0, 1fr));
    align-items: start;
  }
  .catalog-redesign-reports .report-continuation > :is([data-section-kind="table"], [data-section-kind="gallery"], [data-section-kind="timeline"], [data-section-kind="form"], :only-child) { grid-column: 1 / -1; }
  .catalog-redesign-reports [data-redesign-layout="ordered"] .report-continuation { grid-template-columns: minmax(0, 1fr); }
  .catalog-redesign-reports :is([data-redesign-layout="weekly"], [data-redesign-layout="publication"], [data-redesign-layout="review"], [data-redesign-layout="trip"]) .report-opening:has(> .report-companion) {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
  .catalog-redesign-reports :is([data-redesign-layout="budget"], [data-redesign-layout="receipt"], [data-redesign-layout="record"]) .report-opening:has(> .report-companion) { grid-template-columns: minmax(0, .88fr) minmax(0, 1.3fr); }
  .catalog-redesign-reports [data-redesign-layout="arrival"] .report-primary ol { grid-template-columns: repeat(3, minmax(0, 1fr)); }
  .catalog-redesign-reports [data-redesign-layout="exhibition"] .report-primary .catalog-photo-gallery { grid-template-columns: repeat(4, minmax(0, 1fr)); }
  .catalog-redesign-reports [data-redesign-layout="exhibition"] .report-primary .catalog-photo-gallery > :first-child { grid-column: span 2; }
  .catalog-redesign-reports [data-redesign-layout="exhibition"] .report-primary .catalog-photo-gallery > :first-child .catalog-raster { aspect-ratio: 3 / 2; }
  .catalog-redesign-reports [data-redesign-layout="brief"] .report-briefing { grid-template-columns: minmax(0, 1.15fr) minmax(0, 1fr); }
  .catalog-redesign-reports [data-redesign-layout="digest"] .report-primary .catalog-grid { grid-template-columns: minmax(0, 1.35fr) repeat(2, minmax(0, 1fr)); }
  .catalog-redesign-reports [data-redesign-layout="decision"] .report-primary .catalog-grid { grid-template-columns: 1fr; }
  .catalog-redesign-reports [data-redesign-layout="decision"] .report-primary { max-inline-size: 53rem; }
}
@media (min-width: 64rem) {
  .catalog-redesign-reports :is([data-redesign-layout="incident"], [data-redesign-layout="conservation"]) .report-primary .catalog-timeline li {
    display: grid;
    grid-template-columns: minmax(6rem, 9rem) minmax(0, 1fr);
    gap: .12rem .8rem;
    padding-block: .7rem 1.25rem;
  }
  .catalog-redesign-reports :is([data-redesign-layout="incident"], [data-redesign-layout="conservation"]) .report-primary .catalog-timeline li > p:first-child { grid-row: span 2; }
  .catalog-redesign-reports :is([data-redesign-layout="incident"], [data-redesign-layout="conservation"]) .report-primary .catalog-timeline li::before { inset-block-start: .9rem; }
}
@media (max-width: 42rem) {
  .catalog-redesign-reports .report-design table:not(:has(thead th:nth-child(4))) { min-inline-size: 100%; }
  .catalog-redesign-reports [data-redesign-layout="evidence"] .report-primary table,
  .catalog-redesign-reports [data-redesign-layout="handoff"] .report-primary table { min-inline-size: 26rem; }
  .catalog-redesign-reports [data-redesign-layout="transit-board"] .report-primary table:not(:has(thead th:nth-child(5))) { min-inline-size: 100%; }
  .catalog-redesign-reports [data-redesign-layout="transit-board"] .report-primary .catalog-table-region:not(:has(thead th:nth-child(5))) .catalog-table-hint { display: none; }
  .catalog-redesign-reports .report-design .catalog-facts > div { grid-template-columns: minmax(0, 1fr); gap: .1rem; }
  .catalog-redesign-reports .report-design [data-section-kind="order"] .catalog-facts > div { grid-template-columns: minmax(0, 1fr) minmax(4rem, auto); }
  .catalog-redesign-reports [data-redesign-layout="weekly"] .report-primary .catalog-grid { grid-template-columns: minmax(0, 1fr); }
}
@media print {
  .catalog-page.catalog-redesign-reports { inline-size: 100%; padding: 0; }
  .catalog-redesign-reports .report-design .catalog-nav,
  .catalog-redesign-reports .report-masthead :is(.report-action, .weekly-report-action) { display: none; }
  .catalog-redesign-reports .report-design section[data-section-kind] { color: #111; background: #fff; }
  .catalog-redesign-reports .report-design :is(h1, h2, h3) { break-after: avoid; }
  .catalog-redesign-reports .report-design .catalog-table { overflow: visible; }
}
"""
