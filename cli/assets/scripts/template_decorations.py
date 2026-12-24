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
  ``var(...)``, ``color-mix(...)`` and the relative form ``color(from ...)`` of
  one of these. Literal colours are allowed only inside
  ``url("data:image/svg+xml,...")``, and there only as a neutral shape whose
  colour does not matter: use it as a ``mask-image`` painted with a
  placeholder colour, or as a colourless texture at low opacity.
- Offline: no ``@import``, no ``image-set(...)``, and ``url(...)`` only for a quoted
  ``url("data:image/svg+xml,...")`` (double quotes outside, single quotes
  inside the SVG, ``#`` written as ``%23``).
- Decorative for assistive technology: a non-empty ``content`` must use the
  alternative-text form ``content: "x" / ""``.
- Right-to-left safe: no physical ``margin``, ``padding`` or ``border`` sides,
  no ``float`` or ``text-align`` with ``left`` or ``right``. Use logical
  properties (``inset-inline-start``, ``margin-inline``, ``border-block-end``).
- Motion is optional, subtle, and switched off under
  ``prefers-reduced-motion: reduce`` inside the same template, with
  ``animation: none`` or ``transition: none``.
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
_IMAGE_SET = re.compile(r"\bimage-set\(", re.I)
_COLOUR_NAMES = frozenset("""
aliceblue antiquewhite aqua aquamarine azure beige bisque black blanchedalmond blue blueviolet brown
burlywood cadetblue chartreuse chocolate coral cornflowerblue cornsilk crimson cyan darkblue darkcyan darkgoldenrod
darkgray darkgreen darkgrey darkkhaki darkmagenta darkolivegreen darkorange darkorchid darkred darksalmon darkseagreen
darkslateblue darkslategray darkslategrey darkturquoise darkviolet deeppink deepskyblue dimgray dimgrey dodgerblue
firebrick floralwhite forestgreen fuchsia gainsboro ghostwhite gold goldenrod gray green greenyellow grey honeydew
hotpink indianred indigo ivory khaki lavender lavenderblush lawngreen lemonchiffon lightblue lightcoral lightcyan
lightgoldenrodyellow lightgray lightgreen lightgrey lightpink lightsalmon lightseagreen lightskyblue lightslategray
lightslategrey lightsteelblue lightyellow lime limegreen linen magenta maroon mediumaquamarine mediumblue mediumorchid
mediumpurple mediumseagreen mediumslateblue mediumspringgreen mediumturquoise mediumvioletred midnightblue mintcream
mistyrose moccasin navajowhite navy oldlace olive olivedrab orange orangered orchid palegoldenrod palegreen
paleturquoise palevioletred papayawhip peachpuff peru pink plum powderblue purple rebeccapurple red rosybrown royalblue
saddlebrown salmon sandybrown seagreen seashell sienna silver skyblue slateblue slategray slategrey snow springgreen
steelblue tan teal thistle tomato turquoise violet wheat white whitesmoke yellow yellowgreen
""".split())
# A colour word inside a name (white-space, --deco-gold) is not a colour, so a word stands alone.
_WORD = re.compile(r"(?<![-\w])[a-z]+(?![-\w(])", re.I)
# color(from ...) derives its colour from another one, so it is not literal.
_LITERAL_COLOUR = re.compile(
    r"#[0-9a-f]{3,8}\b|\b(?:rgba?|hsla?|hwb|lab|lch|oklab|oklch)\(|\bcolor\((?!\s*from\b)", re.I
)
_LEFTOVER = re.compile(r"%[A-Z][A-Z0-9_]*%")
# The parts of a stylesheet that matter for nesting. A quote or /* on its own has no end.
_NESTING = re.compile(
    r"""\\.|/\*.*?\*/|"(?:[^"\\\n]|\\.)*"|'(?:[^'\\\n]|\\.)*'|/\*|["'{}()\[\]]""", re.S
)
_CLOSING = {"{": "}", "(": ")", "[": "]"}
_BRACKET_NAMES = {"{": "braces", "}": "braces", "(": "parentheses", ")": "parentheses", "[": "brackets", "]": "brackets"}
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
_ANIMATION = re.compile(r"animation(-duration|-iteration-count)?\s*:\s*([^;}]*)", re.I)
_REDUCED = re.compile(r"@media(?![^{]*\bnot\s*\()[^{]*prefers-reduced-motion\s*:\s*reduce[^{]*\{", re.I)
# A block that holds only while motion is welcome, so what moves in it needs no reset. A comma would add another way in.
_WELCOME = re.compile(
    r"@media(?![^{]*\bnot\b)[^{,]*prefers-reduced-motion\s*:\s*no-preference[^{,]*\{|"
    r"@media\s+not\s+(?:all\s+and\s+)?\(\s*prefers-reduced-motion\s*:\s*reduce\s*\)\s*\{", re.I
)
# How each kind of motion starts, and how the reduced-motion rule stops it.
_MOVES = {
    name: (re.compile(rf"\b{name}(?:-{part})?\s*:(?!\s*none\b)", re.I),
           re.compile(rf"\b{name}(?:-{part})?\s*:\s*none\b(\s*!\s*important)?", re.I))
    for name, part in (("animation", "name"), ("transition", "property"))
}
_TIME = re.compile(r"(?<![\w.-])(\d*\.?\d+)(ms|s)\b", re.I)
_FOCUS = re.compile(r":focus-visible|:focus-within|:focus\b")


def _syntax_problem(css):
    """Say what is left open or closed twice in a stylesheet; None when it nests correctly."""
    opened = []
    for match in _NESTING.finditer(css):
        token = match.group()
        if token == "/*":
            return "unterminated comment"
        if token in ("\"", "'"):
            return "unterminated string"
        if token in _CLOSING:
            opened.append(token)
        elif token in _CLOSING.values():
            if not opened or _CLOSING[opened[-1]] != token:
                return f"unbalanced {_BRACKET_NAMES[opened[-1] if opened else token]}"
            opened.pop()
    return f"unbalanced {_BRACKET_NAMES[opened[-1]]}" if opened else None


def _split_list(value):
    """Split a CSS value at its top-level commas."""
    parts, depth = [""], 0
    for char in value:
        depth += (char == "(") - (char == ")")
        if char == "," and depth == 0:
            parts.append("")
        else:
            parts[-1] += char
    return parts


def _fast_loops(css):
    """Return the looping animations of each rule whose first time is missing or under 2 seconds."""
    fast = []
    for body in re.split(r"[{}]", css):
        cycles, counts = [], []
        for name, value in _ANIMATION.findall(body):
            parts = [part.strip() for part in _split_list(value)]
            if name.lower() != "-iteration-count":
                cycles = parts
            if name.lower() != "-duration":
                counts = parts
        for index in range(max(len(cycles), len(counts)) if counts else 0):
            count = counts[index % len(counts)]
            if "infinite" not in count:
                continue
            cycle = cycles[index % len(cycles)] if cycles else ""
            times = _TIME.findall(cycle)
            seconds = float(times[0][0]) / (1000 if times[0][1].lower() == "ms" else 1) if times else 0
            if seconds < 2:
                fast.append(cycle or count)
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


def _media_blocks(query, css):
    """The (start, end) of every block of a stylesheet that opens with the pattern ``query``."""
    blocks = []
    for match in query.finditer(css):
        depth, end = 1, len(css)
        for token in _NESTING.finditer(css, match.end()):
            depth += {"{": 1, "}": -1}.get(token.group(), 0)
            if depth == 0:
                end = token.start()
                break
        blocks.append((match.start(), end))
    return blocks


def _motion_left_on(css):
    """Say which motion the reduced-motion rule does not stop. To win, the rule comes last or is ``!important``."""
    if "prefers-reduced-motion" not in css:
        return    # reported as a missing rule
    blocks = _media_blocks(_REDUCED, css)
    exempt = blocks + _media_blocks(_WELCOME, css)
    for name, (starts, stops) in _MOVES.items():
        moving = [match.start() for match in starts.finditer(css)
                  if not any(start <= match.start() < end for start, end in exempt)]
        if not moving:
            continue
        stopping = [match for start, end in blocks for match in stops.finditer(css, start, end)]
        if not stopping:
            yield f"the prefers-reduced-motion: reduce rule needs {name}: none"
        elif stopping[-1].start() < moving[-1] and not any(match.group(1) for match in stopping):
            yield f"the prefers-reduced-motion: reduce rule must come after the last rule that sets {name}"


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
    syntax = _syntax_problem(css)
    if syntax:
        problems.append(f"{label}: {syntax}")
    if "@import" in css.lower() or "<script" in css.lower() or "expression(" in css.lower():
        problems.append(f"{label}: @import, script and expression() are not allowed")
    outside = _DATA_URL.sub("", css)
    if _ANY_URL.search(outside):
        problems.append(f"{label}: url() is allowed only for data:image/svg+xml")
    if _IMAGE_SET.search(outside):
        problems.append(f"{label}: image-set() is not allowed")
    for placeholder in sorted(set(_LEFTOVER.findall(outside))):
        problems.append(f"{label}: unknown placeholder {placeholder}")
    if re.search(r"https?:|//[a-z0-9]", outside, re.I):
        problems.append(f"{label}: no network references")
    if _LITERAL_COLOUR.search(outside) or any(word.lower() in _COLOUR_NAMES for word in _WORD.findall(outside)):
        problems.append(f"{label}: literal colour outside a data URL; use placeholders or var()")
    if _PHYSICAL.search(css):
        problems.append(f"{label}: physical left/right property; use logical properties")
    for match in _CONTENT.finditer(outside):
        if _spoken_content(match.group(1)):
            problems.append(f"{label}: non-empty content needs the alternative-text form: content: \"x\" / \"\"")
    has_motion = bool(_MOTION.search(css))
    if has_motion and "prefers-reduced-motion" not in css:
        problems.append(f"{label}: motion needs a prefers-reduced-motion: reduce rule")
    problems.extend(f"{label}: {problem}" for problem in _motion_left_on(css))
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
        registry = {item.id: item for item in items}
        # check() reads all the CSS, which is slow for every start. The tests run it on every entry instead.
        if len(registry) != len(items):
            raise ValueError("Invalid decorations: duplicate id")
        _REGISTRY = registry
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
