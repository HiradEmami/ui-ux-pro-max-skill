"""Map typographic roles onto the font hooks the templates already use.

A type preset only sets ``--font-heading``, ``--font-body`` and a scale on the
page root. The 201 templates do not all read those: the refined design lanes
declare their own faces (``--report-serif``, ``--editorial-serif`` and more),
many headings, figures and labels hang off template class names, and most text
roles have no class at all. ``role_css`` closes that gap. It returns plain CSS
that routes every template font variable to the preset and then styles each
role (headings, display headings, eyebrows, lead paragraphs, key figures,
tables, quotes, code, captions, navigation, buttons, form controls) through the
hooks that really exist in the rendered pages.

The CSS is meant to sit in ``@layer uipro-theme``, so it wins over template CSS
whatever the specificity. Every selector is wrapped in ``:where()`` to keep the
specificity equal to the scope alone; later rules in this module therefore win
by source order. Nothing here changes widths, margins or display: only type.

Rules that letter-space, uppercase or small-cap text never reach Persian,
Arabic, Urdu or Hebrew text (they break the joined letterforms), and a closing
reset undoes the same properties that template CSS may set on such text.

The preset is duck-typed (any object with the ``TypePreset`` attributes), and
this module imports nothing from ``template_typography``.
"""

import re

# Every font custom property the template modules declare or read, plus the two
# the typography lane itself defines. The scan test in
# tests/test_template_typography_roles.py fails when a template module adds one
# that is missing here.
TEMPLATE_FONT_VARIABLES = (
    "--font-heading",
    "--font-body",
    "--font-mono",
    "--font-display",
    "--report-serif",
    "--report-mono",
    "--editorial-serif",
    "--edition-serif",
    "--commerce-serif",
    "--public-serif",
    "--book-serif",
    "--fieldwork-reading-face",
    "--workspace-mono",
)

# Template variables that name a heading or reading face, and the ones that
# name a monospace face. Each is pointed at the preset.
_FACE_VARIABLES = (
    "--report-serif",
    "--editorial-serif",
    "--edition-serif",
    "--commerce-serif",
    "--public-serif",
    "--book-serif",
    "--fieldwork-reading-face",
)
_MONO_VARIABLES = ("--report-mono", "--workspace-mono")

# Scripts that must never be letter-spaced, uppercased or small-capped.
_JOINED_SCRIPTS = ("fa", "ar", "ur", "he")
_LATIN_ONLY = ":where(" + "".join(f":not(:lang({code}))" for code in _JOINED_SCRIPTS) + ")"

_EYEBROW_MODES = ("smallcaps", "uppercase", "none")

# Hooks, as selector lists. Most roles have no dedicated class in the
# templates, so these lean on element names, the structure the templates share
# (a lead paragraph follows the page h1, figures are the dd of stat lists) and
# the class families that do exist.
_HEADINGS = (
    "h1", "h2", "h3", "h4", "h5", "h6",
    ".specimen-heading", ".pricing-name", ".steps-title",
)
_HERO_HEADINGS = (
    '[class*="-hero"] h1',
    '[class*="masthead"] h1',
    '[class*="-cover"] h1',
    ".editorial-header h1",
    ".commerce-heading h1",
    ".content-specimen > header h1",
)
_BRAND = (".brand", ".standalone-brand", ".book-brand")
_EYEBROWS = (
    ".eyebrow",
    '[class*="-eyebrow"]',
    '[class*="-kicker"]',
    '[class*="-overline"]',
    ".state-label",
    ".book-work-label",
    ".book-status",
    ".badge",
    ".pricing-badge",
    ".template-about-role",
    ".testimonial-role",
    ".catalog-facts dt",
    ".catalog-stat dt",
    ".book-stat dt",
    ".book-metric dt",
    ".dashboard-kpi dt",
    '[data-section-kind="stats"] dt',
    '[data-section-kind="facts"] dt',
    "thead th",
)
_LEAD = (
    "h1 + p",
    'p[class*="-intro"]',
    ".help-intro",
    ".weekly-report-lead > p:first-child",
)
_FIGURES_TERM = (
    ".catalog-stat dd",
    ".book-stat dd",
    ".book-metric dd",
    ".dashboard-kpi dd",
    '[class*="metrics"] dd',
    '[class*="-kpis"] dd',
    '[data-section-kind="stats"] dd',
)
_FIGURES_INLINE = (
    ".catalog-price",
    ".price",
    ".pricing-value",
    ".pricing-cost",
    ".discovery-total",
    ".motion-order-total > strong",
    ".motion-period-value",
    ".preset-timer-display",
    ".maintenance-countdown",
    ".site-not-found-code",
    "[data-motion-value]",
    "[data-uipro-value]",
)
_NUMERALS = (
    "table",
    "time",
    "output",
    ".catalog-order dd",
    ".catalog-facts dd",
    ".catalog-timeline li > p:first-child",
    ".chart-labels",
    ".chart-unit",
    "[data-commerce-item-price]",
    "[data-commerce-amount]",
    "[data-commerce-count]",
    "[data-commerce-quantity]",
    "[data-collection-status]",
)
_QUOTES = ("blockquote", ".quote", ".testimonial-quote")
_CAPTIONS = (
    "small",
    "figcaption",
    "caption",
    ".caption",
    ".catalog-image-caption",
    ".catalog-table-hint",
    ".dashboard-table-hint",
    ".catalog-error",
    ".book-footnote",
    ".footnotes",
    ".testimonial-attribution",
    '[class*="-hint"]',
)
_CODE = (
    "code", "kbd", "samp", "pre", ".code", ".filename",
    '[class*="-token"]',
)
_NAVIGATION = (
    "nav a",
    "nav button",
    ".site-topbar-links a",
    ".site-layout-links a",
    ".breadcrumb-items a",
)
_BUTTONS = (
    "button",
    'input[type="button"]',
    'input[type="submit"]',
    'input[type="reset"]',
    'a[class*="button"]',
    'a[class*="-cta"]',
    'a[class*="-action"]',
    'button[class*="-action"]',
    "a.btn",
)
_LABELS = ("label", "legend", "summary", ".faq-question")
_CONTROLS = ("input", "select", "textarea", "optgroup")


