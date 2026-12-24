"""Coverage for ``template_selectors``: the selector parser, the matcher, the static analysis and the measuring helper.

The module is small, but the theme conflict check and the decoration sets trust it, so these tests pin the
selector subset it promises, the way a pseudo-element is stripped, and what ``provably_disjoint`` may claim.
The corpus helpers at the bottom (``corpus_markup``, ``corpus_documents``) render all 201 templates and a
201-page layout site once; ``test_template_themes`` and ``test_template_decoration_sets`` reuse them.
"""

import atexit
from pathlib import Path
import shutil
import sys
import tempfile
import unittest


SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))

import render_page
import render_site
import template_selectors as ts


BRIEF = "B2B analytics SaaS"

PAGE = """<!doctype html>
<html lang="en" dir="ltr"><head><title>Probe</title><style>a { color: red; }</style></head>
<body class="home">
<header class="site-header"><nav aria-label="Main"><a href="/a" class="cta first">A</a><a href="/b" id="second" class="cta">B</a></nav></header>
<main>
<section data-section-kind="steps" class="block-hero"><h2 class="title">One</h2><p>x<br>y</p><img src="i.png" alt=""><ul><li>1<li>2<li>3</ul></section>
<section class="plain" dir="rtl"><h2>Two</h2><figure><img alt=""><figcaption>c</figcaption></figure><blockquote><p>q</p></blockquote></section>
<input type="checkbox" checked><input type="text" required><input type="submit" value="Go"><button disabled>b</button><p></p>
<a href="https://example.com/x.pdf" lang="fr-CA">pdf</a>
</main>
<footer class="site-footer">f</footer>
</body></html>"""


def labels(nodes):
    return [node.tag + (f"#{node.attrs['id']}" if "id" in node.attrs else "") for node in nodes]


class ParserTests(unittest.TestCase):
    def test_a_selector_list_is_split_at_top_level_commas_only(self):
        parsed = ts.parse('a:is(b, c), [x="1,2"], d')
        self.assertEqual(len(parsed), 3)
        self.assertEqual([item.subject.tag for item in parsed], ["a", None, "d"])

    def test_the_simple_selectors_are_recorded(self):
        subject = ts.parse('a#top.one.two[href^="http"]:first-child')[0].subject
        self.assertEqual(subject.tag, "a")
        kinds = [simple[0] for simple in subject.simples]
        self.assertEqual(kinds, ["id", "class", "class", "attr", "pseudo"])
        self.assertIn(("attr", "href", "^=", "http", False), subject.simples)

    def test_type_names_are_case_insensitive_and_escapes_are_decoded(self):
        self.assertEqual(ts.parse("MAIN A")[0].parts[0][1].tag, "main")
        self.assertEqual(ts.parse(r".a\:b")[0].subject.simples, (("class", "a:b"),))
        self.assertEqual(ts.parse(r".\31 x")[0].subject.simples, (("class", "1x"),))

    def test_the_four_combinators_are_kept(self):
        parts = ts.parse("a b > c + d ~ e")[0].parts
        self.assertEqual([combinator for combinator, _ in parts], ["", " ", ">", "+", "~"])

    def test_pseudo_elements_are_stripped_from_the_subject_but_recorded(self):
        for text, element in (("p::before", "::before"), ("p:after", "::after"), ("li::marker", "::marker"),
                              ("p::first-letter", "::first-letter"), ("p:first-line", "::first-line"),
                              ("input::placeholder", "::placeholder")):
            with self.subTest(text):
                subject = ts.parse(text)[0].subject
                self.assertEqual(subject.pseudo_element, element)
                self.assertEqual(subject.simples, ())
        self.assertEqual(ts.pseudo_element("main li::marker"), "::marker")
        self.assertIsNone(ts.pseudo_element("main li"))
        self.assertEqual(ts.parse("a:hover::after")[0].subject.pseudo_element, "::after")

    def test_functional_pseudo_classes_take_selector_lists_and_complex_selectors(self):
        subject = ts.parse(".a:not(.b .c, d > e):is(f, g):where(h)")[0].subject
        self.assertEqual([simple[0] for simple in subject.simples], ["class", "not", "is", "is"])
        inner = subject.simples[1][1]
        self.assertEqual([len(item.parts) for item in inner], [2, 2])

    def test_attribute_flags_and_unquoted_values(self):
        self.assertEqual(ts.parse('[x="A" i]')[0].subject.simples, (("attr", "x", "=", "a", True),))
        self.assertEqual(ts.parse('[x="A" s]')[0].subject.simples, (("attr", "x", "=", "A", False),))
        self.assertEqual(ts.parse("[x=abc]")[0].subject.simples, (("attr", "x", "=", "abc", False),))
        self.assertEqual(ts.parse("[x~=b]")[0].subject.simples[0][2], "~=")
        self.assertEqual(ts.parse('input[type="TEXT"]')[0].subject.simples[0][3], "text")   # type is case-insensitive

    def test_a_selector_the_module_cannot_read_is_a_selector_error(self):
        for text in ("", "   ", "a >", "a,", "[", "[x=", "a[b", ":is(a", "a::", "ns|a", "a b )", ".", "#"):
            with self.subTest(text):
                with self.assertRaises(ts.SelectorError):
                    ts.parse(text)
        self.assertIsNone(ts.split_list("a >"))
        self.assertIsNotNone(ts.split_list("a > b"))
        with self.assertRaises(ts.SelectorError):
            ts.parse(5)

    def test_the_slot_selectors_of_the_theme_system_parse(self):
        import template_themes

        for name, selector in template_themes.THEME_SLOTS.items():
            with self.subTest(slot=name):
                self.assertTrue(ts.parse(selector))


class MatcherTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.document = ts.parse_html(PAGE)

    def select(self, selector):
        return labels(self.document.select(selector))

    def test_type_class_id_and_universal(self):
        self.assertEqual(self.select("h2"), ["h2", "h2"])
        self.assertEqual(self.select(".cta"), ["a", "a#second"])
        self.assertEqual(self.select("#second"), ["a#second"])
        self.assertEqual(self.select("a.cta.first"), ["a"])
        self.assertEqual(len(self.select("*")), len(self.document.elements))
        self.assertEqual(self.select("body.home"), ["body"])

    def test_void_elements_and_implied_end_tags_build_the_right_tree(self):
        self.assertEqual(self.select("p > br"), ["br"])
        self.assertEqual(self.select("section > img"), ["img"])
        self.assertEqual(self.select("ul > li"), ["li", "li", "li"])
        self.assertEqual(self.select("li li"), [], "an unclosed li closes the one before it")
        self.assertEqual(self.select("figure > img + figcaption"), ["figcaption"])

    def test_the_four_combinators(self):
        self.assertEqual(self.select("main h2"), ["h2", "h2"])
        self.assertEqual(self.select("main > h2"), [])
        self.assertEqual(self.select("main section > h2"), ["h2", "h2"])
        self.assertEqual(self.select("h2 + p"), ["p"])
        self.assertEqual(self.select("h2 ~ img"), ["img"], "the second img is inside a figure, not a sibling")
        self.assertEqual(self.select("h2 ~ ul"), ["ul"])
        self.assertEqual(self.select("section.block-hero + section"), ["section"])
        self.assertEqual(self.select("nav a + a"), ["a#second"])

    def test_attribute_operators(self):
        cases = {
            "[data-section-kind]": ["section"],
            '[data-section-kind="steps"]': ["section"],
            '[class~="cta"]': ["a", "a#second"],
            '[class|="block"]': ["section"],
            '[class^="block-"]': ["section"],
            '[class$="-hero"]': ["section"],
            '[class*="lock-he"]': ["section"],
            '[href$=".pdf"]': ["a"],
            '[href^="https:" i]': ["a"],
            '[href*="example" s]': ["a"],
            '[class=""]': [],
            '[class^=""]': [],
            '[type="TEXT"]': ["input"],
            '[type=checkbox]': ["input"],
        }
        for selector, expected in cases.items():
            with self.subTest(selector):
                self.assertEqual(self.select(selector), expected)

    def test_is_where_and_not_take_lists_and_complex_selectors(self):
        self.assertEqual(self.select("main :is(h2, blockquote)"), ["h2", "h2", "blockquote"])
        self.assertEqual(self.select(":where(figure, img) > figcaption"), ["figcaption"])
        self.assertEqual(self.select("nav a:not(.first)"), ["a#second"])
        self.assertEqual(self.select("nav a:not(.first, #second)"), [])
        self.assertEqual(self.select("section:not(.plain, [data-section-kind])"), [])
        self.assertEqual(self.select("li:not(ul li:first-child)"), ["li", "li"])
        self.assertEqual(self.select("h2:is(.title, .nope)"), ["h2"])

    def test_has(self):
        self.assertEqual(self.select("section:has(figure)"), ["section"])
        self.assertEqual(self.select("section:has(> ul)"), ["section"])
        self.assertEqual(self.select("section:has(> figcaption)"), [])
        self.assertEqual(self.select("h2:has(+ p)"), ["h2"])
        self.assertEqual(self.select("section:has(h2 ~ blockquote)"), ["section"])

    def test_structural_pseudo_classes(self):
        self.assertEqual(self.select(":root"), ["html"])
        self.assertEqual(self.select("li:first-child"), ["li"])
        self.assertEqual(self.select("li:last-child"), ["li"])
        self.assertEqual(self.select("li:nth-child(2)"), ["li"])
        self.assertEqual(self.select("li:nth-child(odd)"), ["li", "li"])
        self.assertEqual(self.select("li:nth-child(2n)"), ["li"])
        self.assertEqual(self.select("li:nth-child(-n+2)"), ["li", "li"])
        self.assertEqual(self.select("li:nth-last-child(1)"), ["li"])
        self.assertEqual(self.select("section:nth-of-type(2)"), ["section"])
        self.assertEqual(self.select("section:first-of-type"), ["section"])
        self.assertEqual(self.select("section:only-of-type"), [])
        self.assertEqual(self.select("li:only-child"), [])
        self.assertEqual(self.select("p:empty"), ["p"])
        self.assertEqual(self.select("p:not(:empty)"), ["p", "p"])
        self.assertEqual(self.select("main > :nth-child(2 of section)"), ["section"])
        self.assertEqual(self.select("li:nth-last-child(2 of li)"), ["li"])
        self.assertEqual(self.select("p:nth-child(1 of section)"), [], "an element outside the list has no place in it")

    def test_places_among_siblings_agree_with_a_count_by_hand(self):
        document = ts.parse_html("<ul>" + "".join(
            f'<{tag} class="{name}">x</{tag}>' for tag, name in
            (("li", "a"), ("p", "b"), ("li", "b"), ("li", "a"), ("p", "a"), ("li", "b"), ("b", "a"))
        ) + "</ul><p>alone</p>")
        items = document.by_tag["ul"][0].children
        of_a = [node for node in items if "a" in node.classes]
        for index, node in enumerate(of_a, start=1):
            self.assertEqual(document.select(f"ul > :nth-child({index} of .a)"), [node])
            self.assertEqual(document.select(f"ul > :nth-last-child({len(of_a) - index + 1} of .a)"), [node])
        for tag in ("li", "p", "b"):
            same = [node for node in items if node.tag == tag]
            for index, node in enumerate(same, start=1):
                self.assertEqual(document.select(f"ul > {tag}:nth-of-type({index})"), [node])
                self.assertEqual(document.select(f"ul > {tag}:nth-last-of-type({len(same) - index + 1})"), [node])
            self.assertEqual(document.select(f"ul > {tag}:first-of-type"), same[:1])
            self.assertEqual(document.select(f"ul > {tag}:last-of-type"), same[-1:])
        self.assertEqual(document.select("ul > :only-of-type"), [items[-1]])

    def test_a_long_list_of_siblings_is_read_once_not_once_per_element(self):
        class Counted(list):
            reads = 0

            def __iter__(self):
                Counted.reads += 1
                return super().__iter__()

        rows = "".join(f'<tr class="{"r" if index % 2 else "s"}"><td>{index}</td></tr>' for index in range(300))
        for selector, expected in (("tr:nth-child(2 of .r)", 1), ("tr:nth-of-type(3n+1)", 100), ("tr:last-of-type", 1)):
            with self.subTest(selector):
                document = ts.parse_html(f"<table><tbody>{rows}</tbody></table>")
                body = document.by_tag["tbody"][0]
                body.children, Counted.reads = Counted(body.children), 0
                self.assertEqual(len(document.select(selector)), expected)
                self.assertLessEqual(Counted.reads, 2)

    def test_direction_and_language_follow_the_nearest_ancestor(self):
        self.assertEqual(self.select("h2:dir(rtl)"), ["h2"])
        self.assertEqual(self.select("h2:dir(ltr)"), ["h2"])
        self.assertEqual(self.select("blockquote:dir(rtl)"), ["blockquote"])
        self.assertEqual(self.select("nav a:dir(rtl)"), [])
        self.assertEqual(self.select('a:lang(fr)'), ["a"])
        self.assertEqual(self.select('a:lang(en)'), ["a", "a#second"])

    def test_form_state_pseudo_classes(self):
        self.assertEqual(self.select("input:required"), ["input"])
        self.assertEqual(self.select("input:not([type=checkbox], [type=hidden])"), ["input", "input"])
        self.assertEqual(self.select("a:link"), ["a", "a#second", "a"])

    def test_a_control_can_change_its_state(self):
        # A template script enables a submit button that the markup shows as disabled, and a visitor ticks a box.
        for state in ("disabled", "enabled"):
            with self.subTest(state):
                self.assertEqual(self.select(f"button:{state}"), ["button"])
                self.assertEqual(self.select(f"button:not(:{state})"), ["button"])
                self.assertEqual(self.select(f"h2:{state}"), [], "no control")
                self.assertEqual(self.select(f"h2:not(:{state})"), ["h2", "h2"])
        self.assertEqual(self.select("input:checked"), ["input"] * 3)
        self.assertEqual(self.select("input:not(:checked)"), ["input"] * 3)
        self.assertEqual(self.select("input:read-write"), ["input"] * 3)
        self.assertEqual(self.select("h2:read-only"), ["h2", "h2"])
        self.assertEqual(self.select("h2:is(:read-write, :not(:read-only))"), [])

    def test_the_place_among_siblings_in_a_state_can_be_any(self):
        self.assertEqual(self.select("nav a:nth-child(1 of :hover)"), ["a", "a#second"])
        self.assertEqual(self.select("nav a:nth-child(1 of .first:hover)"), ["a"])
        self.assertEqual(self.select("nav a:nth-child(2 of a)"), ["a#second"])

    def test_state_pseudo_classes_and_unknown_ones_may_match(self):
        for pseudo in (":hover", ":focus-visible", ":focus-within", ":active", ":target", ":something-new"):
            with self.subTest(pseudo):
                self.assertEqual(self.select(f"nav a{pseudo}"), ["a", "a#second"])
                self.assertEqual(self.select(f"nav a:not({pseudo})"), ["a", "a#second"], "it can be out of that state")

    def test_a_state_inside_not_never_excludes_an_element(self):
        self.assertEqual(self.select("h2:not(:hover)"), ["h2", "h2"])
        self.assertEqual(self.select("nav a:not(.first:hover)"), ["a", "a#second"])
        self.assertEqual(self.select("nav a:not(nav:hover > a)"), ["a", "a#second"], "a state of an ancestor counts too")
        self.assertEqual(self.select("nav a:not(:is(:hover, :focus))"), ["a", "a#second"])
        self.assertEqual(self.select("nav a:not(:not(:hover))"), ["a", "a#second"])
        self.assertEqual(self.select("nav:not(:has(a:focus-visible))"), ["nav"])
        self.assertEqual(self.select("nav a:not(:nth-child(1 of :hover))"), ["a", "a#second"])
        self.assertEqual(self.select("nav a:not(.first, :hover)"), ["a#second"], "the part the markup decides still excludes")
        self.assertEqual(self.select("nav a:not(:is(.first, :hover))"), ["a#second"], "also inside :is()")
        self.assertEqual(self.select("nav a:not(:not(.first:hover))"), ["a"], "only the first link can be .first:hover")

    def test_a_focus_state_needs_an_element_that_can_take_the_focus(self):
        page = ts.parse_html(
            '<main><h2>t</h2><article class="card"><p>x</p></article><article class="card"><p><a href="/a">a</a></p></article>'
            '<a>no link</a><p tabindex="-1">s</p><button>b</button><button disabled>c</button><input type="hidden"><input>'
            '<details><summary>d</summary></details><p contenteditable>e</p><div class="preset-tabs-panel">f</div></main>'
        )
        found = [f"{node.tag}{node.text.strip()}" for node in page.select("main :focus-visible")]
        self.assertEqual(found, ["aa", "ps", "buttonb", "buttonc", "input", "summaryd", "pe", "divf"],
                         "a script enables disabled buttons and gives a tab panel its tabindex")
        self.assertEqual([node.text.strip() for node in page.select(".card:focus-within")], ["a"])
        self.assertEqual(len(page.select(".card:not(:focus-within)")), 2, "at rest neither card holds the focus")
        self.assertEqual(len(page.select(".card:is(:hover, :focus-within)")), 2)

    def test_the_pseudo_classes_the_markup_decides_split_the_page_in_two(self):
        everything = len(self.document.elements)
        for name in sorted(ts._DECIDED_PSEUDOS):
            with self.subTest(name):
                chosen = {node.uid for node in self.document.select(f":{name}")}
                rest = {node.uid for node in self.document.select(f":not(:{name})")}
                self.assertFalse(chosen & rest)
                self.assertEqual(len(chosen | rest), everything)
                self.assertLess(len(chosen), everything)

    def test_a_pseudo_element_never_changes_what_matches(self):
        self.assertEqual(self.select("main section > h2::before"), ["h2", "h2"])
        self.assertEqual(self.select("li::marker"), ["li", "li", "li"])
        self.assertEqual(self.select("nav a:hover::after"), ["a", "a#second"])

    def test_style_content_is_not_markup(self):
        self.assertEqual(self.select("style"), ["style"])
        self.assertEqual(len(self.document.select("style a")), 0)

    def test_documents_are_indexed_by_tag_and_in_document_order(self):
        uids = [node.uid for node in self.document.select("h2, li, nav a")]
        self.assertEqual(uids, sorted(uids))
        self.assertEqual(self.document.by_tag["h2"][0].tag, "h2")
        self.assertTrue(self.document.matches(self.document.by_tag["h2"][0], "main h2"))
        self.assertFalse(self.document.matches(self.document.by_tag["h2"][0], "nav h2"))

    def test_the_tree_helpers(self):
        h2 = self.document.by_tag["h2"][0]
        self.assertEqual([node.tag for node in h2.ancestors()], ["section", "main", "body", "html"])
        self.assertEqual(h2.direction, "ltr")
        self.assertEqual(self.document.by_tag["h2"][1].direction, "rtl")
        self.assertTrue(h2.is_element)
        self.assertFalse(self.document.root.is_element)


