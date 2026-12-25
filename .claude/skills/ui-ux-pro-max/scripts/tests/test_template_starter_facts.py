"""Tests for the short way to a page: notes in simple Markdown go in once, and a finished page comes out."""

from contextlib import redirect_stderr, redirect_stdout
from html import unescape
import io
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SCRIPTS))
from template_starter import KINDS, render_starter
from template_starter_art import ART
from template_starter_examples import EXAMPLES
import template_starter_facts as facts
from template_starter_figures import as_read_there
from template_starter_sections import way_to_reach
from template_starter_times import is_time
from template_starter_words import match_brief


def content(notes, kind, language="en"):
    return facts.content_of(facts.read_facts(notes), kind, language)[0]


def sections(notes, kind="report", language="en"):
    return content(notes, kind, language)["sections"]


def rendered(notes, kind, language="en"):
    return facts.render_starter(content(notes, kind, language), ".")


def words(html):
    """The words a reader sees."""
    html = re.sub(r"<(style|title|desc|svg)\b.*?</\1>", " ", html, flags=re.DOTALL)
    return re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", html))).replace("\u00a0", " ")


class CommandTests(unittest.TestCase):
    """The command as an agent runs it: one call, the notes on its standard input."""

    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name).resolve()

    def run_command(self, notes, *arguments):
        said, wrong, code = io.StringIO(), io.StringIO(), 0
        before = os.getcwd()
        os.chdir(self.folder)
        try:
            with patch.object(sys, "stdin", io.TextIOWrapper(io.BytesIO(notes.encode("utf-8")))), redirect_stdout(said), redirect_stderr(wrong):
                facts.main(["--facts", *(arguments or ("-",))], str(SCRIPTS / "render_page.py"))
        except SystemExit as stop:
            code = stop.code
        finally:
            os.chdir(before)
        return code, said.getvalue(), wrong.getvalue()

    def start_command(self, notes, *arguments, python=()):
        """The same in a Python of its own, with the settings of a computer on which nobody changed any."""
        clean = {name: value for name, value in os.environ.items() if name not in ("PYTHONIOENCODING", "PYTHONUTF8")}
        done = subprocess.run([sys.executable, "-B", *python, str(SCRIPTS / "render_page.py"), "--facts", "-", *arguments], input=notes.encode("utf-8"), cwd=self.folder, env=clean, capture_output=True, timeout=60)
        return done.returncode, done.stdout.decode("utf-8").replace("\r\n", "\n"), done.stderr.decode("utf-8", "replace")

    def test_one_run_writes_the_page_and_its_notes(self):
        code, said, wrong = self.run_command("# Sales up 8%\n\n## Week\n- Mon: $480\n- Tue: $520\n- Sat: $910\n", "-", "--layout", "report")
        self.assertEqual((code, wrong), (0, ""))
        self.assertTrue(said.startswith("Page: report.html is finished."), said)
        self.assertIn("Total $1,910", said)
        self.assertNotIn("Fix:", said)
        self.assertEqual(sorted(path.name for path in self.folder.iterdir()), ["report.facts.md", "report.html"])
        self.assertIn("kind: report\nlanguage: en\n# Sales up 8%", (self.folder / "report.facts.md").read_text(encoding="utf-8"))

    def test_every_language_can_be_printed_without_a_setting(self):
        """The console of Windows has a small character set, and the first agents ran the command again because of it."""
        code, said, wrong = self.start_command("# دستور آش رشته\n\n- [نام شما]\n- [स्कूल का नाम]\n- [日期] ₹5,000\n", "--layout", "notice")
        self.assertEqual((code, wrong), (0, ""))
        for missing in ("[نام شما]", "[स्कूल का नाम]", "[日期]"):
            self.assertIn(missing, said)

    def test_the_notes_can_be_changed_and_run_again(self):
        self.run_command("# Fair\n\n- 9:00: Doors open\n- 17:00: End\n", "-", "--layout", "invitation")
        notes = self.folder / "invitation.facts.md"
        notes.write_text(notes.read_text(encoding="utf-8").replace("9:00", "10:30"), encoding="utf-8")
        code, said, _ = self.run_command("", notes.name)
        self.assertEqual(code, 0)
        self.assertTrue(said.startswith("Page: invitation.html is finished."), said)
        self.assertIn("10:30", (self.folder / "invitation.html").read_text(encoding="utf-8"))

    def test_notes_that_somebody_changed_are_never_replaced(self):
        """A finding of the review of pull request 6: the page was protected, and the notes beside it were not."""
        page, notes = self.folder / "week.html", self.folder / "week.facts.md"
        again = lambda words, *more: self.run_command(f"# Sales up 8%\n\n{words}\n", "-", "--layout", "report", "--output", "week.html", *more)
        notes.write_text("my own notes\n", encoding="utf-8")
        code, said, wrong = again("One.")
        self.assertEqual((code, said, page.exists(), notes.read_text(encoding="utf-8")), (2, "", False, "my own notes\n"))
        self.assertIn("--facts week.facts.md", wrong)
        self.assertEqual(again("One.", "--force")[0], 0)
        self.assertEqual(again("Two.")[0], 0, "the command may correct what it wrote itself")
        notes.write_text(notes.read_text(encoding="utf-8") + "\nBy hand.\n", encoding="utf-8")
        self.assertEqual(again("Three.")[0], 2)
        self.assertEqual(self.run_command("", notes.name)[0], 0)
        self.assertEqual(again("Three.")[0], 2, "the page shows them, and they are still somebody's own")
        self.assertIn("By hand.", notes.read_text(encoding="utf-8"))

    def test_notes_of_the_command_stay_its_own(self):
        page, notes = self.folder / "week.html", self.folder / "week.facts.md"
        again = lambda words, *more: self.run_command(f"# Sales up 8%\n\n{words}\n", "-", "--layout", "report", "--output", "week.html", *more)
        self.assertEqual(again("One.")[0], 0)
        self.assertEqual(self.run_command("", notes.name, "--brand-color", "#aa3300")[0], 0)
        self.assertEqual(again("Two.")[0], 0, "a page made again from them does not make them somebody's own")
        shown, said = page.read_bytes(), notes.read_bytes()

        def locked(path, text, save=facts._save):
            if Path(path).suffix == ".html":
                raise PermissionError(13, "Permission denied", str(path))
            save(path, text)
        with patch.object(facts, "_save", locked):
            self.assertEqual(again("Three.")[0], 2)
            self.assertEqual(self.run_command("# New\n\nWords.\n", "-", "--layout", "report", "--output", "other.html")[0], 2)
        self.assertEqual((page.read_bytes(), notes.read_bytes(), (self.folder / "other.facts.md").exists()), (shown, said, False), "a refused run leaves everything as it was")
        self.assertEqual(again("Three.")[0], 0)

    def test_changed_notes_get_a_page_beside_them_when_no_name_is_given(self):
        first = "# Sales up 8%\n\nOne.\nTwo.\n"
        self.run_command(first, "-", "--layout", "report")
        notes = self.folder / "report.facts.md"
        notes.write_text(notes.read_text(encoding="utf-8").replace("Two.", "Two, by hand."), encoding="utf-8")
        self.assertIn("Page: report-2.html ", self.run_command(first, "-", "--layout", "report")[1])
        self.assertIn("by hand", notes.read_text(encoding="utf-8"))

    def test_the_same_notes_twice_make_one_page_and_others_a_second(self):
        for title, expected in (("One", "notice.html"), ("One", "notice.html"), ("Two", "notice-2.html")):
            self.assertIn(f"Page: {expected} ", self.run_command(f"# {title}\n\nWords.\n", "-", "--layout", "notice")[1])

    def test_a_page_changed_by_hand_is_kept(self):
        self.run_command("# One\n\nWords.\n", "-", "--layout", "notice", "--output", "a.html")
        page = self.folder / "a.html"
        page.write_text(page.read_text(encoding="utf-8").replace("Words.", "My words."), encoding="utf-8")
        code, _, wrong = self.run_command("# Two\n\nOthers.\n", "-", "--layout", "notice", "--output", "a.html")
        self.assertEqual(code, 2)
        self.assertIn("--force", wrong)
        self.assertIn("My words.", page.read_text(encoding="utf-8"))

    def test_a_wrong_kind_and_empty_notes_say_what_to_do(self):
        self.assertIn("Choose one of business", self.run_command("# A\n\nB\n", "-", "--layout", "flyer")[2])
        self.assertIn("There are no notes", self.run_command("\n", "-", "--layout", "notice")[2])

    def test_an_address_for_examples_is_a_remark_and_nothing_to_fix(self):
        said = self.run_command("name: Mira\n# Accountant\n\n## Contact\n- Email: mira@example.com\n", "-", "--layout", "person")[1]
        self.assertIn("Note: an address on the page ends in example.com", said)
        self.assertNotIn("Fix", said)

    def test_the_command_does_not_load_the_template_library(self):
        """Loading it takes a second, which is most of the time of a run."""
        loaded = self.start_command("# A\n\nB\n", "--layout", "notice", python=("-X", "importtime"))[2]
        self.assertIn("template_starter_facts", loaded)
        for heavy in ("template_gallery", "template_describe", "design_system", "site_layout"):
            self.assertNotIn(heavy, loaded)


