import math
import re
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest import mock
from urllib.parse import unquote

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import template_decorations
import template_decorations_delights
from template_decorations import TARGETS, check, decoration_css, expand

# The fifty, in registry order: characters, doodles, celebrations, interactions.
CHARACTERS = (
    "peek-cat", "edge-snail", "sprout-footer", "ladybug-corner", "sleepy-moon", "sunrise-hero",
    "paper-boat", "heading-bird", "hedgehog-corner", "cloud-smile", "curious-owl", "houseplant-corner",
    "coffee-break",
)
DOODLES = (
    "star-doodles", "wow-burst", "swirl-arrow", "doodle-crown", "smiley-sticker", "sparkle-price",
    "scribble-flourish", "beating-heart", "typing-bubble", "peek-eyes", "doodle-rainbow", "paper-plane-loop",
)
CELEBRATIONS = (
    "confetti-sprinkle", "balloon-bunch", "party-popper", "streamer-curls", "firework-bloom", "award-rosette",
    "floating-hearts", "star-rain", "bunting-flags", "cake-candles", "gift-bow", "shooting-star",
)
INTERACTIONS = (
    "jelly-press", "hop-arrow", "wiggle-link", "tilt-shadow-card", "tick-draw-list", "wink-dot-nav",
    "boop-ripple", "comet-trail", "bounce-bullet", "sparkle-focus", "row-pointer", "toggle-knob", "speech-wag",
)
ALL_IDS = CHARACTERS + DOODLES + CELEBRATIONS + INTERACTIONS

ITEMS = template_decorations_delights.DECORATIONS
BY_ID = {item.id: item for item in ITEMS}
STATIC = [item for item in ITEMS if item.kind in ("character", "doodle")]

# Decisions that are not mechanical, each with its reason.
#
# Edge-standers hang over the top edge of their block, so they reserve their own headroom with a margin on the
# target (--deco-headroom overrides it); the two bottom corner stickers reserve space below the same way.
HEADROOM_ABOVE = (
    "peek-cat", "sprout-footer", "ladybug-corner", "sleepy-moon", "sunrise-hero", "paper-boat", "hedgehog-corner",
    "cloud-smile", "curious-owl", "coffee-break", "wow-burst", "doodle-crown", "typing-bubble", "peek-eyes",
    "doodle-rainbow", "party-popper", "award-rosette", "cake-candles", "gift-bow", "floating-hearts",
    "bunting-flags", "balloon-bunch", "confetti-sprinkle",
)
HEADROOM_BELOW = ("smiley-sticker", "beating-heart")
# Backdrop celebrations paint a field behind the content (z-index -1 inside an isolated target); they are the
# only layers allowed to sit under text, and they never sit above it.
BACKDROPS = ("star-rain", "streamer-curls", "firework-bloom", "shooting-star")
# Layers that live inside their own control or in space the entry reserves for itself.
OWN_SPACE = {
    "jelly-press": "a gloss line inside the button's own top padding",
    "row-pointer": "a dot and pointer in the 1.7rem of start padding the entry gives the first column",
}
# Corner stickers hang outside their card on the inline axis, so they disappear on narrow screens.
HIDE_ON_NARROW = ("ladybug-corner", "wow-burst", "smiley-sticker", "beating-heart")
# Layers that are invisible at rest because they are the reaction itself.
HIDDEN_AT_REST = {("peek-cat", "::after")}
# A physical gradient direction is harmless here: a symmetric fade and a direction-neutral sweep.
SYMMETRIC_GRADIENTS = ("paper-boat", "typing-bubble")
# Characters and doodles that face a direction or sit in a start/end corner carry --deco-flip.
FLIPPED_IDS = (
    "edge-snail", "ladybug-corner", "sleepy-moon", "heading-bird", "hedgehog-corner", "cloud-smile",
    "coffee-break", "swirl-arrow", "doodle-crown", "smiley-sticker", "scribble-flourish", "beating-heart",
    "typing-bubble", "paper-plane-loop",
)
DARK_ONLY_ID = "sleepy-moon"

