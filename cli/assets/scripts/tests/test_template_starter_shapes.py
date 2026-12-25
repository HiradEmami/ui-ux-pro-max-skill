"""Tests for the shapes of a finished page: what stays together, what becomes a block on a phone, and what has a place of its own."""

from html import unescape
from pathlib import Path
import re
import sys
import time
import unittest

SCRIPTS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SCRIPTS))
from template_starter import _headline, render_starter
import template_starter_facts as facts
from template_starter_sections import SECTIONS, Context, mail_parts


def page_of(*sections, kind="report", language="en", title="A plain title", **content):
    return render_starter({"page": kind, "language": language, "title": title, "picture": "none", "sections": list(sections), **content})


def body(html):
    return html.split("</style>")[-1]


def words(html):
    return " ".join(unescape(re.sub(r"<svg.*?</svg>|<[^>]+>", "", html, flags=re.DOTALL)).split())


def context(language="en"):
    return Context(language, language == "fa", language == "fa", ".", "x")


class CompareTests(unittest.TestCase):
    """A comparison that is too wide for a phone becomes one block for each row."""

    LONG = {"type": "compare", "columns": ["Gasheizung", "Wärmepumpe", "Pelletheizung"], "pick": "Wärmepumpe",
            "rows": [["Kosten in 15 Jahren", "45.500 €", "34.250 €", "37.750 €"], ["Platzbedarf", "gering", "mittel, draußen", "hoch, Lagerraum"], ["Leise", "ja", "nein", "ja"]]}

    def width(self, section, **content):
        """The width in rem below which the rows are blocks."""
        found = re.search(r"@media screen and \(max-width:([\d.]+)rem\)\{\s*\.versus", page_of(section, kind="compare", **content).html)
        return float(found[1])

    def test_three_long_options_are_blocks_on_a_phone(self):
        for language in ("de", "ar"):
            with self.subTest(language=language):
                self.assertGreater(self.width(self.LONG, language=language) * 16, 390)

    def test_two_short_options_stay_a_table(self):
        self.assertLess(self.width({"type": "compare", "columns": ["Bus", "Car"], "rows": [["Cost", "$60", "$180"], ["Dry", "yes", "yes"]]}) * 16, 320)

    def test_a_block_needs_no_more_than_a_small_tablet(self):
        wide = {"type": "compare", "columns": [f"The option number {place} with a long name" for place in range(5)], "rows": [["What it is", *["a long text about this option, in many words"] * 5]]}
        self.assertLessEqual(self.width(wide), 40)

    def test_every_value_names_its_option_and_the_suggested_one_is_marked(self):
        html = body(page_of(self.LONG, kind="compare", language="de").html)
        self.assertIn('data-pick="Vorschlag: Wärmepumpe"', html)
        for row in re.findall(r'<tr role="row".*?</tr>', html)[1:]:
            self.assertEqual(re.findall(r'data-label="([^"]*)"', row), self.LONG["columns"])
            self.assertEqual(len(re.findall(r'data-label="Wärmepumpe" class=pick', row)), 1)

    def test_a_screen_reader_still_hears_a_table(self):
        # display:block takes the meaning from a table, and the roles give it back.
        html = body(page_of(self.LONG, kind="compare", language="de").html)
        for role, count in (("table", 1), ("rowgroup", 2), ("row", 4), ("columnheader", 4), ("rowheader", 3), ("cell", 9)):
            self.assertEqual(html.count(f'role="{role}"'), count, role)

    def test_markup_in_the_name_of_an_option_stays_out_of_the_attribute(self):
        html = body(page_of({"type": "compare", "columns": ['The **"big"** one', "B"], "rows": [["Cost", "1", "2"]], "pick": "B"}, kind="compare").html)
        self.assertIn('data-label="The &quot;big&quot; one"', html)

    def test_paper_keeps_the_table(self):
        self.assertNotRegex(page_of(self.LONG, kind="compare").html, r"@media[^{]*(?<!screen and )\(max-width:[\d.]+rem\)\{\s*\.versus,")