class EveryKindTests(unittest.TestCase):
    NOTES = "name: Nadia Okafor\ndate: 4 May 2027\n# The point of this page\nA sentence.\n\n## First part\n- One: something\n- Two: another thing\n\n## Second part\nWords here.\n\n! Take care\n"

    def test_every_kind_takes_the_same_notes_and_shows_only_them(self):
        """No word of an example may stay on a page: a page about a driver once showed the figures of a bakery."""
        known = set(re.findall(r"[^\W\d_]{4,}", self.NOTES))
        for kind in KINDS:
            with self.subTest(kind):
                page = render_starter(content(self.NOTES, kind), Path("."))
                self.assertEqual((page.notes, page.blanks), ((), ()))
                seen = words(re.search(r"<body.*</body>", page.html, re.DOTALL)[0])
                for fact in ("Nadia Okafor", "The point of this page", "A sentence.", "Something", "Another thing", "Words here.", "Take care"):
                    self.assertIn(fact.casefold(), seen.casefold())
                strange = {word for word in re.findall(r"[^\W\d_]{4,}", seen) if word.casefold() not in {name.casefold() for name in known}}
                self.assertLessEqual(strange, {"Skip", "content", "page", "Print", "Contents", "Warning"}, kind)

    def test_no_word_of_an_example_is_left_in_the_code_of_the_page(self):
        names = {part["site"]["name"] for pages in EXAMPLES.values() for part in pages.values() if isinstance(part.get("site"), dict) and part["site"].get("name")}
        self.assertTrue(names)
        for kind in KINDS:
            html = render_starter(content(self.NOTES, kind), Path(".")).html
            self.assertEqual([name for name in names if name in html], [], kind)

    def test_a_heading_without_facts_disappears_and_is_reported(self):
        made, maker = facts.content_of(facts.read_facts("# T\n\n## Empty\n\n## Full\n- a: b\n"), "report", "en")
        self.assertEqual([part.get("title") for part in made["sections"]], ["Full"])
        self.assertIn('"Empty"', maker.remarks[0])

    def test_a_picture_is_drawn_where_it_belongs(self):
        self.assertEqual(content("picture: cat\n# The cat show is moved\n\nWords.", "notice")["picture"], "cat")
        self.assertEqual(content("cat\n# The cat show is moved\n\nWords.", "notice")["picture"], "cat")
        self.assertEqual(content("picture: cat\n# Costs of the cat\n\nWords.", "report")["picture"], "none")


class ReadingTests(unittest.TestCase):
    def test_settings_stand_above_the_title_only(self):
        read = facts.read_facts("name: Ada\ndate: Monday\n# Title\ndate: this is a fact\n")
        self.assertEqual((read.settings["name"], read.settings["date"], read.title), ("Ada", "Monday", "Title"))
        self.assertNotIn("Ada", str(read.top.blocks))

    def test_the_first_line_is_the_title_when_no_line_is_marked(self):
        self.assertEqual(facts.read_facts("Lost cat\n\nPlease call.\n").title, "Lost cat")

    def test_a_warning_after_a_list_is_no_part_of_the_list(self):
        made = sections("# T\n\n## Water\n- Start: 9:00\n- End: 12:00\n! Fill a bucket tonight\n", "notice")
        self.assertEqual([part["type"] for part in made], ["facts", "note"])
        self.assertEqual(made[1]["text"], "Fill a bucket tonight")

    def test_a_warning_above_a_list_leaves_the_heading_to_the_list(self):
        made = sections("# T\n\n## Payment\n! Cash only\n- Account: 123\n- Bank: Alpha\n", "business")
        self.assertEqual([(part["type"], part.get("title")) for part in made], [("facts", "Payment"), ("note", None)])

    def test_a_quote_names_who_said_it(self):
        made = sections("# T\n\n> Never without oil! - Grandma\n", "recipe")
        self.assertEqual((made[0]["type"], made[0]["name"]), ("quote", "Grandma"))

    def test_names_and_the_rest_of_a_line(self):
        for line, expected in (("Phone: 0123", ("Phone", "0123")), ("**Bread** fresh", ("Bread", "fresh")), ("9:00: Doors open", ("9:00", "Doors open")), ("9:00 Doors open", ("9:00", "Doors open")),
                               ("Is it far? No", ("Is it far?", "No")), ("Heels - £9.50", ("Heels", "£9.50")), ("Only words", ("", "Only words")), ("2.15 میلیون", ("", "2.15 میلیون"))):
            with self.subTest(line):
                self.assertEqual(facts.split_name(line), expected)

    def test_times_in_many_languages(self):
        for name in ("Mon", "Monday", "9:00", "9 am", "2019", "March 2023", "شنبه", "Isnin", "Sabtu, 3 April", "Day 1", "lunes", "सोमवार"):
            self.assertTrue(is_time(name), name)
        for name in ("Sun hat", "Do it", "Rent", "Venus", "3 eggs", "Kitchen"):
            self.assertFalse(is_time(name), name)


class PageTests(unittest.TestCase):
    """What the blind comparison of finished pages found."""

    def test_english_lines_on_a_page_in_another_language_are_named(self):
        notes = facts.read_facts("# صندوق خانوادگی ما ساده کار می‌کند\n۱۲ نفر هر ماه پول می‌گذارند.\n\n## قوانین\n- Monthly deposit: 3 million toman each\n- Draw: the 10th of each month, one winner takes the whole pot\n- Interest and fees: none at all\n- Start: Bahman 1405\n")
        self.assertEqual(facts._language(notes), "fa")
        self.assertEqual(len(facts._in_english(notes, "fa")), 3)
        for text, language in (("# کلاس زبان انگلیسی\n- how are you today, my friend\n- where is the station please\n- what is your name\n", "fa"), ("# آموزش React\n- Node.js\n- React Native\n- نصب با npm install react\n", "fa"),
                               ("# My shop\n- Fresh bread every day\n", "en"), ("# Kedai saya\n- Roti segar\n- Kopi\n- Teh tarik\n", "ms")):
            self.assertEqual(facts._in_english(facts.read_facts(text), language), [], text)

    def test_a_funeral_shows_no_smiling_people(self):
        for asked, shown in (("people", "candle"), ("sea", "sea")):
            made = content(f"picture: {asked}\n# Walter Brandvold, 1944 to 2026\nThe service is on Tuesday.\n", "memorial")
            self.assertEqual(made["picture"], shown)

    def test_a_gap_at_the_top_stands_only_where_the_page_needs_it(self):
        for kind, name, date in (("links", False, False), ("quiz", False, False), ("business", True, False), ("invoice", True, True), ("notice", True, True)):
            site = content("name: [your name]\ndate: [date]\n# Something to read\nA sentence.\n- One: two\n", kind).get("site", {})
            self.assertEqual(("name" in site, "date" in site), (name, date), kind)

    def test_one_kind_of_digits(self):
        made = content("# رب انار، ۷۰۰ گرم\nارسال با A4 و 3 روز کاری.\n\n## قیمت‌ها\n- شیشه ۷۰۰ گرمی: 320 هزار تومان\n- شیشه بزرگ: 620 هزار تومان\n- سایت: https://a.org/12\n", "product", "fa")
        text = str(made)
        self.assertIn("۳۲۰ هزار تومان", text)
        self.assertIn("A4 و ۳ روز", text)
        self.assertIn("https://a.org/12", text)
        self.assertIn("320", str(content("# رب انار\n- شیشه: 320 هزار تومان\n", "product", "fa")))

    def test_a_name_that_stands_in_the_title_is_not_said_twice(self):
        page = rendered("name: Kak Yah\n# Menu Kak Yah\n\n## Food\n- Rice: RM5\n- Egg: RM1\n", "menu")
        self.assertNotIn('class="logo"', page.html)

    def test_no_line_breaks_inside_an_amount(self):
        html = rendered("# Porto : 1 228 € au total\nSoit 307 € chacun, ou Rp 50.000, et 5 000 personnes.\n", "report", "fr").html
        for part in ("1\u00a0228\u00a0€", "307\u00a0€", "Rp\u00a050.000", "5 000 personnes"):
            self.assertIn(part, html)


