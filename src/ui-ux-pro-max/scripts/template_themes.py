"""Register the design themes and build the CSS of the theme layer.

A design theme is a named layer over the template CSS. It can change colours
(a palette for light and dark mode), typography (a type preset), decoration
(placed on named slots) and component and layout CSS. The current look is the
theme ``boring-default``: with it, or with no theme, a page or site is
byte-for-byte what it was before themes existed.

How a themed page is built (``docs/templates/themes.md`` is the full standard):

- ``<html>`` carries ``data-design-theme="<id>"``.
- Every stylesheet the templates generate sits in ``@layer uipro-base``.
- The theme sits in ``@layer uipro-theme``, declared after the base layer, so
  its rules win regardless of specificity.
- Author CSS (a data folder's style files) stays unlayered and wins over both.

``theme_css`` returns the unwrapped CSS of the theme layer in a fixed order:
palette, typography, decorations, then the theme's own ``css``. The renderers
(``render_page`` and ``render_site``) wrap it in the layer.

Each theme except the default lives in its own module
``template_theme_<id_with_underscores>.py`` that builds a ``Theme`` named
``THEME`` and calls ``register_theme(THEME)``. This module imports each theme
module explicitly at the bottom of the file. A theme module imports ``Theme``
and ``register_theme`` from here, which is safe in either import order because
both names exist before the bottom block runs.

Decoration conflicts are checked per element, not per selector string. Two
decorations that share a channel (``::after``, ``background``, ...) conflict when both
paint some element through it. That is mostly the target; ``wink-dot-nav`` and the list
markers paint an element below it (``painted_targets``). Registration (``check_theme``)
rejects only the overlaps it can prove (``targets_overlap_proven``: the same selector or
slot, two slots measured to share elements, or one target that covers the other). Targets
that may overlap but are not proven to (``uncertain_pairs``) are settled on the rendered
page: ``render_page`` and ``export_site`` call ``check_rendered_look``, which parses the
page and fails only when both paint one real element. The decoration sets
(``template_decoration_sets``) use the cautious answer instead (``targets_may_overlap``:
when in doubt, yes), plus ``theme_claims`` (the channels the theme's own CSS styles) and
``layer_bytes`` (the budget), to place themselves on a theme, so a set never leaves an
uncertain pair.

This module is layer L3. It may import L1, L2 and sibling ``template_*``
modules, never a site or local-tool module.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from functools import lru_cache

import template_decorations
import template_selectors
from design_system import _contrast_ratio
from preview import _PREVIEW_COLOR_VARS, _is_dark, _preview_rule_colors


DEFAULT_THEME = "boring-default"
THEME_ATTRIBUTE = "data-design-theme"
MODES = ("light", "dark")
TEXT_CONTRAST = 4.5
UI_CONTRAST = 3.0
CSS_BUDGET = 24_000     # bytes of Theme.css
LAYER_BUDGET = 64_000   # bytes of the whole theme layer for one mode

# Slot name -> selector list. A selector here matches real elements across the
# templates; ``docs/templates/themes.md`` lists how many of the 201 templates
# each slot reaches. A decoration or a theme rule may use a slot name instead
# of repeating the selector. Slots that match nothing (footer in the page
# templates) match the site layout footer or later templates. ``hero`` takes a masthead
# only when it is a <header>: the ``book-masthead`` <div> of the delivery catalog is a
# sticky toolbar, and a hero decoration would make it scroll away or show the text behind it.
THEME_SLOTS = {
    "page": "body",
    "content": "main",
    "hero": (
        'main > header, main :is(header[class$="-heading"], header[class$="-header"], '
        'header[class$="-masthead"], [class$="-hero"])'
    ),
    "section": "main section",
    "card": 'main :is([class*="-card"], article)',
    "heading": "main :is(h1, h2, h3, h4)",
    "link": 'main a:not([class*="-button"], [class$="-action"], [class$="-cta"], .btn)',
    "figure": "main :is(figure, picture)",
    "table": "main table",
    "quote": "main :is(blockquote, q)",
    "list": "main :is(ul, ol)",
    "button": (
        'main :is(button, a[class*="-button"], a[class$="-action"], a[class$="-cta"], .btn, '
        'input[type="submit"])'
    ),
    "nav": "nav",
    "footer": "footer",
    "field": (
        'main :is(input:not([type="checkbox"], [type="radio"], [type="hidden"]), select, textarea)'
    ),
    "stat": 'main :is(dl, [class$="-kpi"], [class$="-stat"], [class$="-metrics"])',
}

# What the slots do to each other, measured with ``template_selectors`` on all 201
# templates rendered with the default brief and on a site export of all 201 with the
# layout (``test_template_themes.SlotModelTests`` measures again and compares). The
# conflict check and the decoration sets read these instead of rendering at import.
#
# SLOT_TAGS: the tag names a slot's elements can have. A slot whose selector names its
# tags (heading, list, field) lists them all, so an h4 that no template uses still
# counts; a slot with a tagless alternative (hero, card, button, stat) lists the tags
# it matched.
SLOT_TAGS = {
    "page": frozenset({"body"}),
    "content": frozenset({"main"}),
    "hero": frozenset({"header", "section"}),
    "section": frozenset({"section"}),
    "card": frozenset({"article"}),
    "heading": frozenset({"h1", "h2", "h3", "h4"}),
    "link": frozenset({"a"}),
    "figure": frozenset({"figure", "picture"}),
    "table": frozenset({"table"}),
    "quote": frozenset({"blockquote", "q"}),
    "list": frozenset({"ol", "ul"}),
    "button": frozenset({"a", "button"}),
    "nav": frozenset({"nav"}),
    "footer": frozenset({"footer"}),
    "field": frozenset({"input", "select", "textarea"}),
    "stat": frozenset({"div", "dl"}),
}
# SLOT_OVERLAPS: pairs of different slots that select at least one common element.
SLOT_OVERLAPS = frozenset(frozenset(pair) for pair in (
    ("hero", "section"),
))
# SLOT_NESTS: pairs of slots where an element of one stands inside an element of the other
# (either way round). Two slots in a pair may also be the same slot: sections nest in sections.
SLOT_NESTS = frozenset(frozenset(pair) for pair in (
    ("button", "content"), ("button", "hero"), ("button", "page"), ("button", "section"),
    ("card", "content"), ("card", "heading"), ("card", "link"), ("card", "page"), ("card", "section"),
    ("content", "field"), ("content", "figure"), ("content", "heading"), ("content", "hero"),
    ("content", "link"), ("content", "list"), ("content", "nav"), ("content", "page"),
    ("content", "quote"), ("content", "section"), ("content", "stat"), ("content", "table"),
    ("field", "hero"), ("field", "page"), ("field", "section"),
    ("figure", "heading"), ("figure", "page"), ("figure", "quote"), ("figure", "section"),
    ("footer", "page"),
    ("heading", "hero"), ("heading", "link"), ("heading", "list"), ("heading", "page"),
    ("heading", "section"), ("heading", "stat"),
    ("hero", "page"),
    ("link", "list"), ("link", "nav"), ("link", "page"), ("link", "section"),
    ("list", "nav"), ("list", "page"), ("list", "section"),
    ("nav", "page"), ("nav", "section"),
    ("page", "quote"), ("page", "section"), ("page", "stat"), ("page", "table"),
    ("quote", "section"),
    ("section", "section"),
    ("section", "stat"), ("section", "table"),
    ("stat", "stat"),
))

_ID = re.compile(r"^[a-z][a-z0-9]*(?:-[a-z0-9]+)*$")
_HEX = re.compile(r"^#[0-9a-fA-F]{6}$")
_ROLE_BY_VAR = {css_var: role for role, css_var in _PREVIEW_COLOR_VARS.items()}
PALETTE_VARS = tuple(_PREVIEW_COLOR_VARS.values())

# (text role, surface roles it must read on, minimum contrast).
_TEXT_ON_SURFACES = (
    ("foreground", ("background", "card"), TEXT_CONTRAST),
    ("card_foreground", ("card", "background"), TEXT_CONTRAST),
    ("muted_foreground", ("muted", "background", "card"), TEXT_CONTRAST),
    ("on_primary", ("primary",), TEXT_CONTRAST),
    ("on_secondary", ("secondary",), TEXT_CONTRAST),
    ("on_accent", ("accent",), TEXT_CONTRAST),
    ("on_destructive", ("destructive",), TEXT_CONTRAST),
    ("destructive", ("background",), TEXT_CONTRAST),
    ("ring", ("background",), UI_CONTRAST),
)
# A brand seed sets these roles together.
_BRAND_GROUPS = (
    ("primary", "on_primary", "ring"),
    ("secondary", "on_secondary"),
    ("accent", "on_accent"),
)
_SEED_GROUP = {"primary": 0, "secondary": 1, "accent": 2}

_COMMENT = re.compile(r"/\*.*?\*/", re.S)
_DATA_URL = re.compile(
    r"url\(\s*\"data:image/svg\+xml[^\"]*\"\s*\)|url\(\s*'data:image/svg\+xml[^']*'\s*\)", re.I | re.S
)
_LITERAL_COLOUR = re.compile(
    r"#[0-9a-f]{3,8}\b|\b(?:rgba?|hsla?|hwb|lab|lch|oklab|oklch)\(|"
    r"(?<![-\w])(?:black|white|gray|grey|silver|red|green|blue|yellow|orange|purple|pink|brown|navy|teal)(?![-\w])",
    re.I,
)  # a colour word inside a name (white-space, --red) is not a colour
_PHYSICAL = re.compile(
    r"\b(?:margin|padding|border|scroll-margin|scroll-padding)-(?:left|right)\b|"
    r"\bborder-(?:top|bottom)-(?:left|right)-radius\b|\bfloat\s*:\s*(?:left|right)\b|"
    r"\btext-align\s*:\s*(?:left|right)\b|(?<![-\w])(?:left|right)\s*:",
    re.I,
)
_MOTION = re.compile(r"\banimation(?:-[a-z-]+)?\s*:|@keyframes|\btransition(?:-[a-z-]+)?\s*:", re.I)
_OUTLINE_OFF = re.compile(r"\boutline(?:-style|-width)?\s*:\s*(?:none|0)\b", re.I)
_AT_RULES_WITH_RULES = {"media", "supports", "container", "starting-style"}


@dataclass(frozen=True)
class Theme:
    """A named layer over the template CSS. See ``docs/templates/themes.md``."""

    id: str
    name: str
    summary: str
    palette: dict | None = None      # {"light": {"--color-background": "#...", ...}, "dark": {...}}
    typography: str | None = None    # a TYPE_PRESETS id, "from-design", or None to keep the current fonts
    decorations: tuple = ()          # ((decoration_id, slot_name_or_selector), ...)
    css: str = ""                    # component and layout CSS, every rule under [data-design-theme="<id>"]
    material: str = "paper"          # a template_materials id; paper adds nothing
    decoration_set: str | None = None   # default decoration set (template_decoration_sets); None means none
    motion_profile: str | None = None   # default motion profile (template_motion_profiles); None means none


THEMES = {
    DEFAULT_THEME: Theme(
        id=DEFAULT_THEME,
        name="Boring default",
        summary="The original template look. Rendering with it is byte-identical to rendering with no theme.",
    ),
}


# ---------------------------------------------------------------------------
# Selectors


def split_selectors(selector):
    """Split a selector list at its top-level commas."""
    parts, depth, quote, start = [], 0, None, 0
    for index, char in enumerate(selector):
        if quote:
            if char == quote:
                quote = None
        elif char in "\"'":
            quote = char
        elif char in "([":
            depth += 1
        elif char in ")]":
            depth -= 1
        elif char == "," and depth == 0:
            parts.append(selector[start:index].strip())
            start = index + 1
    parts.append(selector[start:].strip())
    return [part for part in parts if part]


def theme_scope(theme_id):
    """The attribute selector that scopes every rule of a theme."""
    return f'[{THEME_ATTRIBUTE}="{theme_id}"]'


def scope_selector(selector, theme_id):
    """Put every part of a selector list under a theme's attribute.

    ``:root`` and ``html`` parts select the root element itself, so they become
    ``:root[data-design-theme="<id>"]`` instead of a descendant.
    """
    scope = theme_scope(theme_id)
    scoped = []
    for part in split_selectors(selector):
        root = re.match(r"(?::root|html)(?![\w-])", part)
        scoped.append(f":root{scope}{part[root.end():]}" if root else f"{scope} {part}")
    return ", ".join(scoped)


def target_selector(target, theme_id):
    """Resolve a decoration target (slot name or selector) to one scoped selector.

    A selector list is wrapped in ``:is()`` so a decoration may append a
    pseudo-element to it.
    """
    selector = THEME_SLOTS.get(target, target)
    if not isinstance(selector, str) or not selector.strip():
        raise ValueError("A decoration target must be a slot name or a CSS selector.")
    inner = selector.strip() if len(split_selectors(selector)) == 1 else f":is({selector.strip()})"
    return scope_selector(inner, theme_id)


def _as_one(selector):
    """A selector list as one compound, so that more can be appended to it. A single selector stays as it is."""
    return selector if len(split_selectors(selector)) == 1 else f":is({selector})"


# ---------------------------------------------------------------------------
# Targets: which elements two decoration targets can share


_SCOPE_PREFIX = re.compile(r'^\[data-design-theme="[^"]*"\]\s+')


def _unwrap_is(text):
    """Strip a leading theme scope and any outer ``:is( ... )`` that wraps the whole selector."""
    text = _SCOPE_PREFIX.sub("", " ".join(text.split()))
    while text.startswith(":is(") and text.endswith(")"):
        depth, quote = 0, None
        for index, char in enumerate(text):
            if quote:
                quote = None if char == quote else quote
            elif char in "\"'":
                quote = char
            elif char == "(":
                depth += 1
            elif char == ")":
                depth -= 1
                if depth == 0 and index != len(text) - 1:
                    return text
        text = text[4:-1].strip()
    return text


@lru_cache(maxsize=None)
def target_slot(target):
    """The slot a target is: a slot name, or a selector written exactly as a slot's selector. Else None.

    A theme's scope prefix and an outer ``:is( ... )`` do not change what a selector selects, so the
    expanded form of a slot in a theme's CSS (``[data-design-theme="x"] :is(main :is(h1, h2))``) is the slot.
    """
    if target in THEME_SLOTS:
        return target
    text = _unwrap_is(target)
    for name, selector in THEME_SLOTS.items():
        if " ".join(selector.split()) == text:
            return name
    return None


@lru_cache(maxsize=None)
def _parsed_target(target):
    """The parsed selector list of a target, or None when ``template_selectors`` cannot parse it."""
    return template_selectors.split_list(THEME_SLOTS.get(target, target))


def first_of(selector):
    """A selector that matches only the first element, in document order, that matches ``selector``.

    CSS only, no markup: an element that matches ``S`` is kept unless it is inside another ``S`` (``:is(S) *``)
    or comes after an element that is, or holds, an ``S`` (a following sibling, or inside a following sibling).
    ``S`` is wrapped in ``:is()`` inside ``:has()`` on purpose: a bare ``main section`` there would look for
    a ``main`` below the element, not above it. A decoration set uses it to make a delight one moment of the
    page instead of one per match.
    """
    inner = " ".join(selector.split())
    return (
        f":is({inner}):not(:is({inner}) *, :is({inner}, :has(:is({inner}))) ~ *, "
        f":is({inner}, :has(:is({inner}))) ~ * *)"
    )


@lru_cache(maxsize=None)
def first_of_base(target):
    """The selector ``S`` when ``target`` is ``first_of(S)``; None for any other target."""
    text = " ".join(target.split())
    if not text.startswith(":is("):
        return None
    depth = 0
    for index, char in enumerate(text):
        if char == "(":
            depth += 1
        elif char == ")":
            depth -= 1
            if depth == 0:
                inner = text[4:index]
                return inner if first_of(inner) == text else None
    return None


@lru_cache(maxsize=None)
def target_tags(target):
    """The tag names the elements of a target can have; None means any tag (or an unparsed selector).

    A slot uses ``SLOT_TAGS``. A literal selector uses the tags its subject names, so
    ``main section > h2`` is ``{"h2"}`` and ``[data-x] :is(h2, h3)`` is ``{"h2", "h3"}``.
    """
    base = first_of_base(target)
    if base is not None:
        return target_tags(base)
    slot = target_slot(target)
    if slot is not None:
        return SLOT_TAGS[slot]
    parsed = _parsed_target(target)
    return None if parsed is None else template_selectors.list_tags(parsed)


@lru_cache(maxsize=None)
def targets_may_overlap(first, second):
    """True when one element can match both targets. When in doubt, True.

    Two slots use the measured ``SLOT_OVERLAPS`` (a slot overlaps itself). Anything
    else is judged from the selectors alone: the tags their subjects can have must
    intersect, and no subject pair may be provably disjoint (``[x="a"]`` against
    ``[x="b"]``, ``a:not(.btn)`` against ``a.btn``). A ``first_of(S)`` target is a
    part of ``S``, so it may overlap only what ``S`` may overlap.

    This is the cautious answer a decoration set uses. A theme is only rejected for
    overlaps it can prove (``targets_overlap_proven``); the rest are settled on the rendered page.
    """
    base_first, base_second = first_of_base(first), first_of_base(second)
    if base_first is not None or base_second is not None:
        return targets_may_overlap(base_first or first, base_second or second)
    slot_first, slot_second = target_slot(first), target_slot(second)
    if slot_first is not None and slot_second is not None:
        return slot_first == slot_second or frozenset((slot_first, slot_second)) in SLOT_OVERLAPS
    tags_first, tags_second = target_tags(first), target_tags(second)
    if tags_first is not None and tags_second is not None and not (tags_first & tags_second):
        return False
    parsed_first, parsed_second = _parsed_target(first), _parsed_target(second)
    if parsed_first is None or parsed_second is None:
        return True
    return not all(
        template_selectors.provably_disjoint(one.subject, two.subject)
        for one in parsed_first for two in parsed_second
    )


@lru_cache(maxsize=None)
def targets_overlap_proven(first, second):
    """True when the two targets certainly select a common element, if they select anything at all.

    That is: the same selector, the same slot, two slots measured to share elements (``SLOT_OVERLAPS``), or
    one target that covers the other (``template_selectors.covers``: the ``heading`` slot covers
    ``main section > h2``). Anything else, however likely, is not proven.
    """
    if " ".join(first.split()) == " ".join(second.split()):
        return True
    if first_of_base(first) is not None or first_of_base(second) is not None:
        return False
    slot_first, slot_second = target_slot(first), target_slot(second)
    if slot_first is not None and slot_second is not None:
        return slot_first == slot_second or frozenset((slot_first, slot_second)) in SLOT_OVERLAPS
    parsed_first, parsed_second = _parsed_target(first), _parsed_target(second)
    if parsed_first is None or parsed_second is None:
        return False
    return template_selectors.covers(parsed_first, parsed_second) or template_selectors.covers(
        parsed_second, parsed_first
    )


@lru_cache(maxsize=None)
def targets_may_nest(first, second):
    """True when an element of one target can stand inside an element of the other, or they overlap.

    Two slots use the measured ``SLOT_NESTS`` and ``SLOT_OVERLAPS``. A literal selector can sit
    anywhere, so the answer is True. A ``first_of(S)`` target is a part of ``S``.
    """
    base_first, base_second = first_of_base(first), first_of_base(second)
    if base_first is not None or base_second is not None:
        return targets_may_nest(base_first or first, base_second or second)
    slot_first, slot_second = target_slot(first), target_slot(second)
    if slot_first is not None and slot_second is not None:
        pair = frozenset((slot_first, slot_second))
        return slot_first == slot_second or pair in SLOT_NESTS or pair in SLOT_OVERLAPS
    return True


def _tag_phrase(tags):
    names = sorted(tags)
    shown = ", ".join(f"<{tag}>" for tag in names[:6])
    return shown + (", ..." if len(names) > 6 else "")


def _short(text, limit=60):
    text = " ".join(text.split())
    return text if len(text) <= limit else text[:limit - 3] + "..."


def element_kind(first, second):
    """Say which elements two targets share. It always names something: tags, or else the selector.

    ``the same <h2> elements``; two tagless selectors give ``the same elements matching '.card'``.
    """
    tags_first, tags_second = target_tags(first), target_tags(second)
    shared = None
    if tags_first is not None or tags_second is not None:
        shared = tags_second if tags_first is None else tags_first if tags_second is None else tags_first & tags_second
    if shared:
        return f"the same {_tag_phrase(shared)} elements"
    narrower = second if tags_first is None else first
    selector = THEME_SLOTS.get(narrower, narrower)
    return f"the same elements matching '{_short(selector)}'"


# ---------------------------------------------------------------------------
# Channels: what a theme's own CSS and a decoration's headroom use

# A decoration draws through channels (``Decoration.uses``). Two more things matter when a decoration
# set places one on a theme: a decoration that stands above its target reserves room with
# ``margin-block-start`` (or ``-end``) and needs the target not to clip it, and the theme's own CSS may
# already style the same property on the same element. These pseudo-channels name those.
CHANNEL_MARGIN_START = "margin-start"
CHANNEL_MARGIN_END = "margin-end"
CHANNEL_CLIP = "clip"

_PSEUDO_CHANNELS = ("::before", "::after", "::marker", "::first-letter")
_BACKGROUND_PARTS = frozenset({
    "background", "background-image", "background-size", "background-position", "background-position-x",
    "background-position-y", "background-repeat", "background-origin", "background-clip",
    "background-attachment",
})
_MARGIN_START = frozenset({"margin", "margin-block", "margin-block-start", "margin-top"})
_MARGIN_END = frozenset({"margin", "margin-block", "margin-block-end", "margin-bottom"})
_CLIPPING = frozenset({"clip-path", "mask", "mask-image", "mask-border"})
_VENDOR_PREFIX = re.compile(r"^-(?:webkit|moz|ms|o)-")
_PSEUDO_ELEMENT = re.compile(r"::[\w-]+$")
_HEADROOM_VAR = re.compile(r"var\(\s*--deco-headroom")
_HEADROOM_SIDE = re.compile(r"margin-block-(start|end)\s*:\s*var\(\s*--deco-headroom")
_KEEP_VISIBLE = frozenset({"visible", "initial", "unset", "revert", "revert-layer", "inherit"})


def property_channels(name, value=""):
    """The channels a CSS declaration touches. Conservative: it errs toward reporting a channel.

    ``background`` and its image, size, position, repeat, origin, clip and attachment parts are the
    background channel (``background-color`` is not, a decoration never paints it). ``border`` and
    every ``border-*`` except the radii are the border channel; ``box-shadow``, ``outline*``,
    ``text-decoration*`` and ``mask*`` are their own. ``margin`` parts give the margin pseudo-channels,
    and ``overflow`` other than visible, a ``clip-path`` or a mask image gives the clip pseudo-channel:
    each of them hides what stands outside the box.
    """
    name = _VENDOR_PREFIX.sub("", name.strip().lower())
    found = set()
    if name in _BACKGROUND_PARTS:
        found.add("background")
    if name.startswith("border") and not name.endswith("radius"):
        found.add("border")
    if name == "box-shadow":
        found.add("box-shadow")
    if name == "outline" or name.startswith("outline-"):
        found.add("outline")
    if name == "text-decoration" or name.startswith("text-decoration-"):
        found.add("text-decoration")
    if name == "mask" or name.startswith("mask-"):
        found.add("mask")
    if name in _MARGIN_START:
        found.add(CHANNEL_MARGIN_START)
    if name in _MARGIN_END:
        found.add(CHANNEL_MARGIN_END)
    words = set(value.lower().split())
    if name.startswith("overflow") and words and not words <= _KEEP_VISIBLE:
        found.add(CHANNEL_CLIP)
    if name in _CLIPPING and words and words != {"none"}:
        found.add(CHANNEL_CLIP)
    return found


def _declaration_pairs(body):
    """Yield (property, value) for each declaration of a rule body, ignoring ``;`` inside quotes and brackets."""
    depth, quote, start = 0, None, 0
    pieces = []
    for index, char in enumerate(body):
        if quote:
            if char == quote:
                quote = None
        elif char in "\"'":
            quote = char
        elif char == "(":
            depth += 1
        elif char == ")":
            depth -= 1
        elif char == ";" and depth == 0:
            pieces.append(body[start:index])
            start = index + 1
    pieces.append(body[start:])
    for piece in pieces:
        name, colon, value = piece.partition(":")
        name = name.strip()
        if colon and name and not name.startswith("--"):
            yield name, value.strip()


@lru_cache(maxsize=64)
def css_claims(css):
    """The channels the rules of a theme's CSS use: ``((selector, channels), ...)``, one entry per selector part.

    A selector that ends in ``::before``, ``::after``, ``::marker`` or ``::first-letter`` claims that
    pseudo-element and nothing else. Any other selector claims the channels its declarations touch
    (``property_channels``). Print-only rules and keyframes claim nothing, because decorations are
    screen-only. Selectors keep the theme scope, which does not change what they select.
    """
    claims = []
    try:
        _collect_claims(_COMMENT.sub("", css), claims)
    except ValueError:
        pass    # unbalanced CSS is reported by css_problems and cannot register; claim nothing
    return tuple(claims)


def theme_claims(theme):
    """The channels a theme's material CSS and its own CSS use, as ``css_claims`` returns them.

    The material comes first in the layer, then the theme CSS. A decoration set must avoid both: a
    decoration placed on a card would otherwise replace, for example, the shadow a ``soft-3d`` card
    is raised with.
    """
    return css_claims(_material_css(theme) + "\n" + theme.css)


def _collect_claims(css, claims):
    for prelude, body in _split_blocks(css):
        if body is None:
            continue
        if prelude.startswith("@"):
            name = re.match(r"@([\w-]+)", prelude)
            name = name.group(1).lower() if name else ""
            printed_only = re.search(r"\bprint\b", prelude) and not re.search(r"\bnot\s+print\b", prelude)
            if name in _AT_RULES_WITH_RULES and not printed_only:
                _collect_claims(body, claims)
            continue
        declared = list(_declaration_pairs(body))
        for part in split_selectors(prelude):
            parsed = template_selectors.split_list(part)
            element = template_selectors.pseudo_element(parsed) if parsed is not None else None
            if element in _PSEUDO_CHANNELS:
                channels = {element}
            elif element is not None:
                continue
            else:
                channels = set()
                for property_name, value in declared:
                    channels |= property_channels(property_name, value)
            if channels:
                claims.append((part, frozenset(channels)))


@lru_cache(maxsize=None)
def placement_channels(decoration_id):
    """The channels a decoration needs on its target: its own, and the room it reserves above or below.

    A decoration that sets ``margin-block-start: var(--deco-headroom, X)`` stands above its target. It needs
    the margin on that side, and a target that does not clip its overflow.
    """
    item = template_decorations.decorations()[decoration_id]
    channels = set(item.uses)
    if _HEADROOM_VAR.search(item.css):
        sides = set(_HEADROOM_SIDE.findall(item.css)) or {"start", "end"}
        channels.update(CHANNEL_MARGIN_START if side == "start" else CHANNEL_MARGIN_END for side in sides)
        channels.add(CHANNEL_CLIP)
    return frozenset(channels)


def has_headroom(decoration_id):
    """True when a decoration stands above (or below) its target and reserves room with ``--deco-headroom``."""
    return CHANNEL_CLIP in placement_channels(decoration_id)


@lru_cache(maxsize=None)
def _painted_below(decoration_id):
    """{channel: selectors} for the channels a decoration paints on elements below its target.

    It reads the decoration's own CSS, with ``TARGET`` for the target. A channel that touches only the target
    is left out; a state or a direction of the target (``TARGET:hover``) is still the target.
    """
    found = {}
    for part, channels in css_claims(template_decorations.decoration_css(decoration_id, "TARGET")):
        selector = _PSEUDO_ELEMENT.sub("", part)
        if len(template_selectors.parse(selector)[0].parts) == 1:
            selector = "TARGET"
        for channel in channels:
            kept = found.setdefault(channel, [])
            if not any(template_selectors.covers(other, selector) for other in kept):
                kept.append(selector)
    return {channel: tuple(kept) for channel, kept in found.items() if kept != ["TARGET"]}


@lru_cache(maxsize=None)
def clips_target(decoration_id):
    """True when a decoration masks or clips its target, which hides whatever stands outside the target's box."""
    return any(
        CHANNEL_CLIP in channels and len(template_selectors.parse(part)[0].parts) == 1
        for part, channels in css_claims(template_decorations.decoration_css(decoration_id, "TARGET"))
    )


