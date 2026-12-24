import re
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import render_page
import template_decorations
import template_decorations_dividers
import template_selectors
from template_decorations import PLACEHOLDERS, check, decoration_css, expand

ITEMS = template_decorations_dividers.DECORATIONS

# Round two appended thirty entries in three groups: quiet staples, signature pieces, bolder pieces.
ROUND_TWO = (
    "footnote-marks",
    "step-circles",
    "tick-bullets",
    "quote-rail",
    "folio-number",
    "section-sign",
    "paper-crease",
    "notched-bar",
    "morse-dashes",
    "cross-stitch-rule",
    "stitched-seam",
    "plate-label",
    "dimension-lines",
    "asterism",
    "pearl-string",
    "chain-links",
    "braided-cord",
    "greek-key",
    "deco-stepped-corners",
    "filigree-corners",
    "film-strip",
    "airmail-border",
    "cut-line",
    "pinked-edge",
    "stamp-perforation",
    "deckled-edge",
    "polaroid",
    "manicule-bullets",
    "laurel-sprig",
    "ribbon-banner",
)

# The first twenty keep their ids and order (themes use some).
FIRST_TWENTY = (
    "hairline-double-rule",
    "fade-rule",
    "heading-rule",
    "table-header-rule",
    "dotted-leader",
    "corner-brackets",
    "double-frame",
    "quote-mark",
    "drop-cap",
    "bullet-ornaments",
    "ornament-rule",
    "section-number",
    "footer-ticks",
    "wave-edge",
    "passe-partout",
    "offset-frame",
    "ribbon-tab",
    "torn-edge",
    "ticket-notch",
    "stamp-seal",
)

# The registry loads every family; use only this one so the test does not depend on the others.
REGISTRY = {item.id: item for item in ITEMS}


def _wrapped(decoration_id, selector):
    with mock.patch.object(template_decorations, "_REGISTRY", REGISTRY):
        return decoration_css(decoration_id, selector)


