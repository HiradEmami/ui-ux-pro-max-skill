"""Coverage for the decoration sets: their definitions, ``place_set``, and what a placed set does to a page.

A set places itself by slot on any theme. These tests pin the three sets, the rules of placement (channels on
overlapping targets, the theme's own CSS, headroom, the layer budget), and prove on every registered theme and on
the real template markup that a placed set never puts two decorations on one channel of one element.
"""

import dataclasses
from pathlib import Path
import sys
import unittest
from unittest import mock


SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))

import render_page
import template_decoration_sets as sets
import template_decorations
import template_selectors
import template_themes as themes
from test_template_selectors import corpus_documents


BRIEF = "B2B analytics SaaS"
TITLES = "main section > h2"


def plain_theme(**changes):
    """A theme with no palette: its own decorations and CSS are whatever a test gives it."""
    fields = {"id": "trial", "name": "Trial", "summary": "A theme defined by the test."}
    fields.update(changes)
    return themes.Theme(**fields)


def wish(slot, *candidates, target=None):
    return sets.Wish(slot, tuple(candidates), target)


def probe_set(*wishes):
    return sets.DecorationSet(id="probe", name="Probe", summary="A set defined by the test.", wishes=tuple(wishes))


def plain(picks):
    """Picks with every ``first_of(S)`` target written back as ``S`` (the slot name when ``S`` is a slot)."""
    result = []
    for decoration_id, target in picks:
        base = themes.first_of_base(target)
        result.append((decoration_id, target if base is None else (themes.target_slot(base) or base)))
    return tuple(result)


def place_raw(theme, *wishes):
    """Place a one-off set on a theme; delights come back with their ``first_of`` targets."""
    with mock.patch.dict(sets.SETS, {"probe": probe_set(*wishes)}):
        return sets.place_set("probe", theme)


def place(theme, *wishes):
    """Place a one-off set on a theme and read the targets as slots and selectors (see ``plain``)."""
    return plain(place_raw(theme, *wishes))


def all_looks():
    """(label, Look) for every registered theme with every set, and for each theme's own default."""
    looks = []
    for theme in themes.list_themes():
        for set_id in sets.SETS:
            looks.append((f"{theme.id}+{set_id}", themes.resolve_look(theme.id, set_id)))
        if theme.id != themes.DEFAULT_THEME:
            looks.append((f"{theme.id}+default", themes.resolve_look(theme.id)))
    looks.append(("none+quiet", themes.resolve_look(None, "quiet")))
    return looks


