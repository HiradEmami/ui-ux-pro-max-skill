"""Dividers, frames and ornaments: decorations for design themes (see template_decorations).

Fifty entries. The first twenty are the original set and keep their ids and order (themes use some); thirty
more follow. In each group the order is the one a theme designer reaches for them in: quiet staples,
then signature pieces, then bolder ones.

House conventions for this family:

- A rule is quiet: ``RULE`` is the hairline colour. It mixes the ``%INK%`` token
  with a little ``currentColor`` so a hairline stays visible on the default
  token and still follows a theme that sets ``--deco-ink``. ``STRONG`` and
  ``DOT`` are the same mix at a heavier weight. A mark (diamond, tick, seal,
  star) takes ``%ACCENT%``.
- An SVG shape is a data URL used as a ``mask`` and painted with a placeholder
  colour. ``_svg`` builds the URL: single quotes inside, ``<`` ``>`` ``#``
  encoded, ``preserveAspectRatio='none'`` when the tile stretches with
  ``%SIZE%``. The other SVG uses are neutral shades at low opacity: black for the fold of a bookmark
  ribbon, white for the highlight on a pearl.
- An entry that hangs a pseudo-element on an edge sets ``position: relative``
  on the target, and its description says so.
- An edge that cuts the element (wave, torn paper, ticket notch) masks the
  target itself, so it clips that element's own shadow and outline. The wave
  and tear stop 18 to 24 px above the bottom edge, which every template
  section out-pads.
- Lines drawn as 1px background layers are placed with ``calc(100% - inset)``.
  A percentage position measures from the layer's own size, so a 1px layer
  placed at ``calc(100% - 0.5rem)`` sits exactly 0.5rem from the edge.
- Where an offset cannot be logical (a box-shadow), the entry carries a
  ``:dir(rtl)`` rule that mirrors it. The same goes for a gradient angle (airmail-border), a pair of
  scissors (cut-line), and any drawing with a facing (manicule-bullets, laurel-sprig).
- A pseudo-element that carries a mask is not listed as the target's ``mask`` channel: only an entry that
  masks the target itself (wave, torn paper, ticket notch, stamp perforation, deckled edge, pinked edge)
  lists it, and its description says it clips the element's own shadow and outline.
- An edge divider hangs a pseudo-element across the block-end edge with ``z-index: 1`` so the next section
  cannot paint over it, and ``mask-repeat: round`` with a position of ``0`` keeps whole tiles on the edge.
- A frame drawn inside the target (the corner frames, the dimension lines) paints behind the content with
  ``z-index: -1`` and ``isolation: isolate``, and sets the padding it needs so text stays clear.
- Counter-driven marks (folio, clause, plate, steps) use one counter name each, prefixed ``deco-``.
"""

from template_decorations import Decoration


def _svg(width, height, body, *, stretch=False):
    """Return a quoted data URL for a shape used as a mask (its colour is ignored)."""
    ratio = " preserveAspectRatio='none'" if stretch else ""
    markup = (
        "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 %s %s'%s>%s</svg>" % (width, height, ratio, body)
    )
    return 'url("data:image/svg+xml,' + markup.replace("<", "%3C").replace(">", "%3E").replace("#", "%23") + '")'


# A hairline that stays visible on the default token and still follows --deco-ink.
RULE = "color-mix(in srgb, %INK%, currentColor 18%)"
STRONG = "color-mix(in srgb, %INK%, currentColor 45%)"
DOT = "color-mix(in srgb, %INK%, currentColor 35%)"


def _solid(colour):
    return "linear-gradient(%s, %s)" % (colour, colour)


# --- ornament-rule: lozenge with flanking dots between two fading hairlines -------------------
_ORNAMENT = _svg(
    76,
    20,
    "<path d='M38 1.5 49 10 38 18.5 27 10Z' fill='none' stroke='black' stroke-width='1'/>"
    "<path d='M38 6 42.8 10 38 14 33.2 10Z'/>"
    "<circle cx='12' cy='10' r='1.5'/><circle cx='64' cy='10' r='1.5'/>"
    "<circle cx='5' cy='10' r='.9'/><circle cx='71' cy='10' r='.9'/>",
)

# --- wave-edge: a sine wave with a ghost wave beneath it, a quarter wave apart ----------------
_WAVE = _svg(
    120,
    24,
    "<path fill-opacity='.3' d='M0 -20H120V20C100 20 80 12 60 12C40 12 20 20 0 20Z'/>"
    "<path d='M0 0H120V9Q90 17 60 9Q30 1 0 9Z'/>",
    stretch=True,
)

# --- torn-edge: a torn profile with a paler fibre edge under it ------------------------------
_TORN = _svg(
    480,
    18,
    "<path fill-opacity='.3' d='M0 0H480L480 11.9L472 10.6L464 9.8L456 9.4L448 9.5L440 8.5L432 5.6L424 8.4L416 9.9"
    "L408 9.8L400 9.4L392 9.9L384 10.3L376 9.2L368 9.6L360 11.5L352 11.6L344 13.2L336 15.3L328 12.6L320 10.1L312 9.4"
    "L304 8.4L296 9.1L288 7.2L280 7.1L272 8.8L264 9.6L256 9.8L248 6.8L240 6.2L232 9.6L224 9L216 11.2L208 12.4L200 12.4"
    "L192 12.8L184 13.8L176 10.2L168 10.2L160 11.2L152 10.3L144 10L136 9.7L128 8.5L120 9.9L112 7.6L104 7.4L96 5.1"
    "L88 7.1L80 9.7L72 10L64 11.7L56 9.9L48 10.7L40 11.1L32 9.7L24 10.6L16 12.1L8 12.1L0 11.9Z'/>"
    "<path d='M0 0H480L480 9.4L472 7.5L464 7.5L456 6.2L448 3.7L440 3.6L432 4.6L424 3.7L416 7.3L408 6.2L400 5L392 6.9"
    "L384 7.4L376 6.3L368 8.2L360 6.8L352 9L344 8.4L336 10L328 8.4L320 6.4L312 6.4L304 6.8L296 7.2L288 6.6L280 4.1"
    "L272 5.7L264 7.2L256 5.7L248 4.5L240 3.7L232 6.1L224 6.4L216 7.3L208 6.5L200 8.4L192 9.1L184 7.9L176 7.4L168 4.4"
    "L160 5.4L152 7.9L144 7.9L136 8.1L128 7.8L120 4.5L112 5.8L104 4.4L96 1.1L88 3.2L80 4.8L72 8.5L64 8L56 7.7L48 7.3"
    "L40 8.7L32 7.3L24 6.5L16 8.9L8 9.4L0 9.4Z'/>",
    stretch=True,
)

# --- stamp-seal: scalloped ring, dotted ring and a star ---------------------------------------
_SEAL = _svg(
    100,
    100,
    "<path fill='none' stroke='black' stroke-width='2.4' stroke-linejoin='round' d='M50 8A6.6 6.6 0 0 1 61.8 9.7"
    "A6.6 6.6 0 0 1 72.7 14.7A6.6 6.6 0 0 1 81.7 22.5A6.6 6.6 0 0 1 88.2 32.6A6.6 6.6 0 0 1 91.6 44"
    "A6.6 6.6 0 0 1 91.6 56A6.6 6.6 0 0 1 88.2 67.4A6.6 6.6 0 0 1 81.7 77.5A6.6 6.6 0 0 1 72.7 85.3"
    "A6.6 6.6 0 0 1 61.8 90.3A6.6 6.6 0 0 1 50 92A6.6 6.6 0 0 1 38.2 90.3A6.6 6.6 0 0 1 27.3 85.3"
    "A6.6 6.6 0 0 1 18.3 77.5A6.6 6.6 0 0 1 11.8 67.4A6.6 6.6 0 0 1 8.4 56A6.6 6.6 0 0 1 8.4 44"
    "A6.6 6.6 0 0 1 11.8 32.6A6.6 6.6 0 0 1 18.3 22.5A6.6 6.6 0 0 1 27.3 14.7A6.6 6.6 0 0 1 38.2 9.7"
    "A6.6 6.6 0 0 1 50 8Z'/>"
    "<circle cx='50' cy='50' r='35' fill='none' stroke='black' stroke-width='1.4'/>"
    "<circle cx='50' cy='50' r='29.5' fill='none' stroke='black' stroke-width='2.2' stroke-linecap='round'"
    " stroke-dasharray='0 6.18'/>"
    "<path d='M50 33 54.3 44 66.2 44.7 57 52.3 60 63.8 50 57.4 40 63.8 43 52.3 33.8 44.7 45.7 44Z'/>",
)

# --- bullet-ornaments: a concave four-point star ----------------------------------------------
_STAR = _svg(
    20,
    20,
    "<path d='M10 0C10.8 6 14 9.2 20 10C14 10.8 10.8 14 10 20C9.2 14 6 10.8 0 10C6 9.2 9.2 6 10 0Z'/>",
)

# --- ribbon-tab: the shaded half of the fold, a neutral black at low opacity -------------------
_FOLD = _svg(2, 1, "<rect x='1' width='1' height='1' fill='black' fill-opacity='.18'/>", stretch=True)


HAIRLINE_DOUBLE_RULE = Decoration(
    id="hairline-double-rule",
    family="dividers",
    kind="divider",
    name="Thick-thin rule",
    description=(
        "A classic thick-thin rule on the block-end edge of the target: a 3px line on the edge and a hairline "
        "above it with a 3px gap. Drawn with two background layers, so it adds no markup and leaves the "
        "target's own background colour alone."
    ),
    css=(
        "%SEL% {\n"
        "  background-image: " + _solid(STRONG) + ", " + _solid(RULE) + ";\n"
        "  background-repeat: no-repeat;\n"
        "  background-size: 100% 3px, 100% 1px;\n"
        "  background-position: 0 100%, 0 calc(100% - 6px);\n"
        "}"
    ),
    uses=("background",),
    targets=("section", "footer", "hero", "nav"),
)

FADE_RULE = Decoration(
    id="fade-rule",
    family="dividers",
    kind="divider",
    name="Fading rule",
    description=(
        "A hairline centred on the block-end edge that fades out to nothing at both ends, with a short accent "
        "dash at its middle. Symmetric, so it reads the same left to right and right to left."
    ),
    css=(
        "%SEL% {\n"
        "  background-image: " + _solid("%ACCENT%") + ", linear-gradient(90deg, transparent, " + RULE + " 18%, "
        + RULE + " 82%, transparent);\n"
        "  background-repeat: no-repeat;\n"
        "  background-size: 3rem 2px, min(100%, 48rem) 1px;\n"
        "  background-position: 50% 100%, 50% 100%;\n"
        "}"
    ),
    uses=("background",),
    targets=("section", "hero", "footer"),
)

HEADING_RULE = Decoration(
    id="heading-rule",
    family="dividers",
    kind="ornament",
    name="Heading side rule",
    description=(
        "A short accent tick before the heading and a hairline after the last word that runs on to the end of "
        "the line, level with the middle of the lowercase letters. It is built from inline boxes, so wrapped "
        "and centred headings keep working; the rule is clipped at the heading box."
    ),
    css=(
        "%SEL% { overflow-x: clip; }\n"
        "%SEL%::before,\n"
        "%SEL%::after {\n"
        '  content: "";\n'
        "  display: inline-block;\n"
        "  vertical-align: middle;\n"
        "  pointer-events: none;\n"
        "}\n"
        "%SEL%::before {\n"
        "  inline-size: clamp(1rem, 1.2em, 1.75rem);\n"
        "  block-size: 2px;\n"
        "  margin-inline-end: clamp(0.5rem, 0.5em, 0.75rem);\n"
        "  background: %ACCENT%;\n"
        "}\n"
        "%SEL%::after {\n"
        "  inline-size: 100%;\n"
        "  block-size: 1px;\n"
        "  margin-inline: clamp(0.5rem, 0.5em, 0.75rem) -100%;\n"
        "  background: " + RULE + ";\n"
        "}\n"
        # Built-in English sample text keeps its own reading order on a right-to-left catalog page (the plaintext
        # rule of template_library), so the hairline would run back through the words. The tick stays, with its
        # gap on the side of the text.
        "%SEL%:is(.catalog-page[lang=en] :is(h1, h2, h3)):lang(en):dir(rtl)::before { direction: ltr; }\n"
        "%SEL%:is(.catalog-page[lang=en] :is(h1, h2, h3)):lang(en):dir(rtl)::after { content: none; }"
    ),
    uses=("::before", "::after"),
    targets=("heading", "section"),
)