def _clean(value, name):
    """Return a font stack or other value that cannot end its rule or style tag."""
    text = " ".join(str(value).split())
    lowered = text.lower()
    if not text or any(mark in text for mark in "{};<>@") or "url(" in lowered or "\\" in text:
        raise ValueError(f"unsafe or empty value for {name}: {value!r}")
    return text


def _get(preset, name, default):
    value = getattr(preset, name, None)
    return default if value is None or value == "" else value


def _rem(value, default):
    match = re.fullmatch(r"\s*([0-9]*\.?[0-9]+)\s*(rem|em|px)?\s*", str(value))
    if not match:
        return default
    number = float(match.group(1))
    return number / 16 if match.group(2) == "px" else number


def _number(value, default):
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


class _Values:
    """The preset values this module reads, validated and with safe defaults."""

    def __init__(self, preset):
        sans = 'system-ui, -apple-system, "Segoe UI", sans-serif'
        self.heading = _clean(_get(preset, "heading", sans), "heading")
        self.body = _clean(_get(preset, "body", sans), "body")
        self.mono = _clean(_get(preset, "mono", 'ui-monospace, "Cascadia Mono", Consolas, monospace'), "mono")
        self.display = _clean(_get(preset, "display", self.heading), "display")
        self.base = _rem(_get(preset, "base", "1rem"), 1.0)
        self.scale = _number(_get(preset, "scale", 1.25), 1.25)
        self.heading_weight = int(_number(_get(preset, "heading_weight", 600), 600))
        self.heading_tracking = _clean(_get(preset, "heading_tracking", "normal"), "heading_tracking")
        self.heading_leading = _number(_get(preset, "heading_leading", 1.2), 1.2)
        self.body_leading = _number(_get(preset, "body_leading", 1.55), 1.55)
        self.features = _clean(_get(preset, "features", "normal"), "features")
        self.numeric = _clean(_get(preset, "numeric", "tabular-nums lining-nums"), "numeric")
        self.eyebrow = str(_get(preset, "eyebrow", "none"))
        if self.eyebrow not in _EYEBROW_MODES:
            raise ValueError(f"eyebrow must be one of {_EYEBROW_MODES}, got {self.eyebrow!r}")

    def step(self, n):
        """A fluid-scale step, falling back to a value computed from the preset."""
        return f"var(--step-{n}, {self.base * self.scale ** n:.3f}rem)"

    def font(self, name):
        stack = {"heading": self.heading, "body": self.body, "mono": self.mono, "display": self.display}[name]
        return f"var(--font-{name}, {stack})"


def _selector(scope, hooks, *, latin_only=False):
    """One selector: hooks inside the scope, kept at the scope's own specificity."""
    suffix = _LATIN_ONLY if latin_only else ""
    return f"{scope} :where({', '.join(hooks)}){suffix}"


def _rule(selector, declarations):
    body = "\n".join(f"  {line};" for line in declarations)
    return f"{selector} {{\n{body}\n}}"


def _eyebrow_declarations(values):
    if values.eyebrow == "uppercase":
        return ["text-transform: uppercase", "font-variant-caps: normal", "letter-spacing: 0.1em"]
    if values.eyebrow == "smallcaps":
        return ["text-transform: none", "font-variant-caps: all-small-caps", "letter-spacing: 0.07em"]
    return ["text-transform: none", "font-variant-caps: normal", "letter-spacing: 0.01em"]