class DefinitionTests(unittest.TestCase):
    def test_the_three_sets_are_registered_in_listing_order(self):
        self.assertEqual(list(sets.SETS), ["quiet", "editorial", "joy"])
        self.assertEqual([item.id for item in sets.list_sets()], ["quiet", "editorial", "joy"])
        self.assertEqual([item.name for item in sets.list_sets()], ["Quiet", "Editorial", "Joy"])
        for item in sets.list_sets():
            self.assertTrue(item.summary.endswith("."), item.id)
            self.assertGreaterEqual(len(item.wishes), 5, item.id)

    def test_the_definitions_have_no_problems(self):
        self.assertEqual(sets.set_problems(), [])

    def test_every_candidate_exists_and_suits_the_slot_it_is_placed_on(self):
        known = template_decorations.decorations()
        for item in sets.list_sets():
            for entry in item.wishes:
                for candidate in entry.candidates:
                    with self.subTest(set=item.id, slot=entry.slot, candidate=candidate):
                        self.assertIn(entry.slot, known[candidate].targets)

    def test_set_problems_names_each_kind_of_defect(self):
        bad = {
            "a": probe_set(wish("nowhere", "fade-rule")),
            "b": probe_set(wish("hero", "no-such-decoration")),
            "c": probe_set(wish("table", "fade-rule")),
            "d": probe_set(wish("hero", "fade-rule", "fade-rule")),
            "e": probe_set(wish("heading", "heading-rule", target="main >")),
            "f": probe_set(wish("heading", "heading-rule", target="nav a")),
            "g": probe_set(wish("hero")),
            "h": probe_set(),
        }
        text = {key: " ".join(sets.set_problems({key: value})) for key, value in bad.items()}
        self.assertIn("'nowhere' is not a slot", text["a"])
        self.assertIn("unknown decoration 'no-such-decoration'", text["b"])
        self.assertIn("'fade-rule' does not suit the table slot", text["c"])
        self.assertIn("a candidate is listed twice", text["d"])
        self.assertIn("must parse and select elements of the slot", text["e"])
        self.assertIn("must parse and select elements of the slot", text["f"])
        self.assertIn("needs at least one candidate", text["g"])
        self.assertIn("needs at least one wish", text["h"])

    def test_joy_is_made_of_delights_and_starts_with_the_confetti_on_the_hero(self):
        known = template_decorations.decorations()
        joy = sets.get_set("joy")
        for entry in joy.wishes:
            for candidate in entry.candidates:
                self.assertEqual(known[candidate].family, "delights", candidate)
        self.assertEqual((joy.wishes[0].slot, joy.wishes[0].candidates[0]), ("hero", "confetti-sprinkle"))

    def test_quiet_and_editorial_use_no_delights(self):
        known = template_decorations.decorations()
        for set_id in ("quiet", "editorial"):
            for entry in sets.get_set(set_id).wishes:
                for candidate in entry.candidates:
                    self.assertNotEqual(known[candidate].family, "delights", f"{set_id}: {candidate}")

    def test_a_wish_names_its_narrowing_selector_or_its_slot(self):
        self.assertEqual(wish("hero", "x").where, "hero")
        self.assertEqual(wish("heading", "x", target=TITLES).where, TITLES)

    def test_get_set_and_normalize_set_id(self):
        self.assertIs(sets.get_set("joy"), sets.SETS["joy"])
        with self.assertRaisesRegex(ValueError, r"Unknown decoration set 'nope'. Known sets: quiet, editorial, joy, or none"):
            sets.get_set("nope")
        with self.assertRaises(ValueError):
            sets.get_set(None)
        self.assertIsNone(sets.normalize_set_id(None))
        self.assertIsNone(sets.normalize_set_id(""))
        self.assertEqual(sets.normalize_set_id("none"), "none")
        self.assertEqual(sets.normalize_set_id("quiet"), "quiet")
        with self.assertRaisesRegex(ValueError, r"config.json.decoration_set: Unknown decoration set 'x'"):
            sets.normalize_set_id("x", field="config.json.decoration_set")
        with self.assertRaisesRegex(ValueError, "decoration_set must be a decoration set id or none"):
            sets.normalize_set_id(3)

    def test_place_set_rejects_an_unknown_set(self):
        with self.assertRaisesRegex(ValueError, "Unknown decoration set"):
            sets.place_set("nope", None)