TABLE_HEADER_RULE = Decoration(
    id="table-header-rule",
    family="dividers",
    kind="divider",
    name="Table header rule",
    description=(
        "A 2px accent rule under the header cells of a table and a hairline between body rows, with none after "
        "the last row. Sets border-collapse: collapse on the table so the lines join."
    ),
    css=(
        "%SEL% { border-collapse: collapse; }\n"
        "%SEL% thead th {\n"
        "  border-block-end: 0;\n"
        "  background-image: " + _solid("%ACCENT%") + ";\n"
        "  background-repeat: no-repeat;\n"
        "  background-size: 100% 2px;\n"
        "  background-position: 0 100%;\n"
        "}\n"
        "%SEL% tbody :is(th, td) { border-block-end: 1px solid " + RULE + "; }\n"
        "%SEL% tbody tr:last-child > :is(th, td) { border-block-end-color: transparent; }"
    ),
    uses=("background@header", "border@cells"),
    targets=("table",),
)

DOTTED_LEADER = Decoration(
    id="dotted-leader",
    family="dividers",
    kind="divider",
    name="Dotted leader rows",
    description=(
        "Evenly spaced round dots between the items of a list, like the leader in a menu or a contents page. "
        "Drawn with a radial-gradient background on each list item; the last item has none."
    ),
    css=(
        "%SEL% > li {\n"
        "  padding-block: 0.6em;\n"
        "  background-image: radial-gradient(circle at 50% 50%, " + DOT + " 0.9px, transparent 1.4px);\n"
        "  background-repeat: repeat-x;\n"
        "  background-size: 7px 3px;\n"
        "  background-position: 0 100%;\n"
        "}\n"
        "%SEL% > li:last-child { background-image: none; }"
    ),
    uses=("background",),
    targets=("list",),
)

CORNER_BRACKETS = Decoration(
    id="corner-brackets",
    family="dividers",
    kind="frame",
    name="Corner brackets",
    description=(
        "Four hairline L-shaped brackets inset in the corners, like the marks on a viewfinder. The top and "
        "bottom brackets on one diagonal take the accent, the other two the quiet rule colour. Draws with "
        "background layers only and leaves the target's own background colour alone; give the target at least "
        "1.25rem of padding so text stays clear of the brackets."
    ),
    css=(
        "%SEL% {\n"
        "  --bk-inset: 0.75rem;\n"
        "  --bk-arm: 1.125rem;\n"
        "  --bk-a: %ACCENT%;\n"
        "  --bk-r: " + RULE + ";\n"
        "  background-image:\n"
        "    linear-gradient(var(--bk-a), var(--bk-a)), linear-gradient(var(--bk-a), var(--bk-a)),\n"
        "    linear-gradient(var(--bk-r), var(--bk-r)), linear-gradient(var(--bk-r), var(--bk-r)),\n"
        "    linear-gradient(var(--bk-r), var(--bk-r)), linear-gradient(var(--bk-r), var(--bk-r)),\n"
        "    linear-gradient(var(--bk-a), var(--bk-a)), linear-gradient(var(--bk-a), var(--bk-a));\n"
        "  background-repeat: no-repeat;\n"
        "  background-size:\n"
        "    var(--bk-arm) 1px, 1px var(--bk-arm), var(--bk-arm) 1px, 1px var(--bk-arm),\n"
        "    var(--bk-arm) 1px, 1px var(--bk-arm), var(--bk-arm) 1px, 1px var(--bk-arm);\n"
        "  background-position:\n"
        "    left var(--bk-inset) top var(--bk-inset), left var(--bk-inset) top var(--bk-inset),\n"
        "    right var(--bk-inset) top var(--bk-inset), right var(--bk-inset) top var(--bk-inset),\n"
        "    left var(--bk-inset) bottom var(--bk-inset), left var(--bk-inset) bottom var(--bk-inset),\n"
        "    right var(--bk-inset) bottom var(--bk-inset), right var(--bk-inset) bottom var(--bk-inset);\n"
        "}"
    ),
    uses=("background",),
    targets=("card", "hero", "section", "figure"),
)

DOUBLE_FRAME = Decoration(
    id="double-frame",
    family="dividers",
    kind="frame",
    name="Double frame",
    description=(
        "Two hairline frames: an inner keyline drawn inside the target with background layers, 0.5rem from its "
        "edge, and an outer ring set off with an outline gap. Square inside, following the target's radius "
        "outside. Needs 0.3125rem of free space around the target for the ring."
    ),
    css=(
        "%SEL% {\n"
        "  outline: 1px solid " + RULE + ";\n"
        "  outline-offset: 0.3125rem;\n"
        "  background-image: " + ", ".join([_solid(RULE)] * 4) + ";\n"
        "  background-repeat: no-repeat;\n"
        "  background-size: calc(100% - 1rem) 1px, calc(100% - 1rem) 1px, 1px calc(100% - 1rem), "
        "1px calc(100% - 1rem);\n"
        "  background-position: 0.5rem 0.5rem, 0.5rem calc(100% - 0.5rem), 0.5rem 0.5rem, "
        "calc(100% - 0.5rem) 0.5rem;\n"
        "}"
    ),
    uses=("background", "outline"),
    targets=("card", "hero", "figure"),
)

QUOTE_MARK = Decoration(
    id="quote-mark",
    family="dividers",
    kind="ornament",
    name="Hanging quotation mark",
    description=(
        "A large serif opening quotation mark in the accent colour, set on its own line above the first line "
        "of a quote and aligned with the quote's text, whatever padding or border the quote has. It is an "
        "in-flow block, so it takes about 2.75rem of height at the start of the quote."
    ),
    css=(
        "%SEL%::before {\n"
        '  content: "“" / "";\n'
        "  display: block;\n"
        "  block-size: 2.75rem;\n"
        "  overflow: clip;\n"
        '  font-family: Georgia, "Times New Roman", serif;\n'
        "  font-size: 5rem;\n"
        "  font-weight: 700;\n"
        "  font-style: normal;\n"
        "  line-height: 1;\n"
        "  color: %ACCENT%;\n"
        "  opacity: 0.45;\n"
        "  pointer-events: none;\n"
        "}"
    ),
    uses=("::before",),
    targets=("quote",),
)

DROP_CAP = Decoration(
    id="drop-cap",
    family="dividers",
    kind="ornament",
    name="Drop cap",
    description=(
        "The first letter of the target's first paragraph is set as a two-line serif drop cap in the accent "
        "colour. It styles ::first-letter, so a ::before text on that paragraph would take the cap instead."
    ),
    css=(
        "%SEL% > p:first-of-type::first-letter {\n"
        "  float: inline-start;\n"
        '  font-family: Georgia, "Times New Roman", serif;\n'
        "  font-size: 3.5em;\n"
        "  font-weight: 700;\n"
        "  line-height: 0.85;\n"
        "  margin-inline-end: 0.12em;\n"
        "  margin-block-start: 0.04em;\n"
        "  color: %ACCENT%;\n"
        "}"
    ),
    uses=("::first-letter",),
    targets=("section", "card"),
)

BULLET_ORNAMENTS = Decoration(
    id="bullet-ornaments",
    family="dividers",
    kind="ornament",
    name="Sparkle bullets",
    description=(
        "Replaces list bullets with a small four-pointed star in the accent colour, drawn as a mask so it "
        "follows the palette. Sets list-style: none on the list and indents its items."
    ),
    css=(
        "%SEL% {\n"
        "  list-style: none;\n"
        "  padding-inline-start: 0;\n"
        "}\n"
        "%SEL% > li {\n"
        "  position: relative;\n"
        "  padding-inline-start: 1.6em;\n"
        "}\n"
        "%SEL% > li::before {\n"
        '  content: "";\n'
        "  position: absolute;\n"
        "  inset-inline-start: 0.1em;\n"
        "  inset-block-start: calc(0.5lh - 0.4em);\n"
        "  inline-size: 0.8em;\n"
        "  block-size: 0.8em;\n"
        "  background: %ACCENT%;\n"
        "  mask: " + _STAR + " center / contain no-repeat;\n"
        "  pointer-events: none;\n"
        "}"
    ),
    uses=("::before",),
    targets=("list",),
)

ORNAMENT_RULE = Decoration(
    id="ornament-rule",
    family="dividers",
    kind="divider",
    name="Lozenge rule",
    description=(
        "A centred lozenge with a dot on each side, between two hairlines that fade out toward the edges. It "
        "straddles the block-end edge of the target, so it works as the break between two sections. Sets "
        "position: relative on the target."
    ),
    css=(
        "%SEL% { position: relative; }\n"
        "%SEL%::after {\n"
        '  content: "";\n'
        "  position: absolute;\n"
        "  inset-inline: 0;\n"
        "  inset-block-end: -10px;\n"
        "  inline-size: min(100%, 46rem);\n"
        "  block-size: 20px;\n"
        "  margin-inline: auto;\n"
        "  pointer-events: none;\n"
        "  background: linear-gradient(90deg, " + RULE + " calc(50% - 38px), %ACCENT% calc(50% - 38px) "
        "calc(50% + 38px), " + RULE + " calc(50% + 38px));\n"
        "  mask:\n"
        "    " + _ORNAMENT + " center / 76px 20px no-repeat,\n"
        "    linear-gradient(90deg, transparent, currentColor) 0 50% / calc(50% - 38px) 1px no-repeat,\n"
        "    linear-gradient(270deg, transparent, currentColor) 100% 50% / calc(50% - 38px) 1px no-repeat;\n"
        "}"
    ),
    uses=("::after",),
    targets=("section", "hero", "card", "footer"),
)

SECTION_NUMBER = Decoration(
    id="section-number",
    family="dividers",
    kind="ornament",
    name="Section number badge",
    description=(
        "A small outlined pill with the section's running number (01, 02, ...) above its content, counted by a "
        "CSS counter over the matched sections, which must be siblings. Takes one in-flow line at the start of "
        "the section."
    ),
    css=(
        "%SEL% { counter-increment: deco-section; }\n"
        "%SEL%::before {\n"
        '  content: counter(deco-section, decimal-leading-zero) / "";\n'
        "  display: inline-block;\n"
        "  margin-block-end: 0.75rem;\n"
        "  padding: 0.15em 0.7em;\n"
        "  border: 1px solid color-mix(in srgb, %ACCENT% 45%, transparent);\n"
        "  border-radius: 999px;\n"
        "  color: %ACCENT%;\n"
        "  font-size: 0.72rem;\n"
        "  font-weight: 600;\n"
        "  line-height: 1.5;\n"
        "  letter-spacing: 0.14em;\n"
        "  font-variant-numeric: tabular-nums;\n"
        "  pointer-events: none;\n"
        "}"
    ),
    uses=("::before",),
    targets=("section",),
)

FOOTER_TICKS = Decoration(
    id="footer-ticks",
    family="dividers",
    kind="divider",
    name="Measure ticks",
    description=(
        "A fine ruler along the block-start edge of a footer: a hairline with small ticks every third of the "
        "cell size and an accent tick every fifth one. Follows --deco-size (best at a multiple of 3px) and uses "
        "background layers only."
    ),
    css=(
        "%SEL% {\n"
        "  background-image:\n"
        "    " + _solid(RULE) + ",\n"
        "    repeating-linear-gradient(90deg, %ACCENT% 0 1px, transparent 1px calc(%SIZE% * 5 / 3)),\n"
        "    repeating-linear-gradient(90deg, " + RULE + " 0 1px, transparent 1px calc(%SIZE% / 3));\n"
        "  background-repeat: no-repeat, repeat-x, repeat-x;\n"
        "  background-size: 100% 1px, 100% 9px, 100% 5px;\n"
        "  background-position: 0 0, 0 0, 0 0;\n"
        "}"
    ),
    uses=("background",),
    targets=("footer",),
)

WAVE_EDGE = Decoration(
    id="wave-edge",
    family="dividers",
    kind="divider",
    name="Wave edge",
    description=(
        "The block-end edge of a filled element becomes a gentle wave, with a fainter echo wave beneath it. "
        "Masks the target, so it clips that element's own shadow and outline; it needs a background fill to "
        "be seen. Wave length follows --deco-size."
    ),
    css=(
        "%SEL% {\n"
        "  mask:\n"
        "    linear-gradient(currentColor, currentColor) 0 0 / 100% calc(100% - 24px) no-repeat,\n"
        "    " + _WAVE + " 0 100% / calc(%SIZE% * 5) 24px repeat-x;\n"
        "}"
    ),
    uses=("mask",),
    targets=("card", "hero", "footer"),
)