_PSEUDO = re.compile(r"::(?:before|after)\b")
_HOVER_RULE = re.compile(r":is\(:hover, :(?:focus-within|focus-visible)\)")
_NEUTRAL = re.compile(
    r"position|isolation|--[\w-]+|transition|animation|rotate|translate|scale|transform|box-shadow|"
    r"background(?:-[a-z]+)?|text-decoration(?:-[a-z]+)?|outline(?:-[a-z]+)?|border-radius|will-change"
)
_HEADROOM = re.compile(r"margin-block-(?:start|end)")
_RESERVES_INLINE = re.compile(r"inline-size|max-inline-size|padding-inline(?:-start|-end)?|margin-inline")
_RESTYLES = re.compile(r"padding(?:-[a-z-]+)?|margin(?:-[a-z-]+)?|list-style|float|border(?:-[a-z-]+)?")


def _rules(css):
    """Return (selector, body) for every flat rule in a template, including rules inside @media."""
    return [(match.group(1).strip(), match.group(2)) for match in re.finditer(r"([^{}]+)\{([^{}]*)\}", css)]


def _selectors(selector):
    """Split a selector list at its top-level commas and drop the whitespace."""
    parts, depth, current = [], 0, ""
    for char in selector:
        if char == "(":
            depth += 1
        elif char == ")":
            depth -= 1
        if char == "," and depth == 0:
            parts.append(current)
            current = ""
        else:
            current += char
    parts.append(current)
    return {re.sub(r"\s+", "", part) for part in parts if part.strip()}


def _split_reduced(css):
    """Return the template without its reduced-motion block, and that block's rules."""
    marker = "@media (prefers-reduced-motion: reduce) {"
    if marker not in css:
        return css, []
    head, tail = css.split(marker, 1)
    return head, _rules(tail)


def _data_urls(css):
    return re.findall(r'url\("data:image/svg\+xml,([^"]*)"\)', css)


def _declared(body, prop):
    match = re.search(r"(?<![-\w])" + prop + r"\s*:\s*([^;]+);", body)
    return match.group(1).strip() if match else None


def _props(body):
    return re.findall(r"(?m)^\s*(--[\w-]+|[a-z-]+)\s*:", body)


def _flat(css):
    """Drop @supports queries, whose condition looks like a declaration, and @keyframes bodies."""
    css = re.sub(r"@supports[^{]*\{", "{", css)
    return css


def _is_target_level(selector):
    """True for the target itself (any pseudo-classes), or one of its descendants, but not a generated box."""
    return "::" not in selector and not selector.startswith(("@", "from", "to")) and not re.match(r"[\d.%,\s]+$", selector)


def _is_target_itself(selector):
    return bool(re.fullmatch(r"%SEL%(?::[\w-]+(?:\([^)]*\))*)*", re.sub(r"\s+", "", selector)))


def _layers(item):
    """Yield (selector name, combined body) for every absolutely positioned layer the entry draws.

    A layer's declarations may sit in a rule shared by both pseudo-elements and in rules of its own, so each
    selector name gets the union of the rules that name it.
    """
    rules = [(_selectors(selector), body) for selector, body in _rules(_flat(item.css))]
    names = {name for selectors, _ in rules for name in selectors if "::" in name}
    for name in sorted(names):
        body = " ".join(text for selectors, text in rules if name in selectors)
        if re.search(r"position\s*:\s*absolute", body) and re.search(r"\bcontent\s*:", body):
            yield name, body


def _outside(body):
    """True when a layer hangs off an edge, sits beside its target or under it, rather than inside the content."""
    if (re.search(r"inset-block-(?:start|end)\s*:\s*-", body)
            or re.search(r"inset-block-end\s*:\s*100%\s*;", body)
            or re.search(r"inset-block-start\s*:\s*calc\(-1\b", body)
            or re.search(r"inset-block-start\s*:\s*calc\(100% -", body)
            or re.search(r"inset-inline-start\s*:\s*calc\(100% \+", body)
            or re.search(r"(?<![-\w])inset\s*:\s*-", body)):
        return True
    hang = re.search(r"inset-block-end\s*:\s*calc\(100% - (\d*\.?\d+)(px|rem|em)\)", body)
    return bool(hang and float(hang.group(1)) <= {"px": 16, "rem": 1, "em": .4}[hang.group(2)])


