"""Task-focused compositions for discovery, visits, sales, and editorial pages."""

_WORKFLOW_KEYS = {
    "discovery-collection": (
        "shop-catalog", "shop-collections", "community-volunteer",
        "event-speaker-directory", "property-listing-browser", "media-watchlist",
        "media-game-discovery", "recreation-equipment-reserve",
    ),
    "discovery-gallery-detail": (
        "publish-portfolio", "stay-retreat-home", "stay-room-detail",
        "property-listing-detail", "museum-exhibit-guide", "media-screening-guide",
        "creative-portfolio", "creative-exhibition-archive", "recreation-sports-facility",
    ),
    "discovery-product-detail": ("shop-product",),
    "discovery-request": (
        "product-demo", "event-workshop-registration", "event-waitlist",
        "stay-reservation-request", "property-viewing-request",
        "property-maintenance-portal", "creative-project-inquiry",
    ),
    "discovery-agenda": (
        "shop-order-status", "publish-changelog", "community-event-detail",
        "event-conference-agenda", "event-festival-lineup", "stay-trip-itinerary",
        "archive-reading-room-booking", "museum-conservation-case",
        "media-release-calendar", "media-broadcast-guide", "recreation-pool-sessions",
    ),
    "discovery-editorial": (
        "publish-newsroom", "publish-case-study", "community-member-profile",
        "media-podcast-episode", "creative-case-study",
    ),
    "discovery-comparison": (
        "product-compare", "stay-dining-menu",
        "creative-studio-services", "recreation-park-guide",
    ),
    "discovery-pricing": ("product-pricing",),
    "discovery-cart-review": ("shop-cart",),
    "discovery-guide": (
        "shop-returns", "product-onboarding", "publish-documentation",
        "event-venue-guide", "stay-guest-guide", "property-move-in-guide",
        "archive-digitization-guide", "creative-asset-brief",
    ),
    "discovery-reference": (
        "community-forum-index", "property-building-overview", "library-catalog-record",
        "archive-finding-aid", "recreation-campground-map",
    ),
    "discovery-feature": (
        "product-launch", "product-feature", "product-integrations", "event-webinar",
    ),
}
WORKFLOWS = {key: name for name, keys in _WORKFLOW_KEYS.items() for key in keys}

_PRIMARY_KINDS = {
    "discovery-collection": {"cards", "products"},
    "discovery-gallery-detail": {"gallery"},
    "discovery-product-detail": {"gallery"},
    "discovery-request": {"form"},
    "discovery-agenda": {"timeline", "table", "facts"},
    "discovery-editorial": {"articles", "quote", "facts"},
    "discovery-comparison": {"pricing", "table", "cards", "list"},
    "discovery-pricing": {"pricing"},
    "discovery-cart-review": {"table"},
    "discovery-guide": {"steps", "navigation", "table", "list"},
    "discovery-reference": {"facts", "navigation", "stats"},
    "discovery-feature": {"cards", "steps", "callout"},
}

