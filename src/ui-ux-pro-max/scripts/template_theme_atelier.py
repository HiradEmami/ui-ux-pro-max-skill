"""The ``atelier`` design theme: a warm editorial studio.

Mood: a well-made printed quarterly or a design studio's monograph. Warm paper
canvas, deep ink, one terracotta accent used sparingly, an olive second voice,
nearly square corners, hairline rules instead of boxes, small-caps labels and a
confident serif display. ``docs/templates/themes.md`` (the worked example at the
end) records every decision and why.

The module follows the theme standard: it builds one ``Theme`` named ``THEME``
and registers it. Colours are only ever tokens in ``Theme.css``; the two
palettes below are the one place hex values live.
"""

from __future__ import annotations

import re

import template_typography
from template_themes import THEME_SLOTS, Theme, register_theme, theme_scope

THEME_ID = "atelier"
SCOPE = theme_scope(THEME_ID)

# The palette. Light is warm paper and ink; dark is the "night studio": a warm
# charcoal canvas, cream ink and an ember accent. Every text pair clears AA
# (palette_problems enforces it) and the accent also reads as text on the page.
_LIGHT = {
    "primary": "#B4432A",        # terracotta
    "on_primary": "#FFFFFF",
    "secondary": "#3E5B4C",      # deep olive
    "on_secondary": "#FFFFFF",
    "accent": "#D6A64A",         # ochre, the quiet third voice
    "on_accent": "#1C1915",
    "background": "#F5EFE4",     # paper
    "foreground": "#1C1915",     # warm ink
    "card": "#FBF8F1",           # ivory stock, a shade lighter than the paper
    "card_foreground": "#1C1915",
    "muted": "#EAE2D2",          # the deeper paper of a band
    "muted_foreground": "#5C5448",
    "border": "#D8CFBE",         # ink at about 17% on paper
    "destructive": "#A8261C",
    "on_destructive": "#FFFFFF",
    "ring": "#9A3722",
}
_DARK = {
    "primary": "#E27651",        # ember
    "on_primary": "#1B100A",
    "secondary": "#97BBA5",      # sage
    "on_secondary": "#0E1A13",
    "accent": "#E4B65C",
    "on_accent": "#1A1206",
    "background": "#171411",     # warm charcoal
    "foreground": "#F2EADB",     # cream
    "card": "#201C17",
    "card_foreground": "#F2EADB",
    "muted": "#2B251E",
    "muted_foreground": "#B9AD9B",
    "border": "#3B342B",
    "destructive": "#F29184",
    "on_destructive": "#220B07",
    "ring": "#F0A07F",
}


def _palette(colors):
    return {f"--color-{role.replace('_', '-')}": value for role, value in colors.items()}


PALETTE = {"light": _palette(_LIGHT), "dark": _palette(_DARK)}

# Seven decorations, each earning its place. Targets that are literal selectors
# are scoped by the standard. See the worked example in themes.md.
DECORATIONS = (
    ("paper-grain", "page"),
    ("hairline-double-rule", "hero"),
    ("heading-rule", "main section > h2"),
    ("table-header-rule", "table"),
    ("quote-mark", "quote"),
    ("grow-underline", "nav a"),
    ("passe-partout", "main figure"),
)

# Blocks the templates fill with one solid colour. Atelier keeps them as colour
# blocks (square, with air), so one rule near the end of the CSS gives each family
# its colour and text back after the general rules have opened everything else.
_SLAB_FRAMES = ("overview", "sprint", "status", "dispatch", "terminal", "handover", "observatory")
_SLABS = {
    "slabP": ", ".join((
        ':is([data-redesign-layout="weekly"], [data-redesign-layout="decision"], '
        '[data-redesign-layout="investigation"]) .report-primary section',
        '[data-redesign-layout="incident"] .report-masthead',
        ".workspace-shell:is(" + ", ".join(f'[data-workspace-frame="{frame}"]' for frame in _SLAB_FRAMES)
        + ") .workspace-heading",
        '.workspace-panel[data-workspace-role="verdict"] > section',
        ".site-library > header",
    )),
    "slabA": '[data-redesign-layout="alert"] .report-primary section',
    "slabI": '.editorial-layout:is([data-editorial-view="marquee"], [data-editorial-view="cinema"]) .editorial-header',
}
_SLABS["slabs"] = ", ".join(_SLABS.values())