class FamilyTest(unittest.TestCase):
    def test_the_fifty_are_pinned_in_order(self):
        self.assertEqual(tuple(item.id for item in ITEMS), ALL_IDS)
        self.assertEqual(len(ALL_IDS), 50)
        self.assertEqual(len({item.id for item in ITEMS}), 50)
        self.assertEqual(check(ITEMS), [])

    def test_the_kinds_run_characters_doodles_celebrations_interactions(self):
        kinds = [item.kind for item in ITEMS]
        self.assertEqual(kinds, ["character"] * 13 + ["doodle"] * 12 + ["celebration"] * 12 + ["interaction"] * 13)
        self.assertEqual({item.family for item in ITEMS}, {"delights"})

    def test_there_is_a_single_tuple(self):
        self.assertFalse(hasattr(template_decorations_delights, "CELEBRATIONS_AND_INTERACTIONS"))

    def test_the_set_covers_the_slots_delights_are_meant_for(self):
        targets = {target for item in ITEMS for target in item.targets}
        self.assertTrue({"card", "hero", "heading", "footer", "button", "section", "link", "nav", "list", "table",
                         "quote"} <= targets)
        self.assertTrue(targets <= set(TARGETS))


class UniversalSafetyTest(unittest.TestCase):
    """Rules that hold for all fifty, whatever the kind."""

    def test_every_entry_is_offline(self):
        for item in ITEMS:
            with self.subTest(item.id):
                css = expand(item.css, ".x")
                self.assertNotIn("@import", css)
                outside = re.sub(r'url\("data:image/svg\+xml[^"]*"\)', "", css)
                self.assertNotIn("url(", outside)
                self.assertNotRegex(outside, r"https?:")

    def test_every_drawing_that_is_an_svg_is_well_formed(self):
        for item in ITEMS:
            with self.subTest(item.id):
                for encoded in _data_urls(expand(item.css, ".x")):
                    markup = unquote(encoded)
                    root = ET.fromstring(markup)
                    self.assertTrue(root.tag.endswith("svg"))
                    self.assertIn("viewBox", root.attrib)
                    ids = set(re.findall(r"\bid='([^']+)'", markup))
                    for used in re.findall(r"url\(#([^)]+)\)", markup):
                        self.assertIn(used, ids)

    def test_no_rule_for_the_target_changes_the_text_colour(self):
        # A pseudo-element may set its own colour; the text of the target never changes.
        for item in ITEMS:
            with self.subTest(item.id):
                for selector, body in _rules(_flat(item.css)):
                    if _is_target_level(selector):
                        self.assertNotRegex(body, r"(?<![-\w])color\s*:", selector)

    def test_every_generated_box_ignores_the_pointer(self):
        for item in ITEMS:
            with self.subTest(item.id):
                for selector, body in _rules(_flat(item.css)):
                    if _PSEUDO.search(selector) and re.search(r"\bcontent\s*:", body):
                        self.assertRegex(body, r"pointer-events\s*:\s*none", selector)

    def test_nothing_is_fixed_or_sticky(self):
        for item in ITEMS:
            with self.subTest(item.id):
                self.assertNotRegex(item.css, r"position\s*:\s*(?:fixed|sticky)")

    def test_every_floating_layer_hangs_off_an_edge_or_sits_behind_the_content(self):
        for item in ITEMS:
            with self.subTest(item.id):
                isolated = any("isolation: isolate" in body for selector, body in _rules(item.css)
                               if _is_target_itself(selector))
                for name, body in _layers(item):
                    if _outside(body):
                        continue
                    if re.search(r"z-index\s*:\s*-1", body):
                        self.assertTrue(isolated, f"{name} sits behind the content of a target that is not isolated")
                        continue
                    self.assertIn(item.id, OWN_SPACE, f"{name} floats inside the content box")

    def test_a_mask_drawing_is_sized_and_not_tiled_by_accident(self):
        for item in ITEMS:
            with self.subTest(item.id):
                rules = [(_selectors(selector), body) for selector, body in _rules(item.css)]
                for selectors, body in rules:
                    if "mask-image" not in body or "url(" not in body:
                        continue
                    applying = " ".join(other for names, other in rules if names & selectors)
                    self.assertRegex(applying, r"mask-repeat\s*:", sorted(selectors))
                    self.assertRegex(applying, r"mask-size\s*:", sorted(selectors))

    def test_placement_works_on_a_single_selector_and_on_a_list(self):
        registry = {item.id: item for item in ITEMS}
        with mock.patch.object(template_decorations, "_REGISTRY", registry):
            for item in ITEMS:
                with self.subTest(item.id):
                    css = decoration_css(item.id, ".theme-block")
                    self.assertTrue(css.startswith("@media not print {\n"))
                    self.assertEqual(css.count("{"), css.count("}"))
                    self.assertIn(".theme-block", css)
                    self.assertNotRegex(css, r"%[A-Z]+%")
                    if "%ACCENT%" in item.css:
                        self.assertIn("var(--deco-accent", css)
                    listed = decoration_css(item.id, ".theme-block, .theme-hero")
                    self.assertIn(":is(.theme-block, .theme-hero)", listed)
                    self.assertNotRegex(listed, r"(?m)^\s*\.theme-block\s*,")
                    self.assertEqual(listed.count("{"), listed.count("}"))

    def test_a_pseudo_element_rule_stays_attached_to_the_whole_list(self):
        registry = {item.id: item for item in ITEMS}
        with mock.patch.object(template_decorations, "_REGISTRY", registry):
            css = decoration_css("peek-cat", ".a, .b")
        self.assertIn(":is(.a, .b)::before", css)
        self.assertIn(":is(.a, .b):is(:hover, :focus-within)::after", css)

    def test_only_the_moon_branches_on_the_colour_scheme_and_it_stays_invisible_in_light_mode(self):
        for item in ITEMS:
            with self.subTest(item.id):
                self.assertNotIn("prefers-color-scheme", item.css)
                if item.id == DARK_ONLY_ID:
                    self.assertEqual(item.css.count("light-dark(transparent,"), 2)
                else:
                    self.assertNotIn("light-dark(", item.css)

    def test_a_physical_gradient_direction_needs_an_rtl_override_unless_it_is_symmetric(self):
        for item in ITEMS:
            with self.subTest(item.id):
                if re.search(r"\bto\s+(?:left|right)\b", item.css):
                    self.assertTrue(":dir(rtl)" in item.css or item.id in SYMMETRIC_GRADIENTS)

    def test_a_flip_variable_is_defined_for_both_directions(self):
        for item in ITEMS:
            for var in ("--deco-flip", "--dlb-flip"):
                if f"var({var}" not in item.css:
                    continue
                with self.subTest(item.id, var=var):
                    flipped = [body for selector, body in _rules(item.css) if selector == "%SEL%"]
                    rtl = [body for selector, body in _rules(item.css) if selector == "%SEL%:dir(rtl)"]
                    self.assertTrue(any(var in body for body in flipped))
                    self.assertTrue(any(var in body for body in rtl))

    def test_edge_standers_reserve_their_headroom_and_say_so(self):
        for item_id in HEADROOM_ABOVE + HEADROOM_BELOW:
            with self.subTest(item_id):
                item = BY_ID[item_id]
                prop = "margin-block-end" if item_id in HEADROOM_BELOW else "margin-block-start"
                target = " ".join(body for selector, body in _rules(item.css) if selector == "%SEL%")
                value = _declared(target, prop)
                self.assertIsNotNone(value, f"{item_id} must set {prop} on its target")
                self.assertTrue(value.startswith("var(--deco-headroom,"), value)
                self.assertIn("--deco-headroom", item.description)

    def test_a_layer_that_hangs_off_the_top_or_bottom_edge_is_in_the_headroom_lists(self):
        for item in ITEMS:
            with self.subTest(item.id):
                for name, body in _layers(item):
                    if (re.search(r"inset-block-end\s*:\s*(?:calc\(100% -|100%\s*;)", body)
                            or re.search(r"inset-block-start\s*:\s*(?:-|calc\(-1\b)", body)):
                        self.assertIn(item.id, HEADROOM_ABOVE, name)
                    deep = re.search(r"inset-block-end\s*:\s*-(\d*\.?\d+)rem", body)
                    if deep and float(deep.group(1)) >= .75:
                        self.assertIn(item.id, HEADROOM_BELOW, name)

    def test_backdrops_stay_behind_the_content_of_an_isolated_target(self):
        for item_id in BACKDROPS:
            with self.subTest(item_id):
                item = BY_ID[item_id]
                self.assertTrue(any("isolation: isolate" in body for selector, body in _rules(item.css)
                                    if _is_target_itself(selector)))
                for name, body in _layers(item):
                    self.assertRegex(body, r"z-index\s*:\s*-1", name)
                    self.assertRegex(body, r"opacity\s*:\s*\.\d+", name)

    def test_corner_stickers_and_wide_rays_stay_on_the_page_on_narrow_screens(self):
        for item_id in HIDE_ON_NARROW:
            with self.subTest(item_id):
                self.assertRegex(BY_ID[item_id].css, r"@media \(max-width: 40rem\) \{[^@]*display: none;")
                self.assertIn("narrow screens", BY_ID[item_id].description)
        self.assertRegex(BY_ID["firework-bloom"].css, r"@media \(max-width: 40rem\) \{[^@]*--dlb-rx")