class PlacementTests(unittest.TestCase):
    def test_the_sets_on_the_default_theme(self):
        default = themes.get_theme(themes.DEFAULT_THEME)
        self.assertEqual(sets.place_set("quiet", default), (
            ("dot-grid-fade", "page"), ("fade-rule", "section"), ("table-header-rule", "table"),
            ("quote-mark", "quote"), ("grow-underline", "link"), ("fade-rule", "footer"),
        ))
        self.assertEqual(sets.place_set("editorial", default), (
            ("heading-rule", TITLES), ("passe-partout", "figure"), ("quote-mark", "quote"),
            ("table-header-rule", "table"), ("footer-ticks", "footer"),
        ))
        joy = sets.place_set("joy", default)
        self.assertEqual(plain(joy), (
            ("confetti-sprinkle", "hero"), ("star-doodles", TITLES), ("hop-arrow", "button"),
            ("houseplant-corner", "card"), ("wink-dot-nav", "nav"),
        ))
        for decoration_id, target in joy:
            self.assertIsNotNone(themes.first_of_base(target), f"{decoration_id} is a single moment")
            self.assertEqual(target, themes.first_of(themes.first_of_base(target)))
        self.assertEqual(sets.place_set("quiet", None), sets.place_set("quiet", default))

    def test_placement_is_deterministic(self):
        for theme in themes.list_themes():
            for set_id in sets.SETS:
                with self.subTest(theme=theme.id, set=set_id):
                    self.assertEqual(sets.place_set(set_id, theme), sets.place_set(set_id, theme))

    def test_picks_follow_the_order_of_the_wishes_and_one_pick_per_wish(self):
        picks = place(None, wish("table", "table-header-rule"), wish("quote", "quote-mark"), wish("hero", "fade-rule"))
        self.assertEqual(picks, (("table-header-rule", "table"), ("quote-mark", "quote"), ("fade-rule", "hero")))
        picks = place(None, wish("hero", "fade-rule", "dot-grid-fade"))
        self.assertEqual(picks, (("fade-rule", "hero"),), "the first candidate that fits wins; the rest are not added")

    def test_the_first_candidate_that_fits_wins_and_a_wish_nothing_fits_is_skipped(self):
        theme = plain_theme(decorations=(("dot-grid-fade", "hero"),))
        self.assertEqual(place(theme, wish("hero", "fade-rule", "topographic-contours")),
                         (("topographic-contours", "hero"),), "fade-rule needs the background the theme uses")
        self.assertEqual(place(theme, wish("hero", "fade-rule", "diagonal-hatch")), ())

    def test_a_decoration_the_theme_already_uses_is_never_repeated(self):
        theme = plain_theme(decorations=(("fade-rule", "footer"),))
        self.assertEqual(place(theme, wish("hero", "fade-rule", "dot-grid-fade")), (("dot-grid-fade", "hero"),))

    def test_channels_conflict_on_overlapping_slots_only(self):
        theme = plain_theme(decorations=(("quote-mark", "quote"),))
        self.assertEqual(place(theme, wish("quote", "quote-rail", "quote-mark")), (), "::before is taken on quotes")
        self.assertEqual(place(theme, wish("list", "bullet-ornaments")), (("bullet-ornaments", "list"),))
        theme = plain_theme(decorations=(("fade-rule", "hero"),))
        self.assertEqual(place(theme, wish("section", "dot-grid-fade")), (), "some sections are heroes")
        self.assertEqual(place(theme, wish("card", "dot-grid-fade")), (("dot-grid-fade", "card"),),
                         "cards are never heroes")

    def test_a_literal_theme_target_blocks_the_slot_that_shares_its_elements(self):
        theme = plain_theme(decorations=(("heading-rule", TITLES),))
        self.assertEqual(place(theme, wish("heading", "star-doodles", target=TITLES)), ())
        self.assertEqual(place(theme, wish("heading", "star-doodles")), (), "the heading slot includes the h2")
        self.assertEqual(place(theme, wish("heading", "star-doodles", target="main h1")),
                         (("star-doodles", "main h1"),), "an h1 cannot be the h2")

    def test_the_theme_css_blocks_the_channels_it_styles_on_overlapping_selectors(self):
        scope = '[data-design-theme="trial"]'
        blocked = {
            f"{scope} main table {{ border: 1px solid var(--color-border); }}": ("table", "table-header-rule"),
            f"{scope} main blockquote::before {{ content: none; }}": ("quote", "quote-mark"),
            f"{scope} :is(main :is(figure, picture)) {{ box-shadow: none; }}": ("figure", "passe-partout"),
            f"{scope} nav a {{ background-image: none; }}": ("link", "grow-underline"),
            f"{scope} footer {{ background: transparent; }}": ("footer", "footer-ticks"),
        }
        for css, (slot, candidate) in blocked.items():
            with self.subTest(css=css):
                self.assertEqual(place(plain_theme(css=css), wish(slot, candidate)), ())
                self.assertEqual(place(plain_theme(css=""), wish(slot, candidate)), ((candidate, slot),))

    def test_the_theme_css_on_other_elements_does_not_block(self):
        scope = '[data-design-theme="trial"]'
        css = f"{scope} main figure {{ border: 1px solid var(--color-border); }}\n{scope} nav {{ box-shadow: none; }}"
        self.assertEqual(place(plain_theme(css=css), wish("table", "table-header-rule")),
                         (("table-header-rule", "table"),))

    def test_a_slot_written_in_the_theme_css_is_the_slot_not_everything(self):
        # The expanded `card` slot in the CSS must block the card, and only the card.
        card = f'[data-design-theme="trial"] :is({themes.THEME_SLOTS["card"]})'
        css = f"{card} {{ background-image: none; border: 0; }}"
        self.assertEqual(place(plain_theme(css=css), wish("card", "corner-brackets")), ())
        self.assertEqual(place(plain_theme(css=css), wish("footer", "footer-ticks")), (("footer-ticks", "footer"),))

    def test_headroom_wants_free_margin_and_an_unclipped_target(self):
        scope = '[data-design-theme="trial"]'
        self.assertEqual(place(plain_theme(), wish("heading", "doodle-crown")), (("doodle-crown", "heading"),))
        for css in (f"{scope} main h2 {{ margin-block: 0 1rem; }}", f"{scope} main :is(h1, h2) {{ margin-block-start: 0; }}",
                    f"{scope} main h3 {{ overflow: hidden; }}", f"{scope} main h2 {{ clip-path: inset(0); }}"):
            with self.subTest(css=css):
                self.assertEqual(place(plain_theme(css=css), wish("heading", "doodle-crown", "scribble-flourish")),
                                 (("scribble-flourish", "heading"),), "the next candidate has no headroom")
        self.assertEqual(
            place(plain_theme(css=f"{scope} main h2 {{ margin-block-end: 1rem; }}"), wish("heading", "doodle-crown")),
            (("doodle-crown", "heading"),), "headroom is above the heading, the bottom margin is free to style",
        )
        self.assertEqual(
            place(plain_theme(css=f"{scope} main h2 {{ overflow: visible; }}"), wish("heading", "doodle-crown")),
            (("doodle-crown", "heading"),),
        )

    def test_a_decoration_that_hangs_below_needs_the_bottom_margin(self):
        scope = '[data-design-theme="trial"]'
        self.assertEqual(place(plain_theme(css=f"{scope} :is(main article) {{ margin-block-end: 0; }}"),
                               wish("card", "smiley-sticker", "houseplant-corner")), (("houseplant-corner", "card"),))
        self.assertEqual(place(plain_theme(css=f"{scope} :is(main article) {{ margin-block-start: 0; }}"),
                               wish("card", "smiley-sticker")), (("smiley-sticker", "card"),))

    def test_nothing_stands_above_a_target_that_a_decoration_masks(self):
        for edge in ("wave-edge", "torn-edge", "pinked-edge", "stamp-perforation", "deckled-edge"):
            with self.subTest(edge=edge):
                theme = plain_theme(decorations=((edge, "hero"),))
                self.assertEqual(place(theme, wish("hero", "confetti-sprinkle", "streamer-curls")),
                                 (("streamer-curls", "hero"),), "the streamers hang inside the hero")
                self.assertEqual(place(theme, wish("card", "peek-cat")), (("peek-cat", "card"),), "a card is not a hero")
        theme = plain_theme(decorations=(("confetti-sprinkle", "hero"),))
        self.assertEqual(place(theme, wish("hero", "wave-edge")), (), "nor does a mask go on a hero with confetti above it")
        css = '[data-design-theme="trial"] main article { mask-image: linear-gradient(var(--color-card), transparent); }'
        self.assertEqual(place(plain_theme(css=css), wish("card", "peek-cat", "houseplant-corner")),
                         (("houseplant-corner", "card"),))

    def test_a_set_judges_a_decoration_by_the_elements_it_paints(self):
        # wink-dot-nav on the nav paints `nav a::after`.
        nav = wish("nav", "wink-dot-nav")
        scope = '[data-design-theme="trial"]'
        self.assertEqual(place(plain_theme(decorations=(("link-arrow", "link"),)), nav), ())
        self.assertEqual(place(plain_theme(css=f'{scope} nav a::after {{ content: ""; }}'), nav), ())
        self.assertEqual(place(plain_theme(css=f'{scope} nav::after {{ content: ""; }}'), nav), (("wink-dot-nav", "nav"),))
        self.assertEqual(place(plain_theme(decorations=(("wiggle-link", "nav"),)), nav), (("wink-dot-nav", "nav"),))
        self.assertEqual(place(plain_theme(decorations=(("hop-arrow", "button"),)), nav), (("wink-dot-nav", "nav"),),
                         "no button stands inside a nav")

    def test_two_headroom_decorations_never_share_targets_that_overlap_or_nest(self):
        # hero and page nest; hero and section overlap; hero and card neither; footer and hero neither.
        picks = place(
            plain_theme(),
            wish("hero", "bunting-flags"), wish("page", "sleepy-moon"), wish("section", "cloud-smile"),
            wish("card", "peek-cat"), wish("footer", "sprout-footer"),
        )
        self.assertEqual(picks, (("bunting-flags", "hero"), ("peek-cat", "card")),
                         "the footer sprout is a character, and the card cat already is one")
        picks = place(plain_theme(), wish("hero", "bunting-flags"), wish("card", "peek-cat"), wish("footer", "streamer-curls"))
        self.assertEqual(picks, (("bunting-flags", "hero"), ("peek-cat", "card"), ("streamer-curls", "footer")))
        theme = plain_theme(decorations=(("bunting-flags", "hero"),))
        self.assertEqual(place(theme, wish("page", "sleepy-moon", "dot-grid-fade")), (("dot-grid-fade", "page"),),
                         "sleepy-moon stands above the page, which holds the hero that already has bunting")

    def test_a_delight_is_placed_on_the_first_match_only_and_a_plain_decoration_keeps_its_target(self):
        raw = place_raw(plain_theme(), wish("heading", "star-doodles", target=TITLES), wish("table", "table-header-rule"),
                        wish("card", "houseplant-corner"), wish("hero", "fade-rule"))
        self.assertEqual(raw[0], ("star-doodles", themes.first_of(TITLES)))
        self.assertEqual(raw[1], ("table-header-rule", "table"), "only delights become single moments")
        self.assertEqual(raw[2], ("houseplant-corner", themes.first_of(themes.THEME_SLOTS["card"])))
        self.assertEqual(raw[3], ("fade-rule", "hero"))
        known = template_decorations.decorations()
        for decoration_id, target in raw:
            self.assertEqual(themes.first_of_base(target) is not None, known[decoration_id].family == "delights")

    def test_a_set_adds_at_most_one_character_and_counts_the_themes_own(self):
        known = template_decorations.decorations()
        self.assertEqual(known["peek-cat"].kind, "character")
        self.assertEqual(known["sprout-footer"].kind, "character")
        picks = place(plain_theme(), wish("card", "peek-cat"), wish("footer", "sprout-footer", "paper-boat"),
                      wish("section", "edge-snail"), wish("hero", "streamer-curls"))
        self.assertEqual(picks, (("peek-cat", "card"), ("streamer-curls", "hero")), "no second character, any slot")
        own = plain_theme(decorations=(("sprout-footer", "footer"),))
        self.assertEqual(place(own, wish("card", "peek-cat", "houseplant-corner"), wish("hero", "streamer-curls")),
                         (("streamer-curls", "hero"),), "the theme already has its character")
        doodle = plain_theme(decorations=(("star-doodles", TITLES),))
        self.assertEqual(place(doodle, wish("card", "houseplant-corner")), (("houseplant-corner", "card"),),
                         "a doodle is not a character")
        self.assertEqual(place(plain_theme(), wish("card", "houseplant-corner"), wish("card", "hedgehog-corner")),
                         (("houseplant-corner", "card"),))

    def test_a_delight_on_the_first_match_does_not_hide_a_conflict_with_the_slot_it_came_from(self):
        theme = plain_theme(decorations=(("star-doodles", TITLES),))
        self.assertEqual(place(theme, wish("heading", "scribble-flourish")), (), "both use ::after on the first title")
        self.assertEqual(place(plain_theme(decorations=(("quote-mark", "quote"),)), wish("card", "houseplant-corner")),
                         (("houseplant-corner", "card"),))

    def test_a_literal_headroom_target_is_assumed_to_nest_with_any_slot(self):
        theme = plain_theme(decorations=(("doodle-crown", "main h1"),))
        self.assertEqual(place(theme, wish("card", "peek-cat", "houseplant-corner")), (("houseplant-corner", "card"),))

    def test_the_layer_budget_skips_a_candidate_that_would_exceed_it(self):
        default = themes.get_theme(themes.DEFAULT_THEME)
        base = themes.layer_bytes(default)
        hero = themes.first_of(themes.THEME_SLOTS["hero"])    # a delight is placed on the first hero only
        costs = {
            name: len(template_decorations.decoration_css(name, themes.target_selector(hero, "boring-default")).encode())
            for name in ("confetti-sprinkle", "bunting-flags")
        }
        self.assertGreater(costs["confetti-sprinkle"], costs["bunting-flags"])
        entry = wish("hero", "confetti-sprinkle", "bunting-flags")
        with mock.patch.object(themes, "LAYER_BUDGET", base + costs["bunting-flags"] + 10):
            self.assertEqual(place(default, entry), (("bunting-flags", "hero"),))
        with mock.patch.object(themes, "LAYER_BUDGET", base + costs["bunting-flags"] - 1):
            self.assertEqual(place(default, entry), ())
        with mock.patch.object(themes, "LAYER_BUDGET", base + costs["confetti-sprinkle"]):
            self.assertEqual(place(default, entry), (("confetti-sprinkle", "hero"),), "exactly the budget fits")

    def test_every_pick_is_counted_against_the_budget(self):
        default = themes.get_theme(themes.DEFAULT_THEME)
        full = themes.layer_bytes(default, themes.resolve_look(None, "joy").decorations)
        with mock.patch.object(themes, "LAYER_BUDGET", full - 1):
            self.assertLess(len(sets.place_set("joy", default)), len(sets.get_set("joy").wishes))
        with mock.patch.object(themes, "LAYER_BUDGET", full):
            self.assertEqual(len(sets.place_set("joy", default)), len(sets.get_set("joy").wishes))

    def test_a_theme_that_follows_the_design_is_sized_with_a_reserve(self):
        import types

        stub = types.SimpleNamespace(
            design_typography_css=lambda design, *, scope=":root": f"{scope} {{ --x: 1; }}", TYPE_PRESETS={},
        )
        theme = plain_theme(typography="from-design")
        with mock.patch.dict(sys.modules, {"template_typography": stub}), \
                mock.patch.object(themes, "_budget_design", lambda: {"name": "probe"}):
            base = themes.layer_bytes(theme)
            self.assertGreaterEqual(base, themes.FROM_DESIGN_RESERVE)
            with mock.patch.object(themes, "LAYER_BUDGET", base + 100):
                self.assertEqual(place(theme, wish("hero", "confetti-sprinkle")), ())


