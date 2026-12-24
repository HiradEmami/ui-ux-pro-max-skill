import re
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import template_decorations
import template_decorations_accents
from template_decorations import check, decoration_css

ROUND_ONE_IDS = (
    "marker-highlight", "squiggle-link", "grow-underline", "hand-underline", "hatched-highlight",
    "pill-tag", "heading-brackets", "focus-glow", "circled-word", "dog-ear",
    "gradient-hairline", "tape-strip", "spotlight", "corner-dots", "orbit-rings",
    "sparkle-marks", "geometry-cluster", "blob-glow", "arrow-doodle", "sticker-burst",
)
# Round two appends thirty entries after the first twenty: text highlights and heading marks first, then links,
# buttons, cards, data and page accents, with the bolder hero pieces last.
ROUND_TWO_IDS = (
    "double-underline", "full-stop-dot", "gradient-text", "keyline-selection", "ink-wash",
    "diagonal-strike", "label-tab", "heading-star", "slant-bars", "tint-wipe-link",
    "link-arrow", "two-tone-focus", "inner-keyline-button", "tactile-press", "tear-off-stub",
    "border-glint", "lift-shadow", "start-stripe", "card-index", "sheen-sweep",
    "corner-ribbon", "edge-light", "row-marker", "progress-hairline", "stat-sparkline",
    "step-markers", "scroll-progress", "guide-lines", "ghost-numeral", "horizon-halo",
)
EXPECTED_IDS = ROUND_ONE_IDS + ROUND_TWO_IDS
MOTION_IDS = {
    "grow-underline", "focus-glow", "sparkle-marks", "geometry-cluster", "arrow-doodle", "sticker-burst",
    "tint-wipe-link", "link-arrow", "inner-keyline-button", "tactile-press", "tear-off-stub", "border-glint",
    "lift-shadow", "start-stripe", "sheen-sweep", "row-marker", "scroll-progress",
}
# These draw something that is not mirror-symmetric, so each must carry a :dir(rtl) override.
DIRECTIONAL_IDS = (
    "dog-ear", "gradient-hairline", "hatched-highlight", "corner-dots", "orbit-rings", "blob-glow",
    "spotlight", "tape-strip", "arrow-doodle",
    "gradient-text", "diagonal-strike", "slant-bars", "tint-wipe-link", "link-arrow", "tear-off-stub",
    "border-glint", "sheen-sweep", "corner-ribbon", "edge-light", "row-marker", "progress-hairline",
    "scroll-progress",
)

ITEMS = template_decorations_accents.DECORATIONS


def _gradient_heads(css):
    """Yield (kind, first argument) of every gradient call, reading to the first top-level comma."""
    for match in re.finditer(r"(?:repeating-)?(linear|radial|conic)-gradient\(", css):
        depth, index, start = 1, match.end(), match.end()
        while index < len(css) and depth:
            char = css[index]
            if char == "(":
                depth += 1
            elif char == ")":
                depth -= 1
            elif char == "," and depth == 1:
                break
            index += 1
        yield match.group(1), css[start:index].strip()


def _is_physical_gradient(kind, head):
    """True when a gradient points or is centred somewhere that does not mirror by itself."""
    if kind == "radial":
        position = re.search(r"\bat\s+(\S+)", head)
        return bool(position) and position.group(1) not in ("50%", "center")
    if kind == "conic":
        return True
    angle = re.fullmatch(r"(-?\d+(?:\.\d+)?)deg", head)
    if angle:
        return float(angle.group(1)) % 180 != 0
    return bool(re.search(r"\bto\s+(?:left|right|(?:top|bottom)\s+(?:left|right))\b", head))


def _rules(css):
    """Return (selector, body) for every flat rule in a template, including rules inside @media."""
    return [(match.group(1).strip(), match.group(2)) for match in re.finditer(r"([^{}]+)\{([^{}]*)\}", css)]


