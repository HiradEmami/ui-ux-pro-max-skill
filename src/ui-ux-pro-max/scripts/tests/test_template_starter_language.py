"""Tests for the language of short notes: it picks the few words the page adds, and words of a third language are worse than English ones."""

from pathlib import Path
import re
import sys
import time
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import template_starter_words as words

# language, notes
BILLS = (
    ("de", "name: Nachhilfe Peters\n# Nachhilfe im Mai\n- An: Familie Yilmaz\n- Mathe: 6 Stunden à 25 €\n- Englisch: 4 Std. zu je 22 €\n- Fahrtkosten: 12 €\n- Bereits bezahlt: 100 €\n"),
    ("de", "name: Fahrradladen Speiche\n# Inspektion Ihres Fahrrads\n- An: Herr Lang\n- Inspektion: 65 €\n- Neue Kette: 32 €\n- 2 Reifen: 56 €\n"),
    ("nl", "name: Klusbedrijf De Boer\ndate: 4 april 2026\ntax: 21% btw\n# Schilderwerk aan de Dorpsstraat 3\n- Aan: mevrouw Jansen\n- Arbeid: 12 uur x € 42,50\n- Verf: € 118,75\n- Voorrijkosten: € 35\n- Korting: € 50\n- Aanbetaling ontvangen: € 200\n"),
    ("fr", "name: Menuiserie Petit\n# Porte sur mesure\n- Client : M. Robert\n- Porte : 420 €\n- Pose : 150 €\n- Transport : 30 €\n- Acompte : 100 € versé\n"),
    ("es", "name: Leo Martín\n# Dos puertas\n- Para: Ana Ruiz, calle Mayor 4\n- Puertas: 2 x 200 €\n- Montaje: 140 €\n"),
    ("id", "name: Bengkel Jaya\n# Servis motor Honda Beat\n- Untuk: Pak Budi\n- Ganti oli: Rp55.000\n- Ongkos kerja: Rp75.000\n- Sudah dibayar: Rp50.000\n"),
    ("ms", "name: Cuci Bersih\n# Kemas rumah selepas ubah suai\n- Kepada: Encik Lim\n- Upah kerja: RM280\n- Sabun dan alatan: RM45\n- Bayaran dahulu: RM100\n"),
)
# Languages without labels of their own: whatever the guess, their pages have to get the English words.
WITHOUT_LABELS = (
    ("nb", "name: Bilverksted Strand\ndate: desember 2026\npicture: car\n# Vi har reparert 86 biler\n- Telefon: 22 55 01 88\n## Reparasjoner\n- Bremser: 31\n- Oljeskift: 40\n- Lys: 15\n"),
    ("ro", "name: Clasa a III-a B\npicture: school\n# Cât de bine cunoști animalele?\n1. Câte picioare are un păianjen?\n   - 6\n   - 8 *\n   > Insectele au 6, păianjenii au 8.\n2. Unde trăiește ursul polar?\n   - La Polul Nord *\n   - În Africa\n"),
    ("cs", "name: Rodina Dvořákova\n# Ztratil se nám pes Bertík\n- Kde: u nádraží v Plzni\n- Kdy: v pátek večer\n- Telefon: 602 123 456\n"),
    ("hr", "name: Obitelj Horvat\n# Izgubljen je pas Medo\n- Gdje: kod kolodvora u Osijeku\n- Kada: u petak navečer\n- Telefon: 091 123 4567\n"),
    ("fi", "name: Taloyhtiö Koivu\n# Talkoot lauantaina\n- Aika: kello 10\n- Paikka: piha\n- Ruoka: keitto ja kahvi kaikille\n"),
    ("sv", "name: Föreningen Björken\n# Städdag på lördag\n- Tid: klockan 10\n- Plats: gården\n- Mat: soppa och kaffe till alla\n"),
    ("hu", "name: Kovács család\n# Elveszett a kutyánk\n- Hol: az állomás mellett\n- Mikor: péntek este\n- Telefon: 30 123 4567\n"),
)
IN_ENGLISH = (
    "name: Class 3, Mrs. Yılmaz\npicture: planets\n# Planet quiz\n1. Biggest planet?\n   - Mars\n   - Jupiter *\n2. Red planet?\n   - Mars *\n   - Venus\n",
    "# Meet the choir\n- Soprano: Mrs. Müller, Zoë\n- Alto: Çiğdem, Małgorzata\n- Tenor: João, Søren\n- Bass: Björn, Đorđe\n",
    "name: Dr. Nguyễn Thị Hương\n# Teeth cleaning, $80\n- Whitening: $150\n- Open: Mon-Fri\n",
    "# Flight to München\n- Leaves: 9:10\n- Gate: B12\n- Hotel: Königshof\n",
    "name: Saigon Corner\n# Fresh noodle soups every day\n- Phở bò: $13\n- Bún chả: $14\n- Gỏi cuốn: $7\n",
    "name: Zum Löwen\n# German food in Austin\n- Schnitzel mit Pommes: $18\n- Käsespätzle: $15\n- Apfelstrudel: $8\n",
)
CYRILLIC = (
    ("uk", "name: 4-А клас\npicture: planets\n# Вгадай планету\n1. Яка планета найбільша?\n   - Марс\n   - Юпітер *\n2. На якій планеті ми живемо?\n   - Земля *\n   - Венера\n"),
    ("ru", "name: 4-А класс\npicture: planets\n# Угадай планету\n1. Какая планета самая большая?\n   - Марс\n   - Юпитер *\n2. На какой планете мы живём?\n   - Земля *\n   - Венера\n"),
    ("bg", "name: 4-А клас\npicture: planets\n# Познай планетата\n1. Коя планета е най-голяма?\n   - Марс\n   - Юпитер *\n2. На коя планета живеем?\n   - Земя *\n   - Венера\n"),
    ("sr", "name: Одељење 4-1\npicture: planets\n# Погоди планету\n1. Која планета је највећа?\n   - Марс\n   - Јупитер *\n2. На којој планети живимо?\n   - Земља *\n   - Венера\n"),
)