class AtelierTests(unittest.TestCase):
    def test_atelier_already_holds_what_editorial_wishes_for(self):
        atelier = themes.get_theme("atelier")
        self.assertEqual(sets.place_set("editorial", atelier), (), "heading, figure, quote and table are placed by hand")
        self.assertEqual(sets.place_set("quiet", atelier), ())

    def test_joy_on_atelier_places_a_hero_celebration_that_fits_and_runs_out_of_budget(self):
        atelier = themes.get_theme("atelier")
        picks = sets.place_set("joy", atelier)
        self.assertEqual(plain(picks), (("streamer-curls", "hero"),))
        base = themes.layer_bytes(atelier)
        used = themes.layer_bytes(atelier, tuple(atelier.decorations) + picks)
        self.assertGreater(base, 50_000)
        self.assertLessEqual(used, themes.LAYER_BUDGET)
        # Narrowed to the first hero, the confetti no longer fits the 7.6 KB atelier has left; the streamers do.
        hero = themes.first_of(themes.THEME_SLOTS["hero"])
        confetti = len(template_decorations.decoration_css("confetti-sprinkle", themes.target_selector(hero, "atelier")).encode())
        self.assertGreater(base + confetti, themes.LAYER_BUDGET)
        # The next wish that fits the CSS channels is the button arrow; it does not fit what is left.
        button = themes.first_of(themes.THEME_SLOTS["button"])
        arrow = len(template_decorations.decoration_css("hop-arrow", themes.target_selector(button, "atelier")).encode())
        self.assertGreater(used + arrow, themes.LAYER_BUDGET)

    def test_a_site_footer_decoration_does_not_collide_with_atelier_css(self):
        atelier = themes.get_theme("atelier")
        self.assertEqual(place(atelier, wish("footer", "ornament-rule")), (("ornament-rule", "footer"),))
        self.assertEqual(place(atelier, wish("footer", "footer-ticks")), (),
                         "class-only selectors in the theme CSS may reach any element, so the background is taken")


