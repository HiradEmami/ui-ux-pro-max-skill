"""Register the surface materials a design theme can choose.

A material says what the surfaces of a themed page are made of: plain
``paper`` (the default, which adds nothing), ``engraved`` (cut and inked
lines), ``soft-3d`` (soft raised and pressed surfaces) or ``glass``
(translucent, blurred panels). It is set by the theme's ``material`` field.

``material_css(material_id, theme_id)`` returns the material's part of the
theme layer, scoped under ``[data-design-theme="<id>"]``. It sets the shared
material tokens (``--mat-*``: light direction, elevation, texture, surface,
edge, highlight and shade) and the component rules that read them (cards,
buttons, fields, navigation, heroes, tables, stats, figures). It also sets the
``--deco-*`` tokens, so the existing decorations follow the material.
``paper`` returns an empty string, so a theme on paper renders exactly as
before materials existed.

The light direction is two numbers, ``--mat-light-x`` and ``--mat-light-y``
(-1 is the start side and the top). Every shadow offset and highlight
gradient is built from them, and the x value flips for right-to-left, so a
mirrored page is lit from the mirrored side. Print resets the tokens
(no shadow, blur, texture or translucency) and sets ink on paper.

``docs/templates/materials.md`` is the reference. This module is layer L3.
It may import L1, L2 and sibling ``template_*`` modules, never a site or
local-tool module. It must not import ``template_themes`` at module level
(``template_themes`` imports this module); import inside a function.
"""

from __future__ import annotations

import re
from dataclasses import dataclass


DEFAULT_MATERIAL = "paper"


@dataclass(frozen=True)
class Material:
    """A surface material. See ``docs/templates/materials.md``."""

    id: str
    name: str
    summary: str


MATERIALS = {
    "paper": Material(
        id="paper",
        name="Paper",
        summary="Flat printed surfaces. The default: it adds no CSS.",
    ),
    "engraved": Material(
        id="engraved",
        name="Engraved",
        summary="Cut and inked: inset rules, etched edges, letterpress depth.",
    ),
    "soft-3d": Material(
        id="soft-3d",
        name="Soft 3D",
        summary="Soft raised surfaces lit from one side; controls press in.",
    ),
    "glass": Material(
        id="glass",
        name="Glass",
        summary="Translucent, blurred panels over a soft coloured backdrop.",
    ),
}


def get_material(material_id):
    """Return a material by id; a ValueError names the known ids."""
    if isinstance(material_id, str) and material_id in MATERIALS:
        return MATERIALS[material_id]
    raise ValueError(f"Unknown material {material_id!r}. Known materials: {', '.join(MATERIALS)}.")


def list_materials():
    """Return every material, the default first."""
    return list(MATERIALS.values())


# ---------------------------------------------------------------------------
# Selectors
#
# Heroes the templates fill with one solid colour: the primary colour (an incident
# masthead, a workspace heading, the header of a site's index page) or the ink colour
# (a marquee header). A material
# never repaints them: the one rule that fills a hero leaves them out, and a
# decoration on them fades into their fill.
_SLAB_FRAMES = ("overview", "sprint", "status", "dispatch", "terminal", "handover", "observatory")
SLABS_PRIMARY = ", ".join((
    '[data-redesign-layout="incident"] .report-masthead',
    ".workspace-shell:is(" + ", ".join(f'[data-workspace-frame="{frame}"]' for frame in _SLAB_FRAMES)
    + ") .workspace-heading",
    ".site-library > header",
))
SLABS_INK = '.editorial-layout:is([data-editorial-view="marquee"], [data-editorial-view="cinema"]) .editorial-header'
SLABS = f"{SLABS_PRIMARY}, {SLABS_INK}"

# Sections the templates fill with one solid colour (a decision callout, a verdict). An alert takes the accent
# colour, the others the primary one.
ALERT_SLAB = '[data-redesign-layout="alert"] .report-primary section'
SECTION_SLABS = ", ".join((
    ':is([data-redesign-layout="weekly"], [data-redesign-layout="decision"], '
    '[data-redesign-layout="investigation"]) .report-primary section',
    '.workspace-panel[data-workspace-role="verdict"] > section',
))

# Slot refinements. A stat is the tile, not the list around it; a figure is not
# framed twice when a picture sits inside it.
_REFINED = {
    "stat": ":not(dl, [class$=\"-metrics\"])",
    "figure": ":not(figure picture)",
}