PASSE_PARTOUT = Decoration(
    id="passe-partout",
    family="dividers",
    kind="frame",
    name="Passe-partout",
    description=(
        "A matted print: the figure gets a paper mat, a hairline edge, a soft contact shadow, and a fine "
        "keyline around the picture inside it. Sets the target's padding and background colour."
    ),
    css=(
        "%SEL% {\n"
        "  padding: 0.75rem;\n"
        "  background-color: %PAPER%;\n"
        "  border: 1px solid " + RULE + ";\n"
        "  border-radius: 2px;\n"
        "  box-shadow: 0 0.5rem 1.25rem -0.75rem color-mix(in srgb, currentColor 35%, transparent);\n"
        "}\n"
        "%SEL% > :is(img, picture, svg, video, canvas, iframe) { box-shadow: 0 0 0 1px " + RULE + "; }\n"
        "%SEL% > figcaption { padding-block-start: 0.5rem; }"
    ),
    uses=("border", "box-shadow", "background"),
    targets=("figure", "card"),
)

OFFSET_FRAME = Decoration(
    id="offset-frame",
    family="dividers",
    kind="frame",
    name="Offset frame",
    description=(
        "A hairline accent frame offset 0.5rem down and toward the end edge, as if a second card sat behind "
        "the first. Pure box-shadow, mirrored for right-to-left. Needs --deco-paper to match the surface behind "
        "the target when that is not the page canvas."
    ),
    css=(
        "%SEL% { box-shadow: 0.5rem 0.5rem 0 0 %PAPER%, 0.5rem 0.5rem 0 1px color-mix(in srgb, %ACCENT% 70%, "
        "transparent); }\n"
        "%SEL%:dir(rtl) { box-shadow: -0.5rem 0.5rem 0 0 %PAPER%, -0.5rem 0.5rem 0 1px color-mix(in srgb, "
        "%ACCENT% 70%, transparent); }"
    ),
    uses=("box-shadow",),
    targets=("card", "hero"),
)

RIBBON_TAB = Decoration(
    id="ribbon-tab",
    family="dividers",
    kind="ornament",
    name="Ribbon tab",
    description=(
        "A bookmark ribbon hanging from the top edge of a card near its end corner, in the accent colour, "
        "with a swallowtail cut and a darker half for the fold. Sets position: relative on the target, which "
        "must not clip overflow."
    ),
    css=(
        "%SEL% { position: relative; }\n"
        "%SEL%::before {\n"
        '  content: "";\n'
        "  position: absolute;\n"
        "  inset-block-start: -1px;\n"
        "  inset-inline-end: 1.25rem;\n"
        "  inline-size: 1.5rem;\n"
        "  block-size: 2.25rem;\n"
        "  background: " + _FOLD + " 0 0 / 100% 100% no-repeat, %ACCENT%;\n"
        "  clip-path: polygon(0 0, 100% 0, 100% 100%, 50% 78%, 0 100%);\n"
        "  pointer-events: none;\n"
        "}"
    ),
    uses=("::before",),
    targets=("card",),
)

TORN_EDGE = Decoration(
    id="torn-edge",
    family="dividers",
    kind="divider",
    name="Torn paper edge",
    description=(
        "The block-end edge of a filled element looks torn from a sheet, with a paler fibre edge beneath. "
        "Masks the target, so it clips that element's own shadow and outline; it needs a background fill to "
        "be seen. The tear repeats every 20 x --deco-size."
    ),
    css=(
        "%SEL% {\n"
        "  mask:\n"
        "    linear-gradient(currentColor, currentColor) 0 0 / 100% calc(100% - 18px) no-repeat,\n"
        "    " + _TORN + " 0 100% / calc(%SIZE% * 20) 18px repeat-x;\n"
        "}"
    ),
    uses=("mask",),
    targets=("card", "hero", "footer"),
)

TICKET_NOTCH = Decoration(
    id="ticket-notch",
    family="dividers",
    kind="frame",
    name="Ticket notches",
    description=(
        "Two semicircular bites cut out of the start and end edges of a card at mid height, like a ticket or a "
        "coupon. Masks the target, so it clips that element's own shadow and outline; keep at least 1rem of "
        "padding on the card so text stays clear of the bites."
    ),
    css=(
        "%SEL% {\n"
        "  --tk-r: 0.75rem;\n"
        "  mask:\n"
        "    radial-gradient(circle var(--tk-r) at 0 50%, transparent calc(var(--tk-r) - 0.5px), "
        "currentColor var(--tk-r)),\n"
        "    radial-gradient(circle var(--tk-r) at 100% 50%, transparent calc(var(--tk-r) - 0.5px), "
        "currentColor var(--tk-r));\n"
        "  mask-composite: intersect;\n"
        "}"
    ),
    uses=("mask",),
    targets=("card",),
)

STAMP_SEAL = Decoration(
    id="stamp-seal",
    family="dividers",
    kind="ornament",
    name="Stamp seal",
    description=(
        "A scalloped rubber-stamp seal with a dotted ring and a star, tilted a little and hung over the "
        "block-start corner of the target in the accent colour. Sets position: relative on the target; the "
        "target must not clip overflow."
    ),
    css=(
        "%SEL% { position: relative; }\n"
        "%SEL%::after {\n"
        '  content: "";\n'
        "  position: absolute;\n"
        "  inset-block-start: -0.9rem;\n"
        "  inset-inline-end: 0.9rem;\n"
        "  inline-size: 3.75rem;\n"
        "  block-size: 3.75rem;\n"
        "  rotate: -12deg;\n"
        "  pointer-events: none;\n"
        "  background: %ACCENT%;\n"
        "  opacity: 0.88;\n"
        "  mask: " + _SEAL + " center / contain no-repeat;\n"
        "}"
    ),
    uses=("::after",),
    targets=("card", "hero", "figure"),
)

# --- footnote-marks: Footnote reference marks ----------------------------------------------------------
FOOTNOTE_MARKS = Decoration(
    id="footnote-marks",
    family="dividers",
    kind="ornament",
    name="Footnote reference marks",
    description=(
        "A notes list in the manner of a printed page: a short hairline above it like the footnote "
        "separator, and the reference marks of the printer's sequence (dagger, double dagger, section "
        "sign, parallels, pilcrow) in the accent colour in place of bullets. Replaces the list style and "
        "adds a little space above the list."
    ),
    css=(
        "%SEL% {\n"
        "  margin-block-start: 1.5rem;\n"
        "  padding-block-start: 0.875rem;\n"
        "  font-size: 0.9em;\n"
        "  background-image: linear-gradient(" + RULE + ", " + RULE + ");\n"
        "  background-repeat: no-repeat;\n"
        "  background-size: 4rem 1px;\n"
        "  background-position: 0 0;\n"
        "}\n"
        "%SEL%:dir(rtl) { background-position: 100% 0; }\n"
        "%SEL% > li::marker { color: %ACCENT%; font-weight: 600; }\n"
        '%SEL% > li:nth-child(1) { list-style-type: "† "; }\n'
        '%SEL% > li:nth-child(2) { list-style-type: "‡ "; }\n'
        '%SEL% > li:nth-child(3) { list-style-type: "§ "; }\n'
        '%SEL% > li:nth-child(4) { list-style-type: "‖ "; }\n'
        '%SEL% > li:nth-child(5) { list-style-type: "¶ "; }\n'
        '%SEL% > li:nth-child(n + 6) { list-style-type: "* "; }'
    ),
    uses=("background", "::marker"),
    targets=("list",),
)

# --- step-circles: Numbered step circles ---------------------------------------------------------------
STEP_CIRCLES = Decoration(
    id="step-circles",
    family="dividers",
    kind="ornament",
    name="Numbered step circles",
    description=(
        "Turns a list into a sequence of steps: each item gets a numbered circle in the accent colour, "
        "counted by a CSS counter, joined to the next by a fine vertical connector. Replaces the list "
        "style and indents the items."
    ),
    css=(
        "%SEL% {\n"
        "  list-style: none;\n"
        "  padding-inline-start: 0;\n"
        "  counter-reset: deco-step;\n"
        "}\n"
        "%SEL% > li {\n"
        "  position: relative;\n"
        "  counter-increment: deco-step;\n"
        "  padding-inline-start: 2.75rem;\n"
        "  padding-block-end: 1.25rem;\n"
        "}\n"
        "%SEL% > li:last-child { padding-block-end: 0; }\n"
        "%SEL% > li::before {\n"
        '  content: counter(deco-step) / "";\n'
        "  position: absolute;\n"
        "  inset-inline-start: 0;\n"
        "  inset-block-start: calc(0.5lh - 0.9rem);\n"
        "  display: grid;\n"
        "  place-items: center;\n"
        "  inline-size: 1.8rem;\n"
        "  block-size: 1.8rem;\n"
        "  border: 1px solid color-mix(in srgb, %ACCENT% 55%, transparent);\n"
        "  border-radius: 50%;\n"
        "  background: %SOFT%;\n"
        "  color: %ACCENT%;\n"
        "  font-size: 0.8rem;\n"
        "  font-weight: 600;\n"
        "  line-height: 1;\n"
        "  font-variant-numeric: tabular-nums;\n"
        "  pointer-events: none;\n"
        "}\n"
        "%SEL% > li:not(:last-child)::after {\n"
        '  content: "";\n'
        "  position: absolute;\n"
        "  inset-inline-start: calc(0.9rem - 0.5px);\n"
        "  inset-block-start: calc(0.5lh + 1.05rem);\n"
        "  inset-block-end: 0.15rem;\n"
        "  inline-size: 1px;\n"
        "  background: repeating-linear-gradient(180deg, " + RULE + " 0 3px, transparent 3px 6px);\n"
        "  pointer-events: none;\n"
        "}"
    ),
    uses=("::before", "::after"),
    targets=("list",),
)

_TICK_BULLETS = _svg(
    20,
    20,
    "<circle cx='10' cy='10' r='9.5' fill-opacity='.16'/><circle cx='10' cy='10' r='9' fill='none' stroke"
    "='black' stroke-width='1' stroke-opacity='.55'/><path d='M5.8 10.4 8.8 13.3 14.4 7.2' fill='none' st"
    "roke='black' stroke-width='1.9' stroke-linecap='round' stroke-linejoin='round'/>",
)

# --- tick-bullets: Check bullets -----------------------------------------------------------------------
TICK_BULLETS = Decoration(
    id="tick-bullets",
    family="dividers",
    kind="ornament",
    name="Check bullets",
    description=(
        "Replaces list bullets with a small round check mark: a tinted disc, a fine ring and a hand-set "
        "tick, all in the accent colour and drawn as a mask so it follows the palette. Sets list-style: "
        "none on the list and indents its items."
    ),
    css=(
        "%SEL% {\n"
        "  list-style: none;\n"
        "  padding-inline-start: 0;\n"
        "}\n"
        "%SEL% > li {\n"
        "  position: relative;\n"
        "  padding-inline-start: 1.9em;\n"
        "}\n"
        "%SEL% > li::before {\n"
        '  content: "";\n'
        "  position: absolute;\n"
        "  inset-inline-start: 0;\n"
        "  inset-block-start: calc(0.5lh - 0.575em);\n"
        "  inline-size: 1.15em;\n"
        "  block-size: 1.15em;\n"
        "  background: %ACCENT%;\n"
        "  mask: " + _TICK_BULLETS + " center / contain no-repeat;\n"
        "  pointer-events: none;\n"
        "}"
    ),
    uses=("::before",),
    targets=("list",),
)

# --- quote-rail: Quote rail ----------------------------------------------------------------------------
QUOTE_RAIL = Decoration(
    id="quote-rail",
    family="dividers",
    kind="ornament",
    name="Quote rail",
    description=(
        "A vertical rail down the inline-start side of a quote: a short 3px accent segment at the top, "
        "with a fine hairline continuing the full height beneath it, and a small ring where the two "
        "start. Replaces the quote's own side border and indents the text. The ring is filled with "
        "--deco-paper, so set that token to the surface behind the quote when it is not the page colour."
    ),
    css=(
        "%SEL% {\n"
        "  position: relative;\n"
        "  border-inline-start: 0;\n"
        "  padding-inline-start: 1.5rem;\n"
        "}\n"
        "%SEL%::before {\n"
        '  content: "";\n'
        "  position: absolute;\n"
        "  inset-block: 0;\n"
        "  inset-inline-start: 0;\n"
        "  inline-size: 3px;\n"
        "  background:\n"
        "    linear-gradient(%ACCENT%, %ACCENT%) 0 0 / 3px 2.75rem no-repeat,\n"
        "    linear-gradient(" + RULE + ", " + RULE + ") 1px 0 / 1px 100% no-repeat;\n"
        "  pointer-events: none;\n"
        "}\n"
        "%SEL%::after {\n"
        '  content: "";\n'
        "  position: absolute;\n"
        "  inset-block-start: -0.28125rem;\n"
        "  inset-inline-start: -0.1875rem;\n"
        "  box-sizing: border-box;\n"
        "  inline-size: 0.5625rem;\n"
        "  block-size: 0.5625rem;\n"
        "  border: 1.5px solid %ACCENT%;\n"
        "  border-radius: 50%;\n"
        "  background: %PAPER%;\n"
        "  pointer-events: none;\n"
        "}"
    ),
    uses=("::before", "::after", "border"),
    targets=("quote",),
)