class MotionTest(unittest.TestCase):
    """Rules for motion, for all fifty."""

    def test_the_motion_flag_matches_the_css(self):
        for item in ITEMS:
            with self.subTest(item.id):
                has_motion = bool(re.search(r"\banimation\b|@keyframes|\btransition\b", item.css))
                self.assertEqual(item.motion, has_motion)

    def test_every_motion_entry_closes_with_a_reduced_motion_block(self):
        for item in ITEMS:
            if not item.motion:
                continue
            with self.subTest(item.id):
                self.assertRegex(item.css.strip(), r"(?s)@media \(prefers-reduced-motion: reduce\) \{.*\}\s*$")
                self.assertTrue(_split_reduced(item.css)[1])

    def test_reduced_motion_switches_off_every_animation_and_transition_including_hover_ones(self):
        for item in ITEMS:
            if not item.motion:
                continue
            with self.subTest(item.id):
                head, reduced = _split_reduced(item.css)
                switched = {"animation": set(), "transition": set()}
                for selector, body in reduced:
                    for prop in switched:
                        if re.search(r"(?<![-\w])" + prop + r"\s*:\s*none\s*;", body):
                            switched[prop] |= _selectors(selector)
                for selector, body in _rules(head):
                    if selector.startswith(("@", "from", "to")) or re.match(r"[\d.%,\s]+$", selector):
                        continue
                    for prop in switched:
                        value = _declared(body, prop)
                        if value is not None and value != "none":
                            missing = _selectors(selector) - switched[prop]
                            self.assertFalse(missing, f"{selector} keeps its {prop} under reduced motion")

    def test_reduced_motion_never_hides_a_drawing(self):
        for item in ITEMS:
            with self.subTest(item.id):
                for selector, body in _split_reduced(item.css)[1]:
                    self.assertNotRegex(body, r"display\s*:\s*none")
                    self.assertNotRegex(body, r"(?<![-\w])opacity\s*:\s*0\s*;")

    def test_the_still_frame_of_a_character_doodle_or_celebration_is_never_hidden(self):
        # Interactions are the reaction itself and may be quiet at rest; the others are drawn at rest.
        for item in ITEMS:
            if item.kind == "interaction":
                continue
            with self.subTest(item.id):
                head, _ = _split_reduced(item.css)
                for selector, body in _rules(head):
                    for pseudo in ("::before", "::after"):
                        if (pseudo in selector and ":hover" not in selector and ":active" not in selector
                                and not selector.startswith(("@", "from", "to")) and not re.match(r"[\d.%,\s]+$", selector)):
                            if (item.id, pseudo) in HIDDEN_AT_REST:
                                continue
                            self.assertNotRegex(body, r"(?<![-\w])opacity\s*:\s*0\s*;", selector)
                            self.assertNotRegex(body, r"(?<![-\w])scale\s*:\s*0\b", selector)

    def test_a_looping_animation_is_slow(self):
        for item in ITEMS:
            with self.subTest(item.id):
                for value in re.findall(r"(?<![-\w])animation\s*:\s*([^;]*infinite[^;]*);", item.css):
                    for layer in value.split(","):
                        if "infinite" in layer:
                            seconds = re.search(r"(?<![\w.-])(\d*\.?\d+)(ms|s)\b", layer)
                            self.assertIsNotNone(seconds, layer)
                            duration = float(seconds.group(1)) / (1000 if seconds.group(2) == "ms" else 1)
                            self.assertGreaterEqual(duration, 2, layer)

    def test_a_hover_effect_always_answers_keyboard_focus(self):
        hovering = 0
        for item in ITEMS:
            if ":hover" not in item.css:
                continue
            hovering += 1
            with self.subTest(item.id):
                bare = _HOVER_RULE.sub("", item.css)
                self.assertNotIn(":hover", bare, "every :hover sits in :is(:hover, :focus-within|:focus-visible)")
        self.assertGreaterEqual(hovering, 30)

    def test_a_looping_entry_keeps_a_still_frame_for_reduced_motion(self):
        for item in ITEMS:
            if "infinite" not in item.css:
                continue
            with self.subTest(item.id):
                head, reduced = _split_reduced(item.css)
                self.assertTrue(any("animation" in body for _, body in reduced))
                self.assertRegex(head, r"mask-image\s*:|background[a-z-]*\s*:")


