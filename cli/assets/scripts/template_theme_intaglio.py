"""The ``intaglio`` design theme: an engraved archive.

Mood: a bank note, a land registry, a certificate cut into a copper plate.
Cool stone paper, prussian ink, a little brass, small-caps headings, double
rules and square corners. The surfaces are the ``engraved`` material (inset
double borders, letterpress type, stamped controls); this module adds the
palette, the classic-book typography and the page character on top.
``docs/templates/themes.md`` has the worked notes.

The module follows the theme standard: one ``Theme`` named ``THEME``, then
``register_theme``. The two palettes are the only place hex values live.
"""

from __future__ import annotations

from template_materials import expand
from template_themes import Theme, register_theme

THEME_ID = "intaglio"

# Light is stone paper and prussian ink; dark is a night archive: a blue-black
# plate, bone-white ink and pale steel. Every text pair clears AA and every
# control edge clears 3:1 (the tests pin both).
_LIGHT = {
    "primary": "#1F3A5F",        # prussian ink
    "on_primary": "#FFFFFF",
    "secondary": "#2F6B5E",      # verdigris
    "on_secondary": "#FFFFFF",
    "accent": "#B08A2E",         # brass, for rules and ticks
    "on_accent": "#17130A",
    "background": "#ECEFE7",     # stone paper
    "foreground": "#131E29",     # blue-black ink
    "card": "#F6F8F1",           # a lighter stock for the plates
    "card_foreground": "#131E29",
    "muted": "#DFE4D8",
    "muted_foreground": "#46525C",
    "border": "#BFC6B8",
    "destructive": "#9B2226",
    "on_destructive": "#FFFFFF",
    "ring": "#1F3A5F",
}
_DARK = {
    "primary": "#8FB4E3",        # pale steel
    "on_primary": "#0A1520",
    "secondary": "#7DC6B4",
    "on_secondary": "#08170F",
    "accent": "#D9B866",
    "on_accent": "#171106",
    "background": "#0E1620",     # blue-black plate
    "foreground": "#E7EADF",     # bone
    "card": "#152130",
    "card_foreground": "#E7EADF",
    "muted": "#1D2B3B",
    "muted_foreground": "#A9B4BF",
    "border": "#2C3B4C",
    "destructive": "#F29B9B",
    "on_destructive": "#1F0707",
    "ring": "#9DBFEA",
}


def _palette(colors):
    return {f"--color-{role.replace('_', '-')}": value for role, value in colors.items()}


PALETTE = {"light": _palette(_LIGHT), "dark": _palette(_DARK)}

# Two quiet ornaments of our own. Everything else comes from the decoration set
# (editorial by default). Neither uses a channel the engraved material sets.
DECORATIONS = (
    ("laurel-sprig", "main section > h2"),
    ("quote-mark", "quote"),
)

_CSS_SOURCE = """
/* Tokens */
ROOT {
  --deco-accent: var(--color-accent);
  --deco-soft: color-mix(in srgb, var(--color-accent) 12%, transparent);
  --intaglio-gap: clamp(1.25rem, 0.8rem + 1.8vw, 2.25rem);
  --presentation-gap: var(--intaglio-gap);
  --report-gap: var(--intaglio-gap);
  --workspace-gutter: var(--intaglio-gap);
  --dashboard-gap: var(--intaglio-gap);
}

/* Page: a thick-thin rule across the top, like the border of a certificate */
ATL body { border-block-start: 6px double var(--color-primary); text-rendering: optimizeLegibility; }
ATL ::selection { background: color-mix(in srgb, var(--color-accent) 40%, transparent); }

/* Type: cut capitals, even rhythm, lining figures */
ATL main h1 {
  font-weight: 600;
  font-variant-caps: small-caps;
  line-height: 1.1;
  letter-spacing: 0.03em;
  margin-block: 0 0.3em;
  padding-block-end: 0.06em;
  max-inline-size: 24ch;
  text-wrap: balance;
}
ATL main h2 { font-size: clamp(1.4rem, 1.1rem + 1.2vw, 2rem); font-weight: 600; font-variant-caps: small-caps; letter-spacing: 0.05em; line-height: 1.2; }
ATL main h3 { font-weight: 700; line-height: 1.25; }
ATL main :is(th, dt, label) { font-variant-caps: all-small-caps; letter-spacing: 0.08em; }
ATL main :is(h1 + p, p[class$="-intro"], .workspace-intro > p, .report-masthead > p) { max-inline-size: 52ch; line-height: 1.55; text-wrap: pretty; }
ATL main p { max-inline-size: 68ch; }
ATL main :is(table, dl, [class$="-stat"], [class$="-kpi"]) { font-variant-numeric: lining-nums tabular-nums; }

/* Links: ink with a brass underline */
ATL %link% {
  color: inherit;
  font-weight: 600;
  text-decoration-line: underline;
  text-decoration-color: var(--color-accent);
  text-decoration-thickness: 2px;
  text-underline-offset: 0.22em;
}
ATL %link%:hover { text-decoration-color: currentColor; }
ATL nav a { font-variant-caps: all-small-caps; font-weight: 600; letter-spacing: 0.1em; text-decoration: none; }

/* Controls: small-caps labels on a stamped plate */
ATL %cta% {
  font-size: 1rem;
  font-weight: 700;
  font-variant-caps: all-small-caps;
  letter-spacing: 0.1em;
  min-block-size: 46px;
  padding-inline: 1.4rem;
  text-decoration: none;
}
ATL %field% { min-block-size: 46px; font-size: 1rem; }
ATL main :is(input[type="checkbox"], input[type="radio"]) { accent-color: var(--color-primary); }
ATL main li::marker { color: var(--color-accent); }

/* Cards: the double border takes 4px, so give the content air */
ATL %card% { padding: clamp(1.1rem, 0.8rem + 1vw, 1.6rem); }

@media print {
  ATL body { border-block-start: 0; }
}
"""

CSS = expand(_CSS_SOURCE, THEME_ID)

THEME = Theme(
    id=THEME_ID,
    name="Intaglio",
    summary="An engraved archive: stone paper, prussian ink and brass, small caps, double rules, square corners.",
    palette=PALETTE,
    typography="classic-book",
    decorations=DECORATIONS,
    css=CSS,
    material="engraved",
    decoration_set="editorial",
    motion_profile="still",
)

register_theme(THEME, check=False)