class DividerFamilyTest(unittest.TestCase):
    def test_fifty_entries_in_the_designed_order_with_unique_ids(self):
        ids = [item.id for item in ITEMS]
        self.assertEqual(len(ids), 50)
        self.assertEqual(len(set(ids)), 50)
        self.assertEqual(tuple(ids[:20]), FIRST_TWENTY)
        self.assertEqual(tuple(ids[20:]), ROUND_TWO)

    def test_every_entry_passes_the_checker(self):
        self.assertEqual(check(ITEMS), [])

    def test_the_family_uses_all_three_kinds_in_the_designed_balance(self):
        self.assertTrue(all(item.family == "dividers" for item in ITEMS))
        counts = {}
        for item in ITEMS:
            counts[item.kind] = counts.get(item.kind, 0) + 1
        self.assertEqual(counts, {"divider": 18, "frame": 15, "ornament": 17})
        new_counts = {}
        for item in ITEMS[20:]:
            new_counts[item.kind] = new_counts.get(item.kind, 0) + 1
        self.assertEqual(new_counts, {"divider": 10, "frame": 10, "ornament": 10})

    def test_no_entry_uses_motion(self):
        for item in ITEMS:
            self.assertFalse(item.motion, item.id)
            self.assertNotRegex(item.css, r"animation|transition|@keyframes", item.id)

    def test_every_entry_is_wrapped_for_screen_with_a_single_selector(self):
        for item in ITEMS:
            with self.subTest(item.id):
                css = _wrapped(item.id, ".target")
                self.assertTrue(css.startswith("@media not print {\n"), css[:40])
                self.assertTrue(css.rstrip().endswith("}"))
                self.assertEqual(css.count("{"), css.count("}"))
                self.assertIn(".target", css)
                self.assertNotIn("%SEL%", css)
                for placeholder in PLACEHOLDERS:
                    self.assertNotIn(placeholder, css)

    def test_a_comma_list_selector_is_wrapped_so_every_pseudo_element_rule_stays_whole(self):
        selector = "main section, article.card"
        for item in ITEMS:
            with self.subTest(item.id):
                css = _wrapped(item.id, selector)
                self.assertTrue(css.startswith("@media not print {\n"))
                self.assertEqual(css.count("{"), css.count("}"))
                self.assertIn(":is(main section, article.card)", css)
                # No rule may begin with the bare list: every use of it is inside :is(...).
                self.assertEqual(css.count(selector), css.count(":is(" + selector + ")"))

    def test_the_expanded_css_matches_the_template_for_the_same_selector(self):
        for item in ITEMS:
            with self.subTest(item.id):
                body = expand(item.css, ".target").strip()
                css = _wrapped(item.id, ".target")
                self.assertIn(body.splitlines()[0], css)

    def test_entries_stay_right_to_left_safe(self):
        physical_property = re.compile(
            r"(?<![-\w])(?:left|right)\s*:|\b(?:margin|padding|border|inset)-(?:left|right)\b|"
            r"\bfloat\s*:\s*(?:left|right)\b|\btext-align\s*:\s*(?:left|right)\b",
            re.I,
        )
        side_word = re.compile(r"\b(?:left|right)\b", re.I)
        for item in ITEMS:
            with self.subTest(item.id):
                self.assertIsNone(physical_property.search(item.css))
                # left and right may appear only as corner anchors inside background-position,
                # where the design is drawn on both sides at once.
                without_positions = re.sub(r"background-position:[^;]*;", "", item.css)
                self.assertIsNone(side_word.search(without_positions))

    def test_an_entry_with_a_horizontal_box_shadow_offset_mirrors_it_for_rtl(self):
        shadow = re.compile(r"box-shadow:\s*(-?[\d.]+)(?:rem|em|px)?\b")
        for item in ITEMS:
            with self.subTest(item.id):
                offsets = [float(match.group(1)) for match in shadow.finditer(item.css)]
                if any(offset != 0 for offset in offsets):
                    self.assertIn(":dir(rtl)", item.css)

    def test_offset_frame_flips_its_offset_under_rtl(self):
        css = {item.id: item.css for item in ITEMS}["offset-frame"]
        ltr, rtl = css.split("%SEL%:dir(rtl)")
        self.assertRegex(ltr, r"box-shadow: 0\.5rem 0\.5rem")
        self.assertRegex(rtl, r"box-shadow: -0\.5rem 0\.5rem")

    def test_entries_declare_the_pseudo_element_and_paint_channels_they_use(self):
        for item in ITEMS:
            with self.subTest(item.id):
                for pseudo in ("::before", "::after", "::first-letter"):
                    if pseudo in item.css:
                        self.assertIn(pseudo, item.uses)
                for channel in ("outline", "box-shadow"):
                    if re.search(r"(?<![-\w])" + channel + r"\s*:", item.css):
                        self.assertIn(channel, item.uses)

    def test_an_entry_that_hangs_a_pseudo_element_on_an_edge_sets_its_positioning_parent(self):
        by_id = {item.id: item for item in ITEMS}
        for item_id in ("ornament-rule", "stamp-seal", "ribbon-tab"):
            with self.subTest(item_id):
                self.assertRegex(by_id[item_id].css, r"%SEL% \{ position: relative; \}")
                self.assertIn("position: relative", by_id[item_id].description)

    def test_an_edge_divider_hangs_above_the_next_section_and_says_it_sets_its_positioning_parent(self):
        by_id = {item.id: item for item in ITEMS}
        hangers = (
            "braided-cord", "greek-key", "notched-bar", "cross-stitch-rule", "asterism", "chain-links", "cut-line",
        )
        for item_id in hangers:
            with self.subTest(item_id):
                item = by_id[item_id]
                self.assertRegex(item.css, r"%SEL% \{ position: relative; \}")
                self.assertRegex(item.css, r"inset-block-end: -\d+px;")
                self.assertRegex(item.css, r"z-index: 1;")
                self.assertIn("pointer-events: none", item.css)
                self.assertIn("position: relative", item.description)

    def test_a_frame_drawn_inside_the_target_paints_behind_its_content_in_its_own_stacking_context(self):
        by_id = {item.id: item for item in ITEMS}
        for item_id in ("deco-stepped-corners", "filigree-corners", "dimension-lines", "stitched-seam"):
            with self.subTest(item_id):
                item = by_id[item_id]
                self.assertIn("z-index: -1;", item.css)
                self.assertIn("isolation: isolate;", item.css)
                self.assertIn("position: relative;", item.css)

    def test_only_entries_that_mask_the_target_list_the_mask_channel(self):
        masking = {item.id for item in ITEMS if "mask" in item.uses}
        self.assertEqual(
            masking,
            {"wave-edge", "torn-edge", "ticket-notch", "stamp-perforation", "deckled-edge", "pinked-edge"},
        )

    def test_every_counter_has_its_own_deco_name(self):
        seen = {}
        for item in ITEMS:
            for name in set(re.findall(r"counter-(?:increment|reset):\s*([a-z-]+)", item.css)):
                self.assertTrue(name.startswith("deco-"), (item.id, name))
                self.assertNotIn(name, seen, (item.id, seen.get(name)))
                seen[name] = item.id
        self.assertEqual(
            set(seen.values()),
            {"section-number", "step-circles", "plate-label", "folio-number", "section-sign"},
        )

    def test_a_drawing_with_a_facing_turns_around_for_right_to_left(self):
        by_id = {item.id: item for item in ITEMS}
        for item_id in (
            "footnote-marks", "pearl-string", "airmail-border", "cut-line", "manicule-bullets", "laurel-sprig",
            "section-sign", "offset-frame",
        ):
            with self.subTest(item_id):
                self.assertIn(":dir(rtl)", by_id[item_id].css)

    def test_a_counter_driven_mark_is_decorative_text_with_alternative_text(self):
        by_id = {item.id: item for item in ITEMS}
        for item_id in ("step-circles", "folio-number", "section-sign", "plate-label"):
            with self.subTest(item_id):
                self.assertRegex(by_id[item_id].css, r'content: [^;]*counter\([^;]*/ "";')

    def test_empty_generated_content_is_decorative(self):
        for item in ITEMS:
            for match in re.finditer(r'content\s*:\s*("[^"]*")(\s*/\s*"")?', item.css):
                with self.subTest(item.id):
                    self.assertTrue(match.group(1) == '""' or match.group(2), match.group(0))

    def test_masks_that_cut_their_target_say_so(self):
        for item in ITEMS:
            if "mask" in item.uses:
                with self.subTest(item.id):
                    self.assertIn("clips that element's own shadow and outline", item.description)

    def test_the_hairline_leaves_english_sample_headings_on_a_right_to_left_page(self):
        # Those headings read left to right (template_library), so a line that follows the page crosses the words.
        css = template_decorations.decorations()["heading-rule"].css
        sample = "%SEL%:is(.catalog-page[lang=en] :is(h1, h2, h3)):lang(en):dir(rtl)"
        self.assertIn(sample + "::before { direction: ltr; }", css)
        self.assertIn(sample + "::after { content: none; }", css)
        page = template_selectors.parse_html(
            '<html lang="fa"><main class="catalog-page" dir="rtl" lang="en"><h2 id="sample">Open items</h2>'
            '<h2 id="ltr" dir="ltr">Open items</h2><h2 id="own" lang="fa">x</h2></main>'
            '<main class="landing-main" dir="rtl" lang="en"><h2 id="landing">Features</h2></main>'
            '<section dir="rtl"><h2 id="persian">x</h2><h2 id="term" lang="en">API</h2></section></html>'
        )
        self.assertEqual([node.attrs["id"] for node in page.select(sample.replace("%SEL%", "h2"))], ["sample"])

    def test_the_rule_for_english_samples_reaches_what_the_templates_set_as_plain_text(self):
        # The other layouts set such a heading from the right, and there the hairline is where it belongs.
        for template, reached in (("dev-report-owner-weekly", True), ("landing", False), ("dashboard", False)):
            with self.subTest(template):
                html = render_page.render_page("Habit Tracker", template, rtl=True, language="en")
                self.assertEqual("unicode-bidi: plaintext" in html, reached)
                page = template_selectors.parse_html(html)
                self.assertTrue(page.select("h2"))
                self.assertEqual(
                    bool(page.select("h2:is(.catalog-page[lang=en] :is(h1, h2, h3)):lang(en):dir(rtl)")), reached
                )

    def test_the_quote_mark_is_clipped_to_its_own_line(self):
        # In forced colours the browser paints a solid box behind the glyph. The box is taller than the line,
        # so without the clip it covers the start of the quote.
        css = {item.id: item.css for item in ITEMS}["quote-mark"]
        self.assertRegex(css, r"%SEL%::before \{[^}]*block-size: 2\.75rem;[^}]*overflow: clip;")

    def test_the_polaroid_sheen_lies_on_a_picture_and_never_on_text(self):
        item = {item.id: item for item in ITEMS}["polaroid"]
        self.assertEqual(re.findall(r"([^{}]*)::after \{", item.css), ["\n%SEL%:has(> :is(img, picture, video))"])
        self.assertEqual(item.targets, ("figure",))

    def test_every_entry_names_its_targets_and_has_a_description(self):
        for item in ITEMS:
            with self.subTest(item.id):
                self.assertTrue(item.targets)
                self.assertGreater(len(item.description), 60)


if __name__ == "__main__":
    unittest.main()
