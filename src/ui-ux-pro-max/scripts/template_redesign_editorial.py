"""Purpose-built public, learning, and editorial compositions for offline HTML."""

from dataclasses import dataclass

from palette_specimens import (
    CONTENT_STYLE as _CONTENT_BASE,
    LANDING_STYLE as _LANDING_BASE,
    content_specimen as content_specimen,
    landing_specimen as landing_specimen,
)


@dataclass(frozen=True)
class Design:
    view: str
    character: str


DESIGNS = {
    "product-launch": Design("launch", "product"),
    "product-feature": Design("feature", "product"),
    "product-pricing": Design("plans", "product"),
    "product-compare": Design("comparison", "product"),
    "product-onboarding": Design("handbook", "product"),
    "product-integrations": Design("registry", "technical"),
    "product-demo": Design("intake", "product"),
    "publish-newsroom": Design("newspaper", "publishing"),
    "publish-documentation": Design("handbook", "technical"),
    "publish-case-study": Design("study", "publishing"),
    "publish-changelog": Design("ledger", "technical"),
    "publish-portfolio": Design("folio", "publishing"),
    "support-help-center": Design("help", "help"),
    "support-ticket": Design("intake", "help"),
    "support-return-guide": Design("procedure", "help"),
    "community-event-detail": Design("occasion", "community"),
    "community-forum-index": Design("forum", "community"),
    "community-volunteer": Design("matching", "community"),
    "community-member-profile": Design("profile", "community"),
    "education-program-finder": Design("pathways", "education"),
    "education-course-detail": Design("syllabus", "education"),
    "education-lesson": Design("reader", "education"),
    "education-cohort-calendar": Design("calendar", "education"),
    "education-assignment": Design("assignment", "education"),
    "education-progress-record": Design("record", "education"),
    "education-research-guide": Design("handbook", "education"),
    "careers-job-board": Design("board", "careers"),
    "careers-job-detail": Design("role", "careers"),
    "careers-interview-prep": Design("briefing", "careers"),
    "careers-internship-program": Design("opportunity", "careers"),
    "public-service-finder": Design("directory", "civic"),
    "public-transit-status": Design("bulletin", "civic"),
    "public-town-hall": Design("hearing", "civic"),
    "public-roadwork-notice": Design("closure", "civic"),
    "event-conference-agenda": Design("agenda", "events"),
    "event-festival-lineup": Design("marquee", "events"),
    "event-venue-guide": Design("wayfinding", "events"),
    "event-speaker-directory": Design("roster", "events"),
    "event-webinar": Design("broadcast", "events"),
    "stay-retreat-home": Design("retreat", "retreat"),
    "stay-room-detail": Design("room", "retreat"),
    "stay-dining-menu": Design("menu", "dining"),
    "stay-guest-guide": Design("guestbook", "retreat"),
    "stay-trip-itinerary": Design("itinerary", "retreat"),
    "nonprofit-campaign": Design("campaign", "mission"),
    "nonprofit-volunteer-match": Design("matching", "mission"),
    "nonprofit-resource-directory": Design("directory", "mission"),
    "nonprofit-partners": Design("partnerships", "mission"),
    "media-screening-guide": Design("cinema", "media"),
    "media-podcast-episode": Design("episode", "media"),
    "media-release-calendar": Design("calendar", "media"),
    "media-watchlist": Design("watchlist", "media"),
    "media-broadcast-guide": Design("broadcast", "media"),
    "media-game-discovery": Design("games", "media"),
    "creative-portfolio": Design("folio", "studio"),
    "creative-case-study": Design("casefile", "studio"),
    "creative-studio-services": Design("services", "studio"),
    "creative-project-inquiry": Design("intake", "studio"),
    "creative-asset-brief": Design("briefing", "studio"),
    "creative-exhibition-archive": Design("archive", "studio"),
}
KEYS = frozenset(DESIGNS)

_SIDE_NAV = {"assignment", "calendar", "forum", "guestbook", "handbook", "reader"}
_HEADER_PAIR = {"broadcast", "episode", "feature", "intake", "occasion", "profile", "study"}
_STAGE_REFERENCE = {"launch": "stats", "room": "facts"}


def _flow(parts):
    body = "".join(part[2] for part in parts)
    return f'<div class="editorial-flow">{body}</div>' if body else ""


def render(key, *, title, description, action, sections, rtl, navigation,
           action_href=None, legacy=None, ordered=False):
    """Surround the validated native sections with the composition for this page."""
    design = DESIGNS[key]
    lead, *following = sections
    href = action_href or f'href="#{lead[1]}"'
    header = (
        f'<header class="editorial-header"><h1>{title}</h1><p>{description}</p>'
        f'<a class="catalog-button" {href}>{action}</a></header>'
    )
    if ordered:
        body = header + navigation + _flow(sections)
    elif design.view in _STAGE_REFERENCE:
        section_kind = _STAGE_REFERENCE[design.view]
        reference = next((item for item in sections if item[0].kind == section_kind), None)
        stage = f'<div class="editorial-stage">{header}{reference[2]}</div>' if reference else header
        body = stage + navigation + _flow(item for item in sections if item is not reference)
    elif navigation and design.view in _SIDE_NAV:
        body = header + '<div class="editorial-with-nav">' + navigation + _flow(sections) + '</div>'
    elif design.view in _HEADER_PAIR or (
        design.view == "retreat" and lead[0].kind == "gallery" and '<img ' in lead[2]
    ):
        body = '<div class="editorial-stage">' + header + lead[2] + '</div>' + navigation + _flow(following)
    else:
        body = header + navigation + _flow(sections)
    variant = " editorial-ordered" if ordered else ""
    return (f'<div class="editorial-layout{variant}" data-editorial-design="{key}" '
            f'data-editorial-view="{design.view}" data-redesign-layout="{design.view}" '
            f'data-editorial-character="{design.character}">{body}</div>')