class ShapeTests(unittest.TestCase):
    """What a list becomes."""

    def kinds(self, lines, kind="report", heading="Part"):
        return [part["type"] for part in sections(f"# T\n\n## {heading}\n" + "\n".join(lines), kind)]

    def test_lists(self):
        for kind, lines, expected in (
            ("report", ["- Mon: $480", "- Tue: $520", "- Wed: $610"], ["chart"]),
            ("report", ["- Visitors: 212", "- Income: $480"], ["numbers"]),
            ("business", ["- Heels: £9.50", "- Soles: £38", "- Keys: from £5.50"], ["prices"]),
            ("business", ["- Heels: £9.50", "- Soles: £38", "- Keys: £5.50", "- Zips: £12", "- Bags: £15"], ["menu"]),
            ("business", ["- Sweet", "- Sour"], ["tags"]),
            ("menu", ["- Flat white £3.20", "- Tea £2.10"], ["menu"]),
            ("invitation", ["- 9:00: Doors open", "- 10:30: Speeches"], ["timeline"]),
            ("business", ["- Mon to Fri: 9 to 5", "- Sat: 9 to 1"], ["facts"]),
            ("plan", ["- [ ] Book the hall", "- [x] Send the letters"], ["checklist"]),
            ("recipe", ["1. Fry the onions", "2. Add water", "3. Wait"], ["steps"]),
            ("explainer", ["- Is it loud? No", "- Is it dear? A bit"], ["questions"]),
            ("explainer", ["- one thing", "- another thing"], ["points"]),
            ("business", ["- Phone: 0123 456 789", "- Email: a@b.org"], ["contact"]),
            ("links", ["- [Shop](https://a.org)", "- [Blog](https://b.org)"], ["links"]),
        ):
            with self.subTest(lines[0]):
                self.assertEqual(self.kinds(lines, kind), expected)

    def test_a_web_address_needs_no_https_to_be_a_link(self):
        made = sections("# T\n\n## Links\n- Maths: khanacademy.org, 20 minutes, twice a week\n- Reading: gutenberg.org has free old books.\n- NZ history: natlib.govt.nz\n", "links")
        self.assertEqual([part["type"] for part in made], ["links"])
        self.assertEqual([(item["title"], item["link"], item["text"]) for item in made[0]["items"]],
                         [("Maths", "khanacademy.org", "khanacademy.org · 20 minutes, twice a week"), ("Reading", "gutenberg.org", "gutenberg.org · has free old books."), ("NZ history", "natlib.govt.nz", "natlib.govt.nz")])
        for text in ("Bring e.g. a pen", "report.pdf", "write to a.b@school.org", "3.5 kg", "Node.js", "the end.It was good"):
            self.assertIsNone(facts._LINK.search(text), text)

    def test_a_day_with_a_time_begins_a_timetable(self):
        made = sections("# T\n\n## Horaires\n- Samedi 10 avril, 7:10: vol Lyon vers Porto, arrivée à 8:30 (heure locale), numéro de vol [à compléter]\n- Mercredi 14 avril, 19:25: vol retour\n", "trip")
        self.assertEqual(made[0]["type"], "timeline")
        self.assertEqual((made[0]["items"][0]["when"], made[0]["items"][0]["title"]), ("Samedi 10 avril, 7:10", "Vol Lyon vers Porto"))

    def test_what_happens_on_a_day_of_a_plan_is_as_large_as_the_day(self):
        made = sections("# T\n\n## Week 1\n- [ ] Mon 1 Feb: skip arrives\n- [ ] Paint: white, 5 litres\n", "plan")
        self.assertEqual([(item["title"], item.get("text")) for item in made[0]["items"]], [("**Mon 1 Feb** Skip arrives", None), ("Paint", "White, 5 litres")])

    def test_costs_are_added_up_when_the_notes_name_the_sum(self):
        made = sections("# Farm trip on Thursday\nEach child pays RM35.\n\n## Fee\n- Ticket: RM18\n- Bus: RM12\n- Food: RM5\n- How to pay: [not said]\n", "notice")
        self.assertEqual((made[0]["type"], len(made[0]["rows"]), made[0]["sum"], made[0]["note"]), ("table", 3, "Amount", "How to pay: [not said]"))
        self.assertIn("RM35", facts._worked_out(rendered("# Farm trip\nEach child pays RM35.\n\n## Fee\n- Ticket: RM18\n- Bus: RM12\n- Food: RM5\n", "notice").html)[0])
        made = sections("# Farm trip on Thursday\nBring a hat.\n\n## Tickets\n- Adults: RM18\n- Children: RM12\n- Babies: RM5\n", "notice")       # nobody buys one of each
        self.assertNotEqual(made[0]["type"], "table")

    def test_the_result_of_a_sum_comes_first(self):
        for text, expected in (("60 € par jour pour 4, sur 5 jours: 300 €", "300 € (60 € par jour pour 4, sur 5 jours)"), ("$40 a week, so $160", "$160 ($40 a week)"), ("£80 a night, 2 nights = £160", "£160 (£80 a night, 2 nights)"),
                               ("$25, kids: $10", None), ("$10 each, family: $30", None), ("$1,200 (deposit: $300)", None), ("10:30 to 12:00", None)):
            self.assertEqual(facts.result_first(text), expected or text)
        self.assertEqual(facts.multiplied("4 x 118 €, soit 472 €", "fr")[0].replace("\u00a0", " "), "472 € (4 × 118 €)")

    def test_the_budget_is_no_cost(self):
        made = sections("# T\n\n## Money\n- Units: £4,150\n- Worktop: £1,780\n- Trades: £2,300\n- Budget: £9,400\n", "plan")
        self.assertEqual((made[0]["type"], len(made[0]["points"]), made[0]["total"], made[0]["text"]), ("chart", 3, True, "Budget: £9,400"))

    def test_a_day_in_brackets_behind_a_time_is_no_headline(self):
        made = sections("# T\n\n## Day\n- 11:00 (Saturday): Lunch in the hall\n- 16:00: End\n", "invitation")
        self.assertEqual((made[0]["items"][0]["title"], made[0]["items"][0]["text"]), ("Lunch in the hall", "Saturday"))

    def test_a_quiz_knows_its_right_answers(self):
        made = sections("# Q\n\n1. Which planet is hottest?\n   - Mars\n   - Venus *\n   - Earth\n   > Its air keeps the heat.\n2. How many planets?\n   - 7\n   - 8 *\n", "quiz")
        self.assertEqual(made[0]["type"], "quiz")
        first = made[0]["items"][0]
        self.assertIn("Venus", str(first))
        self.assertNotIn("*", str(first))
        self.assertIn("Its air keeps the heat.", str(first))
        page = render_starter(content("# Q\n\n1. A?\n   - B\n   - C *\n2. D?\n   - E *\n   - F\n", "quiz"), Path("."))
        self.assertEqual(page.notes, ())

    def test_a_table_of_options_is_a_comparison_whichever_way_it_stands(self):
        across = "# T\n\n| | Bus | Train * |\n|---|---|---|\n| Price | $5 | $9 |\n| Time | 2 h | 1 h |\n"
        down = "# T\n\n| | Price | Time |\n|---|---|---|\n| Bus | $5 | 2 h |\n| Train * | $9 | 1 h |\n"
        for notes in (across, down):
            made = sections(notes, "compare")
            self.assertEqual(made[0]["type"], "compare")
            self.assertIn("Train", str(made[0].get("pick", made[0])))
            page = words(render_starter(content(notes, "compare"), Path(".")).html)
            self.assertLess(page.index("Bus"), page.index("$5"))
            self.assertNotIn("Train *", page)


class SumTests(unittest.TestCase):
    def test_products_are_worked_out(self):
        for text, expected in (("3 x $200", "$600 (3 × $200)"), ("3 × $1,800", "$5,400 (3 × $1,800)"), ("12 @ £4.50", "£54.00 (12 × £4.50)"), ("60 m2 x $95", "$5,700 (60 m2 × $95)"), ("2 x 3 m", "2 x 3 m"), ("$40", "$40")):
            with self.subTest(text):
                self.assertEqual(facts.multiplied(text, "en")[0].replace("\u00a0", " "), expected)

    def test_a_wrong_product_is_reported(self):
        _, maker = facts.content_of(facts.read_facts("# T\n\n- Doors: 3 x $200 = $500\n"), "invoice", "en")
        self.assertIn("$600", maker.remarks[0])

    def test_an_invoice_adds_up_the_work_under_all_headings(self):
        notes = "tax: VAT 20%\n# Quote\n\n## Hall\n- Doors: 3 x $200\n- Paint: $150\n\n## Kitchen\n- Shelf: $250\n"
        page = render_starter(content(notes, "invoice"), Path("."))
        seen = words(page.html)
        self.assertEqual(page.notes, ())
        self.assertIn("Subtotal $1,000", seen)
        self.assertIn("VAT 20% $200", seen)
        self.assertRegex(seen, r"Total \$1,200")
        self.assertLess(seen.index("Hall"), seen.index("Kitchen"))

    def total(self, *lines, kind="report"):
        made = sections("# T\n\n## Part\n" + "\n".join(f"- {line}" for line in lines), kind)
        return made[0]["type"] == "chart" and bool(made[0].get("total"))

    def test_only_parts_of_a_whole_have_a_sum(self):
        self.assertTrue(self.total("Rent: $900", "Food: $400", "Phone plan: $30"))
        self.assertTrue(self.total("Mon: 12 km", "Tue: 9 km", "Wed: 4 km"))
        self.assertFalse(self.total("Target: $900", "November: $842", "October: $765"), "a target is no part of the sales")
        self.assertFalse(self.total("Wanted: $800", "Reached: $415", "Missing: $385"), "one of them is the sum of the others")
        self.assertFalse(self.total("Big Kev's: $945", "Tidy Van: $1,235", "Southern Shift: $1,070", kind="compare"), "nobody takes all three offers")
        self.assertFalse(self.total("Everest: 8849 m", "K2: 8611 m", "Lhotse: 8516 m", kind="project"))
        self.assertFalse(self.total("هدف پس‌انداز: 8 میلیون تومان", "اجاره: 3 میلیون تومان", "غذا: 2 میلیون تومان"))

    def test_a_total_among_the_lines_is_checked(self):
        lines = "- Rent: $900\n- Food: $400\n- Bus: $100\n"
        made = sections(f"# T\n\n## Costs\n{lines}- Total: $1,400\n")
        self.assertEqual(len(made[0]["points"]), 3)
        for heading in ("## Costs\n", ""):
            _, maker = facts.content_of(facts.read_facts(f"# T\n\n{heading}{lines}- Total: $1,500\n"), "report", "en")
            self.assertEqual(len(maker.remarks), 1)
            self.assertIn("1,400", maker.remarks[0])

    def test_a_number_that_is_no_money_stays_out_of_the_sum(self):
        made = sections("# T\n\n## Sales\n- Kitchen: ₹3,31,200\n- Plastics: ₹2,14,600\n- Gifts: ₹1,24,300\n- Total bills made: 3,860\n")[0]
        self.assertEqual((made["type"], len(made["points"]), made["total"], made["text"]), ("chart", 3, True, "Total bills made: 3,860"))
        self.assertEqual([part["type"] for part in sections("# T\n\n## A\n- Visitors: 212\n- Income: $480\n- Cakes: 31\n")], ["numbers"])

    def test_the_warranty_on_an_invoice_is_no_amount_to_pay(self):
        made = sections("# Quote\n\n## Work\n- Paint: $150\n- Doors: 2 x $80\n\n## Warranty\n- Roof: 2 years\n- Paint: 1 year\n", "invoice")
        self.assertEqual([part["type"] for part in made], ["table", "facts"])

    def test_long_amounts_get_separators_and_other_numbers_stay(self):
        for text, language, expected in (
            ("22000000 تومان", "fa", "22,000,000 تومان"), ("۲۲۰۰۰۰۰۰ تومان", "fa", "۲۲٬۰۰۰٬۰۰۰ تومان"), ("₹842000", "en", "₹8,42,000"), ("12500 €", "de", "12.500 €"), ("Rp 1500000", "id", "Rp 1.500.000"),
            ("Phone 0912555013", "en", "Phone 0912555013"), ("Order 12345678", "en", "Order 12345678"), ("$1200", "en", "$1200"), ("$1,250,000", "en", "$1,250,000"),
        ):
            with self.subTest(text):
                self.assertEqual(facts._with_thousands(text, language), expected)
        made = content("name: 0912555013\n# T\n\n- [Pay 25000 €](https://a.org/25000)\n", "links")
        self.assertIn("https://a.org/25000", str(made))