class EveryThemeTests(unittest.TestCase):
    """The requirement of the lane: any set on any registered theme is valid and fits."""

    def test_the_picks_of_the_sets_on_the_shipped_themes(self):
        # docs/templates/decoration-sets.md lists these picks. A change here changes themed pages.
        picks = {
            "atelier": {"quiet": (), "editorial": (), "joy": ("streamer-curls",)},
            "intaglio": {"quiet": (), "editorial": (), "joy": ("confetti-sprinkle", "hop-arrow")},
            "clay": {"quiet": ("quote-mark",), "editorial": ("heading-rule", "quote-mark"),
                     "joy": ("confetti-sprinkle", "star-doodles", "houseplant-corner")},
            "prism": {"quiet": ("quote-mark",), "editorial": ("heading-rule", "quote-mark"),
                      "joy": ("star-doodles", "hop-arrow", "houseplant-corner", "wink-dot-nav")},
        }
        for theme_id, expected in picks.items():
            for set_id, names in expected.items():
                with self.subTest(theme=theme_id, set=set_id):
                    placed = sets.place_set(set_id, themes.get_theme(theme_id))
                    self.assertEqual(tuple(name for name, _ in placed), names)

    def themed(self, look):
        theme = themes.get_theme(look.theme_id)
        return dataclasses.replace(theme, decorations=look.decorations)

    def test_every_theme_with_every_set_passes_the_checks(self):
        for label, look in all_looks():
            with self.subTest(look=label):
                self.assertEqual(themes.check_theme(self.themed(look)), [])

    def test_every_theme_with_every_set_stays_within_the_layer_budget_in_both_modes_and_for_a_site(self):
        design = render_page._page_design(BRIEF, "Budget")
        for label, look in all_looks():
            with self.subTest(look=label):
                sizes = [
                    len(themes.theme_css(look.theme_id, mode=mode, design=design, look=look).encode("utf-8"))
                    for mode in themes.MODES
                ]
                sizes.append(len(themes.theme_css(look.theme_id, dual=True, design=design, look=look).encode("utf-8")))
                self.assertLessEqual(max(sizes), themes.LAYER_BUDGET, sizes)
                self.assertLessEqual(themes.layer_bytes(themes.get_theme(look.theme_id), look.decorations), themes.LAYER_BUDGET)
                self.assertGreaterEqual(themes.layer_bytes(themes.get_theme(look.theme_id), look.decorations), max(sizes))

    def test_every_theme_default_resolves(self):
        for theme in themes.list_themes():
            with self.subTest(theme=theme.id):
                look = themes.resolve_look(theme.id)
                self.assertEqual(look.motion_profile, theme.motion_profile)
                if theme.id == themes.DEFAULT_THEME:
                    self.assertEqual((look.theme_id, look.decoration_set), (None, None))
                else:
                    self.assertEqual((look.theme_id, look.decoration_set), (theme.id, theme.decoration_set))
                    self.assertEqual(look.decorations[:len(theme.decorations)], theme.decorations)
                    if theme.decoration_set is not None:
                        self.assertIn(theme.decoration_set, sets.SETS)
                        self.assertEqual(look.decorations[len(theme.decorations):], sets.place_set(theme.decoration_set, theme))

    def test_a_set_never_repeats_what_the_theme_places_and_picks_are_new_pairs(self):
        for label, look in all_looks():
            theme = themes.get_theme(look.theme_id)
            own = [item for item, _ in theme.decorations]
            picks = look.decorations[len(theme.decorations):]
            with self.subTest(look=label):
                self.assertEqual(look.decorations[:len(theme.decorations)], tuple(theme.decorations))
                self.assertFalse(set(own) & {item for item, _ in picks})

    def test_picks_never_share_a_channel_with_the_theme_css_or_each_other_or_the_theme_decorations(self):
        for label, look in all_looks():
            theme = themes.get_theme(look.theme_id)
            claims = themes.css_claims(theme.css)
            pairs = list(look.decorations)
            first_pick = len(theme.decorations)
            with self.subTest(look=label):
                for index in range(first_pick, len(pairs)):
                    name, target = pairs[index]
                    needs = themes.placement_channels(name)
                    for selector, channels in claims:
                        self.assertFalse(needs & channels and themes.targets_may_overlap(target, selector),
                                         f"{name} on {target} meets the theme CSS on {selector[:50]}")
                    for other in range(index):
                        other_name, other_target = pairs[other]
                        self.assertFalse(
                            needs & themes.placement_channels(other_name) and themes.targets_may_overlap(target, other_target),
                            f"{name} on {target} shares a channel with {other_name} on {other_target}",
                        )
                        if themes.has_headroom(name) and themes.has_headroom(other_name):
                            self.assertFalse(themes.targets_may_nest(target, other_target),
                                             f"{name} and {other_name} both stand above targets that may nest")


