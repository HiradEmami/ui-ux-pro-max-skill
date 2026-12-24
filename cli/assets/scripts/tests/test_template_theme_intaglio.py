"""Coverage for the ``intaglio`` design theme: an engraved archive on the ``engraved`` material.

The generic checks in ``test_template_themes.py`` already run for every registered theme.
These tests pin what is specific to intaglio and follow "Tests a new theme must add" in
``docs/templates/themes.md``: registration, the palette, every template rendering in light
and dark, right-to-left, a site export, the material and print and reduced motion.
"""

import ast
from pathlib import Path
import json
import re
import subprocess
import sys
import tempfile
import unittest


SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))

import render_page
import render_site
from page_design_cache import setUpModule, tearDownModule  # called by the test runner
import template_decorations
import template_materials
import template_theme_intaglio as intaglio  # registers the theme
import template_themes as themes
from design_system import _contrast_ratio
from preview import THEME_BASE_LAYER, THEME_LAYER


BRIEF = "B2B analytics SaaS"
SITE_BRIEF = "operations dashboard"
ID = "intaglio"
SCOPE = themes.theme_scope(ID)
TEMPLATES = [entry["key"] for entry in render_page.library_index()]


def render(key, **kwargs):
    return render_page.render_page(BRIEF, key, design_theme=ID, **kwargs)


def rules(css):
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    found = []

    def walk(text, context):
        for prelude, body in themes._split_blocks(text):
            if body is None:
                continue
            if prelude.startswith(("@media", "@supports", "@container")):
                walk(body, context + (prelude,))
            elif not prelude.startswith("@"):
                found.append((context, prelude, body))

    walk(css, ())
    return found


