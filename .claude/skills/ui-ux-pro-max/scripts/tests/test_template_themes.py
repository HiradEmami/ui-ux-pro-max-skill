"""Coverage for the design theme system: registry, theme layer, plumbing and byte identity.

``boring-default`` and no theme must render exactly the same bytes. A theme
defined inside this file (patched into ``THEMES``) proves the layering of
pages and sites without depending on a shipped theme.
"""

import contextlib
import csv
import dataclasses
import io
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import types
import unittest
from unittest import mock


SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))

import render_page
import render_site
from page_design_cache import setUpModule, tearDownModule  # called by the test runner
import template_decoration_sets
import template_decorations
import template_selectors
import template_themes as themes
from test_template_selectors import corpus_documents
from preview import THEME_BASE_LAYER, THEME_LAYER, format_preview_html
from site_theme import apply_site_theme


BRIEF = "B2B analytics SaaS"
SITE_BRIEF = "operations dashboard"

LIGHT = {
    "background": "#FBF7F0", "foreground": "#1F1A14", "card": "#FFFFFF", "card_foreground": "#1F1A14",
    "muted": "#EFE7DA", "muted_foreground": "#5B4F40", "border": "#D9CDB8", "primary": "#7A2E1D",
    "on_primary": "#FFFFFF", "secondary": "#2F5D50", "on_secondary": "#FFFFFF", "accent": "#B4540A",
    "on_accent": "#FFFFFF", "destructive": "#B42318", "on_destructive": "#FFFFFF", "ring": "#7A2E1D",
}
DARK = {
    "background": "#16120E", "foreground": "#F3EBDD", "card": "#1F1A14", "card_foreground": "#F3EBDD",
    "muted": "#2A231B", "muted_foreground": "#BFB19C", "border": "#3A3025", "primary": "#E8A87C",
    "on_primary": "#1A0F08", "secondary": "#7FB8A4", "on_secondary": "#0E1C17", "accent": "#F2B36B",
    "on_accent": "#1A1006", "destructive": "#FF8A80", "on_destructive": "#1A0505", "ring": "#E8A87C",
}
TEST_CSS = """\
[data-design-theme="trial"] main section { padding-block: 1.5rem; }
[data-design-theme="trial"] main :is(h1, h2) { letter-spacing: -0.02em; }
"""


def palette(colors):
    return {themes._PREVIEW_COLOR_VARS[role]: value for role, value in colors.items()}


def trial_theme(**changes):
    fields = {
        "id": "trial", "name": "Trial", "summary": "A theme defined by the test.",
        "palette": {"light": palette(LIGHT), "dark": palette(DARK)}, "css": TEST_CSS,
    }
    fields.update(changes)
    return themes.Theme(**fields)


def patched_themes(*extra):
    """Register the trial theme (and any extra) for the duration of a test."""
    return mock.patch.dict(themes.THEMES, {theme.id: theme for theme in (trial_theme(), *extra)})


def style_text(html):
    return "\n".join(re.findall(r"<style[^>]*>(.*?)</style>", html, flags=re.S))


def brace_depth_at(css, needle):
    """Nesting depth of the first occurrence of ``needle``, before its own braces."""
    position = css.index(needle)
    return css[:position].count("{") - css[:position].count("}")


def specificity(item):
    """(ids, classes and attributes, tags) of one parsed selector, as the cascade counts them."""
    total = (0, 0, 0)
    for _, compound in item.parts:
        counts = [(0, 0, int(compound.tag is not None))]
        for simple in compound.simples:
            if simple[0] in ("is", "not", "has"):
                counts.append(max(specificity(nested) for nested in simple[1]))
            else:
                counts.append((1, 0, 0) if simple[0] == "id" else (0, 1, 0))
        total = tuple(map(sum, zip(total, *counts)))
    return total


def run_cli(module, *arguments):
    """Run a CLI main() in process. Returns (exit code, stdout, stderr)."""
    out, err = io.StringIO(), io.StringIO()
    code = 0
    with mock.patch.object(sys, "argv", [module.__name__ + ".py", *map(str, arguments)]):
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                module.main()
            except SystemExit as exit_:
                code = exit_.code
    return code, out.getvalue(), err.getvalue()


class StyleSource:
    """Stands in for a data folder's author style files."""

    def read_styles(self, slug=None):
        return {"site.css": ".site-author { color: inherit; }"} if slug is None else {
            "extra.css": ".page-author { color: inherit; }"
        }


class RegistryTests(unittest.TestCase):
    def test_default_theme_is_registered_and_renders_nothing(self):
        theme = themes.get_theme(themes.DEFAULT_THEME)
        self.assertEqual((theme.palette, theme.typography, theme.decorations, theme.css), (None, None, (), ""))
        for kwargs in ({}, {"mode": "dark"}, {"dual": True}):
            self.assertEqual(themes.theme_css(themes.DEFAULT_THEME, **kwargs), "")
        design = {"colors": {}}
        self.assertIs(themes.apply_theme(themes.DEFAULT_THEME, design)[0], design)
        self.assertEqual(themes.apply_theme(themes.DEFAULT_THEME, design)[1], "")
        self.assertEqual(themes.list_themes()[0].id, themes.DEFAULT_THEME)

    def test_unknown_theme_names_the_known_ids(self):
        with self.assertRaisesRegex(ValueError, r"Unknown design theme 'nope'.*boring-default"):
            themes.get_theme("nope")
        with self.assertRaisesRegex(ValueError, "design_theme must be a theme id"):
            themes.normalize_theme_id(3)
        with self.assertRaisesRegex(ValueError, r"config.json.design_theme: Unknown design theme"):
            themes.normalize_theme_id("nope", field="config.json.design_theme")
        self.assertIsNone(themes.normalize_theme_id(None))

    def test_every_registered_theme_passes_the_checks_and_the_budget(self):
        design = render_page._page_design(BRIEF, "Budget")
        for theme in themes.list_themes():
            with self.subTest(theme=theme.id):
                self.assertEqual(themes.check_theme(theme) if theme.id != themes.DEFAULT_THEME else [], [])
                sizes = [
                    len(themes.theme_css(theme.id, mode=mode, design=design).encode("utf-8"))
                    for mode in themes.MODES
                ]
                sizes.append(len(themes.theme_css(theme.id, dual=True, design=design).encode("utf-8")))
                self.assertLessEqual(max(sizes), themes.LAYER_BUDGET)

    def test_slots_cover_every_decoration_target(self):
        self.assertFalse(set(template_decorations.TARGETS) - set(themes.THEME_SLOTS))
        for name, selector in themes.THEME_SLOTS.items():
            with self.subTest(slot=name):
                self.assertTrue(themes.split_selectors(selector))
                self.assertNotIn("{", selector)
                self.assertEqual(selector.count("("), selector.count(")"))
                self.assertEqual(selector.count("["), selector.count("]"))

    def test_the_hero_slot_leaves_the_sticky_toolbar_of_the_delivery_catalog_alone(self):
        page = template_selectors.parse_html(render_page.render_page(BRIEF, "product-delivery-catalog"))
        self.assertEqual(len(page.select("div.book-masthead")), 1)
        self.assertFalse([node for node in page.select(themes.THEME_SLOTS["hero"]) if "book-masthead" in node.classes])

    def test_the_standard_lists_every_slot(self):
        document = next(
            (parent / "docs" / "templates" / "themes.md" for parent in Path(__file__).resolve().parents
             if (parent / "CLAUDE.md").is_file() and (parent / "docs" / "templates" / "themes.md").is_file()),
            None,
        )
        if document is None:
            self.skipTest("docs/templates/themes.md is not part of this copy")
        rows = set(re.findall(r"^\| `([a-z]+)` \|", document.read_text(encoding="utf-8"), flags=re.M))
        self.assertEqual(rows, set(themes.THEME_SLOTS), "docs/templates/themes.md slot table drifted from THEME_SLOTS")

    def test_register_theme_validates_and_rejects_duplicates(self):
        with patched_themes():
            with self.assertRaisesRegex(ValueError, "Duplicate design theme 'trial'"):
                themes.register_theme(trial_theme())
            with self.assertRaisesRegex(ValueError, "Invalid design theme"):
                themes.register_theme(trial_theme(id="Bad Id"))
        self.assertNotIn("trial", themes.THEMES)
        with mock.patch.dict(themes.THEMES):
            themes.register_theme(trial_theme())
            self.assertEqual(themes.get_theme("trial").name, "Trial")
        self.assertNotIn("trial", themes.THEMES)

    def test_only_the_shipped_themes_skip_the_check(self):
        # test_every_registered_theme_passes_the_checks_and_the_budget checks the shipped themes instead.
        with mock.patch.dict(themes.THEMES):
            themes.register_theme(trial_theme(name=" "), check=False)
            with self.assertRaisesRegex(ValueError, "Duplicate design theme 'trial'"):
                themes.register_theme(trial_theme(), check=False)
        skipping = {path.stem for path in SCRIPTS.glob("*.py")
                    if re.search(r"^register_theme\(.*check=False", path.read_text(encoding="utf-8"), re.M)}
        self.assertEqual(
            skipping, {f"template_theme_{name}" for name in ("atelier", "clay", "intaglio", "prism")},
        )
        for module in skipping:
            self.assertIn(module.removeprefix("template_theme_"), themes.THEMES)

    def test_theme_summary_lists_what_a_theme_changes(self):
        summary = themes.theme_summary(trial_theme(decorations=(("a-deco", "hero"),), typography="from-design"))
        self.assertEqual(summary["id"], "trial")
        self.assertTrue(summary["palette"])
        self.assertEqual(summary["typography"], "from-design")
        self.assertEqual(summary["decorations"], [["a-deco", "hero"]])


class SelectorTests(unittest.TestCase):
    def test_split_selectors_ignores_commas_inside_brackets_and_functions(self):
        self.assertEqual(
            themes.split_selectors('a:is(b, c), [x="1,2"], d'), ['a:is(b, c)', '[x="1,2"]', "d"]
        )

    def test_scope_selector_scopes_each_part_and_the_root(self):
        self.assertEqual(
            themes.scope_selector("main a, nav", "trial"),
            '[data-design-theme="trial"] main a, [data-design-theme="trial"] nav',
        )
        self.assertEqual(themes.scope_selector(":root", "trial"), ':root[data-design-theme="trial"]')
        self.assertEqual(
            themes.scope_selector("html body", "trial"), ':root[data-design-theme="trial"] body'
        )

    def test_target_selector_resolves_slots_and_wraps_lists(self):
        self.assertEqual(themes.target_selector("page", "trial"), '[data-design-theme="trial"] body')
        hero = themes.target_selector("hero", "trial")
        self.assertTrue(hero.startswith('[data-design-theme="trial"] :is(main > header, '))
        self.assertEqual(themes.target_selector("main .x", "trial"), '[data-design-theme="trial"] main .x')
        with self.assertRaises(ValueError):
            themes.target_selector("  ", "trial")


class PaletteChecks(unittest.TestCase):
    def test_a_complete_accessible_palette_has_no_problems(self):
        self.assertEqual(themes.palette_problems({"light": palette(LIGHT), "dark": palette(DARK)}), [])

    def test_palette_problems_name_the_defect(self):
        good = {"light": palette(LIGHT), "dark": palette(DARK)}
        self.assertTrue(themes.palette_problems({"light": palette(LIGHT)}))
        missing = {"light": {k: v for k, v in good["light"].items() if k != "--color-ring"}, "dark": good["dark"]}
        self.assertIn("--color-ring", " ".join(themes.palette_problems(missing)))
        bad_hex = {"light": {**good["light"], "--color-border": "red"}, "dark": good["dark"]}
        self.assertIn("#RRGGBB", " ".join(themes.palette_problems(bad_hex)))
        weak = {"light": {**good["light"], "--color-muted-foreground": "#BBBBBB"}, "dark": good["dark"]}
        self.assertRegex(" ".join(themes.palette_problems(weak)), r"muted_foreground on muted is [0-9.]+:1")
        swapped = {"light": good["dark"], "dark": good["light"]}
        self.assertIn("darker background", " ".join(themes.palette_problems(swapped)))
        extra = {"light": {**good["light"], "--color-outline-text": "#000000"}, "dark": good["dark"]}
        self.assertIn("computed", " ".join(themes.palette_problems(extra)))


