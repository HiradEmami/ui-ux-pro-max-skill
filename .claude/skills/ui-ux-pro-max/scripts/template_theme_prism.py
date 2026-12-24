"""The ``prism`` design theme: frosted glass over a coloured light.

Mood: a modern operations console seen through a frosted window. An icy
canvas (a deep blue night in dark mode) with soft orbs of teal, violet and
rose behind it, translucent panels with a lit rim, a clean geometric sans and
quiet, confident spacing. The surfaces are the ``glass`` material; this module
adds the palette, the geometric typography and the page character.
``docs/templates/themes.md`` has the worked notes.

The module follows the theme standard: one ``Theme`` named ``THEME``, then
``register_theme``. The two palettes are the only place hex values live.
"""

from __future__ import annotations

from template_materials import expand
from template_themes import Theme, register_theme

THEME_ID = "prism"

# Light is an icy white with deep teal ink; dark is a blue night with aqua light.
# The muted text keeps a wide margin over AA (8.5:1 on the card, 7.4:1 on the canvas)
# so it still reads on the peak of a coloured orb or under a translucent panel.
_LIGHT = {
    "primary": "#0A6A83",        # deep teal
    "on_primary": "#FFFFFF",
    "secondary": "#6039B0",      # violet
    "on_secondary": "#FFFFFF",
    "accent": "#D6336C",         # rose
    "on_accent": "#FFFFFF",
    "background": "#E7F1F5",     # icy white
    "foreground": "#0C2230",
    "card": "#FFFFFF",
    "card_foreground": "#0C2230",
    "muted": "#D5E5EC",
    "muted_foreground": "#37505E",
    "border": "#B3CBD6",
    "destructive": "#B3261E",
    "on_destructive": "#FFFFFF",
    "ring": "#0A6A83",
}
_DARK = {
    "primary": "#5CCBE8",        # aqua
    "on_primary": "#04202A",
    "secondary": "#B79BFF",
    "on_secondary": "#150A33",
    "accent": "#FF8AB0",
    "on_accent": "#2B0716",
    "background": "#0A1420",     # blue night
    "foreground": "#E8F3F8",
    "card": "#122030",
    "card_foreground": "#E8F3F8",
    "muted": "#1A2C3E",
    "muted_foreground": "#A9BECB",
    "border": "#2A4054",
    "destructive": "#FF9C94",
    "on_destructive": "#2B0907",
    "ring": "#7BD6EE",
}


def _palette(colors):
    return {f"--color-{role.replace('_', '-')}": value for role, value in colors.items()}


PALETTE = {"light": _palette(_LIGHT), "dark": _palette(_DARK)}

# Two quiet glints of our own, on the parts the glass material draws with
# shadow and background only (a decoration may not share those channels).
DECORATIONS = (
    ("gradient-hairline", "card"),
    ("edge-light", "hero"),
)

_CSS_SOURCE = """
/* Tokens */
ROOT {
  --deco-accent: var(--color-secondary);
  --deco-accent-2: var(--color-primary);
  --prism-gap: clamp(1.25rem, 0.8rem + 1.9vw, 2.25rem);
  --presentation-gap: var(--prism-gap);
  --report-gap: var(--prism-gap);
  --workspace-gutter: var(--prism-gap);
  --dashboard-gap: var(--prism-gap);
}
ATL ::selection { background: color-mix(in srgb, var(--color-primary) 30%, transparent); }

/* Type: light, tight and clear */
ATL main h1 {
  font-weight: 600;
  line-height: 1.08;
  letter-spacing: -0.03em;
  margin-block: 0 0.3em;
  padding-block-end: 0.06em;
  max-inline-size: 24ch;
  text-wrap: balance;
}
ATL main h2 { font-size: clamp(1.5rem, 1.15rem + 1.5vw, 2.3rem); font-weight: 600; line-height: 1.15; letter-spacing: -0.02em; }
ATL main h3 { font-weight: 600; line-height: 1.25; letter-spacing: -0.01em; }
ATL main :is(h1 + p, p[class$="-intro"], .workspace-intro > p, .report-masthead > p) { max-inline-size: 50ch; line-height: 1.55; text-wrap: pretty; }
ATL main p { max-inline-size: 68ch; }
ATL main :is(table, dl, [class$="-stat"], [class$="-kpi"]) { font-variant-numeric: tabular-nums; }

/* Links and navigation */
ATL %link% {
  color: inherit;
  font-weight: 600;
  text-decoration-line: underline;
  text-decoration-color: color-mix(in srgb, var(--color-primary) 55%, transparent);
  text-decoration-thickness: 1.5px;
  text-underline-offset: 0.22em;
}
ATL %link%:hover { text-decoration-color: currentColor; }
ATL nav a { font-weight: 600; text-decoration: none; padding-inline: 0.85rem; }

/* Controls: glass keys with a lit rim */
ATL %cta% {
  font-size: 0.9375rem;
  font-weight: 600;
  letter-spacing: 0.01em;
  min-block-size: 46px;
  padding-inline: 1.4rem;
  text-decoration: none;
}
ATL %field% { min-block-size: 46px; font-size: 1rem; padding-inline: 1rem; }
ATL main :is(input[type="checkbox"], input[type="radio"]) { accent-color: var(--color-primary); }
ATL main li::marker { color: var(--color-primary); }

/* Panels: room for the rim light and the blur */
ATL %card% { padding: clamp(1.1rem, 0.8rem + 1vw, 1.6rem); }
ATL %stat% { padding: clamp(0.9rem, 0.7rem + 0.8vw, 1.3rem); }
ATL %stat% dd { font-weight: 600; }
"""

CSS = expand(_CSS_SOURCE, THEME_ID)

THEME = Theme(
    id=THEME_ID,
    name="Prism",
    summary="Frosted glass over coloured light: icy white or blue night, translucent panels with a lit rim, a clean geometric sans.",
    palette=PALETTE,
    typography="geometric-sans",
    decorations=DECORATIONS,
    css=CSS,
    material="glass",
    decoration_set="quiet",
    motion_profile="still",
)

register_theme(THEME, check=False)