def painted_targets(decoration_id, channel, target):
    """The targets a placed decoration really paints through a channel: mostly just its own target.

    ``wink-dot-nav`` on ``nav`` gives ``nav a`` for ``::after``. A channel that names a table part
    (``background@header``) keeps the table: the part already says which cells it paints.
    An id of None stands for a plain CSS rule, which paints what its selector selects.
    """
    below = None if decoration_id is None else _painted_below(decoration_id).get(channel)
    if below is None or _parsed_target(target) is None:
        return (target,)
    selector = _as_one(THEME_SLOTS.get(target, target))
    return tuple(target if part == "TARGET" else part.replace("TARGET", selector, 1) for part in below)


def channel_overlap(channel, first, second):
    """Where two ``(decoration_id, target)`` pairs can paint one element through a channel, or None.

    Returns ``(proven, first painted target, second painted target)``. When one side paints below its target,
    a shared element puts one target inside the other, so targets that never nest cannot meet there.
    """
    possible = None
    for one in painted_targets(first[0], channel, first[1]):
        for two in painted_targets(second[0], channel, second[1]):
            if (one, two) != (first[1], second[1]) and not targets_may_nest(first[1], second[1]):
                continue
            if targets_overlap_proven(one, two):
                return True, one, two
            if possible is None and targets_may_overlap(one, two):
                possible = (False, one, two)
    return possible