class CssLintTests(unittest.TestCase):
    def problems(self, css):
        return themes.css_problems(css, "trial")

    def test_scoped_flat_rules_pass(self):
        self.assertEqual(self.problems(TEST_CSS), [])
        self.assertEqual(self.problems(""), [])
        self.assertEqual(self.problems(
            '@media (min-width: 40rem) { [data-design-theme="trial"] main { padding-inline: 2rem; } }\n'
            '@keyframes trial-fade { from { opacity: 0 } to { opacity: 1 } }\n'
            '[data-design-theme="trial"] main { animation: trial-fade 1s; }\n'
            '@media (prefers-reduced-motion: reduce) { [data-design-theme="trial"] main { animation: none; } }'
        ), [])

    def test_each_rule_of_a_list_must_be_scoped(self):
        self.assertTrue(self.problems('[data-design-theme="trial"] a, b { margin-inline: 0; }'))
        self.assertTrue(self.problems('main { margin-inline: 0; }'))
        self.assertTrue(self.problems('[data-design-theme="other"] main { margin-inline: 0; }'))

    def test_forbidden_constructs_are_named(self):
        scoped = '[data-design-theme="trial"] main'
        cases = {
            "literal colour": f"{scoped} {{ color: #fff; }}",
            "literal colour (function)": f"{scoped} {{ box-shadow: 0 0 2px rgb(0 0 0); }}",
            "physical": f"{scoped} {{ margin-left: 1rem; }}",
            "physical offset": f"{scoped} {{ position: absolute; left: 0; }}",
            "important": f"{scoped} {{ margin-inline: 0 !important; }}",
            "network": f'{scoped} {{ background: url("https://example.com/x.png"); }}',
            "plain url": f"{scoped} {{ background: url(x.png); }}",
            "import": '@import "x.css";',
            "font face": "@font-face { font-family: x; src: local(Arial); }",
            "color scheme": f"@media (prefers-color-scheme: dark) {{ {scoped} {{ margin-inline: 0; }} }}",
            "outline": f"{scoped} {{ outline: none; }}",
            "motion": f"{scoped} {{ transition: color 1s; }}",
            "keyframes name": "@keyframes spin { to { opacity: 1 } }",
            "nesting": f"{scoped} {{ margin-inline: 0; a {{ margin-inline: 0; }} }}",
            "unbalanced": f"{scoped} {{ margin-inline: 0;",
            "markup": f"{scoped} {{ content: '</STYLE>'; }}",
        }
        for label, css in cases.items():
            with self.subTest(label):
                self.assertTrue(self.problems(css), css)

    def test_a_data_image_is_allowed_and_a_size_budget_applies(self):
        scoped = '[data-design-theme="trial"] main'
        image = f"{scoped} {{ mask-image: url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg'/%3E\"); }}"
        self.assertEqual(self.problems(image), [])
        padding = "x" * themes.CSS_BUDGET
        self.assertTrue(any("larger than" in problem for problem in self.problems(f"/* {padding} */\n{TEST_CSS}")))


def fake_decoration(decoration_id, *uses):
    return template_decorations.Decoration(
        id=decoration_id, family="backdrops", kind="backdrop", name=decoration_id, description="Test.",
        css="%SEL% { background-image: linear-gradient(%SOFT%, transparent); }\n%SEL%::before { content: none; }",
        uses=uses or ("background",), targets=("hero",),
    )


class ThemeCssTests(unittest.TestCase):
    def test_palette_comes_first_then_typography_decorations_and_theme_css(self):
        calls = []

        def typography(preset, *, scope=":root"):
            calls.append((preset, scope))
            return f"{scope} {{ --font-heading: serif; }}"

        stub = types.SimpleNamespace(typography_css=typography, TYPE_PRESETS={"serif-set": object()})
        registry = {"wash": fake_decoration("wash"), "rule": fake_decoration("rule", "::after")}
        theme = trial_theme(typography="serif-set", decorations=(("wash", "hero"), ("rule", "main hr")))
        with mock.patch.dict(sys.modules, {"template_typography": stub}), \
                mock.patch.object(template_decorations, "_REGISTRY", registry), \
                mock.patch.dict(themes.THEMES, {"trial": theme}):
            self.assertEqual(themes.check_theme(theme), [])
            css = themes.theme_css("trial", mode="light")
        self.assertEqual(calls, [("serif-set", '[data-design-theme="trial"]')])
        order = [css.index(marker) for marker in (
            '/* palette */', '/* typography */', "--font-heading: serif", "@media not print",
            '/* theme */', '[data-design-theme="trial"] main :is(h1, h2)',
        )]
        self.assertEqual(order, sorted(order))
        self.assertIn('[data-design-theme="trial"] :is(main > header, ', css)
        self.assertIn('[data-design-theme="trial"] main hr {', css)
        self.assertTrue(css.startswith("/* design theme: trial */"))

    def test_typography_from_design_reads_the_design_system(self):
        stub = types.SimpleNamespace(
            design_typography_css=lambda design, *, scope=":root": f"{scope} {{ --from-design: {design['name']}; }}",
            TYPE_PRESETS={},
        )
        with mock.patch.dict(sys.modules, {"template_typography": stub}), \
                mock.patch.dict(themes.THEMES, {"trial": trial_theme(typography="from-design")}):
            css = themes.theme_css("trial", design={"name": "Heading"})
            with self.assertRaisesRegex(ValueError, "design system"):
                themes.theme_css("trial")
        self.assertIn('[data-design-theme="trial"] { --from-design: Heading; }', css)

    def test_decorations_on_one_slot_may_not_share_a_channel(self):
        registry = {"wash": fake_decoration("wash"), "glow": fake_decoration("glow")}
        with mock.patch.object(template_decorations, "_REGISTRY", registry):
            problems = themes.check_theme(trial_theme(decorations=(("wash", "hero"), ("glow", "hero"))))
            self.assertTrue(any("both use background on 'hero'" in problem for problem in problems), problems)
            self.assertEqual(themes.check_theme(trial_theme(decorations=(("wash", "hero"), ("glow", "page")))), [])
            self.assertTrue(themes.check_theme(trial_theme(decorations=(("missing", "hero"),))))
            self.assertTrue(themes.check_theme(trial_theme(decorations=(("wash", "{bad}"),))))
            self.assertTrue(themes.check_theme(trial_theme(decorations=[("wash", "hero")])))

    def test_unknown_typography_preset_is_rejected(self):
        stub = types.SimpleNamespace(TYPE_PRESETS={"known": object()})
        with mock.patch.dict(sys.modules, {"template_typography": stub}):
            self.assertEqual(themes.check_theme(trial_theme(typography="known")), [])
            self.assertEqual(themes.check_theme(trial_theme(typography="from-design")), [])
            self.assertTrue(themes.check_theme(trial_theme(typography="nope")))

    def test_single_page_palette_follows_the_mode(self):
        with patched_themes():
            light = themes.theme_css("trial", mode="light")
            dark = themes.theme_css("trial", mode="dark")
            with self.assertRaises(ValueError):
                themes.theme_css("trial", mode="sepia")
        self.assertIn("color-scheme: light;", light)
        self.assertIn("--color-background: #FBF7F0;", light)
        self.assertIn("--color-outline-text: var(--color-primary);", light)
        self.assertIn("color-scheme: dark;", dark)
        self.assertIn("--color-background: #16120E;", dark)
        self.assertNotIn("#FBF7F0", dark)

    def test_dual_palette_mirrors_the_site_mode_selectors(self):
        with patched_themes():
            system = themes.theme_css("trial", dual=True, default="system")
            dark_default = themes.theme_css("trial", dual=True, default="dark")
            with self.assertRaises(ValueError):
                themes.theme_css("trial", dual=True, default="blue")
        scope = '[data-design-theme="trial"]'
        for mode in themes.MODES:
            self.assertIn(f':root[data-uipro-theme="{mode}"]{scope} {{', system)
            self.assertIn(f"@media (prefers-color-scheme: {mode}) {{", system)
            self.assertIn(f':root[data-uipro-theme="system"]{scope}', system)
        fallback = f":root:not([data-uipro-theme]){scope}"
        self.assertEqual(system.count(fallback), 2)
        self.assertEqual(dark_default.count(fallback), 1)
        self.assertIn(f':root[data-uipro-theme="dark"]{scope}, {fallback} {{', dark_default)

    def test_the_print_reset_beats_both_palettes_of_a_switchable_site(self):
        # A media query adds no specificity, so the reset must be as specific as the palettes and come after them.
        design = render_page._page_design(BRIEF, "Print")

        def color_roots(css, printed=False):
            for prelude, body in themes._split_blocks(css):
                if prelude.startswith("@"):
                    yield from color_roots(body, printed or prelude == "@media print")
                elif "--color-background:" in body:
                    yield printed, [specificity(item) for item in template_selectors.parse(prelude)]

        for theme in themes.list_themes():
            if theme.palette is None:
                continue
            for default in ("system", *themes.MODES):
                css = re.sub(r"/\*.*?\*/", "", themes.theme_css(theme.id, dual=True, default=default, design=design), flags=re.S)
                *palettes, reset = color_roots(css)
                with self.subTest(theme=theme.id, default=default):
                    self.assertEqual([printed for printed, _ in palettes], [False] * 4)
                    self.assertTrue(reset[0], "the print reset comes last")
                    self.assertGreaterEqual(min(reset[1]), max(weight for _, weights in palettes for weight in weights))

    def test_a_brand_seed_replaces_only_readable_roles(self):
        brand = {"light": {"primary": "#0F5B8C", "on_primary": "#FFFFFF", "ring": "#0F5B8C", "accent": "#FEFEFE",
                           "on_accent": "#000000"}}
        with patched_themes():
            colors = themes.effective_colors("trial", "light", brand)
            untouched = themes.effective_colors("trial", "dark", brand)
            self.assertIsNone(themes.effective_colors(themes.DEFAULT_THEME, "light"))
            css = themes.theme_css("trial", mode="light", brand_roles=brand)
        self.assertEqual((colors["primary"], colors["ring"]), ("#0F5B8C", "#0F5B8C"))
        self.assertEqual(colors["accent"], LIGHT["accent"], "A near-white accent is not readable on the surface")
        self.assertEqual(untouched["primary"], DARK["primary"])
        self.assertIn("--color-primary: #0F5B8C;", css)

    def test_a_brand_ring_that_fades_into_a_surface_is_not_taken(self):
        cases = (("light", "#D97706", "background"), ("dark", "#A24B2A", "card"))
        for mode, ring, faint in cases:
            colors = {"light": LIGHT, "dark": DARK}[mode]
            brand = {"primary": "#0F6B56" if mode == "light" else "#5FC4A8", "ring": ring,
                     "on_primary": "#FFFFFF" if mode == "light" else "#0A1512"}
            with self.subTest(mode=mode, surface=faint):
                for surface in ("background", "card"):
                    readable = themes._contrast_ratio(ring, colors[surface]) >= themes.UI_CONTRAST
                    self.assertEqual(readable, surface != faint, "each case fails on one surface only")
                with patched_themes():
                    taken = themes.effective_colors("trial", mode, {mode: brand})
                self.assertEqual(taken["ring"], colors["ring"])
                self.assertEqual((taken["primary"], taken["on_primary"]), (brand["primary"], brand["on_primary"]))

    def test_brand_roles_are_read_from_the_seeded_design(self):
        design = {"colors": {"primary": "#112233", "on_primary": "#FFFFFF", "ring": "#112233",
                             "secondary": "#445566", "accent": "#778899", "on_accent": "#000000"}}
        self.assertEqual(themes.brand_roles_from_design(design, None), {})
        self.assertEqual(
            themes.brand_roles_from_design(design, ["#112233"]),
            {"primary": "#112233", "on_primary": "#FFFFFF", "ring": "#112233"},
        )
        roles = themes.brand_roles_from_design(design, ["primary=#112233", "accent=#778899"])
        self.assertEqual(set(roles), {"primary", "on_primary", "ring", "accent", "on_accent"})


class PageIdentityTests(unittest.TestCase):
    def test_default_theme_matches_no_theme_for_every_template(self):
        for entry in render_page.library_index():
            key = entry["key"]
            with self.subTest(template=key):
                plain = render_page.render_page(BRIEF, key)
                self.assertEqual(plain, render_page.render_page(BRIEF, key, design_theme=themes.DEFAULT_THEME))

    def test_default_theme_matches_no_theme_in_dark_rtl_brand_and_author_css(self):
        cases = (
            {"palette_mode": "dark"},
            {"rtl": True, "language": "fa"},
            {"brand_colors": ["#7C3AED"]},
            {"author_css": (".author { color: inherit; }",)},
        )
        for key in ("landing", "dashboard", "shop-catalog", "account-sign-in"):
            for extra in cases:
                with self.subTest(template=key, extra=sorted(extra)):
                    self.assertEqual(
                        render_page.render_page(BRIEF, key, **extra),
                        render_page.render_page(BRIEF, key, design_theme=themes.DEFAULT_THEME, **extra),
                    )

    def test_default_output_has_no_layers_and_no_theme_attribute(self):
        html = render_page.render_page(BRIEF, "landing", design_theme=themes.DEFAULT_THEME)
        self.assertNotIn("@layer", html)
        self.assertNotIn("data-design-theme", html)

    def test_format_preview_html_without_a_theme_is_unchanged(self):
        design = render_page._page_design(BRIEF, "Preview")
        plain = format_preview_html(design, specimen_html="<main>x</main>", specimen_css="main{margin:0}\n")
        self.assertNotIn("@layer", plain)
        with self.assertRaisesRegex(ValueError, "require specimen_design_theme"):
            format_preview_html(design, specimen_html="<main/>", specimen_theme_css="a{}")
        with self.assertRaisesRegex(ValueError, "kebab-case"):
            format_preview_html(design, specimen_html="<main/>", specimen_design_theme='x"><script>')
        with self.assertRaisesRegex(ValueError, "own theme and author layers"):
            format_preview_html(
                design, specimen_html="<main/>", specimen_design_theme="x",
                specimen_stylesheets=["a.css"], specimen_theme_css="a{}",
            )


