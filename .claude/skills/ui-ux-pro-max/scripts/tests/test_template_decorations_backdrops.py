import re
import sys
import unittest
import xml.etree.ElementTree as ElementTree
from pathlib import Path
from urllib.parse import unquote

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import template_decorations
import template_decorations_backdrops as backdrops
from template_decorations import check, decoration_css, decorations, expand, list_decorations

# The first twenty keep their ids and order for good (themes use some of them).
EXISTING_ORDER = (
    "dot-grid-fade", "graph-paper", "paper-grain", "ruled-notebook", "diagonal-hatch", "chalk-pinstripe",
    "linen-weave", "mesh-glow", "spotlight-beam", "topographic-contours", "aurora-veil", "grain-gradient",
    "wave-lines", "concentric-rings", "blueprint-ticks", "speckle-field", "isometric-grid", "diamond-lattice",
    "plus-scatter", "sunburst-rays",
)
# Round two appends thirty, in the order a theme designer reaches for them: textures, atmosphere, print
# effects, maps and science, then the bolder patterns.
NEW_ORDER = (
    "plaster-relief", "recycled-paper", "wood-grain", "marble-veins", "knit-stitch", "cross-stitch-sampler",
    "film-grain-vignette", "dusk-horizon", "misty-ridges", "water-caustics", "bokeh-lights", "prism-sheen",
    "folded-sheet", "halftone-fade", "riso-misprint", "portolan-rhumb", "star-chart", "seismograph-lines",
    "data-dot-matrix", "circuit-traces", "radar-scope", "herringbone-parquet", "brick-running-bond", "tatami-mats",
    "scallop-scales", "honeycomb-cells", "deco-fans", "ogee-trellis", "arabesque-stars", "guilloche-rosette",
)
FINAL_ORDER = EXISTING_ORDER + NEW_ORDER
EXPECTED_COUNT = 50
TEXTURES = {
    "paper-grain", "linen-weave", "speckle-field", "plaster-relief", "recycled-paper", "wood-grain", "marble-veins",
    "knit-stitch", "cross-stitch-sampler", "film-grain-vignette", "brick-running-bond",
}
MOVING = {"aurora-veil", "water-caustics"}
# Entries whose target rule mirrors for right-to-left (a physical background position or gradient centre).
MIRRORED_TARGETS = {"ruled-notebook", "blueprint-ticks", "riso-misprint", "radar-scope"}
FADING_TO_PAPER = {
    "dot-grid-fade", "graph-paper", "diagonal-hatch", "chalk-pinstripe", "spotlight-beam", "concentric-rings",
    "diamond-lattice", "sunburst-rays", "radar-scope",
}
SELECTORS = {
    "single": "[data-design-theme] main > section",
    "list": "[data-design-theme] main > header, [data-design-theme] main .hero",
}
RULE = re.compile(r"(%SEL%[^{}]*)\{([^{}]*)\}")
DATA_URL = re.compile(r"url\(\"data:image/svg\+xml,(.*?)\"\)", re.S)


def _target_rules(item):
    """Rules that style the target itself: %SEL% and its states, but no pseudo-element."""
    return [(selector.strip(), body) for selector, body in RULE.findall(item.css) if "::" not in selector]


def _layers(value):
    """Count the comma-separated layers of a background value, ignoring commas inside parentheses."""
    depth, count = 0, 1
    for char in value:
        depth += char == "("
        depth -= char == ")"
        count += char == "," and depth == 0
    return count


def _pseudo_rules(item):
    return [(selector.strip(), body) for selector, body in RULE.findall(item.css) if "::" in selector]


