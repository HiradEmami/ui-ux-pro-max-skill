"""Tests for the typographic role CSS that reaches every template."""

import re
import sys
import types
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))

import template_typography_roles as roles  # noqa: E402

PRESET_SERIF = types.SimpleNamespace(
    heading='"Iowan Old Style", "Palatino Linotype", Palatino, Georgia, serif',
    body='"Segoe UI", "Helvetica Neue", Arial, sans-serif',
    mono='"Cascadia Mono", Consolas, monospace',
    display='Georgia, "Times New Roman", serif',
    base="1.0625rem",
    scale=1.25,
    heading_weight=500,
    body_weight=400,
    heading_tracking="-0.015em",
    heading_leading=1.12,
    body_leading=1.6,
    features='"kern" 1, "liga" 1',
    numeric="tabular-nums lining-nums",
    eyebrow="uppercase",
)

SCOPES = (":root", '[data-design-theme="preview"]', "body.site")

# Generic family names and well-known faces that mark a value as a font stack.
_STACK_MARKERS = re.compile(
    r"\b(?:serif|sans-serif|monospace|system-ui|ui-monospace|ui-serif|ui-sans-serif|"
    r"Georgia|Cambria|Palatino|Consolas|Menlo|Arial|Helvetica|Times New Roman)\b",
    re.I,
)
_NAME_MARKERS = re.compile(r"^--(?:[a-z0-9]+-)*(?:serif|sans|mono|face|typeface)$")
_DECLARATION = re.compile(r"(--[a-z][a-z0-9-]*)\s*:\s*([^;{}]+)")
_FONT_FAMILY = re.compile(r"font(?:-family)?\s*:\s*([^;{}]+)")
_VAR_NAME = re.compile(r"var\(\s*(--[a-z][a-z0-9-]*)")

# Modules that emit template or page markup and CSS.
_SCANNED = (
    "template_*.py",
    "product_delivery_catalog*.py",
    "render_page.py",
    "render_site.py",
    "preview.py",
    "palette_preview.py",
    "palette_specimens.py",
    "site_*.py",
)

# The typography lane itself, and the starter pages: they carry their own type and refuse --design-theme
# (test_template_starter.py, test_options_of_the_library_templates_are_refused), so no preset ever reaches them.
_NOT_THEMED = ("template_typography", "template_starter")


def scan_font_variables():
    """Return {variable: sorted source files} for every font custom property in use."""
    found = {}
    for pattern in _SCANNED:
        for path in sorted(SCRIPTS.glob(pattern)):
            if path.name.startswith(_NOT_THEMED):
                continue
            text = path.read_text(encoding="utf-8")
            for name, value in _DECLARATION.findall(text):
                if _NAME_MARKERS.match(name) or _STACK_MARKERS.search(value):
                    found.setdefault(name, set()).add(path.name)
            for value in _FONT_FAMILY.findall(text):
                for name in _VAR_NAME.findall(value):
                    found.setdefault(name, set()).add(path.name)
    return {name: sorted(files) for name, files in found.items()}


def split_rules(css):
    """Return (selector, declarations) pairs for a flat stylesheet."""
    return [(match.group(1).strip(), match.group(2)) for match in re.finditer(r"([^{}]+)\{([^{}]*)\}", css)]


class TemplateFontVariablesTests(unittest.TestCase):
    def test_variables_are_custom_properties_without_duplicates(self):
        names = roles.TEMPLATE_FONT_VARIABLES
        self.assertEqual(len(names), len(set(names)))
        for name in names:
            self.assertRegex(name, r"^--[a-z][a-z0-9-]*$")

    def test_scan_finds_the_known_template_faces(self):
        found = scan_font_variables()
        for name in (
            "--report-serif",
            "--report-mono",
            "--editorial-serif",
            "--edition-serif",
            "--commerce-serif",
            "--public-serif",
            "--book-serif",
            "--fieldwork-reading-face",
            "--workspace-mono",
            "--font-heading",
            "--font-body",
        ):
            self.assertIn(name, found, f"scan no longer sees {name}; the test regex is broken")

    def test_every_template_font_variable_is_covered(self):
        missing = {
            name: files
            for name, files in scan_font_variables().items()
            if name not in roles.TEMPLATE_FONT_VARIABLES
        }
        self.assertEqual(
            missing,
            {},
            "font custom properties not in TEMPLATE_FONT_VARIABLES; add them and map them in role_css",
        )