# --- folio-number: Folio page number -------------------------------------------------------------------
FOLIO_NUMBER = Decoration(
    id="folio-number",
    family="dividers",
    kind="ornament",
    name="Folio page number",
    description=(
        "A running page number, as at the foot of a printed page: a centred, letter-spaced numeral "
        "between two short hairlines closes each matched section, counted by a CSS counter, so the "
        "sections must be siblings. Takes one in-flow line at the end of the section."
    ),
    css=(
        "%SEL% { counter-increment: deco-folio; }\n"
        "%SEL%::after {\n"
        '  content: "" counter(deco-folio, decimal-leading-zero) / "";\n'
        "  display: block;\n"
        "  margin-block-start: 1.5rem;\n"
        "  padding-inline-start: 0.2em;\n"
        "  text-align: center;\n"
        "  color: color-mix(in srgb, currentColor 55%, transparent);\n"
        "  font-size: 0.75rem;\n"
        "  letter-spacing: 0.2em;\n"
        "  font-variant-numeric: tabular-nums;\n"
        "  background-image: linear-gradient(currentColor, currentColor), "
        "linear-gradient(currentColor, currentColor);\n"
        "  background-repeat: no-repeat;\n"
        "  background-size: 2.2em 1px, 2.2em 1px;\n"
        "  background-position: calc(50% - 2.65em) 50%, calc(50% + 2.65em) 50%;\n"
        "  pointer-events: none;\n"
        "}"
    ),
    uses=("::after",),
    targets=("section",),
)

# --- section-sign: Section sign ------------------------------------------------------------------------
SECTION_SIGN = Decoration(
    id="section-sign",
    family="dividers",
    kind="ornament",
    name="Section sign",
    description=(
        "A section sign in the accent colour before each matched heading, followed by the running clause "
        "number counted by a CSS counter, like the clauses of a statute. An in-flow inline mark, so "
        "wrapped headings keep working."
    ),
    css=(
        "%SEL% { counter-increment: deco-clause; }\n"
        "%SEL%::before {\n"
        '  content: "" "§ " counter(deco-clause) / "";\n'
        "  margin-inline-end: 0.45em;\n"
        "  color: %ACCENT%;\n"
        '  font-family: Georgia, "Times New Roman", serif;\n'
        "  direction: ltr;\n"
        "  unicode-bidi: isolate;\n"
        "  font-size: 0.9em;\n"
        "  font-weight: 400;\n"
        "  font-variant-numeric: lining-nums tabular-nums;\n"
        "  opacity: 0.85;\n"
        "  pointer-events: none;\n"
        "}\n"
        "%SEL%:dir(rtl)::before {\n"
        "  margin-inline-end: 0;\n"
        "  margin-inline-start: 0.45em;\n"
        "}"
    ),
    uses=("::before",),
    targets=("heading",),
)

# --- paper-crease: Paper crease ------------------------------------------------------------------------
PAPER_CREASE = Decoration(
    id="paper-crease",
    family="dividers",
    kind="divider",
    name="Paper crease",
    description=(
        "A folded-paper crease along the block-end edge of the target: a sharp hairline fold with a soft "
        "shadow gathering on the folded side above it and a faint lifted band below it. Drawn with "
        "background layers only, so it adds no markup and leaves the target's background colour alone."
    ),
    css=(
        "%SEL% {\n"
        "  background-image:\n"
        "    linear-gradient(" + STRONG + ", " + STRONG + "),\n"
        "    linear-gradient(180deg, transparent, color-mix(in srgb, currentColor 7%, transparent)),\n"
        "    linear-gradient(180deg, color-mix(in srgb, currentColor 5%, transparent), transparent);\n"
        "  background-repeat: no-repeat;\n"
        "  background-size: 100% 1px, 100% 1.75rem, 100% 0.5rem;\n"
        "  background-position: 0 calc(100% - 0.5rem), 0 calc(100% - 0.5rem), 0 100%;\n"
        "}"
    ),
    uses=("background",),
    targets=("section", "hero", "card", "footer"),
)

# --- notched-bar: Notched bar --------------------------------------------------------------------------
NOTCHED_BAR = Decoration(
    id="notched-bar",
    family="dividers",
    kind="divider",
    name="Notched bar",
    description=(
        "A slim accent bar centred on the block-end edge, faded out to nothing at both ends and cut with "
        "a small V notch in the middle, like a tab marker on a bookmark ribbon. Hangs on the edge, so it "
        "sets position: relative on the target; the target must not clip overflow."
    ),
    css=(
        "%SEL% { position: relative; }\n"
        "%SEL%::after {\n"
        '  content: "";\n'
        "  position: absolute;\n"
        "  inset-inline: 0;\n"
        "  inset-block-end: -4px;\n"
        "  inline-size: min(100%, 38rem);\n"
        "  block-size: 8px;\n"
        "  margin-inline: auto;\n"
        "  z-index: 1;\n"
        "  pointer-events: none;\n"
        "  background: linear-gradient(90deg, transparent, %ACCENT% 22%, %ACCENT% 78%, transparent);\n"
        "  clip-path: polygon(0 0, calc(50% - 10px) 0, 50% 6px, calc(50% + 10px) 0, 100% 0, 100% "
        "100%, 0 100%);\n"
        "}"
    ),
    uses=("::after",),
    targets=("section", "hero", "footer", "card"),
)

_DASH = "color-mix(in srgb, %ACCENT% 80%, transparent)"

_DOT_SOFT = "color-mix(in srgb, %ACCENT% 55%, transparent)"

# --- morse-dashes: Morse rhythm ------------------------------------------------------------------------
MORSE_DASHES = Decoration(
    id="morse-dashes",
    family="dividers",
    kind="divider",
    name="Morse rhythm",
    description=(
        "A row of short and long marks like Morse code (three dots, three dashes, three dots), the "
        "dashes in the accent colour and the dots in a lighter tint of it, laid along the block-end edge "
        "of the target in whole groups spaced to fit its width. The tile is symmetrical, so the rhythm "
        "reads the same left to right and right to left. Drawn with background layers only."
    ),
    css=(
        "%SEL% {\n"
        "  background-image:\n"
        "    linear-gradient(90deg, transparent 33px, "
        + _DASH
        + " 33px 42px, transparent 42px 45px, "
        + _DASH
        + " 45px 54px, transparent 54px 57px, "
        + _DASH
        + " 57px 66px, transparent 66px),\n"
        "    linear-gradient(90deg, transparent 9px, "
        + _DOT_SOFT
        + " 9px 12px, transparent 12px 15px, "
        + _DOT_SOFT
        + " 15px 18px, transparent 18px 21px, "
        + _DOT_SOFT
        + " 21px 24px, transparent 24px 75px, "
        + _DOT_SOFT
        + " 75px 78px, transparent 78px 81px, "
        + _DOT_SOFT
        + " 81px 84px, transparent 84px 87px, "
        + _DOT_SOFT
        + " 87px 90px, transparent 90px);\n"
        "  background-repeat: space no-repeat;\n"
        "  background-size: 99px 3px;\n"
        "  background-position: 0 calc(100% - 6px);\n"
        "}"
    ),
    uses=("background",),
    targets=("section", "footer", "hero", "nav"),
)

_CROSS_STITCH_RULE = _svg(
    28,
    10,
    "<g fill='none' stroke='black' stroke-width='1.5' stroke-linecap='round'><path d='M3.4 2 10.6 8M10.6 "
    "2 3.4 8'/><path stroke-opacity='.55' d='M17.4 2 24.6 8M24.6 2 17.4 8'/></g>",
)

# --- cross-stitch-rule: Cross-stitch rule --------------------------------------------------------------
CROSS_STITCH_RULE = Decoration(
    id="cross-stitch-rule",
    family="dividers",
    kind="divider",
    name="Cross-stitch rule",
    description=(
        "A row of small cross-stitches in the accent colour, every other one lighter, on the block-end "
        "edge of the target and fading out toward both ends, like a sampler's border. Hangs on the edge, "
        "so it sets position: relative on the target; the target must not clip overflow."
    ),
    css=(
        "%SEL% { position: relative; }\n"
        "%SEL%::after {\n"
        '  content: "";\n'
        "  position: absolute;\n"
        "  inset-inline: 0;\n"
        "  inset-block-end: -5px;\n"
        "  inline-size: min(100%, 32rem);\n"
        "  block-size: 10px;\n"
        "  margin-inline: auto;\n"
        "  z-index: 1;\n"
        "  pointer-events: none;\n"
        "  background: %ACCENT%;\n"
        "  mask:\n"
        "    " + _CROSS_STITCH_RULE + " 0 50% / 28px 10px round no-repeat,\n"
        "    linear-gradient(90deg, transparent, currentColor 16%, currentColor 84%, transparent) 0 "
        "0 / 100% 100% no-repeat;\n"
        "  mask-composite: intersect;\n"
        "}"
    ),
    uses=("::after",),
    targets=("section", "hero", "footer"),
)

# --- stitched-seam: Stitched seam ----------------------------------------------------------------------
STITCHED_SEAM = Decoration(
    id="stitched-seam",
    family="dividers",
    kind="frame",
    name="Stitched seam",
    description=(
        "A running-stitch seam inset 0.5rem from the edge of the target, like the stitching on a leather "
        "patch: a fine dashed accent line with small rounded corners, set concentric with a default "
        "card's corners. Sets position: relative and isolation: isolate on the target; give it at least "
        "1.25rem of padding (a figure too, so the picture sits inside the seam)."
    ),
    css=(
        "%SEL% {\n"
        "  position: relative;\n"
        "  isolation: isolate;\n"
        "}\n"
        "%SEL%::before {\n"
        '  content: "";\n'
        "  position: absolute;\n"
        "  inset: 0.5rem;\n"
        "  z-index: -1;\n"
        "  border: 2px dashed color-mix(in srgb, %ACCENT% 60%, transparent);\n"
        "  border-radius: 0.25rem;\n"
        "  pointer-events: none;\n"
        "}"
    ),
    uses=("::before",),
    targets=("card", "hero", "figure"),
)

# --- plate-label: Gallery plate label ------------------------------------------------------------------
PLATE_LABEL = Decoration(
    id="plate-label",
    family="dividers",
    kind="frame",
    name="Gallery plate label",
    description=(
        "A figure framed like a plate in a catalogue: a hairline frame set 0.5rem outside the figure, "
        "and a small numbered tab (a numero sign and the running number, counted by a CSS counter) set "
        "in the figure's block-start corner, inside it, so a figure that clips its overflow keeps the "
        "tab. Sets position: relative on the figure; the frame needs 1rem of free space around the "
        "figure. Set --deco-paper to the surface behind the figure when that is tinted, so the tab "
        "matches it."
    ),
    css=(
        "%SEL% {\n"
        "  position: relative;\n"
        "  counter-increment: deco-plate;\n"
        "  outline: 1px solid " + RULE + ";\n"
        "  outline-offset: 0.5rem;\n"
        "}\n"
        "%SEL%::before {\n"
        '  content: "" "№ " counter(deco-plate, decimal-leading-zero) / "";\n'
        "  position: absolute;\n"
        "  inset-block-start: 0;\n"
        "  inset-inline-start: 0;\n"
        "  z-index: 1;\n"
        "  padding: 0.25em 0.75em;\n"
        "  border-end-end-radius: 0.25rem;\n"
        "  background: %PAPER%;\n"
        "  color: %ACCENT%;\n"
        "  font-size: 0.72rem;\n"
        "  font-weight: 600;\n"
        "  line-height: 1.4;\n"
        "  letter-spacing: 0.14em;\n"
        "  font-variant-numeric: tabular-nums;\n"
        "  pointer-events: none;\n"
        "}"
    ),
    uses=("outline", "::before"),
    targets=("figure", "card"),
)