STYLE = """
.catalog-page :is(.discovery-head, .discovery-primary, .discovery-related, .discovery-columns) {
  min-inline-size: 0;
}
.catalog-page .discovery-head {
  display: grid;
  gap: .65rem;
  justify-items: start;
  width: 100%;
  padding: 0;
  border: 0;
}
.catalog-page .discovery-head h1 {
  max-inline-size: 29ch;
  margin: 0;
  font-size: clamp(1.85rem, 4vw, 3.1rem);
}
.catalog-page .discovery-head p { max-inline-size: 64ch; margin: 0; }
.catalog-page .discovery-head .discovery-link {
  display: inline-flex;
  min-block-size: 44px;
  min-inline-size: 44px;
  align-items: center;
  color: inherit;
  font-weight: 700;
  text-underline-offset: .18em;
}
.catalog-page :is(.discovery-related, .discovery-columns) {
  display: grid;
  gap: 1.1rem;
}
.catalog-page .discovery-primary > section:focus-visible {
  outline-color: var(--color-foreground);
}
.catalog-page .discovery-related > section { min-width: 0; }
.catalog-page .discovery-primary :is(.catalog-card, .catalog-stat) { background: var(--color-card); color: var(--color-card-foreground); }

[data-template-workflow="discovery-collection"] > .discovery-head {
  background: var(--color-muted);
  color: var(--color-muted-foreground);
  border-radius: .85rem;
  padding: clamp(1rem, 3.6vw, 2.25rem);
}
[data-template-workflow="discovery-collection"] .discovery-primary > section {
  background: transparent;
  border: 0;
  padding-inline: 0;
}
[data-template-workflow="discovery-collection"] .discovery-primary .catalog-grid {
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 14rem), 1fr));
}
[data-template-workflow="discovery-collection"] .discovery-primary .catalog-card {
  min-block-size: 7rem;
  border-block-start: .22rem solid var(--color-primary);
}
.catalog-page[data-template-key="shop-catalog"] > .discovery-head {
  gap: .4rem;
  padding: clamp(.85rem, 2.5vw, 1.6rem);
}
.catalog-page[data-template-key="shop-catalog"] .catalog-grid--products .catalog-product-card {
  border-block-start-width: 1px;
}
.catalog-page[data-template-key="shop-catalog"] .catalog-product-info {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  align-items: center;
  gap: .2rem .75rem;
}
.catalog-page[data-template-key="shop-catalog"] .catalog-product-info p { margin: 0; }
.catalog-page[data-template-key="shop-catalog"] .catalog-product-info > p:last-child {
  grid-column: 1 / -1;
}

.discovery-product-summary {
  display: grid;
  min-inline-size: 0;
  gap: .85rem;
  justify-items: stretch;
}
.discovery-product-summary > .catalog-button { justify-self: start; }
.discovery-product-summary > section {
  padding: clamp(.8rem, 2.5vw, 1.25rem);
  border-inline-start: .2rem solid var(--color-primary);
}
.discovery-product-summary > section > h2,
[data-template-workflow="discovery-product-detail"] .discovery-primary > section > h2 {
  font-size: clamp(1.15rem, 2.5vw, 1.4rem);
}
.discovery-product-summary .catalog-facts { margin-block: .4rem 0; }
.discovery-product-summary .catalog-facts > div:last-child { border: 0; }
[data-template-workflow="discovery-product-detail"] .discovery-primary > section {
  padding-inline: 0;
  border: 0;
  background: transparent;
}

[data-template-workflow="discovery-gallery-detail"] .discovery-stage {
  border-block: 1px solid var(--color-border);
  padding-block: clamp(.85rem, 3vw, 2rem);
}
[data-template-workflow="discovery-gallery-detail"] .discovery-primary > section {
  background: var(--color-muted);
  color: var(--color-muted-foreground);
  border: 0;
}
[data-template-workflow="discovery-gallery-detail"] .discovery-primary .catalog-grid {
  grid-template-columns: minmax(0, 1fr);
}
[data-template-workflow="discovery-gallery-detail"] .discovery-primary .catalog-card {
  padding: clamp(.8rem, 2.2vw, 1.35rem);
}

[data-template-workflow="discovery-request"] .discovery-intake {
  align-items: start;
}
[data-template-workflow="discovery-request"] .discovery-intake .discovery-head {
  border-inline-start: .25rem solid var(--color-primary);
  padding-inline-start: 1rem;
}
[data-template-workflow="discovery-request"] .discovery-primary > section {
  padding: clamp(1rem, 4vw, 2.1rem);
  background: var(--color-card);
  color: var(--color-card-foreground);
}
[data-template-workflow="discovery-request"] .discovery-primary .catalog-form { max-inline-size: none; }

[data-template-workflow="discovery-agenda"] > .discovery-head {
  padding-block-end: .75rem;
  border-block-end: .22rem solid var(--color-primary);
}
[data-template-workflow="discovery-agenda"] .discovery-primary > section {
  padding-inline: clamp(.9rem, 3vw, 2rem);
}
[data-template-workflow="discovery-agenda"] .discovery-primary .catalog-timeline {
  display: grid;
  gap: .45rem;
}
[data-template-workflow="discovery-agenda"] .discovery-primary .catalog-timeline > li {
  border-inline-start-color: var(--color-primary);
  background: var(--color-muted);
  color: var(--color-muted-foreground);
}
[data-template-workflow="discovery-agenda"] .discovery-primary .catalog-timeline > li > p:first-child {
  font-weight: 700;
  font-variant-numeric: tabular-nums;
}

.catalog-page[data-template-workflow="discovery-editorial"] {
  max-inline-size: 51rem;
}
[data-template-workflow="discovery-editorial"] > .discovery-head {
  padding-block-end: 1rem;
  border-block-end: 1px solid var(--color-border);
}
[data-template-workflow="discovery-editorial"] > .discovery-head h1 {
  max-inline-size: 23ch;
  font-family: Georgia, serif;
  font-size: clamp(2rem, 5vw, 3.65rem);
  line-height: 1.12;
}
[data-template-workflow="discovery-editorial"] :is(.discovery-primary,.discovery-related) > section {
  border: 0;
  border-block-end: 1px solid var(--color-border);
  border-radius: 0;
  padding-inline: 0;
  background: transparent;
}
[data-template-workflow="discovery-editorial"] .catalog-card {
  border-inline: 0;
  border-block-end: 0;
  border-radius: 0;
}
[data-template-workflow="discovery-editorial"] .discovery-primary .catalog-grid { grid-template-columns: minmax(0, 1fr); }
[data-template-workflow="discovery-editorial"] .discovery-primary blockquote {
  margin: 1rem 0 .5rem;
  border-inline-start-color: var(--color-primary);
  font-family: Georgia, serif;
  font-size: clamp(1.2rem, 3vw, 1.75rem);
}

:is([data-template-workflow="discovery-comparison"], [data-template-workflow="discovery-pricing"]) .discovery-head {
  justify-items: center;
  text-align: center;
}
:is([data-template-workflow="discovery-comparison"], [data-template-workflow="discovery-pricing"]) .discovery-primary h2 { text-align: center; }
:is([data-template-workflow="discovery-comparison"], [data-template-workflow="discovery-pricing"]) .discovery-primary .catalog-grid {
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 13rem), 1fr));
}
:is([data-template-workflow="discovery-comparison"], [data-template-workflow="discovery-pricing"]) .discovery-primary .catalog-card {
  border-block-start-width: .2rem;
  border-block-start-color: var(--color-primary);
}
:is([data-template-workflow="discovery-comparison"], [data-template-workflow="discovery-pricing"]) .catalog-table thead {
  background: var(--color-muted);
  color: var(--color-muted-foreground);
}

[data-template-workflow="discovery-cart-review"] .discovery-head {
  padding-block-end: .85rem;
  border-block-end: 1px solid var(--color-border);
}
[data-template-workflow="discovery-cart-review"] .discovery-total > section {
  border-block-start: .25rem solid var(--color-primary);
  background: var(--color-muted);
  color: var(--color-muted-foreground);
}
[data-template-workflow="discovery-cart-review"] .discovery-total .catalog-order dd { text-align: end; }

[data-template-workflow="discovery-guide"] .discovery-guide-content { display: grid; min-width: 0; gap: 1rem; }
[data-template-workflow="discovery-guide"] > .discovery-head h1 { font-size: clamp(1.75rem, 3vw, 2.5rem); }
[data-template-workflow="discovery-guide"] .catalog-nav {
  padding: .5rem;
  background: var(--color-muted);
  color: var(--color-muted-foreground);
  border-radius: .55rem;
}
[data-template-workflow="discovery-guide"] [data-section-kind="steps"] ol {
  margin-block-end: 0;
  padding-inline-start: 1.5rem;
}
[data-template-workflow="discovery-guide"] [data-section-kind="steps"] li + li {
  margin-block-start: .8rem;
  padding-block-start: .8rem;
  border-block-start: 1px solid var(--color-border);
}

[data-template-workflow="discovery-reference"] > .discovery-head {
  border-block: 1px solid var(--color-border);
  padding-block: 1rem;
}
[data-template-workflow="discovery-reference"] .discovery-primary > section {
  background: var(--color-muted);
  color: var(--color-muted-foreground);
}
[data-template-workflow="discovery-reference"] dd { margin-inline-start: 0; }

[data-template-workflow="discovery-feature"] .discovery-stage .discovery-head {
  background: var(--color-muted);
  color: var(--color-muted-foreground);
  padding: clamp(1.1rem, 5vw, 3rem);
  border-radius: .8rem;
  align-self: stretch;
  align-content: center;
}
[data-template-workflow="discovery-feature"] .discovery-primary .catalog-grid { grid-template-columns: minmax(0, 1fr); }

@media (min-width: 48rem) {
  [data-template-workflow="discovery-product-detail"] .discovery-stage {
    grid-template-columns: minmax(0, 1fr) minmax(0, 1.45fr);
    align-items: start;
  }
  [data-template-workflow="discovery-gallery-detail"] .discovery-stage {
    grid-template-columns: minmax(0, 1fr) minmax(0, 1.45fr);
    align-items: center;
  }
  [data-template-workflow="discovery-feature"] .discovery-stage,
  [data-template-workflow="discovery-collection"] > .discovery-related {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
  [data-template-workflow="discovery-request"] .discovery-intake {
    grid-template-columns: minmax(0, 1fr) minmax(0, 1.65fr);
  }
  [data-template-workflow="discovery-reference"] .discovery-reference-split {
    grid-template-columns: minmax(0, 1fr) minmax(0, 1.6fr);
  }
  [data-template-workflow="discovery-agenda"] .discovery-schedule,
  [data-template-workflow="discovery-cart-review"] .discovery-cart-paired {
    grid-template-columns: minmax(0, 1.6fr) minmax(0, 1fr);
    align-items: start;
  }
  [data-template-workflow="discovery-guide"] .discovery-guide-with-nav {
    grid-template-columns: minmax(9rem, .65fr) minmax(0, 2fr);
  }
  [data-template-workflow="discovery-guide"] .discovery-guide-with-nav > .catalog-nav { display: grid; }
}
"""