def _overlaps(first, second):
    """{channel: ``channel_overlap``} for the channels two placed decorations can share on one element."""
    known = template_decorations.decorations()
    found = {
        channel: channel_overlap(channel, first, second)
        for channel in known[second[0]].uses if channel in known[first[0]].uses
    }
    return {channel: overlap for channel, overlap in found.items() if overlap}


# ---------------------------------------------------------------------------
# Palette


def palette_problems(palette):
    """Return the problems of a theme palette: complete maps, valid hex, AA contrast."""
    if not isinstance(palette, dict) or set(palette) != set(MODES):
        return ["palette must be an object with exactly the keys light and dark"]
    problems = []
    roles = {}
    for mode in MODES:
        colors = palette[mode]
        if not isinstance(colors, dict):
            problems.append(f"palette.{mode} must be an object of --color-* values")
            continue
        missing = [var for var in PALETTE_VARS if var not in colors]
        unknown = [var for var in colors if var not in PALETTE_VARS]
        if missing:
            problems.append(f"palette.{mode} lacks " + ", ".join(missing))
        if unknown:
            problems.append(f"palette.{mode} has unknown roles " + ", ".join(unknown)
                            + " (--color-outline-text is computed)")
        bad = [var for var, value in colors.items() if not (isinstance(value, str) and _HEX.match(value))]
        if bad:
            problems.append(f"palette.{mode} needs #RRGGBB values for " + ", ".join(bad))
        if missing or bad:
            continue
        roles[mode] = {_ROLE_BY_VAR[var]: value for var, value in colors.items() if var in _ROLE_BY_VAR}
    for mode, colors in roles.items():
        for text, surfaces, minimum in _TEXT_ON_SURFACES:
            for surface in surfaces:
                ratio = _contrast_ratio(colors[text], colors[surface])
                if ratio is None or ratio < minimum:
                    shown = "n/a" if ratio is None else f"{ratio:.2f}"
                    problems.append(
                        f"palette.{mode}: {text} on {surface} is {shown}:1, needs {minimum}:1"
                    )
        outline = _preview_rule_colors(colors)["outline_text"]
        for surface in ("background", "card"):
            ratio = _contrast_ratio(outline, colors[surface]) or 0
            if ratio < TEXT_CONTRAST:
                problems.append(
                    f"palette.{mode}: neither primary nor foreground reads on {surface} as outline text"
                )
    if len(roles) == 2:
        lighter = _contrast_ratio(roles["light"]["background"], "#FFFFFF") or 0
        darker = _contrast_ratio(roles["dark"]["background"], "#FFFFFF") or 0
        if lighter >= darker:
            problems.append("palette.dark must have a darker background than palette.light")
    return problems