# Templates whose own narrow column is the design: a sign-in panel, a reading column.
# Atelier leaves their width alone.
_NARROW_PAGES = (
    "account-sign-in", "creative-case-study", "engineering-implementation-brief",
    "media-podcast-episode", "publish-case-study", "publish-newsroom", "work-meeting-notes",
)
_MASTHEAD = ".report-design > .report-masthead, .editorial-layout > .editorial-header, main > .commerce-heading"
_NARROW = "main:is(" + ", ".join(f'[data-fieldwork-page="{page}"]' for page in _NARROW_PAGES) + ")"

_SLOT_NAMES = "|".join(sorted(THEME_SLOTS, key=len, reverse=True))
_TOKEN = re.compile(rf"%({_SLOT_NAMES}|slabP|slabA|slabI|slabs|narrow|masthead|cta)%")


def _expand(source):
    """Write ``ATL`` for the theme scope, ``ROOT`` for the root rule, ``%slot%`` for a slot and ``%slabP%`` etc."""

    def token(match):
        name = match.group(1)
        if name in _SLABS:
            return f":is({_SLABS[name]})"
        if name == "narrow":
            return _NARROW
        if name == "masthead":
            return f":is({_MASTHEAD})"
        if name == "cta":
            return f":is({THEME_SLOTS['button']}, .book-command):not(.catalog-password-control button)"
        selector = THEME_SLOTS[name].strip()
        return f":is({selector})" if "," in selector else selector

    css = _TOKEN.sub(token, source)
    css = css.replace("ROOT", f":root{SCOPE}").replace("ATL", SCOPE)
    return "\n".join(line.rstrip() for line in css.splitlines() if line.strip()) + "\n"


# The sans for controls comes from a preset, so no font name is repeated here. It is written into each
# rule, not kept in a custom property: a custom property that holds a font stack must be routed by the
# typography roles (test_every_template_font_variable_is_covered).
_UI = template_typography.TYPE_PRESETS["humanist-sans"].body

