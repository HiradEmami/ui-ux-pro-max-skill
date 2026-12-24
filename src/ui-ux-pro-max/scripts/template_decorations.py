"""Register the offline decorations that design themes can place on templates.

A decoration is CSS only: no markup is added to a template. It decorates one
target selector through a small set of channels (its background, one of its
pseudo-elements, its border, outline, box shadow, text decoration or mask).
Everything it draws takes its colour from tokens, so it follows light and dark
mode and any palette without change.

Rules every decoration follows (``check`` enforces the mechanical ones):

- ``css`` is a template. ``%SEL%`` stands for the target selector, and the
  colour and size placeholders below expand to ``var(--deco-*, fallback)``.
  The template must use ``%SEL%`` and may hold several rules, for example
  ``%SEL%`` and ``%SEL%::before``.
- Colour comes only from placeholders, ``currentColor``, ``transparent``,
  ``var(...)`` and ``color-mix(...)``. Literal colours are allowed only inside
  ``url("data:image/svg+xml,...")``, and there only as a neutral shape whose
  colour does not matter: use it as a ``mask-image`` painted with a
  placeholder colour, or as a colourless texture at low opacity.
- Offline: no ``@import``, and ``url(...)`` only for a quoted
  ``url("data:image/svg+xml,...")`` (double quotes outside, single quotes
  inside the SVG, ``#`` written as ``%23``).
- Decorative for assistive technology: a non-empty ``content`` must use the
  alternative-text form ``content: "x" / ""``.
- Right-to-left safe: no physical ``margin``, ``padding`` or ``border`` sides,
  no ``float`` or ``text-align`` with ``left`` or ``right``. Use logical
  properties (``inset-inline-start``, ``margin-inline``, ``border-block-end``).
- Motion is optional, subtle, and switched off under
  ``prefers-reduced-motion: reduce`` inside the same template.
- Pseudo-elements draw behind content (``z-index: -1`` with ``isolation:
  isolate`` on the target, or placed outside the text box) and set
  ``pointer-events: none``.
- Anything that reacts to ``:hover`` reacts to keyboard focus too
  (``:focus-visible`` or ``:focus-within``).
- A looping (``infinite``) animation lasts at least 2 seconds per cycle.
- ``decoration_css`` wraps the result in ``@media not print`` so nothing
  decorative is printed.
- Original work. Nothing is copied from another project.

Delights, the fourth family, are small moments meant to make a reader smile:
characters, celebrations, playful interactions and doodles. They follow every
rule above, and also: they are charming at rest (the still frame must work,
because reduced motion shows only that frame); they never cover or move text
or controls; their motion is triggered by hover, focus or a single play on
load, or loops slowly and small; nothing flashes; and they stay tasteful
enough to sit on a real product page.
"""

import re
from dataclasses import dataclass


FAMILIES = ("backdrops", "dividers", "accents", "delights")
KINDS = {
    "backdrops": ("backdrop", "texture"),
    "dividers": ("divider", "frame", "ornament"),
    "accents": ("accent", "highlight"),
    "delights": ("character", "celebration", "interaction", "doodle"),
}
CHANNELS = (
    "background", "::before", "::after", "::first-letter", "::marker", "border", "outline", "box-shadow",
    "text-decoration", "mask",
)
# A channel may name a part of a table target instead of the table itself: "background@header" is the
# background of the header cells. Two decorations conflict only on the same channel of the same part, so a
# header rule and a row highlight can share a table. An unqualified channel is the target element itself.
PARTS = {
    "header": "thead cells",
    "rows": "body rows and their cells (a row highlight)",
    "cells": "body cells",
    "first-cell": "the first cell of each body row",
}
TARGETS = (
    "page", "hero", "section", "card", "heading", "link", "figure", "table",
    "quote", "list", "button", "nav", "footer",
)
PLACEHOLDERS = {
    "%INK%": "var(--deco-ink, color-mix(in srgb, currentColor 14%, transparent))",
    "%ACCENT%": "var(--deco-accent, var(--ui-action, currentColor))",
    "%SOFT%": "var(--deco-soft, color-mix(in srgb, var(--ui-action, currentColor) 12%, transparent))",
    "%PAPER%": "var(--deco-paper, var(--ui-canvas, Canvas))",
    "%SIZE%": "var(--deco-size, 24px)",
}
MAX_BYTES = 8000

