"""Coverage for the surface materials (paper, engraved, soft-3d, glass).

A material is the part of the theme layer that says what surfaces are made of: shared
``--mat-*`` tokens, the component rules that read them and the ``--deco-*`` tokens the
decorations follow. These tests pin the registry, the mechanical theme checks, the
shared token contract, print and reduced motion, the contrast rules the design depends
on and the selector helper. They follow ``docs/templates/materials.md``.
"""

from pathlib import Path
import re
import sys
import unittest


SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))

import render_page
import template_materials as materials
import template_selectors
import template_theme_clay  # noqa: F401  (registers the theme, as the other theme tests do)
import template_theme_intaglio  # noqa: F401
import template_theme_prism  # noqa: F401
import template_themes as themes
from design_system import _contrast_ratio

SHIPPED = ("engraved", "soft-3d", "glass")
THEME_OF = {"engraved": "intaglio", "soft-3d": "clay", "glass": "prism"}
PROBE = "probe"
SCOPE = themes.theme_scope(PROBE)
BRIEF = "B2B analytics SaaS"
MATERIAL_BUDGET = 13_500   # bytes of one material's CSS (the whole layer budget is 64,000)


def css_of(material_id, theme_id=PROBE):
    return materials.material_css(material_id, theme_id)


def rules(css):
    """Flatten comment-free CSS into (at-rule context, selector, body) triples."""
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
    """``color-mix(in srgb, first share%, second)`` for two #RRGGBB colours."""
    a = [int(first[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(second[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(share * x + (1 - share) * y):02X}" for x, y in zip(a, b))


def roles(theme_id, mode):
    palette = themes.get_theme(theme_id).palette[mode]
    return {name.replace("-", "_")[len("__color_"):]: value for name, value in palette.items()}


def declared(css, name):
    """The value of a custom property in the root rule of a material."""
    root = next(body for _, selector, body in rules(css) if selector == f":root{SCOPE}")
    found = re.findall(rf"{re.escape(name)}:\s*([^;]+);", root)
    return found[-1].strip() if found else None   # a later declaration wins


class RegistryTests(unittest.TestCase):
    def test_the_four_materials_are_registered_with_paper_first(self):
        self.assertEqual(list(materials.MATERIALS), ["paper", "engraved", "soft-3d", "glass"])
        self.assertEqual([item.id for item in materials.list_materials()][0], materials.DEFAULT_MATERIAL)
        self.assertEqual(materials.DEFAULT_MATERIAL, "paper")
        for item in materials.list_materials():
            self.assertTrue(item.name and item.summary, item.id)

    def test_an_unknown_material_names_the_known_ids(self):
        with self.assertRaisesRegex(ValueError, r"Unknown material 'wood'.*paper.*engraved.*soft-3d.*glass"):
            materials.get_material("wood")
        with self.assertRaises(ValueError):
            materials.material_css("wood", PROBE)

    def test_paper_adds_nothing(self):
        self.assertEqual(materials.material_css("paper", PROBE), "")
        layer = themes.theme_css("atelier", mode="light")
        self.assertNotIn("/* material */", layer, "atelier is on paper")

    def test_the_shipped_themes_use_the_three_other_materials(self):
        for material, theme_id in THEME_OF.items():
            self.assertEqual(themes.get_theme(theme_id).material, material)
            self.assertEqual(themes.check_theme(themes.get_theme(theme_id)), [])


class MechanicalChecksTests(unittest.TestCase):
    def test_every_material_passes_the_theme_css_checks(self):
        for material in SHIPPED:
            with self.subTest(material=material):
                css = css_of(material)
                self.assertTrue(css.strip())
                self.assertEqual(themes.css_problems(css, PROBE), [])
                self.assertNotIn("!important", css)
                self.assertNotRegex(css, r"#[0-9a-fA-F]{3,8}\b")
                self.assertNotRegex(css, r"\brgba?\(|\bhsla?\(|\boklch\(")
                self.assertNotIn("prefers-color-scheme", css)
                self.assertNotRegex(css, r"outline\s*:\s*(?:none|0)\b")

    def test_every_rule_is_under_the_theme_attribute(self):
        for material in SHIPPED:
            found = rules(css_of(material))
            with self.subTest(material=material):
                self.assertGreater(len(found), 25)
                for _, selector, _ in found:
                    for part in themes.split_selectors(selector):
                        self.assertTrue(part.startswith((SCOPE, f":root{SCOPE}")), part[:80])

    def test_the_css_is_scoped_to_the_theme_it_is_built_for(self):
        for material in SHIPPED:
            css = css_of(material, "other-theme")
            with self.subTest(material=material):
                self.assertIn('[data-design-theme="other-theme"]', css)
                self.assertNotIn(f'"{PROBE}"', css)
                self.assertEqual(themes.css_problems(css, "other-theme"), [])

    def test_logical_properties_only(self):
        for material in SHIPPED:
            css = re.sub(r"/\*.*?\*/", "", css_of(material), flags=re.S)
            with self.subTest(material=material):
                self.assertIsNone(themes._PHYSICAL.search(css))

    def test_the_size_budget(self):
        for material in SHIPPED:
            with self.subTest(material=material):
                self.assertLessEqual(len(css_of(material).encode("utf-8")), MATERIAL_BUDGET)

    def test_the_output_is_deterministic(self):
        for material in SHIPPED:
            self.assertEqual(css_of(material), css_of(material))


class TokenTests(unittest.TestCase):
    SHARED = (
        "--mat-light-x", "--mat-light-y", "--mat-angle", "--mat-surface", "--mat-paper", "--mat-field",
        "--mat-wash", "--mat-edge", "--mat-edge-strong", "--mat-line", "--mat-panel", "--mat-highlight", "--mat-shade", "--mat-radius",
        "--mat-radius-control", "--mat-gap", "--mat-texture", "--mat-sheen", "--mat-blur",
        "--mat-elevation-0", "--mat-elevation-1", "--mat-elevation-2", "--mat-elevation-3",
        "--mat-pressed", "--mat-well", "--mat-control", "--mat-control-hover",
        "--deco-ink", "--deco-accent", "--deco-soft", "--deco-paper",
    )

    def test_every_material_sets_every_shared_token(self):
        for material in SHIPPED:
            css = css_of(material)
            for name in self.SHARED:
                with self.subTest(material=material, token=name):
                    self.assertIsNotNone(declared(css, name), f"{material} does not set {name}")

    def test_the_light_comes_from_the_top_start_and_flips_for_right_to_left(self):
        for material in SHIPPED:
            css = css_of(material)
            with self.subTest(material=material):
                self.assertEqual(declared(css, "--mat-light-x"), "-1")
                self.assertEqual(declared(css, "--mat-light-y"), "-1")
                rtl = [body for _, selector, body in rules(css) if selector == f":root{SCOPE}:dir(rtl)"]
                self.assertEqual(len(rtl), 1)
                self.assertIn("--mat-light-x: 1;", rtl[0])

    def test_raised_shadows_are_built_from_the_light_vector(self):
        # soft-3d: every offset of every elevation is a calc() of the light tokens, never a bare pixel pair.
        css = css_of("soft-3d")
        for name in ("--mat-elevation-1", "--mat-elevation-2", "--mat-elevation-3", "--mat-pressed", "--mat-well"):
            value = declared(css, name)
            with self.subTest(token=name):
                self.assertIn("--mat-light-x", value)
                self.assertIn("--mat-light-y", value)
                for shadow in value.split(", "):
                    self.assertRegex(shadow.removeprefix("inset "), r"^calc\(var\(--mat-light-x\)")
        # glass and engraved shadows follow the vertical light; no offset is a bare pixel value.
        for material in ("glass", "engraved"):
            css = css_of(material)
            for name in ("--mat-elevation-1", "--mat-elevation-2", "--mat-elevation-3", "--mat-control", "--mat-well"):
                value = declared(css, name)
                with self.subTest(material=material, token=name):
                    self.assertNotRegex(value, r"(?<![-\w(* ])\s-?[1-9]\d*px\s+-?\d+px\s+[1-9]")

    def test_the_gradient_angle_follows_the_light_vector(self):
        for material in SHIPPED:
            self.assertIn("atan2(", declared(css_of(material), "--mat-angle"))

    def test_shade_and_highlight_follow_the_colour_mode(self):
        for material in SHIPPED:
            css = css_of(material)
            for name in ("--mat-shade", "--mat-highlight"):
                with self.subTest(material=material, token=name):
                    self.assertIn("light-dark(", declared(css, name))
        # The two poles come from a palette role by relative colour syntax: no literal colour.
        css = css_of("soft-3d")
        self.assertIn("color(from var(--color-foreground) srgb 0 0 0)", declared(css, "--mat-black"))
        self.assertIn("color(from var(--color-foreground) srgb 1 1 1)", declared(css, "--mat-white"))

    def test_textures_are_a_quoted_svg_data_url_or_none(self):
        self.assertEqual(declared(css_of("soft-3d"), "--mat-texture"), "none")
        for material in ("engraved", "glass"):
            value = declared(css_of(material), "--mat-texture")
            with self.subTest(material=material):
                self.assertRegex(value, r'^url\("data:image/svg\+xml,[^"]+"\)$')
                self.assertNotRegex(value, r"https?:(?!//www\.w3\.org)")

    def test_only_glass_blurs_and_only_glass_is_translucent(self):
        self.assertEqual(declared(css_of("engraved"), "--mat-blur"), "none")
        self.assertEqual(declared(css_of("soft-3d"), "--mat-blur"), "none")
        self.assertIn("blur(", declared(css_of("glass"), "--mat-blur"))
        for name in ("--mat-surface", "--mat-field", "--mat-wash"):
            self.assertIn("transparent", declared(css_of("glass"), name), name)
            self.assertNotIn("transparent", declared(css_of("soft-3d"), name), name)
            self.assertNotIn("transparent", declared(css_of("engraved"), name), name)

    def test_the_decoration_tokens_follow_the_material(self):
        for material in SHIPPED:
            css = css_of(material)
            with self.subTest(material=material):
                self.assertRegex(declared(css, "--deco-paper"), r"^var\(--color-background\)$")
                self.assertRegex(declared(css, "--deco-accent"), r"^var\(--color-primary\)$")
                self.assertRegex(declared(css, "--deco-ink"), r"^(?:var|color-mix)\(")
                self.assertRegex(declared(css, "--deco-soft"), r"^color-mix\(")
                # Cards and figures sit on their own surface; a block with a solid fill fades into that fill.
                paper = [body for _, selector, body in rules(css) if "--deco-paper: var(--mat-paper)" in body]
                self.assertEqual(len(paper), 1)
                slab = "\n".join(body for _, _, body in rules(css) if "--deco-paper: var(--color-primary)" in body)
                self.assertIn("--deco-accent: currentColor", slab)

    def test_the_templates_own_tints_follow_the_material(self):
        for material in SHIPPED:
            css = css_of(material)
            for token in ("--workspace-tinted", "--report-wash", "--landing-surface", "--editorial-tint", "--desk-muted"):
                with self.subTest(material=material, token=token):
                    self.assertRegex(css, rf"{token}: var\(--mat-(?:wash|surface)\)")

    def test_the_templates_hairlines_and_panel_fills_follow_the_material(self):
        # A template draws a boxed section with a hairline from these tokens and fills it from the panel tokens. If the material
        # blanked them the box would vanish and only the section's inset would remain, so a heading would sit off its column.
        for material in SHIPPED:
            css = css_of(material)
            for token in ("--workspace-line", "--desk-line", "--report-rule", "--public-line", "--dashboard-line", "--editorial-rule"):
                with self.subTest(material=material, token=token):
                    self.assertIn(f"{token}: var(--mat-line);", css)
            for token in ("--desk-section-surface", "--public-paper", "--commerce-wash", "--editorial-soft", "--edition-wash"):
                with self.subTest(material=material, token=token):
                    self.assertIn(f"{token}: var(--mat-panel);", css)
                    self.assertNotIn(f"{token}: transparent", css)
            self.assertNotRegex(css, r"section\[data-section-kind\][^{]*\{[^}]*(?:border-color|border):\s*(?:transparent|0|none)")

    def test_a_theme_can_tune_a_material_after_it(self):
        # The theme CSS comes after the material in the layer, so a root rule in it wins over a token here.
        layer = themes.theme_css("clay", mode="light")
        self.assertLess(layer.index("/* material */"), layer.index("/* theme */"))
        self.assertLess(layer.index("/* typography */"), layer.index("/* material */"))


class ComponentTests(unittest.TestCase):
    def combined(self, material):
        return "\n".join(f"{selector} {{{body}}}" for _, selector, body in rules(css_of(material)))

    def test_every_listed_component_is_styled(self):
        # Fragments of the slot selectors in THEME_SLOTS: card, button, field, nav, hero, table, stat, figure.
        fragments = {
            "card": '[class*="-card"]',
            "button": 'a[class*="-button"]',
            "field": 'input:not([type="checkbox"]',
            "nav": "nav a",
            "hero": 'header[class$="-heading"]',
            "table": "main table",
            "stat": '[class$="-stat"]',
            "figure": "figure",
        }
        for material in SHIPPED:
            css = self.combined(material)
            for name, fragment in fragments.items():
                with self.subTest(material=material, component=name):
                    self.assertIn(fragment, css)

    def test_the_component_rules_read_tokens(self):
        for material in SHIPPED:
            for context, selector, body in rules(css_of(material)):
                if selector.startswith(":root") or not re.search(r"box-shadow:", body):
                    continue
                for shadow in re.findall(r"box-shadow:\s*([^;]+);", body):
                    with self.subTest(material=material, selector=selector[:60]):
                        self.assertTrue(
                            shadow.strip() in ("none",) or "var(--mat-" in shadow or shadow.startswith("var("),
                            shadow,
                        )

    def test_the_hero_keeps_a_fill_the_template_paints(self):
        # Soft 3D and glass panel a hero, except the blocks a template fills with one solid colour.
        for material in ("soft-3d", "glass"):
            fill = [selector for _, selector, body in rules(css_of(material))
                    if "background-color: var(--mat-surface)" in body and ":not(" in selector and "header" in selector]
            with self.subTest(material=material):
                self.assertEqual(len(fill), 1)
                self.assertIn('data-workspace-frame="sprint"', fill[0])
        engraved = [body for _, selector, body in rules(css_of("engraved")) if selector.endswith(")") and "main > header" in selector]
        self.assertTrue(any("border: 0" in body for body in engraved), "engraved heroes are ruled, not filled")

    def test_stats_are_not_the_list_around_them(self):
        css = self.combined("soft-3d")
        self.assertIn(':not(dl, [class$="-metrics"])', css)
        self.assertIn(":not(figure picture)", css)

    def test_fields_get_a_boundary_that_is_not_a_shadow(self):
        for material in SHIPPED:
            field = [body for _, selector, body in rules(css_of(material)) if "input:not(" in selector]
            with self.subTest(material=material):
                self.assertTrue(field)
                self.assertRegex(field[0], r"border:\s*1px solid var\(--mat-edge-strong\)")

    def test_cards_stats_figures_and_table_wrappers_keep_a_real_border(self):
        # In forced-colours mode shadows disappear; the border stays, so none of these may set border: 0 or none.
        for material in SHIPPED:
            for _, selector, body in rules(css_of(material)):
                if any(key in selector for key in ('[class*="-card"]', "catalog-table", "figure")) and ":root" not in selector:
                    with self.subTest(material=material, selector=selector[:50]):
                        self.assertNotRegex(body, r"(?<![-\w])border:\s*(?:0|none)\b")

    def test_nothing_changes_the_focus_outline_or_the_reading_order(self):
        for material in SHIPPED:
            css = css_of(material)
            with self.subTest(material=material):
                # The exceptions change its colour or place, never its width: a solid section that has the focus
                # itself has its ring on the page around it, the page filter stands in the solid header of a site's
                # index page, and the ring of a scrolling table takes the colour for the table's own surface, so it
                # stands on that surface.
                self.assertEqual(re.findall(r"[^{};]*outline[^;}]*", css), [
                    " outline-color: var(--color-ring)", " outline-color: var(--ui-focus)", " outline-offset: -3px",
                ])
                self.assertIn(f"{SCOPE} .site-library > header :focus-visible {{ outline-color: var(--ui-focus); }}", css)
                self.assertIn(f"{SCOPE} section:focus-visible {{ outline-color: var(--color-ring); }}", css)
                self.assertNotRegex(css, r"display:\s*none|visibility:\s*hidden|(?<![-\w])order:|position:\s*absolute")

    def test_the_focus_ring_follows_the_surface_it_stands_on(self):
        def ring_on(page, css, target):
            found = [body for _, selector, body in rules(css) if "--ui-focus" in body and page.select(f":is({selector}):is({target})")]
            self.assertTrue(found, target)
            return re.search(r"--ui-focus: ([^;]*);", found[-1]).group(1)

        for material in SHIPPED:
            css = css_of(material)
            for template, block, ink in (("dev-report-owner-weekly", "primary", "on-primary"),
                                         ("transit-service-advisory", "accent", "on-accent")):
                html = render_page.render_page("Habit Tracker", template).replace(
                    "</section>", '<article class="probe"></article><div class="catalog-table"></div></section>')
                html = html.replace("<html", f'<html data-design-theme="{PROBE}"', 1)
                page = template_selectors.parse_html(html)
                with self.subTest(material=material, template=template):
                    solid = ".report-primary section"
                    self.assertEqual(ring_on(page, css, solid), f"var(--color-{ink})")
                    paper = [body for _, selector, body in rules(css)
                             if "--deco-paper" in body and page.select(f":is({selector}):is({solid})")]
                    self.assertIn(f"--deco-paper: var(--color-{block});", paper[-1])
                    self.assertEqual(ring_on(page, css, f"{solid} .probe"), "var(--color-ring)", "a card is light again")
                    self.assertEqual(ring_on(page, css, f"{solid} .catalog-table"), "var(--color-ring)")


class PrintTests(unittest.TestCase):
    def test_everything_but_the_print_reset_is_screen_only(self):
        for material in SHIPPED:
            with self.subTest(material=material):
                found = rules(css_of(material))
                screen = [c for c, _, _ in found if c and c[0] == "@media not print"]
                printed = [c for c, _, _ in found if c == ("@media print",)]
                self.assertEqual(len(screen) + len(printed), len(found), "every rule is screen only or in the print reset")
                self.assertGreater(len(screen), 25)
                self.assertGreaterEqual(len(printed), 3)

    def test_print_resets_the_page_to_ink_on_paper_whatever_the_mode(self):
        for material in SHIPPED:
            printed = {selector: body for context, selector, body in rules(css_of(material)) if context == ("@media print",)}
            with self.subTest(material=material):
                root = printed[f":root{SCOPE}[data-design-theme]"]
                for declaration in ("color-scheme: light", "--color-background: Canvas", "--color-foreground: CanvasText"):
                    self.assertIn(declaration, root)
                ink = [body for body in printed.values() if "background-color: transparent" in body]
                self.assertTrue(ink, "heroes, sections, buttons and links print without a fill")
                self.assertTrue(all("color: CanvasText" in body for body in ink))
                self.assertTrue(all("box-shadow" not in body for body in printed.values()))

    def test_print_leaves_no_shadow_blur_texture_or_translucency_to_apply(self):
        # The tokens and every rule that reads them sit in @media not print, so print gets the template look.
        for material in SHIPPED:
            for context, selector, body in rules(css_of(material)):
                if context == ("@media print",):
                    continue
                self.assertEqual(context[0], "@media not print", selector[:60])
            for _, selector, body in rules(css_of(material)):
                for value in re.findall(r"backdrop-filter:\s*([^;]+);", body):
                    self.assertEqual(value.strip(), "var(--mat-blur)", "blur only through the token, so print and fallbacks reach it")


class MotionTests(unittest.TestCase):
    def test_every_transition_has_a_matching_reduced_motion_reset(self):
        for material in SHIPPED:
            found = rules(css_of(material))
            moving = {selector for context, selector, body in found if "transition:" in body}
            reset = {
                part for context, selector, body in found
                if any("prefers-reduced-motion: reduce" in item for item in context) and re.search(r"transition:\s*none", body)
                for part in themes.split_selectors(selector)
            }
            with self.subTest(material=material):
                self.assertTrue(moving)
                for selector in moving:
                    for part in themes.split_selectors(selector):
                        self.assertIn(part, reset, part[:70])
                css = css_of(material)
                self.assertNotRegex(css, r"@keyframes|animation\s*:", "a material never animates")
                self.assertNotIn("transform", css, "a material never moves a part: press feedback is a shadow")


class ContrastTests(unittest.TestCase):
    def test_control_boundaries_clear_three_to_one_in_every_shipped_palette(self):
        edge = re.search(r"--mat-edge-strong:\s*color-mix\(in srgb, var\(--color-foreground\) (\d+)%, var\(--color-card\)\)",
                         css_of("soft-3d"))
        share = int(edge.group(1)) / 100
        for theme_id in THEME_OF.values():
            for mode in themes.MODES:
                colors = roles(theme_id, mode)
                line = mix(colors["foreground"], colors["card"], share)
                for surface in ("card", "background"):
                    with self.subTest(theme=theme_id, mode=mode, surface=surface):
                        self.assertGreaterEqual(_contrast_ratio(line, colors[surface]), themes.UI_CONTRAST)

    def test_a_boxed_section_stays_a_visible_box_in_every_shipped_palette(self):
        # The hairline (--mat-line) and the panel fill (--mat-wash for the tinted ones) must read against the canvas,
        # so the inset of a boxed section always belongs to a box. Thresholds: 1.3:1 for the line, 1.06:1 for a fill.
        line = {}
        for material in SHIPPED:
            value = declared(css_of(material), "--mat-line")
            line[material] = 0.32 if value == "var(--mat-edge)" else int(re.search(r"var\(--color-foreground\) (\d+)%", value).group(1)) / 100
        for material, theme_id in THEME_OF.items():
            wash = declared(css_of(material), "--mat-wash")
            for mode in themes.MODES:
                colors = roles(theme_id, mode)
                with self.subTest(material=material, mode=mode):
                    mark = mix(colors["foreground"], colors["background"], 0.32 if material == "engraved" else line[material])
                    self.assertGreaterEqual(_contrast_ratio(mark, colors["background"]), 1.3)
                    self.assertGreaterEqual(_contrast_ratio(mark, colors["card"]), 1.3)
                    fill = colors["muted"] if wash == "var(--color-muted)" else mix(colors["card"], colors["background"], 0.58)
                    self.assertGreaterEqual(_contrast_ratio(fill, colors["background"]), 1.06)

    def test_a_raised_button_has_its_own_visible_edge_on_soft_3d(self):
        # The primary fill is the button's boundary: it must clear 3:1 on the surfaces around it.
        for mode in themes.MODES:
            colors = roles("clay", mode)
            for surface in ("card", "background"):
                with self.subTest(mode=mode, surface=surface):
                    self.assertGreaterEqual(_contrast_ratio(colors["primary"], colors[surface]), themes.UI_CONTRAST)

    def test_glass_panels_stay_opaque_enough_for_text_on_the_worst_backdrop(self):
        # A translucent card over a solid block of any palette colour keeps AA for the text it carries.
        css = css_of("glass")
        share = int(re.search(r"--mat-surface:\s*color-mix\(in srgb, var\(--color-card\) (\d+)%", css).group(1)) / 100
        self.assertGreaterEqual(share, 0.78)
        field = int(re.search(r"--mat-field:\s*color-mix\(in srgb, var\(--color-card\) (\d+)%", css).group(1)) / 100
        self.assertGreaterEqual(field, share)
        for mode in themes.MODES:
            colors = roles("prism", mode)
            for backdrop in ("background", "primary", "secondary", "accent", "foreground", "muted"):
                composite = mix(colors["card"], colors[backdrop], share)
                for text, need in (("card_foreground", themes.TEXT_CONTRAST), ("muted_foreground", themes.TEXT_CONTRAST)):
                    with self.subTest(mode=mode, backdrop=backdrop, text=text):
                        self.assertGreaterEqual(_contrast_ratio(colors[text], composite), need)

    def test_glass_has_an_opaque_fallback_and_reduced_transparency_answer(self):
        css = css_of("glass")
        self.assertIn("@supports not (backdrop-filter: blur(1px))", css)
        self.assertIn("@media (prefers-reduced-transparency: reduce)", css)
        for context_text in ("@supports not (backdrop-filter: blur(1px))", "@media (prefers-reduced-transparency: reduce)"):
            body = [body for context, _, body in rules(css) if any(context_text in item for item in context)]
            self.assertTrue(body, context_text)
            self.assertIn("--mat-surface: var(--color-card)", body[0])
            self.assertIn("--mat-field: var(--color-card)", body[0])


class ExpandTests(unittest.TestCase):
    def test_expand_writes_the_scope_the_root_and_the_slots(self):
        css = materials.expand("ROOT { --a: 1; }\nATL %card% { color: red-ish; }\nATL nav a { x: y; }", "demo")
        self.assertIn(':root[data-design-theme="demo"] { --a: 1; }', css)
        self.assertIn(f'[data-design-theme="demo"] :is({themes.THEME_SLOTS["card"]}) {{', css)
        self.assertIn('[data-design-theme="demo"] nav a { x: y; }', css)

    def test_expand_knows_the_groups_and_takes_extra_ones(self):
        css = materials.expand("ATL %slabs% { a: b; }\nATL %mine% { c: d; }", "demo", extra={"mine": ".mine, .yours"})
        self.assertIn(materials.SLABS_PRIMARY, css)
        self.assertIn(materials.SLABS_INK, css)
        self.assertIn(":is(.mine, .yours)", css)

    def test_expand_refines_the_stat_and_figure_slots(self):
        css = materials.expand("ATL %stat% { a: b; }\nATL %figure% { c: d; }", "demo")
        self.assertIn(':not(dl, [class$="-metrics"])', css)
        self.assertIn(":not(figure picture)", css)

    def test_expand_drops_blank_lines_and_ends_with_a_newline(self):
        css = materials.expand("ATL a { x: y; }\n\n\nATL b { x: y; }\n", "demo")
        self.assertNotIn("\n\n", css)
        self.assertTrue(css.endswith("\n"))


class SlabTests(unittest.TestCase):
    def test_the_solid_colour_blocks_the_material_leaves_alone_are_real_markup(self):
        frames, layouts, editorial, roles_seen = set(), set(), set(), set()
        for entry in render_page.library_index():
            html = render_page.render_page(BRIEF, entry["key"])
            frames.update(re.findall(r'data-workspace-frame="([a-z-]+)"', html))
            layouts.update(re.findall(r'data-redesign-layout="([a-z-]+)"', html))
            editorial.update(re.findall(r'data-editorial-view="([a-z-]+)"', html))
            roles_seen.update(re.findall(r'data-workspace-role="([a-z-]+)"', html))
        self.assertTrue(set(materials._SLAB_FRAMES) <= frames, set(materials._SLAB_FRAMES) - frames)
        self.assertTrue({"incident", "weekly", "decision", "investigation", "alert"} <= layouts)
        self.assertTrue({"marquee", "cinema"} <= editorial)
        self.assertIn("verdict", roles_seen)
        self.assertIn(".report-masthead", materials.SLABS_PRIMARY)
        self.assertIn(".workspace-heading", materials.SLABS_PRIMARY)
        self.assertIn(".editorial-header", materials.SLABS_INK)

    def test_the_site_index_header_is_a_solid_block_the_material_leaves_alone(self):
        # A site's index page fills its header with the primary colour and sets white text on it.
        import tempfile

        import render_site

        with tempfile.TemporaryDirectory() as directory:
            site = Path(directory) / "site"
            render_site.export_site("operations dashboard", site, pages=[{"template": "landing"}], design_theme="clay", layout={})
            index = (site / "index.html").read_text(encoding="utf-8")
            css = (site / "index.css").read_text(encoding="utf-8")
        self.assertIn("site-library", index)
        self.assertIn(".site-library > header", css)
        self.assertIn(".site-library > header", materials.SLABS_PRIMARY)
        fill = [selector for _, selector, body in rules(css_of("soft-3d"))
                if "background-color: var(--mat-surface)" in body and "main > header" in selector and ":not(" in selector]
        self.assertEqual(len(fill), 1)
        self.assertIn(".site-library > header", fill[0])


class LayerTests(unittest.TestCase):
    def test_the_whole_layer_of_each_shipped_theme_fits_in_every_mode(self):
        design = render_page._page_design(BRIEF, "Budget")
        for theme_id in THEME_OF.values():
            look = themes.resolve_look(theme_id)
            sizes = [len(themes.theme_css(theme_id, mode=mode, design=design, look=look).encode("utf-8")) for mode in themes.MODES]
            sizes.append(len(themes.theme_css(theme_id, dual=True, design=design, look=look).encode("utf-8")))
            with self.subTest(theme=theme_id):
                self.assertLessEqual(max(sizes), themes.LAYER_BUDGET)

    def test_the_material_sits_between_typography_and_the_decorations(self):
        for theme_id in THEME_OF.values():
            layer = themes.theme_css(theme_id, mode="dark", design=render_page._page_design(BRIEF, "Order"))
            order = [layer.index(marker) for marker in ("/* palette */", "/* typography */", "/* material */", "/* theme */")]
            with self.subTest(theme=theme_id):
                self.assertEqual(order, sorted(order))
                decoration = layer.index("@media not print", layer.index("/* material */") + 20)
                self.assertGreater(decoration, layer.index("/* material */"))


if __name__ == "__main__":
    unittest.main()