class AccentFamilyTest(unittest.TestCase):
    def test_the_family_has_valid_entries_in_the_agreed_order(self):
        self.assertEqual(len(ITEMS), len(EXPECTED_IDS))
        self.assertEqual(tuple(item.id for item in ITEMS), EXPECTED_IDS)
        self.assertEqual(len({item.id for item in ITEMS}), len(EXPECTED_IDS))
        self.assertEqual(tuple(item.id for item in ITEMS[:20]), ROUND_ONE_IDS)
        self.assertEqual(check(ITEMS), [])

    def test_every_entry_belongs_to_the_accents_family_and_both_kinds_are_used(self):
        self.assertEqual({item.family for item in ITEMS}, {"accents"})
        kinds = {item.kind for item in ITEMS}
        self.assertEqual(kinds, {"accent", "highlight"})
        self.assertEqual(sum(item.kind == "highlight" for item in ITEMS), 9)
        self.assertEqual(len(ITEMS), 50)

    def test_the_set_covers_the_slots_accents_are_meant_for(self):
        targets = {target for item in ITEMS for target in item.targets}
        self.assertTrue({"hero", "heading", "link", "button", "card", "figure", "table", "list", "page", "nav"} <= targets)

    def test_every_entry_is_offline(self):
        for item in ITEMS:
            with self.subTest(item.id):
                css = template_decorations.expand(item.css, ".x")
                self.assertNotIn("@import", css)
                outside = re.sub(r'url\("data:image/svg\+xml[^"]*"\)', "", css)
                self.assertNotIn("url(", outside)
                self.assertNotRegex(outside, r"https?:")

    def test_no_entry_changes_the_text_colour_of_its_target(self):
        # A pseudo-element that draws generated text (a counter) may set its own colour; the target never does.
        for item in ITEMS:
            with self.subTest(item.id):
                for selector, body in _rules(item.css):
                    if not re.search(r"::(?:before|after)\b", selector):
                        self.assertNotRegex(body, r"(?<![-\w])color\s*:", selector)

    def test_uses_names_every_pseudo_element_the_css_draws(self):
        for item in ITEMS:
            with self.subTest(item.id):
                for pseudo in ("::before", "::after"):
                    self.assertEqual(pseudo in item.css, pseudo in item.uses, f"{pseudo} in css vs uses")

    def test_an_absolutely_positioned_pseudo_element_ignores_the_pointer(self):
        for item in ITEMS:
            with self.subTest(item.id):
                for selector, body in _rules(item.css):
                    if re.search(r"::(?:before|after)\b", selector) and re.search(r"position\s*:\s*(?:absolute|fixed)", body):
                        self.assertRegex(body, r"pointer-events\s*:\s*none", selector)


class PlacementTest(unittest.TestCase):
    def setUp(self):
        registry = {item.id: item for item in ITEMS}
        patcher = mock.patch.object(template_decorations, "_REGISTRY", registry)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_every_entry_places_on_a_single_selector(self):
        for item in ITEMS:
            with self.subTest(item.id):
                css = decoration_css(item.id, ".theme-hero")
                self.assertTrue(css.startswith("@media not print {\n"))
                self.assertTrue(css.rstrip().endswith("}"))
                self.assertEqual(css.count("{"), css.count("}"))
                self.assertIn(".theme-hero", css)
                self.assertNotRegex(css, r"%[A-Z]+%")
                if "%ACCENT%" in item.css:
                    self.assertIn("var(--deco-accent", css)

    def test_every_entry_places_on_a_selector_list(self):
        for item in ITEMS:
            with self.subTest(item.id):
                css = decoration_css(item.id, ".theme-hero, .theme-card")
                self.assertTrue(css.startswith("@media not print {\n"))
                self.assertEqual(css.count("{"), css.count("}"))
                self.assertIn(":is(.theme-hero, .theme-card)", css)
                # No rule may start with a bare list member, which would leave a pseudo-element on only the last one.
                self.assertNotRegex(css, r"(?m)^\s*\.theme-hero\s*,")
                self.assertNotRegex(css, r"%[A-Z]+%")

    def test_a_pseudo_element_rule_stays_attached_to_the_whole_list(self):
        css = decoration_css("sparkle-marks", ".a, .b")
        self.assertIn(":is(.a, .b)::before", css)


class MotionTest(unittest.TestCase):
    def test_the_motion_flag_matches_the_css(self):
        for item in ITEMS:
            with self.subTest(item.id):
                has_motion = bool(re.search(r"\banimation\b|@keyframes|\btransition\b", item.css))
                self.assertEqual(item.motion, has_motion)

    def test_every_motion_entry_turns_its_motion_off_for_reduced_motion(self):
        moving = [item for item in ITEMS if item.motion]
        self.assertEqual({item.id for item in moving}, MOTION_IDS)
        for item in moving:
            with self.subTest(item.id):
                match = re.search(r"@media \(prefers-reduced-motion: reduce\) \{(.*)\}\s*$", item.css.strip(), re.S)
                self.assertIsNotNone(match, "reduced-motion block must close the template")
                reduced = match.group(1)
                if re.search(r"\banimation\s*:", item.css.split("@media (prefers-reduced-motion")[0]):
                    self.assertRegex(reduced, r"animation\s*:\s*none")
                if re.search(r"\btransition\s*:", item.css.split("@media (prefers-reduced-motion")[0]):
                    self.assertRegex(reduced, r"transition\s*:\s*none")

    def test_quiet_entries_do_not_animate_at_all(self):
        for item in ITEMS:
            if not item.motion:
                with self.subTest(item.id):
                    self.assertNotIn("prefers-reduced-motion", item.css)