# --- dimension-lines: a width line along the block-end edge and a height line along the inline-end edge
_DIM_W0 = _svg(8, 8, "<path d='M1 4 8 .8V7.2Z'/><rect width='1' height='8'/>")
_DIM_W1 = _svg(8, 8, "<path d='M7 4 0 .8V7.2Z'/><rect x='7' width='1' height='8'/>")
_DIM_H0 = _svg(8, 8, "<path d='M4 1 .8 8H7.2Z'/><rect width='8' height='1'/>")
_DIM_H1 = _svg(8, 8, "<path d='M4 7 .8 0H7.2Z'/><rect y='7' width='8' height='1'/>")
_DIM_MARK = _svg(6, 6, "<path d='M3 0 6 3 3 6 0 3Z'/>")

DIMENSION_LINES = Decoration(
    id="dimension-lines",
    family="dividers",
    kind="frame",
    name="Dimension lines",
    description=(
        "Blueprint dimensioning drawn inside the target: a width line with arrowheads and end ticks along the "
        "block-end edge and a height line along the inline-end edge, each broken in the middle by a small "
        "diamond where the figure would go, in the accent colour. They stop short of the shared corner. Sets "
        "position: relative and isolation: isolate on the target and 1.75rem of padding on its block-end and "
        "inline-end sides."
    ),
    css=(
        "%SEL% {\n"
        "  position: relative;\n"
        "  isolation: isolate;\n"
        "  padding-block-end: 1.75rem;\n"
        "  padding-inline-end: 1.75rem;\n"
        "}\n"
        "%SEL%::before,\n"
        "%SEL%::after {\n"
        '  content: "";\n'
        "  position: absolute;\n"
        "  z-index: -1;\n"
        "  pointer-events: none;\n"
        "  background: color-mix(in srgb, %ACCENT% 75%, transparent);\n"
        "}\n"
        "%SEL%::before {\n"
        "  inset-inline: 0.5rem 1.75rem;\n"
        "  inset-block-end: 0.5rem;\n"
        "  block-size: 8px;\n"
        "  mask:\n"
        "    " + _DIM_W0 + " 0 0 / 8px 8px no-repeat,\n"
        "    " + _DIM_W1 + " 100% 0 / 8px 8px no-repeat,\n"
        "    " + _DIM_MARK + " 50% 50% / 6px 6px no-repeat,\n"
        "    linear-gradient(currentColor, currentColor) 8px 50% / calc(50% - 24px) 1px no-repeat,\n"
        "    linear-gradient(currentColor, currentColor) calc(100% - 8px) 50% / calc(50% - 24px) 1px no-repeat;\n"
        "}\n"
        "%SEL%::after {\n"
        "  inset-block: 0.5rem 1.75rem;\n"
        "  inset-inline-end: 0.5rem;\n"
        "  inline-size: 8px;\n"
        "  mask:\n"
        "    " + _DIM_H0 + " 0 0 / 8px 8px no-repeat,\n"
        "    " + _DIM_H1 + " 0 100% / 8px 8px no-repeat,\n"
        "    " + _DIM_MARK + " 50% 50% / 6px 6px no-repeat,\n"
        "    linear-gradient(currentColor, currentColor) 50% 8px / 1px calc(50% - 24px) no-repeat,\n"
        "    linear-gradient(currentColor, currentColor) 50% calc(100% - 8px) / 1px calc(50% - 24px) no-repeat;\n"
        "}"
    ),
    uses=("::before", "::after"),
    targets=("card", "figure", "hero", "section"),
)

_ASTERISM = _svg(
    32,
    28,
    "<g fill='none' stroke='black' stroke-width='1.7' stroke-linecap='round'><g transform='translate(16 7"
    ")'><path d='M0 -5.2V5.2M-4.5 -2.6 4.5 2.6M-4.5 2.6 4.5 -2.6'/></g><g transform='translate(7.5 20.5)'"
    "><path d='M0 -4.4V4.4M-3.8 -2.2 3.8 2.2M-3.8 2.2 3.8 -2.2'/></g><g transform='translate(24.5 20.5)'>"
    "<path d='M0 -4.4V4.4M-3.8 -2.2 3.8 2.2M-3.8 2.2 3.8 -2.2'/></g></g>",
)

# --- asterism: Asterism --------------------------------------------------------------------------------
ASTERISM = Decoration(
    id="asterism",
    family="dividers",
    kind="ornament",
    name="Asterism",
    description=(
        "A section break from the printer's drawer: three small asterisks in a triangle, one above two, "
        "centred on the block-end edge of the target in the accent colour. Hangs on the edge, so it sets "
        "position: relative on the target; the target must not clip overflow."
    ),
    css=(
        "%SEL% { position: relative; }\n"
        "%SEL%::after {\n"
        '  content: "";\n'
        "  position: absolute;\n"
        "  inset-inline: 0;\n"
        "  inset-block-end: -17px;\n"
        "  inline-size: 2.5rem;\n"
        "  block-size: 35px;\n"
        "  margin-inline: auto;\n"
        "  z-index: 1;\n"
        "  pointer-events: none;\n"
        "  background: %ACCENT%;\n"
        "  mask: " + _ASTERISM + " center / contain no-repeat;\n"
        "}"
    ),
    uses=("::after",),
    targets=("section", "hero", "footer", "card"),
)

_PEARL_STRING = _svg(
    16,
    10,
    "<defs><radialGradient id='h'><stop offset='0' stop-color='white' stop-opacity='.9'/><stop offset='1'"
    " stop-color='white' stop-opacity='0'/></radialGradient></defs><circle cx='6.6' cy='3.6' r='2.1' fill"
    "='url(#h)'/>",
)

_PEARL_STRING_2 = _svg(
    16,
    10,
    "<defs><radialGradient id='h'><stop offset='0' stop-color='white' stop-opacity='.9'/><stop offset='1'"
    " stop-color='white' stop-opacity='0'/></radialGradient></defs><circle cx='9.4' cy='3.6' r='2.1' fill"
    "='url(#h)'/>",
)

# --- pearl-string: String of pearls --------------------------------------------------------------------
PEARL_STRING = Decoration(
    id="pearl-string",
    family="dividers",
    kind="divider",
    name="String of pearls",
    description=(
        "A fine thread strung with small round pearls, each lit by a soft white highlight, along the "
        "block-end edge of the target; the pearls are spaced to fit the width exactly and the highlight "
        "turns around for right-to-left. The pearl bodies are tints of the accent over the paper colour "
        "and the highlight is a neutral shade, so they stay bright on a dark page. Drawn with background "
        "layers only."
    ),
    css=(
        "%SEL% {\n"
        "  background-image:\n"
        "    " + _PEARL_STRING + ",\n"
        "    radial-gradient(circle at 8px 5px, color-mix(in srgb, %ACCENT% 58%, %PAPER%) 0 2.6px, "
        "color-mix(in srgb, %ACCENT% 88%, %PAPER%) 4px, transparent 4.5px),\n"
        "    linear-gradient(" + RULE + ", " + RULE + ");\n"
        "  background-repeat: space no-repeat, space no-repeat, no-repeat;\n"
        "  background-size: 16px 10px, 16px 10px, 100% 1px;\n"
        "  background-position: 0 100%, 0 100%, 0 calc(100% - 4px);\n"
        "}\n"
        "%SEL%:dir(rtl) {\n"
        "  background-image:\n"
        "    " + _PEARL_STRING_2 + ",\n"
        "    radial-gradient(circle at 8px 5px, color-mix(in srgb, %ACCENT% 58%, %PAPER%) 0 2.6px, "
        "color-mix(in srgb, %ACCENT% 88%, %PAPER%) 4px, transparent 4.5px),\n"
        "    linear-gradient(" + RULE + ", " + RULE + ");\n"
        "}"
    ),
    uses=("background",),
    targets=("section", "footer", "hero"),
)

_CHAIN_LINKS = _svg(
    26,
    12,
    "<defs><mask id='r' maskUnits='userSpaceOnUse' x='0' y='0' width='26' height='12'><rect width='26' he"
    "ight='12' fill='white'/><rect x='13' y='6' width='3' height='2' fill='black'/></mask><mask id='p' ma"
    "skUnits='userSpaceOnUse' x='0' y='0' width='26' height='12'><rect width='26' height='12' fill='white"
    "'/><path d='M10.4 1.4A4.6 4.6 0 0 1 15 6' fill='none' stroke='black' stroke-width='2.6'/></mask></de"
    "fs><rect x='1' y='1.4' width='14' height='9.2' rx='4.6' fill='none' stroke='black' stroke-width='1.6"
    "' mask='url(#r)'/><rect x='13.4' y='4' width='12.6' height='4' rx='2' fill='black' fill-opacity='.62"
    "' mask='url(#p)'/>",
)

# --- chain-links: Chain links --------------------------------------------------------------------------
CHAIN_LINKS = Decoration(
    id="chain-links",
    family="dividers",
    kind="divider",
    name="Chain links",
    description=(
        "A chain of interlocking links in the accent colour, alternating an open link seen flat with a "
        "link seen edge-on, along the block-end edge of the target and fading out toward both ends. Each "
        "joint weaves: the flat link passes over at one side and under at the other. Hangs on the edge, "
        "so it sets position: relative on the target; the target must not clip overflow."
    ),
    css=(
        "%SEL% { position: relative; }\n"
        "%SEL%::after {\n"
        '  content: "";\n'
        "  position: absolute;\n"
        "  inset-inline: 0;\n"
        "  inset-block-end: -6px;\n"
        "  inline-size: min(100%, 34rem);\n"
        "  block-size: 12px;\n"
        "  margin-inline: auto;\n"
        "  z-index: 1;\n"
        "  pointer-events: none;\n"
        "  background: %ACCENT%;\n"
        "  mask:\n"
        "    " + _CHAIN_LINKS + " 0 50% / auto 12px round no-repeat,\n"
        "    linear-gradient(90deg, transparent, currentColor 14%, currentColor 86%, transparent) 0 "
        "0 / 100% 100% no-repeat;\n"
        "  mask-composite: intersect;\n"
        "}"
    ),
    uses=("::after",),
    targets=("section", "hero", "footer"),
)

# --- braided-cord: two plies twisting, the lighter one passing under and over the darker -------
_CORD = _svg(
    24,
    14,
    "<g fill='none' stroke='black' stroke-width='3.2'>"
    "<path stroke-opacity='.55' d='M0 7L1.5 5.5L3 4.2L4.5 3.3L6 3L7.5 3.3L8.6 3.9'/>"
    "<path stroke-opacity='.55' d='M15.4 10.1L16.9 10.8L18.4 11L19.9 10.5L21.4 9.5L22.9 8.1L24 7'/>"
    "<path d='M3.4 10.1L4.9 10.8L6.4 11L7.9 10.5L9.4 9.5L10.9 8.1L12.4 6.6L13.9 5.1L15.4 3.9L16.9 3.2"
    "L18.4 3L19.9 3.5L20.6 3.9'/></g>",
)

BRAIDED_CORD = Decoration(
    id="braided-cord",
    family="dividers",
    kind="divider",
    name="Braided cord",
    description=(
        "A twisted two-ply cord, one ply darker and one lighter, laid across the block-end edge of the target "
        "and fading out toward both ends, like piping on a cushion. Hangs on the edge, so it sets position: "
        "relative on the target; the target must not clip overflow."
    ),
    css=(
        "%SEL% { position: relative; }\n"
        "%SEL%::after {\n"
        '  content: "";\n'
        "  position: absolute;\n"
        "  inset-inline: 0;\n"
        "  inset-block-end: -6px;\n"
        "  inline-size: min(100%, 36rem);\n"
        "  block-size: 12px;\n"
        "  margin-inline: auto;\n"
        "  z-index: 1;\n"
        "  pointer-events: none;\n"
        "  background: color-mix(in srgb, %ACCENT% 70%, currentColor);\n"
        "  mask:\n"
        "    " + _CORD + " 0 50% / auto 12px round no-repeat,\n"
        "    linear-gradient(90deg, transparent, currentColor 14%, currentColor 86%, transparent) 0 0 / 100% 100% "
        "no-repeat;\n"
        "  mask-composite: intersect;\n"
        "}"
    ),
    uses=("::after",),
    targets=("section", "hero", "card", "footer"),
)

# --- greek-key: square-spiral hooks hung on a baseline, a 6px channel throughout ----------------
_KEY = _svg(
    21,
    20,
    "<path fill='none' stroke='black' stroke-width='2' stroke-linejoin='miter'"
    " d='M0 19H21M1 19V1H16V13H7V7H10'/>",
)