_ID = re.compile(r"^[a-z][a-z0-9]*(?:-[a-z0-9]+)*$")
_DATA_URL = re.compile(
    r"url\(\s*\"data:image/svg\+xml[^\"]*\"\s*\)|url\(\s*'data:image/svg\+xml[^']*'\s*\)", re.I | re.S
)
_ANY_URL = re.compile(r"url\(", re.I)
_LITERAL_COLOUR = re.compile(
    r"#[0-9a-f]{3,8}\b|\b(?:rgba?|hsla?|hwb|lab|lch|oklab|oklch)\(|"
    r"\b(?:black|white|gray|grey|silver|red|green|blue|yellow|orange|purple|pink|brown|navy|teal)\b",
    re.I,
)
_PHYSICAL = re.compile(
    r"\b(?:margin|padding|border)-(?:left|right)\b|\bfloat\s*:\s*(?:left|right)\b|"
    r"\btext-align\s*:\s*(?:left|right)\b",
    re.I,
)
_CONTENT = re.compile(r"\bcontent\s*:\s*((?:\"[^\"]*\"|'[^']*'|[^;}\"'])*)", re.S)
_STRING = re.compile(r"\"([^\"]*)\"|'([^']*)'")
_ALT_EMPTY = re.compile(r"/\s*(?:\"\"|'')\s*(?:!important\s*)?$")


def _spoken_content(value):
    """True when a content value would be read aloud: visible text or a counter without empty alt text."""
    value = value.strip()
    if _ALT_EMPTY.search(value):
        return False
    texts = [first or second for first, second in _STRING.findall(value)]
    return any(texts) or "counter(" in value or "counters(" in value or "attr(" in value
_MOTION = re.compile(r"\banimation\b|@keyframes|\btransition\b", re.I)
_ANIMATION = re.compile(r"animation(?:-duration)?\s*:\s*([^;}]*)", re.I)
_TIME = re.compile(r"(?<![\w.-])(\d*\.?\d+)(ms|s)\b", re.I)
_FOCUS = re.compile(r":focus-visible|:focus-within|:focus\b")


def _fast_loops(css):
    """Return the looping animation values whose first time is under 2 seconds."""
    fast = []
    for match in _ANIMATION.finditer(css):
        value = match.group(1)
        if "infinite" not in value:
            continue
        times = _TIME.findall(value)
        seconds = None
        if times:
            number, unit = times[0]
            seconds = float(number) / (1000 if unit.lower() == "ms" else 1)
        if seconds is None or seconds < 2:
            fast.append(value.strip())
    return fast


@dataclass(frozen=True)
class Decoration:
    """One decoration and the channels it occupies on its target."""

    id: str
    family: str
    kind: str
    name: str
    description: str
    css: str
    uses: tuple
    targets: tuple
    motion: bool = False


def _valid_channel(channel):
    if not isinstance(channel, str):
        return False
    base, _, part = channel.partition("@")
    return base in CHANNELS and (not part or part in PARTS)


def base_channel(channel):
    """The channel without its part: ``"background@header"`` -> ``"background"``."""
    return channel.partition("@")[0]


def expand(template, selector):
    """Replace the selector and token placeholders in a CSS template."""
    css = template.replace("%SEL%", selector)
    for placeholder, value in PLACEHOLDERS.items():
        css = css.replace(placeholder, value)
    return css


