import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import template_decorations
from template_decorations import FAMILIES, Decoration, check, decoration_css, decorations, expand, list_decorations


def _item(**changes):
    fields = {
        "id": "sample-dots",
        "family": "backdrops",
        "kind": "backdrop",
        "name": "Sample dots",
        "description": "Evenly spaced dots.",
        "css": "%SEL% { background-image: radial-gradient(%INK% 1px, transparent 1.5px); background-size: %SIZE% %SIZE%; }",
        "uses": ("background",),
        "targets": ("page",),
    }
    fields.update(changes)
    return Decoration(**fields)


class DecorationRulesTest(unittest.TestCase):
    def test_a_valid_decoration_has_no_problems(self):
        self.assertEqual(check([_item()]), [])

    def test_a_mask_data_url_may_hold_literal_colours_and_parentheses(self):
        css = (
            "%SEL% { position: relative; isolation: isolate; }\n"
            "%SEL%::after { content: \"\"; position: absolute; inset-inline-end: 0; inline-size: 3rem; block-size: 3rem;"
            " background: %ACCENT%; mask: url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg'"
            " viewBox='0 0 10 10'%3E%3Cpath fill='%23000' transform='rotate(45 5 5)' d='M2 2h6v6z'/%3E%3C/svg%3E\")"
            " center/contain no-repeat; pointer-events: none; z-index: -1; }"
        )
        self.assertEqual(check([_item(id="mask-shape", family="accents", kind="accent", css=css,
                                      uses=("::after", "mask"), targets=("hero",))]), [])

    def test_each_rule_is_enforced(self):
        cases = {
            "id must be kebab-case": {"id": "Bad_Id"},
            "kind": {"kind": "divider"},
            "unknown family": {"family": "misc"},
            "name and description": {"name": " "},
            "uses must name": {"uses": ("glow",)},
            "targets must name": {"targets": ("sidebar",)},
            "must use %SEL%": {"css": ".x { color: currentColor; }"},
            "unbalanced braces": {"css": "%SEL% { color: currentColor; "},
            "@import": {"css": "@import 'a.css'; %SEL% { color: currentColor; }"},
            "url() is allowed only": {"css": "%SEL% { background: url(a.png); }"},
            "no network": {"css": "%SEL% { background: url(\"https://example.com/a.svg\"); }"},
            "literal colour": {"css": "%SEL% { border-color: #ffffff; }"},
            "physical left/right": {"css": "%SEL% { margin-left: 1px; }"},
            "alternative-text form": {"css": "%SEL%::before { content: \"*\"; }"},
            "needs the alternative-text": {"css": "%SEL%::before { content: counter(step); }"},
            "non-empty content needs": {"css": "%SEL%::before { content: \"§ \" counter(step); }"},
            "prefers-reduced-motion": {"css": "%SEL% { transition: opacity .2s; }", "motion": True},
            "motion flag": {"css": "%SEL% { color: currentColor; }", "motion": True},
            "keyboard focus": {"css": "%SEL%:hover { outline-color: %ACCENT%; }"},
            "at least 2s": {"css": "%SEL% { animation: wobble 1.2s ease-in-out infinite; }"
                                   " @media (prefers-reduced-motion: reduce) { %SEL% { animation: none; } }",
                            "motion": True},
            "larger than": {"css": "%SEL% { --pad: '" + "x" * template_decorations.MAX_BYTES + "'; }"},
        }
        for expected, changes in cases.items():
            with self.subTest(expected):
                problems = check([_item(**changes)])
                self.assertTrue(any(expected in problem for problem in problems), problems)

    def test_css_that_does_not_close_what_it_opens_is_rejected(self):
        cases = {
            "unbalanced parentheses": "%SEL% { inline-size: calc(1px + 2px; }",
            "unbalanced brackets": "%SEL%[data-x { color: currentColor; }",
            "unbalanced braces": "} %SEL% { color: currentColor; } {",
            "unterminated string": "%SEL%::before { content: \"; color: currentColor; }",
            "unterminated comment": "%SEL% { color: currentColor; } /* the end",
        }
        for expected, css in cases.items():
            with self.subTest(expected):
                self.assertIn(f"sample-dots: {expected}", check([_item(css=css)]))
        for css in (
            "%SEL% { color: currentColor; } /* an open ( and { and \" in a comment */",
            "%SEL% { --deco-mark: \") } \\\" /*\"; }",
            "%SEL% > :is(a, [data-x=\"(\"]) { inline-size: calc((1px + 2px) * 2); }",
        ):
            with self.subTest(css):
                self.assertEqual(check([_item(css=css)]), [])

    def test_every_literal_colour_and_image_set_is_rejected(self):
        for value in ("crimson", "Tomato", "RebeccaPurple", "color(srgb 1 0 0)", "color-mix(in srgb, coral, %ACCENT%)"):
            with self.subTest(value):
                problems = check([_item(css=f"%SEL% {{ background-color: {value}; }}")])
                self.assertTrue(any("literal colour" in problem for problem in problems), problems)
        for value in ("color(from %ACCENT% srgb g b r)", "var(--deco-gold, %ACCENT%)", "Canvas"):
            with self.subTest(value):
                self.assertEqual(check([_item(css=f"%SEL% {{ white-space: nowrap; background-color: {value}; }}")]), [])
        problems = check([_item(css="%SEL% { background-image: image-set(\"tracker.png\" 1x); }")])
        self.assertEqual(problems, ["sample-dots: image-set() is not allowed"])

    def test_a_misspelt_placeholder_is_rejected(self):
        self.assertEqual(
            check([_item(css="%SEL% { color: %ACCENTT%; }")]), ["sample-dots: unknown placeholder %ACCENTT%"],
        )
        for name in ("%ACCENT3%", "%INK_2%"):
            self.assertEqual(check([_item(css=f"%SEL% {{ color: {name}; }}")]), [f"sample-dots: unknown placeholder {name}"])

    def test_a_fast_loop_is_found_however_it_is_written(self):
        still = " @media (prefers-reduced-motion: reduce) { %SEL% { animation: none; } }"
        for declarations, fast in (
            ("animation-name: a; animation-duration: .3s; animation-iteration-count: infinite;", True),
            ("animation: a 4s infinite, b .2s infinite;", True),
            ("animation: a .2s 1, b 4s cubic-bezier(.1, .2, .3, 1) infinite;", False),
            ("animation: a 4s infinite; animation-duration: 900ms;", True),
            ("animation: a 1s infinite; animation-duration: 3s;", False),
            ("animation-duration: 4s, 1s; animation-iteration-count: infinite;", True),
            ("animation: a var(--deco-speed, 4s) infinite;", False),
        ):
            with self.subTest(declarations):
                problems = check([_item(css=f"%SEL% {{ {declarations} }}{still}", motion=True)])
                self.assertEqual(any("at least 2s" in problem for problem in problems), fast, problems)
                self.assertEqual(len(problems), int(fast), problems)

    def test_the_reduced_motion_rule_must_stop_the_motion(self):
        for name, moving in (("animation", "animation: a 1s 1"), ("transition", "transition: opacity .2s")):
            css = f"%SEL% {{ {moving}; }} @media (prefers-reduced-motion: reduce) {{ %SEL% {{ REDUCED; }} }}"
            with self.subTest(name):
                self.assertEqual(
                    check([_item(css=css.replace("REDUCED", "opacity: 1"), motion=True)]),
                    [f"sample-dots: the prefers-reduced-motion: reduce rule needs {name}: none"],
                )
                self.assertEqual(check([_item(css=css.replace("REDUCED", f"{name}: none"), motion=True)]), [])

    def test_the_reduced_motion_rule_must_come_last(self):
        # At the same weight the later rule wins, so motion that starts after the rule is never switched off.
        moving = "%SEL% { animation: a 1s 1; }"
        still = "@media (prefers-reduced-motion: reduce) { %SEL% { animation: none; } }"
        late = "sample-dots: the prefers-reduced-motion: reduce rule must come after the last rule that sets animation"
        nested = "@media not print { %s %s }"
        for css, problems in (
            (f"{moving} {still}", []),
            (f"{still} {moving}", [late]),
            (f"{moving} {still} {moving}", [late]),
            (nested % (moving, still), []),
            (nested % (still, moving), [late]),
            (nested % (still.replace("animation: none", "opacity: 1"), moving),
             ["sample-dots: the prefers-reduced-motion: reduce rule needs animation: none"]),
            (f"@media (prefers-reduced-motion: no-preference) {{ {moving} }}", []),
            (f"@media (prefers-reduced-motion: no-preference) and (min-width: 40rem) {{ {moving} }}", []),
            (f"{still} @media (prefers-reduced-motion: no-preference) {{ {moving} }}", []),
            (f"{still} @media not (prefers-reduced-motion: reduce) {{ {moving} }}", []),
            (still.replace("none", "none !important") + moving, []),
            (f"@media (prefers-reduced-motion: no-preference), print {{ {moving} }}",
             ["sample-dots: the prefers-reduced-motion: reduce rule needs animation: none"]),
            (f"@media not (prefers-reduced-motion: no-preference) {{ {moving} }}",
             ["sample-dots: the prefers-reduced-motion: reduce rule needs animation: none"]),
            (f"@media not (prefers-reduced-motion: reduce) {{ {moving} }} %SEL% {{ transition: opacity .2s; }}",
             ["sample-dots: the prefers-reduced-motion: reduce rule needs transition: none"]),
        ):
            with self.subTest(css):
                self.assertEqual(check([_item(css=css, motion=True)]), problems)

    def test_decorative_content_with_alternative_text_passes(self):
        css = "%SEL%::before { content: \"\\2766\" / \"\"; color: %ACCENT%; }"
        item = _item(id="fleuron", family="dividers", kind="ornament", css=css, uses=("::before",),
                     targets=("heading",))
        self.assertEqual(check([item]), [])

    def test_several_empty_contents_are_not_mistaken_for_text(self):
        css = "%SEL%::before { content: \"\"; inline-size: 1px; } %SEL%::after { content: \"\"; block-size: 1px; }"
        item = _item(id="two-rules", family="dividers", kind="divider", css=css, uses=("::before", "::after"),
                     targets=("section",))
        self.assertEqual(check([item]), [])

    def test_mixed_text_and_counters_with_empty_alternative_text_pass(self):
        css = "%SEL%::before { content: \"§ \" counter(step) / \"\"; } %SEL%::after { content: \"\"; }"
        item = _item(id="section-sign-sample", family="dividers", kind="ornament", css=css,
                     uses=("::before", "::after"), targets=("heading",))
        self.assertEqual(check([item]), [])

    def test_duplicate_ids_are_reported(self):
        self.assertTrue(any("duplicate" in problem for problem in check([_item(), _item()])))

    def test_expand_replaces_every_placeholder(self):
        css = expand("%SEL% { color: %INK%; background: %SOFT%; border-color: %ACCENT%; outline-color: %PAPER%;"
                     " inline-size: %SIZE%; }", ".card")
        self.assertNotRegex(css, r"%[A-Z]+%")
        self.assertTrue(css.startswith(".card {"))
        self.assertIn("var(--deco-ink,", css)