class LanguageTests(unittest.TestCase):
    def test_a_short_bill_is_in_the_language_of_its_words(self):
        for language, notes in BILLS:
            with self.subTest(notes=notes[:40]):
                self.assertEqual(words.guess_language(notes), language)

    def test_a_language_without_labels_gets_the_english_words(self):
        for language, notes in WITHOUT_LABELS:
            with self.subTest(language=language):
                self.assertEqual(words.label("total", words.guess_language(notes)), "Total")
                self.assertNotIn(words.guess_language(notes), words._LABELS)

    def test_names_and_dishes_do_not_make_english_notes_foreign(self):
        for notes in IN_ENGLISH:
            with self.subTest(notes=notes[:40]):
                self.assertEqual(words.guess_language(notes), "en")

    def test_no_single_word_or_letter_decides(self):
        notes = "# Our summer party\n- When: Saturday at 6\n- Bring: a cake or a salad\n"
        for name in ("Telefon", "Ioană", "Łukasz", "Çağla", "Nguyễn", "na", "z", "o", "i", "do", "Straße"):
            with self.subTest(name=name):
                self.assertEqual(words.guess_language(f"{notes}- Host: {name}\n"), "en")

    def test_cyrillic_languages_are_told_apart_by_the_whole_text(self):
        for language, notes in CYRILLIC:
            with self.subTest(language=language):
                self.assertEqual(words.guess_language(notes), language)
        # This headline is good Russian and good Ukrainian: the lines below it decide.
        self.assertEqual(words.guess_language("# План на вечерю\n- Суп і хліб\n- Чай для дітей\n- Що купити: молоко, сир\n"), "uk")

    def test_a_headline_in_another_script_outweighs_english_lines(self):
        self.assertEqual(words.guess_language("# آزمون سیاره‌ها\n- Mars\n- Jupiter\n- Which one is the biggest of all planets?\n"), "fa")
        self.assertEqual(words.guess_language("# 夏祭りのお知らせ\n- Date: August 3\n- Place: Central Park\n"), "ja")

    def test_a_japanese_sign_in_a_chinese_name_is_no_japanese_text(self):
        self.assertEqual(words.guess_language("name: 优の良品\n# 我们的新店开业了\n- 时间：周六上午十点\n- 电话：010 1234 5678\n"), "zh")

    def test_settings_and_the_fixed_words_of_a_bill_say_nothing(self):
        for language, notes in BILLS[:4]:
            mixed = "picture: house\nlayout: invoice\n" + re.sub(r"(?m)^- (?:An|Aan|Client) ?:", "- To:", notes) + "- Deposit paid: 50 €\n- Email: hello@example.com\n"
            with self.subTest(language=language):
                self.assertEqual(words.guess_language(mixed), language)

    def test_a_language_that_is_not_in_the_table_becomes_english(self):
        for notes in ("# Hundurinn okkar er týndur\n- Hvar: við höfnina\n- Hvenær: á föstudagskvöld\n",       # Icelandic
                      "# Qeni ynë ka humbur\n- Ku: pranë stacionit\n- Kur: të premten në mbrëmje\n",       # Albanian
                      "# Gure txakurra galdu da\n- Non: geltokiaren ondoan\n- Noiz: ostiral gauean\n"):       # Basque
            with self.subTest(notes=notes[:30]):
                self.assertEqual(words.label("total", words.guess_language(notes)), "Total")

    def test_nothing_to_go_by_is_english(self):
        for notes in ("", "12345", "XL\nCV\n", "# ?\n- 1\n- 2\n"):
            with self.subTest(notes=notes):
                self.assertEqual(words.guess_language(notes), "en")

    def test_every_language_with_labels_can_be_guessed(self):
        listed = {code for table in words._WORDS.values() for code in table} | {script for script, _, _ in words._SCRIPTS} | {"ja", "zh"}
        self.assertEqual({code for code in words._LABELS if code not in listed}, set())

    def test_long_texts_stay_fast(self):
        words.guess_language("warm up")
        for text in ("the quick brown fox and its friends " * 7000, "a" * 200_000, " " * 200_000, "a@" * 50_000, "\n" * 200_000 + "- x"):
            with self.subTest(text=text[:20]):
                start = time.perf_counter()
                words.guess_language(text)
                self.assertLess(time.perf_counter() - start, 5)


if __name__ == "__main__":
    unittest.main()