def role_css(preset, *, scope=":root"):
    """Return CSS that applies a type preset to every template role."""
    values = _Values(preset)
    scope = _clean(scope or ":root", "scope")
    heading = values.font("heading")
    body = values.font("body")
    mono = values.font("mono")
    display = values.font("display")
    parts = []

    def add(hooks, declarations, **options):
        parts.append(_rule(_selector(scope, hooks, **options), declarations))

    # 1. Template font variables. They are declared on page roots and nested
    # containers, so every element in scope gets the same answer.
    variables = [f"{name}: {heading}" for name in _FACE_VARIABLES]
    variables += [f"{name}: {mono}" for name in _MONO_VARIABLES]
    parts.append(_rule(f"{scope},\n{scope} *", variables))

    # 2. Headings: face, weight, leading and balanced wrapping for every
    # script; tracking only where letter-spacing is safe.
    add(_HEADINGS, [
        f"font-family: {heading}",
        f"font-weight: {values.heading_weight}",
        f"line-height: {values.heading_leading:g}",
        "text-wrap: balance",
    ])
    add(_HEADINGS, [f"letter-spacing: {values.heading_tracking}"], latin_only=True)
    add(("h1",), [f"font-family: {display}", f"font-size: {values.step(4)}"])
    add(("h2",), [f"font-size: {values.step(2)}"])
    add(("h3",), [f"font-size: {values.step(1)}"])
    add(("h4", "h5", "h6"), [f"font-size: {values.step(0)}"])
    add(("article h2", "aside h2"), [f"font-size: {values.step(1)}"])
    add(_HERO_HEADINGS, [f"font-size: {values.step(5)}"])
    add(_BRAND, [f"font-family: {heading}", f"font-weight: {values.heading_weight}"])
    add(_BRAND, [f"letter-spacing: {values.heading_tracking}"], latin_only=True)

    # 3. Eyebrows, kickers, labels, stat captions and column headers.
    add(_EYEBROWS, [
        f"font-family: {body}",
        f"font-size: {values.step(-1)}",
        "font-weight: 600",
        "line-height: 1.35",
    ])
    add(_EYEBROWS, _eyebrow_declarations(values), latin_only=True)

    # 4. Lead and intro paragraphs.
    add(_LEAD, [
        f"font-size: {values.step(1)}",
        f"line-height: {values.body_leading:g}",
        f"font-feature-settings: {values.features}",
        "text-wrap: pretty",
    ])

    # 5. Key figures and numerals.
    add(_FIGURES_TERM + _FIGURES_INLINE, [
        f"font-family: {display}",
        f"font-weight: {values.heading_weight}",
        f"font-variant-numeric: {values.numeric}",
        "font-feature-settings: normal",
        "line-height: 1.1",
    ])
    add(_FIGURES_TERM + _FIGURES_INLINE, [f"letter-spacing: {values.heading_tracking}"], latin_only=True)
    add(_NUMERALS, [f"font-variant-numeric: {values.numeric}", "font-feature-settings: normal"])

    # 6. Quotes and pull quotes.
    quote_weight = min(values.heading_weight, 500)
    add(_QUOTES, [
        f"font-family: {display}",
        f"font-weight: {quote_weight}",
        f"font-size: {values.step(1)}",
        f"line-height: {max(values.heading_leading, 1.3):g}",
        f"font-feature-settings: {values.features}",
        "text-wrap: pretty",
        "hanging-punctuation: first",
    ])
    add(("cite",), ["font-style: normal"])

    # 7. Code, preformatted text and keys.
    add(_CODE, [
        f"font-family: {mono}",
        "font-size: 0.92em",
        "font-feature-settings: normal",
        "font-variant-ligatures: none",
        "letter-spacing: 0",
    ])
    add(("pre",), ["line-height: 1.55"])

    # 8. Captions, hints and small print.
    add(_CAPTIONS, [
        f"font-size: {values.step(-1)}",
        f"line-height: {values.body_leading:g}",
    ])

    # 9. Navigation, buttons and calls to action.
    add(_NAVIGATION, [f"font-family: {body}", "font-weight: 500"])
    add(_NAVIGATION, ["letter-spacing: 0.01em"], latin_only=True)
    add(_BUTTONS, [f"font-family: {body}", "font-weight: 600", "line-height: 1.25"])
    add(_BUTTONS, ["letter-spacing: 0.01em"], latin_only=True)

    # 10. Form labels and controls.
    add(_LABELS, [f"font-family: {body}", "font-weight: 600"])
    add(_CONTROLS, ["font-family: inherit"])
    # Pseudo-elements are not valid inside :where().
    parts.append(_rule(f"{scope} ::placeholder", ["font-family: inherit"]))

    # 11. Joined scripts: undo spacing and case effects, whatever sets them.
    selectors = []
    for code in _JOINED_SCRIPTS:
        selectors += [
            f"{scope}:lang({code})",
            f"{scope}:lang({code}) *",
            f"{scope} :lang({code})",
            f"{scope} :lang({code}) *",
        ]
    parts.append(_rule(",\n".join(selectors), [
        "letter-spacing: 0",
        "text-transform: none",
        "font-variant-caps: normal",
    ]))

    return "\n".join(parts) + "\n"