class PeopleTests(unittest.TestCase):
    def test_the_name_is_the_headline_of_a_cv(self):
        made = content("name: Mira Aziz\n# Accountant for six branches\n\n## Work\n- 2020: Clerk\n- 2023: Accountant\n", "person")
        self.assertEqual((made["title"], made["role"]), ("Mira Aziz", "Accountant for six branches"))

    def test_a_number_to_call_becomes_a_button(self):
        for name, value, expected in (("Phone", "01632 960142", "01632 960142"), ("Dana", "304-555-0137, any time", "304-555-0137"), ("Kak Long", "012-555 0148", "012-555 0148"), ("Order no", "304-555-0137", ""), ("Reward", "$200", "")):
            with self.subTest(name):
                self.assertEqual(way_to_reach(name, value), expected)
        made = content("# Lost cat: Waffles\nPlease call.\n\n## Contact\n- Dana: 304-555-0137, any time\n- Reward: $200\n", "notice")
        self.assertEqual(made["buttons"][0]["link"], "304-555-0137")


    def test_the_word_phone_follows_the_language_of_the_page(self):
        made = content("# محاسب أول\n\n## التواصل\n- Phone: 0100 555 0172\n- المدينة: المنصورة\n", "person", "ar")
        self.assertIn("الهاتف", str(made))
        self.assertNotIn("Phone", str(made))


class HeadlineTests(unittest.TestCase):
    def test_a_word_is_not_glued_to_the_s_before_it(self):
        html = render_starter(content("# Pemberton's Cobblers: shoe repairs\n\nWords.", "business"), Path(".")).html
        self.assertNotIn("s\u00a0Cobblers", html)
        self.assertIn("a\u00a0good day", render_starter(content("# It's a good day\n\nWords.", "notice"), Path(".")).html)


def page_of(notes, kind, language="en"):
    return rendered(notes, kind, language).html


class RealRequestTests(unittest.TestCase):
    """What the pages of the last measured round got wrong, each from the notes of a real request."""

    def test_what_stands_below_the_total_is_no_cost(self):
        notes = "# Weekend: 692 €\n\n## Les dépenses\n- Gîte: 288 €\n- Essence: 62 €\n- Péage: 28 €\n- Courses: 110 €\n- Canoë: 96 €\n- Restaurant: 108 €\n- Total: 692 €\n- Acompte de Zoé: 90 €\n- Zoé: 83 €\n- Les autres: 173 € chacun\n"
        for kind in ("trip", "plan", "invitation"):
            with self.subTest(kind):
                table = next(part for part in content(notes, kind, "fr")["sections"] if part["type"] in ("table", "chart"))
                self.assertEqual(len(table.get("rows") or table["points"]), 6)
                text = words(page_of(notes, kind, "fr"))
                self.assertIn("692", text)
                self.assertNotIn("865", text)
                for owed in ("90", "83", "173"):
                    self.assertIn(owed, text)

    def test_euros_are_written_as_the_reader_of_the_language_writes_them(self):
        for text, language, expected in (
                ("€1,466.52 total, €733.26 ahora", "es", "1.466,52 € total, 733,26 € ahora"), ("38 € und 3.50 €", "de", "38 € und 3,50 €"), ("€1.466,52", "it", "1.466,52 €"),
                ("€40–60 par nuit", "fr", "40–60 € par nuit"), ("€3 millones", "es", "€3 millones"), ("€2.5 mln", "it", "€2,5 mln"), ("€ 1.250", "nl", "€ 1.250"), ("€1,466.52", "nl", "€1.466,52"),
                ("€1,466.52", "en", "€1,466.52"), ("$1,466.52", "es", "$1,466.52"), ("€38/h", "de", "38 €/h"), ("um 12.30 Uhr, Raum 4.2", "de", "um 12.30 Uhr, Raum 4.2")):
            with self.subTest(text, language=language):
                self.assertEqual(as_read_there(text, language).replace("\u00a0", " "), expected)
        text = words(page_of("tax: IVA 21%\n# Presupuesto\nLa mitad, €733.26, por adelantado.\n- Tutús: 14 x €38\n- Vestidos: 9 x €52\n- Chalecos: 5 x €28\n- Arreglos: 6 x €12\n", "invoice", "es")).replace("\u00a0", " ")
        for amount in ("532,00 €", "14 × 38 €", "1.212,00 €", "1.466,52 €", "733,26 €"):
            self.assertIn(amount, text)
        self.assertNotIn("733.26", text)

    def test_blood_pressure_is_a_chart_of_two_lines(self):
        for notes in ("- 8 Nov: 152/94\n- 15 Nov: 149/92 (with a cold)\n- 22 Nov: 138/86 mmHg\n", "| Day | Reading |\n|---|---|\n| 8 Nov | 152/94 |\n| 15 Nov | 149/92 |\n| 22 Nov | 138/86 |\n"):
            with self.subTest(notes[:9]):
                chart = sections("# Blood pressure is going down\n\n## Readings\n" + notes)[0]
                self.assertEqual((chart["type"], chart["kind"], chart["points"][0]), ("chart", "line", ["8 Nov", 94, 152]))
        html = page_of("# Blood pressure is going down\n\n## Readings\n- 8 Nov: 152/94\n- 15 Nov: 149/92\n- 22 Nov: 138/86\n", "report")
        self.assertIn("<details class=\"data\" open", html)
        self.assertIn(">80</span>", html)       # the axis does not begin at zero, or nobody sees the change
        for other in ("- 8 Nov: 3/4 done\n- 15 Nov: 4/4 done\n- 22 Nov: 1/4 done\n", "- Ali: 152/94\n- Sara: 149/92\n- Reza: 138/86\n", "- 4 March: 88/74\n- 11 March: 92/81\n- 18 March: 101/77\n"):
            self.assertNotEqual(sections("# T\n\n## R\n" + other)[0].get("kind"), "line")

    def test_a_lost_cat_is_not_drawn(self):
        lost = "name: Aina\npicture: cat\n# Our cat Comot is lost since Friday\nPlease call us.\n\n## Contact\n- Phone: 017-555 0136\n"
        made = content(lost, "notice")
        self.assertEqual((made["picture"], made["caption"]), ("[photo]", "[photo]"))
        self.assertIn('class="art frame"', page_of(lost, "notice"))
        self.assertEqual(content(lost.replace("picture: cat", "picture: comot.jpg"), "notice")["picture"], "comot.jpg")
        self.assertEqual(content("picture: cat\n# The cat cafe is closed on Monday\nWe open again on Tuesday.\n", "notice")["picture"], "cat")

    def test_a_warning_in_a_list_is_a_warning(self):
        made = sections("# T\n\n## Visit\n- Latest: good\n- ! Bring this page\n- Next: May\n")
        self.assertEqual([part["type"] for part in made], ["facts", "note"])
        self.assertEqual((made[1]["text"], len(made[0]["items"])), ("Bring this page", 2))

    def test_the_years_of_a_job_stand_beside_it(self):
        jobs = content("name: Marcus\n# Stock worker\n\n## Experience\n- Brackley, stock controller: 2021 to September 2026, when the site closed. I trained eleven people.\n- Hallam, warehouse: 2014 to 2021. started as a picker.\n- Denby: 2008 to 2014. Sorting and loading parcels.\n", "person")["sections"][0]
        self.assertEqual([job["when"] for job in jobs["items"]], ["2021 to September 2026", "2014 to 2021", "2008 to 2014"])
        self.assertEqual(jobs["items"][1]["text"], "Started as a picker.")
        self.assertIn("when the site closed", jobs["items"][0]["text"])

    def test_the_amounts_of_a_bill_show_their_cents_alike(self):
        html = page_of("# Bill 47\n- Hedge: 4 x £24\n- Plants: 9 x £4.80\n- Discount: -£22.80\n- Paid in cash: £50\n", "invoice")
        text = words(html)
        for amount in ("£96.00", "£43.20", "−£22.80", "£116.40", "−£50.00", "£66.40"):
            self.assertIn(amount, text)
        self.assertIn("₹3,31,200 ", words(page_of("# हिसाब\n- कमरा: ₹3,31,200\n- सामान: ₹2,14,600\n", "invoice", "hi")))
        self.assertNotIn(".00", words(page_of("# Bill 48\n- Hedge: 4 x £24\n- Plants: 9 x £5\n", "invoice")))

    def test_a_phone_number_is_not_torn_apart_in_a_button(self):
        self.assertIn('<span class="one">017-482 9036</span>', page_of("# Closed on Monday\nCall us.\n\n## Contact\n- Telefon atau WhatsApp: 017-482 9036\n", "notice"))


class ShortCvTests(unittest.TestCase):
    def test_two_jobs_with_their_years_are_the_middle_of_the_page(self):
        html = page_of("# Marcus Tully\n\n## Experience\n- Hallam Fixings, warehouse: 2014 to 2021. Started as a picker.\n- Denby Carriers, depot: 2008 to 2014\n", "person")
        self.assertIn('class="timeline"', html)
        self.assertNotIn("<aside>", html)

    def test_a_cv_of_short_facts_has_no_empty_middle(self):
        html = page_of("# Marcus Tully\n\n## Training\n- First aid: 2023\n- Forklift licence: valid to March 2028\n\n## Contact\n- Phone: 01632 960142\n", "person")
        self.assertNotIn('<div class="wrap halves"><div></div>', html)
        self.assertIn("<aside><section id=\"contact\"", html)

    def test_a_lost_cat_has_a_place_for_its_photo_in_every_form_of_the_word(self):
        for title, language, photo in (("Se ha perdido Luna, gata gris", "es", "Foto"), ("Notre chatte Minou a disparu", "fr", "Photo"), ("Cadela desaparecida", "pt", "Foto")):
            with self.subTest(title):
                self.assertIn(f"</svg><span>{photo}</span>", page_of(f"# {title}\nWe miss her.\n\n- Tel: 600 555 018\n", "notice", language))


class PaperTests(unittest.TestCase):
    def test_a_number_in_the_words_of_a_button_is_printed(self):
        for line, printed in (("Phone: 01632 960142", 'data-to=""'), ("WhatsApp: +60 17-482 9036", 'data-to=""'), ("Email: dana@example.org", 'data-to=""')):
            with self.subTest(line):
                html = page_of(f"# Closed on Monday\nWe open again on Tuesday.\n\n## Contact\n- {line}\n", "notice")
                self.assertIn(printed, html)
                self.assertIn('.btn[data-to=""]::after{content:none!important}', html)