GREEK_KEY = Decoration(
    id="greek-key",
    family="dividers",
    kind="divider",
    name="Greek key",
    description=(
        "A classic meander band: a row of square-spiral hooks on a baseline, in the accent colour, hung across "
        "the block-end edge of the target. The hooks are whole motifs from end to end. Hangs on the edge, so "
        "it sets position: relative on the target; the target must not clip overflow."
    ),
    css=(
        "%SEL% { position: relative; }\n"
        "%SEL%::after {\n"
        '  content: "";\n'
        "  position: absolute;\n"
        "  inset-inline: 0;\n"
        "  inset-block-end: -8px;\n"
        "  inline-size: min(100%, 30rem);\n"
        "  block-size: 16px;\n"
        "  margin-inline: auto;\n"
        "  z-index: 1;\n"
        "  pointer-events: none;\n"
        "  background: color-mix(in srgb, %ACCENT% 70%, currentColor);\n"
        "  mask: " + _KEY + " 0 50% / auto 16px round no-repeat;\n"
        "}"
    ),
    uses=("::after",),
    targets=("section", "hero", "card", "footer"),
)

# --- shared by the two corner frames: the art drawn once, mirrored into the other three corners ----
def _corners(size, body):
    """Return four no-repeat mask layers: the corner art, and its mirror image in the other three corners."""
    flips = (
        ("0 0", "1 0 0 1 0 0"),
        ("100% 0", "-1 0 0 1 %d 0" % size),
        ("0 100%", "1 0 0 -1 0 %d" % size),
        ("100% 100%", "-1 0 0 -1 %d %d" % (size, size)),
    )
    layers = []
    for position, matrix in flips:
        art = _svg(size, size, "<g transform='matrix(%s)'>%s</g>" % (matrix, body))
        layers.append("%s %s / %dpx %dpx no-repeat" % (art, position, size, size))
    return ",\n    ".join(layers)


def _frame_lines(arm, outer_alpha="currentColor", inner_alpha="color-mix(in srgb, currentColor 50%, transparent)"):
    """Return mask layers for the straight sides of a two-line frame whose corner art is `arm` px long.

    The outer line sits 2px and the inner line 6px from the edge; each side stops where the corner art starts.
    """
    span = "calc(100%% - %dpx)" % (2 * arm)
    layers = []
    for colour, inset in ((outer_alpha, 2), (inner_alpha, 6)):
        fill = "linear-gradient(%s, %s)" % (colour, colour)
        layers += [
            "%s %dpx %dpx / %s 1px no-repeat" % (fill, arm, inset, span),
            "%s %dpx calc(100%% - %dpx) / %s 1px no-repeat" % (fill, arm, inset, span),
            "%s %dpx %dpx / 1px %s no-repeat" % (fill, inset, arm, span),
            "%s calc(100%% - %dpx) %dpx / 1px %s no-repeat" % (fill, inset, arm, span),
        ]
    return ",\n    ".join(layers)


# --- deco-stepped-corners: a double keyline whose corners step in four treads, with a square jewel ---
_DECO_CORNER = (
    "<g fill='none' stroke='black'>"
    "<path d='M40 2.5H18.5V6.5H14.5V10.5H10.5V14.5H6.5V18.5H2.5V40'/>"
    "<path stroke-opacity='.5' d='M40 6.5H22.5V10.5H18.5V14.5H14.5V18.5H10.5V22.5H6.5V40'/>"
    "<rect x='2' y='2' width='4' height='4' fill='black' stroke='none'/>"
    "</g>"
)

DECO_STEPPED_CORNERS = Decoration(
    id="deco-stepped-corners",
    family="dividers",
    kind="frame",
    name="Art-deco stepped corners",
    description=(
        "A double keyline inset 0.5rem from the edge whose four corners step inward in four stair-treads, with "
        "a small square jewel in each corner, the outer line in the accent and the inner one fainter. The art "
        "is mirrored into all four corners, so it reads the same left to right and right to left. Sets "
        "position: relative, isolation: isolate and the padding (1.75rem) of the target."
    ),
    css=(
        "%SEL% {\n"
        "  position: relative;\n"
        "  isolation: isolate;\n"
        "  padding: 1.75rem;\n"
        "}\n"
        "%SEL%::before {\n"
        '  content: "";\n'
        "  position: absolute;\n"
        "  inset: 0.5rem;\n"
        "  z-index: -1;\n"
        "  pointer-events: none;\n"
        "  background: %ACCENT%;\n"
        "  mask:\n"
        "    " + _corners(40, _DECO_CORNER) + ",\n"
        "    " + _frame_lines(40) + ";\n"
        "}"
    ),
    uses=("::before",),
    targets=("card", "hero", "section"),
)

# --- filigree-corners: a double keyline with rounded elbows, a pearl in a bezel and two scrolls ------
_FILI_CORNER = (
    "<g fill='none' stroke='black' stroke-linecap='round' stroke-linejoin='round'><path d='M48 2.5H17A14."
    "5 14.5 0 0 0 2.5 17V48'/><path stroke-opacity='.5' d='M48 6.5H17A10.5 10.5 0 0 0 6.5 17V48'/><g stro"
    "ke-width='1.1'><path id='t' d='M19.8 17C23 14.4 28.5 17 33 17L34.4 17.3L35.6 18.1L36.4 19.1L36.9 20."
    "3L37 21.6L36.7 22.8L36.1 23.8L35.2 24.6L34.1 25L33 25.1L32 24.8L31.1 24.2L30.5 23.4L30.1 22.5L30.1 2"
    "1.6L30.3 20.7L30.8 20L31.5 19.5L32.2 19.3L33 19.2L33.7 19.5L34.2 19.9L34.6 20.4L34.8 21L34.8 21.6L34"
    ".6 22.1L34.3 22.5L33.9 22.8L33.4 22.9L33 22.8L32.7 22.7L32.4 22.4'/><use href='#t' transform='matrix"
    "(0 1 1 0 0 0)'/></g><circle cx='17' cy='17' r='2.4' fill='black' stroke='none'/><circle cx='17' cy='"
    "17' r='4.6' stroke-width='.8' stroke-opacity='.5'/></g>"
)

FILIGREE_CORNERS = Decoration(
    id="filigree-corners",
    family="dividers",
    kind="frame",
    name="Filigree corners",
    description=(
        "A Victorian double keyline with rounded elbows inset 0.5rem from the edge, and in each corner a pearl "
        "in a bezel with two curling tendrils that follow the edges inward. The outer line takes the accent and "
        "the inner one is fainter. The art is mirrored into all four corners, so it reads the same left to "
        "right and right to left. Sets position: relative and isolation: isolate on the target and its "
        "padding to 2.25rem so text stays clear of the corners."
    ),
    css=(
        "%SEL% {\n"
        "  position: relative;\n"
        "  isolation: isolate;\n"
        "  padding: 2.25rem;\n"
        "}\n"
        "%SEL%::before {\n"
        '  content: "";\n'
        "  position: absolute;\n"
        "  inset: 0.5rem;\n"
        "  z-index: -1;\n"
        "  pointer-events: none;\n"
        "  background: %ACCENT%;\n"
        "  mask:\n"
        "    " + _corners(48, _FILI_CORNER) + ",\n"
        "    " + _frame_lines(48) + ";\n"
        "}"
    ),
    uses=("::before",),
    targets=("card", "hero", "section"),
)

_FILM_STRIP = _svg(
    20,
    20,
    "<path fill-rule='evenodd' d='M0 0H20V20H0ZM5.5 6.5H14.5A1.5 1.5 0 0 1 16 8V12A1.5 1.5 0 0 1 14.5 13."
    "5H5.5A1.5 1.5 0 0 1 4 12V8A1.5 1.5 0 0 1 5.5 6.5Z'/>",
)

# --- film-strip: Film strip ----------------------------------------------------------------------------
FILM_STRIP = Decoration(
    id="film-strip",
    family="dividers",
    kind="frame",
    name="Film strip",
    description=(
        "A figure on a strip of cine film: a dark band with rounded sprocket holes runs along the "
        "block-start and block-end edges of the figure, and the figure gets 1.75rem of padding above and "
        "below to make room. The band is the text colour at high strength, so it reads as dark in a "
        "light theme and light in a dark theme. Sets position: relative on the figure."
    ),
    css=(
        "%SEL% {\n"
        "  position: relative;\n"
        "  padding-block: 1.75rem;\n"
        "}\n"
        "%SEL%::before,\n"
        "%SEL%::after {\n"
        '  content: "";\n'
        "  position: absolute;\n"
        "  inset-inline: 0;\n"
        "  block-size: 1.25rem;\n"
        "  background: color-mix(in srgb, currentColor 88%, transparent);\n"
        "  mask: " + _FILM_STRIP + " 0 0 / 1.25rem 1.25rem round no-repeat;\n"
        "  pointer-events: none;\n"
        "}\n"
        "%SEL%::before { inset-block-start: 0; }\n"
        "%SEL%::after { inset-block-end: 0; }"
    ),
    uses=("::before", "::after"),
    targets=("figure", "card", "hero"),
)

# --- airmail-border: Airmail border --------------------------------------------------------------------
AIRMAIL_BORDER = Decoration(
    id="airmail-border",
    family="dividers",
    kind="frame",
    name="Airmail border",
    description=(
        "The slanted striped border of an airmail envelope, drawn in the accent colour and a second "
        "colour (--deco-accent-2, or the text colour when it is not set), with the paper colour between "
        "the stripes. Sets the target's border to 8px, square corners, and uses border-image; the "
        "stripes lean the other way for right-to-left."
    ),
    css=(
        "%SEL% {\n"
        "  --am-angle: 135deg;\n"
        "  border: 8px solid transparent;\n"
        "  border-radius: 0;\n"
        "  border-image: repeating-linear-gradient(var(--am-angle), %ACCENT% 0 10px, %PAPER% 10px "
        "16px, var(--deco-accent-2, color-mix(in srgb, currentColor 70%, transparent)) 16px 24px, "
        "%PAPER% 24px 30px) 8;\n"
        "}\n"
        "%SEL%:dir(rtl) { --am-angle: 225deg; }"
    ),
    uses=("border",),
    targets=("card", "hero", "figure"),
)

_CUT_LINE = _svg(
    26,
    14,
    "<g fill='none' stroke='black' stroke-width='1.4' stroke-linecap='round'><circle cx='4.4' cy='3.6' r="
    "'2.6'/><circle cx='4.4' cy='10.4' r='2.6'/><path d='M6.6 5 24.5 10.6M6.6 9 24.5 3.4'/></g>",
)

# --- cut-line: Coupon cut line -------------------------------------------------------------------------
CUT_LINE = Decoration(
    id="cut-line",
    family="dividers",
    kind="divider",
    name="Coupon cut line",
    description=(
        "A dashed cut line with a pair of scissors at its start, as on a tear-off coupon, laid along the "
        "block-end edge of the target. The scissors turn around for right-to-left. Hangs on the edge, so "
        "it sets position: relative on the target; the target must not clip overflow."
    ),
    css=(
        "%SEL% { position: relative; }\n"
        "%SEL%::after {\n"
        '  content: "";\n'
        "  position: absolute;\n"
        "  inset-inline: 0;\n"
        "  inset-block-end: -7px;\n"
        "  block-size: 14px;\n"
        "  z-index: 1;\n"
        "  pointer-events: none;\n"
        "  background: color-mix(in srgb, currentColor 55%, transparent);\n"
        "  mask:\n"
        "    " + _CUT_LINE + " 0 50% / 26px 14px no-repeat,\n"
        "    repeating-linear-gradient(90deg, currentColor 0 6px, transparent 6px 11px) 32px 50% / "
        "calc(100% - 38px) 1.5px no-repeat;\n"
        "}\n"
        "%SEL%:dir(rtl)::after { scale: -1 1; }"
    ),
    uses=("::after",),
    targets=("section", "footer", "card"),
)

# --- pinked-edge: Pinked edge --------------------------------------------------------------------------
PINKED_EDGE = Decoration(
    id="pinked-edge",
    family="dividers",
    kind="divider",
    name="Pinked edge",
    description=(
        "The block-end edge of a filled element is cut in a fine zigzag, like fabric trimmed with "
        "pinking shears, with a row of running stitches just above the cut. Masks the target, so it "
        "clips that element's own shadow and outline; it needs a background fill to be seen. The teeth "
        "are spaced to fit the width exactly."
    ),
    css=(
        "%SEL% {\n"
        "  background-image: repeating-linear-gradient(90deg, " + STRONG + " 0 5px, transparent 5px 9px);\n"
        "  background-repeat: no-repeat;\n"
        "  background-size: 100% 1px;\n"
        "  background-position: 0 calc(100% - 14px);\n"
        "  mask:\n"
        "    linear-gradient(currentColor, currentColor) 0 0 / 100% calc(100% - 7px) no-repeat,\n"
        "    conic-gradient(from -45deg at 50% 100%, currentColor 0 90deg, transparent 90deg) 0 100% "
        "/ 14px 7px round no-repeat;\n"
        "}"
    ),
    uses=("mask", "background"),
    targets=("card", "hero", "footer"),
)