class RightToLeftTest(unittest.TestCase):
    def test_a_directional_gradient_always_comes_with_an_rtl_override(self):
        flagged = set()
        for item in ITEMS:
            physical = any(_is_physical_gradient(kind, head) for kind, head in _gradient_heads(item.css))
            if physical:
                flagged.add(item.id)
                with self.subTest(item.id):
                    self.assertIn(":dir(rtl)", item.css)
        # The scan must not be vacuous: it has to see every entry known to be directional.
        self.assertTrue({"dog-ear", "gradient-hairline", "hatched-highlight", "corner-dots", "orbit-rings",
                         "blob-glow", "spotlight", "tape-strip"} <= flagged, sorted(flagged))

    def test_known_directional_entries_carry_an_rtl_override(self):
        by_id = {item.id: item for item in ITEMS}
        for item_id in DIRECTIONAL_IDS:
            with self.subTest(item_id):
                self.assertIn(":dir(rtl)", by_id[item_id].css)

    def test_the_rtl_override_never_changes_how_the_pseudo_element_is_placed(self):
        # Placement uses logical properties, so an override only has to mirror gradients, masks and rotation.
        for item in ITEMS:
            with self.subTest(item.id):
                for selector, body in _rules(item.css):
                    if ":dir(rtl)" in selector:
                        self.assertNotRegex(body, r"\binset(?:-block|-inline)?(?:-start|-end)?\s*:")

    def test_the_gradient_scan_understands_symmetric_and_directional_gradients(self):
        cases = {
            "to bottom": ("linear", False),
            "180deg": ("linear", False),
            "145deg": ("linear", True),
            "-58deg": ("linear", True),
            "to bottom left": ("linear", True),
            "circle at 100% 0": ("radial", True),
            "circle at 50% 50%": ("radial", False),
            "circle closest-side": ("radial", False),
            "ellipse 34% 62% at var(--x) 0%": ("radial", True),
        }
        for head, (kind, expected) in cases.items():
            with self.subTest(head):
                self.assertEqual(_is_physical_gradient(kind, head), expected)

    def test_no_entry_uses_physical_sides(self):
        for item in ITEMS:
            with self.subTest(item.id):
                self.assertNotRegex(item.css, r"\b(?:margin|padding|border)-(?:left|right)\b")
                self.assertNotRegex(item.css, r"\btext-align\s*:\s*(?:left|right)\b")