class RoleCssTests(unittest.TestCase):
    def test_every_variable_is_mentioned(self):
        css = roles.role_css(PRESET_SERIF)
        for name in roles.TEMPLATE_FONT_VARIABLES:
            self.assertIn(name, css)

    def test_template_faces_follow_the_preset(self):
        css = roles.role_css(PRESET_SERIF)
        block = split_rules(css)[0]
        self.assertEqual(block[0].split("\n")[0].strip(), ":root,")
        for name in roles.TEMPLATE_FONT_VARIABLES:
            if name in ("--font-heading", "--font-body", "--font-mono", "--font-display"):
                continue
            self.assertIn(f"{name}: var(--font-", block[1])

    def test_stylesheet_is_well_formed_and_offline(self):
        for scope in SCOPES:
            css = roles.role_css(PRESET_SERIF, scope=scope)
            self.assertEqual(css.count("{"), css.count("}"))
            self.assertEqual(css.count("("), css.count(")"))
            self.assertEqual(css.count("["), css.count("]"))
            self.assertNotIn("url(", css.lower())
            self.assertNotIn("@import", css.lower())
            self.assertNotIn("<", css)
            self.assertNotIn("@", css)
            self.assertTrue(css.endswith("\n"))

    def test_every_rule_is_inside_the_scope(self):
        for scope in SCOPES:
            css = roles.role_css(PRESET_SERIF, scope=scope)
            rules = split_rules(css)
            self.assertGreater(len(rules), 20)
            for selector, _ in rules:
                for part in selector.split(",\n"):
                    self.assertTrue(part.strip().startswith(scope), part)

    def test_no_pseudo_element_inside_where(self):
        for selector, _ in split_rules(roles.role_css(PRESET_SERIF)):
            for inner in re.findall(r":where\(((?:[^()]|\([^()]*\))*)\)", selector):
                self.assertNotIn("::", inner, selector)

    def test_hook_selectors_keep_scope_specificity(self):
        css = roles.role_css(PRESET_SERIF)
        for selector, _ in split_rules(css)[1:]:
            if ":where(" not in selector and (":lang(" in selector or selector.endswith("::placeholder")):
                continue  # the joined-script reset and the placeholder rule
            self.assertIn(":where(", selector, selector)

    def test_roles_reach_real_hooks(self):
        css = roles.role_css(PRESET_SERIF)
        for hook in (
            "h1",
            "h2",
            "h3",
            ".catalog-stat dd",
            ".catalog-facts dt",
            ".book-stat dd",
            ".dashboard-kpi dd",
            "thead th",
            "blockquote",
            "code",
            "kbd",
            "pre",
            "figcaption",
            ".catalog-price",
            'a[class*="button"]',
            "label",
            "input",
            "h1 + p",
            ".eyebrow",
            ".editorial-header h1",
            '[class*="masthead"] h1',
            '[class*="-cover"] h1',
            '[class*="-hero"] h1',
            "::placeholder",
        ):
            self.assertIn(hook, css, hook)

    def test_class_hooks_exist_in_template_sources(self):
        sources = "\n".join(
            path.read_text(encoding="utf-8")
            for pattern in _SCANNED
            for path in SCRIPTS.glob(pattern)
            if not path.name.startswith(_NOT_THEMED)
        )
        css = roles.role_css(PRESET_SERIF)
        classes = set()
        for selector, _ in split_rules(css):
            if "*=" in selector or "$=" in selector:
                selector = re.sub(r"\[[^\]]*\]", "", selector)
            classes.update(re.findall(r"\.([a-z][a-z0-9_-]+)", selector))
        classes.discard("92em")
        self.assertGreater(len(classes), 40)
        for name in sorted(classes):
            self.assertIn(name, sources, f".{name} is not used by any template module")

    def test_heading_roles_use_the_preset(self):
        css = roles.role_css(PRESET_SERIF)
        rules = dict(split_rules(css))
        h1 = next(body for selector, body in rules.items() if selector.endswith(":where(h1)"))
        self.assertIn("Georgia", h1)
        self.assertIn("var(--step-4,", h1)
        headings = next(body for selector, body in rules.items() if ":where(h1, h2, h3, h4" in selector and ":lang" not in selector)
        self.assertIn("font-weight: 500", headings)
        self.assertIn("line-height: 1.12", headings)
        self.assertIn("text-wrap: balance", headings)

    def test_step_fallbacks_follow_base_and_scale(self):
        preset = types.SimpleNamespace(base="1rem", scale=2.0)
        css = roles.role_css(preset)
        self.assertIn("var(--step-2, 4.000rem)", css)
        self.assertIn("var(--step--1, 0.500rem)", css)
        px = types.SimpleNamespace(base="20px", scale=1.0)
        self.assertIn("var(--step-1, 1.250rem)", roles.role_css(px))

    def test_eyebrow_modes(self):
        def eyebrow_body(mode):
            preset = types.SimpleNamespace(eyebrow=mode)
            for selector, body in split_rules(roles.role_css(preset)):
                if ".eyebrow" in selector and ":lang(" in selector and "letter-spacing" in body:
                    return body
            self.fail("no eyebrow case rule")

        self.assertIn("text-transform: uppercase", eyebrow_body("uppercase"))
        smallcaps = eyebrow_body("smallcaps")
        self.assertIn("all-small-caps", smallcaps)
        self.assertIn("text-transform: none", smallcaps)
        plain = eyebrow_body("none")
        self.assertNotIn("uppercase", plain)
        self.assertNotIn("small-caps", plain)
        self.assertIn("text-transform: none", plain)

    def test_joined_scripts_never_get_spacing_or_case(self):
        for mode in ("uppercase", "smallcaps", "none"):
            css = roles.role_css(types.SimpleNamespace(eyebrow=mode, heading_tracking="-0.03em"))
            rules = split_rules(css)
            spacing = [
                (selector, body)
                for selector, body in rules
                if re.search(r"letter-spacing: (?!0;|0\s*$)", body)
                or "uppercase" in body
                or "all-small-caps" in body
            ]
            self.assertGreater(len(spacing), 4)
            for selector, body in spacing:
                for code in ("fa", "ar", "ur"):
                    self.assertIn(f":not(:lang({code}))", selector, selector)
            reset = [body for selector, body in rules if ":lang(fa)" in selector and ":where(" not in selector]
            self.assertEqual(len(reset), 1)
            for prop in ("letter-spacing: 0", "text-transform: none", "font-variant-caps: normal"):
                self.assertIn(prop, reset[0])
            selector = next(s for s, _ in rules if ":lang(fa)" in s and ":where(" not in s)
            for code in ("fa", "ar", "ur", "he"):
                self.assertIn(f":root:lang({code}) *", selector)
                self.assertIn(f":root :lang({code})", selector)

    def test_duck_typed_preset_and_missing_fields(self):
        empty = roles.role_css(types.SimpleNamespace())
        self.assertIn("var(--font-heading,", empty)
        self.assertIn("var(--step-4,", empty)
        self.assertEqual(roles.role_css(PRESET_SERIF), roles.role_css(PRESET_SERIF))

        class Slotted:
            heading = "Georgia, serif"
            eyebrow = "smallcaps"

        self.assertIn("Georgia, serif", roles.role_css(Slotted()))

    def test_preset_values_cannot_break_out_of_the_rule(self):
        for field, value in (
            ("heading", "Georgia; } body { display: none"),
            ("body", 'serif; background: url("x")'),
            ("mono", "monospace } </style><script>"),
            ("features", "normal; @import 'x'"),
        ):
            with self.assertRaises(ValueError, msg=field):
                roles.role_css(types.SimpleNamespace(**{field: value}))
        with self.assertRaises(ValueError):
            roles.role_css(PRESET_SERIF, scope=":root { }")
        with self.assertRaises(ValueError):
            roles.role_css(types.SimpleNamespace(eyebrow="shout"))

    def test_no_layout_properties(self):
        css = roles.role_css(PRESET_SERIF)
        for _, body in split_rules(css):
            for prop in re.findall(r"^\s*([a-z-]+):", body, re.M):
                self.assertNotIn(prop, {"width", "inline-size", "margin", "padding", "display", "position", "gap", "float"})
                self.assertFalse(prop.startswith(("margin", "padding")), prop)


if __name__ == "__main__":
    unittest.main()