def brand_roles_from_design(design, brand_colors):
    """Read the roles that brand seeds set from a design system built with those seeds."""
    if not brand_colors:
        return {}
    from palette import parse_seeds

    colors = (design or {}).get("colors") or {}
    roles = {}
    for seed in parse_seeds(brand_colors):
        for role in _BRAND_GROUPS[_SEED_GROUP[seed["role"]]]:
            if colors.get(role):
                roles[role] = colors[role]
    return roles


def _brand_group_fits(group, brand, roles):
    """A brand group may replace theme roles only if it stays readable on the theme."""
    action = brand.get(group[0])
    if not action:
        return False
    for surface in ("background", "card"):
        if (_contrast_ratio(action, roles[surface]) or 0) < UI_CONTRAST:
            return False
    if len(group) > 1 and brand.get(group[1]):
        if (_contrast_ratio(brand[group[1]], action) or 0) < TEXT_CONTRAST:
            return False
    return True


def _brand_ring_fits(brand, roles):
    """A primary seed brings the ring of the product category, not of the brand, so the ring is checked on its own."""
    return all(
        (_contrast_ratio(brand["ring"], roles[surface]) or 0) >= UI_CONTRAST for surface in ("background", "card")
    )


def _palette_roles(theme, mode, brand=None):
    roles = {_ROLE_BY_VAR[var]: value for var, value in theme.palette[mode].items() if var in _ROLE_BY_VAR}
    for group in _BRAND_GROUPS:
        if brand and _brand_group_fits(group, brand, roles):
            roles.update({
                role: brand[role] for role in group
                if brand.get(role) and (role != "ring" or _brand_ring_fits(brand, roles))
            })
    return roles