class CostTests(unittest.TestCase):
    """What a trip or a party costs, with the lines that are no costs below the sum."""

    COSTS = (  # kind, language, title, heading, lines, sum, what stands below it
        ("numbers", "en", "We spent $1,275 of our $1,500 budget", "Spending", "Books: $640|Room: $300|Snacks: $185|Printing: $150|Budget: $1,500|Left: $225", "$1,275", "Budget: $1,500"),
        ("trip", "en", "Four days in York", "Costs", "Budget: £1,600|Flights: £612|Hotel: £540|Food: £240|Museums: £94", "£1,486", "Budget: £1,600"),
        ("trip", "es", "Cuatro días en Sevilla", "Gastos", "Presupuesto: 1.600 €|Vuelos: 612 €|Hotel: 540 €|Comida: 240 €|Museos: 74 €|Sobra: 134 €", "1.466 €", "Sobra: 134 €"),
        ("plan", "en", "The party costs $860", "Costs", "Hall: $300|Food: $420|Cake: $80|Music: $60|Already paid: $300|Still to pay: $560", "$860", "Still to pay: $560"),
        ("trip", "en", "The ski week costs each of us £410", "What it costs each of us", "Coach: £95|Hostel: £180|Ski pass: £135|Total per person: £410|Total for all eight: £3,280", "£410", "Total for all eight: £3,280"),
        ("trip", "en", "Five days in Rome for two", "Costs", "Flights: 2 x €145|Hotel: 4 nights x €92.50|Food: €60 a day, 5 days|Vatican: 2 x €20|Total: €1,000", "€1,000.00", ""),
        ("trip", "es", "Cinco días en Roma", "Gastos", "Vuelos: 2 x 145 €|Hotel: 4 noches a 92,50 €|Comida: 60 € al día, 5 días|Vaticano: 2 x 20 €|Total: 1.000 €", "1.000,00 €", ""),
        ("trip", "fr", "Quatre jours à Rome pour €1 380", "Budget", "Train : €420|Hôtel : €600|Repas : €280|Musées : €80|Total : €1 380", "1 380 €", ""),
        ("trip", "en", "Weekend by car", "Costs", "Petrol: £60|Paid parking: £24|Hotel (paid): £180|Rest stops: £12", "£276", ""),
    )

    def test_the_budget_and_what_is_paid_are_no_costs(self):
        for kind, language, title, heading, lines, total, below in self.COSTS:
            with self.subTest(title):
                listed = "\n".join(f"- {line}" for line in lines.split("|"))
                made, maker = facts.content_of(facts.read_facts(f"# {title}\nA line.\n\n## {heading}\n{listed}\n"), kind, language)
                said = re.sub(r"\s+", " ", words(render_starter(made, ".").html))
                self.assertRegex(said, rf"(?:Total|Totale)\W+{re.escape(total)}")
                self.assertIn(below, said)
                self.assertEqual(maker.remarks, [])


class LineTests(unittest.TestCase):
    """Ordinary lines that reviewers saw torn, dropped or misread."""

    def test_years_and_times_in_brackets_stay_together(self):
        jobs = sections("# A nurse\n\n## Work\n- Staff Nurse, Leeds Infirmary (2021 - 2026)\n- Care Assistant, Oak House (2019 - 2021)\n", "person")[0]
        self.assertEqual(jobs["items"][0], {"when": "2021 - 2026", "title": "Staff Nurse, Leeds Infirmary"})
        self.assertEqual(sections("# T\n\n## Studies\n- Diploma of Education (UPSI, 2016)\n- Mathematics, 2013\n", "person")[0]["items"][0], {"when": "2016", "title": "Diploma of Education (UPSI)"})
        hours = sections("# Yoga\n\n## Classes\n- Morning yoga (7:00 - 8:00)\n- Evening yoga (18:00 - 19:30)\n", "business")[0]
        self.assertEqual(hours["items"][0], ["Morning yoga", "7:00 - 8:00"])

    def test_the_years_of_a_job_in_any_digits_and_form(self):
        for language, line, when in (("fa", "شرکت پارس، حسابدار: ۱۳۹۳ تا ۱۴۰۰. تهیهٔ گزارش‌های ماهانه", "۱۳۹۳ تا ۱۴۰۰"), ("fa", "شرکت آریا، حسابدار: از ۱۴۰۰ تا امروز. مدیریت یک تیم", "از ۱۴۰۰ تا امروز"),
                                     ("es", "Casa Pepe, ayudante: de 2015 a 2019. Preparación de menús", "de 2015 a 2019"), ("en", "2014 to 2021: Osei & Sons, carpenter. Built 120 kitchens.", "2014 to 2021"),
                                     ("en", "Osei & Sons, carpenter, 2014 to 2021: built 120 kitchens", "2014 to 2021"), ("en", "Clinic Norte, head nurse: since 2021. Leads a team of 12", "since 2021")):
            with self.subTest(line):
                self.assertEqual(sections(f"# T\n\n## Work\n- {line}\n- {line}\n", "person", language)[0]["items"][0].get("when"), when)

    def test_a_question_mark_inside_an_address_asks_nothing(self):
        for line in ("Map: https://maps.google.com/?q=Oak+Hall", "Map: [Google Maps](https://maps.google.com/?q=Oak+Hall)"):
            self.assertIn('href="https://maps.google.com/?q=Oak+Hall"', page_of(f"# We marry\n- When: Saturday, 14:00\n- {line}\n", "invitation"))

    def test_a_bold_name_with_a_description_keeps_its_price(self):
        for line, text in (("**Mixed board**, ham and cheese for two: $16", "Ham and cheese for two"), ("**Mixed board** (vegan), with bread: $16", "Vegan, with bread")):
            entry = sections(f"# Food\n\n## Starters\n- {line}\n- Soup: $6\n", "menu")[0]["items"][0]
            self.assertEqual((entry["title"], entry["price"], entry["text"]), ("Mixed board", "$16", text))

    def test_a_dot_after_a_short_form_ends_no_sentence(self):
        for line, name in (("MwSt. 19%: 248,90 €", "MwSt. 19%"), ("Treffen am 1. März: 14 Uhr", "Treffen am 1. März"), ("Dr. Lee: Room 4", "Dr. Lee")):
            self.assertEqual(facts.split_name(line)[0], name)
        self.assertEqual(facts.split_name("We met at noon. Then Ana said: hello")[0], "")

    def test_a_warning_between_steps_does_not_end_them(self):
        for warning in ("\n! The lift is closed.\n", "- ! The lift is closed.", "   ! The lift is closed."):
            with self.subTest(warning):
                parts = sections(f"# Moving day\n\n## Steps\n1. Pack\n2. Call the movers\n{warning}\n3. Clean\n4. Hand over the keys\n", "plan")
                self.assertEqual([part["type"] for part in parts], ["steps"])
                self.assertEqual([item.get("warn", "") for item in parts[0]["items"]], ["", "The lift is closed.", "", ""])
        ticks = sections("# Camping\n\n## Bring\n- [ ] Tent\n- [ ] ! Medicine for Tom\n", "plan")[0]
        self.assertNotIn("!", str(ticks))

    def test_a_warning_below_sentences_stands_by_itself(self):
        parts = sections("# In memory of George\n\n## His life\nHe was a carpenter for forty years.\n! No flowers please.\n", "memorial")
        self.assertEqual([(part["type"], part.get("title")) for part in parts], [("text", "His life"), ("note", None)])

    def test_the_first_row_of_a_table_without_heads_is_data(self):
        table = sections("# Sales\n\n## By kind\n| Houseplants | $98,300 | +31% |\n| Tools | $28,400 | -14% |\n| Pots | $26,100 | +3% |\n")[0]
        self.assertEqual((table["columns"], len(table["rows"])), (["", "", ""], 3))
        self.assertNotIn("<thead", page_of("# Sales\n\n## By kind\n| Houseplants | $98,300 | +31% |\n| Tools | $28,400 | -14% |\n", "report"))
        years = sections("# Sales\n\n## By year\n| Shop | 2025 | 2026 |\n| Leeds | $98 | $120 |\n| York | $28 | $31 |\n", "plan")[0]
        self.assertEqual(years["columns"], ["Shop", "2025", "2026"])

    def test_the_chart_of_blood_pressure_says_what_it_shows(self):
        table = "| Date | Blood pressure (mmHg) |\n|---|---|\n| 1 March | 152/94 |\n| 2 March | 150/92 |\n| 3 March | 147/91 |\n"
        self.assertEqual(sections(f"# Mum's week\n\n## Week 1\n{table}", "numbers")[0]["text"], "Blood pressure (mmHg)")


class AnimalTests(unittest.TestCase):
    def picture(self, notes, language=None):
        return content(f"picture: cat\n{notes}\n- Phone: 0123 456 789\n", "notice", language or facts._language(facts.read_facts(notes)))["picture"]

    def test_a_lost_or_found_animal_needs_its_photo(self):
        for title in ("Lost: ginger cat Simba", "Found: white cat in Mill Road", "Зник рудий кіт Мурчик", "Försvunnen: röd katt", "Mèo vàng Simba bị lạc", "אבד חתול כתום בשם סימבה", "Dijumpai: kucing putih", "Gato encontrado en la calle Mayor", "Gefunden: graue Katze"):
            with self.subTest(title):
                self.assertTrue(self.picture(f"# {title}").startswith("["))

    def test_a_vet_keeps_the_drawing(self):
        for notes in ("name: Vet Lee\n# Closed on Friday, cats and dogs seen again on Monday\nWe are missing two nurses.", "name: Pet Clinic\n# Lost dogs: chip your pet free this Saturday", "# Cat show on Sunday"):
            with self.subTest(notes):
                self.assertEqual(self.picture(notes, "en"), "cat")