class MailTests(unittest.TestCase):
    """A mail address breaks only where a reader expects it."""

    def test_no_part_of_an_address_is_a_crumb(self):
        for address, parts in (("bill@harrisplumbing.example", ["bill@", "harrisplumbing", ".example"]), ("post@firma.co.uk", ["post@", "firma.co.uk"]), ("a.b@c.de", ["a.b@c.de"]),
                               ("dana.smith@riverside.example", ["dana", ".smith@", "riverside", ".example"]), ("jo@mail.example", ["jo@mail", ".example"])):
            with self.subTest(address):
                self.assertEqual(mail_parts(address), parts)
                self.assertEqual("".join(mail_parts(address)), address)

    def test_an_address_is_one_box_with_the_signs_around_it(self):
        html = context().text("Write to us (bill@harrisplumbing.example). Or call.")
        self.assertRegex(html, r'us <span class="mail" style="--w:[\d.]+">\(bill@<wbr>harrisplumbing<wbr>\.example\)\.</span> Or')

    def test_a_hyphen_is_no_place_to_break(self):
        self.assertIn('post@<wbr><span class="keep">noor-bakes</span><wbr>.example', context().text("post@noor-bakes.example"))

    def test_an_address_keeps_its_direction_in_persian(self):
        self.assertRegex(context("fa").text("به dana@riverside.example بنویسید"), r'<span class="mail"[^>]*><bdi dir="ltr">dana@<wbr>riverside<wbr>\.example</bdi></span>')

    def test_the_address_that_is_printed_behind_a_link_can_break_too(self):
        html = body(page_of({"type": "contact", "button": {"label": "Write to us", "link": "bill@harrisplumbing.example"}}).html)
        self.assertIn("bill@\u200bharrisplumbing\u200b.example", html)
        self.assertIn('href="mailto:bill@harrisplumbing.example"', html)

    def test_the_rules_for_it_are_only_on_a_page_with_an_address(self):
        for text, there in (("Write to bill@harrisplumbing.example.", True), ("Come by.", False)):
            with self.subTest(text):
                self.assertEqual(".mail{" in page_of({"type": "text", "text": text}).html, there)

    def test_strange_rows_of_signs_take_no_time(self):
        for text in ("a@" + "a." * 9000, "a@a" * 6000, "a." * 9000, "+1(" * 6000, "1 " * 9000, "« " * 9000):
            for language in ("en", "fa"):
                with self.subTest(text=text[:6], language=language):
                    start = time.perf_counter()
                    context(language).text(text)
                    self.assertLess(time.perf_counter() - start, 2)


class NumberTests(unittest.TestCase):
    """A telephone number never takes two lines."""

    def test_a_number_in_a_line_of_text_is_one_box(self):
        for number in ("01632 960 221", "(555) 123-4567", "+44 (0)20 7946 0123", "0113-496-0210", "030/123 45 67", "+49 151 2345 6789"):
            with self.subTest(number):
                self.assertEqual(context().text(f"Ring {number}, please."), f'Ring <span class="one">{number}</span>, please.')

    def test_other_numbers_are_left_alone(self):
        for text in ("In 2026 we grew 620 kg.", "6037 9912 3456 7890 12", "05.03.2026", "INV-2026-0012", "12 Orchard Close, 5 rooms", "https://x.example/a-2020-12-24-b"):
            with self.subTest(text):
                self.assertNotIn('class="one"', context().text(text))

    def test_a_number_in_persian_keeps_its_direction_and_its_line(self):
        self.assertIn('<span class="one"><bdi dir="ltr">۰۹۱۲ ۳۴۵ ۶۷۸۹</bdi></span>', context("fa").text("به ۰۹۱۲ ۳۴۵ ۶۷۸۹ زنگ بزنید"))

    def test_it_holds_everywhere_on_a_page(self):
        number = "01632 960 221"
        html = body(page_of({"type": "text", "title": f"Call {number}", "text": f"Call {number}."}, {"type": "facts", "items": [["Phone", number]]},
                            {"type": "table", "columns": ["Name", "Phone"], "rows": [["Ann", number]]}, {"type": "questions", "items": [[f"Is {number} free?", f"Yes, {number}."]]},
                            {"type": "steps", "items": [{"title": f"Call {number}"}]}, text=f"Call {number}.").html)
        loose = re.sub(r'<span class="one">[^<]*</span>|<a\b[^>]*>|data-\w+="[^"]*"|aria-label="[^"]*"|</?title>[^<]*', "", html)
        self.assertNotIn(number, loose)

    def test_a_heading_and_a_name_with_a_number_stay_one_box(self):
        # On a menu a heading stands between two lines, and there every piece of its own would be pushed away from the others.
        html = body(page_of({"type": "facts", "title": "Book on 01632 960 221 today", "items": [["Tea", "with milk"]]}, kind="menu", site={"name": "Taxi 01632 960 555 Ltd"}).html)
        self.assertRegex(html, r'<h2[^>]*><span>Book on <span class="one">01632 960 221</span> today</span></h2>')
        self.assertRegex(html, r'<a class="logo" href="#top"><span>Taxi <span class="one">01632 960 555</span> Ltd</span></a>')


