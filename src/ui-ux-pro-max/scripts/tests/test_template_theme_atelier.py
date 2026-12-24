"""Coverage for the ``atelier`` design theme, the first theme built on the theme system.

The generic checks in ``test_template_themes.py`` already run for every registered
theme (the checks and the size budget). These tests pin what is specific to
atelier: the palette and the roles the design leans on, every template rendering
with it, scoping, right-to-left safety, reduced motion, the size budget and a
site export. They follow "Tests a new theme must add" in ``docs/templates/themes.md``.
"""

from html.parser import HTMLParser
import json
from pathlib import Path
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
import template_decoration_sets
import template_decorations
import template_selectors
import template_theme_atelier as atelier
import template_themes as themes
from design_system import _contrast_ratio
from preview import THEME_BASE_LAYER, THEME_LAYER


BRIEF = "B2B analytics SaaS"
SITE_BRIEF = "operations dashboard"
SCOPE = themes.theme_scope("atelier")
TEMPLATES = [entry["key"] for entry in render_page.library_index()]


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
            elif prelude.startswith("@layer"):
                walk(body, context)
            elif not prelude.startswith("@"):
                found.append((context, prelude, body))

    walk(css, ())
    return found


def mix(first, second, share):
    """``color-mix(in srgb, first share%, second)`` for two #RRGGBB colours."""
    a = [int(first[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(second[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(share * x + (1 - share) * y):02X}" for x, y in zip(a, b))


class Dom(HTMLParser):
    """Counts the elements a decoration target selects: enough for the three literal selectors."""

    VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}

    def __init__(self):
        super().__init__()
        self.stack = []
        self.counts = {"main section > h2": 0, "nav a": 0, "main figure": 0, "main blockquote": 0}

    def handle_starttag(self, tag, attrs):
        if tag in self.VOID:
            return
        ancestors = [name for name in self.stack]
        if tag == "h2" and self.stack[-1:] == ["section"] and "main" in ancestors:
            self.counts["main section > h2"] += 1
        if tag == "a" and "nav" in ancestors:
            self.counts["nav a"] += 1
        if tag == "figure" and "main" in ancestors:
            self.counts["main figure"] += 1
        if tag == "blockquote" and "main" in ancestors:
            self.counts["main blockquote"] += 1
        self.stack.append(tag)

    def handle_endtag(self, tag):
        if tag in self.stack:
            while self.stack and self.stack.pop() != tag:
                pass


def render(key, **kwargs):
    return render_page.render_page(BRIEF, key, design_theme="atelier", **kwargs)


class RegistrationTests(unittest.TestCase):
    def test_atelier_is_registered_and_listed(self):
        self.assertIs(themes.get_theme("atelier"), atelier.THEME)
        self.assertEqual([theme.id for theme in themes.list_themes()][:2], ["boring-default", "atelier"])
        summary = themes.theme_summary(atelier.THEME)
        self.assertEqual(summary["typography"], "editorial-serif")
        self.assertEqual(len(summary["decorations"]), len(atelier.DECORATIONS))
        result = subprocess.run(
            [sys.executable, "-B", str(SCRIPTS / "render_page.py"), "--list-themes", "--json"],
            capture_output=True, text=True, timeout=60,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("atelier", [item["id"] for item in json.loads(result.stdout)["themes"]])

    def test_the_theme_passes_every_check(self):
        self.assertEqual(themes.check_theme(atelier.THEME), [])
        self.assertEqual(themes.css_problems(atelier.THEME.css, "atelier"), [])

    def test_the_module_imports_only_what_the_layer_rule_allows(self):
        source = (SCRIPTS / "template_theme_atelier.py").read_text(encoding="utf-8")
        imported = set(re.findall(r"^(?:from|import) (\w+)", source, flags=re.M))
        self.assertTrue(imported <= {"__future__", "re", "template_typography", "template_themes"}, imported)


class DefaultsTests(unittest.TestCase):
    """``--design-theme atelier`` alone gives the finished look: the editorial set, and `still` motion (D18)."""

    def test_atelier_defaults_to_the_editorial_set_and_still_motion(self):
        self.assertEqual((atelier.THEME.decoration_set, atelier.THEME.motion_profile), ("editorial", "still"))
        look = themes.resolve_look("atelier")
        self.assertEqual((look.theme_id, look.decoration_set, look.motion_profile), ("atelier", "editorial", "still"))
        self.assertEqual(look.decorations[:len(atelier.DECORATIONS)], atelier.DECORATIONS)
        self.assertEqual(themes.theme_summary(atelier.THEME)["decoration_set"], "editorial")
        self.assertEqual(themes.theme_summary(atelier.THEME)["motion_profile"], "still")

    def test_the_default_set_adds_only_what_atelier_does_not_place_by_hand(self):
        # heading, figure, quote and table are placed by the theme itself, so the editorial set finds them taken.
        self.assertEqual(template_decoration_sets.place_set("editorial", atelier.THEME), ())
        self.assertEqual(themes.resolve_look("atelier").decorations, atelier.DECORATIONS)

    def test_explicit_values_win_and_none_turns_a_part_off(self):
        joy = themes.resolve_look("atelier", "joy", "lively")
        self.assertEqual((joy.decoration_set, joy.motion_profile), ("joy", "lively"))
        self.assertEqual(joy.decorations[:len(atelier.DECORATIONS)], atelier.DECORATIONS)
        off = themes.resolve_look("atelier", "none", "none")
        self.assertEqual((off.theme_id, off.decoration_set, off.motion_profile), ("atelier", None, None))
        self.assertEqual(off.decorations, atelier.DECORATIONS)

    def test_the_boring_default_theme_keeps_no_defaults(self):
        default = themes.get_theme(themes.DEFAULT_THEME)
        self.assertEqual((default.decoration_set, default.motion_profile), (None, None))

    def test_a_default_page_carries_the_motion_profile_and_turning_it_off_removes_it(self):
        html = render("landing")
        self.assertIn('data-motion-profile="still"', html)
        self.assertNotIn("animation-timeline", html)   # still: no scroll reveal, so a capture shows every section
        plain = render("landing", decoration_set="none", motion_profile="none")
        self.assertNotIn("data-motion-profile", plain)
        self.assertIn('data-design-theme="atelier"', plain)

    def test_every_look_of_atelier_stays_within_the_layer_budget_in_both_modes_and_for_a_site(self):
        design = render_page._page_design(BRIEF, "Budget")
        for set_id in (None, "none", "quiet", "editorial", "joy"):
            look = themes.resolve_look("atelier", set_id)
            with self.subTest(set=set_id):
                sizes = [len(themes.theme_css("atelier", mode=mode, design=design, look=look).encode("utf-8"))
                         for mode in themes.MODES]
                sizes.append(len(themes.theme_css("atelier", dual=True, design=design, look=look).encode("utf-8")))
                self.assertLessEqual(max(sizes), themes.LAYER_BUDGET, sizes)

    def test_joy_places_one_hero_celebration_on_the_first_hero_and_the_budget_ends_it_there(self):
        look = themes.resolve_look("atelier", "joy")
        placed = look.decorations[len(atelier.DECORATIONS):]
        # A delight is a single moment: its target is the first hero only, which makes the confetti too big
        # for what atelier has left, so the streamers are placed instead.
        self.assertEqual([item for item, _ in placed], ["streamer-curls"])
        self.assertEqual(themes.first_of_base(placed[0][1]), " ".join(themes.THEME_SLOTS["hero"].split()))
        self.assertGreater(themes.layer_bytes(atelier.THEME, look.decorations), 63_000)


class PaletteTests(unittest.TestCase):
    def roles(self, mode):
        return {name.replace("-", "_")[len("__color_"):]: value for name, value in atelier.PALETTE[mode].items()}

    def test_both_modes_are_complete_and_pass_aa(self):
        self.assertEqual(themes.palette_problems(atelier.PALETTE), [])

    def test_the_design_leans_on_these_roles(self):
        light, dark = atelier.PALETTE["light"], atelier.PALETTE["dark"]
        self.assertEqual(light["--color-background"], "#F5EFE4")      # warm paper
        self.assertEqual(light["--color-foreground"], "#1C1915")      # warm ink
        self.assertEqual(light["--color-primary"], "#B4432A")         # terracotta
        self.assertEqual(light["--color-secondary"], "#3E5B4C")       # deep olive
        self.assertEqual(dark["--color-background"], "#171411")       # night studio
        self.assertEqual(dark["--color-foreground"], "#F2EADB")       # cream
        self.assertEqual(dark["--color-primary"], "#E27651")          # ember

    def test_the_card_is_a_shade_lighter_than_the_canvas_in_both_modes(self):
        for mode in themes.MODES:
            colors = self.roles(mode)
            with self.subTest(mode=mode):
                self.assertGreater(_contrast_ratio(colors["card"], "#000000"), _contrast_ratio(colors["background"], "#000000"))
                self.assertLess(_contrast_ratio(colors["card"], colors["background"]), 1.2, "a shade, not a box")

    def test_the_accent_reads_as_text_on_the_canvas_and_the_card_in_both_modes(self):
        # Headings, rules and the tab on a card are drawn in --color-primary, so it must hold as text too.
        for mode in themes.MODES:
            colors = self.roles(mode)
            for surface in ("background", "card"):
                with self.subTest(mode=mode, surface=surface):
                    self.assertGreaterEqual(_contrast_ratio(colors["primary"], colors[surface]), themes.TEXT_CONTRAST)

    def test_the_hairline_rule_stays_visible_against_the_paper(self):
        # --atelier-rule is the ink at 22% over the canvas; a rule must still read as a line.
        for mode in themes.MODES:
            colors = self.roles(mode)
            rule = mix(colors["foreground"], colors["background"], 0.22)
            with self.subTest(mode=mode):
                self.assertGreaterEqual(_contrast_ratio(rule, colors["background"]), 1.25)

    def test_a_brand_seed_replaces_only_the_roles_it_sets_and_only_when_readable(self):
        readable = {"primary": "#2F4F8F", "on_primary": "#FFFFFF", "ring": "#2F4F8F"}
        colors = themes.effective_colors("atelier", "light", {"light": readable})
        self.assertEqual(colors["primary"], "#2F4F8F")
        self.assertEqual(colors["background"], "#F5EFE4")
        self.assertEqual(colors["secondary"], "#3E5B4C")
        too_pale = {"primary": "#F0E8D8", "on_primary": "#1C1915", "ring": "#F0E8D8"}
        kept = themes.effective_colors("atelier", "light", {"light": too_pale})
        self.assertEqual(kept["primary"], "#B4432A")


class RenderTests(unittest.TestCase):
    def test_every_template_renders_in_light_and_dark(self):
        self.assertEqual(len(TEMPLATES), 201)
        for key in TEMPLATES:
            for mode in themes.MODES:
                html = render(key, palette_mode=mode)
                head = html.split("<body", 1)[0]
                with self.subTest(template=key, mode=mode):
                    self.assertRegex(head, r'<html[^>]*data-design-theme="atelier"')
                    self.assertEqual(html.count(f"@layer {THEME_LAYER} {{"), 1)
                    self.assertEqual(html.count(f"@layer {THEME_BASE_LAYER} {{"), 1)
                    self.assertIn(f":root{SCOPE}", html)

    def test_the_mode_switches_the_palette(self):
        light, dark = render("landing", palette_mode="light"), render("landing", palette_mode="dark")
        self.assertIn("--color-background: #F5EFE4;", light)
        self.assertIn("--color-background: #171411;", dark)
        self.assertNotIn("--color-background: #171411;", light)

    def test_persian_right_to_left_renders_with_the_theme(self):
        for key in ("landing", "content", "dashboard", "dev-report-owner-weekly", "account-sign-in"):
            html = render(key, language="fa", rtl=True)
            with self.subTest(template=key):
                self.assertIn('dir="rtl"', html)
                self.assertIn('data-design-theme="atelier"', html)
                self.assertIn(f"{SCOPE} :where", html, "typography rules reach the page")

    def test_a_default_render_is_untouched(self):
        plain = render_page.render_page(BRIEF, "landing")
        self.assertNotIn("atelier", plain)
        self.assertEqual(plain, render_page.render_page(BRIEF, "landing", design_theme="boring-default"))


def styles_on(page, selector):
    """The declarations atelier's own screen CSS puts on the first element a selector matches, in source order."""
    node = page.select(selector)[0]
    return "\n".join(
        body for context, prelude, body in rules(atelier.CSS)
        if context != ("@media print",) and any(page.matches(node, part) for part in themes.split_selectors(prelude))
    )


class PresentationTests(unittest.TestCase):
    """The width and density an author chooses win over atelier's own page width and rhythm."""

    WIDTH = re.compile(r"(?<![-\w])(?:max-)?inline-size:")

    def page(self, key="dev-report-owner-weekly", **options):
        return template_selectors.parse_html(render(key, presentation=options or None))

    def test_a_chosen_width_replaces_the_width_of_the_theme(self):
        self.assertIn("inline-size: min(calc(100% - 2 * var(--atelier-gutter)), var(--atelier-width))",
                      styles_on(self.page(), "main"))
        for width in ("reading", "standard", "wide"):
            with self.subTest(width=width):
                self.assertNotRegex(styles_on(self.page(width=width), "main"), self.WIDTH)

    def test_a_reading_column_gets_the_smaller_display_size_of_a_narrow_page(self):
        narrow = "font-size: clamp(2.25rem, 1rem + 3.4vw, 3.6rem);"
        self.assertIn(narrow, styles_on(self.page("account-sign-in"), "main h1"))
        self.assertIn(narrow, styles_on(self.page(width="reading"), "main h1"))
        landing = [styles_on(self.page("landing", **options), "#landing-title") for options in ({}, {"width": "reading"})]
        self.assertEqual(["5.75rem" in css for css in landing], [True, False], "a hero title follows the column too")
        for options in ({}, {"width": "wide"}, {"density": "compact"}):
            with self.subTest(options=options):
                self.assertNotIn(narrow, styles_on(self.page(**options), "main h1"))

    def test_a_chosen_density_sets_the_gaps_and_the_padding(self):
        # The density rule of the base layer sets the three tokens on main. The theme must not set them there again,
        # and every padding must read the token first.
        self.assertIn("--presentation-gap: var(--atelier-flow);", styles_on(self.page(), ":root"))
        for density in ("compact", "comfortable", "spacious"):
            page = self.page("dev-dashboard-sprint-health", density=density)
            main, section = styles_on(page, "main"), styles_on(page, "main section[data-section-kind]")
            with self.subTest(density=density):
                self.assertNotRegex(main, r"--presentation-[\w-]+:")
                self.assertEqual(re.findall(r"--workspace-gutter: ([^;]+);", main)[-1], "var(--presentation-gap)")
                for css, token in ((main, "page-padding"), (section, "panel-padding")):
                    paddings = re.findall(r"(?<![-\w])padding-block: ([^;]+);", css)
                    self.assertTrue(paddings)
                    self.assertTrue(all(value.startswith(f"var(--presentation-{token}, ") for value in paddings), paddings)
        self.assertEqual(re.findall(r"--workspace-gutter: ([^;]+);", styles_on(self.page(), "main")), ["var(--atelier-gap)"])


class ScopeAndCssTests(unittest.TestCase):
    def test_every_rule_of_the_theme_layer_is_under_the_theme_attribute(self):
        # The decorations wrap a target list in :is(), each part already scoped, and the script-safety
        # rules start with :is(scope, scope *): so read the first balanced :is() group of such a part.
        def group(text):
            depth = 0
            for index, char in enumerate(text):
                depth += char == "("
                depth -= char == ")"
                if depth == 0:
                    return text[4:index]
            return text[4:]

        def scoped(selector):
            for part in themes.split_selectors(selector):
                if part.startswith((SCOPE, f":root{SCOPE}")):
                    continue
                if not part.startswith(":is(") or not scoped(group(part)):
                    return False
            return True

        for mode in themes.MODES:
            layer = themes.theme_css("atelier", mode=mode)
            selectors = [selector for _, selector, _ in rules(layer)]
            with self.subTest(mode=mode):
                self.assertGreater(len(selectors), 100)
                self.assertEqual([selector[:80] for selector in selectors if not scoped(selector)], [])

    def test_the_theme_css_has_no_physical_left_or_right(self):
        self.assertIsNone(themes._PHYSICAL.search(re.sub(r"/\*.*?\*/", "", atelier.THEME.css)))
        self.assertNotRegex(atelier.CSS, r"\b(?:margin|padding|border)-(?:left|right)\b")
        self.assertNotRegex(atelier.CSS, r"(?<![-\w])(?:left|right)\s*:")
        self.assertNotRegex(atelier.CSS, r"\b(?:float|text-align)\s*:\s*(?:left|right)\b")
        # A mirrored gradient is written per direction; every other axis is logical.
        self.assertEqual(len(re.findall(r":dir\(rtl\)", atelier.CSS)), 1)

    def test_the_card_tab_and_background_start_at_the_start_edge_in_both_directions(self):
        css = atelier.CSS
        self.assertIn(":dir(rtl) { background-position: 100% 0, 0 0; }", css)
        self.assertIn("background-position: 0 0, 0 0;", css)

    def test_print_resets_the_page_to_ink_on_paper(self):
        found = rules(atelier.CSS)
        printed = {selector: body for context, selector, body in found if context == ("@media print",)}
        self.assertTrue(printed)
        root = next(body for selector, body in printed.items() if selector == f":root{SCOPE}[data-design-theme]")
        for declaration in ("color-scheme: light", "--color-background: Canvas", "--color-foreground: CanvasText"):
            self.assertIn(declaration, root)
        blocks = [body for selector, body in printed.items() if "data-redesign-layout" in selector]
        self.assertEqual(len(blocks), 1)
        self.assertIn("background-color: transparent", blocks[0], "colour blocks print as outlined boxes")
        self.assertIn("color: CanvasText", blocks[0])

    def test_the_focus_ring_shows_on_the_solid_blocks(self):
        # The ring stands outside the button, so on a solid block it must differ from the block and not from the paper.
        for key, block, ink in (
            ("quality-incident-timeline", "primary", "on_primary"),
            ("event-festival-lineup", "foreground", "background"),
        ):
            page = template_selectors.parse_html(render(key))
            solid = f"background-color: var(--color-{block});"
            css = next(
                css for css in (styles_on(page, f".{name}") for node in page.elements for name in sorted(node.classes))
                if solid in css and "--ui-focus:" in css
            )
            self.assertIn(f"--ui-focus: var(--color-{ink.replace('_', '-')});", css)
            for mode in themes.MODES:
                colors = themes.effective_colors("atelier", mode)
                with self.subTest(template=key, mode=mode):
                    self.assertGreaterEqual(themes._contrast_ratio(colors[ink], colors[block]), 3)
        self.assertEqual(atelier.CSS.count("--ui-focus:"), 3, "one per kind of solid block")
        rings = re.findall(r":focus-visible \{ outline: ([^;]*);", atelier.CSS)
        self.assertEqual(rings, ["2px solid var(--ui-focus, var(--color-ring))"] * 2, "links and buttons, and fields")
        # A solid section that takes the focus itself has its ring on the paper around it.
        page = template_selectors.parse_html(render("dev-report-owner-weekly"))
        ring = [css for css in styles_on(page, "main .report-primary section[tabindex]").splitlines() if "outline" in css]
        self.assertIn("outline-color: var(--color-ring);", ring[-1])

    def test_the_colour_check_no_longer_mistakes_white_space_for_a_colour(self):
        css = f"{SCOPE} main p {{ white-space: nowrap; }}"
        self.assertEqual(themes.css_problems(css, "atelier"), [])
        for colour in ("white", "red", "Navy"):
            self.assertTrue(themes.css_problems(f"{SCOPE} main p {{ color: {colour}; }}", "atelier"))

    def test_no_important_no_literal_colour_no_outline_removal(self):
        css = atelier.CSS
        self.assertNotIn("!important", css)
        self.assertNotRegex(css, r"outline\s*:\s*(?:none|0)\b")
        self.assertNotRegex(css, r"#[0-9a-fA-F]{3,8}\b")
        self.assertNotRegex(css, r"\brgba?\(")

    def test_focus_is_a_visible_ring_of_at_least_two_pixels(self):
        focus = [body.strip() for _, selector, body in rules(atelier.CSS) if ":focus-visible" in selector]
        recolored = "outline-color: var(--color-ring);"    # a focused solid section keeps the width of its ring
        self.assertEqual(focus.count(recolored), 1)
        focus.remove(recolored)
        self.assertGreaterEqual(len(focus), 2)
        for body in focus:
            match = re.search(r"outline:\s*(\d+)px solid var\((?:--ui-focus, var\()?--color-ring\)", body)
            self.assertIsNotNone(match, body)
            self.assertGreaterEqual(int(match.group(1)), 2)

    def test_every_transition_has_a_matching_reduced_motion_reset(self):
        found = rules(atelier.CSS)
        moving = {selector for context, selector, body in found if not context and "transition:" in body}
        reset = {
            part for context, selector, body in found
            if any("prefers-reduced-motion: reduce" in item for item in context) and re.search(r"transition:\s*none", body)
            for part in themes.split_selectors(selector)
        }
        self.assertTrue(moving)
        for selector in moving:
            for part in themes.split_selectors(selector):
                with self.subTest(selector=part[:70]):
                    self.assertIn(part, reset)
        self.assertNotRegex(atelier.CSS, r"@keyframes|animation\s*:", "atelier only moves on hover and focus")

    def test_the_size_budget_holds_in_every_mode_and_for_a_dual_site(self):
        self.assertLessEqual(len(atelier.THEME.css.encode("utf-8")), themes.CSS_BUDGET)
        design = render_page._page_design(BRIEF, "Budget")
        sizes = [len(themes.theme_css("atelier", mode=mode, design=design).encode("utf-8")) for mode in themes.MODES]
        sizes.append(len(themes.theme_css("atelier", dual=True, design=design).encode("utf-8")))
        self.assertLessEqual(max(sizes), themes.LAYER_BUDGET)

    def test_the_theme_css_order_is_palette_typography_decorations_then_its_own_rules(self):
        layer = themes.theme_css("atelier", mode="light")
        order = [layer.index(marker) for marker in ("/* palette */", "/* typography */", "@media not print", "/* theme */")]
        self.assertEqual(order, sorted(order))


class DesignDecisionTests(unittest.TestCase):
    def test_the_hero_heading_does_not_collide_with_the_intro(self):
        # The landing hero h1 used line-height 1.02 and a 0 margin, so descenders met the intro paragraph.
        heading = next(body for _, selector, body in rules(atelier.CSS) if selector == f"{SCOPE} main h1")
        self.assertGreaterEqual(float(re.search(r"line-height:\s*([\d.]+)", heading).group(1)), 1.05)
        self.assertRegex(heading, r"margin-block:\s*0 0\.3\d*em")
        self.assertRegex(heading, r"padding-block-end:\s*0\.\d+em")
        self.assertIn("text-wrap: balance", heading)

    def test_corners_are_nearly_square(self):
        radii = set(re.findall(r"border-radius:\s*([^;]+);", atelier.CSS))
        self.assertTrue(radii <= {"2px", "0"}, radii)
        self.assertIn("--ui-control-radius: 2px", atelier.CSS)
        self.assertIn("--ui-panel-radius: 2px", atelier.CSS)

    def test_typography_is_the_editorial_serif_with_a_sans_for_controls(self):
        self.assertEqual(atelier.THEME.typography, "editorial-serif")
        self.assertIn(atelier.template_typography.TYPE_PRESETS["humanist-sans"].body, atelier.CSS)
        css = themes.theme_css("atelier", mode="light")
        self.assertIn("--font-heading:", css)
        self.assertIn("font-variant-caps: all-small-caps", atelier.CSS)
        self.assertRegex(atelier.CSS, r"tabular-nums")

    def test_seven_quiet_decorations_all_exist_and_never_share_a_channel(self):
        known = template_decorations.decorations()
        self.assertEqual(len(atelier.DECORATIONS), 7)
        self.assertEqual([item[0] for item in atelier.DECORATIONS], [
            "paper-grain", "hairline-double-rule", "heading-rule", "table-header-rule",
            "quote-mark", "grow-underline", "passe-partout",
        ])
        seen = {}
        for decoration_id, target in atelier.DECORATIONS:
            self.assertIn(decoration_id, known)
            selector = themes.THEME_SLOTS.get(target, target)
            for channel in known[decoration_id].uses:
                self.assertNotIn((selector, channel), seen, f"{decoration_id} shares {channel} on {target}")
                seen[(selector, channel)] = decoration_id

    def test_decoration_targets_match_elements_in_the_templates(self):
        totals = {}
        for key in TEMPLATES:
            dom = Dom()
            dom.feed(render(key))
            for selector, count in dom.counts.items():
                totals[selector] = totals.get(selector, 0) + (1 if count else 0)
        for target in ("main section > h2", "nav a", "main figure", "main blockquote"):
            with self.subTest(target=target):
                self.assertGreater(totals[target], 10, f"{target} matches in {totals[target]} templates")
        slot_targets = {target for _, target in atelier.DECORATIONS if target in themes.THEME_SLOTS}
        self.assertEqual(slot_targets, {"page", "hero", "table", "quote"})

    def test_the_theme_css_leaves_the_channels_of_its_decorations_alone(self):
        channels = {
            "background": re.compile(r"(?<![-\w])background(?:-image|-size|-position|-repeat)?\s*:"),
            "border": re.compile(r"(?<![-\w])border(?:-block-end)?\s*:"),
        }
        for decoration_id, target in atelier.DECORATIONS:
            decoration = template_decorations.decorations()[decoration_id]
            resolved = themes.target_selector(target, "atelier")
            for _, selector, body in rules(atelier.CSS):
                if selector.strip() != resolved:
                    continue
                for channel in decoration.uses:
                    if channel in channels:
                        with self.subTest(decoration=decoration_id, channel=channel):
                            self.assertIsNone(channels[channel].search(body), f"{selector} sets {channel}")
        # The page and the hero carry a background image from a decoration: the theme sets only the colour.
        hero = next(body for _, selector, body in rules(atelier.CSS) if selector.startswith(f"{SCOPE} :is(main > header"))
        self.assertIn("background-color: transparent", hero)
        self.assertIsNone(re.search(r"(?<![-\w])background\s*:", hero))

    def test_decoration_tokens_follow_the_palette(self):
        for token in ("--deco-ink", "--deco-accent", "--deco-soft", "--deco-paper"):
            self.assertRegex(atelier.CSS, rf"{token}: (?:var\(|color-mix\()")

    def test_colour_blocks_keep_their_text_readable(self):
        # Blocks the templates fill with a solid colour get that colour and its own text colour back.
        css = atelier.CSS
        self.assertRegex(css, r"%s[^{]*\{ background-color: var\(--color-primary\); color: var\(--color-on-primary\); \}" % re.escape(SCOPE))
        self.assertIn("background-color: var(--color-accent); color: var(--color-on-accent);", css)
        self.assertIn("background-color: var(--color-foreground); color: var(--color-background);", css)
        self.assertIn("--deco-accent: currentColor", css)

    def test_a_hovered_button_on_a_primary_block_keeps_a_readable_label_with_a_brand_colour(self):
        # A brand primary is checked at 4.5:1 only against its own text colour; against the card it may be 3:1.
        page = template_selectors.parse_html(render("quality-incident-timeline"))
        button = page.select(".report-masthead a")[0]
        hover = [body for context, selector, body in rules(atelier.CSS) if not context and any(
            part.endswith(":hover") and page.matches(button, part) for part in themes.split_selectors(selector))][-1]
        text, fill = (re.search(rf"(?<![-\w]){name}: var\(--color-([\w-]+)\);", hover) for name in ("color", "background-color"))
        self.assertTrue(text and fill, hover)
        for mode in themes.MODES:
            for seed in ("#2563EB", "#E11D48", "#DB2777"):
                design = render_page._page_design(BRIEF, "x", palette_mode=mode, brand_colors=[seed])
                colors = themes.effective_colors("atelier", mode, {mode: themes.brand_roles_from_design(design, [seed])})
                with self.subTest(mode=mode, seed=seed):
                    self.assertEqual(colors["primary"], seed)
                    ratio = _contrast_ratio(colors[text.group(1).replace("-", "_")], colors[fill.group(1).replace("-", "_")])
                    self.assertGreaterEqual(ratio, themes.TEXT_CONTRAST)

    def test_narrow_pages_are_real_templates(self):
        self.assertTrue(set(atelier._NARROW_PAGES) <= set(TEMPLATES))

    def test_the_theme_keeps_the_site_and_book_hooks_it_overrides(self):
        for hook in ("--book-panel", "--book-lime", "--editorial-hue", "--report-wash", "--workspace-line", "--public-tint"):
            self.assertIn(hook, atelier.CSS)


class SiteTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)

    def export(self, name="site", **kwargs):
        site = self.root / name
        render_site.export_site(
            SITE_BRIEF, site, pages=[{"template": "landing"}, {"template": "dashboard"}],
            design_theme="atelier", layout={}, **kwargs,
        )
        return site

    def test_a_site_export_has_the_theme_file_and_links_it(self):
        site = self.export()
        theme = (site / "assets" / "design-theme.css").read_text(encoding="utf-8")
        self.assertTrue(theme.startswith(f"@layer {THEME_BASE_LAYER}, {THEME_LAYER};\n@layer {THEME_LAYER} {{"))
        self.assertIn("--color-primary: #B4432A;", theme)
        for relative in ("index.html", "pages/landing/index.html", "pages/dashboard/index.html"):
            html = (site / relative).read_text(encoding="utf-8")
            with self.subTest(page=relative):
                self.assertIn('data-design-theme="atelier"', html.split("<head>")[0])
                self.assertIn("design-theme.css", html)

    def test_the_layout_footer_and_navigation_sit_under_the_theme(self):
        site = self.export()
        theme = (site / "assets" / "design-theme.css").read_text(encoding="utf-8")
        self.assertIn(f"{SCOPE} nav a", theme, "the navigation decoration and styles reach the site header")
        self.assertIn("background-size: 0% 2px, 100% 1px", theme)
        html = (site / "pages" / "landing" / "index.html").read_text(encoding="utf-8")
        self.assertIn("site-layout", html)

    def test_the_site_index_header_keeps_its_colour_block(self):
        # The index header is filled with the primary colour and carries on-primary text; the general
        # rules open every other header, so the theme gives this one its colour back.
        site = self.export()
        theme = (site / "assets" / "design-theme.css").read_text(encoding="utf-8")
        block = [body for _, selector, body in rules(theme) if ".site-library > header" in selector]
        self.assertTrue(any("background-color: var(--color-primary)" in body and "var(--color-on-primary)" in body
                            for body in block), block)
        self.assertIn(".site-library > header", (site / "index.css").read_text(encoding="utf-8"))

    def test_a_switchable_site_carries_both_palettes_under_the_mode_selectors(self):
        site = self.export("dual", themes={"default": "light"})
        theme = (site / "assets" / "design-theme.css").read_text(encoding="utf-8")
        self.assertIn(f':root[data-uipro-theme="light"]{SCOPE}, :root:not([data-uipro-theme]){SCOPE} {{', theme)
        self.assertIn(f':root[data-uipro-theme="dark"]{SCOPE} {{', theme)
        self.assertIn(f':root[data-uipro-theme="system"]{SCOPE}', theme)
        self.assertIn("--color-background: #F5EFE4;", theme)
        self.assertIn("--color-background: #171411;", theme)


if __name__ == "__main__":
    unittest.main()