class SingleMomentTests(unittest.TestCase):
    """Delights are single moments, characters are rare, and a set never leaves a clash for the page to find."""

    def test_every_delight_a_set_places_is_narrowed_to_the_first_match(self):
        known = template_decorations.decorations()
        for label, look in all_looks():
            theme = themes.get_theme(look.theme_id)
            for decoration_id, target in look.decorations[len(theme.decorations):]:
                with self.subTest(look=label, decoration=decoration_id):
                    narrowed = themes.first_of_base(target) is not None
                    self.assertEqual(narrowed, known[decoration_id].family == "delights")

    def test_a_look_adds_at_most_one_character_and_none_when_the_theme_has_one(self):
        known = template_decorations.decorations()
        for label, look in all_looks():
            theme = themes.get_theme(look.theme_id)
            own = sum(1 for item, _ in theme.decorations if known[item].kind == "character")
            added = sum(1 for item, _ in look.decorations[len(theme.decorations):] if known[item].kind == "character")
            with self.subTest(look=label):
                self.assertLessEqual(added, 1)
                self.assertEqual(added if own else 0, 0)

    def test_no_look_leaves_an_uncertain_pair_that_involves_a_set_decoration(self):
        for label, look in all_looks():
            theme = themes.get_theme(look.theme_id)
            first_pick = len(theme.decorations)
            with self.subTest(look=label):
                for earlier, later, shared in themes.uncertain_pairs(tuple(look.decorations)):
                    self.assertLess(later, first_pick, f"{look.decorations[later]} clashes with {look.decorations[earlier]}")

    def test_sets_never_fail_a_render(self):
        keys = [entry["key"] for entry in render_page.library_index()][::5]
        for label, look in all_looks():
            theme_id = None if look.theme_id == themes.DEFAULT_THEME else look.theme_id
            set_id = look.decoration_set
            for key in keys[:6]:
                with self.subTest(look=label, template=key):
                    html = render_page.render_page(BRIEF, key, design_theme=theme_id, decoration_set=set_id)
                    self.assertEqual(themes.rendered_conflicts(look.decorations, html, key), [])

    def test_no_page_is_parsed_when_a_look_has_no_uncertain_pair(self):
        with mock.patch.object(template_selectors, "parse_html", side_effect=AssertionError("parsed a page")):
            for label, look in all_looks():
                with self.subTest(look=label):
                    themes.check_rendered_look(look, "<html></html>", "template 'x'")
            self.assertEqual(themes.rendered_conflicts((), "<html></html>"), [])