def mix(first, second, share):
    a = [int(first[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(second[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(share * x + (1 - share) * y):02X}" for x, y in zip(a, b))


class RegistrationTests(unittest.TestCase):
    def test_the_theme_is_registered_and_listed_with_its_defaults(self):
        self.assertIs(themes.get_theme(ID), intaglio.THEME)
        summary = themes.theme_summary(intaglio.THEME)
        self.assertEqual(summary["typography"], "classic-book")
        self.assertEqual(summary["material"], "engraved")
        self.assertEqual(summary["decoration_set"], "editorial")
        self.assertEqual(summary["motion_profile"], "still")
        self.assertEqual(len(summary["decorations"]), len(intaglio.DECORATIONS))

    def test_the_command_line_lists_the_theme_once_template_themes_imports_it(self):
        source = (SCRIPTS / "template_themes.py").read_text(encoding="utf-8")
        if "import template_theme_intaglio" not in source:
            self.skipTest("template_themes.py does not import template_theme_intaglio yet (the lead adds the line)")
        result = subprocess.run(
            [sys.executable, "-B", str(SCRIPTS / "render_page.py"), "--list-themes", "--json"],
            capture_output=True, text=True, timeout=60,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(ID, [item["id"] for item in json.loads(result.stdout)["themes"]])

    def test_the_theme_passes_every_check_and_so_does_its_material(self):
        self.assertEqual(themes.check_theme(intaglio.THEME), [])
        self.assertEqual(themes.css_problems(intaglio.THEME.css, ID), [])
        self.assertEqual(themes.css_problems(template_materials.material_css("engraved", ID), ID), [])

    def test_the_module_imports_only_what_the_layer_rule_allows(self):
        source = (SCRIPTS / "template_theme_intaglio.py").read_text(encoding="utf-8")
        imported = set()
        for node in ast.walk(ast.parse(source)):
            if isinstance(node, ast.Import):
                imported.update(alias.name.split(".")[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom):
                imported.add((node.module or "").split(".")[0])
        self.assertTrue(imported <= {"__future__", "template_materials", "template_themes"}, imported)


class PaletteTests(unittest.TestCase):
    def roles(self, mode):
        return {name.replace("-", "_")[len("__color_"):]: value for name, value in intaglio.PALETTE[mode].items()}

    def test_both_modes_are_complete_and_pass_aa(self):
        self.assertEqual(themes.palette_problems(intaglio.PALETTE), [])

    def test_the_design_leans_on_these_roles(self):
        light, dark = intaglio.PALETTE["light"], intaglio.PALETTE["dark"]
        self.assertEqual(light["--color-background"], "#ECEFE7")   # stone paper
        self.assertEqual(light["--color-foreground"], "#131E29")   # blue-black ink
        self.assertEqual(light["--color-primary"], "#1F3A5F")      # prussian
        self.assertEqual(light["--color-accent"], "#B08A2E")       # brass
        self.assertEqual(dark["--color-background"], "#0E1620")    # blue-black plate
        self.assertEqual(dark["--color-foreground"], "#E7EADF")    # bone

    def test_the_card_is_a_shade_lighter_than_the_canvas_in_both_modes(self):
        for mode in themes.MODES:
            colors = self.roles(mode)
            with self.subTest(mode=mode):
                self.assertGreater(_contrast_ratio(colors["card"], "#000000"), _contrast_ratio(colors["background"], "#000000"))
                self.assertLess(_contrast_ratio(colors["card"], colors["background"]), 1.2)

    def test_the_ink_reads_as_text_on_the_canvas_and_the_card(self):
        # Links and headings take the ink; the primary colour also fills buttons and reads as text.
        for mode in themes.MODES:
            colors = self.roles(mode)
            for surface in ("background", "card"):
                with self.subTest(mode=mode, surface=surface):
                    self.assertGreaterEqual(_contrast_ratio(colors["primary"], colors[surface]), themes.TEXT_CONTRAST)

    def test_etched_lines_and_control_edges_stay_visible(self):
        # --mat-edge is the ink at 32% over the canvas (a rule); --mat-edge-strong is 56% over the card (a control).
        for mode in themes.MODES:
            colors = self.roles(mode)
            with self.subTest(mode=mode):
                self.assertGreaterEqual(_contrast_ratio(mix(colors["foreground"], colors["background"], 0.32), colors["background"]), 1.6)
                strong = mix(colors["foreground"], colors["card"], 0.56)
                for surface in ("card", "background"):
                    self.assertGreaterEqual(_contrast_ratio(strong, colors[surface]), themes.UI_CONTRAST)


class RenderTests(unittest.TestCase):
    def test_every_template_renders_in_light_and_dark(self):
        self.assertEqual(len(TEMPLATES), 201)
        for key in TEMPLATES:
            for mode in themes.MODES:
                html = render(key, palette_mode=mode)
                head = html.split("<body", 1)[0]
                with self.subTest(template=key, mode=mode):
                    self.assertRegex(head, rf'<html[^>]*data-design-theme="{ID}"')
                    self.assertEqual(html.count(f"@layer {THEME_LAYER} {{"), 1)
                    self.assertEqual(html.count(f"@layer {THEME_BASE_LAYER} {{"), 1)
                    self.assertEqual(html.count("/* material */"), 1)
                    self.assertIn("--mat-elevation-1:", html)
                    self.assertIn(f":root{SCOPE}", html)

    def test_the_mode_switches_the_palette(self):
        light, dark = render("landing", palette_mode="light"), render("landing", palette_mode="dark")
        self.assertIn("--color-background: #ECEFE7;", light)
        self.assertIn("--color-background: #0E1620;", dark)
        self.assertNotIn("--color-background: #0E1620;", light)

    def test_persian_right_to_left_renders_with_the_theme(self):
        for key in ("landing", "dev-dashboard-sprint-health", "product-pricing", "account-sign-in"):
            html = render(key, language="fa", rtl=True)
            with self.subTest(template=key):
                self.assertIn('dir="rtl"', html)
                self.assertIn(f'data-design-theme="{ID}"', html)
                self.assertIn(":dir(rtl) { --mat-light-x: 1; }", html, "the light is mirrored")

    def test_the_default_look_is_the_editorial_set_still(self):
        look = themes.resolve_look(ID)
        self.assertEqual((look.decoration_set, look.motion_profile), ("editorial", "still"))
        html = render("landing")
        self.assertIn('data-motion-profile="still"', html.split("<body", 1)[0])
        plain = render_page.render_page(BRIEF, "landing", design_theme=ID, decoration_set="none", motion_profile="none")
        self.assertNotIn("data-motion-profile", plain.split("<body", 1)[0])

    def test_a_default_render_is_untouched(self):
        plain = render_page.render_page(BRIEF, "landing")
        self.assertNotIn(ID, plain)
        self.assertEqual(plain, render_page.render_page(BRIEF, "landing", design_theme="boring-default"))


class MaterialAndCssTests(unittest.TestCase):
    def layer(self, mode="light"):
        return themes.theme_css(ID, mode=mode, design=render_page._page_design(BRIEF, "Layer"))

    def test_the_theme_is_on_the_engraved_material(self):
        self.assertEqual(intaglio.THEME.material, "engraved")
        layer = self.layer()
        self.assertIn("/* material */", layer)
        self.assertIn("--mat-texture: url(", layer, "the engraved hatching")
        self.assertIn("border-block: 3px double var(--mat-edge-strong)", layer, "stats are ruled")

    def test_the_theme_css_has_no_physical_left_or_right_and_no_literal_colour(self):
        css = re.sub(r"/\*.*?\*/", "", intaglio.THEME.css, flags=re.S)
        self.assertIsNone(themes._PHYSICAL.search(css))
        self.assertNotRegex(css, r"#[0-9a-fA-F]{3,8}\b")
        self.assertNotIn("!important", css)
        self.assertNotRegex(css, r"outline\s*:\s*(?:none|0)\b")

    def test_every_rule_of_the_layer_is_under_the_theme_attribute(self):
        for mode in themes.MODES:
            for _, selector, _ in rules(self.layer(mode)):
                for part in themes.split_selectors(selector):
                    if part.startswith((SCOPE, f":root{SCOPE}")):
                        continue
                    self.assertTrue(part.startswith(":is(") and SCOPE in part, part[:80])

    def test_print_is_ink_on_paper_and_motion_is_still(self):
        found = rules(intaglio.THEME.css)
        printed = [body for context, _, body in found if context == ("@media print",)]
        self.assertTrue(any("border-block-start: 0" in body for body in printed), "the top rule is screen only")
        self.assertNotRegex(intaglio.THEME.css, r"transition|animation|@keyframes", "the theme adds no motion of its own")
        layer = self.layer("dark")
        self.assertIn("color-scheme: light", layer.split("@media print", 1)[1], "a dark page prints as ink on paper")

    def test_the_theme_leaves_the_pseudo_elements_of_its_decorations_alone(self):
        css = intaglio.THEME.css + template_materials.material_css("engraved", ID)
        self.assertNotRegex(css, r"::(?:before|after)")

    def test_headings_are_cut_capitals_and_do_not_collide_with_the_intro(self):
        heading = next(body for _, selector, body in rules(intaglio.THEME.css) if selector == f"{SCOPE} main h1")
        self.assertIn("font-variant-caps: small-caps", heading)
        self.assertGreaterEqual(float(re.search(r"line-height:\s*([\d.]+)", heading).group(1)), 1.05)
        self.assertRegex(heading, r"margin-block:\s*0 0\.3\d*em")
        self.assertRegex(heading, r"padding-block-end:\s*0\.\d+em")
        self.assertNotIn("font-size", heading, "the template's own size keeps a narrow column from overflowing")

    def test_corners_are_square(self):
        css = template_materials.material_css("engraved", ID)
        self.assertIn("--mat-radius: 2px;", css)
        self.assertIn("--mat-radius-control: 2px;", css)

    def test_the_size_budget_holds_in_every_mode_and_for_a_dual_site(self):
        self.assertLessEqual(len(intaglio.THEME.css.encode("utf-8")), themes.CSS_BUDGET)
        design = render_page._page_design(BRIEF, "Budget")
        look = themes.resolve_look(ID)
        sizes = [len(themes.theme_css(ID, mode=mode, design=design, look=look).encode("utf-8")) for mode in themes.MODES]
        sizes.append(len(themes.theme_css(ID, dual=True, design=design, look=look).encode("utf-8")))
        self.assertLessEqual(max(sizes), themes.LAYER_BUDGET)


class DecorationTests(unittest.TestCase):
    def test_every_decoration_exists_and_never_shares_a_channel(self):
        known = template_decorations.decorations()
        seen = {}
        for decoration_id, target in intaglio.DECORATIONS:
            self.assertIn(decoration_id, known)
            selector = themes.THEME_SLOTS.get(target, target)
            for channel in known[decoration_id].uses:
                self.assertNotIn((selector, channel), seen)
                seen[(selector, channel)] = decoration_id

    def test_decoration_targets_match_elements_in_the_templates(self):
        sections = quotes = 0
        for key in TEMPLATES:
            html = render(key)
            body = html.split("<body", 1)[1]
            sections += bool(re.search(r"<section[^>]*>\s*<h2", body))
            quotes += "<blockquote" in body
        self.assertGreater(sections, 100)
        self.assertGreater(quotes, 10)
        self.assertEqual({target for _, target in intaglio.DECORATIONS if target in themes.THEME_SLOTS}, {"quote"})


class SiteTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)

    def export(self, name="site", **kwargs):
        site = self.root / name
        render_site.export_site(
            SITE_BRIEF, site, pages=[{"template": "landing"}, {"template": "dashboard"}],
            design_theme=ID, layout={}, **kwargs,
        )
        return site

    def test_a_site_export_has_the_theme_file_with_the_material_and_links_it(self):
        site = self.export()
        theme = (site / "assets" / "design-theme.css").read_text(encoding="utf-8")
        self.assertTrue(theme.startswith(f"@layer {THEME_BASE_LAYER}, {THEME_LAYER};\n@layer {THEME_LAYER} {{"))
        self.assertIn("--color-primary: #1F3A5F;", theme)
        self.assertIn("/* material */", theme)
        for relative in ("index.html", "pages/landing/index.html", "pages/dashboard/index.html"):
            html = (site / relative).read_text(encoding="utf-8")
            with self.subTest(page=relative):
                self.assertIn(f'data-design-theme="{ID}"', html.split("<head>")[0])
                self.assertIn("design-theme.css", html)

    def test_a_switchable_site_carries_both_palettes_and_the_material_once(self):
        site = self.export("dual", themes={"default": "light"})
        theme = (site / "assets" / "design-theme.css").read_text(encoding="utf-8")
        self.assertIn(f':root[data-uipro-theme="dark"]{SCOPE} {{', theme)
        self.assertIn("--color-background: #ECEFE7;", theme)
        self.assertIn("--color-background: #0E1620;", theme)
        self.assertEqual(theme.count("/* material */"), 1)
        self.assertIn("color-scheme: dark;", theme, "light-dark() follows the switcher through color-scheme")


if __name__ == "__main__":
    unittest.main()