class StaticDelightTest(unittest.TestCase):
    """Rules for the small static characters and doodles: they leave their target alone."""

    def test_the_target_only_gets_positioning_a_flip_variable_and_headroom(self):
        for item in STATIC:
            with self.subTest(item.id):
                for selector, body in _rules(item.css):
                    if not _is_target_itself(selector):
                        continue
                    for prop in _props(body):
                        ok = prop in ("position", "isolation") or prop.startswith("--") or _HEADROOM.fullmatch(prop)
                        self.assertTrue(ok, f"{selector} sets {prop}")
                    for prop in _props(body):
                        if _HEADROOM.fullmatch(prop):
                            self.assertTrue(_declared(body, prop).startswith("var(--deco-headroom,"))

    def test_every_static_entry_is_drawn_with_a_mask_and_is_small(self):
        for item in STATIC:
            with self.subTest(item.id):
                self.assertTrue(_data_urls(item.css), "a character or doodle is drawn with a mask")
                for selector, body in _rules(item.css):
                    size = _declared(body, "inline-size")
                    if size is None or "%" in size or not _PSEUDO.search(selector):
                        continue
                    rems = [float(number) for number in re.findall(r"(\d*\.?\d+)rem", size)]
                    self.assertTrue(rems, size)
                    self.assertGreaterEqual(max(rems), 1.25, size)
                    self.assertLessEqual(max(rems), 9, size)

    def test_a_strip_that_carries_a_drawing_is_in_flow_and_owns_its_height(self):
        for item_id in ("edge-snail", "houseplant-corner"):
            with self.subTest(item_id):
                item = BY_ID[item_id]
                self.assertEqual(item.uses, ("::after",))
                self.assertIn("display: block", item.css)
                self.assertRegex(item.css, r"block-size\s*:\s*[\d.]+rem")
                self.assertNotIn("position: absolute", item.css)

    def test_the_bird_stars_and_sparkles_sit_in_the_text_flow(self):
        for item_id in ("heading-bird", "star-doodles", "sparkle-price"):
            with self.subTest(item_id):
                self.assertIn("display: inline-block", BY_ID[item_id].css)

    def test_the_flourish_is_an_in_flow_block_under_the_heading(self):
        css = BY_ID["scribble-flourish"].css
        self.assertIn("display: block", css)
        self.assertNotIn("position: absolute", css)

    def test_a_drawing_that_faces_a_direction_mirrors_with_a_flip_variable(self):
        for item_id in FLIPPED_IDS:
            with self.subTest(item_id):
                css = BY_ID[item_id].css
                self.assertIn("--deco-flip", css)
                self.assertIn("%SEL%:dir(rtl)", css)
                self.assertRegex(css, r"(?:scale|rotate|translate)\s*:[^;]*var\(--deco-flip\)")


