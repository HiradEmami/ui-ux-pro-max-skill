"""Tests for reading loose notes: small models write the same thing in many ways, and each of them has to make the same page."""

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from template_starter import render_starter
import template_starter_facts as facts
from template_starter_notes import quiz_notes

# name, notes, the right answers
QUIZZES = (
    ("ABC", "# Animals quiz\n1. What is the fastest land animal?\n   A) Lion\n   B) Cheetah *\n   C) Horse\n2. How many legs does a spider have?\n   A) 6\n   B) 8 *\n", ["Cheetah", "8"]),
    ("answer line", "name: Class 6\n# Space quiz\nTry it!\n\n**1. Which planet is red?**\nA. Venus\nB. Mars\nC. Jupiter\n**Answer: B**\n\n**2. How many planets?**\nA. 8\nB. 9\nAnswer: A) 8\nExplanation: Pluto is a dwarf planet.\n", ["Mars", "8"]),
    ("not indented", "# Quiz\n1. What is the fastest land animal?\n- Lion\n- Cheetah *\n- Horse\n\n2. How many legs does a spider have?\n- 6\n- 8 *\n", ["Cheetah", "8"]),
    ("###", "# Quiz\n### 1. Which is fast?\n- Lion\n- Cheetah *\n\n### 2. Which is slow?\n- Snail *\n- Horse\n", ["Cheetah", "Snail"]),
    ("## Question 1", "# Quiz\n## Question 1\nWhich is fast?\n- [ ] Lion\n- [x] Cheetah\n> It runs 100 km/h.\n## Question 2\nWhich is slow?\n- [x] Snail\n- [ ] Horse\n", ["Cheetah", "Snail"]),
    ("key", "# Quiz\n1. Which is fast?\na) Lion\nb) Cheetah\n2. Which is slow?\na) Snail\nb) Horse\n\n## Answers\n1. b\n2. a\n", ["Cheetah", "Snail"]),
    ("guide", "# How well do you know the planets?\nFive questions.\n\n1. Which planet is the largest?\n   - Venus\n   - Jupiter *\n   - Mars\n   > It is 11 times as wide as the earth.\n2. Which is nearest?\n   - Mercury *\n   - Earth\n! Ask your teacher.\n", ["Jupiter", "Mercury"]),
    ("fa", "# آزمون سیاره‌ها\n۱. بزرگ‌ترین سیاره کدام است؟\nالف) زهره\nب) مشتری\nپاسخ: ب\n۲. نزدیک‌ترین به خورشید؟\n- عطارد *\n- زمین\n", ["مشتری", "عطارد"]),
    ("no mark", "# Fractions quiz\n1. Half of 10 is __\n   - 5 *\n   - 2\n2. 3/4 + 1/4 =\n   1) 1 *\n   2) 4/8\n", ["5", "1"]),
    ("title is a question", "# Do you know Malaysia?\nWhich state is the largest?\n- Sarawak ✓\n- Perlis\n- Johor\n\nWhich river is the longest?\n- Rajang ✓\n- Klang\n", ["Sarawak", "Rajang"]),
)
# name, kind, notes, whether the page may add the amounts up ("fix": the sum in the notes is wrong)
SUMS = (
    ("weight", "numbers", "# I lost 4 kg in five weeks\n## My weight\n- Week 1: 82 kg\n- Week 2: 81 kg\n- Week 3: 80.2 kg\n- Week 4: 79 kg\n- Week 5: 78 kg\n", False),
    ("plant", "project", "# How our bean grew\n## Height of the plant\n- Day 1: 2 cm\n- Day 5: 9 cm\n- Day 9: 14 cm\n- Day 14: 20 cm\n", False),
    ("followers", "report", "# Our shop online\n## Followers at the end of each month\n- Jan: 1,200\n- Feb: 1,450\n- Mar: 1,700\n- Apr: 1,960\n", False),
    ("rent", "report", "# Where to live\n## Average rent by district\n- North: $1,200\n- South: $1,500\n- West: $2,150\n", False),
    ("house", "report", "# Flat prices in Izmir\n## By district\n- Bornova: $210,000\n- Konak: $317,000\n- Buca: $410,000\n", False),
    ("mood", "numbers", "# My week\n## Mood (1 to 10)\n- Mon: 4\n- Tue: 6\n- Wed: 7\n- Thu: 8\n", False),
    ("pulse", "numbers", "# My run\n## Pulse\n- 0 min: 160 bpm\n- 5 min: 170 bpm\n- 10 min: 160 bpm\n", False),
    ("meter", "numbers", "# Our electricity\n## Meter readings\n- Jan: 14,500 kWh\n- Feb: 14,620 kWh\n- Mar: 14,700 kWh\n", False),
    ("income", "numbers", "# We keep $900 a month\n## Our month\n- Income: $3,000\n- Rent: $1,200\n- Food: $600\n- Car: $300\n", False),
    ("perkg", "report", "# The butcher\n## Prices per kg\n- Beef: €18 per kg\n- Pork: €9 per kg\n- Chicken: €8 per kg\n", False),
    ("savings", "numbers", "# We have $3,900 saved\n## Savings account\n- Jan: $2,000\n- Feb: $2,600\n- Mar: $3,200\n- Apr: $3,900\n", False),
    ("sales", "numbers", "# Sales up 8%\n## Sales by day\n- Mon: $480\n- Tue: $510\n- Sat: $1,120\n", True),
    ("spent", "numbers", "# Where our money went\n## This month\n- Rent: $1,200\n- Food: $600\n- Car: $300\n", True),
    ("visitors", "report", "# A good week\n## Visitors\n- Mon: 12\n- Tue: 30\n- Wed: 22\n", True),
    ("km", "numbers", "# I ran 21 km this week\n## By day\n- Mon: 5 km\n- Wed: 6 km\n- Sun: 10 km\n", True),
    ("driver", "numbers", "# You kept $480 this week\n## After fuel\n- Mon: $80\n- Tue: $90\n- Fri: $150\n- Sat: $160\n", True),
    ("fa sales", "numbers", "# فروش هفته\n## فروش هر روز\n- شنبه: ۴۸۰ هزار تومان\n- یکشنبه: ۵۱۰ هزار تومان\n- دوشنبه: ۶۲۰ هزار تومان\n", True),
    ("fa weight", "numbers", "# چهار کیلو کم کردم\n## وزن من\n- هفته ۱: ۸۲ کیلو\n- هفته ۲: ۸۱ کیلو\n- هفته ۳: ۷۹ کیلو\n", False),
    ("per person", "plan", "# Two in Lisbon for $700\n## Costs\n- Flights: $300\n- Hotel: $300\n- Food: $100\n- Total: $700\n- Per person: $350\n", True),
    ("steps", "numbers", "# I walked 37,500 steps\n## Steps\n- Mon: 9,000\n- Tue: 12,000\n- Wed: 16,500\n- Total: 37,500 steps\n- Daily average: 9,375 steps\n", True),
    ("wrong", "trip", "# Rome in 2 days\n## Costs\n- Flights: €210\n- Hotel: €180\n- Food: €120\n- **Total: €600**\n", "fix"),
    ("wrong table", "plan", "# Party\n## Money\n| What | Cost |\n|---|---|\n| Food | $320 |\n| Music | $150 |\n| Room | $200 |\n| **Total** | **$720** |\n", "fix"),
    ("two and per", "plan", "# Lisbon\n## Costs\n- Flights: $300\n- Hotel: $400\n- Total: $700\n- Per person: $350\n", True),
    ("range", "trip", "# Lisbon\n## Costs\n- Bus: €5\n- Museum: €12\n- Coffee: €6\n- Food: €40–60\n", False),
    ("porto", "trip", "# Porto\n**Costs for 2**\n- Flights: €164\n- Hotel: €120\n- Food & fun: €150\n**Total: €434**\n", True),
)