class BackdropSetTest(unittest.TestCase):
    def test_entries_are_distinct_and_in_the_designed_order(self):
        items = backdrops.DECORATIONS
        ids = tuple(item.id for item in items)
        self.assertEqual(len(items), EXPECTED_COUNT)
        self.assertEqual(len(set(ids)), len(ids))
        self.assertEqual(len({item.name for item in items}), len(items))
        self.assertEqual(ids[:20], EXISTING_ORDER, "the first twenty never move")
        self.assertEqual(ids, tuple(i for i in FINAL_ORDER if i in set(ids)), "present entries follow the final order")
        self.assertEqual(len(NEW_ORDER), 30)
        self.assertEqual(len(set(FINAL_ORDER)), 50)

    def test_every_entry_passes_the_decoration_rules(self):
        self.assertEqual(check(backdrops.DECORATIONS), [])

    def test_both_kinds_are_used_and_only_those_two(self):
        self.assertEqual({item.kind for item in backdrops.DECORATIONS}, {"backdrop", "texture"})
        for item in backdrops.DECORATIONS:
            with self.subTest(item.id):
                self.assertEqual(item.kind == "texture", item.id in TEXTURES)

    def test_family_is_registered_in_the_registry_in_order(self):
        registered = list_decorations(family="backdrops")
        self.assertEqual(tuple(item.id for item in registered), tuple(item.id for item in backdrops.DECORATIONS))
        for item in backdrops.DECORATIONS:
            self.assertIs(decorations()[item.id], item)

    def test_targets_start_with_a_slot_that_makes_sense_for_the_entry(self):
        for item in backdrops.DECORATIONS:
            with self.subTest(item.id):
                self.assertTrue(set(item.targets) <= set(template_decorations.TARGETS))
                self.assertTrue({"hero", "page", "section", "footer", "card"} & set(item.targets))

    def test_descriptions_are_one_plain_sentence_or_two(self):
        for item in backdrops.DECORATIONS:
            with self.subTest(item.id):
                self.assertGreater(len(item.description), 40)
                self.assertNotIn("\n", item.description)


class BackdropOutputTest(unittest.TestCase):
    def test_decoration_css_for_a_single_selector_and_a_comma_list(self):
        for label, selector in SELECTORS.items():
            for item in backdrops.DECORATIONS:
                with self.subTest(item.id, selector=label):
                    css = decoration_css(item.id, selector)
                    self.assertTrue(css.startswith("@media not print {\n"), css[:40])
                    self.assertTrue(css.rstrip().endswith("}"))
                    self.assertEqual(css.count("{"), css.count("}"))
                    self.assertNotIn("%SEL%", css)
                    self.assertNotRegex(css, r"%(?:INK|ACCENT|SOFT|PAPER|SIZE)%")
                    if label == "list":
                        self.assertIn(":is(" + selector + ")", css)
                    else:
                        self.assertIn(selector, css)
                        self.assertNotIn(":is(", css.split("{", 1)[1].split("\n", 1)[0])

    def test_pseudo_element_rules_follow_a_comma_list_through_is(self):
        css = decoration_css("topographic-contours", SELECTORS["list"])
        self.assertIn(":is(" + SELECTORS["list"] + ")::before", css)

    def test_decorations_stay_under_the_size_cap_with_room_to_spare(self):
        for item in backdrops.DECORATIONS:
            with self.subTest(item.id):
                size = len(expand(item.css, ".x").encode("utf-8"))
                self.assertLess(size, template_decorations.MAX_BYTES * 0.9)

    def test_nothing_is_fetched_and_every_url_is_an_inline_svg(self):
        for item in backdrops.DECORATIONS:
            css = expand(item.css, ".x")
            with self.subTest(item.id):
                outside = DATA_URL.sub("", css)
                self.assertNotIn("http://", outside)
                self.assertNotIn("url(", outside)

    def test_every_inline_svg_is_well_formed_xml(self):
        for item in backdrops.DECORATIONS:
            for number, body in enumerate(DATA_URL.findall(item.css)):
                with self.subTest(item.id, svg=number):
                    root = ElementTree.fromstring(unquote(body))
                    self.assertTrue(root.tag.endswith("svg"))
                    self.assertIn("width", root.attrib)