def expand(source, theme_id, extra=None):
    """Write a theme's CSS with short tokens, and get the full scoped selectors.

    ``ATL`` is the theme attribute selector, ``ROOT`` the root rule, ``%slot%``
    any name in ``THEME_SLOTS`` (a list is wrapped in ``:is()``; ``stat`` is
    the tile, not the list around it, and ``figure`` skips a picture inside a
    figure), ``%cta%`` the button slot plus the delivery book's command, and
    ``%slabs%`` the heroes (``%slabp%`` primary, ``%slabi%`` ink) and ``%slabsec%`` the sections a template fills
    with one solid colour (``%slabalert%`` the one in the accent colour). ``extra``
    adds more ``%name%`` selector groups. Blank lines are dropped.
    """
    from template_themes import THEME_SLOTS, theme_scope

    scope = theme_scope(theme_id)
    groups = {"slabs": SLABS, "slabp": SLABS_PRIMARY, "slabi": SLABS_INK, "slabsec": SECTION_SLABS,
              "slabalert": ALERT_SLAB, **(extra or {})}
    names = "|".join(sorted((*THEME_SLOTS, "cta", *groups), key=len, reverse=True))

    def token(match):
        name = match.group(1)
        if name in groups:
            return f":is({groups[name]})"
        if name == "cta":
            return f":is({THEME_SLOTS['button']}, .book-command):not(.catalog-password-control button)"
        selector = THEME_SLOTS[name].strip()
        selector = f":is({selector})" if "," in selector or name in _REFINED else selector
        return selector + _REFINED.get(name, "")

    css = re.sub(rf"%({names})%", token, source).replace("ROOT", f":root{scope}").replace("ATL", scope)
    return "\n".join(line.rstrip() for line in css.splitlines() if line.strip()) + "\n"


# ---------------------------------------------------------------------------
# Tokens
#
# Names are shared by every material; only the values differ. A theme tunes a
# material by setting any of them again in its own CSS (the theme CSS comes
# after the material).

# Both poles of the lightness scale, taken from a palette role by relative
# colour syntax, so shadows and highlights are not literal colours.
_POLES = """\
  --mat-light-x: -1;
  --mat-light-y: -1;
  --mat-angle: atan2(calc(var(--mat-light-x) * -1), var(--mat-light-y));
  --mat-black: color(from var(--color-foreground) srgb 0 0 0);
  --mat-white: color(from var(--color-foreground) srgb 1 1 1);
  --mat-edge-strong: color-mix(in srgb, var(--color-foreground) 56%, var(--color-card));
  --mat-elevation-0: none;
  --mat-texture: none;
  --mat-sheen: none;
  --mat-sheen-control: none;
  --mat-blur: none;"""

# Shadow offsets: the dark shadow falls away from the light, the highlight sits
# toward it. "L(n)" is n pixels along the light vector, "D(n)" away from it.
_OFFSETS = {
    "L1": "calc(var(--mat-light-x) * 1px) calc(var(--mat-light-y) * 1px)",
    "D1": "calc(var(--mat-light-x) * -1px) calc(var(--mat-light-y) * -1px)",
    "D2": "calc(var(--mat-light-x) * -2px) calc(var(--mat-light-y) * -2px)",
    "D3": "calc(var(--mat-light-x) * -3px) calc(var(--mat-light-y) * -3px)",
    "L3": "calc(var(--mat-light-x) * 3px) calc(var(--mat-light-y) * 3px)",
    "D5": "calc(var(--mat-light-x) * -5px) calc(var(--mat-light-y) * -5px)",
    "L5": "calc(var(--mat-light-x) * 5px) calc(var(--mat-light-y) * 5px)",
    "D9": "calc(var(--mat-light-x) * -9px) calc(var(--mat-light-y) * -9px)",
    "L9": "calc(var(--mat-light-x) * 9px) calc(var(--mat-light-y) * 9px)",
    "DY2": "0 calc(var(--mat-light-y) * -2px)",
    "DY6": "0 calc(var(--mat-light-y) * -6px)",
    "DY12": "0 calc(var(--mat-light-y) * -12px)",
    "DY1": "0 calc(var(--mat-light-y) * -1px)",
}
_OFFSET = re.compile(r"\b(L1|D1|D2|D3|L3|D5|L5|D9|L9|DY1|DY2|DY6|DY12)\b")


def _offsets(text):
    return _OFFSET.sub(lambda match: _OFFSETS[match.group(1)], text)