def made(notes, kind="report", language="en"):
    content, maker = facts.content_of(facts.read_facts(notes), kind, language)
    return content["sections"], maker, content


class QuizTests(unittest.TestCase):
    def test_every_way_to_write_a_quiz_makes_a_quiz(self):
        for name, notes, right in QUIZZES:
            with self.subTest(name):
                sections, maker, _ = made(notes, "quiz")
                quiz = next(section for section in sections if section["type"] == "quiz")
                self.assertEqual([question["options"][question["answer"]] if isinstance(question["answer"], int) else question["answer"] for question in quiz["items"]], right)
                self.assertEqual(maker.remarks, [])

    def test_notes_in_the_form_of_the_guide_stay_as_they_are(self):
        guide = next(notes for name, notes, _ in QUIZZES if name == "guide")
        self.assertEqual(quiz_notes(quiz_notes(guide)), quiz_notes(guide))

    def test_a_quiz_without_options_is_reported(self):
        self.assertIn("Option", str(made("# Quiz\n## Animals\nLions are fast.", "quiz")[1].remarks))


class SumTests(unittest.TestCase):
    def test_only_what_has_a_sum_is_added_up(self):
        for name, kind, notes, wanted in SUMS:
            with self.subTest(name):
                sections, maker, content = made(notes, kind, "fa" if name.startswith("fa") else "en")
                page = render_starter(content, Path("."))
                wrong = [*maker.remarks, *(note for note in page.notes if note not in page.hints)]
                self.assertEqual(bool(wrong), wanted == "fix", wrong)
                if wanted != "fix":
                    self.assertEqual(any(section.get("total") or section.get("sum") for section in sections), wanted)