class BackdropChannelTest(unittest.TestCase):
    def test_no_backdrop_sets_a_background_colour_or_shorthand_on_its_target(self):
        for item in backdrops.DECORATIONS:
            rules = _target_rules(item)
            with self.subTest(item.id):
                self.assertTrue(rules, "every entry styles the target itself")
                for selector, body in rules:
                    self.assertNotRegex(body, r"(?<![\w-])background\s*:", f"{selector} uses the shorthand")
                    self.assertNotIn("background-color", body, selector)

    def test_declared_channels_match_what_the_css_does(self):
        for item in backdrops.DECORATIONS:
            pseudo = _pseudo_rules(item)
            with self.subTest(item.id):
                self.assertEqual("::before" in item.uses, bool(pseudo))
                self.assertEqual("mask" in item.uses, "mask-image" in item.css)
                self.assertNotIn("::after", item.css)
                if "::before" not in item.uses:
                    self.assertEqual(item.uses, ("background",))
                    self.assertIn("background-image", item.css)

    def test_pseudo_element_layers_sit_behind_the_content_and_ignore_the_pointer(self):
        for item in backdrops.DECORATIONS:
            if "::before" not in item.uses:
                continue
            with self.subTest(item.id):
                host = " ".join(body for _, body in _target_rules(item))
                self.assertIn("position: relative", host)
                self.assertIn("isolation: isolate", host)
                layer = " ".join(body for _, body in _pseudo_rules(item))
                for declaration in (
                    'content: ""', "position: absolute", "inset: 0", "z-index: -1", "pointer-events: none",
                    "border-radius: inherit",
                ):
                    self.assertIn(declaration, layer)

    def test_every_mask_comes_with_its_webkit_twin(self):
        for item in backdrops.DECORATIONS:
            with self.subTest(item.id):
                for prop in ("mask-image", "mask-size", "mask-repeat", "mask-composite", "mask-position"):
                    plain = len(re.findall(r"(?<![\w-])" + prop + r"\s*:", item.css))
                    twin = len(re.findall(r"-webkit-" + prop + r"\s*:", item.css))
                    self.assertEqual(plain, twin, prop)

    def test_a_large_drawing_is_held_once_in_a_custom_property(self):
        """A mask drawing that is more than a few hundred bytes is declared once (--deco-art, --deco-grain) and
        referenced with var(), because the plain and the -webkit- mask-image would otherwise both carry it."""
        for item in backdrops.DECORATIONS:
            css = expand(item.css, ".x")
            declared = re.findall(r"(--deco-[a-z-]+)\s*:\s*url\(", css)
            with self.subTest(item.id):
                for name in declared:
                    self.assertGreaterEqual(css.count(f"var({name})"), 2, f"{name} is declared but not used by both masks")
                masks = " ".join(re.findall(r"(?<![\w-])mask-image\s*:([^;]*);", css))
                for body in DATA_URL.findall(masks):
                    self.assertLess(len(body), 1800, "a mask drawing over 1800 characters belongs in a custom property")


class BackdropMotionAndDirectionTest(unittest.TestCase):
    def test_only_the_slow_entries_move_and_they_stop_under_reduced_motion(self):
        moving = {item.id for item in backdrops.DECORATIONS if item.motion}
        self.assertEqual(moving, MOVING & {item.id for item in backdrops.DECORATIONS})
        for item in backdrops.DECORATIONS:
            if item.motion:
                self.assertRegex(
                    item.css, r"@media \(prefers-reduced-motion: reduce\) \{[^{}]*%SEL%::before \{ animation: none; \}", item.id
                )
            else:
                self.assertNotRegex(item.css, r"\banimation\b|@keyframes|\btransition\b", item.id)

    def test_loops_are_slow_and_nothing_reacts_to_hover(self):
        for item in backdrops.DECORATIONS:
            with self.subTest(item.id):
                self.assertNotIn(":hover", item.css)
                for value in re.findall(r"animation:\s*([^;]*infinite[^;]*);", item.css):
                    seconds = float(re.search(r"(\d*\.?\d+)s\b", value).group(1))
                    self.assertGreaterEqual(seconds, 20, "backdrop loops are slow: at least 20s per cycle")

    def test_entries_with_physical_background_positions_mirror_in_rtl(self):
        for item in backdrops.DECORATIONS:
            rules = _target_rules(item)
            mirrored = [body for selector, body in rules if ":dir(rtl)" in selector]
            with self.subTest(item.id):
                self.assertEqual(bool(mirrored), item.id in MIRRORED_TARGETS)
                if not mirrored or item.id in ("riso-misprint", "radar-scope"):
                    continue
                base = next(body for selector, body in rules if ":dir(rtl)" not in selector)
                images = re.search(r"background-image:(.*?);\s*background-size", base, re.S).group(1)
                ltr = re.search(r"background-position:\s*([^;]+);", base).group(1)
                rtl = re.search(r"background-position:\s*([^;]+);", mirrored[0]).group(1)
                self.assertNotEqual(ltr, rtl)
                self.assertEqual(_layers(rtl), _layers(images), "one position per layer when mirrored")

    def test_a_mask_anchored_to_a_physical_side_mirrors_in_rtl(self):
        for item in backdrops.DECORATIONS:
            physical = re.search(r"(?<!-webkit-)mask-position:[^;]*\b(?:left|right)\b", item.css)
            with self.subTest(item.id):
                if physical:
                    self.assertIn(":dir(rtl)", item.css)
                    layer = re.search(r"%SEL%:dir\(rtl\)::before\s*\{([^{}]*)\}", item.css)
                    self.assertTrue(layer, "the mirror is a ::before rule")
                    self.assertIn("mask-position", layer.group(1))

    def test_the_ruled_notebook_margin_sits_in_the_gutter_and_hides_without_one(self):
        item = next(item for item in backdrops.DECORATIONS if item.id == "ruled-notebook")
        self.assertIn("min(100%, var(--deco-measure, 72rem))", item.css)
        self.assertNotIn("3.5rem", item.css, "the margin must not sit at a fixed offset that can cross text")
        self.assertIn("card", item.targets)