_TEXTURES = {
    # Fine diagonal hatching, like the lines of an engraved plate.
    "engraved": (
        "url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='5' height='5'%3E"
        "%3Cpath d='M0 5L5 0' stroke='%23000' stroke-opacity='.07' stroke-width='.6'/%3E%3C/svg%3E\")"
    ),
    # Frosted-glass grain.
    "glass": (
        "url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='96' height='96'%3E"
        "%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' "
        "stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)' "
        "opacity='.07'/%3E%3C/svg%3E\")"
    ),
}

_ENGRAVED_TOKENS = """\
  --mat-shade: light-dark(color-mix(in srgb, var(--color-foreground) 30%, transparent), color-mix(in srgb, var(--mat-black) 60%, transparent));
  --mat-highlight: light-dark(color-mix(in srgb, var(--mat-white) 85%, transparent), color-mix(in srgb, var(--mat-white) 9%, transparent));
  --mat-surface: var(--color-card);
  --mat-paper: var(--color-card);
  --mat-field: var(--color-card);
  --mat-wash: var(--color-muted);
  --mat-edge: color-mix(in srgb, var(--color-foreground) 32%, var(--color-background));
  --mat-line: var(--mat-edge);
  --mat-panel: var(--mat-surface);
  --mat-gap: clamp(1rem, 0.6rem + 1.4vw, 1.6rem);
  --mat-radius: 2px;
  --mat-radius-control: 2px;
  --mat-texture: __TEXTURE__;
  --mat-elevation-1: inset 0 0 0 3px var(--mat-surface), inset 0 0 0 4px var(--mat-edge);
  --mat-elevation-2: inset 0 0 0 3px var(--mat-surface), inset 0 0 0 4px var(--mat-edge-strong), DY1 0 var(--mat-highlight);
  --mat-elevation-3: inset 0 0 0 3px var(--mat-surface), inset 0 0 0 4px var(--mat-edge-strong), inset 0 0 0 7px var(--mat-surface), inset 0 0 0 8px var(--mat-edge);
  --mat-pressed: inset D1 3px var(--mat-shade);
  --mat-well: inset DY2 3px var(--mat-shade), DY1 0 var(--mat-highlight);
  --mat-control: DY1 0 var(--mat-highlight), DY2 0 var(--mat-edge);
  --mat-control-hover: DY1 0 var(--mat-highlight), 0 calc(var(--mat-light-y) * -3px) 0 var(--mat-edge-strong);
  --deco-ink: var(--mat-edge);"""

_SOFT_TOKENS = """\
  --mat-shade: light-dark(color-mix(in srgb, var(--color-foreground) 24%, transparent), color-mix(in srgb, var(--mat-black) 58%, transparent));
  --mat-highlight: light-dark(color-mix(in srgb, var(--mat-white) 92%, transparent), color-mix(in srgb, var(--mat-white) 8%, transparent));
  --mat-surface: var(--color-card);
  --mat-paper: var(--color-card);
  --mat-field: color-mix(in srgb, var(--color-card) 55%, var(--color-background));
  --mat-wash: var(--color-muted);
  --mat-edge: color-mix(in srgb, var(--color-foreground) 14%, var(--color-card));
  --mat-line: color-mix(in srgb, var(--color-foreground) 22%, var(--color-background));
  --mat-panel: var(--mat-surface);
  --mat-gap: clamp(1.1rem, 0.7rem + 1.7vw, 1.95rem);
  --mat-radius: 1.25rem;
  --mat-radius-control: 0.9rem;
  --mat-sheen: linear-gradient(var(--mat-angle), color-mix(in srgb, var(--mat-highlight) 75%, transparent), transparent 55%, color-mix(in srgb, var(--mat-shade) 22%, transparent));
  --mat-sheen-control: linear-gradient(var(--mat-angle), color-mix(in srgb, var(--mat-highlight) 16%, transparent), transparent 60%);
  --mat-elevation-1: D3 7px var(--mat-shade), L3 7px var(--mat-highlight);
  --mat-elevation-2: D5 12px var(--mat-shade), L5 12px var(--mat-highlight);
  --mat-elevation-3: D9 22px var(--mat-shade), L9 22px var(--mat-highlight);
  --mat-pressed: inset D3 6px var(--mat-shade), inset L3 6px var(--mat-highlight);
  --mat-well: inset D2 5px var(--mat-shade), inset L3 5px var(--mat-highlight);
  --mat-control: var(--mat-elevation-1);
  --mat-control-hover: var(--mat-elevation-2);
  --deco-ink: color-mix(in srgb, var(--mat-shade) 70%, transparent);"""