class RealMarkupTests(unittest.TestCase):
    """Run every look over the real templates: no element gets two decorations on one channel."""

    def test_no_element_carries_two_decorations_on_one_channel_and_no_headroom_decoration_nests(self):
        looks = [(label, look) for label, look in all_looks() if look.decorations]
        targets = sorted({target for _, look in looks for _, target in look.decorations})
        parsed = {target: template_selectors.parse(themes.THEME_SLOTS.get(target, target)) for target in targets}
        known = template_decorations.decorations()
        problems = {}
        documents = 0
        moments = {}
        for _, name, document in corpus_documents():
            documents += 1
            matched = {target: {node.uid for node in document.select(parsed[target])} for target in targets}

            def painted(decoration_id, channel, target):
                """The elements a decoration really paints, which may stand below its target."""
                found = set()
                for selector in themes.painted_targets(decoration_id, channel, target):
                    if selector not in matched:
                        text = themes.THEME_SLOTS.get(selector, selector)
                        matched[selector] = {node.uid for node in document.select(text)}
                    found |= matched[selector]
                return found

            for label, look in looks:
                theme = themes.get_theme(look.theme_id)
                pairs = list(look.decorations)
                first_pick = len(theme.decorations)
                for index, (name_a, target_a) in enumerate(pairs):
                    if index >= first_pick and known[name_a].family == "delights":
                        # A delight a set places is one moment of the page: at most one element, never one per match.
                        if len(matched[target_a]) > 1:
                            problems.setdefault((label, name_a, "more than one element"), name)
                        moments[name_a] = moments.get(name_a, 0) + len(matched[target_a])
                    for other in range(index):
                        name_b, target_b = pairs[other]
                        if index < first_pick:
                            continue    # two decorations of the theme itself: check_theme's job
                        channels = themes.placement_channels(name_a) & themes.placement_channels(name_b)
                        if matched[target_a] & matched[target_b] and channels:
                            problems.setdefault((label, name_a, name_b), name)
                        for channel in channels:
                            if painted(name_a, channel, target_a) & painted(name_b, channel, target_b):
                                problems.setdefault((label, name_a, name_b, channel), name)
                        if themes.has_headroom(name_a) and themes.has_headroom(name_b):
                            for uid in matched[target_a]:
                                ancestors = {ancestor.uid for ancestor in document.elements[uid].ancestors()}
                                if ancestors & matched[target_b]:
                                    problems.setdefault((label, name_a, name_b, "nest"), name)
                            for uid in matched[target_b]:
                                ancestors = {ancestor.uid for ancestor in document.elements[uid].ancestors()}
                                if ancestors & matched[target_a]:
                                    problems.setdefault((label, name_a, name_b, "nest"), name)
        self.assertEqual(documents, 403)
        self.assertEqual(problems, {})
        for decoration_id in ("confetti-sprinkle", "star-doodles", "hop-arrow", "houseplant-corner", "wink-dot-nav"):
            self.assertGreater(moments.get(decoration_id, 0), 100, f"{decoration_id} must show up on many pages")


if __name__ == "__main__":
    unittest.main()