class DecorationRegistryTest(unittest.TestCase):
    def test_two_hundred_decorations_fifty_per_family(self):
        registry = decorations()
        self.assertEqual(len(registry), 200)
        self.assertEqual(FAMILIES, ("backdrops", "dividers", "accents", "delights"))
        for family in FAMILIES:
            with self.subTest(family):
                self.assertEqual(len(list_decorations(family=family)), 50)

    def test_catalogue_is_closed_at_200(self):
        count = len(decorations())
        self.assertEqual(
            count,
            200,
            f"The decoration catalogue is closed at 200 entries, but it holds {count}. It grows through decoration "
            "sets and materials (docs/templates/decoration-sets.md, docs/templates/materials.md), not through new "
            "entries.",
        )

    def test_the_last_fifty_are_the_delights(self):
        self.assertEqual({item.family for item in list(decorations().values())[-50:]}, {"delights"})

    def test_every_registered_decoration_is_valid(self):
        self.assertEqual(check(list(decorations().values())), [])

    def test_a_duplicate_id_across_the_families_stops_the_registry(self):
        import template_decorations_accents as accents

        backdrop = list_decorations(family="backdrops")[0]
        with mock.patch.object(template_decorations, "_REGISTRY", None):
            with mock.patch.object(accents, "DECORATIONS", (*accents.DECORATIONS, backdrop)):
                with self.assertRaisesRegex(ValueError, "duplicate id"):
                    decorations()

    def test_each_family_uses_every_one_of_its_kinds(self):
        for family, kinds in template_decorations.KINDS.items():
            used = {item.kind for item in list_decorations(family=family)}
            with self.subTest(family):
                self.assertEqual(used, set(kinds))

    def test_decoration_css_is_screen_only_and_expanded(self):
        first = next(iter(decorations()))
        css = decoration_css(first, '[data-design-theme="x"] main > section')
        self.assertTrue(css.startswith("@media not print {"))
        self.assertIn('[data-design-theme="x"] main > section', css)
        self.assertNotIn("%SEL%", css)
        self.assertNotIn("%INK%", css)

    def test_a_selector_list_is_wrapped_so_pseudo_elements_apply_to_every_item(self):
        first = next(iter(decorations()))
        css = decoration_css(first, "main > section, footer")
        self.assertIn(":is(main > section, footer)", css)

    def test_unknown_ids_and_bad_selectors_are_rejected(self):
        with self.assertRaises(ValueError):
            decoration_css("no-such-decoration", "main")
        first = next(iter(decorations()))
        for selector in ("", "main { color: red }", None):
            with self.subTest(selector=selector), self.assertRaises(ValueError):
                decoration_css(first, selector)


if __name__ == "__main__":
    unittest.main()