_GLASS_TOKENS = """\
  --mat-shade: light-dark(color-mix(in srgb, var(--color-foreground) 22%, transparent), color-mix(in srgb, var(--mat-black) 50%, transparent));
  --mat-highlight: light-dark(color-mix(in srgb, var(--mat-white) 80%, transparent), color-mix(in srgb, var(--mat-white) 22%, transparent));
  --mat-surface: color-mix(in srgb, var(--color-card) 80%, transparent);
  --mat-paper: color-mix(in srgb, var(--color-card) 94%, var(--color-background));
  --mat-field: color-mix(in srgb, var(--color-card) 88%, transparent);
  --mat-wash: color-mix(in srgb, var(--color-card) 58%, transparent);
  --mat-edge: light-dark(color-mix(in srgb, var(--mat-white) 70%, transparent), color-mix(in srgb, var(--mat-white) 18%, transparent));
  --mat-line: color-mix(in srgb, var(--color-foreground) 18%, transparent);
  --mat-panel: var(--mat-wash);
  --mat-gap: clamp(1rem, 0.6rem + 1.5vw, 1.7rem);
  --mat-radius: 1.1rem;
  --mat-radius-control: 0.8rem;
  --mat-texture: __TEXTURE__;
  --mat-blur: blur(16px) saturate(1.5);
  --mat-sheen: linear-gradient(var(--mat-angle), color-mix(in srgb, var(--mat-highlight) 55%, transparent), transparent 42%);
  --mat-sheen-control: linear-gradient(var(--mat-angle), color-mix(in srgb, var(--mat-highlight) 16%, transparent), transparent 60%);
  --mat-elevation-1: inset DY1 0 var(--mat-highlight), DY2 6px var(--mat-shade);
  --mat-elevation-2: inset DY1 0 var(--mat-highlight), DY6 18px -4px var(--mat-shade);
  --mat-elevation-3: inset DY1 0 var(--mat-highlight), DY12 36px -8px var(--mat-shade);
  --mat-pressed: inset D2 8px var(--mat-shade);
  --mat-well: inset DY2 4px var(--mat-shade);
  --mat-control: var(--mat-elevation-1);
  --mat-control-hover: var(--mat-elevation-2);
  --deco-ink: var(--mat-edge);"""

_TOKENS = {"engraved": _ENGRAVED_TOKENS, "soft-3d": _SOFT_TOKENS, "glass": _GLASS_TOKENS}

# ---------------------------------------------------------------------------
# Rules that read the tokens (every material)