def effective_colors(theme_id, mode, brand_roles=None):
    """Return the role colours a theme gives a mode, with brand seeds applied; None without a palette."""
    theme = get_theme(theme_id)
    if theme.palette is None:
        return None
    if mode not in MODES:
        raise ValueError("mode must be light or dark.")
    return _palette_roles(theme, mode, (brand_roles or {}).get(mode))


def _declarations(roles, mode):
    colors = _preview_rule_colors(roles)
    outline_role = "primary" if colors["outline_text"] == colors["primary"] else "foreground"
    lines = [f"  color-scheme: {mode};"]
    lines += [f"  {css_var}: {colors[role]};" for role, css_var in _PREVIEW_COLOR_VARS.items()]
    lines.append(f"  --color-outline-text: var({_PREVIEW_COLOR_VARS[outline_role]});")
    return "\n".join(lines)


def _palette_css(theme, mode, dual, default, brand_roles):
    scope = theme_scope(theme.id)
    brand_roles = brand_roles or {}
    if not dual:
        if mode not in MODES:
            raise ValueError("mode must be light or dark.")
        roles = _palette_roles(theme, mode, brand_roles.get(mode))
        return f":root{scope} {{\n{_declarations(roles, mode)}\n}}\n"
    if default not in ("system", *MODES):
        raise ValueError("The default site theme must be system, light, or dark.")
    blocks = []
    for current in MODES:
        declarations = _declarations(_palette_roles(theme, current, brand_roles.get(current)), current)
        # Same selectors as site_theme._mode_css, one attribute deeper.
        explicit = f':root[data-uipro-theme="{current}"]{scope}'
        system = f':root[data-uipro-theme="system"]{scope}'
        fallback = f":root:not([data-uipro-theme]){scope}"
        if default == current:
            explicit += f", {fallback}"
        if default == "system":
            system += f", {fallback}"
        indented = "\n".join("  " + line for line in declarations.splitlines())
        blocks.append(
            f"{explicit} {{\n{declarations}\n}}\n"
            f"@media (prefers-color-scheme: {current}) {{\n  {system} {{\n{indented}\n  }}\n}}\n"
        )
    return "".join(blocks)


# ---------------------------------------------------------------------------
# Typography and decorations


def _typography_css(theme, design, scope):
    import template_typography

    if theme.typography == "from-design":
        if not design:
            raise ValueError(f"Theme {theme.id!r} sets typography from the design system, which was not supplied.")
        return template_typography.design_typography_css(design, scope=scope)
    return template_typography.typography_css(theme.typography, scope=scope)


def _material_css(theme):
    """The material part of the layer, between typography and decorations; empty for paper."""
    import template_materials

    return template_materials.material_css(theme.material, theme.id).strip()


def _known_type_presets():
    import template_typography

    return set(template_typography.TYPE_PRESETS)


# ---------------------------------------------------------------------------
# Validation


def _split_blocks(css):
    """Split comment-free CSS into (prelude, body) pairs. A statement has body None."""
    items, depth, quote, start, body_start, prelude = [], 0, None, 0, 0, ""
    index = 0
    while index < len(css):
        char = css[index]
        if quote:
            if char == "\\":
                index += 1
            elif char == quote:
                quote = None
        elif char in "\"'":
            quote = char
        elif char == "{":
            if depth == 0:
                prelude, body_start = css[start:index].strip(), index + 1
            depth += 1
        elif char == "}":
            depth -= 1
            if depth < 0:
                raise ValueError("unbalanced braces")
            if depth == 0:
                items.append((prelude, css[body_start:index]))
                start = index + 1
        elif char == ";" and depth == 0:
            items.append((css[start:index].strip(), None))
            start = index + 1
        index += 1
    if depth:
        raise ValueError("unbalanced braces")
    if css[start:].strip():
        items.append((css[start:].strip(), None))
    return items


def _lint_rules(css, theme_id, problems):
    scope = theme_scope(theme_id)
    allowed = (scope, f":root{scope}", f"html{scope}")
    try:
        blocks = _split_blocks(css)
    except ValueError as error:
        problems.append(f"css: {error}")
        return
    for prelude, body in blocks:
        if body is None:
            problems.append(f"css: statement {prelude[:40]!r} is not allowed; only rules are")
        elif prelude.startswith("@"):
            name = re.match(r"@([\w-]+)", prelude)
            name = name.group(1).lower() if name else ""
            if name in _AT_RULES_WITH_RULES:
                _lint_rules(body, theme_id, problems)
            elif name == "keyframes":
                keyframes = prelude[len("@keyframes"):].strip()
                if not keyframes.startswith(f"{theme_id}-"):
                    problems.append(f"css: @keyframes {keyframes or '(unnamed)'} must be named {theme_id}-<name>")
            else:
                problems.append(f"css: @{name or prelude[:20]} is not allowed in a theme")
        else:
            for part in split_selectors(prelude):
                if not part.startswith(allowed):
                    problems.append(f"css: selector {part[:60]!r} is not under {scope}")
            if "{" in body:
                problems.append(f"css: nested rules are not supported; write flat rules ({prelude[:40]!r})")