def _problems(item):
    problems = []
    label = getattr(item, "id", repr(item))
    if not isinstance(item, Decoration):
        return [f"{label}: not a Decoration"]
    if not _ID.match(item.id) or len(item.id) > 40:
        problems.append(f"{label}: id must be kebab-case and at most 40 characters")
    if item.family not in FAMILIES:
        problems.append(f"{label}: unknown family {item.family!r}")
    elif item.kind not in KINDS[item.family]:
        problems.append(f"{label}: kind {item.kind!r} is not one of {KINDS[item.family]}")
    if not item.name.strip() or not item.description.strip():
        problems.append(f"{label}: name and description are required")
    if not item.uses or any(not _valid_channel(channel) for channel in item.uses):
        problems.append(f"{label}: uses must name channels from {CHANNELS}, optionally as channel@part with a part "
                        f"from {tuple(PARTS)}")
    if not item.targets or any(target not in TARGETS for target in item.targets):
        problems.append(f"{label}: targets must name slots from {TARGETS}")
    if "%SEL%" not in item.css:
        problems.append(f"{label}: css must use %SEL%")
    css = expand(item.css, ".x")
    if len(css.encode("utf-8")) > MAX_BYTES:
        problems.append(f"{label}: css is larger than {MAX_BYTES} bytes")
    if css.count("{") != css.count("}"):
        problems.append(f"{label}: unbalanced braces")
    if "@import" in css.lower() or "<script" in css.lower() or "expression(" in css.lower():
        problems.append(f"{label}: @import, script and expression() are not allowed")
    outside = _DATA_URL.sub("", css)
    if _ANY_URL.search(outside):
        problems.append(f"{label}: url() is allowed only for data:image/svg+xml")
    if re.search(r"https?:|//[a-z0-9]", outside, re.I):
        problems.append(f"{label}: no network references")
    if _LITERAL_COLOUR.search(outside):
        problems.append(f"{label}: literal colour outside a data URL; use placeholders or var()")
    if _PHYSICAL.search(css):
        problems.append(f"{label}: physical left/right property; use logical properties")
    for match in _CONTENT.finditer(outside):
        if _spoken_content(match.group(1)):
            problems.append(f"{label}: non-empty content needs the alternative-text form: content: \"x\" / \"\"")
    has_motion = bool(_MOTION.search(css))
    if has_motion and "prefers-reduced-motion" not in css:
        problems.append(f"{label}: motion needs a prefers-reduced-motion: reduce rule")
    if has_motion != item.motion:
        problems.append(f"{label}: motion flag does not match the css")
    if ":hover" in css and not _FOCUS.search(css):
        problems.append(f"{label}: a :hover effect needs keyboard focus too (:focus-visible or :focus-within)")
    for value in _fast_loops(css):
        problems.append(f"{label}: a looping animation needs a cycle of at least 2s ({value[:40]})")
    return problems


def check(items):
    """Return every problem in a family or registry; an empty list means valid."""
    problems = []
    seen = set()
    for item in items:
        problems.extend(_problems(item))
        item_id = getattr(item, "id", None)
        if item_id in seen:
            problems.append(f"{item_id}: duplicate id")
        seen.add(item_id)
    return problems


_REGISTRY = None


def decorations():
    """Return every registered decoration by id, loading the families once."""
    global _REGISTRY
    if _REGISTRY is None:
        import template_decorations_accents
        import template_decorations_backdrops
        import template_decorations_delights
        import template_decorations_dividers

        items = (
            template_decorations_backdrops.DECORATIONS
            + template_decorations_dividers.DECORATIONS
            + template_decorations_accents.DECORATIONS
            + template_decorations_delights.DECORATIONS
        )
        problems = check(items)
        if problems:
            raise ValueError("Invalid decorations: " + "; ".join(problems))
        _REGISTRY = {item.id: item for item in items}
    return _REGISTRY


def list_decorations(*, family=None, kind=None):
    """Return decorations in registry order, optionally filtered."""
    return [
        item for item in decorations().values()
        if (family is None or item.family == family) and (kind is None or item.kind == kind)
    ]


def decoration_css(decoration_id, selector):
    """Return the CSS that places one decoration on a selector, screen only."""
    registry = decorations()
    if decoration_id not in registry:
        raise ValueError(f"Unknown decoration {decoration_id!r}.")
    if not isinstance(selector, str) or not selector.strip() or "{" in selector or "}" in selector:
        raise ValueError("A decoration needs a plain CSS selector.")
    selector = selector.strip()
    if "," in selector:
        # A list would split "%SEL%::after" into one pseudo-element rule and bare selectors.
        selector = f":is({selector})"
    css = expand(registry[decoration_id].css, selector).strip()
    indented = "\n".join("  " + line if line else line for line in css.splitlines())
    return f"@media not print {{\n{indented}\n}}\n"