# In print, ROOT repeats the theme attribute: the palettes of a switchable site are one attribute deeper
# than ROOT (see ``template_themes._palette_css``), so a plain ROOT would lose and print a dark page dark.
_COMMON = """
@media not print {
ROOT {
__TOKENS__
  --ui-control-radius: var(--mat-radius-control);
  --ui-panel-radius: var(--mat-radius);
  --desk-radius: var(--mat-radius-control);
  --deco-accent: var(--color-primary);
  --deco-soft: color-mix(in srgb, var(--color-primary) 9%, transparent);
  --deco-paper: var(--color-background);
}
ROOT:dir(rtl) { --mat-light-x: 1; }

/* The templates' own tints and lines */
ATL :is(main, .editorial-layout) {
  --report-wash: var(--mat-wash); --report-leaf: var(--mat-wash); --workspace-tinted: var(--mat-wash);
  --public-tint: var(--mat-wash); --desk-muted: var(--mat-wash); --editorial-tint: var(--mat-wash);
  --commerce-tint: var(--mat-wash); --fieldwork-reading-tint: var(--mat-wash); --fieldwork-reading-accent: var(--mat-wash);
  --dashboard-tint: var(--mat-wash);
  --landing-surface: var(--mat-surface); --public-paper: var(--mat-panel); --desk-section-surface: var(--mat-panel);
  --editorial-soft: var(--mat-panel); --commerce-wash: var(--mat-panel); --edition-wash: var(--mat-panel);
  --report-rule: var(--mat-line); --workspace-line: var(--mat-line); --landing-rule: var(--mat-line);
  --public-line: var(--mat-line); --desk-line: var(--mat-line); --editorial-rule: var(--mat-line);
  --commerce-line: var(--mat-line); --fieldwork-reading-rule: var(--mat-line); --edition-rule: var(--mat-line);
  --dashboard-line: var(--mat-line);
}

/* Cards */
ATL :is(%card%, %figure%) { --deco-paper: var(--mat-paper); --ui-focus: var(--color-ring); }
ATL %card% {
  background-color: var(--mat-surface);
  background-image: var(--mat-texture), var(--mat-sheen);
  background-size: auto, 100% 100%;
  background-repeat: repeat, no-repeat;
  border: 1px solid var(--mat-edge);
  border-radius: var(--mat-radius);
  box-shadow: var(--mat-elevation-1);
  backdrop-filter: var(--mat-blur);
  color: var(--color-card-foreground);
}

/* Buttons and calls to action */
ATL %cta% {
  border-color: color-mix(in srgb, currentColor 70%, transparent);
  border-radius: var(--mat-radius-control);
  background-image: var(--mat-sheen-control);
  box-shadow: var(--mat-control);
  transition: box-shadow 140ms ease;
}
ATL %cta%:hover:not(:disabled) { box-shadow: var(--mat-control-hover); }
ATL %cta%:active:not(:disabled) { box-shadow: var(--mat-pressed); }

/* Fields */
ATL %field% {
  background-color: var(--mat-field);
  border: 1px solid var(--mat-edge-strong);
  border-radius: var(--mat-radius-control);
  box-shadow: var(--mat-well);
  color: var(--color-card-foreground);
}
ATL main ::placeholder { color: var(--color-muted-foreground); opacity: 1; }

/* Navigation */
ATL nav a { border-radius: var(--mat-radius-control); transition: box-shadow 140ms ease; }
ATL nav a:hover { box-shadow: var(--mat-control-hover); }
ATL nav a[aria-current="page"] { box-shadow: var(--mat-pressed); }
ATL :is(.site-layout-header, .site-layout-footer) {
  background-color: var(--mat-surface);
  border-color: var(--mat-edge);
  box-shadow: var(--mat-elevation-1);
  backdrop-filter: var(--mat-blur);
}

/* The grids of tiles */
ATL main :is(.catalog-grid, [class$="-grid"], [class$="-features"]) { gap: var(--mat-gap); }
ATL .landing-features { display: grid; gap: var(--mat-gap); }
ATL main :is(.dashboard-kpis, dl.catalog-grid) { background: transparent; border: 0; border-radius: 0; box-shadow: none; overflow: visible; }

/* Solid blocks */
ATL :is(%slabp%, %slabsec%) { --deco-paper: var(--color-primary); --deco-accent: currentColor; --ui-focus: var(--color-on-primary); }
ATL %slabi% { --deco-paper: var(--color-foreground); --deco-accent: currentColor; --ui-focus: var(--color-background); }
ATL %slabalert% { --deco-paper: var(--color-accent); --deco-accent: currentColor; --ui-focus: var(--color-on-accent); }
ATL section:focus-visible { outline-color: var(--color-ring); }
ATL .site-library > header :focus-visible { outline-color: var(--ui-focus); }

/* Stats and figures */
ATL %stat% {
  background-color: var(--mat-wash);
  border: 1px solid var(--mat-edge);
  border-radius: var(--mat-radius);
  box-shadow: var(--mat-pressed);
}
ATL %figure% {
  padding: 0.5rem;
  background-color: var(--mat-surface);
  border: 1px solid var(--mat-edge);
  border-radius: var(--mat-radius);
  box-shadow: var(--mat-elevation-1);
}
ATL %figure% img { border-radius: max(2px, calc(var(--mat-radius) - 0.5rem)); }

/* Tables */
ATL main :is(.catalog-table, .dashboard-table-region) {
  background-color: var(--mat-surface);
  border: 1px solid var(--mat-edge);
  border-radius: var(--mat-radius);
  box-shadow: var(--mat-elevation-1);
  backdrop-filter: var(--mat-blur);
  --ui-focus: var(--color-ring);
}
ATL main :is(.catalog-table, .dashboard-table-region):focus-visible { outline-offset: -3px; }
ATL %table% :is(table, tbody tr, th, td) { background-color: transparent; border-color: var(--mat-edge); }
ATL %table% thead { background-color: var(--mat-wash); color: var(--color-muted-foreground); }
ATL %table% thead th { color: inherit; }
__EXTRA__
@media (prefers-reduced-motion: reduce) {
  ATL %cta%, ATL nav a { transition: none; }
}
}

/* Print */
@media print {
  ROOT[data-design-theme] {
    color-scheme: light;
    --color-background: Canvas; --color-card: Canvas; --color-muted: Canvas;
    --color-foreground: CanvasText; --color-card-foreground: CanvasText; --color-muted-foreground: CanvasText;
    --color-border: GrayText;
  }
  ATL main :is(section, header, button, a, [class$="-hero"]) { background-color: transparent; background-image: none; color: CanvasText; }
  ATL main :is(button, a[class*="-button"], a[class$="-action"], a[class$="-cta"], .btn) { border: 1px solid CanvasText; }
}
"""