class RoundTwoBuiltTest(unittest.TestCase):
    """Behaviour of the entries that carry a fallback, a guard or generated text."""

    def setUp(self):
        self.by_id = {item.id: item for item in ITEMS}

    def test_gradient_text_paints_the_text_only_where_background_clip_text_exists(self):
        css = self.by_id["gradient-text"].css
        supports = re.search(r"@supports \(\(-webkit-background-clip: text\) or \(background-clip: text\)\) \{", css)
        self.assertIsNotNone(supports)
        self.assertEqual(css.count("-webkit-text-fill-color: transparent"), 1)
        self.assertGreater(css.index("-webkit-text-fill-color: transparent"), supports.end())
        # forced-colors mode gives the text its own colour back
        forced = css[css.index("@media (forced-colors: active)"):]
        self.assertIn("-webkit-text-fill-color: currentColor", forced)
        self.assertIn("background-image: none", forced)

    def test_scroll_progress_needs_scroll_driven_animation_and_hides_under_reduced_motion(self):
        css = self.by_id["scroll-progress"].css
        self.assertIn("animation-timeline: scroll(root block)", css)
        self.assertIn("@supports not (animation-timeline: scroll())", css)
        reduced = css[css.index("@media (prefers-reduced-motion: reduce)"):]
        self.assertIn("display: none", reduced)
        self.assertIn("animation: none", reduced)
        self.assertNotIn("infinite", css)

    def test_tear_off_stub_keeps_keyboard_focus_visible_inside_its_mask(self):
        css = self.by_id["tear-off-stub"].css
        self.assertRegex(css, r"%SEL%:focus-visible \{[^}]*outline: 2px solid currentColor;[^}]*outline-offset: -\d")
        self.assertIn("mask-composite: intersect", css)

    def test_generated_numbers_carry_alternative_text(self):
        for item_id, counter in (("step-markers", "deco-step"), ("ghost-numeral", "deco-ghost")):
            with self.subTest(item_id):
                css = self.by_id[item_id].css
                self.assertRegex(css, r"content: counter\(" + counter + r"[^;]*\) / \"\";")
                self.assertIn("counter-increment: " + counter, css)

    def test_border_glint_plays_only_on_hover_and_focus_and_runs_in_the_direction_of_reading(self):
        css = self.by_id["border-glint"].css
        self.assertRegex(css, r":is\(:hover, :focus-visible, :focus-within\)::before \{\s*animation: deco-border-glint 2\.8s")
        self.assertIn("animation-direction: reverse", css.split(":dir(rtl):is(")[1])

    def test_sheen_sweep_and_the_ribbon_mirror_for_right_to_left(self):
        for item_id in ("sheen-sweep", "corner-ribbon"):
            with self.subTest(item_id):
                self.assertIn(":dir(rtl)", self.by_id[item_id].css)
        self.assertIn("to bottom right", self.by_id["corner-ribbon"].css.split(":dir(rtl)")[1])
        self.assertIn("255deg", self.by_id["sheen-sweep"].css)

    def test_no_entry_removes_an_outline(self):
        for item in ITEMS:
            with self.subTest(item.id):
                self.assertNotRegex(item.css, r"outline\s*:\s*(?:none|0)\b")

    def test_tint_wipe_link_transitions_only_the_size_so_the_wipe_keeps_its_direction(self):
        css = self.by_id["tint-wipe-link"].css
        self.assertRegex(css, r"transition: background-size [^;]*;")
        self.assertNotRegex(css, r"transition:[^;]*background-position")
        self.assertIn(":is(:hover, :focus-visible)", css)
        # the anchor flips from the end edge to the start edge, mirrored in right-to-left
        self.assertIn("background-position: 100% 0, 0 100%;", css)
        self.assertIn("background-position: 0 0, 0 100%;", css)

    def test_link_arrow_flips_and_steps_toward_the_end_in_either_direction(self):
        css = self.by_id["link-arrow"].css
        self.assertIn("--deco-flip: 1;", css)
        self.assertRegex(css, r"%SEL%:dir\(rtl\) \{\s*--deco-flip: -1;")
        self.assertIn("scale: var(--deco-flip) 1;", css)
        self.assertIn("translate: calc(var(--deco-flip) * .32em) 0;", css)
        # the arrow follows the text colour, so it stays visible on a filled button
        self.assertIn("background: currentColor;", css)

    def test_two_tone_focus_answers_keyboard_focus_only(self):
        item = self.by_id["two-tone-focus"]
        self.assertFalse(item.motion)
        self.assertNotIn(":hover", item.css)
        self.assertEqual(item.css.count(":focus-visible"), 2)
        self.assertRegex(item.css, r"outline: 2px solid %ACCENT%;\s*outline-offset: 2px;\s*box-shadow: 0 0 0 2px %PAPER%;")

    def test_progress_hairline_reads_its_token_with_a_fallback_and_never_declares_it(self):
        css = self.by_id["progress-hairline"].css
        self.assertNotRegex(css, r"--deco-progress\s*:")
        self.assertEqual(len(re.findall(r"var\(--deco-progress(?!, 64%\))", css)), 0)
        self.assertEqual(css.count("var(--deco-progress, 64%)"), 2)  # the dot cap and the filled bar
        self.assertIn(":dir(rtl)", css)

    def test_guide_lines_follow_the_measure_token_on_both_layers(self):
        css = self.by_id["guide-lines"].css
        self.assertEqual(css.count("var(--deco-measure, 72rem)"), 2)
        self.assertIn("::before", css)
        self.assertIn("::after", css)
        self.assertNotIn(":dir(rtl)", css)  # lines and marks are symmetric about the centre

    def test_card_index_counts_sibling_cards_and_hides_the_number_from_assistive_technology(self):
        css = self.by_id["card-index"].css
        self.assertIn("counter-increment: deco-card;", css)
        self.assertIn('content: counter(deco-card, decimal-leading-zero) / "";', css)
        self.assertNotIn("counter-reset", css)

    def test_slashes_bars_markers_and_stripes_mirror_for_right_to_left(self):
        self.assertIn("to bottom right", self.by_id["diagonal-strike"].css.split(":dir(rtl)")[0])
        self.assertIn("to bottom left", self.by_id["diagonal-strike"].css.split(":dir(rtl)")[1])
        self.assertIn("skewX(-18deg)", self.by_id["slant-bars"].css.split(":dir(rtl)")[0])
        self.assertIn("skewX(18deg)", self.by_id["slant-bars"].css.split(":dir(rtl)")[1])
        self.assertIn("inset 3px 0 0", self.by_id["row-marker"].css.split(":dir(rtl)")[0])
        self.assertIn("inset -3px 0 0", self.by_id["row-marker"].css.split(":dir(rtl)")[1])
        # the stripe uses logical corners, so it needs no override
        self.assertNotIn(":dir(rtl)", self.by_id["start-stripe"].css)
        self.assertIn("border-start-end-radius", self.by_id["start-stripe"].css)

    def test_buttons_keep_a_visible_keyboard_focus_ring(self):
        for item_id in ("inner-keyline-button", "tactile-press", "tear-off-stub", "two-tone-focus"):
            with self.subTest(item_id):
                self.assertRegex(self.by_id[item_id].css, r":focus-visible \{[^}]*outline: 2px solid")


if __name__ == "__main__":
    unittest.main()