class CelebrationTest(unittest.TestCase):
    """Celebrations may claim a little inline space on a heading, and must say so."""

    def test_the_target_may_reserve_inline_room_but_nothing_else_that_moves_the_layout(self):
        # Clipping the inline axis hides what leaves the target. It moves nothing.
        allowed = lambda prop: bool(_NEUTRAL.fullmatch(prop) or _HEADROOM.fullmatch(prop)
                                    or _RESERVES_INLINE.fullmatch(prop) or prop == "overflow-x")
        for item_id in CELEBRATIONS:
            with self.subTest(item_id):
                item = BY_ID[item_id]
                reserved = False
                for selector, body in _rules(item.css):
                    if not _is_target_level(selector):
                        continue
                    for prop in _props(body):
                        self.assertTrue(allowed(prop), f"{selector} sets {prop}")
                        reserved = reserved or bool(_RESERVES_INLINE.fullmatch(prop))
                if reserved:
                    self.assertRegex(item.description, r"\b(?:room|space|padding)\b")

    def test_a_flight_from_outside_the_target_is_clipped_so_the_page_does_not_scroll_sideways(self):
        item = BY_ID["shooting-star"]
        self.assertRegex(item.css, r"@keyframes deco-star-streak \{\s*from \{ translate: calc\(var\(--dlb-flip, 1\) \* 15rem\)")
        clipped = [selector for selector, body in _rules(item.css) if _declared(body, "overflow-x")]
        self.assertEqual(clipped, ["%SEL%:not(:has(:focus-visible))"], "a clip would cut a focus ring at the edge")
        self.assertIn("overflow-x: clip", item.css)
        self.assertIn("clips what leaves its sides", item.description)

    def test_celebrations_that_pop_in_on_load_play_once(self):
        for item_id in ("confetti-sprinkle", "award-rosette", "shooting-star"):
            with self.subTest(item_id):
                self.assertRegex(BY_ID[item_id].css, r"animation:[^;]*\b1\b")