# ---------------------------------------------------------------------------
# Rules that belong to one material

_ENGRAVED_EXTRA = """
/* Engraved: letterpress type, double rules, stamped controls */
ATL main :is(h1, h2, h3, h4, th, dt) { text-shadow: D1 0 var(--mat-highlight); }
ATL %hero% { border: 0; border-block: 1px solid var(--mat-edge-strong); border-radius: 0; }
ATL main :is(.catalog-table, .dashboard-table-region) { box-shadow: DY1 0 var(--mat-highlight); }
ATL %cta% { box-shadow: var(--mat-control), inset DY1 0 color-mix(in srgb, currentColor 24%, transparent); }
ATL %stat% { background-color: transparent; border: 0; border-block: 3px double var(--mat-edge-strong); border-radius: 0; box-shadow: none; }
ATL %stat% dd { font-variant-numeric: lining-nums tabular-nums; }
ATL %table% thead { background-color: transparent; }
ATL %table% thead th { border-block-end: 3px double var(--mat-edge-strong); }
ATL main blockquote { border-inline-start: 4px double var(--mat-edge-strong); }
"""

# A hero becomes a panel unless the template fills it with one solid colour.
_PANEL_HERO = """
ATL %hero% { border-radius: var(--mat-radius); box-shadow: var(--mat-elevation-2); }
ATL %hero%:not(%slabs%) {
  background-color: var(--mat-surface);
  background-image: var(--mat-texture), var(--mat-sheen);
  background-size: auto, 100% 100%;
  background-repeat: repeat, no-repeat;
  border: 1px solid var(--mat-edge);
  padding: clamp(1rem, 0.5rem + 2vw, 2.5rem) clamp(1rem, 0.4rem + 2.6vw, 2.25rem);
  backdrop-filter: var(--mat-blur);
}
"""

_SOFT_EXTRA = _PANEL_HERO + """
/* Soft 3D */
ATL %hero%:not(%slabs%) { box-shadow: var(--mat-elevation-3); }
ATL %cta%[data-action-kind="secondary"] { background-color: var(--mat-surface); }
ATL %figure% img { box-shadow: var(--mat-pressed); }
"""

_GLASS_EXTRA = _PANEL_HERO + """
/* Glass: soft coloured orbs behind the panels give the blur something to show */
ROOT {
  background-color: var(--color-background);
  background-image:
    radial-gradient(circle 15rem at 9% 6%, color-mix(in srgb, var(--color-primary) 22%, transparent) 0 55%, transparent 100%),
    radial-gradient(circle 17rem at 94% 22%, color-mix(in srgb, var(--color-secondary) 20%, transparent) 0 55%, transparent 100%),
    radial-gradient(circle 14rem at 24% 66%, color-mix(in srgb, var(--color-accent) 16%, transparent) 0 55%, transparent 100%);
  background-repeat: no-repeat;
}
ATL :is(body, main, main > section, .content-group, .content-index) { background-color: transparent; }
@supports not (backdrop-filter: blur(1px)) {
  ROOT { --mat-surface: var(--color-card); --mat-field: var(--color-card); --mat-wash: color-mix(in srgb, var(--color-muted) 70%, var(--color-card)); }
}
@media (prefers-reduced-transparency: reduce) {
  ROOT { --mat-surface: var(--color-card); --mat-field: var(--color-card); --mat-wash: color-mix(in srgb, var(--color-muted) 70%, var(--color-card)); --mat-blur: none; }
}
"""

_EXTRAS = {"engraved": _ENGRAVED_EXTRA, "soft-3d": _SOFT_EXTRA, "glass": _GLASS_EXTRA}


def _source(material_id):
    tokens = _offsets(_TOKENS[material_id]).replace("__TEXTURE__", _TEXTURES.get(material_id, "none"))
    extra = _offsets(_EXTRAS[material_id])
    return _COMMON.replace("__TOKENS__", _POLES + "\n" + tokens).replace("__EXTRA__", extra)


def material_css(material_id, theme_id):
    """Return the material part of a theme layer, unwrapped; empty for ``paper``."""
    material = get_material(material_id)
    if material.id == DEFAULT_MATERIAL:
        return ""
    return expand(_source(material.id), theme_id)