CSS = """
.editorial-layout {
  display: grid;
  gap: var(--presentation-gap, clamp(1rem, 3.2vw, 2.5rem));
  min-inline-size: 0;
  container: catalog-editorial / inline-size;
  --editorial-hue: var(--ui-action);
  --editorial-accent: color-mix(in srgb, var(--ui-action) 50%, var(--editorial-hue));
  --editorial-tint: color-mix(in srgb, var(--ui-canvas) 89%, var(--editorial-accent));
  --editorial-soft: color-mix(in srgb, var(--ui-canvas) 94%, var(--editorial-accent));
  --editorial-rule: color-mix(in srgb, var(--ui-border) 75%, var(--editorial-accent));
  --editorial-serif: 'Iowan Old Style', 'Palatino Linotype', Palatino, Georgia, serif;
  --editorial-pad: clamp(1.2rem, 4vw, 3.75rem);
  --editorial-gap: var(--presentation-gap, clamp(1.5rem, 3.6vw, 3.4rem));
}
.editorial-layout[data-editorial-character="technical"] { --editorial-hue: #466cc6; }
.editorial-layout[data-editorial-character="publishing"] { --editorial-hue: #996a53; }
.editorial-layout[data-editorial-character="help"] { --editorial-hue: #148284; }
.editorial-layout[data-editorial-character="community"] { --editorial-hue: #bf6c42; }
.editorial-layout[data-editorial-character="education"] { --editorial-hue: #6459c1; }
.editorial-layout[data-editorial-character="careers"] { --editorial-hue: #46734e; }
.editorial-layout[data-editorial-character="civic"] { --editorial-hue: #2b68a0; }
.editorial-layout[data-editorial-character="events"] { --editorial-hue: #a74772; }
.editorial-layout[data-editorial-character="retreat"] { --editorial-hue: #687745; }
.editorial-layout[data-editorial-character="dining"] { --editorial-hue: #af6b3a; }
.editorial-layout[data-editorial-character="mission"] { --editorial-hue: #a76425; }
.editorial-layout[data-editorial-character="media"] { --editorial-hue: #715ab8; }
.editorial-layout[data-editorial-character="studio"] { --editorial-hue: #8b4cae; }
.editorial-layout .editorial-header {
  display: grid;
  justify-items: start;
  align-content: center;
  gap: clamp(.6rem, 1.5vw, 1rem);
  inline-size: 100%;
  min-inline-size: 0;
  padding: clamp(1rem, 3.5vw, 3.3rem) 0;
  border: 0;
  color: var(--ui-text);
}
.editorial-layout .editorial-header h1 {
  max-inline-size: var(--editorial-title-width, 22ch);
  margin: 0;
  font-size: clamp(2.35rem, 6vw, var(--editorial-title-size, 4.65rem));
  font-weight: var(--editorial-title-weight, 690);
  line-height: 1.02;
  text-wrap: balance;
}
.catalog-page[dir="ltr"] .editorial-layout .editorial-header h1 { letter-spacing: -.045em; }
.editorial-layout .editorial-header p {
  max-inline-size: 56ch;
  margin: 0;
  color: inherit;
  font-size: clamp(1rem, 1.6vw, 1.18rem);
  line-height: 1.6;
  white-space: pre-wrap;
}
.editorial-layout .editorial-header .catalog-button {
  margin-block-start: .35rem;
  padding-inline: 1.15rem;
}
.editorial-layout .catalog-nav {
  gap: .25rem .7rem;
  align-items: start;
  border-block: 1px solid var(--editorial-rule);
  padding-block: .15rem;
}
.editorial-layout .catalog-nav a {
  padding-inline: .2rem;
  font-size: .89rem;
  font-weight: 640;
  line-height: 1.35;
  text-underline-offset: .24em;
}
.editorial-layout .catalog-nav a:hover { text-decoration-thickness: .12em; }
.editorial-layout .editorial-flow,
.editorial-layout .editorial-stage,
.editorial-layout .editorial-with-nav {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: var(--editorial-gap);
  align-items: start;
  min-inline-size: 0;
}
.editorial-layout .editorial-flow > [data-section-kind],
.editorial-layout .editorial-stage > [data-section-kind] {
  min-inline-size: 0;
  padding: 0;
  border: 0;
  border-radius: 0;
  background: transparent;
  color: inherit;
}
.editorial-layout [data-section-kind] > h2 {
  margin-block-end: clamp(.7rem, 2vw, 1.15rem);
  font-size: clamp(1.35rem, 2.7vw, var(--editorial-section-size, 2rem));
  font-weight: var(--editorial-section-weight, 680);
  line-height: 1.15;
  text-wrap: pretty;
}
.editorial-layout [data-section-kind] :is(p, dd, blockquote) { white-space: pre-wrap; }
.editorial-layout [data-section-kind]:target { scroll-margin-block-start: 1rem; }
.editorial-layout .catalog-grid {
  margin-block-start: 0;
  gap: .8rem 1.15rem;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 12.5rem), 1fr));
}
.editorial-layout .catalog-card {
  border-radius: 0;
  background: transparent;
  color: inherit;
  padding: .95rem 0;
  border: 0;
  border-block-start: 1px solid var(--editorial-rule);
}
.editorial-layout .catalog-card h3 { line-height: 1.3; }
.editorial-layout .catalog-card p { margin-block-start: .35rem; }
.editorial-layout [data-section-kind="navigation"] > ul,
.editorial-layout [data-section-kind="list"] > ul {
  display: grid;
  gap: 0;
  margin: 0;
  padding: 0;
  list-style: none;
}
.editorial-layout [data-section-kind="navigation"] > ul > li,
.editorial-layout [data-section-kind="list"] > ul > li,
.editorial-layout [data-section-kind="steps"] > ol > li { padding-block: .85rem; }
.editorial-layout [data-section-kind="navigation"] li > p,
.editorial-layout [data-section-kind="list"] li > p,
.editorial-layout [data-section-kind="steps"] li > p { margin-block: .25rem 0; }
.editorial-layout [data-section-kind="navigation"] > ul > li + li,
.editorial-layout [data-section-kind="list"] > ul > li + li {
  border-block-start: 1px solid var(--editorial-rule);
}
.editorial-layout [data-section-kind="steps"] > ol {
  border-block: 1px solid var(--editorial-rule);
  margin: 0;
  padding-inline-start: 2.15rem;
}
.editorial-layout [data-section-kind="steps"] > ol > li { padding-inline: .25rem 1rem; }
.editorial-layout [data-section-kind="steps"] > ol > li + li { border-block-start: 1px solid var(--editorial-rule); }
.editorial-layout [data-section-kind="steps"] > ol > li::marker { font-weight: 740; }
.editorial-layout [data-section-kind="facts"] dl { margin: 0; }
.editorial-layout .catalog-facts dt { font-weight: 650; }
.editorial-layout .catalog-facts > div { border-color: var(--editorial-rule); }
.editorial-layout [data-section-kind="quote"] > figure { margin: 0; }
.editorial-layout [data-section-kind="quote"] blockquote {
  margin-block: 0 .7rem;
  padding-inline-start: .8em;
  border-inline-start: .13em solid var(--editorial-accent);
  line-height: 1.22;
  font-size: clamp(1.38rem, 3.2vw, 2.4rem);
  font-family: var(--editorial-serif);
}
.editorial-layout [data-section-kind="quote"] figcaption { font-size: .94rem; font-weight: 620; }
.editorial-layout [data-section-kind="faq"] details {
  margin: 0;
  padding-inline: .15rem;
  border-block-start: 1px solid var(--editorial-rule);
}
.editorial-layout [data-section-kind="faq"] details:last-child { border-block-end: 1px solid var(--editorial-rule); }
.editorial-layout [data-section-kind="faq"] summary { font-weight: 650; }
.editorial-layout [data-section-kind="faq"] details p { margin: .15rem 0 .85rem; }
.editorial-layout .catalog-timeline { display: grid; gap: 0; margin-block: 0; }
.editorial-layout .catalog-timeline li {
  padding: .85rem 1rem;
  border-inline-start: 2px solid var(--editorial-rule);
  border-block-end: 1px solid var(--editorial-rule);
}
.editorial-layout .catalog-timeline li > p:first-child {
  margin-block: 0 .3rem;
  font-size: .91rem;
  font-weight: 700;
  font-variant-numeric: tabular-nums;
}
.editorial-layout .catalog-timeline li h3 { margin: 0; }
.editorial-layout .catalog-timeline li > p:last-child { margin-block: .3rem 0; }
.editorial-layout .catalog-table-region { border-block: 1px solid var(--editorial-rule); }
.editorial-layout .catalog-table-hint { margin-block: .55rem; }
.editorial-layout .catalog-table th { background: var(--editorial-tint); }
.editorial-layout .catalog-table td { border-color: var(--editorial-rule); }
.editorial-layout .catalog-table tbody tr:nth-child(even) { background: var(--editorial-soft); }
.editorial-layout .catalog-table tr:last-child td { border-block-end: 0; }
.editorial-layout .catalog-stat {
  display: grid;
  min-inline-size: 0;
  padding: clamp(.85rem, 2.4vw, 1.5rem);
  border: 1px solid var(--editorial-rule);
  border-radius: .4rem;
  background: var(--editorial-soft);
  color: inherit;
}
.editorial-layout .catalog-stat dd {
  grid-row: 1;
  margin: 0 0 .35rem;
  font-size: clamp(1.6rem, 3.7vw, 2.8rem);
}
.editorial-layout .catalog-photo-gallery { margin: 0; gap: clamp(.7rem, 2vw, 1.3rem); }
.editorial-layout .catalog-photo-gallery :is(figure, article) {
  border: 0;
  border-radius: 0;
  background: transparent;
  color: inherit;
}
.editorial-layout .catalog-photo-gallery :is(figcaption, .catalog-image-caption) {
  padding: .7rem 0;
}
.editorial-layout .catalog-raster {
  aspect-ratio: var(--presentation-media-ratio, 4 / 3);
  object-fit: var(--presentation-media-fit, contain);
  background: var(--editorial-soft);
}
.editorial-layout .editorial-flow > [data-section-kind="form"],
.editorial-layout .editorial-stage > [data-section-kind="form"] {
  padding: clamp(1rem, 3.2vw, 2.2rem);
  background: var(--editorial-soft);
  border: 1px solid var(--editorial-rule);
  border-radius: .65rem;
}
.editorial-layout .catalog-form { max-inline-size: none; }
.editorial-layout .catalog-form input { min-inline-size: 0; }
.editorial-layout .editorial-with-nav .catalog-nav { align-content: start; }

@container catalog-editorial (min-width: 45rem) {
  .editorial-layout .editorial-with-nav {
    grid-template-columns: minmax(9.4rem, .62fr) minmax(0, 2.85fr);
  }
  .editorial-layout .editorial-with-nav > .catalog-nav {
    display: grid;
    position: sticky;
    inset-block-start: 1rem;
    border-block: 0;
    border-inline-end: 1px solid var(--editorial-rule);
    padding: 0 .65rem 0 0;
    padding-inline: 0 .65rem;
  }
  .editorial-layout .editorial-with-nav > .catalog-nav a { padding-block: .45rem; }
  .editorial-layout .editorial-stage {
    grid-template-columns: minmax(0, 1fr) minmax(0, 1.15fr);
    align-items: center;
  }
  .editorial-layout .editorial-stage .editorial-header h1 {
    font-size: clamp(2.4rem, 6.15cqi, var(--editorial-title-size, 4.4rem));
  }
}

/* Each page view puts its own main task ahead of supporting material. */
.editorial-layout[data-editorial-view="launch"] {
  --editorial-title-width: 15ch;
  --editorial-title-size: 5.5rem;
}
.editorial-layout[data-editorial-view="launch"] > :is(.editorial-stage, .editorial-header) {
  padding: var(--editorial-pad);
  border-radius: 1.35rem;
  background:
    radial-gradient(ellipse at 95% 12%, var(--editorial-tint), transparent 55%), var(--editorial-soft);
  border: 1px solid var(--editorial-rule);
}
.editorial-layout[data-editorial-view="launch"] .editorial-stage > [data-section-kind="stats"] {
  padding: clamp(.85rem, 2.4vw, 1.6rem);
  border: 1px solid var(--editorial-rule);
  border-radius: .65rem;
  background: var(--ui-canvas);
}
.editorial-layout[data-editorial-view="launch"] [data-section-kind="stats"] > .catalog-grid {
  grid-template-columns: minmax(0, 1fr);
  gap: 0;
  margin-block: 0;
}
.editorial-layout[data-editorial-view="launch"] .catalog-stat {
  grid-template-columns: minmax(0, 1fr) minmax(0, .55fr);
  align-items: baseline;
  gap: .75rem;
  padding: .55rem 0;
  border: 0;
  border-radius: 0;
  border-block-start: 1px solid var(--editorial-rule);
  background: transparent;
}
.editorial-layout[data-editorial-view="launch"] .catalog-stat dd {
  grid-row: auto;
  justify-self: end;
  font-size: clamp(1.35rem, 3vw, 2rem);
}
.editorial-layout[data-editorial-view="launch"] .catalog-stat dt { font-weight: 640; }
.editorial-layout[data-editorial-view="launch"] [data-section-kind="cards"] .catalog-card {
  padding: 1rem;
  border-block-start: 3px solid var(--editorial-accent);
  background: var(--editorial-soft);
}
.editorial-layout[data-editorial-view="feature"] .editorial-stage {
  padding: var(--editorial-pad);
  border-block: 1px solid var(--editorial-rule);
  background: var(--editorial-soft);
}
.editorial-layout[data-editorial-view="feature"] .editorial-stage [data-section-kind] {
  padding: clamp(.85rem, 2.6vw, 2rem);
  border: 1px solid var(--editorial-rule);
  background: var(--ui-canvas);
}
.editorial-layout[data-editorial-view="plans"] .editorial-header {
  justify-items: center;
  text-align: center;
  padding-block-end: 0;
}
.editorial-layout[data-editorial-view="plans"] [data-section-kind="pricing"] {
  padding: clamp(.75rem, 2.55vw, 1.6rem);
  border: 1px solid var(--editorial-rule);
  border-radius: .9rem;
  background: var(--editorial-soft);
}
.editorial-layout[data-editorial-view="plans"] .catalog-card {
  display: grid;
  align-content: start;
  min-block-size: 10rem;
  padding: clamp(.85rem, 2.4vw, 1.4rem);
  border: 1px solid var(--editorial-rule);
  border-radius: .45rem;
  background: var(--ui-canvas);
}
.editorial-layout[data-editorial-view="plans"] .catalog-price { font-size: clamp(1.8rem, 4vw, 3rem); }
.editorial-layout[data-editorial-view="comparison"] .editorial-header {
  --editorial-title-size: 3.6rem;
  align-items: end;
  border-block-end: .24rem solid var(--editorial-accent);
}
.editorial-layout:is([data-editorial-view="comparison"], [data-editorial-view="board"]) .catalog-table th,
.editorial-layout:is([data-editorial-view="comparison"], [data-editorial-view="board"]) .catalog-table td {
  padding: .85rem .95rem;
}
.editorial-layout[data-editorial-view="registry"] [data-section-kind="cards"] .catalog-card {
  padding: 1rem;
  border: 1px solid var(--editorial-rule);
  border-radius: 0 .6rem .6rem 0;
  border-inline-start: .24rem solid var(--editorial-accent);
}
.editorial-layout[dir="rtl"][data-editorial-view="registry"] [data-section-kind="cards"] .catalog-card,
.catalog-page[dir="rtl"] .editorial-layout[data-editorial-view="registry"] [data-section-kind="cards"] .catalog-card {
  border-radius: .6rem 0 0 .6rem;
}
.editorial-layout[data-editorial-view="intake"] .editorial-stage { align-items: start; }
.editorial-layout[data-editorial-view="intake"] .editorial-stage .editorial-header {
  --editorial-title-width: 13ch;
  padding-block: clamp(1rem, 3.8vw, 3.3rem);
}
.editorial-layout[data-editorial-view="intake"] .editorial-stage [data-section-kind="form"] {
  border-block-start: .22rem solid var(--editorial-accent);
}
.editorial-layout[data-editorial-design="creative-project-inquiry"] .editorial-stage .editorial-header {
  border-block-start: 1px solid var(--ui-text);
  --editorial-title-size: 5.2rem;
}
.editorial-layout[data-editorial-design="support-ticket"] .editorial-stage .editorial-header {
  --editorial-title-width: 17ch;
  --editorial-title-size: 3.55rem;
}
.editorial-layout[data-editorial-design="product-demo"] .editorial-stage .editorial-header {
  align-self: stretch;
  padding-inline: clamp(1rem, 3.5vw, 2.75rem);
  border-radius: .8rem;
  background: var(--editorial-tint);
}

.editorial-layout:is([data-editorial-view="newspaper"], [data-editorial-view="folio"],
  [data-editorial-view="study"], [data-editorial-view="cinema"], [data-editorial-view="archive"],
  [data-editorial-view="retreat"], [data-editorial-view="room"], [data-editorial-view="menu"],
  [data-editorial-view="episode"], [data-editorial-view="profile"]) {
  --editorial-title-weight: 540;
  --editorial-section-weight: 550;
}
.editorial-layout:is([data-editorial-view="newspaper"], [data-editorial-view="folio"],
  [data-editorial-view="study"], [data-editorial-view="cinema"], [data-editorial-view="archive"],
  [data-editorial-view="retreat"], [data-editorial-view="room"], [data-editorial-view="menu"],
  [data-editorial-view="episode"], [data-editorial-view="profile"]) :is(.editorial-header h1, [data-section-kind] > h2) {
  font-family: var(--editorial-serif);
}
.editorial-layout[data-editorial-view="newspaper"] .editorial-header {
  --editorial-title-size: 5.75rem;
  border-block: 1px solid var(--ui-text);
  padding-block: clamp(1rem, 4vw, 3.7rem);
  justify-items: center;
  text-align: center;
}
.editorial-layout[data-editorial-view="newspaper"] [data-section-kind="articles"] .catalog-grid {
  grid-template-columns: 1fr;
  gap: 0;
}
.editorial-layout[data-editorial-view="newspaper"] [data-section-kind="articles"] .catalog-card h3 {
  font-family: var(--editorial-serif);
  font-size: clamp(1.35rem, 2.8vw, 2rem);
  font-weight: 550;
}
.editorial-layout[data-editorial-view="newspaper"] [data-section-kind="callout"] {
  padding: clamp(.9rem, 2.5vw, 1.5rem);
  background: var(--editorial-tint);
}
.editorial-layout[data-editorial-view="study"] .editorial-stage {
  padding: clamp(1rem, 3.6vw, 3.2rem);
  border-block: 1px solid var(--editorial-rule);
  background: var(--editorial-soft);
}
.editorial-layout[data-editorial-view="study"] .editorial-stage blockquote { font-style: italic; }
.editorial-layout[data-editorial-view="study"] .editorial-stage .editorial-header { padding-block: .2rem; }
.editorial-layout[data-editorial-view="ledger"] .editorial-header {
  --editorial-title-size: 3.1rem;
  border-block-start: 2px solid var(--ui-text);
}
.editorial-layout[data-editorial-view="ledger"] [data-section-kind="timeline"] { max-inline-size: 52rem; }
.editorial-layout[data-editorial-view="ledger"] .catalog-timeline li {
  border-inline-start: .28rem solid var(--editorial-accent);
  padding-inline-start: clamp(1rem, 4vw, 3rem);
}
.editorial-layout[data-editorial-view="ledger"] .catalog-timeline li > p:first-child {
  font-family: ui-monospace, 'Cascadia Code', Consolas, monospace;
}
.editorial-layout[data-editorial-view="folio"] .editorial-header {
  --editorial-title-size: 6rem;
  padding-block: clamp(1.4rem, 5.5vw, 5.5rem);
  border-block-start: 1px solid var(--ui-text);
}
.editorial-layout[data-editorial-view="folio"] [data-section-kind="gallery"] > .catalog-grid {
  grid-template-columns: 1fr;
  gap: 0;
}
.editorial-layout[data-editorial-view="folio"] [data-section-kind="gallery"] .catalog-grid .catalog-card {
  display: grid;
  align-items: baseline;
  gap: .4rem 1.5rem;
  padding-block: 1.05rem;
}
.editorial-layout[data-editorial-view="folio"] [data-section-kind="gallery"] h3 {
  font-family: var(--editorial-serif);
  font-size: clamp(1.2rem, 2.4vw, 1.8rem);
}
.editorial-layout[data-editorial-design="creative-portfolio"] .editorial-header {
  --editorial-title-weight: 700;
  border: 0;
  background: var(--editorial-tint);
  padding-inline: var(--editorial-pad);
}
.editorial-layout[data-editorial-design="creative-portfolio"] .editorial-header h1 { font-family: var(--font-heading); }
.editorial-layout[data-editorial-view="folio"]:has(.catalog-photo-gallery img) .editorial-header {
  padding-block: clamp(1rem, 3.4vw, 3rem);
}
.editorial-layout[data-editorial-view="folio"] [data-section-kind="gallery"] .catalog-photo-gallery {
  grid-template-columns: minmax(0, 1fr);
  align-items: start;
}
.editorial-layout[data-editorial-view="folio"] .catalog-photo-gallery > article {
  border-block-start: 1px solid var(--editorial-rule);
}
.editorial-layout[data-editorial-view="folio"] .catalog-photo-gallery figure:first-child .catalog-raster {
  aspect-ratio: var(--presentation-media-ratio, 3 / 2);
  object-fit: var(--presentation-media-fit, contain);
}
.editorial-layout[data-editorial-view="archive"] .editorial-header {
  padding-block-end: clamp(1.7rem, 4.4vw, 4rem);
  border-block-end: .27rem double var(--ui-text);
}
.editorial-layout[data-editorial-view="archive"] [data-section-kind="gallery"] {
  padding: clamp(1rem, 3.6vw, 2.5rem);
  border: 1px solid var(--editorial-rule);
}

.editorial-layout:is([data-editorial-view="handbook"], [data-editorial-view="reader"], [data-editorial-view="guestbook"])
  .editorial-header {
  --editorial-title-size: 3.25rem;
  border-block-end: 1px solid var(--editorial-rule);
}
.editorial-layout[data-editorial-view="handbook"] .editorial-with-nav [data-section-kind] { max-inline-size: 51rem; }
.editorial-layout[data-editorial-view="handbook"] [data-section-kind="navigation"] > ul {
  border-block: 1px solid var(--editorial-rule);
}
.editorial-layout[data-editorial-design="product-onboarding"] .editorial-header {
  padding-inline: var(--editorial-pad);
  border-radius: .65rem;
  background: var(--editorial-tint);
  border: 0;
}
.editorial-layout[data-editorial-design="education-research-guide"] .editorial-header h1 { font-family: var(--editorial-serif); }
.editorial-layout[data-editorial-view="reader"] .editorial-flow > [data-section-kind] { max-inline-size: 66ch; }
.editorial-layout[data-editorial-view="reader"] [data-section-kind="articles"] .catalog-grid {
  grid-template-columns: 1fr;
  gap: 0;
}
.editorial-layout[data-editorial-view="reader"] [data-section-kind="articles"] .catalog-card h3 {
  font-family: var(--editorial-serif);
  font-size: 1.35rem;
}
.editorial-layout[data-editorial-view="reader"] [data-section-kind="steps"] > ol { background: var(--editorial-soft); }
.editorial-layout[data-editorial-view="guestbook"] .editorial-header h1 { font-family: var(--editorial-serif); }
.editorial-layout[data-editorial-view="guestbook"] .editorial-with-nav > .catalog-nav {
  background: var(--editorial-soft);
  border-inline-end: 0;
  padding: .5rem .75rem;
}

.editorial-layout[data-editorial-view="help"] .editorial-header {
  justify-items: center;
  text-align: center;
  padding: var(--editorial-pad);
  border-radius: 1rem 1rem .2rem .2rem;
  background: var(--editorial-tint);
}
.editorial-layout[data-editorial-view="help"] [data-section-kind="cards"] .catalog-card {
  padding: 1rem;
  border: 1px solid var(--editorial-rule);
  border-radius: .4rem;
  background: var(--editorial-soft);
}
.editorial-layout[data-editorial-view="procedure"] .editorial-header {
  --editorial-title-size: 3.6rem;
  border-inline-start: .35rem solid var(--editorial-accent);
  padding-inline-start: clamp(.85rem, 3.2vw, 2.4rem);
}
.editorial-layout[data-editorial-view="procedure"] [data-section-kind="steps"] > ol {
  padding-inline-start: 2.7rem;
  border: 1px solid var(--editorial-rule);
  background: var(--editorial-soft);
}
.editorial-layout[data-editorial-view="procedure"] [data-section-kind="steps"] li { padding-block: 1.15rem; }

/* Reading-width content slots collapse before reference tables become crowded. */
@container catalog-editorial (min-width: 47rem) {
  .editorial-layout:not(.editorial-ordered):is([data-editorial-view="newspaper"], [data-editorial-view="procedure"],
    [data-editorial-view="registry"], [data-editorial-view="intake"], [data-editorial-view="help"],
    [data-editorial-view="comparison"]) .editorial-flow {
    grid-template-columns: minmax(0, 1.55fr) minmax(0, 1fr);
  }
  .editorial-layout:not(.editorial-ordered):is([data-editorial-view="registry"], [data-editorial-view="help"],
    [data-editorial-view="comparison"]) .editorial-flow > :first-child,
  .editorial-layout:not(.editorial-ordered) .editorial-flow > :is([data-section-kind="table"],
    [data-section-kind="preset-collection-controls"]) { grid-column: 1 / -1; }
  .editorial-layout[data-editorial-view="folio"] [data-section-kind="gallery"]:has(.catalog-grid) .catalog-card {
    grid-template-columns: minmax(0, 1.05fr) minmax(0, 1.4fr);
  }
  .editorial-layout[data-editorial-view="folio"] [data-section-kind="gallery"] .catalog-photo-gallery {
    grid-template-columns: minmax(0, 1.8fr) minmax(0, 1fr);
  }
  .editorial-layout[data-editorial-view="folio"] .catalog-photo-gallery > figure:first-child { grid-row: span 2; }
}

.editorial-layout[data-editorial-view="occasion"] .editorial-stage {
  padding: var(--editorial-pad);
  border-radius: 1rem;
  background: var(--editorial-tint);
  align-items: stretch;
}
.editorial-layout[data-editorial-view="occasion"] .editorial-stage > [data-section-kind] {
  align-self: center;
  padding: clamp(.85rem, 2.6vw, 2rem);
  border-radius: .45rem;
  background: var(--ui-canvas);
}
.editorial-layout[data-editorial-view="forum"] .editorial-header {
  --editorial-title-size: 3.15rem;
  border-block-start: 1px solid var(--editorial-rule);
}
.editorial-layout[data-editorial-view="forum"] [data-section-kind="navigation"] > ul {
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 11rem), 1fr));
  gap: .6rem;
}
.editorial-layout[data-editorial-view="forum"] [data-section-kind="navigation"] > ul > li {
  padding: .8rem;
  border: 1px solid var(--editorial-rule);
  background: var(--editorial-soft);
}
.editorial-layout[data-editorial-view="matching"] .editorial-header {
  --editorial-title-size: 4.9rem;
  padding-inline: var(--editorial-pad);
  border-radius: 1.25rem;
  background: var(--editorial-soft);
}
.editorial-layout[data-editorial-view="matching"] [data-section-kind="cards"] .catalog-card {
  padding: .95rem;
  border: 1px solid var(--editorial-rule);
  border-block-start: .26rem solid var(--editorial-accent);
}
.editorial-layout[data-editorial-design="nonprofit-volunteer-match"] .editorial-header {
  border-radius: 0;
  border-block: 1px solid var(--editorial-rule);
  background: var(--editorial-tint);
}
.editorial-layout[data-editorial-view="profile"] .editorial-stage > [data-section-kind="quote"] {
  padding: var(--editorial-pad);
  border: 1px solid var(--editorial-rule);
  border-start-start-radius: 2rem;
  border-end-end-radius: 2rem;
  background: var(--editorial-soft);
}
.editorial-layout[data-editorial-view="profile"] .editorial-flow [data-section-kind="facts"] {
  padding-block-start: 1rem;
  border-block-start: 1px solid var(--editorial-accent);
}

.editorial-layout[data-editorial-view="pathways"] .editorial-header {
  --editorial-title-width: 21ch;
  padding-inline: var(--editorial-pad);
  border-inline-start: .4rem solid var(--editorial-accent);
  background: var(--editorial-tint);
}
.editorial-layout[data-editorial-view="pathways"] [data-section-kind="cards"] .catalog-card {
  padding: clamp(.85rem, 2.7vw, 1.65rem);
  border: 1px solid var(--editorial-rule);
  border-radius: .75rem;
  background: var(--editorial-soft);
}
.editorial-layout[data-editorial-view="syllabus"] .editorial-header {
  padding-inline: var(--editorial-pad);
  border-radius: .8rem;
  background: var(--editorial-tint);
}
.editorial-layout[data-editorial-view="syllabus"] [data-section-kind="steps"] {
  border-block-start: .25rem solid var(--editorial-accent);
  padding-block-start: .95rem;
}
.editorial-layout[data-editorial-view="syllabus"] [data-section-kind="facts"] {
  padding: clamp(.85rem, 2.6vw, 1.55rem);
  border: 1px solid var(--editorial-rule);
  border-radius: .75rem;
  background: var(--editorial-soft);
}
.editorial-layout[data-editorial-view="calendar"] .editorial-header {
  --editorial-title-size: 3.45rem;
  border-block-end: 2px solid var(--editorial-accent);
}
.editorial-layout[data-editorial-view="calendar"] .catalog-table tbody tr td:first-child { font-weight: 720; }
.editorial-layout[data-editorial-view="calendar"] .catalog-timeline li { background: var(--editorial-soft); }
.editorial-layout[data-editorial-design="media-release-calendar"] .editorial-header {
  border: 0;
  padding-inline: var(--editorial-pad);
  background: var(--editorial-tint);
}
.editorial-layout[data-editorial-view="assignment"] .editorial-header {
  --editorial-title-size: 3.25rem;
  padding-inline: var(--editorial-pad);
  background: var(--editorial-soft);
  border: 1px solid var(--editorial-rule);
}
.editorial-layout[data-editorial-view="assignment"] .editorial-with-nav .editorial-flow { max-inline-size: 53rem; }
.editorial-layout[data-editorial-view="assignment"] [data-section-kind="steps"] > ol {
  padding-inline-start: 2.75rem;
  border: 1px solid var(--editorial-rule);
}
.editorial-layout[data-editorial-view="record"] .editorial-header {
  --editorial-title-size: 3.05rem;
  padding-block-end: 1.5rem;
  border-block-end: .28rem solid var(--editorial-accent);
}
.editorial-layout[data-editorial-view="record"] .catalog-stat { border-radius: 0; }

.editorial-layout[data-editorial-view="board"] .editorial-header {
  --editorial-title-size: 4.15rem;
  padding: var(--editorial-pad);
  background: var(--editorial-soft);
  border-block-start: .3rem solid var(--editorial-accent);
}
.editorial-layout[data-editorial-view="board"] .catalog-table td:first-child { font-weight: 740; }
.editorial-layout[data-editorial-view="role"] .editorial-header {
  --editorial-title-size: 4.25rem;
  border-block-end: 1px solid var(--editorial-rule);
}
.editorial-layout[data-editorial-view="role"] [data-section-kind="facts"] {
  padding: clamp(.85rem, 2.75vw, 1.65rem);
  border-block-start: 1px solid var(--editorial-rule);
  background: var(--editorial-soft);
}
.editorial-layout[data-editorial-view="briefing"] .editorial-header {
  --editorial-title-size: 3.9rem;
  border-block: 1px solid var(--ui-text);
}
.editorial-layout[data-editorial-view="briefing"] .editorial-flow > [data-section-kind]:first-child {
  padding: clamp(.85rem, 2.75vw, 1.65rem);
  border: 1px solid var(--editorial-rule);
}
.editorial-layout[data-editorial-design="creative-asset-brief"] .editorial-header { border-block-start-width: .3rem; }
.editorial-layout[data-editorial-view="opportunity"] .editorial-header {
  --editorial-title-size: 5.25rem;
  justify-items: center;
  text-align: center;
  padding: var(--editorial-pad);
  border-radius: 1rem;
  background: var(--editorial-tint);
}
.editorial-layout[data-editorial-view="opportunity"] [data-section-kind="cards"] .catalog-card {
  padding: 1rem;
  border: 1px solid var(--editorial-rule);
}

.editorial-layout[data-editorial-view="directory"] .editorial-header {
  --editorial-title-size: 3.8rem;
  padding-inline: var(--editorial-pad);
  border-inline-start: .4rem solid var(--editorial-accent);
  background: var(--editorial-soft);
}
.editorial-layout[data-editorial-view="directory"] [data-section-kind="navigation"] > ul {
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 13rem), 1fr));
  gap: .7rem;
}
.editorial-layout[data-editorial-view="directory"] [data-section-kind="navigation"] > ul > li {
  padding: 1rem;
  border: 1px solid var(--editorial-rule);
  border-block-start: .22rem solid var(--editorial-accent);
}
.editorial-layout[data-editorial-design="nonprofit-resource-directory"] .editorial-header {
  border: 0;
  padding-inline: 0;
  background: transparent;
  border-block-end: 1px solid var(--editorial-rule);
}
.editorial-layout[data-editorial-view="bulletin"] .editorial-header {
  --editorial-title-size: 3.25rem;
  border-block-start: .21rem solid var(--editorial-accent);
  border-block-end: 1px solid var(--editorial-rule);
}
.editorial-layout[data-editorial-view="bulletin"] [data-section-kind="timeline"] .catalog-timeline li {
  border-inline-start-width: .28rem;
  padding-inline-start: 1rem;
  background: var(--editorial-soft);
}
.editorial-layout[data-editorial-view="hearing"] .editorial-header {
  --editorial-title-size: 4rem;
  --editorial-title-width: 25ch;
  border-block-start: 1px solid var(--ui-text);
}
.editorial-layout[data-editorial-view="hearing"] [data-section-kind="articles"] > .catalog-grid {
  grid-template-columns: 1fr;
  gap: 0;
}
.editorial-layout[data-editorial-view="closure"] .editorial-header {
  --editorial-title-size: 3.6rem;
  padding-inline: var(--editorial-pad);
  border-block-start: .32rem solid var(--editorial-accent);
  background: var(--editorial-tint);
}
.editorial-layout[data-editorial-view="closure"] [data-section-kind="callout"] {
  padding: clamp(.85rem, 2.8vw, 1.7rem);
  border-inline-start: .26rem solid var(--editorial-accent);
  background: var(--editorial-soft);
}

@container catalog-editorial (min-width: 47rem) {
  .editorial-layout:not(.editorial-ordered):is([data-editorial-view="occasion"], [data-editorial-view="syllabus"],
    [data-editorial-view="profile"], [data-editorial-view="briefing"], [data-editorial-view="hearing"],
    [data-editorial-view="record"], [data-editorial-view="pathways"], [data-editorial-view="matching"],
    [data-editorial-view="role"], [data-editorial-view="board"], [data-editorial-view="directory"])
    .editorial-flow { grid-template-columns: minmax(0, 1.65fr) minmax(0, 1fr); }
  .editorial-layout:not(.editorial-ordered):is([data-editorial-view="matching"], [data-editorial-view="pathways"],
    [data-editorial-view="directory"]) .editorial-flow > :first-child { grid-column: 1 / -1; }
  .editorial-layout:not(.editorial-ordered)[data-editorial-view="role"] .editorial-flow {
    grid-template-columns: minmax(0, .85fr) minmax(0, 1.6fr);
  }
  .editorial-layout:not(.editorial-ordered)[data-editorial-view="role"] .editorial-flow > [data-section-kind="form"] {
    grid-column: 2;
  }
}

.editorial-layout[data-editorial-view="agenda"] .editorial-header {
  --editorial-title-size: 4.2rem;
  border-block-end: 1px solid var(--editorial-rule);
}
.editorial-layout[data-editorial-view="agenda"] .catalog-timeline li {
  padding: 1.15rem .8rem;
  border-inline-start: 0;
}
.editorial-layout[data-editorial-view="agenda"] .catalog-timeline li:first-child { border-block-start: 1px solid var(--editorial-rule); }
.editorial-layout[data-editorial-view="marquee"] .editorial-header {
  --editorial-title-size: 6.65rem;
  --editorial-title-width: 16ch;
  border-radius: .45rem 2rem 2rem .45rem;
  padding: var(--editorial-pad);
  background: var(--ui-text);
  color: var(--ui-canvas);
}
.editorial-layout[data-editorial-view="marquee"] .editorial-header .catalog-button {
  color: var(--ui-text);
  background: var(--ui-canvas);
}
.editorial-layout[data-editorial-view="marquee"] .catalog-table th {
  border-block-start: .24rem solid var(--editorial-accent);
}
.editorial-layout[data-editorial-view="wayfinding"] .editorial-header {
  border-inline-start: .45rem solid var(--editorial-accent);
  padding-inline-start: clamp(.8rem, 3.25vw, 2.45rem);
}
.editorial-layout[data-editorial-view="wayfinding"] [data-section-kind="steps"] > ol {
  padding-inline-start: 2.75rem;
  background: var(--editorial-soft);
}
.editorial-layout[data-editorial-view="roster"] .editorial-header {
  --editorial-title-width: 17ch;
  border-block-start: 1px solid var(--ui-text);
}
.editorial-layout[data-editorial-view="roster"] [data-section-kind="cards"] .catalog-card {
  padding: clamp(.85rem, 2.6vw, 1.6rem);
  border: 1px solid var(--editorial-rule);
  border-start-end-radius: 2rem;
  background: var(--editorial-soft);
}
.editorial-layout[data-editorial-view="roster"] [data-section-kind="cards"] .catalog-card h3 {
  font-size: clamp(1.3rem, 2.4vw, 1.85rem);
}
.editorial-layout[data-editorial-view="broadcast"] .editorial-stage {
  padding: var(--editorial-pad);
  border-radius: .8rem;
  background: var(--editorial-tint);
  border: 1px solid var(--editorial-rule);
}
.editorial-layout[data-editorial-design="media-broadcast-guide"] .editorial-stage {
  border-radius: 0;
  border: 0;
  border-block: 1px solid var(--editorial-rule);
  background: transparent;
}
.editorial-layout[data-editorial-design="media-broadcast-guide"] .catalog-timeline li {
  background: var(--editorial-soft);
}

.editorial-layout:is([data-editorial-view="retreat"], [data-editorial-view="room"]) .editorial-header {
  --editorial-title-size: 5.25rem;
  --editorial-title-width: 18ch;
  min-block-size: 16rem;
  padding: var(--editorial-pad);
  background: var(--editorial-soft);
}
.editorial-layout[data-editorial-view="retreat"] .editorial-header { border-radius: 6rem .9rem .9rem .9rem; }
.editorial-layout[data-editorial-view="room"] .editorial-header {
  --editorial-title-size: 4.1rem;
  padding: clamp(.75rem, 2.8vw, 1.8rem) 0;
  min-block-size: 0;
  background: transparent;
}
.editorial-layout[data-editorial-view="room"] .editorial-stage {
  padding-block: .85rem;
  border-block: 1px solid var(--editorial-rule);
}
.editorial-layout[data-editorial-view="room"] .editorial-stage > [data-section-kind="facts"] {
  padding: clamp(.85rem, 2.6vw, 1.8rem);
  border-inline-start: .18rem solid var(--editorial-accent);
  background: var(--editorial-soft);
}
.editorial-layout[data-editorial-view="retreat"] .editorial-stage {
  align-items: stretch;
  gap: 0;
  background: var(--editorial-soft);
}
.editorial-layout[data-editorial-view="retreat"] .editorial-stage [data-section-kind="gallery"] {
  display: grid;
  align-content: center;
  padding: clamp(.95rem, 2.8vw, 2rem);
}
.editorial-layout[data-editorial-view="retreat"] .editorial-stage .catalog-photo-gallery {
  gap: .7rem;
  grid-template-columns: repeat(2, minmax(0, 1fr));
}
.editorial-layout[data-editorial-view="retreat"] .editorial-stage .catalog-photo-gallery > figure:first-child {
  grid-column: 1 / -1;
}
.editorial-layout:is([data-editorial-view="retreat"], [data-editorial-view="room"]) .catalog-raster {
  aspect-ratio: var(--presentation-media-ratio, 4 / 3);
  object-fit: var(--presentation-media-fit, cover);
  border-radius: .45rem;
}
.editorial-layout:is([data-editorial-view="retreat"], [data-editorial-view="room"]) .catalog-facts > div { padding-block: .75rem; }
.editorial-layout[data-editorial-view="room"] .catalog-photo-gallery {
  grid-template-columns: minmax(0, 1fr);
}
.editorial-layout[data-editorial-view="room"] .catalog-photo-gallery > figure:first-child .catalog-raster {
  aspect-ratio: var(--presentation-media-ratio, 16 / 9);
}
.editorial-layout[data-editorial-view="room"] .catalog-photo-gallery > article {
  border-block-start: 1px solid var(--editorial-rule);
}
.editorial-layout[data-editorial-view="menu"] .editorial-header {
  --editorial-title-size: 5.1rem;
  justify-items: center;
  text-align: center;
  border-block: .21rem double var(--editorial-rule);
}
.editorial-layout[data-editorial-view="menu"] .editorial-flow { width: min(100%, 55rem); margin-inline: auto; }
.editorial-layout[data-editorial-view="menu"] [data-section-kind="list"] {
  padding: var(--editorial-pad);
  border-inline: 1px solid var(--editorial-rule);
  background: var(--editorial-soft);
}
.editorial-layout[data-editorial-view="menu"] [data-section-kind="list"] strong {
  font-family: var(--editorial-serif);
  font-size: clamp(1.22rem, 2.3vw, 1.56rem);
}
.editorial-layout[data-editorial-view="itinerary"] .editorial-header {
  --editorial-title-size: 4rem;
  padding-inline: var(--editorial-pad);
  border-radius: .5rem;
  background: var(--editorial-tint);
  border-block-end: .24rem solid var(--editorial-accent);
}
.editorial-layout[data-editorial-view="itinerary"] .catalog-timeline li {
  padding: 1.1rem clamp(.95rem, 3.2vw, 2.3rem);
  border-inline-start-style: dashed;
}

.editorial-layout[data-editorial-view="campaign"] .editorial-header {
  --editorial-title-size: 5.75rem;
  --editorial-title-width: 16ch;
  padding: var(--editorial-pad);
  border-block: 1px solid var(--editorial-rule);
  background: var(--editorial-tint);
}
.editorial-layout[data-editorial-view="campaign"] .catalog-stat {
  border: 0;
  border-inline-start: .24rem solid var(--editorial-accent);
  border-radius: 0;
}
.editorial-layout[data-editorial-view="campaign"] [data-section-kind="quote"] {
  padding: clamp(.85rem, 3.3vw, 2.25rem);
  background: var(--editorial-soft);
}
.editorial-layout[data-editorial-view="partnerships"] .editorial-header {
  --editorial-title-size: 4.5rem;
  border-inline-start: .33rem solid var(--editorial-accent);
  padding-inline-start: var(--editorial-pad);
}
.editorial-layout[data-editorial-view="partnerships"] [data-section-kind="cards"] .catalog-card {
  padding: 1rem;
  border: 1px solid var(--editorial-rule);
  border-end-end-radius: 1.35rem;
  background: var(--editorial-soft);
}

.editorial-layout[data-editorial-view="cinema"] .editorial-header {
  --editorial-title-size: 6rem;
  justify-items: center;
  text-align: center;
  padding: var(--editorial-pad);
  border-block: .28rem double var(--ui-canvas);
  background: var(--ui-text);
  color: var(--ui-canvas);
}
.editorial-layout[data-editorial-view="cinema"] .editorial-header .catalog-button {
  background: var(--ui-canvas);
  color: var(--ui-text);
}
.editorial-layout[data-editorial-view="cinema"] [data-section-kind="gallery"] .catalog-raster {
  aspect-ratio: var(--presentation-media-ratio, 3 / 2);
  object-fit: var(--presentation-media-fit, cover);
}
.editorial-layout[data-editorial-view="cinema"] [data-section-kind="gallery"] .catalog-card {
  padding: 1rem;
  border-block: 1px solid var(--editorial-rule);
  background: var(--editorial-soft);
}
.editorial-layout[data-editorial-view="episode"] .editorial-stage {
  align-items: stretch;
  min-block-size: 15rem;
  padding: var(--editorial-pad);
  background: var(--editorial-tint);
  border-radius: 1.45rem;
}
.editorial-layout[data-editorial-view="episode"] .editorial-stage > [data-section-kind] { align-self: center; }
.editorial-layout[data-editorial-view="episode"] [data-section-kind="quote"] { max-inline-size: 63ch; }
.editorial-layout[data-editorial-view="watchlist"] .editorial-header {
  --editorial-title-size: 3.65rem;
  border-block-start: .22rem solid var(--editorial-accent);
}
.editorial-layout[data-editorial-view="watchlist"] [data-section-kind="cards"] .catalog-card {
  padding: 1rem 1.15rem;
  background: var(--editorial-tint);
  border-block-start: 0;
  border-inline-start: .28rem solid var(--editorial-accent);
}
.editorial-layout[data-editorial-view="games"] .editorial-header {
  --editorial-title-size: 5.5rem;
  padding: var(--editorial-pad);
  border: 1px solid var(--editorial-rule);
  background: linear-gradient(118deg, var(--editorial-soft), var(--editorial-tint));
}
.editorial-layout[data-editorial-view="games"] [data-section-kind="products"] .catalog-card {
  border: 1px solid var(--editorial-rule);
  background: var(--editorial-soft);
}
.editorial-layout[data-editorial-view="games"] [data-section-kind="products"] .catalog-card:not(.catalog-product-card) {
  padding: 1rem;
}

.editorial-layout[data-editorial-view="casefile"] .editorial-header {
  --editorial-title-size: 5.6rem;
  --editorial-title-width: 19ch;
  border-block-end: 1px solid var(--ui-text);
}
.editorial-layout[data-editorial-view="casefile"] [data-section-kind="facts"] {
  padding: 1.1rem;
  background: var(--editorial-tint);
}
.editorial-layout[data-editorial-view="services"] .editorial-header {
  --editorial-title-size: 5.6rem;
  padding-inline: var(--editorial-pad);
  background: var(--editorial-soft);
  border-inline-start: .3rem solid var(--editorial-accent);
}
.editorial-layout[data-editorial-view="services"] [data-section-kind="cards"] .catalog-card {
  padding-block: 1.2rem;
  border-block-start: .22rem solid var(--editorial-accent);
}
.editorial-layout[data-editorial-view="services"] [data-section-kind="pricing"] {
  padding: clamp(1rem, 3vw, 2rem);
  background: var(--editorial-tint);
}

@container catalog-editorial (min-width: 47rem) {
  .editorial-layout:not(.editorial-ordered):is([data-editorial-view="agenda"], [data-editorial-view="roster"],
    [data-editorial-view="wayfinding"], [data-editorial-view="campaign"], [data-editorial-view="watchlist"],
    [data-editorial-view="casefile"], [data-editorial-view="services"], [data-editorial-view="broadcast"],
    [data-editorial-view="retreat"], [data-editorial-view="room"], [data-editorial-view="games"])
    .editorial-flow { grid-template-columns: minmax(0, 1.58fr) minmax(0, 1fr); }
  .editorial-layout:not(.editorial-ordered):is([data-editorial-view="roster"], [data-editorial-view="retreat"],
    [data-editorial-view="room"], [data-editorial-view="watchlist"], [data-editorial-view="services"],
    [data-editorial-view="games"]) .editorial-flow > :first-child { grid-column: 1 / -1; }
  .editorial-layout[data-editorial-view="agenda"] .catalog-timeline li {
    display: grid;
    grid-template-columns: minmax(5rem, .45fr) minmax(0, 1fr);
    gap: .35rem .85rem;
  }
  .editorial-layout[data-editorial-view="agenda"] .catalog-timeline li > p:last-child {
    grid-column: 2;
    margin: 0;
  }
  .editorial-layout[data-editorial-view="room"] .catalog-photo-gallery {
    grid-template-columns: minmax(0, 1.9fr) minmax(0, 1fr);
  }
}
.editorial-layout.editorial-ordered .editorial-flow { grid-template-columns: minmax(0, 1fr); }
"""