class RawArgumentTests(unittest.TestCase):
    def test_what_would_swallow_the_rules_after_it_does_not_parse(self):
        for selector in ('h2:lang(/*)', 'h2:lang("a\nb")', "h2:lang(\\)", 'h2:lang("en)', "h2:unknown([)"):
            with self.subTest(selector):
                self.assertIsNone(ts.split_list(selector))

    def test_quotes_and_escapes_in_arguments_still_parse(self):
        for selector in ('h2:lang("en")', "h2:lang('en')", 'h2:unknown("a)b")', "h2:unknown(a\\)b)", 'h2:unknown("/*")'):
            with self.subTest(selector):
                self.assertIsNotNone(ts.split_list(selector))


class StaticAnalysisTests(unittest.TestCase):
    def test_subject_tags(self):
        cases = {
            "main section > h2": {"h2"},
            "[data-section-kind] h2": {"h2"},
            "main :is(h1, h2, h3, h4)": {"h1", "h2", "h3", "h4"},
            "nav a, footer": {"a", "footer"},
            "main :is(button, a[class*='-button'], .btn)": None,
            ".site-layout-header": None,
            "*": None,
            ":root": {"html"},
            "a:link": {"a"},
            "main :is(ul, ol):not(.x)": {"ul", "ol"},
            "input:is(a, input)": {"input"},
            "div:is(a, b)": set(),
            "p::after": {"p"},
        }
        for selector, expected in cases.items():
            with self.subTest(selector):
                tags = ts.subject_tags(selector)
                self.assertEqual(tags, None if expected is None else frozenset(expected))

    def disjoint(self, first, second):
        return ts.provably_disjoint(ts.parse(first)[0].subject, ts.parse(second)[0].subject)

    def test_different_tags_are_disjoint(self):
        self.assertTrue(self.disjoint("h1", "h2"))
        self.assertTrue(self.disjoint("main a", "nav figure"))
        self.assertFalse(self.disjoint("h2", ".x"))
        self.assertFalse(self.disjoint("main h2", "section > h2"))

    def test_conflicting_exact_attribute_values_are_disjoint(self):
        self.assertTrue(self.disjoint('[x="a"]', '[x="b"]'))
        self.assertTrue(self.disjoint('h2[data-section-kind="steps"]', '[data-section-kind="table"]'))
        self.assertTrue(self.disjoint("#a", "#b"))
        self.assertTrue(self.disjoint(":dir(ltr)", ":dir(rtl)"))
        self.assertFalse(self.disjoint('[x="a"]', '[x="a"]'))
        self.assertFalse(self.disjoint('[x="a"]', '[y="b"]'))
        self.assertFalse(self.disjoint('[x="a"]', '[x^="a"]'), "only exact values can contradict")
        self.assertFalse(self.disjoint('[x="A" i]', '[x="a"]'), "a case-insensitive value can equal the other")
        self.assertTrue(self.disjoint('[x="A"]', '[x="B" i]'))

    def test_a_selector_and_its_negation_are_disjoint(self):
        self.assertTrue(self.disjoint("a.btn", "a:not(.btn)"))
        self.assertTrue(self.disjoint("a:not(.btn)", "a.btn.big"))
        self.assertTrue(self.disjoint('a:not([class*="-button"], .btn)', "a.btn"))
        self.assertTrue(self.disjoint(":root", ":not(:root)"))
        self.assertTrue(self.disjoint("[x]", ":not([x])"))
        self.assertTrue(self.disjoint("a", ":not(a)"))
        self.assertFalse(self.disjoint("a.btn", "a:not(.other)"))
        self.assertFalse(self.disjoint("a:not(.btn)", "a.other"))
        self.assertFalse(self.disjoint(".x", ":not(.y)"))
        self.assertFalse(self.disjoint(".x:not(.a b)", ".x"), "a complex :not() is not judged")

    def test_when_in_doubt_nothing_is_disjoint(self):
        self.assertFalse(self.disjoint(".x", ".y"))
        self.assertFalse(self.disjoint("*", "*"))
        self.assertFalse(self.disjoint(":hover", ":focus"))

    def test_different_positions_of_one_kind_are_disjoint(self):
        self.assertTrue(self.disjoint(".x:nth-of-type(1)", ".y:nth-of-type(2)"))
        self.assertTrue(self.disjoint(":nth-child(3)", ":nth-child(4)"))
        self.assertFalse(self.disjoint(":nth-child(3)", ":nth-of-type(4)"), "child and type positions differ in kind")
        self.assertFalse(self.disjoint(":nth-of-type(2n)", ":nth-of-type(2n+1)"), "only fixed positions are compared")
        self.assertFalse(self.disjoint(":nth-of-type(2)", ":nth-of-type(2)"))

    def covers(self, general, specific):
        return ts.covers(general, specific)

    def test_covers_proves_that_one_selector_selects_everything_another_does(self):
        proven = (
            ("main :is(h1, h2, h3, h4)", "main section > h2"),
            ("main h2", "main section > h2"),
            ("section > h2", "main section > h2"),
            ("h2", "main section > h2"),
            (".a", "p.a.b"),
            ("[x]", '[x="1"]'),
            ('[x^="a"]', '[x="abc"]'),
            ('[x*="b"]', '[x="abc"]'),
            ('[x$="c"]', '[x$="bc"]'),
            ("a, b", "b"),
            ("a:not(.btn)", "a:not(.btn, .x)"),
            ("a:not(.btn)", "a.other:not(.btn)"),
            ("main a:not(.btn)", "main section a:not(.btn)"),
            ("*", "p.x"),
            (":is(h1, h2)", "h2.title"),
            ("h2 + p", "section > h2 + p"),
            ("h2 ~ p", "h2 + p"),
            ("main :is(a, button)", "main nav > a.x"),
            ('[class*="card" i]', '[class$="-Card"]'),
            ('[class*="card" i]', '[class="Info-CARD" i]'),
        )
        for general, specific in proven:
            with self.subTest(general=general, specific=specific):
                self.assertTrue(self.covers(general, specific))

    def test_covers_says_false_when_it_is_not_proven(self):
        unproven = (
            ("main section > h2", "main :is(h1, h2, h3, h4)"),
            ("main > h2", "main section > h2"),
            ("section > h2", "section h2"),
            (".a.b", "p.a"),
            ('[x="1"]', "[x]"),
            ('[x="abc"]', '[x^="a"]'),
            ("a:not(.btn)", "a.btn"),
            ("a:not(.btn)", "a"),
            ("a:not(.btn)", "a:not(.other)"),
            ("main h2", "h2"),
            ("main h2", "[data-section-kind] h2"),
            ("h2", ".title"),
            ("h2 + p", "h2 ~ p"),
            ("div > h2", "div h2"),
            (":nth-child(2)", "p"),
            ("a, b", "a, b, c"),
            ("main :is(a b)", "main a"),
            ("h2", ":is(h2, h3)"),
            ('[class*="card"]', '[class$="-card" i]'),     # <div class="Info-Card"> matches only the second
            ('[class^="card"]', '[class="cardx" i]'),
            ('[class="card"]', '[class="card" i]'),
        )
        for general, specific in unproven:
            with self.subTest(general=general, specific=specific):
                self.assertFalse(self.covers(general, specific))

    def test_covers_follows_the_ancestors_of_the_specific_selector(self):
        self.assertTrue(self.covers("main h2", "main > section h2"))
        self.assertTrue(self.covers("main section h2", "main section > h2"))
        self.assertFalse(self.covers("main section > h2", "main section h2"))
        self.assertTrue(self.covers("a b c", "a x b y c"))
        self.assertFalse(self.covers("a > b > c", "a x b y c"))

    def test_an_element_is_described_by_tag_id_classes_and_a_short_text(self):
        document = ts.parse_html(
            '<main><section id="s" class="a b c d"><h2 class="title">Next <em>steps</em></h2>'
            "<p>" + "word " * 30 + "</p><img src=x></section></main>"
        )
        self.assertEqual(ts.describe(document.select("h2")[0]), '<h2 class="title"> "Next steps"')
        self.assertEqual(ts.describe(document.select("section")[0])[:40], '<section id="s" class="a b c"> "Next ste')
        long = ts.describe(document.select("p")[0])
        self.assertTrue(long.endswith('..."'), long)
        self.assertLessEqual(len(long), 60)
        self.assertEqual(ts.describe(document.select("img")[0]), "<img>")
        self.assertEqual(ts.describe(document.select("section")[0], text_limit=4), '<section id="s" class="a b c"> "Next..."')