class BackdropTokenTest(unittest.TestCase):
    def test_colour_only_comes_from_tokens_and_mixes(self):
        literal = re.compile(r"#[0-9a-fA-F]{3,8}\b|\brgba?\(|\bhsla?\(")
        for item in backdrops.DECORATIONS:
            outside = DATA_URL.sub("", item.css)
            with self.subTest(item.id):
                self.assertNotRegex(outside, literal)

    def test_fading_entries_end_on_the_paper_token(self):
        for item in backdrops.DECORATIONS:
            with self.subTest(item.id):
                self.assertEqual("%PAPER%" in item.css, item.id in FADING_TO_PAPER)

    def test_optional_theme_tokens_have_fallbacks(self):
        for item in backdrops.DECORATIONS:
            css = expand(item.css, ".x")
            local = set(re.findall(r"(--deco-[a-z0-9-]+)\s*:", css))
            for name, fallback in re.findall(r"var\((--deco-[a-z0-9-]+)(,[^()]*(?:\([^()]*\))*[^()]*)?\)", css):
                if name in local:
                    continue
                with self.subTest(item.id, token=name):
                    self.assertTrue(fallback, f"{name} has no fallback")


class BackdropGeneratorTest(unittest.TestCase):
    """The drawings built by code are seeded, so they are the same on every run."""

    def test_generated_drawings_are_deterministic(self):
        builds = {
            "guilloche": lambda: backdrops._guilloche(backdrops._GUILLOCHE_LAYERS), "star chart": backdrops._star_chart,
            "circuit board": backdrops._circuit_board, "star lattice": backdrops._star_lattice, "ogee": backdrops._ogee_lattice,
        }
        for name, build in builds.items():
            with self.subTest(name):
                self.assertEqual(build(), build())

    def test_a_filter_tile_blurs_after_it_is_tiled(self):
        for name in ("_WOOD", "_MARBLE", "_FILM", "_CAUSTIC_A", "_CAUSTIC_B"):
            svg = unquote(getattr(backdrops, name))
            with self.subTest(name):
                self.assertIn("<feTile", svg)
                self.assertLess(svg.index("<feTile"), svg.index("<feGaussianBlur"))
                self.assertIn("stitchTiles='stitch'", svg)

    def test_the_guilloche_is_built_from_a_few_reused_shapes(self):
        svg = unquote(DATA_URL.search(backdrops._GUILLOCHE).group(1))
        self.assertLess(len(svg), 4000)
        self.assertGreaterEqual(svg.count("<use"), 20)
        ElementTree.fromstring(svg)

    def test_the_star_lattice_keeps_tips_touching_at_the_tile_edges(self):
        svg = unquote(backdrops._STARS)
        self.assertIn("M36 0L", svg, "the first tip lies on the top edge midpoint, where the neighbour's tip meets it")


if __name__ == "__main__":
    unittest.main()