class FrenchSignTests(unittest.TestCase):
    """No line begins with a colon."""

    def test_a_sign_stays_with_the_word_before_it(self):
        for text in ("Facture 2026-31 : toit", "Prêt ? Oui !", "Ouvert ; fermé", "Le « Wi-Fi » : gratuit", "Tel 01 23 45 67 89 : ok", "**2026-31** : toit", "Prêt ?"):
            with self.subTest(text):
                self.assertNotRegex(re.sub(r"<[^>]+>", "", context("fr").text(text)), " [:;?!»]|« ")

    def test_the_title_has_no_box_before_the_colon(self):
        # A browser may end a line behind an inline-block even before a blank that joins.
        html = _headline(context("fr").text("Facture 2026-31 : réparation du toit"))
        self.assertEqual(html, 'Facture <span class="one">2026-31</span>\u00a0: réparation du toit')
        self.assertIn('<span class="keep">Wi-Fi</span> gratuit', _headline(context("fr").text("Wi-Fi gratuit")))

    def test_a_time_or_a_smile_is_no_french_sign(self):
        self.assertEqual(context().text("at 5 :30"), "at 5 :30")


class PhotoFrameTests(unittest.TestCase):
    """A photo that is still to come has a frame that says so."""

    NOTES = "name: The Patel family\n# Our cat Milo is missing\nHe is shy.\n\n- Last seen: Sunday, 6 pm\n"

    def notice(self, notes, language="en"):
        return facts.render_starter(facts.content_of(facts.read_facts(notes), "notice", language)[0], ".").html

    def test_a_lost_cat_has_a_frame_and_no_brackets(self):
        for language, word in (("en", "Photo"), ("de", "Foto"), ("fa", "عکس")):
            with self.subTest(language=language):
                html = body(page_of(kind="notice", language=language, picture="[photo]").html)
                frame = re.search(r'<span class="art frame"><svg.*?</svg><span>(.*?)</span></span>', html)
                self.assertEqual(frame[1], word)
                self.assertNotIn("[photo]", html)
        html = body(self.notice(self.NOTES))
        self.assertIn('class="art frame"', html)
        self.assertNotIn("[photo]", words(html))

    def test_the_words_in_the_brackets_are_kept_when_they_say_more(self):
        self.assertIn("<span>Photo of Milo on the wall</span>", body(page_of(kind="notice", picture="[photo of Milo on the wall]").html))

    def test_it_is_the_same_frame_everywhere(self):
        html = body(page_of({"type": "gallery", "items": [{"picture": "[photo]", "title": "One"}, {"picture": "[photo]", "title": "Two"}]},
                            {"type": "people", "items": [{"name": "Mia Kern", "picture": "[photo]"}]}, {"type": "text", "text": "Words.", "picture": "[photo]"}, kind="project", picture="[photo]").html)
        self.assertEqual(html.count('class="art frame"'), 5)

    def test_on_paper_there_is_room_for_a_real_photo(self):
        self.assertRegex(page_of(kind="notice", picture="[photo]").html, r"@media print\{\.frame\{background:none!important\}[^}]*\.frame\{width:9\dmm;height:6\dmm")

    def test_a_page_without_one_carries_no_rules_for_it(self):
        self.assertNotIn(".frame{", page_of(kind="notice").html)


class MenuTests(unittest.TestCase):
    """On a set menu the dish is the main word."""

    def test_a_dish_without_a_price_leads(self):
        notes = "name: Casa Lola\n# Menú del día\n\n## Segundos\n- Pollo al ajillo: con arroz\n- Merluza: con patatas\n"
        html = facts.render_starter(facts.content_of(facts.read_facts(notes), "menu", "es")[0], ".").html
        self.assertRegex(body(html), r'class="menu[^"]* free"><li><h3>Pollo al ajillo</h3><b></b><p>Con arroz</p>')
        self.assertIn(".carte .free li::before{display:none}", html)       # no dotted line to a price that is not there
        self.assertNotIn(' free"', facts.render_starter(facts.content_of(facts.read_facts(notes.replace("con arroz", "8 €")), "menu", "es")[0], ".").html)

    def test_dishes_in_a_list_of_facts_lead_too(self):
        html = page_of({"type": "facts", "items": [["Pollo al ajillo", "con arroz"]]}, kind="menu").html
        dish, words_below = re.search(r"html \.carte \.facts dt\{([^}]*)\}html \.carte \.facts dd\{([^}]*)\}", html).groups()
        self.assertIn("color:var(--ink)", dish)
        self.assertIn("1.2rem", dish)
        self.assertIn("color:var(--soft)", words_below)
        self.assertIn("font-weight:400", words_below)

    def test_a_restaurant_called_house_shows_a_meal(self):
        for name in ("Casa Lola", "The Boat House", "Shop Corner"):
            self.assertEqual(facts.content_of(facts.read_facts(f"name: {name}\n# Lunch today\n- Soup: $4\n- Rice: $6\n"), "menu", "en")[0]["picture"], "meal", name)