class MeasureTests(unittest.TestCase):
    def test_measure_reports_tags_overlaps_nests_and_page_counts(self):
        markup = (
            "<html><body><main><section class='a'><h2>t</h2></section><nav><a>x</a></nav></main></body></html>"
        )
        selectors = {"sec": "main section", "head": "h2", "box": ".a", "link": "a", "page": "body", "gone": "footer"}
        measure = ts.Measure(selectors)
        measure.add(ts.parse_html(markup), selectors)
        measure.add(ts.parse_html("<html><body><p>none</p></body></html>"), selectors)
        self.assertEqual(measure.tags["sec"], {"section"})
        self.assertEqual(measure.tags["gone"], set())
        self.assertEqual(measure.sorted_overlaps, [("box", "sec")])
        self.assertIn(("page", "sec"), measure.sorted_nests)
        self.assertIn(("head", "sec"), measure.sorted_nests)
        self.assertIn(("link", "page"), measure.sorted_nests)
        self.assertNotIn(("link", "sec"), measure.sorted_nests)
        self.assertEqual(measure.pages["sec"], 1)
        self.assertEqual(measure.pages["page"], 2)
        self.assertEqual(measure.pages["gone"], 0)


# ---------------------------------------------------------------------------
# The corpus: all 201 templates, and a 201-page site with the layout. Shared with other test files.