class ThemedPageTests(unittest.TestCase):
    def render(self, key="landing", **kwargs):
        with patched_themes():
            return render_page.render_page(BRIEF, key, design_theme="trial", **kwargs)

    def test_the_html_element_carries_the_theme_id(self):
        html = self.render()
        self.assertIn('<html lang="en" dir="ltr" data-design-theme="trial">', html)
        self.assertEqual(html.count("data-design-theme="), 1 + html.count('[data-design-theme="trial"]'))

    def test_base_css_is_layered_and_the_theme_layer_follows(self):
        plain = render_page.render_page(BRIEF, "landing")
        html = self.render()
        css = style_text(html)
        self.assertTrue(css.lstrip().startswith(f"@layer {THEME_BASE_LAYER}, {THEME_LAYER};"))
        base_open = css.index(f"@layer {THEME_BASE_LAYER} {{")
        theme_open = css.index(f"@layer {THEME_LAYER} {{")
        self.assertLess(base_open, theme_open)
        # The preview defaults spell colors out, so they follow the theme. Compare the template CSS after them.
        original = style_text(plain).rstrip()
        components = original[original.index(".landing-hero"):]
        self.assertIn(components, css[base_open:theme_open], "every template rule sits in the base layer")
        for needle in (".landing-hero", "@keyframes"):
            self.assertGreaterEqual(brace_depth_at(css, needle), 1, needle)
        self.assertEqual(brace_depth_at(css, '[data-design-theme="trial"] main section'), 1)
        self.assertGreater(css.index('[data-design-theme="trial"] main section'), theme_open)

    def test_author_css_stays_outside_every_layer(self):
        html = self.render(author_css=(".author-rule { color: inherit; }",))
        css = style_text(html)
        self.assertIn(".author-rule", css)
        self.assertEqual(brace_depth_at(css, ".author-rule"), 0)
        self.assertGreater(css.index(".author-rule"), css.index(f"@layer {THEME_LAYER} {{"))
        self.assertNotIn(".author-rule", style_text(self.render()))

    def test_author_css_cannot_close_the_style_element(self):
        html = self.render(author_css=("</style><script>alert(1)</script>",))
        self.assertNotIn("</style><script>", html)

    def test_palette_follows_the_page_mode_in_both_modes(self):
        light = self.render(palette_mode="light")
        dark = self.render(palette_mode="dark")
        self.assertIn("--color-background: #FBF7F0;", style_text(light))
        self.assertIn('<meta name="color-scheme" content="light">', light)
        self.assertIn("--color-background: #16120E;", style_text(dark))
        self.assertIn('<meta name="color-scheme" content="dark">', dark)
        self.assertNotIn("#FBF7F0", style_text(dark).split("@layer uipro-theme")[1])

    def test_theme_colors_replace_the_design_colors_for_metadata(self):
        design = render_page._page_design(BRIEF, "x", palette_mode="light")
        with patched_themes():
            themed, css = themes.apply_theme("trial", design)
        self.assertEqual(themed["colors"]["primary"], LIGHT["primary"])
        self.assertEqual(themed["color_mode"], "light")
        self.assertEqual(design["colors"]["primary"], render_page._page_design(BRIEF, "x", palette_mode="light")["colors"]["primary"])
        self.assertIn("--color-primary: #7A2E1D;", css)

    def test_a_brand_seed_applies_after_the_theme_palette(self):
        plain = render_page._page_design(BRIEF, "x", brand_colors=["#0F5B8C"])
        html = self.render(brand_colors=["#0F5B8C"])
        theme_layer = style_text(html).split(f"@layer {THEME_LAYER} {{")[1]
        self.assertIn(f"--color-primary: {plain['colors']['primary']};", theme_layer)

    def test_every_sampled_template_renders_in_a_real_layered_page(self):
        for key in ("dashboard", "shop-catalog", "account-sign-in", "content"):
            for extra in ({}, {"palette_mode": "dark"}, {"rtl": True, "language": "ar"}):
                with self.subTest(template=key, extra=sorted(extra)):
                    html = self.render(key, **extra)
                    self.assertIn('data-design-theme="trial"', html)
                    self.assertEqual(html.count(f"@layer {THEME_LAYER} {{"), 1)

    def test_unknown_theme_is_a_clear_error(self):
        with self.assertRaisesRegex(ValueError, r"Unknown design theme 'nope'.*boring-default"):
            render_page.render_page(BRIEF, "landing", design_theme="nope")
        with self.assertRaisesRegex(ValueError, "must be a theme id"):
            render_page.render_page(BRIEF, "landing", design_theme=["trial"])


class PageDataAndCliTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)

    def data_dir(self, **config):
        source = self.root / "data"
        source.mkdir(exist_ok=True)
        settings = {"brief": BRIEF, "template": "landing", **config}
        (source / "config.json").write_text(json.dumps(settings), encoding="utf-8")
        (source / "content.json").write_text(json.dumps({"content": None}), encoding="utf-8")
        return source

    def test_config_json_design_theme_selects_the_theme(self):
        with patched_themes():
            html = render_page.render_page_data(self.data_dir(design_theme="trial"))
            default = render_page.render_page_data(self.data_dir(design_theme="boring-default"))
            self.assertEqual(default, render_page.render_page_data(self.data_dir()))
            with self.assertRaisesRegex(ValueError, r"config.json.design_theme: Unknown design theme 'nope'"):
                render_page.render_page_data(self.data_dir(design_theme="nope"))
            with self.assertRaisesRegex(ValueError, "config.json.design_theme must be a theme id"):
                render_page.render_page_data(self.data_dir(design_theme=3))
        self.assertIn('data-design-theme="trial"', html)
        self.assertNotIn("@layer", default)

    def test_cli_lists_themes_as_text_and_json(self):
        with patched_themes():
            code, out, _ = run_cli(render_page, "--list-themes")
            self.assertEqual(code, 0)
            self.assertIn("boring-default", out)
            self.assertIn("trial", out)
            code, out, _ = run_cli(render_page, "--list-themes", "--json")
            ids = [theme["id"] for theme in json.loads(out)["themes"]]
            site_code, site_out, _ = run_cli(render_site, "--list-themes")
        # Shipped themes (atelier and later) sit between the default and the patched-in trial theme.
        self.assertEqual((code, ids[0], ids[-1], ids.count("trial")), (0, "boring-default", "trial", 1))
        self.assertEqual(site_code, 0)
        self.assertIn("trial", site_out)

    def test_cli_renders_with_a_theme_and_default_matches_no_theme(self):
        with patched_themes():
            themed = self.root / "themed.html"
            code, _, err = run_cli(render_page, BRIEF, "--layout", "landing", "--design-theme", "trial",
                                   "--output", themed)
            self.assertEqual((code, err), (0, ""))
            plain, default = self.root / "plain.html", self.root / "default.html"
            run_cli(render_page, BRIEF, "--layout", "landing", "--output", plain)
            run_cli(render_page, BRIEF, "--layout", "landing", "--design-theme", "boring-default",
                    "--output", default)
        self.assertIn('data-design-theme="trial"', themed.read_text(encoding="utf-8"))
        self.assertEqual(plain.read_bytes(), default.read_bytes())

    def test_cli_errors_are_specific(self):
        code, _, err = run_cli(render_page, BRIEF, "--layout", "landing", "--design-theme", "nope",
                               "--output", self.root / "x.html")
        self.assertEqual(code, 2)
        self.assertIn("Known themes: boring-default", err)
        self.assertFalse((self.root / "x.html").exists())
        code, _, err = run_cli(render_page, "--list-themes", "--design-theme", "trial")
        self.assertEqual(code, 2)
        self.assertIn("--list-themes does not accept rendering options", err)
        code, _, err = run_cli(render_page, "--data-dir", self.data_dir(), "--design-theme", "trial",
                               "--output", self.root / "y.html")
        self.assertEqual(code, 2)
        self.assertIn("--data-dir supplies page settings", err)
        code, _, err = run_cli(render_page, "--example", "landing", "--json")
        self.assertEqual((code, err.strip().splitlines()[-1]), (2, "render_page.py: error: --json requires --list"))
        code, _, err = run_cli(render_site, "--json", "--output-dir", self.root / "s")
        self.assertEqual(code, 2)
        self.assertIn("--json requires --list-themes", err)


class SiteIdentityTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)

    def export(self, name, **kwargs):
        site = self.root / name
        render_site.export_site(
            SITE_BRIEF, site, pages=[{"template": "landing"}, {"template": "dashboard"}],
            not_found={}, maintenance={}, **kwargs,
        )
        return site

    @staticmethod
    def files(site):
        return {path.relative_to(site).as_posix(): path.read_bytes() for path in site.rglob("*") if path.is_file()}

    def test_default_theme_exports_the_same_bytes_as_no_theme(self):
        for extra in ({}, {"themes": {}}, {"brand": {"name": "Acme"}, "layout": {}}):
            with self.subTest(extra=sorted(extra)):
                plain = self.files(self.export("plain-" + str(len(extra)), **extra))
                default = self.files(self.export("default-" + str(len(extra)), design_theme="boring-default", **extra))
                self.assertEqual(plain, default)
                self.assertNotIn("assets/design-theme.css", plain)
                self.assertTrue(all(b"@layer" not in data for data in plain.values()))

    def test_unknown_site_theme_is_a_clear_error_and_creates_nothing(self):
        with self.assertRaisesRegex(ValueError, r"Site design_theme: Unknown design theme 'nope'.*boring-default"):
            self.export("bad", design_theme="nope")
        self.assertFalse((self.root / "bad").exists())


class ThemedSiteTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)

    def export(self, name="site", **kwargs):
        site = self.root / name
        with patched_themes():
            render_site.export_site(
                SITE_BRIEF, site, pages=kwargs.pop("pages", [{"template": "landing"}, {"template": "dashboard"}]),
                design_theme="trial", **kwargs,
            )
        return site

    @staticmethod
    def text(site, relative):
        return (site / relative).read_text(encoding="utf-8")

    def test_shared_stylesheets_are_layered_and_the_theme_has_its_own_file(self):
        site = self.export(not_found={}, style_source=StyleSource())
        for name in ("assets/base.css", "assets/interaction.css", "index.css", "pages/landing/page.css"):
            with self.subTest(file=name):
                css = self.text(site, name)
                self.assertTrue(css.startswith(f"@layer {THEME_BASE_LAYER}, {THEME_LAYER};\n@layer {THEME_BASE_LAYER} {{\n"))
                self.assertTrue(css.rstrip().endswith("}"))
        theme = self.text(site, "assets/design-theme.css")
        self.assertTrue(theme.startswith(f"@layer {THEME_BASE_LAYER}, {THEME_LAYER};\n@layer {THEME_LAYER} {{"))
        self.assertIn("--color-background: #FBF7F0;", theme)
        self.assertNotIn(f"@layer {THEME_BASE_LAYER} {{", theme)
        managed = self.text(site, "assets/theme.css")
        first, second = managed.split("\n")[:2]
        self.assertTrue(first.startswith("/* uipro-site-theme: "))
        self.assertEqual(second, f"@layer {THEME_BASE_LAYER}, {THEME_LAYER};")
        self.assertNotIn("--color-primary: #7A2E1D", managed, "theme.css keeps the design-system palette")

    def test_author_style_files_stay_unlayered(self):
        site = self.export(style_source=StyleSource())
        self.assertEqual(self.text(site, "assets/site.css"), ".site-author { color: inherit; }")
        self.assertEqual(self.text(site, "pages/landing/extra.css"), ".page-author { color: inherit; }")

    def test_pages_carry_the_attribute_and_link_the_theme_between_base_and_author_css(self):
        site = self.export(style_source=StyleSource())
        for relative in ("index.html", "pages/landing/index.html", "pages/dashboard/index.html"):
            with self.subTest(page=relative):
                html = self.text(site, relative)
                self.assertIn('data-design-theme="trial"', html.split("<head>")[0])
                links = re.findall(r'<link rel="stylesheet" href="([^"]+)">', html)
                names = [Path(link).name for link in links]
                self.assertEqual(names[:4], ["base.css", "theme.css", "interaction.css", "design-theme.css"])
                self.assertEqual(names[4], "site.css")
                self.assertNotIn("@layer", html, "linked stylesheets carry the layers, not the page")

    def test_special_pages_keep_the_default_look_and_still_render(self):
        site = self.export(not_found={}, maintenance={})
        for relative in ("404.html", "maintenance.html"):
            html = self.text(site, relative)
            self.assertNotIn("design-theme", html)
        self.assertTrue(self.text(site, "404.css"))
        self.assertNotIn("@layer", self.text(site, "404.css"))

    def test_dual_site_emits_both_palettes_under_the_mode_switch_selectors(self):
        site = self.export(themes={"default": "dark"})
        theme = self.text(site, "assets/design-theme.css")
        scope = '[data-design-theme="trial"]'
        self.assertIn(f':root[data-uipro-theme="light"]{scope} {{', theme)
        self.assertIn(f':root[data-uipro-theme="dark"]{scope}, :root:not([data-uipro-theme]){scope} {{', theme)
        self.assertIn("--color-background: #16120E;", theme)
        self.assertIn("--color-background: #FBF7F0;", theme)
        self.assertTrue(self.text(site, "assets/theme-switch.js"))
        managed = self.text(site, "assets/theme.css")
        self.assertIn("/* uipro-site-mode: light */", managed)

    def test_pages_own_color_override_stays_unlayered_after_the_page_styles(self):
        site = self.export(
            themes={}, pages=[{"template": "landing", "themes": {"dark": {"brand_colors": ["#0E7490"]}}}],
        )
        css = self.text(site, "pages/landing/page.css")
        self.assertEqual(brace_depth_at(css, ':root[data-uipro-theme="dark"]'), 0)
        self.assertGreater(css.index(':root[data-uipro-theme="dark"]'), css.index("Generated page styles"))

    def page_colors(self, name, page_themes, *, mode="dark", site_themes=None):
        """The color tokens a page's own ``themes`` option sets for a mode; None when it adds no rule."""
        site = self.export(
            name, themes=site_themes or {}, pages=[{"template": "landing", "slug": "page", "themes": page_themes}],
        )
        rule = re.search(rf':root\[data-uipro-theme="{mode}"\][^{{]*\{{([^}}]*)\}}', self.text(site, "pages/page/page.css"))
        return None if rule is None else dict(re.findall(r"(--color-[\w-]+): ([^;]+);", rule.group(1)))

    def test_a_pages_brand_seed_replaces_only_the_roles_it_sets(self):
        colors = self.page_colors("accent", {"dark": {"brand_colors": ["accent=#FF8800"]}})
        self.assertEqual(colors["--color-accent"], "#FF8800")
        self.assertEqual(set(colors), {"--color-accent", "--color-on-accent"})
        colors = self.page_colors("primary", {"dark": {"brand_colors": ["#38BDF8"]}})
        self.assertEqual(colors["--color-primary"], "#38BDF8")
        self.assertEqual(colors["--color-outline-text"], "var(--color-primary)")
        self.assertLessEqual(
            set(colors), {"--color-primary", "--color-on-primary", "--color-ring", "--color-outline-text"},
        )

    def test_a_pages_brand_seed_that_does_not_read_on_the_theme_changes_nothing(self):
        self.assertIsNone(self.page_colors("unreadable", {"dark": {"brand_colors": ["accent=#1F1A14"]}}))

    def test_a_pages_brand_seeds_replace_the_sites_seeds_for_their_roles(self):
        site_themes = {"dark": {"brand_colors": ["accent=#FF8800"]}}
        for name, seeds in (("dropped", []), ("unreadable", ["accent=#1F1A14"])):
            with self.subTest(seeds=seeds):
                colors = self.page_colors(name, {"dark": {"brand_colors": seeds}}, site_themes=site_themes)
                self.assertEqual(
                    colors, {"--color-accent": DARK["accent"], "--color-on-accent": DARK["on_accent"]},
                )

    def test_a_pages_palette_id_replaces_the_whole_theme_palette(self):
        colors = self.page_colors(
            "palette", {"light": {"brand_colors": ["#2563EB"], "palette_id": "generated-deeper"}}, mode="light",
        )
        self.assertEqual(set(colors), {*themes.PALETTE_VARS, "--color-outline-text"})
        self.assertNotEqual(colors["--color-background"], LIGHT["background"])

    def test_a_pages_palette_id_leaves_print_to_the_theme(self):
        # Its rules stand outside the layers, where they would beat the theme's print reset: a dark page would print dark.
        site = self.export("printed", themes={"default": "dark"}, pages=[
            {"template": "landing", "slug": "page", "themes": {"dark": {"palette_id": "generated-deeper"}}},
        ])
        css = self.text(site, "pages/page/page.css")
        placed = [
            (prelude, body.count("--color-background:")) for prelude, body in themes._split_blocks(css)
            if body and "--color-background:" in body
        ]
        self.assertEqual(placed, [("@media not print", 2)], "one rule for the mode and one for the system setting")
        self.assertEqual(css.count("{"), css.count("}"))

    def test_brand_icon_takes_its_colors_from_the_theme(self):
        site = self.export(brand={"name": "Acme"})
        self.assertIn("#7A2E1D", self.text(site, "assets/brand.svg").upper())
        site = self.export("dual", brand={"name": "Acme"}, themes={})
        icon = self.text(site, "assets/brand.svg").upper()
        self.assertIn("#7A2E1D", icon)
        self.assertIn("#E8A87C", icon)

    def test_apply_theme_refuses_a_themed_site(self):
        for name, extra in (("single", {}), ("dual", {"themes": {}})):
            with self.subTest(site=name):
                site = self.export(name, **extra)
                before = (site / "assets" / "theme.css").read_bytes()
                with self.assertRaisesRegex(ValueError, "exported with a design theme"):
                    apply_site_theme(site, brand_colors=["#0F5B8C"])
                self.assertEqual((site / "assets" / "theme.css").read_bytes(), before)

    def test_apply_theme_recolors_a_site_with_only_a_decoration_set(self):
        for name, extra in (("single", {}), ("dual", {"themes": {}})):
            with self.subTest(site=name):
                site, plain = self.root / name, self.root / f"plain-{name}"
                for path, options in ((site, {"decoration_set": "quiet"}), (plain, {})):
                    render_site.export_site(SITE_BRIEF, path, pages=[{"template": "landing"}], **options, **extra)
                    apply_site_theme(path, brand_colors=["#0F5B8C"])
                css = self.text(site, "assets/theme.css")
                self.assertIn("--color-primary: #0F5B8C;", css)
                self.assertEqual(css, self.text(plain, "assets/theme.css"))
                self.assertIn(f"@layer {THEME_LAYER} {{", self.text(site, "assets/design-theme.css"))

    def test_apply_theme_still_works_on_a_plain_site(self):
        site = self.root / "plain"
        render_site.export_site(SITE_BRIEF, site, pages=[{"template": "landing"}])
        apply_site_theme(site, brand_colors=["#0F5B8C"])
        self.assertIn("#0F5B8C", (site / "assets" / "theme.css").read_text(encoding="utf-8").upper())

    def test_site_plan_and_data_folder_accept_design_theme(self):
        plan = self.root / "plan.json"
        plan.write_text(json.dumps({"pages": [{"template": "landing"}], "design_theme": "trial"}), encoding="utf-8")
        with patched_themes():
            options = render_site.load_site_plan(plan)
            site = self.root / "from-plan"
            render_site.export_site(SITE_BRIEF, site, **options)
            self.assertEqual(options["design_theme"], "trial")
            self.assertIn("data-design-theme", self.text(site, "index.html"))
            plan.write_text(json.dumps({"pages": [{"template": "landing"}], "design_theme": "nope"}), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Site design_theme: Unknown design theme"):
                render_site.load_site_plan(plan)

    def test_a_site_data_folder_takes_design_theme_from_config_json(self):
        source = self.root / "data"
        source.mkdir()
        (source / "config.json").write_text(json.dumps({
            "brief": SITE_BRIEF, "pages": [{"template": "landing"}], "design_theme": "trial",
        }), encoding="utf-8")
        (source / "content.json").write_text(json.dumps({"pages": {}}), encoding="utf-8")
        with patched_themes():
            render_site.export_site_data(source, self.root / "from-data")
            self.assertTrue((self.root / "from-data" / "assets" / "design-theme.css").is_file())
            (source / "config.json").write_text(json.dumps({
                "brief": SITE_BRIEF, "pages": [{"template": "landing"}], "design_theme": "nope",
            }), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Site design_theme: Unknown design theme 'nope'"):
                render_site.export_site_data(source, self.root / "bad-data")

    def test_site_cli_flag_and_errors(self):
        with patched_themes():
            code, _, err = run_cli(render_site, SITE_BRIEF, "--layout", "landing", "--design-theme", "trial",
                                   "--output-dir", self.root / "cli")
            self.assertEqual((code, err), (0, ""))
            code, _, err = run_cli(render_site, SITE_BRIEF, "--layout", "landing", "--design-theme", "nope",
                                   "--output-dir", self.root / "cli-bad")
            code_apply, _, err_apply = run_cli(render_site, "--apply-theme", "--output-dir", self.root / "cli",
                                               "--design-theme", "trial")
        self.assertIn("data-design-theme", self.text(self.root / "cli", "index.html"))
        self.assertEqual(code, 2)
        self.assertIn("Known themes", err)
        self.assertFalse((self.root / "cli-bad").exists())
        self.assertEqual(code_apply, 2)
        self.assertIn("--apply-theme accepts", err_apply)
        code, _, err = run_cli(render_site, "--list-themes", "--design-theme", "trial")
        self.assertEqual(code, 2)
        self.assertIn("--list-themes does not accept site options", err)
        code, _, err = run_cli(render_site, SITE_BRIEF)
        self.assertEqual((code, err.strip().splitlines()[-1]),
                         (2, "render_site.py: error: the following arguments are required: --output-dir"))


STEPS_H2 = '[data-section-kind="steps"] h2'
REALISTIC_TARGETS = (
    "main section > h2", STEPS_H2, '[data-section-kind="table"] h2', "nav a", "main figure", "main h1",
    ".site-layout-header", ".site-layout-footer", "main li", "main p", "main a.btn", "body > header",
    "main :is(h2, h3)", "main article > h3", "footer a", "main table td", "main blockquote p",
)


def unscoped(selector, theme_id):
    """A theme-CSS selector without its scope, so it can match unthemed markup."""
    return selector.replace(f'[data-design-theme="{theme_id}"]', "").strip()


class SlotModelTests(unittest.TestCase):
    """The committed slot model equals what ``template_selectors`` measures on the whole template library."""

    @classmethod
    def setUpClass(cls):
        cls.measure = template_selectors.Measure(themes.THEME_SLOTS)
        for _, _, document in corpus_documents():
            cls.measure.add(document, themes.THEME_SLOTS)

    def test_every_slot_has_tags_and_matched_somewhere(self):
        self.assertEqual(set(themes.SLOT_TAGS), set(themes.THEME_SLOTS))
        for name in themes.THEME_SLOTS:
            with self.subTest(slot=name):
                self.assertGreater(self.measure.pages[name], 0)

    def test_slot_tags_are_the_tags_a_slot_names_or_else_the_tags_it_matched(self):
        for name, selector in themes.THEME_SLOTS.items():
            with self.subTest(slot=name):
                named = template_selectors.subject_tags(selector)
                expected = named if named is not None else frozenset(self.measure.tags[name])
                self.assertEqual(themes.SLOT_TAGS[name], expected)
                self.assertLessEqual(self.measure.tags[name], themes.SLOT_TAGS[name])

    def test_slot_overlaps_are_exactly_the_measured_ones(self):
        measured = {frozenset(pair) for pair in self.measure.overlaps}
        self.assertEqual(set(themes.SLOT_OVERLAPS), measured)
        self.assertTrue(all(len(pair) == 2 and pair <= set(themes.THEME_SLOTS) for pair in themes.SLOT_OVERLAPS))

    def test_slot_nests_are_exactly_the_measured_ones(self):
        measured = {frozenset(pair) for pair in self.measure.nests}
        self.assertEqual(set(themes.SLOT_NESTS), measured)
        self.assertTrue(all(pair <= set(themes.THEME_SLOTS) for pair in themes.SLOT_NESTS))

    def test_the_measurement_has_teeth(self):
        self.assertIn(frozenset({"hero", "section"}), themes.SLOT_OVERLAPS)
        self.assertIn(frozenset({"section"}), themes.SLOT_NESTS)
        self.assertNotIn(frozenset({"card", "footer"}), themes.SLOT_OVERLAPS)


class TargetModelTests(unittest.TestCase):
    def test_slots_use_the_measured_model(self):
        self.assertTrue(themes.targets_may_overlap("hero", "section"))
        self.assertTrue(themes.targets_may_overlap("section", "hero"))
        self.assertTrue(themes.targets_may_overlap("card", "card"), "a slot overlaps itself")
        self.assertFalse(themes.targets_may_overlap("card", "footer"))
        self.assertFalse(themes.targets_may_overlap("heading", "hero"))
        self.assertTrue(themes.targets_may_nest("heading", "hero"))
        self.assertTrue(themes.targets_may_nest("section", "section"))
        self.assertTrue(themes.targets_may_nest("hero", "section"), "overlapping slots count as nested")
        self.assertFalse(themes.targets_may_nest("card", "hero"))

    def test_a_selector_written_like_a_slot_is_that_slot(self):
        self.assertEqual(themes.target_slot("card"), "card")
        self.assertEqual(themes.target_slot("main table"), "table")
        self.assertEqual(themes.target_slot(":is(main table)"), "table")
        self.assertEqual(themes.target_slot('[data-design-theme="x"] :is(main :is(figure, picture))'), "figure")
        self.assertIsNone(themes.target_slot("main figure"))
        self.assertIsNone(themes.target_slot("main section > h2"))

    def test_literal_selectors_are_judged_from_their_subject(self):
        self.assertEqual(themes.target_tags("main section > h2"), frozenset({"h2"}))
        self.assertEqual(themes.target_tags("heading"), themes.SLOT_TAGS["heading"])
        self.assertIsNone(themes.target_tags(".site-layout-header"))
        self.assertFalse(themes.targets_may_overlap("main h1", "main section > h2"))
        self.assertFalse(themes.targets_may_overlap("nav a", "main figure"))
        self.assertTrue(themes.targets_may_overlap("main section > h2", STEPS_H2))
        self.assertTrue(themes.targets_may_overlap("main section > h2", "heading"))
        self.assertTrue(themes.targets_may_overlap(STEPS_H2, "heading"))
        self.assertTrue(themes.targets_may_overlap(".site-layout-header", "hero"), "a tagless selector may match anything")
        self.assertFalse(themes.targets_may_overlap("main figure", "card"))

    def test_provable_contradictions_separate_targets(self):
        self.assertFalse(themes.targets_may_overlap('h2[data-section-kind="steps"]', 'h2[data-section-kind="table"]'))
        self.assertTrue(
            themes.targets_may_overlap(STEPS_H2, '[data-section-kind="table"] h2'),
            "the attributes are on ancestors, and a steps section can sit inside a table section",
        )
        self.assertFalse(themes.targets_may_overlap("main a.btn", "main a:not(.btn)"))
        self.assertFalse(themes.targets_may_overlap("main a.btn", "link"), "the link slot excludes .btn")
        self.assertTrue(themes.targets_may_overlap("main a.other", "link"))
        self.assertTrue(themes.targets_may_overlap('[data-x="1"] h2', '[data-y="2"] h2'))

    def test_an_unparseable_selector_overlaps_everything(self):
        self.assertTrue(themes.targets_may_overlap("main >", "nav a"))
        self.assertTrue(themes.targets_may_overlap("nav a", "main >"))
        self.assertIsNone(themes.target_tags("main >"))

    def test_nesting_of_literals_is_assumed(self):
        self.assertTrue(themes.targets_may_nest("main section > h2", "card"))

    def test_the_element_kind_names_the_shared_tags(self):
        self.assertEqual(themes.element_kind("main section > h2", STEPS_H2), "the same <h2> elements")
        self.assertEqual(themes.element_kind("hero", "section"), "the same <section> elements")
        self.assertEqual(themes.element_kind("main :is(h2, h3)", "heading"), "the same <h2>, <h3> elements")
        self.assertEqual(themes.element_kind(".a", ".b"), "the same elements matching '.b'")
        self.assertEqual(themes.element_kind(".a", "main h2"), "the same <h2> elements")
        self.assertEqual(themes.element_kind("heading", "heading"), "the same <h1>, <h2>, <h3>, <h4> elements")

    def test_the_element_kind_always_names_something(self):
        targets = ("heading", "hero", "card", "stat", "button", ".x", "main section > h2", "*", ":is(a, b)",
                   "main :is(h1, h2, h3, h4, h5, h6, p, li)")
        for first in targets:
            for second in targets:
                with self.subTest(first=first, second=second):
                    kind = themes.element_kind(first, second)
                    self.assertNotEqual(kind, "the same elements")
                    self.assertRegex(kind, r"^the same (<[a-z0-9]+>|elements matching ')")
        self.assertTrue(themes.element_kind("main :is(h1, h2, h3, h4, h5, h6, p, li)", "heading").endswith("elements"))

    def test_proven_overlaps_are_the_same_target_two_overlapping_slots_or_one_that_covers_the_other(self):
        self.assertTrue(themes.targets_overlap_proven("hero", "hero"))
        self.assertTrue(themes.targets_overlap_proven("hero", "section"), "measured: some sections are heroes")
        self.assertTrue(themes.targets_overlap_proven("main figure", "main  figure"), "spacing does not matter")
        self.assertTrue(themes.targets_overlap_proven("main table", "table"), "a selector written as a slot is the slot")
        self.assertTrue(themes.targets_overlap_proven("heading", "main section > h2"), "the slot covers the selector")
        self.assertTrue(themes.targets_overlap_proven("main section > h2", "heading"))
        self.assertTrue(themes.targets_overlap_proven("main h2", "main section > h2"))
        self.assertTrue(themes.targets_overlap_proven(".card", "article.card"))
        self.assertTrue(themes.targets_overlap_proven("a, b", "b"), "a list covers each of its parts")
        self.assertTrue(themes.targets_overlap_proven("h2", "main h2"), "every main h2 is an h2")
        # Likely, but not proven: left to the rendered page.
        self.assertFalse(themes.targets_overlap_proven("main section > h2", STEPS_H2))
        self.assertFalse(themes.targets_overlap_proven(".workspace-heading", "main section > h2"))
        self.assertFalse(themes.targets_overlap_proven(".workspace-heading", "hero"))
        self.assertFalse(themes.targets_overlap_proven(".x-hero", "hero"))
        self.assertFalse(themes.targets_overlap_proven("card", "figure"))
        self.assertFalse(themes.targets_overlap_proven("main >", "nav a"), "an unreadable selector proves nothing")
        # ...and the cautious answer never says no to what is merely unproven.
        for first, second in ((STEPS_H2, "main section > h2"), (".workspace-heading", "main section > h2"),
                              (".x-hero", "hero")):
            self.assertTrue(themes.targets_may_overlap(first, second))

    def test_first_of_a_selector_is_a_part_of_it_and_never_proven_to_overlap_anything_else(self):
        first = themes.first_of("main section > h2")
        self.assertTrue(first.startswith(":is(main section > h2):not(:is(main section > h2) *, "))
        self.assertEqual(themes.first_of_base(first), "main section > h2")
        self.assertIsNone(themes.first_of_base("main section > h2"))
        self.assertIsNone(themes.first_of_base(":is(a):not(b)"))
        self.assertEqual(themes.first_of_base(themes.first_of(themes.THEME_SLOTS["hero"])), " ".join(themes.THEME_SLOTS["hero"].split()))
        self.assertEqual(themes.target_tags(first), frozenset({"h2"}))
        self.assertTrue(themes.targets_may_overlap(first, "heading"))
        self.assertFalse(themes.targets_may_overlap(first, "footer"))
        self.assertFalse(themes.targets_may_overlap(themes.first_of("card"), themes.first_of("footer")))
        self.assertTrue(themes.targets_may_overlap(themes.first_of("hero"), "section"), "hero and section overlap")
        self.assertFalse(themes.targets_may_overlap(themes.first_of(themes.THEME_SLOTS["hero"]), "stat"),
                         "a slot against a slot is the measured answer, not the shared div tag")
        self.assertTrue(themes.targets_may_nest(themes.first_of(themes.THEME_SLOTS["heading"]), "hero"))
        self.assertFalse(themes.targets_overlap_proven(first, "heading"))
        self.assertTrue(themes.targets_overlap_proven(first, first))

    def test_first_of_selects_exactly_the_first_match_in_document_order(self):
        document = template_selectors.parse_html(
            "<main><div><section id=a><section id=b><h2 id=h1>x</h2></section></section></div>"
            "<div><p><section id=c><h2 id=h2>y</h2></section></p><section id=d><h2 id=h3>z</h2></section></div>"
            "<section id=e></section><aside><section id=f></section></aside></main>"
            "<footer><section id=g></section></footer>"
        )
        for selector in ("main section", "section", "main section > h2", "main h2", "h2", "main > section",
                         "aside section", "footer section", "nav a", "main :is(section, h2)", "div > section"):
            with self.subTest(selector):
                everything = document.select(selector)
                chosen = document.select(themes.first_of(selector))
                self.assertEqual([node.uid for node in chosen], [node.uid for node in everything[:1]])
        self.assertEqual([node.attrs["id"] for node in document.select(themes.first_of("main section"))], ["a"])
        self.assertEqual([node.attrs["id"] for node in document.select(themes.first_of("main > section"))], ["e"])
        self.assertEqual([node.attrs["id"] for node in document.select(themes.first_of("footer section"))], ["g"])


class TargetSoundnessTests(unittest.TestCase):
    """If one real element matches two targets, the model must say they may overlap (never a false 'no')."""

    def targets(self):
        slots = list(themes.THEME_SLOTS)
        literals = set(REALISTIC_TARGETS)
        for theme in themes.list_themes():
            literals.update(target for _, target in theme.decorations if target not in themes.THEME_SLOTS)
            literals.update(unscoped(selector, theme.id) for selector, _ in themes.css_claims(theme.css))
        for item in template_decoration_sets.list_sets():
            literals.update(wish.target for wish in item.wishes if wish.target)
        return slots + sorted(literal for literal in literals if template_selectors.split_list(literal) is not None)

    def test_two_targets_that_share_a_real_element_may_overlap(self):
        targets = self.targets()
        parsed = {target: template_selectors.parse(themes.THEME_SLOTS.get(target, target)) for target in targets}
        seen = set()
        shared_elements = 0
        covered = [(a, b) for a in targets for b in targets
                   if a != b and template_selectors.covers(parsed[a], parsed[b])]
        violations = set()
        for _, name, document in corpus_documents():
            matched = {}
            for target in targets:
                nodes = document.select(parsed[target])
                if nodes:
                    matched[target] = {node.uid for node in nodes}
            for general, specific in covered:
                # A selector that covers another selects everything the other does, on every page.
                if matched.get(specific, set()) - matched.get(general, set()):
                    violations.add((general, specific))
            names = sorted(matched)
            for index, first in enumerate(names):
                for second in names[index + 1:]:
                    if matched[first] & matched[second]:
                        seen.add((first, second))
        for first, second in sorted(seen):
            shared_elements += 1
            with self.subTest(first=first[:60], second=second[:60]):
                self.assertTrue(themes.targets_may_overlap(first, second))
                self.assertTrue(themes.targets_may_overlap(second, first))
        self.assertGreater(shared_elements, 40, "the corpus must exercise many real overlaps")
        self.assertEqual(violations, set(), "covers() claimed a containment that real markup breaks")
        self.assertGreater(len(covered), 8, "the targets must exercise covers()")
        for first in targets:
            for second in targets:
                if themes.targets_overlap_proven(first, second):
                    self.assertTrue(themes.targets_may_overlap(first, second), (first, second))

    def test_the_model_does_say_no_for_targets_that_cannot_share_an_element(self):
        targets = self.targets()
        refused = sum(
            1 for index, first in enumerate(targets) for second in targets[index + 1:]
            if not themes.targets_may_overlap(first, second)
        )
        self.assertGreater(refused, 100, "a model that answers yes to everything proves nothing")


class ConflictCheckTests(unittest.TestCase):
    def atelier_with(self, *pairs):
        import template_theme_atelier as atelier

        return dataclasses.replace(atelier.THEME, decorations=atelier.THEME.decorations + pairs)

    def trial_with(self, *pairs):
        return trial_theme(decorations=pairs)

    def conflicts(self, theme):
        return [problem for problem in themes.check_theme(theme) if "both use" in problem]

    def test_the_registered_themes_still_pass(self):
        for theme in themes.list_themes():
            with self.subTest(theme=theme.id):
                self.assertEqual(themes.check_theme(theme) if theme.id != themes.DEFAULT_THEME else [], [])

    def test_a_decoration_on_a_different_selector_that_covers_the_same_element_is_a_conflict(self):
        # heading-rule sits on `main section > h2` and uses ::before and ::after; star-doodles uses ::after.
        # `main h2` covers `main section > h2`: every title the first selects, the second selects too.
        problems = themes.check_theme(self.atelier_with(("star-doodles", "main h2")))
        self.assertEqual(len(problems), 1, problems)
        message = problems[0]
        self.assertTrue(message.startswith("atelier: decorations 'heading-rule' (on 'main section > h2') and "
                                           "'star-doodles' (on 'main h2') both use ::after "))
        self.assertIn("on the same <h2> elements", message)
        self.assertIn("On one element, ::after can carry only one decoration, so one of the two would never show", message)
        self.assertIn("Instead:", message)
        self.assertIn("replace 'star-doodles' with a decoration that uses none of ::after and ::before there", message)
        self.assertIn("or remove one of the two", message)
        self.assertNotIn("move 'star-doodles'", message, "star-doodles suits only headings, so no other slot is offered")

    def test_the_alternatives_in_the_message_really_are_conflict_free(self):
        message = themes.check_theme(self.atelier_with(("star-doodles", "main h2")))[0]
        offered = re.search(r"uses none of [^(]*\(([^)]*)\)", message).group(1)
        names = re.findall(r"'([a-z0-9-]+)'", offered)
        self.assertTrue(1 <= len(names) <= 3, names)
        known = template_decorations.decorations()
        for name in names:
            with self.subTest(alternative=name):
                self.assertIn("heading", known[name].targets)
                self.assertEqual(themes.check_theme(self.atelier_with((name, "main h2"))), [])

    def test_the_message_offers_other_slots_where_the_decoration_fits(self):
        # `ornament-rule` suits section, hero, card and footer. On a trial theme with `fade-rule` (background) on
        # section, ornament-rule (::after) does not conflict; give it the same ::after as `asterism` on hero.
        problems = self.conflicts(self.trial_with(("asterism", "hero"), ("ornament-rule", "hero")))
        self.assertEqual(len(problems), 1)
        self.assertIn("decorations 'asterism' and 'ornament-rule' both use ::after on 'hero'", problems[0])
        self.assertIn("(the same <header>, <section> elements)", problems[0])
        self.assertIn("move 'ornament-rule' to another slot where its channels are free ('card' or 'footer')", problems[0])

    def test_two_shared_channels_are_both_named(self):
        problems = self.conflicts(self.trial_with(("ribbon-banner", "heading"), ("laurel-sprig", "main h2")))
        self.assertEqual(len(problems), 1, problems)
        self.assertIn("both use ::before and ::after on the same <h2> elements", problems[0])
        self.assertIn("each of ::before and ::after can carry only one decoration", problems[0])

    def test_targets_that_cannot_share_an_element_do_not_conflict(self):
        pairs = (
            (("heading-rule", "main section > h2"), ("star-doodles", "main h1")),
            (("heading-rule", 'main h2[data-section-kind="steps"]'), ("star-doodles", 'main h2[data-section-kind="table"]')),
            (("quote-mark", "main a.btn"), ("bullet-ornaments", "main a:not(.btn)")),
            (("fade-rule", "card"), ("fade-rule", "footer")),
            (("dot-grid-fade", "page"), ("fade-rule", "section")),
        )
        for first, second in pairs:
            with self.subTest(first=first, second=second):
                self.assertEqual(self.conflicts(self.trial_with(first, second)), [])

    def test_slots_that_overlap_conflict_and_the_same_slot_does_too(self):
        self.assertTrue(self.conflicts(self.trial_with(("fade-rule", "hero"), ("dot-grid-fade", "section"))))
        self.assertTrue(self.conflicts(self.trial_with(("fade-rule", "hero"), ("dot-grid-fade", "hero"))))
        self.assertEqual(self.conflicts(self.trial_with(("fade-rule", "hero"), ("dot-grid-fade", ".x-hero"))), [],
                         "a tagless literal may reach a hero, but that is not proven: the page settles it")
        self.assertEqual(len(themes.uncertain_pairs((("fade-rule", "hero"), ("dot-grid-fade", ".x-hero")))), 1)

    def test_one_problem_is_reported_per_conflicting_pair(self):
        problems = self.conflicts(self.trial_with(
            ("fade-rule", "hero"), ("dot-grid-fade", "hero"), ("diagonal-hatch", "hero"),
        ))
        self.assertEqual(len(problems), 3)

    def test_a_target_that_does_not_parse_is_rejected(self):
        # An unclosed bracket makes a browser drop every later decoration and the theme's own CSS.
        for target in ("main :is(h2, h3", "main h2)", "main h2 >", "main [class='x", "2col", "main h2 ! x", "main |h2",
                       'main [class*=card"] h2', "main [class*=card'] h2", "main h2:lang([)", "main [data-x=a(b] h2",
                       "main [class='a\nb'] h2"):
            with self.subTest(target=target):
                problems = themes.check_theme(self.trial_with(("heading-rule", target)))
                self.assertEqual(len(problems), 1, problems)
                self.assertIn(f"decoration 'heading-rule': the target {target!r} does not parse as a selector", problems[0])
        self.assertEqual(themes.check_theme(self.trial_with(("heading-rule", "main :is(h2, h3)"))), [])

    def test_a_selector_that_does_not_parse_is_uncertain_and_selects_nothing_on_a_page(self):
        pairs = (("heading-rule", "main >"), ("star-doodles", "main h2"))
        self.assertEqual(self.conflicts(self.trial_with(*pairs)), [])
        self.assertIn("does not parse", themes.check_theme(self.trial_with(*pairs))[0])
        self.assertEqual(len(themes.uncertain_pairs(pairs)), 1)
        self.assertEqual(themes.rendered_conflicts(pairs, "<main><h2>t</h2></main>", "template 'x'"), [])

    def test_the_first_decoration_is_kept_and_the_later_one_is_moved(self):
        message = self.conflicts(self.trial_with(("fade-rule", "hero"), ("dot-grid-fade", "hero")))[0]
        self.assertIn("replace 'dot-grid-fade'", message)
        self.assertNotIn("replace 'fade-rule'", message)

    def test_the_old_wording_for_one_target_is_kept(self):
        problems = self.conflicts(self.trial_with(("fade-rule", "hero"), ("dot-grid-fade", "hero")))
        self.assertIn("both use background on 'hero'", problems[0])


class PaintedTargetTests(unittest.TestCase):
    """Some decorations paint an element below their target. Overlaps are judged on what is painted."""

    WINK = ("wink-dot-nav", "nav")
    PAGE = (
        "<header><nav><ul><li><a href='/'>Home</a></li></ul></nav></header>"
        "<main><nav><a href='/in'>Inside</a></nav><ul><li>One</li><li>Two</li></ul></main>"
    )

    def problems(self, *pairs):
        return themes.check_theme(trial_theme(decorations=pairs))

    def test_the_decorations_that_paint_below_their_target(self):
        below = {}
        for item in template_decorations.list_decorations():
            for channel in item.uses:
                painted = themes.painted_targets(item.id, channel, "X")
                if painted != ("X",):
                    below.setdefault(item.id, {})[channel] = painted
        markers = {"::before": ("X > li",)}
        steps = {"::before": ("X > li",), "::after": ("X > li:not(:last-child)",)}
        focus = ("X", "X :focus-visible")
        self.assertEqual(below, {
            "dotted-leader": {"background": ("X > li",)},
            "drop-cap": {"::first-letter": ("X > p:first-of-type",)},
            "bullet-ornaments": markers, "tick-bullets": markers, "manicule-bullets": markers,
            "tick-draw-list": markers, "bounce-bullet": markers,
            "step-circles": steps, "step-markers": steps,
            "footnote-marks": {"::marker": ("X > li",)},
            "passe-partout": {"box-shadow": ("X", "X > :is(img, picture, svg, video, canvas, iframe)")},
            "two-tone-focus": {"outline": focus, "box-shadow": focus},
            "wink-dot-nav": {"::after": ("X a",)},
        })

    def test_a_painted_target_is_a_selector_built_on_the_target(self):
        self.assertEqual(themes.painted_targets("wink-dot-nav", "::after", "nav"), ("nav a",))
        self.assertEqual(themes.painted_targets("tick-bullets", "::before", "ul.a, ol.b"), (":is(ul.a, ol.b) > li",))
        self.assertEqual(themes.painted_targets("passe-partout", "box-shadow", "figure")[0], "figure",
                         "the target keeps its slot name")
        self.assertEqual(themes.painted_targets("table-header-rule", "background@header", "table"), ("table",))
        self.assertEqual(themes.painted_targets("wink-dot-nav", "::after", "nav >"), ("nav >",))
        self.assertEqual(themes.painted_targets(None, "::after", "nav a"), ("nav a",))

    def test_a_clash_below_the_target_is_settled_on_the_page(self):
        for pairs in ((self.WINK, ("link-arrow", "link")), (("link-arrow", "link"), self.WINK)):
            with self.subTest(first=pairs[0][0]):
                self.assertEqual(self.problems(*pairs), [])
                self.assertEqual(themes.uncertain_pairs(pairs), ((0, 1, ("::after",)),))
                found = themes.rendered_conflicts(pairs, self.PAGE, "template 'probe'")
                self.assertEqual(len(found), 1, "one link of the page is both in a nav and in main")
                self.assertIn("both use ::after on a real element of template 'probe', for example <a> \"Inside\"", found[0])
                self.assertIn("uses none of ::after there", found[0])
                self.assertNotIn(":not(nav)", found[0], "a link is never a nav, so that would change nothing")
                self.assertEqual(themes.rendered_conflicts(pairs, self.PAGE.replace("<nav><a href='/in'>Inside</a></nav>", "")), [])

    def test_a_button_that_a_script_enables_can_hold_two_rings(self):
        # The markup shows the submit button of every catalog form as disabled, and the page script enables it.
        html = render_page.render_page("Habit Tracker", "account-recovery")
        page = template_selectors.parse_html(html)
        self.assertTrue(page.select(".catalog-form button[disabled]"))
        for button in ("button", "main button:not(:disabled)", "main button:enabled"):
            with self.subTest(button):
                (message,) = themes.rendered_conflicts((("two-tone-focus", "section"), ("tactile-press", button)), html)
                self.assertIn("catalog-button", message)

    def test_a_long_narrowing_is_offered_only_when_it_leaves_something(self):
        html = render_page.render_page("Habit Tracker", "account-recovery")
        page = template_selectors.parse_html(html)
        hero = themes.THEME_SLOTS["hero"]
        self.assertFalse(page.select(f"main header:not({hero})"))
        (message,) = themes.rendered_conflicts((("double-frame", "hero"), ("plate-label", "main header")), html)
        self.assertNotIn("narrow 'plate-label'", message)

    def test_narrowing_spares_the_elements_the_other_decoration_paints(self):
        pairs = (self.WINK, ("hop-arrow", "a[href]"))
        message = themes.rendered_conflicts(pairs, self.PAGE + "<p><a href='/out'>Out</a></p>")[0]
        self.assertIn("write 'a[href]:not(nav a)' for it", message)
        self.assertEqual(themes.rendered_conflicts((self.WINK, ("hop-arrow", "a[href]:not(nav a)")), self.PAGE), [])

    def test_a_proven_clash_below_the_target_is_rejected_at_registration(self):
        cases = (
            ((self.WINK, ("hop-arrow", "nav a")), "both use ::after on the same <a> elements"),
            ((("bullet-ornaments", "list"), ("quote-mark", "main li")), "both use ::before on the same <li> elements"),
            ((("bullet-ornaments", "list"), ("tick-draw-list", "list")), "both use ::before on 'list' (the same <li> elements)"),
            ((("step-circles", "list"), ("step-markers", "main ol")), "both use ::before and ::after on the same <li> elements"),
        )
        for pairs, phrase in cases:
            with self.subTest(pairs=pairs):
                problems = self.problems(*pairs)
                self.assertEqual(len(problems), 1, problems)
                self.assertIn(phrase, problems[0])

    def test_a_target_and_an_element_below_it_do_not_clash(self):
        for pairs in (
            (self.WINK, ("wiggle-link", "nav")),                          # nav a::after and nav::after
            (("bullet-ornaments", "list"), ("peek-eyes", "list")),        # li::before and ul::before
            (("dotted-leader", "list"), ("footnote-marks", "list")),      # li and ul backgrounds
            (self.WINK, ("hop-arrow", "button")),                         # no button stands in a nav (SLOT_NESTS)
        ):
            with self.subTest(pairs=pairs):
                self.assertEqual(self.problems(*pairs), [])
                self.assertEqual(themes.uncertain_pairs(pairs), ())

    def test_the_advice_does_not_offer_a_decoration_that_clashes_below_the_target(self):
        # dotted-leader paints the background of the items, which `fade-rule` already uses.
        message = self.problems(("quote-mark", "main li"), ("fade-rule", "main li"), ("tick-bullets", "list"))[0]
        self.assertIn("replace 'tick-bullets'", message)
        self.assertNotIn("dotted-leader", message)
        self.assertIn("footnote-marks", message)


class ChannelClaimTests(unittest.TestCase):
    def test_declarations_map_to_decoration_channels(self):
        cases = {
            ("background", "transparent"): {"background"},
            ("background-image", "none"): {"background"},
            ("background-size", "cover"): {"background"},
            ("background-color", "red"): set(),
            ("border", "0"): {"border"},
            ("border-block-start", "1px solid"): {"border"},
            ("border-color", "red"): {"border"},
            ("border-radius", "2px"): set(),
            ("border-start-start-radius", "2px"): set(),
            ("box-shadow", "none"): {"box-shadow"},
            ("outline", "2px solid"): {"outline"},
            ("outline-offset", "3px"): {"outline"},
            ("text-decoration-line", "underline"): {"text-decoration"},
            ("text-decoration", "none"): {"text-decoration"},
            ("mask-image", "none"): {"mask"},
            ("-webkit-mask", "none"): {"mask"},
            ("mask-size", "cover"): {"mask"},
            ("mask-image", "linear-gradient(#000, transparent)"): {"mask", "clip"},
            ("-webkit-mask", "radial-gradient(#000, transparent) 0 0 / 8px"): {"mask", "clip"},
            ("mask-border", "none"): {"mask"},
            ("margin-block", "0 1em"): {"margin-start", "margin-end"},
            ("margin-block-start", "1em"): {"margin-start"},
            ("margin-block-end", "1em"): {"margin-end"},
            ("margin-inline", "auto"): set(),
            ("overflow", "hidden"): {"clip"},
            ("overflow-x", "clip"): {"clip"},
            ("overflow", "visible"): set(),
            ("clip-path", "circle(50%)"): {"clip"},
            ("clip-path", "none"): set(),
            ("padding", "1rem"): set(),
            ("color", "red"): set(),
        }
        for (name, value), expected in cases.items():
            with self.subTest(name=name, value=value):
                self.assertEqual(themes.property_channels(name, value), expected)

    def test_css_claims_read_rules_pseudo_elements_and_media_but_not_print(self):
        css = (
            '[data-design-theme="t"] main h2 { margin-block: 0 1rem; color: inherit; }\n'
            '[data-design-theme="t"] main li::marker { color: red; }\n'
            '[data-design-theme="t"] nav a, [data-design-theme="t"] footer { text-decoration: none; border: 0; }\n'
            '@media (min-width: 40rem) { [data-design-theme="t"] main table { box-shadow: none; } }\n'
            '@media print { [data-design-theme="t"] main hr { border: 0; } }\n'
            '@keyframes t-rise { from { opacity: 0 } to { opacity: 1 } }\n'
            '[data-design-theme="t"] main p::selection { background: red; }\n'
            ':root[data-design-theme="t"] { --x: 1; }\n'
        )
        claims = {selector.replace('[data-design-theme="t"] ', ""): channels for selector, channels in themes.css_claims(css)}
        self.assertEqual(claims, {
            "main h2": frozenset({"margin-start", "margin-end"}),
            "main li::marker": frozenset({"::marker"}),
            "nav a": frozenset({"text-decoration", "border"}),
            "footer": frozenset({"text-decoration", "border"}),
            "main table": frozenset({"box-shadow"}),
        })

    def test_semicolons_inside_a_data_url_do_not_split_a_declaration(self):
        css = ('[data-design-theme="t"] main { padding: 1px; '
               'background-image: url("data:image/svg+xml,%3Csvg%3E;%3C/svg%3E"); color: red; }')
        self.assertEqual(themes.css_claims(css), (('[data-design-theme="t"] main', frozenset({"background"})),))

    def test_unbalanced_css_claims_nothing_because_it_cannot_register(self):
        css = '[data-design-theme="t"] main { border: 0; }\n[data-design-theme="t"] nav { border: 0;'
        self.assertEqual(themes.css_claims(css), ())
        self.assertTrue(any("unbalanced" in problem for problem in themes.css_problems(css, "t")))

    def test_a_headroom_decoration_needs_its_margin_and_an_unclipped_target(self):
        self.assertTrue(themes.has_headroom("peek-cat"))
        self.assertEqual(themes.placement_channels("peek-cat"), frozenset({"::before", "::after", "margin-start", "clip"}))
        self.assertIn("margin-end", themes.placement_channels("smiley-sticker"))
        self.assertNotIn("margin-start", themes.placement_channels("smiley-sticker"))
        self.assertFalse(themes.has_headroom("fade-rule"))
        self.assertEqual(themes.placement_channels("fade-rule"), frozenset({"background"}))
        headroom = [item.id for item in template_decorations.list_decorations() if themes.has_headroom(item.id)]
        self.assertGreaterEqual(len(headroom), 25)

    def test_an_edge_mask_clips_its_target_and_a_masked_pseudo_element_does_not(self):
        for decoration_id in ("wave-edge", "torn-edge", "pinked-edge", "stamp-perforation", "deckled-edge", "ticket-notch"):
            with self.subTest(decoration=decoration_id):
                self.assertTrue(themes.clips_target(decoration_id))
                self.assertFalse(themes.has_headroom(decoration_id), "it cuts the target, it does not stand above it")
        for decoration_id in ("wave-lines", "link-arrow", "fade-rule", "peek-cat"):
            with self.subTest(decoration=decoration_id):
                self.assertFalse(themes.clips_target(decoration_id))

    def test_atelier_claims_what_its_css_styles(self):
        import template_theme_atelier as atelier

        claims = themes.css_claims(atelier.THEME.css)
        by_slot = {}
        for selector, channels in claims:
            slot = themes.target_slot(selector)
            if slot:
                by_slot.setdefault(slot, set()).update(channels)
        self.assertTrue({"background", "border", "box-shadow"} <= by_slot["card"])
        self.assertIn("text-decoration", by_slot["link"])
        self.assertIn("border", by_slot["hero"])
        self.assertTrue(any(channels == {"::marker"} for _, channels in claims))
        self.assertTrue(any(channels == {"::before"} and "body::before" in selector for selector, channels in claims))


class LayerBytesTests(unittest.TestCase):
    def test_layer_bytes_is_the_widest_layer_of_a_theme(self):
        import template_theme_atelier as atelier

        design = render_page._page_design(BRIEF, "Budget")
        self.assertEqual(
            themes.layer_bytes(atelier.THEME),
            len(themes.theme_css("atelier", dual=True, design=design).encode("utf-8")),
        )
        look = themes.resolve_look("atelier", "joy")
        self.assertEqual(
            themes.layer_bytes(atelier.THEME, look.decorations),
            len(themes.theme_css("atelier", dual=True, design=design, look=look).encode("utf-8")),
        )

    def test_the_default_theme_with_decorations_is_sized_like_its_layer(self):
        default = themes.get_theme(themes.DEFAULT_THEME)
        look = themes.resolve_look(None, "quiet")
        design = render_page._page_design(BRIEF, "Budget")
        self.assertEqual(
            themes.layer_bytes(default, look.decorations),
            len(themes.theme_css(themes.DEFAULT_THEME, look=look, design=design, dual=True).encode("utf-8")),
        )
        self.assertEqual(themes.layer_bytes(default), len("/* design theme: boring-default */\n"))

    def test_a_theme_that_follows_the_design_keeps_a_reserve(self):
        stub = types.SimpleNamespace(
            design_typography_css=lambda design, *, scope=":root": f"{scope} {{ --from-design: 1; }}",
            TYPE_PRESETS={},
        )
        theme = trial_theme(typography="from-design")
        with mock.patch.dict(sys.modules, {"template_typography": stub}):
            plain = themes.layer_bytes(trial_theme(), design=None)
            sized = themes.layer_bytes(theme, design={"name": "x"})
        self.assertGreater(sized, plain + themes.FROM_DESIGN_RESERVE - 1)

    def test_the_reserve_covers_every_font_pairing(self):
        import template_typography

        def size(design):
            css = template_typography.design_typography_css(design, scope=themes.theme_scope("trial"))
            return len(css.encode("utf-8"))

        typical = size(themes._budget_design())
        with (SCRIPTS.parent / "data" / "typography.csv").open(encoding="utf-8", newline="") as handle:
            rows = list(csv.DictReader(handle))
        self.assertGreater(len(rows), 50)
        extra = {
            (row["Heading Font"], row["Body Font"]):
                size({"typography": {"heading": row["Heading Font"], "body": row["Body Font"]}}) - typical
            for row in rows
        }
        widest = max(extra, key=extra.get)
        self.assertLessEqual(extra[widest], themes.FROM_DESIGN_RESERVE, widest)


class ResolveLookTests(unittest.TestCase):
    def defaults_theme(self):
        return trial_theme(decoration_set="editorial", motion_profile="calm")

    def test_no_theme_and_nothing_else_is_no_layer(self):
        self.assertEqual(themes.resolve_look(), themes.Look(None, None, None, ()))
        self.assertEqual(themes.resolve_look("boring-default"), themes.Look(None, None, None, ()))
        self.assertEqual(themes.resolve_look(None, "none", "none"), themes.Look(None, None, None, ()))
        self.assertEqual(themes.resolve_look(None, "", ""), themes.Look(None, None, None, ()))

    def test_a_motion_profile_works_without_a_theme(self):
        self.assertEqual(themes.resolve_look(None, None, "calm"), themes.Look(None, None, "calm", ()))

    def test_a_set_without_a_theme_renders_on_the_default_theme(self):
        look = themes.resolve_look(None, "quiet")
        self.assertEqual((look.theme_id, look.decoration_set), (themes.DEFAULT_THEME, "quiet"))
        self.assertEqual(look.decorations, template_decoration_sets.place_set("quiet", None))
        self.assertEqual(themes.resolve_look("boring-default", "quiet"), look)

    def test_a_theme_default_applies_and_an_explicit_value_wins(self):
        with mock.patch.dict(themes.THEMES, {"trial": self.defaults_theme()}):
            default = themes.resolve_look("trial")
            self.assertEqual((default.decoration_set, default.motion_profile), ("editorial", "calm"))
            self.assertEqual(
                default.decorations, template_decoration_sets.place_set("editorial", themes.get_theme("trial"))
            )
            own = themes.resolve_look("trial", "quiet", "lively")
            self.assertEqual((own.decoration_set, own.motion_profile), ("quiet", "lively"))
            self.assertEqual(themes.resolve_look("trial", "", "").decoration_set, "editorial")

    def test_none_turns_a_default_off(self):
        with mock.patch.dict(themes.THEMES, {"trial": self.defaults_theme()}):
            off = themes.resolve_look("trial", "none", "none")
            self.assertEqual((off.theme_id, off.decoration_set, off.motion_profile), ("trial", None, None))
            self.assertEqual(off.decorations, themes.get_theme("trial").decorations)

    def test_the_theme_decorations_come_first_then_the_placed_pairs(self):
        theme = trial_theme(decorations=(("paper-grain", "page"),))
        with mock.patch.dict(themes.THEMES, {"trial": theme}):
            look = themes.resolve_look("trial", "quiet")
        self.assertEqual(look.decorations[0], ("paper-grain", "page"))
        self.assertEqual(look.decorations[1:], template_decoration_sets.place_set("quiet", theme))
        self.assertNotIn("dot-grid-fade", [item for item, _ in look.decorations], "the page background is taken")

    def test_errors_name_the_field_with_its_prefix(self):
        with self.assertRaisesRegex(ValueError, r"decoration_set: Unknown decoration set 'nope'.*quiet, editorial, joy"):
            themes.resolve_look(None, "nope")
        with self.assertRaisesRegex(ValueError, r"config.json.decoration_set: Unknown decoration set"):
            themes.resolve_look("atelier", "nope", prefix="config.json.")
        with self.assertRaisesRegex(ValueError, r"Site motion_profile: "):
            themes.resolve_look("atelier", None, "nope", prefix="Site ")
        with self.assertRaisesRegex(ValueError, r"config.json.design_theme: Unknown design theme"):
            themes.resolve_look("nope", prefix="config.json.")

    def test_the_default_set_and_profile_of_a_theme_must_exist(self):
        problems = themes.check_theme(trial_theme(decoration_set="nope", motion_profile="nope"))
        self.assertTrue(any("unknown default decoration set 'nope'" in problem for problem in problems), problems)
        self.assertTrue(any("unknown default motion profile 'nope'" in problem for problem in problems), problems)
        self.assertTrue(any("unknown material" in problem for problem in themes.check_theme(trial_theme(material="nope"))))

    def test_the_default_theme_keeps_no_set_profile_or_material(self):
        default = themes.get_theme(themes.DEFAULT_THEME)
        self.assertEqual((default.material, default.decoration_set, default.motion_profile), ("paper", None, None))
        broken = dataclasses.replace(default, decoration_set="quiet")
        self.assertTrue(any("boring-default must keep" in problem for problem in themes.check_theme(broken)))

    def test_a_look_belongs_to_one_theme(self):
        look = themes.resolve_look("atelier", "none", "none")
        with mock.patch.dict(themes.THEMES, {"trial": trial_theme()}):
            with self.assertRaisesRegex(ValueError, "belongs to theme 'atelier'"):
                themes.theme_css("trial", look=look)


class DerivedThemeCase(unittest.TestCase):
    """Helpers for tests that register a theme derived from atelier. It has no tests of its own."""

    def derived(self, theme_id, *, extra=(), drop=()):
        """A theme derived from atelier, the way a custom theme is: its own id and scope, atelier's rules."""
        import template_theme_atelier as atelier

        base = atelier.THEME
        old_scope, new_scope = '[data-design-theme="atelier"]', f'[data-design-theme="{theme_id}"]'
        return dataclasses.replace(
            base, id=theme_id, name="Derived", summary="Atelier with changes made by a test.",
            css=base.css.replace(old_scope, new_scope),
            decorations=tuple(pair for pair in base.decorations if pair[0] not in drop) + tuple(extra),
        )

    def register(self, theme):
        patcher = mock.patch.dict(themes.THEMES)
        patcher.start()
        self.addCleanup(patcher.stop)
        themes.register_theme(theme)
        return theme


class RenderTimeConflictTests(DerivedThemeCase):
    """Targets that may overlap but are not proven to are settled on the rendered page."""

    def test_the_star_doodles_case_registers_and_fails_on_the_page_where_it_really_clashes(self):
        # heading-rule is on `main section > h2` (::before, ::after); star-doodles (::after) is on the h2 of a steps
        # section. Neither selector covers the other, so registration cannot prove the clash.
        theme = self.register(self.derived("doodle-probe", extra=(("star-doodles", STEPS_H2),)))
        self.assertEqual(themes.check_theme(theme), [])
        self.assertEqual(themes.uncertain_pairs(theme.decorations), ((2, 7, ("::after",)),))
        with self.assertRaises(ValueError) as caught:
            render_page.render_page(BRIEF, "account-recovery", design_theme="doodle-probe")
        message = str(caught.exception)
        self.assertTrue(message.startswith("Design theme 'doodle-probe': decorations 'heading-rule' "
                                           "(on 'main section > h2') and 'star-doodles' "
                                           "(on '[data-section-kind=\"steps\"] h2') both use ::after "), message)
        self.assertIn("on a real element of template 'account-recovery'", message)
        self.assertIn('<h2 id="template-section-1-heading"> "Account recovery"', message)
        self.assertIn("On one element, ::after can carry only one decoration", message)
        self.assertNotIn("narrow 'star-doodles'", message,
                         "every steps h2 here is also a main section > h2, so narrowing would leave nothing")
        self.assertIn("replace 'star-doodles' with a decoration that uses none of ::after and ::before there", message)
        self.assertIn("or remove one of the two", message)
        self.assertNotIn("the same elements", message)

    def test_a_decoration_that_paints_the_links_of_a_nav_clashes_with_one_on_the_links(self):
        # wink-dot-nav draws `nav a::after` and link-arrow draws ::after on the link itself.
        self.register(trial_theme(id="wink-probe", css="", decorations=(("wink-dot-nav", "nav"), ("link-arrow", "link"))))
        with self.assertRaisesRegex(ValueError, "'wink-dot-nav' .* and 'link-arrow' .* both use ::after .* example <a"):
            render_page.render_page(BRIEF, "account-recovery", design_theme="wink-probe")

    def test_a_target_in_a_resting_state_still_clashes(self):
        # `:not(:hover)` is true of every title at rest.
        theme = self.register(self.derived("rest-probe", extra=(("star-doodles", "main h2:not(:hover)"),)))
        self.assertEqual(themes.check_theme(theme), [])
        with self.assertRaisesRegex(ValueError, "both use ::after on 3 real elements"):
            render_page.render_page(BRIEF, "account-recovery", design_theme="rest-probe")

    def test_a_focus_ring_on_a_container_leaves_alone_what_cannot_take_the_focus(self):
        # two-tone-focus paints `main :focus-visible`; a card and a heading of this page never have the focus.
        pairs = (("two-tone-focus", "main"), ("lift-shadow", "main article"))
        page = "<main><article><h2>t</h2><a href='/a'>a</a></article></main>"
        self.assertEqual(len(themes.uncertain_pairs(pairs)), 1)
        self.assertEqual(themes.rendered_conflicts(pairs, page), [])
        self.assertEqual(len(themes.rendered_conflicts(pairs, page.replace("<article>", "<article tabindex='0'>"))), 1)

    def test_a_target_that_lets_go_while_the_other_holds_does_not_clash(self):
        page = "<main><section data-section-kind='steps'><h2>t</h2></section></main>"
        hovered = ("heading-rule", "main section > h2:hover")
        doodles = ("star-doodles", "[data-section-kind] h2")
        advice = "[data-section-kind] h2:not(main section > h2:hover)"
        problems = themes.rendered_conflicts((hovered, doodles), page)
        self.assertEqual(len(problems), 1)
        self.assertIn(f"write {advice!r} for it", problems[0])
        self.assertEqual(themes.rendered_conflicts((hovered, ("star-doodles", advice)), page), [], "the advice works")
        # Leaving out the hovered title of another place does not spare this one.
        other = "[data-section-kind] h2:not(footer h2:hover)"
        self.assertEqual(len(themes.rendered_conflicts((hovered, ("star-doodles", other)), page)), 1)

    def test_a_template_without_that_element_renders_and_the_helper_lists_the_clashing_ones(self):
        self.register(self.derived("doodle-probe", extra=(("star-doodles", STEPS_H2),)))
        html = render_page.render_page(BRIEF, "landing", design_theme="doodle-probe")
        self.assertIn('data-design-theme="doodle-probe"', html)
        clashes = render_page.check_theme_on_templates("doodle-probe", keys=["landing", "account-recovery", "dashboard"])
        self.assertEqual(sorted(clashes), ["account-recovery"])
        self.assertIn("template 'account-recovery'", clashes["account-recovery"])

    def test_a_narrowed_target_that_no_longer_meets_the_other_renders(self):
        narrowed = '[data-section-kind="steps"] h2:not(main section > h2)'
        theme = self.register(self.derived("doodle-fixed", extra=(("star-doodles", narrowed),)))
        self.assertEqual(render_page.check_theme_on_templates("doodle-fixed", keys=["account-recovery", "landing"]), {})
        self.assertEqual(themes.check_theme(theme), [])

    def test_the_helper_renders_nothing_for_a_theme_with_no_uncertain_pair(self):
        with mock.patch.object(render_page, "render_page", side_effect=AssertionError("rendered a page")):
            for theme_id in ("atelier", None, themes.DEFAULT_THEME):
                self.assertEqual(render_page.check_theme_on_templates(theme_id), {})
            self.assertEqual(render_page.check_theme_on_templates("atelier", decoration_set="joy"), {})

    def test_a_site_export_fails_before_writing_anything_and_names_the_page(self):
        self.register(self.derived("doodle-probe", extra=(("star-doodles", STEPS_H2),)))
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "site"
            with self.assertRaises(ValueError) as caught:
                render_site.export_site(
                    BRIEF, target, pages=[{"template": "landing"}, {"template": "account-recovery"}],
                    design_theme="doodle-probe",
                )
            self.assertFalse(target.exists(), "nothing is written when a page clashes")
            message = str(caught.exception)
            self.assertIn("on a real element of page 'account-recovery' (template 'account-recovery')", message)
            self.assertIn('<h2 id="template-section-1-heading">', message)
            clean = Path(directory) / "clean"
            render_site.export_site(
                BRIEF, clean, pages=[{"template": "landing"}, {"template": "dashboard"}], design_theme="doodle-probe",
            )
            self.assertTrue((clean / "index.html").is_file())

    def test_the_site_index_is_checked_too(self):
        # `section.site-family > h2` exists only on the index page, and it is also a `main section > h2`.
        theme = self.register(self.derived("index-probe", extra=(("star-doodles", ".site-family h2"),)))
        self.assertEqual(themes.check_theme(theme), [])
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(ValueError) as caught:
                render_site.export_site(
                    BRIEF, Path(directory) / "site", pages=[{"template": "landing"}], design_theme="index-probe",
                )
            self.assertFalse((Path(directory) / "site").exists())
        message = str(caught.exception)
        self.assertIn("on a real element of the site index, for example <h2 id=\"family-1\"", message)
        self.assertIn("decorations 'heading-rule' (on 'main section > h2') and 'star-doodles' (on '.site-family h2')", message)

    def test_rendered_conflicts_find_one_element_that_matches_both_targets(self):
        pairs = (("fade-rule", ".card"), ("dot-grid-fade", "section .box"))
        page = ('<main><section><div class="card box">Hello <b>there</b></div><div class="card">Other</div>'
                '<div class="box">Plain box</div></section></main>')
        problems = themes.rendered_conflicts(pairs, page, "template 'probe'")
        self.assertEqual(len(problems), 1)
        self.assertIn("narrow 'dot-grid-fade' to the elements 'fade-rule' does not decorate: write "
                      "'section .box:not(.card)' for it", problems[0])
        self.assertIn("decorations 'fade-rule' (on '.card') and 'dot-grid-fade' (on 'section .box') both use background "
                      "on a real element of template 'probe', for example <div class=\"card box\"> \"Hello there\"", problems[0])
        apart = '<main><section><div class="card">Hello</div><div class="box">There</div></section></main>'
        self.assertEqual(themes.rendered_conflicts(pairs, apart, "template 'probe'"), [])

    def test_the_message_counts_elements_and_names_the_first_in_document_order(self):
        pairs = (("fade-rule", ".card"), ("dot-grid-fade", "section .box"))
        page = '<main><section><i class="card box" id="one">One</i><i class="card box" id="two">Two</i></section></main>'
        problem = themes.rendered_conflicts(pairs, page, "template 'probe'")[0]
        self.assertIn("on 2 real elements of template 'probe', for example <i id=\"one\" class=\"card box\"> \"One\"", problem)

    def test_the_parse_happens_only_when_there_is_an_uncertain_pair(self):
        with mock.patch.object(template_selectors, "parse_html", wraps=template_selectors.parse_html) as parser:
            themes.rendered_conflicts((("fade-rule", "hero"), ("dot-grid-fade", "footer")), "<html></html>")
            self.assertEqual(parser.call_count, 0)
            themes.rendered_conflicts((("fade-rule", "hero"), ("dot-grid-fade", ".x")), "<html></html>")
            self.assertEqual(parser.call_count, 1)

    def test_a_proven_overlap_is_still_rejected_at_registration_and_never_reaches_a_page(self):
        problems = themes.check_theme(trial_theme(decorations=(("fade-rule", "hero"), ("dot-grid-fade", "hero"))))
        self.assertTrue(any("both use background on 'hero'" in problem for problem in problems))
        self.assertEqual(themes.uncertain_pairs((("fade-rule", "hero"), ("dot-grid-fade", "hero"))), ())


EXAMPLE_DELIGHTS = (
    ("shooting-star", ".workspace-heading"),
    ("hop-arrow", ".workspace-action"),
    ("row-pointer", '[data-section-kind="table"] table'),
    ("edge-snail", '[data-section-kind="timeline"]'),
    ("peek-cat", '[data-section-kind="callout"] .catalog-card:nth-of-type(1)'),
    ("award-rosette", '[data-section-kind="callout"] .catalog-card:nth-of-type(2)'),
)


class ExampleThemeTests(DerivedThemeCase):
    """The lead's example: atelier plus six delights on custom selectors, on the sprint dashboard.

    Custom selectors such as ``.workspace-heading`` and ``:nth-of-type(2)`` are not provably disjoint from the
    atelier targets, so registration must accept them, and only a real shared element may fail a page.
    Atelier's ``table-header-rule`` (on every table) and ``row-pointer`` (on the table of a table section) share
    the ``<table>``, but they paint different parts of it: the header cells (``background@header``) and the body
    rows (``background@rows``). So the example is valid exactly as written and must render.
    """

    def example(self, *, drop=(), extra=()):
        return self.derived("atelier-joy", extra=EXAMPLE_DELIGHTS + extra, drop=drop)

    def test_the_example_registers_as_written(self):
        # Before the per-element rework the checker reported about twenty false conflicts here.
        self.assertEqual(themes.check_theme(self.example()), [])

    def test_the_example_as_written_renders_in_light_and_dark_with_lively_motion(self):
        self.register(self.example())
        for mode in ("light", "dark"):
            with self.subTest(mode=mode):
                html = render_page.render_page(
                    BRIEF, "dev-dashboard-sprint-health", palette_mode=mode, design_theme="atelier-joy",
                    motion_profile="lively",
                )
                self.assertIn('data-design-theme="atelier-joy"', html)
                self.assertIn('data-motion-profile="lively"', html)
                self.assertIn("deco-row-hop", html)        # row-pointer is in the layer
                self.assertIn("background-size: 100% 2px", html)   # and so is atelier's table-header-rule

    def test_the_table_decorations_name_the_parts_they_paint(self):
        known = template_decorations.decorations()
        self.assertEqual(known["table-header-rule"].uses, ("background@header", "border@cells"))
        self.assertEqual(known["row-pointer"].uses, ("background@rows", "::before@first-cell", "::after@first-cell"))
        self.assertEqual(known["row-marker"].uses, ("background@rows", "box-shadow@first-cell"))
        self.assertIn("thead th", known["table-header-rule"].css)
        self.assertIn("tbody tr", known["row-pointer"].css)

    def test_a_real_clash_on_the_same_part_fails_the_page_and_says_where(self):
        # row-marker and row-pointer both tint the body rows: a true clash on the sprint dashboard's table.
        self.register(self.example(extra=(("row-marker", "table"),)))
        with self.assertRaises(ValueError) as caught:
            render_page.render_page(BRIEF, "dev-dashboard-sprint-health", design_theme="atelier-joy")
        message = str(caught.exception)
        for phrase in ("'row-marker'", "'row-pointer'", "background@rows",
                       "template 'dev-dashboard-sprint-health'", "<table>"):
            self.assertIn(phrase, message)
        self.assertEqual(message.count("decorations '"), 1, message)

    def test_the_other_example_pairs_are_uncertain_for_registration_and_clean_on_the_page(self):
        theme = self.example()
        self.assertTrue(themes.uncertain_pairs(theme.decorations), "custom selectors are settled on the page")
        self.register(theme)
        html = render_page.render_page(BRIEF, "dev-dashboard-sprint-health", design_theme="atelier-joy")
        self.assertEqual(themes.rendered_conflicts(theme.decorations, html, "template 'dev-dashboard-sprint-health'"), [])


class ThemeModuleImportTests(unittest.TestCase):
    def run_python(self, code, *, cwd=SCRIPTS):
        return subprocess.run(
            [sys.executable, "-B", "-c", code], cwd=cwd, capture_output=True, text=True, encoding="utf-8",
            env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}, timeout=60,
        )

    def test_registered_theme_modules_import_in_either_order(self):
        for theme in themes.list_themes():
            if theme.id == themes.DEFAULT_THEME:
                continue
            module = "template_theme_" + theme.id.replace("-", "_")
            for first, second in ((module, "template_themes"), ("template_themes", module)):
                with self.subTest(theme=theme.id, order=first):
                    result = self.run_python(
                        f"import {first}, {second}\n"
                        f"import template_themes as t\n"
                        f"assert list(t.THEMES).count({theme.id!r}) == 1, list(t.THEMES)\n"
                    )
                    self.assertEqual(result.returncode, 0, result.stderr)

    def test_importing_the_renderers_does_not_load_the_decoration_families(self):
        result = self.run_python(
            "import sys, render_page, render_site\n"
            "print([name for name in sys.modules if name.startswith('template_decorations_')])\n"
        )
        self.assertEqual((result.returncode, result.stdout.strip()), (0, "[]"), result.stderr)

    def test_the_self_registering_pattern_works_in_either_import_order(self):
        # Same shape as template_themes and a theme module: the registry imports the theme at the
        # bottom, and the theme imports the registry's names at the top and registers itself.
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "toy_registry.py").write_text(
                "THEMES = {}\n\n\nclass Theme:\n    def __init__(self, id):\n        self.id = id\n\n\n"
                "def register_theme(theme):\n    assert theme.id not in THEMES\n    THEMES[theme.id] = theme\n\n\n"
                "import toy_theme\n", encoding="utf-8",
            )
            (root / "toy_theme.py").write_text(
                "from toy_registry import Theme, register_theme\n\nTHEME = register_theme(Theme('toy')) or 1\n",
                encoding="utf-8",
            )
            for first in ("toy_registry", "toy_theme"):
                with self.subTest(first=first):
                    result = self.run_python(
                        f"import {first}\nimport toy_registry\nassert list(toy_registry.THEMES) == ['toy']\n",
                        cwd=root,
                    )
                    self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == "__main__":
    unittest.main()