def css_problems(css, theme_id):
    """Return the mechanical problems of a theme's component and layout CSS."""
    if not isinstance(css, str):
        return ["css must be a string"]
    if not css.strip():
        return []
    problems = []
    stripped = _COMMENT.sub("", css)
    if len(css.encode("utf-8")) > CSS_BUDGET:
        problems.append(f"css: larger than {CSS_BUDGET} bytes")
    if re.search(r"</style", stripped, re.I):
        problems.append("css: contains </style")
    _lint_rules(stripped, theme_id, problems)
    outside = _DATA_URL.sub("", stripped)
    if "url(" in outside.lower():
        problems.append("css: url() is allowed only for a quoted data:image/svg+xml image")
    if re.search(r"https?:|//[a-z0-9]|@import", outside, re.I):
        problems.append("css: no network references and no @import")
    if _LITERAL_COLOUR.search(outside):
        problems.append("css: literal colour; use var(--color-*), var(--deco-*), color-mix() or currentColor")
    if _PHYSICAL.search(outside):
        problems.append("css: physical left/right property; use logical properties")
    if "!important" in stripped.lower():
        problems.append("css: !important is not allowed; the layer order already wins")
    if "prefers-color-scheme" in stripped:
        problems.append("css: do not branch on prefers-color-scheme; colour mode comes from the palette tokens")
    if _OUTLINE_OFF.search(stripped):
        problems.append("css: do not remove outlines; restyle :focus-visible instead")
    if _MOTION.search(stripped) and "prefers-reduced-motion" not in stripped:
        problems.append("css: motion needs an @media (prefers-reduced-motion: reduce) rule")
    return problems


def check_theme(theme):
    """Return every problem in a theme; an empty list means it can be registered."""
    if not isinstance(theme, Theme):
        return [f"{theme!r} is not a Theme"]
    label = theme.id if isinstance(theme.id, str) else repr(theme.id)
    problems = []
    if not isinstance(theme.id, str) or not _ID.match(theme.id) or len(theme.id) > 40:
        problems.append(f"{label}: id must be kebab-case and at most 40 characters")
        return problems
    for field in ("name", "summary"):
        value = getattr(theme, field)
        if not isinstance(value, str) or not value.strip():
            problems.append(f"{label}: {field} is required")
    if theme.palette is not None:
        problems.extend(f"{label}: {problem}" for problem in palette_problems(theme.palette))
    if theme.typography is not None and theme.typography != "from-design":
        if theme.typography not in _known_type_presets():
            problems.append(f"{label}: unknown typography preset {theme.typography!r}")
    defaults = _default_problems(theme)
    problems.extend(f"{label}: {problem}" for problem in defaults)
    problems.extend(f"{label}: {problem}" for problem in _decoration_problems(theme))
    problems.extend(f"{label}: {problem}" for problem in css_problems(theme.css, theme.id))
    if not any(problem.startswith("unknown material") for problem in defaults):
        # The material's CSS sits in the same layer, so it follows the same rules as Theme.css.
        material = _material_css(theme)
        problems.extend(f"{label}: material {problem}" for problem in css_problems(material, theme.id))
    return problems


def _default_problems(theme):
    """Check the material and the default decoration set and motion profile ids."""
    import template_decoration_sets
    import template_materials
    import template_motion_profiles

    problems = []
    if theme.material not in template_materials.MATERIALS:
        problems.append(f"unknown material {theme.material!r}; known: {', '.join(template_materials.MATERIALS)}")
    if theme.decoration_set is not None and theme.decoration_set not in template_decoration_sets.SETS:
        problems.append(
            f"unknown default decoration set {theme.decoration_set!r}; "
            f"known: {', '.join(template_decoration_sets.SETS)} (None means no set)"
        )
    if theme.motion_profile is not None and theme.motion_profile not in template_motion_profiles.PROFILES:
        problems.append(
            f"unknown default motion profile {theme.motion_profile!r}; "
            f"known: {', '.join(template_motion_profiles.PROFILES)} (None means no profile)"
        )
    if theme.id == DEFAULT_THEME and (
        theme.material != "paper" or theme.decoration_set is not None or theme.motion_profile is not None
    ):
        problems.append("boring-default must keep paper and no default set or motion profile")
    return problems


def _quoted_list(items, joiner="or"):
    names = [repr(item) for item in items]
    if len(names) <= 1:
        return "".join(names)
    return f"{', '.join(names[:-1])} {joiner} {names[-1]}"


def _channel_phrase(channels):
    return " and ".join(channels) if len(channels) <= 2 else ", ".join(channels[:-1]) + f" and {channels[-1]}"


def _taken_channels(pairs, skip, target, known):
    """The channels the decorations of a theme already use on elements a target can select."""
    return {
        channel for index, pair in enumerate(pairs) if index != skip
        for channel in known[pair[0]].uses if channel_overlap(channel, pair, (None, target))
    }


def _is_free(pairs, skip, decoration_id, target):
    """True when a decoration on a target would share no channel with the other decorations of a theme."""
    return not any(
        _overlaps(pair, (decoration_id, target)) for index, pair in enumerate(pairs) if index != skip
    )


def _alternative_decorations(pairs, skip, taken, known, limit=3):
    """Up to ``limit`` decorations that suit the target of a pair and use none of the channels already taken there."""
    replaced, target = pairs[skip]
    suited = [name for name in THEME_SLOTS if targets_may_overlap(name, target)]
    suited.sort(key=lambda name: (name != target_slot(target), len(SLOT_TAGS[name])))
    original = known[replaced]
    ranked = []
    for item in known.values():
        if item.id == replaced or set(item.uses) & taken:
            continue
        slots = [name for name in suited if name in item.targets]
        if slots and _is_free(pairs, skip, item.id, target):
            ranked.append((item.family != original.family, item.targets.index(slots[0]), len(item.css), item.id))
    return [entry[-1] for entry in sorted(ranked)[:limit]]


def _free_slots(pairs, skip, known, avoid, limit=3):
    """Up to ``limit`` of the slots the decoration of a pair suits where none of its channels is used yet."""
    decoration_id = pairs[skip][0]
    free = []
    for slot in known[decoration_id].targets:
        if slot not in THEME_SLOTS or targets_may_overlap(slot, avoid):
            continue
        if _is_free(pairs, skip, decoration_id, slot):
            free.append(slot)
    return free[:limit]


def _conflict_message(pairs, first, second, shared, known):
    """Explain a channel conflict between two decorations of a theme and what to do instead.

    ``first`` and ``second`` are indexes into ``pairs``; the later one is the one to move. ``shared`` maps
    each channel they share to its ``channel_overlap``.
    """
    (first_id, first_target), (second_id, second_target) = pairs[first], pairs[second]
    channels = _channel_phrase(list(shared))
    kind = element_kind(*next(iter(shared.values()))[1:])
    if first_target == second_target:
        head = (f"decorations {first_id!r} and {second_id!r} both use {channels} on {first_target!r} "
                f"({kind})")
    else:
        head = (f"decorations {first_id!r} (on {first_target!r}) and {second_id!r} (on {second_target!r}) "
                f"both use {channels} on {kind}")
    taken = _taken_channels(pairs, second, second_target, known) | set(shared)
    options = []
    alternatives = _alternative_decorations(pairs, second, taken, known)
    if alternatives:
        options.append(
            f"replace {second_id!r} with a decoration that uses none of {_channel_phrase(sorted(taken))} there "
            f"({_quoted_list(alternatives)})"
        )
    slots = _free_slots(pairs, second, known, first_target)
    if slots:
        options.append(f"move {second_id!r} to another slot where its channels are free ({_quoted_list(slots)})")
    options.append("remove one of the two")
    return (
        f"{head}. On one element, {'' if len(shared) == 1 else 'each of '}{channels} can carry only one "
        f"decoration, so one of the two would never show. Instead: " + "; or ".join(options)
    )


def _decoration_problems(theme):
    if not isinstance(theme.decorations, tuple):
        return ["decorations must be a tuple of (decoration_id, slot_or_selector) pairs"]
    problems = []
    known = template_decorations.decorations()
    valid = []
    for pair in theme.decorations:
        if not (isinstance(pair, tuple) and len(pair) == 2 and all(isinstance(item, str) for item in pair)):
            problems.append(f"decoration {pair!r} must be a (decoration_id, slot_or_selector) pair")
            continue
        decoration_id, target = pair
        if decoration_id not in known:
            problems.append(f"unknown decoration {decoration_id!r}")
            continue
        selector = THEME_SLOTS.get(target, target)
        if not selector.strip() or "{" in selector or "}" in selector:
            problems.append(f"decoration {decoration_id!r}: {target!r} is neither a slot nor a plain selector")
            continue
        if template_selectors.split_list(selector) is None:
            # An unclosed bracket would make the browser drop the rest of the layer without a word.
            problems.append(
                f"decoration {decoration_id!r}: the target {target!r} does not parse as a selector. Check its "
                "brackets, quotes and commas; comments and namespaces are not supported"
            )
            continue
        valid.append(pair)
    for later, pair in enumerate(valid):
        for earlier in range(later):
            shared = {
                channel: overlap for channel, overlap in _overlaps(valid[earlier], pair).items() if overlap[0]
            }
            if shared:
                problems.append(_conflict_message(valid, earlier, later, shared, known))
    return problems