class ConfettiTest(unittest.TestCase):
    """The confetti is drawn in a strip above its hero: the headroom less 0.5rem. Its pieces sit in a band of it.

    The geometry was measured in a browser on five pages at 1440px and 390px: no piece touches text and none
    leaves the strip. These checks keep the arithmetic that makes that so.
    """

    REM = 16
    TILE = 52
    BAND = (8, 50)    # piece centres sit between these heights (px) in the tile
    HALF_HERO = 640   # an 80rem hero, the widest the page measures

    def setUp(self):
        self.item = BY_ID["confetti-sprinkle"]

    @staticmethod
    def _px(value):
        return float(value[:-3]) * ConfettiTest.REM if value.endswith("rem") else float(value)

    def test_the_target_and_the_pseudo_elements_share_one_headroom(self):
        rules = _rules(self.item.css)
        target = " ".join(body for selector, body in rules if selector == "%SEL%")
        layers = " ".join(body for selector, body in rules if _selectors(selector) == {"%SEL%::before", "%SEL%::after"})
        self.assertEqual(_declared(target, "margin-block-start"), "var(--deco-headroom, 5rem)")
        self.assertEqual(_declared(layers, "inset-block-start"), "calc(-1 * var(--deco-headroom, 5rem))")
        self.assertEqual(_declared(layers, "block-size"), "calc(var(--deco-headroom, 5rem) - .5rem)")

    def test_the_pieces_are_drawn_in_a_tile_of_the_band_height(self):
        urls = _data_urls(self.item.css)
        self.assertEqual(len(urls), 2)
        for encoded in urls:
            with self.subTest(encoded[:40]):
                markup = unquote(encoded)
                self.assertEqual(int(re.search(r"viewBox='0 0 \d+ (\d+)'", markup).group(1)), self.TILE)
                heights = [float(y) for _, y in re.findall(r"translate\(([-\d.]+) ([-\d.]+)\)", markup)]
                heights += [float(y) for y in re.findall(r"<circle[^>]*\bcy='([-\d.]+)'", markup)]
                self.assertGreaterEqual(len(heights), 15)
                for y in heights:
                    self.assertTrue(self.BAND[0] <= y <= self.BAND[1], f"a piece centre at {y}px is outside the band")
        self.assertIn(f"mask-size: 560px {self.TILE}px, 100% {self.TILE}px;", self.item.css)
        self.assertIn(f"mask-size: 380px {self.TILE}px, 100% {self.TILE}px;", self.item.css)

    def test_the_overshoot_keeps_every_piece_inside_the_strip_on_a_wide_hero(self):
        # The frames after the fall (58%, 80%, 100%) move the layer by translate and turn it about its centre.
        # A piece at either end of a hero HALF_HERO px from the centre moves by that distance times the sine of
        # the angle, on top of the translate. The fall itself (0%, 20%) is transient and may leave the strip.
        strip = 5 * self.REM - .5 * self.REM
        offsets = []
        for percent, moved, angle in re.findall(r"(\d+)% \{ translate: ([^;]+); rotate: (-?[\d.]+)deg", self.item.css):
            if int(percent) < 58:
                continue
            drop = self._px(moved.split()[1])
            for side in (-1, 1):
                offsets.append(side * self.HALF_HERO * math.sin(math.radians(float(angle))) + drop)
        self.assertLessEqual(self.BAND[1] + max(offsets), strip, "the lowest piece leaves the strip")
        self.assertGreaterEqual(self.BAND[0] + min(offsets), 0, "the highest piece leaves the strip")