class StepWarningTests(unittest.TestCase):
    """A warning can belong to one step."""

    STEPS = [{"title": "Shake it"}, {"title": "Breathe out", "text": "Slowly.", "warn": "Do not breathe out into the inhaler."}, {"title": "Press"}]

    def test_it_stands_in_its_step(self):
        for kind, section in (("recipe", {"type": "steps"}), ("explainer", {"type": "steps"}), ("explainer", {"type": "diagram", "shape": "line"}), ("explainer", {"type": "diagram", "shape": "cycle"})):
            with self.subTest(kind=kind, **section):
                page = page_of({**section, "items": self.STEPS}, kind=kind)
                self.assertEqual(page.notes, ())
                steps = [step for step in re.findall(r"<li\b.*?</li>", body(page.html), re.DOTALL) if "arrows" not in step and "again" not in step]
                self.assertEqual([step.count('class="caution"') for step in steps], [0, 1, 0])
                self.assertIn("<svg", steps[1].split('class="caution"')[1])
                self.assertTrue(words(steps[1]).endswith("Slowly.Warning: Do not breathe out into the inhaler."), words(steps[1]))
                self.assertIn(".caution{", page.html)

    def test_other_names_and_other_languages(self):
        for key in ("warning", "caution"):
            html = body(page_of({"type": "steps", "items": [{"title": "برنج را بشویید", key: "در را برندارید."}]}, kind="recipe", language="fa").html)
            self.assertRegex(html, r'class="caution">.*?<p>در را برندارید\.</p>')

    def test_what_is_no_text_is_not_drawn(self):
        for value, noted in ((True, True), (False, True), ("", False), (None, False)):
            with self.subTest(value=value):
                page = page_of({"type": "steps", "items": [{"title": "Press", "warn": value}]}, kind="recipe")
                self.assertNotIn('class="caution"', body(page.html))
                self.assertEqual(any('"warn"' in note for note in page.notes), noted)

    def test_a_warning_is_escaped(self):
        self.assertNotIn("<script>alert", page_of({"type": "steps", "items": [{"title": "Press", "warn": "<script>alert(1)</script>"}]}, kind="recipe").html)

    def test_five_steps_with_a_warning_do_not_stand_in_a_row(self):
        items = [{"title": name} for name in ("Shake", "Breathe", "Press", "Hold", "Rinse")]
        for warn, row in ((None, True), ("Wait 1 minute before the next puff.", False)):
            with self.subTest(warn=warn):
                html = body(page_of({"type": "diagram", "shape": "line", "items": [*items[:4], {**items[4], **({"warn": warn} if warn else {})}]}, kind="explainer").html)
                self.assertEqual('class="flow line"' in html, row)

    def test_a_full_circle_with_a_warning_is_a_column(self):
        # In a circle of five the boxes would lie on each other, and one could hide the warning of the next.
        items = [{"title": name} for name in ("Fill", "Press", "Release", "Rest", "Check")]
        for count, warn, circle in ((5, "", True), (4, "Never run it dry.", True), (5, "Never run it dry.", False)):
            with self.subTest(count=count, warn=warn):
                html = body(page_of({"type": "diagram", "shape": "cycle", "items": [{**items[0], "warning": warn}, *items[1:count]]}, kind="explainer").html)
                self.assertEqual('class="flow cycle"' in html, circle)
                self.assertIn('class="again"', html)

    def test_the_help_names_the_key(self):
        self.assertIn('"warn"', SECTIONS["steps"])


class FaceTests(unittest.TestCase):
    """The drawing of three strangers is no face."""

    def test_a_cv_shows_the_initials(self):
        for picture in ("people", "People"):
            with self.subTest(picture):
                html = body(page_of(kind="person", title="Grace Mwangi", picture=picture, site={"name": "Grace Mwangi"}).html)
                self.assertRegex(html, r'class="face[^"]*"[^>]*>GM<')

    def test_a_photo_that_is_asked_for_is_a_frame(self):
        self.assertIn('class="art frame"', body(page_of(kind="person", title="Grace Mwangi", picture="[photo]").html))


if __name__ == "__main__":
    unittest.main()