def _valid_pairs(decorations):
    """The (index, decoration_id, target) of the well-formed pairs of a decorations tuple."""
    known = template_decorations.decorations()
    items = []
    for index, pair in enumerate(decorations):
        if not (isinstance(pair, tuple) and len(pair) == 2 and all(isinstance(item, str) for item in pair)):
            continue
        selector = THEME_SLOTS.get(pair[1], pair[1])
        if pair[0] in known and selector.strip() and "{" not in selector and "}" not in selector:
            items.append((index, pair[0], pair[1]))
    return items


@lru_cache(maxsize=256)
def uncertain_pairs(decorations):
    """The pairs of decorations that share a channel on elements that may overlap but are not proven to.

    Returns ``((earlier_index, later_index, channels), ...)`` over a tuple of ``(decoration_id, target)``
    pairs. Registration rejects only the proven overlaps. These are the rest, and a page settles them:
    ``rendered_conflicts`` parses the rendered page and fails when both paint one real element.
    A decoration set never leaves one, because it treats every possible overlap as a conflict.
    """
    items = _valid_pairs(decorations)
    found = []
    for position, (later, *second) in enumerate(items):
        for earlier, *first in items[:position]:
            overlaps = _overlaps(tuple(first), tuple(second))
            shared = tuple(channel for channel, overlap in overlaps.items() if not overlap[0])
            if shared:
                found.append((earlier, later, shared))
    return tuple(found)


def _never_together(first, second):
    """True when one target lets go of an element whenever the other holds it, through a ``:not()``.

    ``h2:not(section > h2:hover)`` and ``section > h2:hover`` both select a heading of the markup, but never at
    the same moment.
    """
    one, two = _parsed_target(first), _parsed_target(second)
    if one is None or two is None:
        return False

    def excludes(item, other):
        return any(
            excluded == other or template_selectors.covers((excluded,), (other,))
            for simple in item.subject.simples if simple[0] == "not" for excluded in simple[1]
        )

    return all(excludes(a, b) or excludes(b, a) for a in one for b in two)


def _narrowed(target, other):
    """The target written so that it stops matching what ``other`` matches, or None when that is too long to show."""
    selector = THEME_SLOTS.get(target, target).strip()
    other = THEME_SLOTS.get(other, other).strip()
    if len(selector) + len(other) > 120:
        return None
    return f"{_as_one(selector)}:not({other})"


def _rendered_message(decorations, earlier, later, shared, count, node, label, known, document, meeting):
    (first_id, first_target), (second_id, second_target) = decorations[earlier], decorations[later]
    channels = _channel_phrase(shared)
    head = (
        f"decorations {first_id!r} (on {first_target!r}) and {second_id!r} (on {second_target!r}) both use {channels} "
        f"on {'a real element' if count == 1 else f'{count} real elements'} of {label}, for example "
        f"{template_selectors.describe(node)}"
    )
    valid = [(item_id, target) for _, item_id, target in _valid_pairs(decorations)]
    skip = next(index for index, pair in enumerate(valid) if pair == (second_id, second_target))
    taken = _taken_channels(valid, skip, second_target, known) | set(shared)
    options = []
    first_paints, second_paints = (
        {painted for channel in shared for painted in painted_targets(item_id, channel, target)}
        for item_id, target in (decorations[earlier], decorations[later])
    )
    narrowed = _narrowed(second_target, ", ".join(sorted(THEME_SLOTS.get(item, item) for item in first_paints)))
    if second_paints != {second_target}:
        pass    # it paints below its target: a :not() on the target cannot spare one of those elements
    elif narrowed is None:
        spared = "the first target" if first_paints == {first_target} else f"what {first_id!r} paints"
        options.append(
            f"narrow {second_id!r} to the elements {first_id!r} does not decorate: add :not(<{spared}>) "
            f"to its target"
        )
    else:
        # Offer the narrowing only if it keeps something to decorate on this page, and really ends the clash.
        parsed = template_selectors.split_list(narrowed)
        if parsed is not None and document.select(parsed) and not any(
            meeting(decorations[earlier], (second_id, narrowed), channel) for channel in shared
        ):
            options.append(
                f"narrow {second_id!r} to the elements {first_id!r} does not decorate: write {narrowed!r} for it"
            )
    alternatives = _alternative_decorations(valid, skip, taken, known)
    if alternatives:
        options.append(
            f"replace {second_id!r} with a decoration that uses none of {_channel_phrase(sorted(taken))} there "
            f"({_quoted_list(alternatives)})"
        )
    slots = _free_slots(valid, skip, known, first_target)
    if slots:
        options.append(f"move {second_id!r} to another slot where its channels are free ({_quoted_list(slots)})")
    options.append("remove one of the two")
    return (
        f"{head}. On one element, {'' if len(shared) == 1 else 'each of '}{channels} can carry only one "
        f"decoration, so one of the two would never show. Instead: " + "; or ".join(options)
    )


def rendered_conflicts(decorations, html, label="the page"):
    """Settle the uncertain pairs of a decorations tuple on a rendered page; return one message per real clash.

    It parses the page only when the tuple has uncertain pairs (``uncertain_pairs``), so no theme, a theme
    with provably separate targets and every decoration set cost nothing. A clash is one real element that
    both decorations of a pair paint. ``label`` names the page in the message, for example ``template 'landing'``.
    A target that ``template_selectors`` cannot parse selects nothing here.
    """
    decorations = tuple(decorations)
    pairs = uncertain_pairs(decorations)
    if not pairs:
        return []
    document = template_selectors.parse_html(html)
    known = template_decorations.decorations()
    matched = {}

    def elements(target):
        if target not in matched:
            parsed = _parsed_target(target)
            matched[target] = set() if parsed is None else {node.uid for node in document.select(parsed)}
        return matched[target]

    def meeting(first, second, channel):
        """The elements two placed decorations both paint through a channel."""
        found = set()
        for one in painted_targets(first[0], channel, first[1]):
            for two in painted_targets(second[0], channel, second[1]):
                if not _never_together(one, two):
                    found |= elements(one) & elements(two)
        return found

    problems = []
    for earlier, later, shared in pairs:
        common = {channel: meeting(decorations[earlier], decorations[later], channel) for channel in shared}
        met = tuple(channel for channel in shared if common[channel])
        if met:
            uids = set().union(*common.values())
            node = document.elements[min(uids)]
            problems.append(
                _rendered_message(decorations, earlier, later, met, len(uids), node, label, known, document, meeting)
            )
    return problems


def check_rendered_look(look, html, label):
    """Raise a ValueError when a look has a real clash on a rendered page (see ``rendered_conflicts``)."""
    if look is None or look.theme_id is None or not look.decorations:
        return
    problems = rendered_conflicts(look.decorations, html, label)
    if problems:
        raise ValueError(f"Design theme {look.theme_id!r}: " + "; ".join(problems))


def register_theme(theme, *, check=True):
    """Validate a theme and add it to ``THEMES``. Theme modules call this at import.

    ``check=False`` skips the validation, which is slow for every start. Only the shipped themes use it,
    because the tests run ``check_theme`` on each of them.
    """
    problems = check_theme(theme) if check else []
    if problems:
        raise ValueError("Invalid design theme: " + "; ".join(problems))
    if theme.id in THEMES:
        raise ValueError(f"Duplicate design theme {theme.id!r}.")
    THEMES[theme.id] = theme
    return theme