class LanguageTests(unittest.TestCase):
    def test_a_language_without_labels_gets_english_ones_and_not_those_of_another(self):
        for code, title, line in (("sv", "Faktura för målning av köket", "Målning av väggar"), ("da", "Faktura for maling af køkkenet", "Maling af vægge"), ("cs", "Faktura za malování kuchyně", "Malování stěn"),
                                  ("ro", "Factură pentru zugrăvit bucătăria", "Zugrăvit pereți"), ("hu", "Számla a konyha festéséért", "Falak festése"), ("uk", "Рахунок за фарбування кухні", "Фарбування стін")):
            with self.subTest(code):
                notes = f"# {title}\n- {line}: 3 x 200 €\n- {line} 2: 100 €\n"
                self.assertEqual(facts._language(facts.read_facts(notes)), code)
                self.assertIn(">Total<", page_of(notes, "invoice", code))

    def test_everyday_words_about_money_and_journeys(self):
        self.assertEqual(facts._language(facts.read_facts("# Quattro giorni a Parigi\nPartiamo giovedì.\n\n## Spese\n- Volo: €640\n- Totale: €640\n")), "it")
        self.assertEqual(facts._language(facts.read_facts("# Fatura do almoço da empresa\n- Para: Silva\n- Almoço: 45 pessoas x €12,50\n- Já pago: €250\n")), "pt")


class AddressOnPaperTests(unittest.TestCase):
    """Paper cannot be clicked, so the address stands behind the words, but not twice."""

    def test_a_named_link_prints_its_address(self):
        html = page_of("# Bread\nOrder by [email](mailto:rosa@bakery.org?subject=Hi) or [call us](tel:+441134960123).\n\n## Prices\n- Bread: $4\n- Cake: $9\n", "business")
        self.assertIn('data-at="rosa@bakery.org"', html)
        self.assertIn('data-at="+441134960123"', html)
        self.assertIn("a[data-at]::after", html)

    def test_an_address_that_is_said_already_is_not_printed_again(self):
        html = page_of("# No water on Tuesday\nWe write more at [citywater.org/tuesday](https://citywater.org/tuesday).\n", "notice")
        self.assertIn('<a data-at="" href="https://citywater.org/tuesday"', html)

    def test_a_page_with_a_link_names_a_way_to_reach_somebody(self):
        out = io.StringIO()
        with TemporaryDirectory() as folder, redirect_stdout(out):
            notes = Path(folder) / "n.md"
            notes.write_text("name: Rosa\n# Bread\n[Write to Rosa](mailto:rosa@bakery.org) any day.\n\n## Prices\n- Bread: $4\n", encoding="utf-8")
            facts.main(["--layout", "business", "--facts", str(notes), "--output", str(Path(folder) / "p.html")])
        self.assertNotIn("no way to reach", out.getvalue())