STAMP_PERFORATION = Decoration(
    id="stamp-perforation",
    family="dividers",
    kind="frame",
    name="Stamp perforation",
    description=(
        "A postage-stamp edge: evenly spaced semicircular bites run around all four sides, spaced to fit the "
        "edge exactly, with an intact corner at each end and a hairline keyline inside. Masks the target, so it "
        "clips that element's own shadow and outline; the keyline is an outline drawn inside the bites, so "
        "keep the target's own outline off. It needs a background fill or a picture to be seen; keep at least "
        "1rem of padding."
    ),
    css=(
        "%SEL% {\n"
        "  --sp-r: 4px;\n"
        "  --sp-p: 14px;\n"
        "  outline: 1px solid " + RULE + ";\n"
        "  outline-offset: -0.625rem;\n"
        "  mask:\n"
        "    radial-gradient(circle at 50% 0, transparent var(--sp-r), currentColor calc(var(--sp-r) + 0.5px)) "
        "0 0 / var(--sp-p) 100% round no-repeat,\n"
        "    radial-gradient(circle at 50% 100%, transparent var(--sp-r), currentColor calc(var(--sp-r) + 0.5px)) "
        "0 0 / var(--sp-p) 100% round no-repeat,\n"
        "    radial-gradient(circle at 0 50%, transparent var(--sp-r), currentColor calc(var(--sp-r) + 0.5px)) "
        "0 0 / 100% var(--sp-p) no-repeat round,\n"
        "    radial-gradient(circle at 100% 50%, transparent var(--sp-r), currentColor calc(var(--sp-r) + 0.5px)) "
        "0 0 / 100% var(--sp-p) no-repeat round;\n"
        "  mask-composite: intersect;\n"
        "}"
    ),
    uses=("mask", "outline"),
    targets=("card", "figure", "hero"),
)

# --- deckled-edge: four ragged-edge tiles, bitten out of a plain rectangle -------------------------
_DECKLE_TOP = _svg(
    160,
    9,
    "<g transform='matrix(1 0 0 1 0 0)'><path fill-opacity='.25' d='M0 0H160L160 4.5L156 4.8L152 5.1L148 6.1L144 5.7L140 5.5L136 4.3L132 5L128 4.4L124 4L120 3.8L116 4.1L112 4.2L108 3.4L104 3.7L100 3.1L96 3.3L92 3.6L88 4.3L84 4.3L80 4.5L76 4.5L72 4.8L68 4.7L64 5.1L60 5.7L56 5.6L52 4.9L48 4.6L44 5.6L40 3.6L36 3.6L32 3.8L28 2.8L24 3.1L20 4L16 4.4L12 3.8L8 3.4L4 3.7L0 4.5Z'/><path fill-opacity='.55' d='M0 0H160L160 3.3L156 3.9L152 4.4L148 4.6L144 4.2L140 4.6L136 3.6L132 3.8L128 3.4L124 3.1L120 3.1L116 2.7L112 2.6L108 1.9L104 2.2L100 1.5L96 2.2L92 2.9L88 3.2L84 2.9L80 3.6L76 2.9L72 3.9L68 4L64 4L60 5.1L56 4.7L52 3.6L48 3.8L44 4.2L40 2.7L36 2.5L32 2.4L28 2.1L24 2.5L20 3.3L16 2.8L12 2.5L8 2.5L4 2.5L0 3.3Z'/><path d='M0 0H160L160 2L156 2.2L152 3.2L148 2.9L144 2.6L140 3L136 2.6L132 2.5L128 2.2L124 1.8L120 2L116 1.7L112 1.7L108 0.7L104 1.1L100 0.5L96 1.3L92 1.4L88 1.9L84 2L80 2.7L76 1.8L72 2.3L68 2.8L64 2.3L60 3.5L56 3L52 2.7L48 2.7L44 2.4L40 1.5L36 1.1L32 1.1L28 1.1L24 1.1L20 1.9L16 1L12 0.9L8 1.6L4 1.2L0 2Z'/></g>",
    stretch=True,
)

_DECKLE_BOTTOM = _svg(
    160,
    9,
    "<g transform='matrix(1 0 0 -1 0 9)'><path fill-opacity='.25' d='M0 0H160L160 3.4L156 3.2L152 3L148 3.6L144 3.9L140 4.5L136 3.7L132 4.9L128 4.7L124 4.6L120 4.6L116 4.9L112 4.5L108 6.2L104 4.9L100 5.4L96 5.4L92 5.1L88 5L84 3L80 4.8L76 4.8L72 4.5L68 3.5L64 3.6L60 2.7L56 3.5L52 2.5L48 4.3L44 4.5L40 5.5L36 4.5L32 5L28 5.4L24 5.1L20 4.6L16 5.3L12 4.5L8 4.6L4 3.8L0 3.4Z'/><path fill-opacity='.55' d='M0 0H160L160 2.4L156 2.4L152 2.3L148 2.2L144 2.6L140 3.4L136 2.7L132 3.7L128 3.6L124 3.2L120 3.5L116 4L112 3.8L108 5.4L104 4.1L100 4.6L96 4.5L92 4L88 3.5L84 2.4L80 3.3L76 3.6L72 3.6L68 2.1L64 2.4L60 1.8L56 2.1L52 1.9L48 3.5L44 3.7L40 4.5L36 3.5L32 3.8L28 4L24 3.9L20 3.2L16 3.9L12 3.2L8 3.6L4 3.1L0 2.4Z'/><path d='M0 0H160L160 1L156 1.1L152 0.5L148 0.8L144 1.7L140 2L136 1.6L132 2.1L128 2.2L124 1.5L120 1.8L116 2.4L112 2.4L108 3.6L104 2.8L100 3.5L96 2.9L92 2.2L88 2L84 1.2L80 2.3L76 1.9L72 2L68 1.2L64 0.8L60 0.7L56 0.7L52 1L48 1.8L44 2.7L40 3.1L36 2.6L32 2.4L28 2.9L24 2.4L20 2.3L16 2.6L12 2.3L8 2.5L4 2.1L0 1Z'/></g>",
    stretch=True,
)

_DECKLE_START = _svg(
    9,
    160,
    "<g transform='matrix(0 1 1 0 0 0)'><path fill-opacity='.25' d='M0 0H160L160 4.7L156 3.5L152 4.1L148 3.7L144 5.4L140 5.7L136 5.2L132 4.9L128 5.3L124 5.3L120 4.7L116 5L112 4.5L108 4.6L104 4.4L100 3.9L96 4.5L92 3.3L88 3.3L84 2.9L80 3.2L76 3.5L72 3.6L68 4.2L64 4.6L60 4.8L56 5.2L52 5L48 5.1L44 4.8L40 5.7L36 4.6L32 4.7L28 5L24 3.7L20 3.1L16 4.5L12 3.7L8 3.9L4 4.1L0 4.7Z'/><path fill-opacity='.55' d='M0 0H160L160 3.6L156 2.9L152 2.5L148 3L144 3.9L140 4.1L136 4.3L132 4.2L128 4.7L124 4.5L120 4.1L116 4L112 3.2L108 3.1L104 3.4L100 2.7L96 3L92 2L88 2.1L84 1.8L80 2.4L76 2.8L72 2.9L68 3.1L64 3.4L60 3.4L56 3.7L52 3.7L48 3.8L44 3.8L40 5L36 4L32 3.6L28 3.8L24 2.4L20 2.4L16 2.9L12 2.3L8 2.7L4 3L0 3.6Z'/><path d='M0 0H160L160 1.9L156 1.5L152 1.1L148 1.7L144 2.2L140 2.7L136 3.1L132 2.9L128 3.6L124 3.1L120 2.4L116 2.5L112 1.6L108 2.1L104 1.8L100 1.6L96 1.7L92 1L88 0.8L84 0.7L80 1.5L76 1.7L72 1.5L68 1.8L64 2.3L60 2.4L56 2.3L52 2.6L48 2.1L44 3L40 3.3L36 2.8L32 2.7L28 2.4L24 1.3L20 1.6L16 1.1L12 1.2L8 1.2L4 1.8L0 1.9Z'/></g>",
    stretch=True,
)

_DECKLE_END = _svg(
    9,
    160,
    "<g transform='matrix(0 1 -1 0 9 0)'><path fill-opacity='.25' d='M0 0H160L160 6.2L156 5.5L152 5L148 5.5L144 4.9L140 5.2L136 5.7L132 4.4L128 4.4L124 3.9L120 2.6L116 3.5L112 3.9L108 3.3L104 3.4L100 4.5L96 4.9L92 5.1L88 4.7L84 4.5L80 4.5L76 5L72 4.3L68 6.2L64 6L60 4.4L56 4.8L52 3.8L48 4.4L44 3.7L40 3.8L36 4.3L32 4.2L28 4.2L24 3.8L20 3.3L16 3L12 3.9L8 5.1L4 5.3L0 6.2Z'/><path fill-opacity='.55' d='M0 0H160L160 4.9L156 4.8L152 4.2L148 4.2L144 4.3L140 3.6L136 4.4L132 3.7L128 3.4L124 3L120 1.9L116 2.7L112 2.4L108 2.3L104 2.1L100 3L96 3.6L92 4.3L88 3.7L84 3.2L80 3.2L76 3.5L72 3.6L68 4.9L64 4.7L60 3.3L56 3.8L52 2.8L48 3.5L44 2.9L40 2.9L36 3L32 2.9L28 2.9L24 2.4L20 2.6L16 2.3L12 3.2L8 3.8L4 4L0 4.9Z'/><path d='M0 0H160L160 3.5L156 3.3L152 2.7L148 2.5L144 2.7L140 2.3L136 3L132 2.2L128 2.5L124 2.2L120 1L116 1.2L112 1.2L108 0.7L104 1.1L100 1.7L96 2L92 2.5L88 2.3L84 1.5L80 2.3L76 1.9L72 2.6L68 3.2L64 3.5L60 2.4L56 2.5L52 1.4L48 1.8L44 1.5L40 2L36 1.3L32 2L28 1.9L24 1.5L20 1.2L16 0.7L12 1.9L8 2.2L4 2.8L0 3.5Z'/></g>",
    stretch=True,
)

DECKLED_EDGE = Decoration(
    id="deckled-edge",
    family="dividers",
    kind="frame",
    name="Deckled edge",
    description=(
        "All four edges of a filled element become the soft, uneven edge of handmade paper: ragged bites with a "
        "feathered fringe, a different profile on each side, and a nearly square corner. Masks the target, so "
        "it clips that element's own shadow and outline; it needs a background fill or a picture to be seen. "
        "Sets border-radius to 1px."
    ),
    css=(
        "%SEL% {\n"
        "  border-radius: 1px;\n"
        "  mask:\n"
        "    linear-gradient(currentColor, currentColor) 0 0 / 100% 100% no-repeat,\n"
        "    " + _DECKLE_TOP + " 0 0 / 160px 9px round no-repeat,\n"
        "    " + _DECKLE_BOTTOM + " 0 100% / 160px 9px round no-repeat,\n"
        "    " + _DECKLE_START + " 0 0 / 9px 160px no-repeat round,\n"
        "    " + _DECKLE_END + " 100% 0 / 9px 160px no-repeat round;\n"
        "  mask-composite: subtract, add, add, add, add;\n"
        "}"
    ),
    uses=("mask",),
    targets=("card", "hero", "figure"),
)