LANDING_STYLE = _LANDING_BASE + """
.landing-specimen {
  container: builtin-landing / inline-size;
  --landing-rule: color-mix(in srgb, var(--ui-border) 72%, var(--ui-action));
  --landing-surface: color-mix(in srgb, var(--ui-canvas) 91%, var(--ui-action));
  gap: var(--presentation-gap, clamp(1.5rem, 4.2vw, 4rem));
  padding-block: clamp(1rem, 3.3vw, 2.25rem) 3.65rem;
}
.landing-specimen .landing-hero {
  display: grid;
  align-content: center;
  justify-items: start;
  gap: clamp(.55rem, 1.5vw, 1.05rem);
  padding: clamp(1.35rem, 5vw, 4.6rem);
  border: 1px solid var(--landing-rule);
  border-start-end-radius: clamp(.95rem, 5vw, 3.3rem);
  background: var(--landing-surface);
  color: var(--ui-text);
  text-align: start;
}
.landing-specimen .landing-hero #landing-title {
  max-inline-size: 15ch;
  margin: 0;
  font-size: clamp(2.5rem, 6.5vw, 5.85rem);
  font-weight: 720;
  line-height: 1.02;
  text-wrap: balance;
}
.landing-specimen[dir="ltr"] #landing-title { letter-spacing: -.06em; }
.landing-specimen .landing-hero .landing-intro {
  max-inline-size: 43ch;
  margin: 0;
  font-size: clamp(1rem, 2vw, 1.24rem);
}
.landing-specimen .landing-cta { margin-block-start: .5rem; }
.landing-specimen #landing-features { border-block-start: 1px solid var(--landing-rule); padding-block-start: 1.1rem; }
.landing-specimen #landing-features-title { font-size: clamp(1.5rem, 4vw, 2.5rem); }
.landing-specimen .landing-features {
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 14rem), 1fr));
  gap: .75rem 1.5rem;
}
.landing-specimen .landing-card {
  padding: .8rem 0 1rem;
  background: transparent;
  color: inherit;
  border: 0;
  border-radius: 0;
  border-block-start: .15rem solid var(--landing-rule);
}
.landing-specimen .landing-card h3 { line-height: 1.3; }
.landing-specimen .landing-card p { max-inline-size: 60ch; }
@container builtin-landing (min-width: 44rem) {
  .landing-specimen .landing-hero { grid-template-columns: minmax(0, 1.6fr) minmax(10rem, .9fr); }
  .landing-specimen .landing-hero::after {
    content: '';
    grid-column: 2;
    grid-row: 1 / span 3;
    align-self: stretch;
    justify-self: stretch;
    min-block-size: 14rem;
    border: 1px solid var(--landing-rule);
    border-radius: 38% 8% 38% 8%;
    background:
      radial-gradient(ellipse at 58% 32%, var(--landing-surface) 0 12%, transparent 12.5%),
      repeating-linear-gradient(145deg, transparent 0 13px, var(--landing-rule) 14px 15px, transparent 16px 24px),
      linear-gradient(30deg, var(--ui-canvas), var(--landing-rule));
  }
}
"""