class ReviewTests(unittest.TestCase):
    """What four reviewers found in some two thousand sets of notes."""

    def made(self, notes, kind="plan", language="en"):
        content, maker = facts.content_of(facts.read_facts(notes), kind, language)
        page = render_starter(content, Path("."))
        return page.html, content["sections"], [*maker.remarks, *(note for note in page.notes if note not in page.hints)]

    def test_the_number_behind_the_name_of_a_person_can_be_called(self):
        """A bicycle for sale: "Contato: Rodrigo, 43 99555-0127" was text, so a buyer could not tap it."""
        for line, language, kind, wanted in (("Contato: Rodrigo, 43 99555-0127", "pt", "product", ("tel:43995550127", "Telefone (Rodrigo): 43 99555-0127")),
                                             ("Contact: Grace, 0700 000 418", "en", "notice", ("tel:0700000418", "Phone (Grace): 0700 000 418")),
                                             ("Contact: Maria (555) 010-7788", "en", "business", ("tel:5550107788", "Phone (Maria): (555) 010-7788"))):
            html = rendered(f"# For sale\n## Where\n- Place: Vila\n- {line}\n", kind, language).html
            self.assertIn(wanted[0], html)
            self.assertIn(wanted[1], words(html))
        self.assertNotIn("tel:", rendered("# For sale\n- Contact: Rodrigo, room 12\n- Contact: Anna, 12.03.2027\n", "business").html)

    def test_one_line_below_a_step_is_a_sentence(self):
        """A report of a fishers' group: two of its three decisions stood there with a loose dash."""
        html = rendered("# Decisions\n## Decisions\n1. Ice machine: buy one.\n   - We have savings.\n   - Each pays the same.\n2. Kisumu buyer: yes or no?\n   - Today we get less.\n3. Buy ice?\n   - It costs KSh 18,000.\n   - It melts.\n", "report").html
        self.assertIn("Today we get less.", html)
        self.assertNotRegex(words(html), r"[-–] (?:Today|We have|It)")
        self.assertTrue("<span>We have savings.</span></li>" in html)
        self.assertTrue("<span>It melts.</span></li>" in html)

    def test_long_amounts_get_separators_under_any_name_of_money(self):
        for unit in ("shillings", "pesos", "francs", "birr", "won"):
            html = rendered(f"# Sales\n## Sales by month\n- Jun: 412000 {unit}\n- Jul: 386000 {unit}\n- Aug: 298000 {unit}\n", "report").html
            self.assertIn(f"412,000 {unit}", words(html))
            self.assertNotIn("412000", html)
        self.assertIn("30952 Hannover", words(rendered("# Closed\n- Where: Hauptweg 3, 30952 Hannover\n", "notice").html))

    def test_prices_are_not_added_up_because_of_a_number_in_an_offer(self):
        """A school party: 5 euro and 1 euro made "Totaal 6 euro", because the ticket said "of 6 voor 5 euro"."""
        for kind in ("invitation", "notice"):
            for offer in ("6 for £5", "4 for £6"):
                text = words(rendered(f"# School party\n## Prices\n- Game card for 10 games: £5\n- Raffle ticket: £1, or {offer}\n- Pancake: £1.50 each, or 4 for £5\n", kind).html)
                self.assertNotIn("Total", text)
                self.assertIn(offer, text)
        self.assertIn("Total £26", words(rendered("# The trip costs £26 for each child\n## The money\n- Bus: £14\n- Entry: £12\n", "notice").html))

    def test_a_total_counts_what_was_paid_for_three_nights(self):
        costs = "# Four days in Rome\n\n## Costs\n- Flights: €390 for the three of us\n- Flat: €630 for 3 nights\n- Rooms: 3 rooms x 2 nights x €10\n- Bus: 2 days at €20 = €40\n- Food: €360\n- Total: {}\n- Each: €520\n"
        for kind in ("trip", "plan"):
            html, _, wrong = self.made(costs.format("€1,480"), kind)
            self.assertEqual(wrong, [])
            self.assertIn("€1,480", words(html))
            self.assertIn("1,480", str(self.made(costs.format("€1,560"), kind)[2]))
        self.assertEqual(self.made("# At the sea\n\n## Costs\n- Room: $80 per night\n- Food: $200\n- Bus: $40\n- Total: $480\n", "trip")[2], [])       # nobody knows how many nights

    def test_what_is_left_of_a_budget_is_no_cost(self):
        for language, budget, left in (("en", "Budget", "Left"), ("en", "We have", "Spare"), ("de", "Verfügbar", "Es bleiben"), ("de", "Budget", "Puffer"), ("fr", "Notre budget", "Reste"), ("es", "Presupuesto", "Sobra"),
                                       ("it", "Budget", "Avanzo"), ("pt", "Orçamento", "Restam"), ("nl", "Budget", "Blijft over"), ("pl", "Budżet", "Zostaje"), ("tr", "Bütçe", "Artan"), ("ru", "Бюджет", "Осталось"), ("ja", "予算", "余り")):
            with self.subTest(budget=budget, left=left):
                html, parts, wrong = self.made(f"# Party\n\n## Costs\n- {budget}: $500\n- A: $150\n- B: $65\n- C: $140\n- D: $40\n- {left}: $105\n", "plan", language)
                self.assertEqual((len(parts[0]["points"]), parts[0].get("total"), wrong), (4, True, []))
                self.assertIn(f"{left}: $105", words(html))
        self.assertEqual(len(sections("# Party\n\n## Costs\n- Hall: $150\n- Cake: $65\n- Food: $140\n- Reserve: $50\n", "plan")[0]["points"]), 4)       # without a budget it is money to spend

    def test_a_sum_is_known_in_other_languages(self):
        for name in ("I alt", "Summa", "Celkem", "Yhteensä", "Összesen", "Ukupno", "Разом", "Общо"):
            html, parts, _ = self.made(f"# Party\n\n## Costs\n- A: 5200 kr\n- B: 2600 kr\n- C: 1200 kr\n- {name}: 9000 kr\n- X: 150 kr\n", "numbers")
            self.assertEqual(len(parts[0]["points"]), 3, name)
            self.assertNotIn("18", re.findall(r"\d+", words(html)), name)

    def test_rows_below_the_total_of_a_table_stay_on_the_page(self):
        html = self.made("# We saved $200\n\n| What | Amount |\n|---|---|\n| Rent | $700 |\n| Food | $420 |\n| Bus | $80 |\n| Total | $1,200 |\n| Income | $1,400 |\n| Saved | $200 |\n", "report")[0]
        for text in ("Income: $1,400", "Saved: $200", "$1,200"):
            self.assertIn(text, words(html))

    def test_the_language_can_be_named(self):
        notes = "language: {}\n# Rechnung für die Tür\n- An: Frau Weber\n- Tür: 2 x 400 €\n"
        for named, code in (("de", "de"), ("German", "de"), ("Spanish (Mexico)", "es"), ("pt-BR", "pt-BR"), ("en", "en"), ("the one of the request", "de")):
            self.assertEqual(facts._language(facts.read_facts(notes.format(named))), code, named)
        self.assertEqual(facts._language(facts.read_facts("# Rechnung für die Tür\n- An: Frau Weber\n- Tür: 2 x 400 €\n")), "de")

    def test_malay_or_indonesian_but_not_english(self):
        cv = "# Guru Matematik, 8 tahun pengalaman\n## Pengalaman\n- 2020 - sekarang: Guru, SMK Taman Jaya, Shah Alam\n- 2017 - 2020: Guru ganti, SK Seri Indah\n## Pendidikan\n- Diploma Matematik, 2013\n"
        self.assertIn(facts._language(facts.read_facts(cv)), ("ms", "id"))

    def test_a_wrong_total_in_a_comparison_is_named(self):
        table = "# Fast costs less\n| | Fast* | Safe |\n|---|---|---|\n| Truck | $180 | $200 |\n| Boxes | $60 | $80 |\n| {} | {} | $280 |\n"
        self.assertIn('under "Fast"', str(self.made(table.format("Total", "$260"), "compare")[2]))
        self.assertEqual(self.made(table.format("Total", "$240"), "compare")[2], [])
        self.assertEqual(self.made(table.format("Total per year", "$2,000").replace("Truck", "Per month"), "compare")[2], [])

    def test_a_quote_of_two_options_has_a_sum_for_each(self):
        html, parts, wrong = self.made("name: Movers\n# Two ways to move\n- To: Karen\n## Option A: we pack\n- Truck: $180\n- Packing: $620\n## Option B: you pack\n- Truck: $180\n- Movers: $380\n", "invoice")
        self.assertEqual((wrong, [part.get("title") for part in parts if part["type"] == "table"]), ([], ["Option A: we pack", "Option B: you pack"]))
        self.assertTrue("$800" in words(html) and "$560" in words(html))
        self.assertNotIn('class="sumup"', html)       # nobody pays both

    def test_every_number_keeps_what_is_said_about_it(self):
        html = self.made("# Taxi\n- Phone: 0701 555 012 (day), 0701 555 013 (night)\n- Address: 1 Main Street\n", "business")[0]
        self.assertIn("0701 555 012 (day), 0701 555 013 (night)", words(html))
        self.assertTrue('href="tel:0701555012"' in html and 'href="tel:0701555013"' in html)
        html = self.made("# New numbers\n- Office: 030 555 01 23 (Mon-Fri 9-16)\n- Caretaker: 0171 555 01 24, emergencies only\n", "notice")[0]
        self.assertTrue("Caretaker: emergencies only" in words(html) and "Caretaker: 0171 555 01 24" in words(html))

    def test_a_number_is_found_in_any_line(self):
        for line, shown in (("24/7: 555 0100", "tel:5550100"), ("Call 912 555 012", "tel:912555012"), ("Order: WhatsApp 0300 555 0123", "tel:03005550123"), ("Office: (555) 014-2222, Mon-Thu 9am-1pm", "tel:5550142222"), ("Rosa: 07700 900 777", "tel:07700900777")):
            self.assertIn(shown, self.made(f"# Nails at home\n\n## Prices\n- Manicure: £22\n- Pedicure: £28\n- Gel: £8\n- {line}\n", "business")[0], line)

    def test_a_page_of_links_makes_a_row_of_everything_that_leads_somewhere(self):
        parts = sections("# Everything in one place\n- Shop: https://tinapottery.pt/shop\n- Instagram: @tinapottery\n- Telegram: t.me/tinapottery\n- Map: maps.app.goo.gl/abc\n- Email: hello@tinapottery.pt\n- WhatsApp: +351 912 555 012\n- Phone: 0912 555 012\n- Open: Tuesday to Friday\n", "links")
        self.assertEqual([part["type"] for part in parts], ["links", "facts"])
        self.assertEqual([item["link"] for item in parts[0]["items"]], ["https://tinapottery.pt/shop", "https://www.instagram.com/tinapottery", "https://t.me/tinapottery", "https://maps.app.goo.gl/abc", "hello@tinapottery.pt", "https://wa.me/351912555012", "tel:0912555012"])

    def test_numbers_to_call_and_years_are_no_amounts(self):
        for body in ("- Ambulance: 112\n- Fire: 101\n- Police: 102\n", "| Who | Number |\n|---|---|\n| Police | 110 |\n| Fire | 112 |\n| Doctor | 116117 |\n", "| Volcano | Last eruption |\n|---|---|\n| Fuji | 1707 |\n| Vesuvius | 1944 |\n| Etna | 2025 |\n",
                     "| Driver | Number |\n|---|---|\n| Aaron | 0705550134 |\n| Beth | 0705550135 |\n| Carl | 0705550136 |\n"):
            self.assertIn(sections(f"# Good to know\n\n## List\n{body}", "explainer")[0]["type"], ("facts", "table"))
        self.assertIn('href="tel:112"', self.made("# Who to call\n\n## Numbers\n- Ambulance: 112\n- Fire: 101\n", "explainer")[0])
        self.assertEqual(sections("# Visitors\n\n## Sold\n- North: 1850\n- South: 1920\n- West: 1760\n", "report")[0]["type"], "chart")

    def test_a_long_number_gets_no_commas_unless_it_is_money(self):
        html = words(self.made("# News\n\n## Who\n- Driver: Mohammad, 07005550134\n- Code: Ahmad, 12345\n- Rent: 250000 KSh\n", "notice")[0])
        for text in ("07005550134", "12345", "250,000 KSh"):
            self.assertIn(text, html)

    def test_a_date_is_not_cut_in_two(self):
        for language, days in (("cs", ("16. 1. 2027", "20. 2. 2027")), ("de", ("01.05.", "02.05.")), ("cs", ("5. ledna", "7. ledna")), ("hu", ("2027. január 11.", "2027. január 14.")), ("fi", ("5. tammikuuta", "9. tammikuuta")), ("pl", ("3 stycznia", "9 lutego"))):
            rows = sections(f"# Dates\n- {days[0]}: Anreise, Zug 10:12\n- {days[1]}: Schule\n", "plan", language)[0]
            self.assertEqual((rows["type"], tuple(row["when"] for row in rows["items"])), ("timeline", days))
        chart = sections("# Blood pressure is going down\n- 01.12.2026: 152/94\n- 02.12.2026: 147/90\n- 03.12.2026: 139/86\n", "numbers")[0]
        self.assertEqual((chart["type"], chart["points"][0]), ("chart", ["01.12.2026", 94, 152]))
        self.assertTrue(is_time("9.30") and is_time("9:30") and is_time("9.30 am"))

    def test_a_short_form_does_not_end_a_line_of_a_timetable(self):
        for text in ("Service at St. Paul's Church", "Burial, Hill Rd. Cemetery", "Welcome by Mr. Jones", "Room No. 4, painting for children", "Bus Nr. 12 nach Bad Tölz"):
            self.assertEqual(sections(f"# Fair\n\n## Programme\n- 9:30: {text}\n- 10:00: Tea\n", "invitation")[0]["items"][0]["title"], text)
        row = sections("# Fair\n\n## Programme\n- 9:30: Lunch. Everybody brings a chair.\n- 10:00: Tea\n", "invitation")[0]["items"][0]
        self.assertEqual((row["title"], row["text"]), ("Lunch", "Everybody brings a chair."))
        crowd = "Meet Anna, Ben, Cleo and the drivers at the bus station behind the old post office"
        self.assertEqual(sections(f"# Trip\n- Day 1: {crowd}\n- Day 2: Home\n", "trip")[0]["items"][0].get("text"), crowd)

    def test_a_colon_in_brackets_does_not_cut_a_name(self):
        self.assertEqual(facts.split_name("Suppe (Allergene: A, G): 4,50 €"), ("Suppe (Allergene: A, G)", "4,50 €"))
        self.assertEqual([item["price"] for item in sections("# Lunch\n- Burger (with: cheese, egg): $8\n- Lemonade: $3\n", "menu")[0]["items"]], ["$8", "$3"])

    def test_a_short_name_is_shown_beside_a_word_that_holds_it(self):
        for name, title, kind in (("Lea", "Please come to my party", "invitation"), ("Tim", "Time to plan the party", "plan"), ("Ed", "Beloved father", "memorial")):
            html, _, wrong = self.made(f"name: {name}\n# {title}\n- When: Saturday\n- Where: Hill Road\n", kind)
            self.assertRegex(words(html[html.index("<body"):]), rf"\b{name}\b")
            self.assertEqual(wrong, [])

    def test_every_quote_keeps_its_own_name(self):
        quotes = sections("# Clean windows\n\n## What people say\n> They come when they say. - Mary Holt\n> Half the price! - Dev Shah\n> \"Looks new\" - Joan\n", "business")[0]["items"]
        self.assertEqual([(quote["text"], quote["name"]) for quote in quotes], [("They come when they say.", "Mary Holt"), ("Half the price!", "Dev Shah"), ("Looks new", "Joan")])

    def test_a_missing_account_does_not_hide_the_total(self):
        notes = "# Invoice\n- To: Helen\n- Invoice number: [number]\n- Tap: £85\n- Fitting: 2 hours x £45\n- Pay by: [date]\n- IBAN: [IBAN]\n"
        self.assertIn("£175", words(self.made(notes, "invoice")[0]))
        self.assertNotIn("£175", words(self.made(notes + "- Pipe: [price]\n", "invoice")[0]))

    def test_other_facts_below_a_blank_line_are_no_part_of_the_list(self):
        for kind, body, types in (("menu", "- Water: €2\n- Cola: €2.50\n- Tea: €2\n\n- Open: every day\n- Phone: 01632 960 555\n", ["menu", "contact"]), ("trip", "- [ ] Passports\n- [ ] Sun cream\n\n- Hotel: Casa Jasmim\n- Booking number: 8841-22\n", ["checklist", "facts"]),
                                  ("invitation", "- 19:00: Drinks\n- 20:00: Dinner\n\n- RSVP: by 1 February\n- Dress code: evening wear\n", ["timeline", "facts"]), ("report", "- Sale: £840\n- Car wash: £250\n- Raffle: £150\n\n- Treasurer: Ann Cole\n- Next meeting: 12 January\n", ["chart", "facts"])):
            self.assertEqual([part["type"] for part in sections(f"# T\n\n## Part\n{body}", kind)], types, kind)
        loose = sections("# T\n\n## Part\n- [ ] Passports\n\n- [ ] Sun cream\n\n- Hats for everybody\n", "trip")
        self.assertEqual([part["type"] for part in loose], ["checklist"])       # blank lines all over say nothing

    def test_a_menu_is_one_without_a_heading_and_without_prices(self):
        self.assertEqual(sections("# Coffee\nMonday to Friday.\n- Flat white: $4.50\n- Filter coffee: $3\n", "menu")[0]["type"], "menu")
        dishes = sections("# Set lunch\n\n## Mains\n- Hake: with potatoes\n- Chicken: with rice\n", "menu")[0]
        self.assertEqual((dishes["type"], dishes["items"][1]), ("menu", {"title": "Chicken", "text": "With rice"}))

    def test_the_boxes_of_a_recipe_belong_to_its_ingredients(self):
        parts = sections("# Soda bread\n\n## You need\n- Flour: 450 g\n- Milk: 400 ml\n- Salt: 1 teaspoon\n\n## Steps\n1. Mix.\n2. Bake.\n! Do not open the oven.\n3. Cool.\n\n## Tips\n- Eat it the same day.\n- Add seeds.\n", "recipe")
        self.assertEqual([part["type"] for part in parts], ["checklist", "steps", "points"])
        self.assertEqual(parts[1]["items"][1]["warn"], "Do not open the oven.")

    def test_an_address_among_words_can_be_tapped(self):
        html = self.made("# Jack\n\n## Thank you\n- Donations: Lifeboats, https://rnli.org/donate/jack\n- House private, please.\n", "memorial")[0]
        self.assertIn('href="https://rnli.org/donate/jack"', html)

    def test_the_star_of_the_best_option_becomes_a_word(self):
        for notes in ("# Which plan?\n- **Plan A**: $20\n- **Plan B** *: $15\n", "# Which plan?\n## Plan A\n- Price: $20\n## Plan B *\n- Price: $15\n"):
            html = words(self.made(notes, "compare")[0])
            self.assertIn("Plan B (Suggested)", html)
            self.assertNotIn("*", html[html.index("Which plan?"):])