_SITE_ROOT = None


def _site_directory():
    """Export the 201-page layout site once per test run and return its folder."""
    global _SITE_ROOT
    if _SITE_ROOT is None:
        root = Path(tempfile.mkdtemp(prefix="uipro-selectors-"))
        atexit.register(shutil.rmtree, root, True)
        keys = [entry["key"] for entry in render_page.library_index()]
        render_site.export_site(BRIEF, root / "site", pages=[{"template": key} for key in keys], layout={})
        _SITE_ROOT = root / "site"
    return _SITE_ROOT


def corpus_markup(*, pages=True, site=True):
    """Yield ``(kind, name, html)`` for every template page and every page of the layout site.

    Pages are rendered with no theme, so the markup is the base markup that every theme sits on.
    """
    if pages:
        for entry in render_page.library_index():
            yield "page", entry["key"], render_page.render_page(BRIEF, entry["key"])
    if site:
        directory = _site_directory()
        for path in sorted(directory.rglob("*.html")):
            yield "site", path.relative_to(directory).as_posix(), path.read_text(encoding="utf-8")


def corpus_documents(**kwargs):
    """Yield ``(kind, name, Document)``. One document is alive at a time: the whole corpus is too big to hold."""
    for kind, name, html in corpus_markup(**kwargs):
        yield kind, name, ts.parse_html(html)


class CorpusTests(unittest.TestCase):
    def test_the_corpus_is_201_pages_and_a_201_page_site_with_its_index(self):
        counts = {"page": 0, "site": 0}
        for kind, name, document in corpus_documents():
            counts[kind] += 1
            self.assertEqual(document.elements[0].tag, "html", name)
            self.assertTrue(document.select("body"), name)
        self.assertEqual(counts, {"page": 201, "site": 202})


if __name__ == "__main__":
    unittest.main()