# ---------------------------------------------------------------------------
# Lookup and CSS


def get_theme(theme_id):
    """Return a theme by id; a ValueError names the known ids."""
    if isinstance(theme_id, str) and theme_id in THEMES:
        return THEMES[theme_id]
    raise ValueError(f"Unknown design theme {theme_id!r}. Known themes: {', '.join(THEMES)}.")


def list_themes():
    """Return every registered theme, the default first."""
    return list(THEMES.values())


def normalize_theme_id(value, *, field="design_theme"):
    """Validate a theme id from a config file or option. Returns the id, or None for None."""
    if value is None:
        return None
    if not isinstance(value, str):
        raise ValueError(f"{field} must be a theme id.")
    try:
        return get_theme(value).id
    except ValueError as error:
        raise ValueError(f"{field}: {error}") from error


def theme_summary(theme):
    """Describe a theme for listings."""
    return {
        "id": theme.id,
        "name": theme.name,
        "summary": theme.summary,
        "palette": theme.palette is not None,
        "typography": theme.typography,
        "decorations": [list(pair) for pair in theme.decorations],
        "material": theme.material,
        "decoration_set": theme.decoration_set,
        "motion_profile": theme.motion_profile,
    }


@dataclass(frozen=True)
class Look:
    """What one page or site gets: its theme layer, decoration set and motion profile.

    ``theme_id`` is None when there is no theme layer at all (no theme, or
    ``boring-default`` with no set): the page is then byte-identical to a page
    rendered before themes existed, apart from a motion profile, which works
    without a theme. ``decorations`` is the theme's own decorations followed by
    the pairs the set placed.
    """

    theme_id: str | None
    decoration_set: str | None
    motion_profile: str | None
    decorations: tuple = ()


def resolve_look(design_theme=None, decoration_set=None, motion_profile=None, *, prefix=""):
    """Resolve the theme, set and motion settings of a page or site into a ``Look``.

    - ``decoration_set`` and ``motion_profile``: None (or "") means "not given",
      so the theme's default applies; ``"none"`` turns the part off; an id wins
      over the default. With no theme the defaults are none.
    - A set without a theme (or on ``boring-default``) renders on
      ``boring-default``: the layers and the set's decorations, nothing else.
    - ``prefix`` starts the field names in error messages, such as
      ``"config.json."`` or ``"Site "``.
    """
    import template_decoration_sets
    import template_motion_profiles

    theme_id = normalize_theme_id(design_theme, field=f"{prefix}design_theme")
    theme = get_theme(theme_id) if theme_id is not None else None
    set_id = template_decoration_sets.normalize_set_id(decoration_set, field=f"{prefix}decoration_set")
    if set_id is None:
        set_id = theme.decoration_set if theme is not None else None
    elif set_id == template_decoration_sets.NO_SET:
        set_id = None
    if motion_profile is None or motion_profile == "":
        motion_id = theme.motion_profile if theme is not None else None
    else:
        field = f"{prefix}motion_profile"
        try:
            motion_id = template_motion_profiles.normalize_profile_id(motion_profile, field=field)
        except ValueError as error:
            if field in str(error):
                raise
            raise ValueError(f"{field}: {error}") from error
    if (theme is None or theme.id == DEFAULT_THEME) and set_id is None:
        return Look(None, None, motion_id, ())
    base = theme if theme is not None else THEMES[DEFAULT_THEME]
    placed = tuple(template_decoration_sets.place_set(set_id, base)) if set_id is not None else ()
    return Look(base.id, set_id, motion_id, tuple(base.decorations) + placed)


def theme_css(theme_id, *, mode="light", dual=False, design=None, brand_roles=None, default="system", look=None):
    """Return the CSS of the theme layer, unwrapped. Empty for ``boring-default``.

    Order: palette, typography, decorations, the theme's own CSS. Every rule is
    scoped under ``[data-design-theme="<id>"]``.

    - ``mode``: the page's colour mode, light or dark. A dual site ignores it.
    - ``dual``: emit both palettes under the ``data-uipro-theme`` selectors of a
      light, dark and system switcher, with ``default`` as the site default.
    - ``design``: the design system. Typography ``from-design`` reads it.
    - ``brand_roles``: ``{"light": {role: hex}, "dark": {...}}`` from
      ``brand_roles_from_design``. A brand seed replaces the roles it sets
      (primary with on_primary and ring, secondary, accent) only when the
      colour stays readable on the theme's surfaces. Everything else keeps the
      theme palette.
    """
    theme = get_theme(theme_id)
    if look is not None and look.theme_id != theme.id:
        raise ValueError(f"The look belongs to theme {look.theme_id!r}, not {theme.id!r}.")
    decorations = theme.decorations if look is None else look.decorations
    if theme.id == DEFAULT_THEME and not decorations:
        return ""
    return _layer_css(theme, decorations, mode, dual, design, brand_roles, default)


def _layer_css(theme, decorations, mode, dual, design, brand_roles, default):
    """Build the layer of a ``Theme`` object with the given decoration pairs."""
    scope = theme_scope(theme.id)
    parts = [f"/* design theme: {theme.id} */\n"]
    if theme.palette is not None:
        parts.append("/* palette */\n" + _palette_css(theme, mode, dual, default, brand_roles))
    if theme.typography is not None:
        typography = _typography_css(theme, design, scope).strip()
        if typography:
            parts.append("/* typography */\n" + typography + "\n")
    material = _material_css(theme)
    if material:
        parts.append("/* material */\n" + material + "\n")
    for decoration_id, target in decorations:
        parts.append(template_decorations.decoration_css(decoration_id, target_selector(target, theme.id)))
    if theme.css.strip():
        parts.append("/* theme */\n" + theme.css.strip() + "\n")
    return "".join(parts)


@lru_cache(maxsize=1)
def _budget_design():
    """A typical design system, for sizing a theme whose typography follows the design."""
    from design_system import generate_design_system

    design = generate_design_system("B2B analytics SaaS", project_name="Budget")["design_system"]
    return {**design, "typography": {**(design.get("typography") or {}), "google_fonts_url": ""}}


FROM_DESIGN_RESERVE = 3_000   # bytes kept free when typography follows the design: pairings differ in size


def layer_bytes(theme, decorations=None, *, design=None):
    """The size in bytes of a theme's layer in its widest case: a switchable site, with both palettes.

    ``theme`` is a ``Theme`` (registered or not). ``decorations`` defaults to the theme's own pairs; pass a
    longer tuple to size a look. A theme whose typography follows the design is sized with a typical design
    and ``FROM_DESIGN_RESERVE`` extra bytes. Compare the result with ``LAYER_BUDGET``.
    """
    pairs = tuple(theme.decorations) if decorations is None else tuple(decorations)
    reserve = 0
    if theme.typography == "from-design":
        design = design or _budget_design()
        reserve = FROM_DESIGN_RESERVE
    css = _layer_css(theme, pairs, "light", True, design, None, "system")
    return len(css.encode("utf-8")) + reserve


def apply_theme(theme_id, design, *, brand_colors=None, look=None):
    """Prepare one page for a theme: return (design, theme layer CSS).

    The returned design carries the colours the theme gives the page's mode, so
    metadata built from the design (brand icon, theme colour) matches the page.
    ``boring-default`` with no decorations returns the design unchanged and no
    CSS. ``look`` (from ``resolve_look``) adds the set's decorations.
    """
    theme = get_theme(theme_id)
    if theme.id == DEFAULT_THEME and (look is None or not look.decorations):
        return design, ""
    mode = "dark" if _is_dark(design) else "light"
    brand = {mode: brand_roles_from_design(design, brand_colors)} if brand_colors else None
    css = theme_css(theme.id, mode=mode, design=design, brand_roles=brand, look=look)
    colors = effective_colors(theme.id, mode, brand)
    if colors is not None:
        design = {**design, "colors": {**(design.get("colors") or {}), **colors}, "color_mode": mode}
    return design, css


# One explicit import per theme. Each theme module registers itself, so the
# import order is the listing order.

import template_theme_atelier
import template_theme_intaglio
import template_theme_clay
import template_theme_prism