def _related(items):
    markup = "".join(item[2] for item in items)
    return f'<div class="discovery-related">{markup}</div>' if markup else ""


def render(profile, *, title, description, action, sections, rtl, navigation, action_href=None):
    """Place the most useful existing section where each workflow needs it."""
    primary_kinds = _PRIMARY_KINDS[profile]
    primary = next((item for item in sections if item[0].kind in primary_kinds), sections[0])
    action_href = action_href or f'href="#{primary[1]}"'
    remaining = [item for item in sections if item is not primary]
    link_class = "catalog-button" if profile in {
        "discovery-collection", "discovery-feature", "discovery-gallery-detail", "discovery-product-detail",
        "discovery-request", "discovery-pricing",
    } else "discovery-link"
    intro = f'<header class="discovery-head"><h1>{title}</h1><p>{description}</p>'
    link = f'<a class="{link_class}" {action_href}>{action}</a>'
    head = f"{intro}{link}</header>"
    lead = f'<div class="discovery-primary">{primary[2]}</div>'
    if profile == "discovery-product-detail":
        facts = next((item for item in remaining if item[0].kind == "facts"), None)
        summary = facts[2] if facts else ""
        return (
            f'<div class="discovery-columns discovery-stage"><div class="discovery-product-summary">'
            f'{intro}</header>{summary}{link}</div>{lead}</div>{navigation}'
            f'{_related(item for item in remaining if item is not facts)}'
        )
    related = _related(remaining)

    if profile in {"discovery-gallery-detail", "discovery-feature", "discovery-request"}:
        layout = "discovery-intake" if profile == "discovery-request" else "discovery-stage"
        return f'<div class="discovery-columns {layout}">{head}{lead}</div>{navigation}{related}'
    if profile == "discovery-agenda" and related:
        return f'{head}<div class="discovery-columns discovery-schedule">{lead}{related}</div>{navigation}'
    if profile == "discovery-reference" and related:
        return f'{head}{navigation}<div class="discovery-columns discovery-reference-split">{lead}{related}</div>'
    if profile == "discovery-guide":
        layout = "discovery-guide-with-nav" if navigation else ""
        return (
            f'{head}<div class="discovery-columns {layout}">{navigation}'
            f'<div class="discovery-guide-content">{lead}{related}</div></div>'
        )
    if profile == "discovery-cart-review":
        total = next((item for item in remaining if item[0].kind == "order"), None)
        if total:
            extras = _related(item for item in remaining if item is not total)
            return (
                f'{head}<div class="discovery-columns discovery-cart-paired">{lead}'
                f'<div class="discovery-total">{total[2]}</div></div>{navigation}{extras}'
            )
    if profile == "discovery-collection":
        return f"{head}{navigation}{lead}{related}"
    return f"{head}{lead}{related}{navigation}"