# --- polaroid: Instant photo ---------------------------------------------------------------------------
POLAROID = Decoration(
    id="polaroid",
    family="dividers",
    kind="frame",
    name="Instant photo",
    description=(
        "A figure as an instant photograph: a paper border in the surface colour that is thin on three "
        "sides and deep at the block-end, where the caption sits, a hairline edge, a soft shadow, a "
        "faint glossy sheen across a picture and a tilt of 1.2 degrees. A figure that holds text instead of a "
        "picture gets no sheen. Sets the target's padding, background colour and rotation."
    ),
    css=(
        "%SEL% {\n"
        "  position: relative;\n"
        "  padding: 0.75rem 0.75rem 2.5rem;\n"
        "  background-color: var(--ui-surface, color-mix(in srgb, %PAPER%, currentColor 5%));\n"
        "  border: 1px solid " + RULE + ";\n"
        "  border-radius: 3px;\n"
        "  box-shadow: 0 0.6rem 1.25rem -0.6rem color-mix(in srgb, currentColor 45%, transparent);\n"
        "  rotate: -1.2deg;\n"
        "}\n"
        "%SEL%:has(> figcaption) { padding-block-end: 0.5rem; }\n"
        "%SEL% > figcaption {\n"
        "  padding-block: 0.75rem 0.5rem;\n"
        "  text-align: center;\n"
        "}\n"
        "%SEL%:has(> :is(img, picture, video))::after {\n"
        '  content: "";\n'
        "  position: absolute;\n"
        "  inset: 0.75rem;\n"
        "  background: linear-gradient(155deg, color-mix(in srgb, %PAPER% 38%, transparent), "
        "transparent 42%);\n"
        "  pointer-events: none;\n"
        "}"
    ),
    uses=("border", "box-shadow", "background", "::after"),
    targets=("figure",),
)

# --- manicule-bullets: a pointing hand in line art, cuff on the outside, finger toward the text --------
_MANICULE = _svg(
    34,
    22,
    "<g stroke='black' stroke-width='1.15' stroke-linejoin='round' stroke-linecap='round'>"
    "<path fill='none' d='M1 4.8H5.2V19.2H1ZM3.1 4.8V19.2'/>"
    "<path fill='black' fill-opacity='.18' d='M7 7.4Q7 5.8 8.6 5.8H10C10.6 3.4 12.6 1.8 14.8 2.4C16.6 2.9 17.4 "
    "4.6 18.2 5.8H28.4A2.1 2.1 0 0 1 28.4 10H23.6A1.45 1.45 0 0 1 23.6 12.9H22.6A1.4 1.4 0 0 1 22.6 15.7H21.4"
    "A1.35 1.35 0 0 1 21.4 18.4H8.6Q7 18.4 7 16.8Z'/>"
    "<path fill='none' d='M10 5.8H18.2M17.5 12.9H22.6M17.5 15.7H21.4'/></g>",
)

MANICULE_BULLETS = Decoration(
    id="manicule-bullets",
    family="dividers",
    kind="ornament",
    name="Pointing-hand bullets",
    description=(
        "Replaces list bullets with a small pointing hand, a manicule from old printed books, drawn in fine "
        "accent line art with a ruffled cuff; the finger points at the item text and the hand turns around for "
        "right-to-left. Sets list-style: none on the list and indents its items."
    ),
    css=(
        "%SEL% {\n"
        "  list-style: none;\n"
        "  padding-inline-start: 0;\n"
        "}\n"
        "%SEL% > li {\n"
        "  position: relative;\n"
        "  padding-inline-start: 2.2em;\n"
        "}\n"
        "%SEL% > li::before {\n"
        '  content: "";\n'
        "  position: absolute;\n"
        "  inset-inline-start: 0;\n"
        "  inset-block-start: calc(0.5lh - 0.55em);\n"
        "  inline-size: 1.7em;\n"
        "  block-size: 1.1em;\n"
        "  background: %ACCENT%;\n"
        "  mask: " + _MANICULE + " center / contain no-repeat;\n"
        "  pointer-events: none;\n"
        "}\n"
        "%SEL% > li:dir(rtl)::before { scale: -1 1; }"
    ),
    uses=("::before",),
    targets=("list",),
)

# --- laurel-sprig: a laurel branch bent like an opening parenthesis, darker leaves out, lighter leaves in
_LAUREL = _svg(
    40,
    54,
    "<g transform='translate(7 0)'><path fill='none' stroke='black' stroke-width='1.3' stroke-linecap='ro"
    "und' d='M20.4 51.1L18 50.2L15.7 49.2L13.5 47.8L11.5 46.3L9.6 44.5L8 42.6L6.5 40.5L5.3 38.3L4.3 35.9L"
    "3.6 33.5L3.2 31L3 28.4L3.1 25.9L3.5 23.4L4.1 20.9L5 18.5L6.1 16.2L7.5 14.1L9 12.1L10.8 10.3L12.8 8.6"
    "L14.9 7.3L17.2 6.1L19.6 5.2'/><path d='M13.7 48Q7.6 45.5 2.4 49.7Q8.6 52.2 13.7 48ZM7.6 42.1Q2.9 37."
    "7 -3.2 39.8Q1.5 44.3 7.6 42.1ZM3.9 34.5Q1.3 28.8 -5 28.8Q-2.4 34.5 3.9 34.5ZM3.1 26Q2.8 19.9 -3 18Q-"
    "2.6 24 3.1 26ZM5.3 17.8Q7.2 12.2 2.6 8.7Q0.7 14.2 5.3 17.8ZM10.2 10.8Q13.9 6.5 10.8 1.8Q7.1 6.1 10.2"
    " 10.8ZM19.2 5.3Q25.1 5.9 28.1 0.8Q22.2 0.2 19.2 5.3Z'/><path fill-opacity='.62' d='M13.7 48Q15.4 42."
    "4 11.2 38.3Q9.6 43.9 13.7 48ZM7.6 42.1Q11.1 37.7 8.6 32.7Q5.1 37.1 7.6 42.1ZM3.9 34.5Q8.6 31.8 7.9 2"
    "6.4Q3.2 29.1 3.9 34.5ZM3.1 26Q8.2 25.3 9.3 20.2Q4.1 20.9 3.1 26ZM5.3 17.8Q10.1 19 12.7 14.7Q7.8 13.4"
    " 5.3 17.8ZM10.2 10.8Q14.1 13.7 17.7 10.5Q13.9 7.7 10.2 10.8Z'/></g>",
)

LAUREL_SPRIG = Decoration(
    id="laurel-sprig",
    family="dividers",
    kind="ornament",
    name="Laurel sprigs",
    description=(
        "A laurel branch on each side of a heading, bent toward the text like an award wreath: darker leaves "
        "outside the stem, lighter leaves inside. Built from two inline boxes that scale with the heading's "
        "font size, stay within a line of text and mirror for right-to-left. The branches sit at the start of "
        "the first line and the end of the last, so it is best on centred or single-line headings of 1.5rem "
        "or larger."
    ),
    css=(
        "%SEL%::before,\n"
        "%SEL%::after {\n"
        '  content: "";\n'
        "  display: inline-block;\n"
        "  --lw-h: min(1.15lh, 1.8em);\n"
        "  block-size: var(--lw-h);\n"
        "  inline-size: calc(var(--lw-h) * 0.74);\n"
        "  margin-block: calc(var(--lw-h) * -0.3);\n"
        "  vertical-align: middle;\n"
        "  pointer-events: none;\n"
        "  background: %ACCENT%;\n"
        "  mask: " + _LAUREL + " center / contain no-repeat;\n"
        "}\n"
        "%SEL%::before { margin-inline: 0 0.3em; }\n"
        "%SEL%::after {\n"
        "  margin-inline: 0.3em 0;\n"
        "  scale: -1 1;\n"
        "}\n"
        "%SEL%:dir(rtl)::before { scale: -1 1; }\n"
        "%SEL%:dir(rtl)::after { scale: 1 1; }"
    ),
    uses=("::before", "::after"),
    targets=("heading", "section"),
)

# --- ribbon-banner: a tinted band behind a heading, with two swallowtail tails tucked behind and lower --
RIBBON_BAND = "color-mix(in srgb, %ACCENT% 15%, %PAPER%)"
RIBBON_TAIL = "color-mix(in srgb, %ACCENT% 30%, %PAPER%)"
RIBBON_FOLD = "color-mix(in srgb, %ACCENT% 52%, %PAPER%)"
RIBBON_EDGE = "color-mix(in srgb, %ACCENT% 55%, transparent)"

RIBBON_BANNER = Decoration(
    id="ribbon-banner",
    family="dividers",
    kind="ornament",
    name="Ribbon banner",
    description=(
        "A ribbon unfurled behind a heading: a soft accent-tinted band with fine accent edges, and two deeper "
        "swallowtail tails that peek out from behind each end, set a little lower. The heading shrinks to its "
        "text, centres itself and takes some padding; the tails reach up to 2.25rem beyond it on each side "
        "(and the heading is held that far inside its container). The tints sit on the --deco-paper surface, "
        "so the heading text keeps its normal contrast. Best on section headings."
    ),
    css=(
        "%SEL% {\n"
        "  --rb-tail: clamp(1rem, 1.6em, 2.25rem);\n"
        "  position: relative;\n"
        "  isolation: isolate;\n"
        "  inline-size: fit-content;\n"
        "  max-inline-size: calc(100% - 2 * var(--rb-tail));\n"
        "  margin-inline: auto;\n"
        "  padding: 0.3em clamp(0.75rem, 1.4em, 2rem);\n"
        "  text-align: center;\n"
        "}\n"
        "%SEL%::before,\n"
        "%SEL%::after {\n"
        '  content: "";\n'
        "  position: absolute;\n"
        "  z-index: -1;\n"
        "  pointer-events: none;\n"
        "}\n"
        "%SEL%::before {\n"
        "  inset-block: 0.4em -0.4em;\n"
        "  inset-inline: calc(-1 * var(--rb-tail));\n"
        "  background: linear-gradient(90deg, " + RIBBON_TAIL + " var(--rb-tail), " + RIBBON_FOLD
        + " var(--rb-tail) calc(100% - var(--rb-tail)), " + RIBBON_TAIL + " calc(100% - var(--rb-tail)));\n"
        "  clip-path: polygon(0 0, 100% 0, calc(100% - var(--rb-tail) / 2) 50%, 100% 100%, 0 100%, "
        "calc(var(--rb-tail) / 2) 50%);\n"
        "  mask:\n"
        "    linear-gradient(currentColor, currentColor) 0 0 / var(--rb-tail) 100% no-repeat,\n"
        "    linear-gradient(135deg, currentColor 50%, transparent 50%) var(--rb-tail) 100% / 0.4em 0.4em "
        "no-repeat,\n"
        "    linear-gradient(currentColor, currentColor) 100% 0 / var(--rb-tail) 100% no-repeat,\n"
        "    linear-gradient(225deg, currentColor 50%, transparent 50%) calc(100% - var(--rb-tail)) 100% / "
        "0.4em 0.4em no-repeat;\n"
        "}\n"
        "%SEL%::after {\n"
        "  inset: 0;\n"
        "  background:\n"
        "    " + _solid(RIBBON_EDGE) + " 0 0 / 100% 1px no-repeat,\n"
        "    " + _solid(RIBBON_EDGE) + " 0 100% / 100% 1px no-repeat,\n"
        "    " + RIBBON_BAND + ";\n"
        "}"
    ),
    uses=("::before", "::after"),
    targets=("heading",),
)

DECORATIONS = (
    # Quiet staples
    HAIRLINE_DOUBLE_RULE,
    FADE_RULE,
    HEADING_RULE,
    TABLE_HEADER_RULE,
    DOTTED_LEADER,
    CORNER_BRACKETS,
    DOUBLE_FRAME,
    QUOTE_MARK,
    DROP_CAP,
    BULLET_ORNAMENTS,
    # Signature pieces
    ORNAMENT_RULE,
    SECTION_NUMBER,
    FOOTER_TICKS,
    WAVE_EDGE,
    PASSE_PARTOUT,
    OFFSET_FRAME,
    RIBBON_TAB,
    # Bolder pieces
    TORN_EDGE,
    TICKET_NOTCH,
    STAMP_SEAL,
    # Round two, quiet staples
    FOOTNOTE_MARKS,
    STEP_CIRCLES,
    TICK_BULLETS,
    QUOTE_RAIL,
    FOLIO_NUMBER,
    SECTION_SIGN,
    PAPER_CREASE,
    NOTCHED_BAR,
    MORSE_DASHES,
    CROSS_STITCH_RULE,
    STITCHED_SEAM,
    PLATE_LABEL,
    DIMENSION_LINES,
    # Round two, signature pieces
    ASTERISM,
    PEARL_STRING,
    CHAIN_LINKS,
    BRAIDED_CORD,
    GREEK_KEY,
    DECO_STEPPED_CORNERS,
    FILIGREE_CORNERS,
    FILM_STRIP,
    AIRMAIL_BORDER,
    CUT_LINE,
    # Round two, bolder pieces
    PINKED_EDGE,
    STAMP_PERFORATION,
    DECKLED_EDGE,
    POLAROID,
    MANICULE_BULLETS,
    LAUREL_SPRIG,
    RIBBON_BANNER,
)