class InteractionTest(unittest.TestCase):
    """Interactions may make tiny, layout-neutral changes to the element they decorate."""

    def test_the_target_gets_only_layout_neutral_properties_unless_it_is_restyled_on_purpose(self):
        restyled = {"list", "table", "quote"}
        for item_id in INTERACTIONS:
            with self.subTest(item_id):
                item = BY_ID[item_id]
                for selector, body in _rules(item.css):
                    if not _is_target_level(selector):
                        continue
                    for prop in _props(body):
                        if _NEUTRAL.fullmatch(prop) or _HEADROOM.fullmatch(prop):
                            continue
                        self.assertTrue(_RESTYLES.fullmatch(prop), f"{selector} sets {prop}")
                        self.assertTrue(set(item.targets) <= restyled, f"{item_id} restyles {prop} on {item.targets}")
                        self.assertRegex(item.description, r"(?i)padding|indent|space|replaces")

    def test_a_press_squash_tilt_or_lift_on_the_target_is_tiny(self):
        for item_id in INTERACTIONS:
            with self.subTest(item_id):
                for selector, body in _rules(BY_ID[item_id].css):
                    if not _is_target_itself(selector):
                        continue
                    scale = _declared(body, "scale")
                    if scale and scale != "none":
                        for number in re.findall(r"\d*\.\d+|\d+", scale):
                            self.assertTrue(.85 <= float(number) <= 1.1, f"{selector} scale {scale}")
                    rotate = _declared(body, "rotate")
                    if rotate and rotate != "none":
                        for number in re.findall(r"(-?\d*\.?\d+)deg", rotate):
                            self.assertLessEqual(abs(float(number)), 1.5, f"{selector} rotate {rotate}")
                    translate = _declared(body, "translate")
                    if translate and translate != "none":
                        for number in re.findall(r"(-?\d*\.?\d+)rem", translate):
                            self.assertLessEqual(abs(float(number)), .3, f"{selector} translate {translate}")

    def test_the_two_list_interactions_claim_the_same_marker_and_are_documented_as_replacing_it(self):
        for item_id in ("tick-draw-list", "bounce-bullet"):
            with self.subTest(item_id):
                self.assertIn("li::before", re.sub(r"\s+", "", BY_ID[item_id].css).replace("%SEL%>li", "li"))
                self.assertIn("Replaces the bullets", BY_ID[item_id].description)


class SpecificEntriesTest(unittest.TestCase):
    def test_the_cat_blinks_with_lids_that_start_closed_off(self):
        css = BY_ID["peek-cat"].css
        self.assertIn("scale: 1 0;", css)
        self.assertIn("deco-cat-blink", css)

    def test_the_snail_takes_minutes_to_cross(self):
        self.assertRegex(BY_ID["edge-snail"].css, r"deco-snail-crawl 240s linear")

    def test_the_sun_rises_by_moving_its_mask_window(self):
        css = BY_ID["sunrise-hero"].css
        self.assertIn("mask-position: 50% 60%;", css)
        self.assertIn("mask-position: 50% 100%;", css)

    def test_the_typing_bubble_keeps_its_dots_lit_under_reduced_motion(self):
        head, reduced = _split_reduced(BY_ID["typing-bubble"].css)
        body = " ".join(text for _, text in reduced)
        self.assertIn("mask-image", body)
        self.assertNotIn("linear-gradient", body)
        self.assertIn("animation: none", body)


if __name__ == "__main__":
    unittest.main()