CONTENT_STYLE = _CONTENT_BASE + """
.content-specimen {
  grid-template-columns: minmax(0, 1fr);
  align-items: start;
  gap: var(--presentation-gap, clamp(1.4rem, 3.9vw, 3.65rem));
  padding-block: clamp(1.1rem, 4vw, 2.6rem) 4rem;
  --edition-rule: color-mix(in srgb, var(--ui-border) 75%, var(--ui-action));
  --edition-wash: color-mix(in srgb, var(--ui-canvas) 91%, var(--ui-action));
  --edition-serif: 'Iowan Old Style', 'Palatino Linotype', Palatino, Georgia, serif;
}
.content-specimen > header {
  display: grid;
  justify-items: center;
  gap: .65rem;
  padding-block: clamp(1.05rem, 4vw, 2.8rem);
  border-block: 1px solid var(--ui-text);
  text-align: center;
}
.content-specimen > header h1 {
  max-inline-size: 23ch;
  margin: 0;
  font: 550 clamp(2.65rem, 7vw, 6rem) / .99 var(--edition-serif);
  text-wrap: balance;
}
.content-specimen > header > p { max-inline-size: 56ch; margin: 0; }
.content-specimen .content-cta {
  justify-content: center;
  padding-inline: .25rem;
  border-radius: 0;
  background: transparent;
  color: inherit;
  text-decoration: underline;
  text-underline-offset: .22em;
}
.content-specimen .content-featured {
  align-content: center;
  padding: clamp(1.25rem, 5vw, 3.8rem);
  border-color: var(--edition-rule);
  border-radius: .12rem;
  background: var(--edition-wash);
  color: var(--ui-text);
}
.content-specimen .content-featured > p:first-child {
  margin-block: 0 1.15rem;
  font-size: .94rem;
  font-weight: 690;
}
.content-specimen .content-featured h2 {
  margin: 0;
  font: 550 clamp(1.9rem, 4.7vw, 3.8rem) / 1.05 var(--edition-serif);
  text-wrap: balance;
}
.content-specimen .content-featured > p:last-child { max-inline-size: 44ch; }
.content-specimen .content-index > h2 { font: 550 clamp(1.55rem, 3.4vw, 2.5rem) / 1.1 var(--edition-serif); }
.content-specimen .content-grid { gap: 0; grid-template-columns: minmax(0, 1fr); }
.content-specimen .content-card {
  padding: .9rem 0;
  background: transparent;
  color: inherit;
  border: 0;
  border-radius: 0;
  border-block-start: 1px solid var(--edition-rule);
}
.content-specimen .content-card p { margin-block-start: .3rem; }
.content-specimen .content-group-links { border-block-start: 1px solid var(--edition-rule); }
@media (min-width: 52rem) {
  .content-specimen:not([data-presentation-width="reading"]) {
    grid-template-columns: minmax(0, 1.3fr) minmax(0, 1fr);
  }
  .content-specimen > :not(.content-featured, .content-index) { grid-column: 1 / -1; }
  .content-specimen .content-featured { display: grid; min-block-size: 20rem; }
}
"""
