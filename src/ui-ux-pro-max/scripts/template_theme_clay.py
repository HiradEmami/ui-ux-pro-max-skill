"""The ``clay`` design theme: soft, pressable, friendly.

Mood: a toy-shop app made of moulded clay. A lilac-grey canvas, violet ink with
a peach second voice, round type, big pill buttons and surfaces that are lit
from the top start corner: cards rise, fields and stat tiles are pressed in, a
button sinks when you press it. The surfaces are the ``soft-3d`` material; this
module adds the palette, the rounded typography and the page character.
``docs/templates/themes.md`` has the worked notes.

The module follows the theme standard: one ``Theme`` named ``THEME``, then
``register_theme``. The two palettes are the only place hex values live.
"""

from __future__ import annotations

from template_materials import expand
from template_themes import Theme, register_theme

THEME_ID = "clay"

# Light is a lilac-grey clay with violet ink; dark is a plum night. Surfaces sit
# close to the canvas, because soft shadows need a mid-light base. Every text
# pair clears AA, and the primary clears 3:1 on both surfaces, so a raised
# button always has a visible edge of its own (the tests pin both).
_LIGHT = {
    "primary": "#5A3FD6",        # violet
    "on_primary": "#FFFFFF",
    "secondary": "#127567",      # teal
    "on_secondary": "#FFFFFF",
    "accent": "#FFA27E",         # peach
    "on_accent": "#2A1208",
    "background": "#E6E2F3",     # lilac-grey clay
    "foreground": "#241E3B",
    "card": "#EFEDF8",
    "card_foreground": "#241E3B",
    "muted": "#D8D2EC",
    "muted_foreground": "#4D4570",
    "border": "#B5ADD3",
    "destructive": "#B3261E",
    "on_destructive": "#FFFFFF",
    "ring": "#4A2FC0",
}
_DARK = {
    "primary": "#A99BFF",
    "on_primary": "#130F2B",
    "secondary": "#6FDCCB",
    "on_secondary": "#06201B",
    "accent": "#FFB394",
    "on_accent": "#2A1208",
    "background": "#1B1829",     # plum night
    "foreground": "#EDEAFB",
    "card": "#242039",
    "card_foreground": "#EDEAFB",
    "muted": "#2D2848",
    "muted_foreground": "#BBB4DA",
    "border": "#443E66",
    "destructive": "#FF9C94",
    "on_destructive": "#2B0907",
    "ring": "#B9AEFF",
}


def _palette(colors):
    return {f"--color-{role.replace('_', '-')}": value for role, value in colors.items()}


PALETTE = {"light": _palette(_LIGHT), "dark": _palette(_DARK)}

# One small touch of our own, on a part the soft material leaves alone.
DECORATIONS = (
    ("wink-dot-nav", "nav"),
)

_CSS_SOURCE = """
/* Tokens */
ROOT {
  --deco-accent: var(--color-accent);
  --deco-accent-2: var(--color-secondary);
  --clay-gap: clamp(1.25rem, 0.8rem + 2vw, 2.25rem);
  --presentation-gap: var(--clay-gap);
  --report-gap: var(--clay-gap);
  --workspace-gutter: var(--clay-gap);
  --dashboard-gap: var(--clay-gap);
}
ATL ::selection { background: color-mix(in srgb, var(--color-accent) 55%, transparent); }

/* Type: round and large, with room to breathe */
ATL main h1 {
  font-weight: 800;
  line-height: 1.1;
  letter-spacing: -0.02em;
  margin-block: 0 0.3em;
  padding-block-end: 0.06em;
  max-inline-size: 24ch;
  text-wrap: balance;
}
ATL main h2 { font-size: clamp(1.5rem, 1.15rem + 1.5vw, 2.35rem); font-weight: 750; line-height: 1.15; letter-spacing: -0.012em; }
ATL main h3 { font-weight: 700; line-height: 1.25; }
ATL main :is(h1 + p, p[class$="-intro"], .workspace-intro > p, .report-masthead > p) { max-inline-size: 48ch; line-height: 1.55; text-wrap: pretty; }
ATL main p { max-inline-size: 66ch; }

/* Links: a soft violet underline that firms up on hover */
ATL %link% {
  color: inherit;
  font-weight: 650;
  text-decoration-line: underline;
  text-decoration-color: color-mix(in srgb, var(--color-primary) 50%, transparent);
  text-decoration-thickness: 2px;
  text-underline-offset: 0.2em;
}
ATL %link%:hover { text-decoration-color: currentColor; }
ATL nav a { font-weight: 650; text-decoration: none; padding-inline: 0.9rem; }

/* Controls: pills you can press */
ATL %cta% {
  border-radius: 999px;
  font-size: 1rem;
  font-weight: 700;
  min-block-size: 48px;
  padding-inline: 1.6rem;
  text-decoration: none;
}
ATL nav a { border-radius: 999px; }
ATL %field% { min-block-size: 48px; font-size: 1rem; padding-inline: 1.1rem; }
ATL main :is(input[type="checkbox"], input[type="radio"]) { accent-color: var(--color-primary); }
ATL main li::marker { color: var(--color-primary); }

/* Cards and tiles: roomy, because soft shadows need space around them */
ATL %card% { padding: clamp(1.1rem, 0.8rem + 1vw, 1.6rem); }
ATL %stat% { padding: clamp(0.9rem, 0.7rem + 0.8vw, 1.3rem); }
ATL %stat% dd { font-weight: 800; }
"""

CSS = expand(_CSS_SOURCE, THEME_ID)

THEME = Theme(
    id=THEME_ID,
    name="Clay",
    summary="Soft and pressable: lilac clay, violet ink and peach, round type, pill buttons, surfaces lit from one corner.",
    palette=PALETTE,
    typography="rounded-friendly",
    decorations=DECORATIONS,
    css=CSS,
    material="soft-3d",
    decoration_set="joy",
    motion_profile="still",
)

register_theme(THEME, check=False)
