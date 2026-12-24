"""Coverage for the ``clay`` design theme: a soft, pressable theme on the ``soft-3d`` material.

The generic checks in ``test_template_themes.py`` already run for every registered theme.
These tests pin what is specific to clay and follow "Tests a new theme must add" in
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
import template_theme_clay as module  # registers the theme
import template_themes as themes
from design_system import _contrast_ratio
from preview import THEME_BASE_LAYER, THEME_LAYER


BRIEF = "B2B analytics SaaS"
SITE_BRIEF = "operations dashboard"
ID = "clay"
SCOPE = themes.theme_scope(ID)
THEME = module.THEME
PALETTE_OF = module.PALETTE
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
        self.assertIs(themes.get_theme(ID), THEME)
        summary = themes.theme_summary(THEME)
        self.assertEqual(summary["typography"], "rounded-friendly")
        self.assertEqual(summary["material"], "soft-3d")
        self.assertEqual(summary["decoration_set"], "joy")
        self.assertEqual(summary["motion_profile"], "still")
        self.assertEqual(len(summary["decorations"]), len(THEME.decorations))

    def test_the_command_line_lists_the_theme_once_template_themes_imports_it(self):
        source = (SCRIPTS / "template_themes.py").read_text(encoding="utf-8")
        if "import template_theme_clay" not in source:
            self.skipTest("template_themes.py does not import template_theme_clay yet (the lead adds the line)")
        result = subprocess.run(
            [sys.executable, "-B", str(SCRIPTS / "render_page.py"), "--list-themes", "--json"],
            capture_output=True, text=True, timeout=60,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(ID, [item["id"] for item in json.loads(result.stdout)["themes"]])

    def test_the_theme_passes_every_check_and_so_does_its_material(self):
        self.assertEqual(themes.check_theme(THEME), [])
        self.assertEqual(themes.css_problems(THEME.css, ID), [])
        self.assertEqual(themes.css_problems(template_materials.material_css("soft-3d", ID), ID), [])

    def test_the_module_imports_only_what_the_layer_rule_allows(self):
        source = (SCRIPTS / "template_theme_clay.py").read_text(encoding="utf-8")
        imported = set()
        for node in ast.walk(ast.parse(source)):
            if isinstance(node, ast.Import):
                imported.update(alias.name.split(".")[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom):
                imported.add((node.module or "").split(".")[0])
        self.assertTrue(imported <= {"__future__", "template_materials", "template_themes"}, imported)


class PaletteTests(unittest.TestCase):
    def roles(self, mode):
        return {name.replace("-", "_")[len("__color_"):]: value for name, value in PALETTE_OF[mode].items()}

    def test_both_modes_are_complete_and_pass_aa(self):
        self.assertEqual(themes.palette_problems(PALETTE_OF), [])

    def test_the_design_leans_on_these_roles(self):
        light, dark = PALETTE_OF["light"], PALETTE_OF["dark"]
        self.assertEqual(light["--color-background"], "#E6E2F3")   # lilac-grey clay
        self.assertEqual(light["--color-foreground"], "#241E3B")
        self.assertEqual(light["--color-primary"], "#5A3FD6")      # violet
        self.assertEqual(light["--color-accent"], "#FFA27E")       # peach
        self.assertEqual(dark["--color-background"], "#1B1829")    # plum night
        self.assertEqual(dark["--color-foreground"], "#EDEAFB")

    def test_the_card_is_a_shade_lighter_than_the_canvas_in_both_modes(self):
        for mode in themes.MODES:
            colors = self.roles(mode)
            with self.subTest(mode=mode):
                self.assertGreater(_contrast_ratio(colors["card"], "#000000"), _contrast_ratio(colors["background"], "#000000"))
                self.assertLess(_contrast_ratio(colors["card"], colors["background"]), 1.2)

    def test_a_raised_button_and_a_pressed_field_keep_a_boundary_of_three_to_one(self):
        # The primary fill is the button's edge; the field edge is the foreground at 56% over the card.
        for mode in themes.MODES:
            colors = self.roles(mode)
            strong = mix(colors["foreground"], colors["card"], 0.56)
            for surface in ("card", "background"):
                with self.subTest(mode=mode, surface=surface):
                    self.assertGreaterEqual(_contrast_ratio(colors["primary"], colors[surface]), themes.UI_CONTRAST)
                    self.assertGreaterEqual(_contrast_ratio(strong, colors[surface]), themes.UI_CONTRAST)

    def test_the_canvas_is_a_mid_tone_so_a_highlight_and_a_shadow_both_show(self):
        # Soft shadows need room on both sides of the surface: white must lift off the canvas in light mode.
        light = self.roles("light")
        self.assertGreaterEqual(_contrast_ratio("#FFFFFF", light["background"]), 1.1)
        self.assertGreaterEqual(_contrast_ratio(mix(light["foreground"], light["background"], 0.24), light["background"]), 1.2)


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
        self.assertIn("--color-background: #E6E2F3;", light)
        self.assertIn("--color-background: #1B1829;", dark)
        self.assertNotIn("--color-background: #1B1829;", light)

    def test_a_brand_colour_leaves_a_focus_ring_that_shows_on_the_canvas(self):
        # The catalogue ring for this product is an amber at 2.5:1 on clay's canvas, so clay keeps its own.
        html = render_page.render_page("Habit Tracker", "landing", design_theme=ID, brand_colors=["#0F6B56"])
        layer = html.split(f"@layer {THEME_LAYER} {{")[1]
        self.assertIn("--color-primary: #0F6B56;", layer)
        self.assertIn(f"--color-ring: {PALETTE_OF['light']['--color-ring']};", layer)

    def test_persian_right_to_left_renders_with_the_theme(self):
        for key in ("landing", "dev-dashboard-sprint-health", "product-pricing", "account-sign-in"):
            html = render(key, language="fa", rtl=True)
            with self.subTest(template=key):
                self.assertIn('dir="rtl"', html)
                self.assertIn(f'data-design-theme="{ID}"', html)
                self.assertIn(":dir(rtl) { --mat-light-x: 1; }", html, "the light is mirrored")

    def test_the_default_look_is_the_default_set_and_motion(self):
        look = themes.resolve_look(ID)
        self.assertEqual((look.decoration_set, look.motion_profile), ("joy", "still"))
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

    def test_the_theme_is_on_the_soft_3d_material(self):
        self.assertEqual(THEME.material, "soft-3d")
        layer = self.layer()
        self.assertIn("/* material */", layer)
        self.assertIn("--mat-pressed: inset calc(", layer)
        self.assertIn("--mat-radius: 1.25rem;", layer)

    def test_the_theme_css_has_no_physical_left_or_right_and_no_literal_colour(self):
        css = re.sub(r"/\*.*?\*/", "", THEME.css, flags=re.S)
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

    def test_buttons_and_links_are_pills_and_the_theme_adds_no_motion(self):
        pills = [body for _, selector, body in rules(THEME.css) if "border-radius: 999px" in body]
        self.assertGreaterEqual(len(pills), 2, "calls to action and navigation links are pills")
        self.assertNotRegex(THEME.css, r"transition|animation|@keyframes", "press feedback is the material's shadow swap")
        layer = self.layer("dark")
        self.assertIn("color-scheme: light", layer.split("@media print", 1)[1], "a dark page prints as ink on paper")

    def test_the_theme_leaves_the_pseudo_elements_of_its_decorations_alone(self):
        css = THEME.css + template_materials.material_css("soft-3d", ID)
        self.assertNotRegex(css, r"::(?:before|after)")

    def test_headings_are_round_and_do_not_collide_with_the_intro(self):
        heading = next(body for _, selector, body in rules(THEME.css) if selector == f"{SCOPE} main h1")
        self.assertGreaterEqual(float(re.search(r"line-height:\s*([\d.]+)", heading).group(1)), 1.05)
        self.assertRegex(heading, r"margin-block:\s*0 0\.3\d*em")
        self.assertRegex(heading, r"padding-block-end:\s*0\.\d+em")
        self.assertNotIn("font-size", heading, "the template's own size keeps a narrow column from overflowing")

    def test_raised_parts_have_room_for_their_shadows(self):
        self.assertIn("--clay-gap", THEME.css)
        self.assertRegex(template_materials.material_css("soft-3d", ID), r"--mat-gap: clamp\(1\.1rem")

    def test_the_size_budget_holds_in_every_mode_and_for_a_dual_site(self):
        self.assertLessEqual(len(THEME.css.encode("utf-8")), themes.CSS_BUDGET)
        design = render_page._page_design(BRIEF, "Budget")
        look = themes.resolve_look(ID)
        sizes = [len(themes.theme_css(ID, mode=mode, design=design, look=look).encode("utf-8")) for mode in themes.MODES]
        sizes.append(len(themes.theme_css(ID, dual=True, design=design, look=look).encode("utf-8")))
        self.assertLessEqual(max(sizes), themes.LAYER_BUDGET)


class DecorationTests(unittest.TestCase):
    def test_every_decoration_exists_and_never_shares_a_channel(self):
        known = template_decorations.decorations()
        seen = {}
        for decoration_id, target in THEME.decorations:
            self.assertIn(decoration_id, known)
            selector = themes.THEME_SLOTS.get(target, target)
            for channel in known[decoration_id].uses:
                self.assertNotIn((selector, channel), seen)
                seen[(selector, channel)] = decoration_id

    def test_decoration_targets_match_elements_in_the_templates(self):
        matches = {target: 0 for _, target in THEME.decorations}
        for key in TEMPLATES:
            body = render(key).split("<body", 1)[1]
            for target in matches:
                if target == "nav":
                    matches[target] += "<nav" in body
                elif target == "card":
                    matches[target] += bool(re.search(r'class="[^"]*-card|<article', body))
                elif target == "hero":
                    matches[target] += "<header" in body or "-hero" in body
        for target, count in matches.items():
            with self.subTest(target=target):
                self.assertGreater(count, 100)
        for decoration_id, target in THEME.decorations:
            self.assertIn(target, themes.THEME_SLOTS)

    def test_the_decorations_use_channels_the_material_does_not(self):
        known = template_decorations.decorations()
        css = THEME.css + template_materials.material_css(THEME.material, ID)
        for decoration_id, _ in THEME.decorations:
            for channel in known[decoration_id].uses:
                with self.subTest(decoration=decoration_id, channel=channel):
                    self.assertIn(channel, ("::before", "::after"))
                    self.assertNotIn(channel, css)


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
        self.assertIn("--color-primary: #5A3FD6;", theme)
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
        self.assertIn("--color-background: #E6E2F3;", theme)
        self.assertIn("--color-background: #1B1829;", theme)
        self.assertEqual(theme.count("/* material */"), 1)
        self.assertIn("color-scheme: dark;", theme, "light-dark() follows the switcher through color-scheme")


if __name__ == "__main__":
    unittest.main()