class FinishedPageTests(unittest.TestCase):
    """What independent judges found on finished pages, although every word on them was right."""

    def test_the_first_number_of_the_notes_is_the_button(self):
        html = page_of("picture: [photo of Filou]\n# Filou est perdu depuis mardi\nNotre chien s'est sauvé.\n- Camille: 06 39 98 41 27, à toute heure, même la nuit\n- Maman: 04 65 71 23 08\n", "notice", "fr")
        top = html[html.index("<h1"):html.index("<section")]
        self.assertIn('href="tel:0639984127"', top)
        self.assertNotIn("04 65 71 23 08", top)
        self.assertIn("Camille: à toute heure, même la nuit", words(html))
        self.assertEqual(content("# Filou est perdu depuis mardi\nNotre chien s'est sauvé.\n", "notice", "fr")["look"]["color"], "brick")

    def test_the_photo_is_a_frame_and_no_line_in_a_list(self):
        html = page_of("# Filou est perdu\nNotre chien s'est sauvé.\n## Qui il est\n- Photo: [photo de Filou]\n- Race: teckel\n- Âge: 7 ans\n", "notice", "fr")
        self.assertEqual(words(html).count("[photo de Filou]"), 0)
        self.assertIn('class="art frame"', html)

    def test_an_invitation_says_at_the_top_when_it_is(self):
        notes = "name: Basisschool De Wilgenhoek, Dorpsstraat 41, Lierwoude\ndate: zaterdag 12 juni 2027\n# {}\nHelp het nieuwe klimrek.\n## Meenemen\n- Eigen bord\n- Contant geld\n"
        html = page_of(notes.format("Schoolfeest"), "invitation", "nl")
        top = words(html[html.index("<h1") - 400:html.index("<h1")])
        self.assertTrue("zaterdag 12 juni 2027" in top and "Dorpsstraat 41" in top)
        self.assertEqual(words(html).count("zaterdag 12 juni 2027"), 1)
        self.assertNotIn('class="eyebrow"', page_of("date: Saturday 12 June\n# Party on Saturday 12 June\nCome at 3.\n", "invitation"))

    def test_a_long_invitation_stands_in_two_columns(self):
        long = "".join(f"## Part {part}\n" + "".join(f"- Thing {part}{line} to bring\n" for line in "abcdef") for part in range(4))
        self.assertIn('class="rest long"', page_of(f"# Our school party\nCome and help.\n{long}", "invitation"))
        self.assertNotIn('class="rest long"', page_of("# Our school party\nCome and help.\n- When: Saturday at 3\n- Where: the school\n- Bring: a plate\n- Call: Anna\n", "invitation"))

    def test_candles_stand_on_a_birthday_cake_only(self):
        self.assertEqual([match_brief(brief).picture for brief in ("recipe for grandma's apple cake", "birthday cake for my son", "birthday invitation for Mia", "home made cake shop")], ["cake", "birthday", "birthday", "cake"])

    def test_the_month_of_the_headline_is_the_marked_one(self):
        notes = "# {}\nThe ice machine broke.\n## Sales\n- June: $412\n- July: $386\n- August: $298\n- September: $241\n- October: $355\n"
        chart = lambda title: next(section for section in sections(notes.format(title)) if section["type"] == "chart")
        self.assertEqual(chart("Sales fell to $241 in September")["highlight"], "September")
        self.assertNotIn("highlight", chart("Sales fell from June to September"))
        self.assertRegex(words(page_of(notes.format("Sales fell to $241 in September"), "report")), r"Average \$338 September 14%")
        self.assertNotRegex(words(page_of(notes.format("Our sales fell"), "report")), r"June 24%")

    def test_a_phone_shows_every_number_of_a_chart(self):
        html = page_of("# Sales fell to KSh 241,000 in September\nWe lost ice.\n## Sales\n- June: KSh 412,000\n- July: KSh 386,000\n- August: KSh 298,000\n- September: KSh 241,000\n- October: KSh 355,000\n- November: KSh 463,000\n", "report")
        self.assertRegex(html, r'class="val on" style="[^"]*--over:')      # above the columns beside it, for it is wider than its own
        self.assertIn("--shown:visible", html)
        plain = page_of("# Sales\nGood.\n## Sales\n- A: 1\n- B: 2\n- C: 3\n", "report")
        self.assertNotIn("--shown:visible", plain)       # only the widths at which something changes

    def test_a_name_at_the_top_is_not_repeated_at_the_bottom(self):
        notes = "name: Rosaleen Keogh\n# Apple cake\nFor ten.\n## Ingredients\n- 3 eggs\n- 250 g flour\n- 150 g sugar\n## Method\n1. Mix.\n2. Bake.\n"
        self.assertEqual(words(page_of(notes, "recipe")).count("Rosaleen Keogh"), 1)

    def test_a_bill_shows_how_an_amount_is_made(self):
        html = page_of("name: Malerbetrieb\n# Rechnung 2026-047\nZahlbar in 14 Tagen.\n- An: Sabine Dreyer, Ahornstieg 3, 31141 Hildesheim\n- Wohnzimmer: 9 Std. x 46 EUR\n- Raufaser: 62 EUR\n", "invoice", "de")
        self.assertIn('<span class="work"><span>Wohnzimmer</span> <span class="calc">9 Std. × 46 EUR</span></span>', html.replace("\u00a0", " "))
        self.assertIn("Sabine Dreyer<br>Ahornstieg 3<br>31141 Hildesheim", html)

    def test_a_bill_has_no_buttons_and_a_task_has_its_number(self):
        html = page_of("name: Tess Bright\n# Invoice 18\nGarden work.\n- To: Mr. Okafor, 22 Mill Lane, Totnes TQ9 5AB\n- Email: tess.bright@example.com\n- Phone: 07700 900254\n- Hedge: 6 h x £24\n", "invoice")
        self.assertTrue('href="mailto:tess.bright@example.com"' in html and 'href="tel:07700900254"' in html)
        self.assertNotIn('class="btn', html)
        for line, called in (("Confirmar antes del 18 de enero a Nuria: 612 555 014", True), ("Save for the hall: 612 555 000", False), ("Bank account: 612 555 014", False), ("Order the cake: 18.01.2027", False)):
            self.assertEqual('href="tel:' in page_of(f"# Party\nCome.\n## To do\n- [ ] {line}\n- [ ] Bring a plate\n", "invitation", "es"), called, line)

    def test_warnings_in_a_row_are_one_box(self):
        html = page_of("# Apple cake\nFor ten.\n## Method\n1. Mix.\n2. Bake.\n! Do not open the oven.\n! Leave it in the tin.\n", "recipe")
        self.assertEqual(html.count('class="note'), 1)
        self.assertTrue("Do not open the oven." in html and "Leave it in the tin." in html)

    def test_what_somebody_said_is_a_quotation(self):
        for line in ('His daughter said: "Dad was never so calm as when you were there."', '- His daughter said: "Dad was never so calm as when you were there."'):
            html = page_of(f"# Denise Harker\nCarer.\n## Feedback\n{line}\n", "person")
            self.assertIn("<blockquote", html)
            self.assertIn("His daughter", words(html))
        self.assertNotIn("<blockquote", page_of('# Denise Harker\nCarer.\n## Work\n- Brookfield school: cleaner\n- Meadow View: carer\n', "person"))

    def test_a_heading_is_not_repeated_by_its_only_line(self):
        html = page_of("# Filou est perdu\nIl est petit.\n## Récompense\n- Récompense: 150 euros\n", "notice", "fr")
        self.assertEqual(words(html).count("Récompense"), 1)


class GuideTests(unittest.TestCase):
    """The names an agent may write have to exist, and the names that exist have to work."""

    def test_every_kind_and_every_drawing_works(self):
        for kind in KINDS:
            self.assertEqual(facts._kind(kind, None), kind)
        for name in facts._KIND_NAMES.values():
            self.assertIn(name, KINDS)
        for drawing in ART:
            if drawing not in ("none", "pattern"):
                self.assertEqual(content(f"picture: {drawing}\n# T\n\nWords.", "explainer")["picture"], drawing)


if __name__ == "__main__":
    unittest.main()