# The author's presentation options win over atelier's own rhythm: the width rule skips a page that names a
# width, and the density tokens, set only on a page that names a density, come before atelier's values.
# In print, ROOT repeats the theme attribute: the palettes of a switchable site are one attribute deeper
# than ROOT (see ``template_themes._palette_css``), so a plain ROOT would lose and print a dark page dark.
_CSS_SOURCE = """
/* Tokens */
ROOT {
  --atelier-rule: color-mix(in srgb, var(--color-foreground) 22%, var(--color-background));
  --atelier-hair: color-mix(in srgb, var(--color-foreground) 12%, var(--color-background));
  --atelier-strong: color-mix(in srgb, var(--color-foreground) 80%, var(--color-background));
  --atelier-wash: color-mix(in srgb, var(--color-muted) 50%, var(--color-background));
  --atelier-gutter: clamp(1.25rem, 0.5rem + 3.4vw, 3.5rem);
  --atelier-width: 76rem;
  --atelier-flow: clamp(2.5rem, 1.4rem + 4.6vw, 5.5rem);
  --atelier-gap: clamp(1.25rem, 0.8rem + 2vw, 2.5rem);
  --atelier-display: clamp(2.5rem, 1.1rem + 5.4vw, 5rem);
  --presentation-gap: var(--atelier-flow);
  --ui-control-radius: 2px;
  --ui-panel-radius: 2px;
  --desk-radius: 2px;
  --deco-ink: var(--atelier-rule);
  --deco-accent: var(--color-primary);
  --deco-soft: color-mix(in srgb, var(--color-primary) 9%, transparent);
  --deco-paper: var(--color-background);
}
ATL :is(main, .editorial-layout) {
  --editorial-hue: var(--color-primary);
  --editorial-accent: var(--color-primary);
  --report-rule: var(--atelier-rule);
  --report-wash: var(--atelier-wash);
  --report-leaf: transparent;
  --report-gap: var(--atelier-gap);
  --workspace-line: var(--atelier-rule);
  --workspace-tinted: var(--atelier-wash);
  --workspace-gutter: var(--atelier-gap);
  --landing-rule: var(--atelier-rule);
  --landing-surface: transparent;
  --public-line: var(--atelier-rule);
  --public-paper: transparent;
  --public-tint: var(--atelier-wash);
  --desk-line: var(--atelier-rule);
  --desk-muted: var(--atelier-wash);
  --desk-section-surface: transparent;
  --editorial-rule: var(--atelier-rule);
  --editorial-tint: var(--atelier-wash);
  --editorial-soft: transparent;
  --commerce-line: var(--atelier-rule);
  --commerce-tint: var(--atelier-wash);
  --commerce-wash: transparent;
  --fieldwork-reading-tint: var(--atelier-wash);
  --fieldwork-reading-rule: var(--atelier-rule);
  --edition-rule: var(--atelier-rule);
  --edition-wash: transparent;
  --dashboard-line: var(--atelier-rule);
  --dashboard-tint: var(--atelier-wash);
}
ATL main[data-presentation-density] { --workspace-gutter: var(--presentation-gap); }

ATL .product-delivery-book { --book-panel: var(--color-card); --book-trim: var(--atelier-rule); --book-lime: var(--color-card); }

/* Page */
ATL body { position: relative; background-color: var(--color-background); color: var(--color-foreground); border-block-start: 4px solid var(--color-primary); text-rendering: optimizeLegibility; -webkit-font-smoothing: antialiased; }
ATL body::before { content: ""; position: absolute; inset: 0; z-index: -1; pointer-events: none; background-color: color-mix(in srgb, var(--color-background) 55%, transparent); }
ATL main :where(*:not(input[type="radio"], input[type="checkbox"])) { border-radius: 2px; }
ATL ::selection { background: color-mix(in srgb, var(--color-primary) 26%, transparent); }
ATL %content%:not(%narrow%, [data-presentation-width]) { inline-size: min(calc(100% - 2 * var(--atelier-gutter)), var(--atelier-width)); max-inline-size: none; }
ATL %content% {
  margin-inline: auto;
  padding-block: var(--presentation-page-padding, clamp(1.5rem, 0.5rem + 3.5vw, 4rem) clamp(3.5rem, 2rem + 7vw, 8rem));
  background: transparent;
}

/* Display type */
ATL main h1 {
  font-size: var(--atelier-display);
  font-weight: 400;
  line-height: 1.08;
  letter-spacing: -0.026em;
  margin-block: 0 0.32em;
  padding-block-end: 0.08em;
  max-inline-size: 18ch;
  text-wrap: balance;
}
ATL :is(%narrow%, [data-presentation-width="reading"]) h1 { font-size: clamp(2.25rem, 1rem + 3.4vw, 3.6rem); }
ATL main:not([data-presentation-width=reading]) :is([class$="-hero"] h1, #landing-title) { font-size: clamp(2.75rem, 1rem + 7vw, 5.75rem); }
ATL main h2 { font-size: clamp(1.65rem, 1.15rem + 1.8vw, 2.7rem); font-weight: 400; line-height: 1.14; letter-spacing: -0.016em; margin-block: 0 0.55em; }
ATL main h3 { font-size: clamp(1.1rem, 1rem + 0.4vw, 1.4rem); font-weight: 600; line-height: 1.24; letter-spacing: -0.008em; }
ATL main :is(h1 + p, p[class$="-intro"], .workspace-intro > p, .report-masthead > p) {
  max-inline-size: 46ch;
  font-size: clamp(1.15rem, 1rem + 0.7vw, 1.5rem);
  line-height: 1.5;
  color: var(--color-muted-foreground);
  text-wrap: pretty;
}
ATL main p { max-inline-size: 68ch; }
ATL main :is(a, button, summary, input, select, textarea, [tabindex]):focus-visible { outline: 2px solid var(--ui-focus, var(--color-ring)); outline-offset: 3px; }
ATL section[tabindex]:focus-visible { outline-color: var(--color-ring); }

/* Heroes: open, with air */
ATL %hero% {
  background-color: transparent;
  border: 0;
  border-radius: 0;
  box-shadow: none;
  padding-inline: 0;
  padding-block: clamp(1.5rem, 0.5rem + 3vw, 3.5rem) clamp(1.75rem, 0.75rem + 3vw, 3.75rem);
}
@media (min-width: 62rem) {
  ATL %masthead% {
    display: grid;
    grid-template-columns: minmax(0, 1.6fr) minmax(15rem, 1fr);
    column-gap: clamp(2rem, 6vw, 6rem);
    align-items: start;
    justify-items: start;
    text-align: start;
  }
  ATL %masthead% > h1 { grid-column: 1; grid-row: 1 / span 2; }
  ATL %masthead% > p { grid-column: 2; grid-row: 1; align-self: end; max-inline-size: 40ch; margin: 0; }
  ATL %masthead% > a { grid-column: 2; grid-row: 2; }
  ATL %narrow% :is(.report-masthead, .editorial-header, .commerce-heading) { display: block; }
}

/* Sections */
ATL main :is(section[data-section-kind], main > section) {
  background: transparent;
  border: 0;
  border-radius: 0;
  box-shadow: none;
  padding-inline: 0;
  padding-block: var(--presentation-panel-padding, clamp(1rem, 0.6rem + 1.6vw, 2rem)) 0;
}
ATL main :is(h1 + p, p[class$="-intro"], .workspace-intro > p) + :is(a, button) { margin-block-start: clamp(1rem, 0.6rem + 1.2vw, 1.75rem); }
ATL main details { border: 0; border-block-end: 1px solid var(--atelier-rule); border-radius: 0; padding-inline: 0; }
ATL main summary { min-block-size: 44px; font-weight: 600; }

/* Links and navigation */
ATL %link% {
  color: inherit;
  text-decoration-line: underline;
  text-decoration-color: color-mix(in srgb, currentColor 40%, transparent);
  text-decoration-thickness: 1px;
  text-underline-offset: 0.22em;
  transition: text-decoration-color 160ms ease, text-decoration-thickness 160ms ease;
}
ATL %link%:hover { text-decoration-color: currentColor; text-decoration-thickness: 2px; }
ATL nav a { font-family: __UI__; font-size: 0.875rem; font-weight: 600; font-variant-caps: all-small-caps; letter-spacing: 0.1em; text-decoration: none; color: inherit; }
ATL nav { border-radius: 0; }
ATL nav a[aria-current="page"] { background-color: transparent; color: inherit; font-weight: 700; }
ATL :is(.site-layout-header, .site-layout-footer, .site-layout-navigation) { background-color: transparent; border-color: var(--atelier-rule); }
ATL footer { padding-block: clamp(1.25rem, 0.8rem + 1.6vw, 2.25rem); font-family: __UI__; font-size: 0.9375rem; }

/* Buttons */
ATL %cta% {
  border-radius: 2px;
  font-family: __UI__;
  font-size: 0.8125rem;
  font-weight: 600;
  letter-spacing: 0.11em;
  text-transform: uppercase;
  min-block-size: 46px;
  padding-inline: 1.5rem;
  border: 1px solid var(--color-primary);
  box-shadow: none;
  text-decoration: none;
  transition: background-color 180ms ease, color 180ms ease, border-color 180ms ease;
}
ATL %cta% { background-color: var(--color-primary); color: var(--color-on-primary); }
ATL %cta%:hover { background-color: var(--color-foreground); border-color: var(--color-foreground); color: var(--color-background); transform: none; }

/* Cards: ruled panels */
ATL %card% {
  border: 1px solid var(--atelier-hair);
  border-block-start: 0;
  border-radius: 2px;
  background-color: var(--color-card);
  background-image: linear-gradient(var(--color-primary), var(--color-primary)), linear-gradient(var(--atelier-rule), var(--atelier-rule));
  background-repeat: no-repeat;
  background-size: 2.75rem 3px, 100% 1px;
  background-position: 0 0, 0 0;
  color: var(--color-card-foreground);
  box-shadow: none;
  padding: clamp(1.25rem, 0.9rem + 1vw, 1.75rem) clamp(1rem, 0.7rem + 1vw, 1.6rem) clamp(1rem, 0.7rem + 1vw, 1.6rem);
}
ATL %card%:dir(rtl) { background-position: 100% 0, 0 0; }

/* Figures */
ATL :is(.catalog-stat, .dashboard-kpi) dd { font-size: clamp(2.25rem, 1.5rem + 2.6vw, 3.9rem); font-weight: 400; line-height: 1; }
ATL :is(.catalog-stat, .dashboard-kpi) { background: transparent; border: 0; border-block-start: 1px solid var(--atelier-strong); border-radius: 0; box-shadow: none; padding-inline: 0; padding-block: 0.9rem 0.4rem; }
ATL main :is(.dashboard-kpis, dl.catalog-grid) { background: transparent; border: 0; border-radius: 0; gap: var(--atelier-gap); overflow: visible; }
ATL .dashboard-nav { background: transparent; border: 0; box-shadow: none; padding: 0; gap: 0.25rem 1.25rem; }
ATL .dashboard-nav a { background: transparent; border-radius: 0; padding: 0.4rem 0; }
ATL .catalog-facts > div { border-block-end-color: var(--atelier-rule); }
ATL main blockquote { margin-inline: 0; padding-inline: 0; border: 0; font-style: italic; }

/* Forms */
ATL %field% {
  border: 1px solid color-mix(in srgb, var(--color-foreground) 42%, transparent);
  border-radius: 2px;
  background: var(--color-card);
  color: var(--color-card-foreground);
  min-block-size: 46px;
  padding: 0.6rem 0.85rem;
  font-family: inherit;
  font-size: 1rem;
}
ATL %field%:focus-visible { outline: 2px solid var(--color-ring); outline-offset: 2px; border-color: var(--color-ring); }
ATL main :is(input[type="checkbox"], input[type="radio"]) { accent-color: var(--color-primary); }
ATL main ::placeholder { color: var(--color-muted-foreground); opacity: 1; }
ATL main :is(.badge, [class$="-badge"], .book-status) { border: 1px solid currentColor; border-radius: 2px; background-color: transparent; padding: 0.1em 0.65em; font-family: __UI__; font-variant-caps: all-small-caps; letter-spacing: 0.08em; }
ATL main label { font-variant-caps: all-small-caps; letter-spacing: 0.08em; font-size: 1.0625rem; }

/* Tables */
ATL %table% { font-variant-numeric: lining-nums tabular-nums; inline-size: 100%; background-color: transparent; }
ATL %table% :is(thead, thead th, tbody tr, tbody :is(th, td)) { background-color: transparent; color: inherit; }
ATL main :is(.catalog-table, .dashboard-table-region) { background: transparent; border: 0; border-radius: 0; box-shadow: none; }
ATL main :is(.catalog-grid, [class$="-grid"], [class$="-features"]) { gap: var(--atelier-gap); }
ATL main figure { --deco-paper: var(--color-card); }
ATL main li::marker { color: var(--color-primary); }

/* Colour blocks */
ATL %slabP% { background-color: var(--color-primary); color: var(--color-on-primary); --ui-focus: var(--color-on-primary); }
ATL %slabA% { background-color: var(--color-accent); color: var(--color-on-accent); --ui-focus: var(--color-on-accent); }
ATL %slabI% { background-color: var(--color-foreground); color: var(--color-background); --ui-focus: var(--color-background); }
ATL %slabs% { padding: clamp(1.5rem, 1rem + 2.6vw, 3.25rem); border-radius: 2px; --deco-accent: currentColor; }
ATL %slabs% :is(p, h1 + p, [class*="-card"], article) { background-color: transparent; background-image: none; color: inherit; }
ATL %slabs% :is([class*="-card"], article) { border-color: color-mix(in srgb, currentColor 30%, transparent); }
ATL %slabP% %button% { background-color: var(--color-on-primary); border-color: var(--color-on-primary); color: var(--color-primary); }
ATL %slabI% %button% { background-color: var(--color-background); border-color: var(--color-background); color: var(--color-foreground); }
ATL %slabP% %button%:hover { background-color: var(--color-primary); border-color: var(--color-on-primary); color: var(--color-on-primary); }
ATL %slabI% %button%:hover { background-color: color-mix(in srgb, currentColor 8%, var(--color-card)); }

/* Print: ink on paper */
@media print {
  ROOT[data-design-theme] { color-scheme: light; --color-background: Canvas; --color-card: Canvas; --color-muted: Canvas; --color-foreground: CanvasText; --color-card-foreground: CanvasText; --color-muted-foreground: CanvasText; --color-border: GrayText; }
  ATL body { border-block-start: 0; }
  ATL body::before { content: none; }
  ATL %slabs% { background-color: transparent; color: CanvasText; border: 1px solid CanvasText; }
  ATL %cta% { background-color: transparent; color: CanvasText; border-color: CanvasText; }
}

@media (prefers-reduced-motion: reduce) {
  ATL %link%, ATL %cta%, ATL nav a { transition: none; }
}
"""

CSS = _expand(_CSS_SOURCE.replace("__UI__", _UI))

THEME = Theme(
    id=THEME_ID,
    name="Atelier",
    summary="A warm editorial studio: paper and ink, one terracotta accent, a confident serif, hairline rules.",
    palette=PALETTE,
    typography="editorial-serif",
    decorations=DECORATIONS,
    css=CSS,
    # The defaults give `--design-theme atelier` its finished look. Atelier is a printed quarterly, so its
    # set is `editorial` (the one whose summary describes it: it only adds what atelier does not already
    # place by hand, and never fights the theme's restraint). Its motion is `still`, like every theme's
    # (owner decision D18, 2026-12-02): motion is opt-in with `--motion-profile calm|lively|playful`.
    # `--decoration-set none` and `--motion-profile none` turn the defaults off.
    decoration_set="editorial",
    motion_profile="still",
)

register_theme(THEME, check=False)