class LooseFormTests(unittest.TestCase):
    def test_bold_lines_and_names_above_a_list_are_headings(self):
        sections = made("# T\n**Decisions**\n- New door code\n- No smoking\n\nNext steps:\n- [ ] Tom calls the plumber\n- [ ] Ana orders keys\n", "plan")[0]
        self.assertEqual([(section["type"], section["title"]) for section in sections], [("points", "Decisions"), ("checklist", "Next steps")])

    def test_two_lists_under_one_heading_keep_their_names(self):
        sections = made("# T\n## In our woods\nSafe to eat:\n\n- Porcini\n- Chanterelle\n\nPoisonous:\n\n- Death cap\n", "explainer")[0]
        self.assertEqual([item["title"] for item in sections[0]["items"]], ["Safe to eat", "Poisonous"])

    def test_fences_and_empty_headings_are_no_words(self):
        html = render_starter(made("```markdown\n# BBQ at ours\n##\nCome hungry!\n## Bring\n- A chair\n```\n", "invitation")[2], Path(".")).html
        self.assertNotIn("```", html)
        self.assertNotIn("##", html)

    def test_facts_side_by_side_in_one_line(self):
        sections = made("# Pancakes\n**Prep:** 5 min | **Cook:** 15 min | **Serves:** 4\n\nIngredients:\n- 1 cup flour\n", "recipe")[0]
        self.assertEqual(sections[0]["items"], [["Prep", "5 min"], ["Cook", "15 min"], ["Serves", "4"]])

    def test_settings_below_the_title(self):
        content = made("# Lemon cake\nname: Aunt Carol\ndate: Easter 2026\nEasy and fresh.\n## Ingredients\n- 3 eggs\n", "recipe")[2]
        self.assertEqual((content["site"]["name"], content["site"]["date"], content["text"]), ("Aunt Carol", "Easter 2026", "Easy and fresh."))

    def test_the_words_of_two_people_and_a_sentence_stay_apart(self):
        sections = made("# Lucia Romano\n## From her friends\nShe taught half the village to read.\n> She always had a pen for you. – Paolo\n> The best neighbour I had. – Chiara\n", "memorial")[0]
        self.assertEqual([section["type"] for section in sections], ["text", "quote"])
        self.assertEqual([item["name"] for item in sections[1]["items"]], ["Paolo", "Chiara"])

    def test_the_jobs_of_a_cv_show_their_years(self):
        for first, second in (("**Senior nurse, Hamburg** (2021 – present)", "**Nurse, Altona**"), ("### Senior nurse, Hamburg | 2021 – present", "### Nurse, Altona")):
            sections = made(f"name: Aylin\n# Nurse\n## Experience\n{first}\n- Lead a team of 12\n\n{second}\nMar 2017 – 2021\n- Ward with 14 beds\n", "person")[0]
            self.assertEqual([(item["when"], item["title"]) for item in sections[0]["items"]], [("2021 – present", "Senior nurse, Hamburg"), ("Mar 2017 – 2021", "Nurse, Altona")])

    def test_a_price_right_behind_a_colon(self):
        self.assertEqual(made("# Menu\n## Drinks\n- Latte:$4\n- Tea:$2.50\n", "menu")[0][0]["items"], [{"title": "Latte", "price": "$4"}, {"title": "Tea", "price": "$2.50"}])

    def test_a_number_to_call_below_the_prices(self):
        sections = made("name: Sam\n# Your bike back in 2 days\n## Prices\n- Service: $45\n- Puncture: $12\n- Brakes: $20\nCall Sam: 01632 960 111\n", "business")[0]
        self.assertEqual([section["type"] for section in sections], ["prices", "contact"])
        self.assertEqual(sections[1]["button"][0]["link"], "01632 960 111")

    def test_the_first_letter_of_a_word_in_bold(self):
        self.assertEqual(made("# SMART\n## Letters\n- **S**pecific: say what\n- **M**easurable: with a number\n", "explainer")[0][0]["items"][0][0], "**S**pecific")

    def test_the_link_keeps_the_brackets_of_its_name(self):
        item = made("# Links\n## Plans\n- 4-week plan (PDF): https://a.org/plan.pdf\n- Maths: https://b.org\n", "links")[0][0]["items"][0]
        self.assertEqual((item["title"], item["link"]), ("4-week plan (PDF)", "https://a.org/plan.pdf"))

    def test_the_option_the_author_recommends_is_marked(self):
        table = "# Which nursery?\n| Nursery | Fee | Hours |\n|---|---|---|\n| Little Oaks | €420 | 7:30–17:00 |\n| **Sunbeam** | €460 | 7:00–18:00 |\n"
        self.assertEqual(made(table, "compare")[0][0]["pick"], "Sunbeam")
        self.assertEqual(made(f"{table}\nWe recommend Little Oaks.\n", "compare")[0][0]["pick"], "Little Oaks")


if __name__ == "__main__":
    unittest.main()
