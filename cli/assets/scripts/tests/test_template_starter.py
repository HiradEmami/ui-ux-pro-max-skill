"""Tests for the starter pages: one sentence in, one finished offline page and its words out."""

from contextlib import redirect_stderr, redirect_stdout
from copy import deepcopy
from html import escape, unescape
from html.parser import HTMLParser
import io
import json
import os
from pathlib import Path
import random
import re
import sys
import time
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import render_page
import template_starter as starter
from template_starter_art import ART, ICONS, art_svg, icon_svg, pattern_svg
from template_starter_charts import _STEPS, _beside, _ems, _touch
from template_starter_look import COLORS, LAYOUTS, VOICES, color_tokens, contrast, resolve_color, starter_css
from template_starter_sections import SECTIONS
from template_starter_figures import decimal_sign, is_reference, is_total, parse_number, read_number, show_number, uses_native_digits, write_like
from template_starter_words import (
    _VARIANTS as VARIANTS, CALM_COLORS, CALM_PICTURES, KIND_ORDER, brief_title, guess_language, label, match_brief,
)

_VOID = {"meta", "link", "input", "br", "img", "hr", "path", "circle", "rect", "ellipse", "line", "polygon", "polyline", "use", "stop"}


class _Page(HTMLParser):
    """Reads a page the way a strict checker would: every tag closed in order, ids, links and headings collected."""

    def __init__(self, html):
        super().__init__()
        self.open, self.faults, self.ids, self.targets, self.headings, self.sources, self.tags = [], [], [], [], [], [], []
        self.feed(html)
        self.close()
        if self.open:
            self.faults.append(f"never closed: {self.open}")

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        self.tags.append((tag, values))
        if "id" in values:
            self.ids.append(values["id"])
        if tag == "a" and (values.get("href") or "").startswith("#"):
            self.targets.append(values["href"][1:])
        if tag in ("h1", "h2", "h3"):
            self.headings.append(tag)
        self.sources += [values[name] for name in ("src", "data", "poster", "srcset") if values.get(name)]
        if tag == "link":
            self.sources.append(values.get("href", ""))
        if tag not in _VOID:
            self.open.append(tag)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in _VOID:
            self.open.pop()

    def handle_endtag(self, tag):
        if tag in _VOID:
            return
        if not self.open or self.open[-1] != tag:
            self.faults.append(f"</{tag}> closes {self.open[-1:]}")
        elif self.open:
            self.open.pop()


def page_of(**values):
    return starter.render_starter({"page": "explainer", "language": "en", "title": "A title", "sections": [{"type": "text", "text": "Words."}], **values})


def section(**values):
    return page_of(sections=[values])


class EveryKindTests(unittest.TestCase):
    def test_every_kind_has_an_example_in_english_persian_and_malay(self):
        variants = {f"{kind}/{name}" for kind, rows in VARIANTS.items() for name, _ in rows}
        self.assertEqual(set(starter.KINDS) | variants, set(starter.EXAMPLES))
        self.assertEqual(set(starter.KINDS), set(KIND_ORDER))
        for name, pages in starter.EXAMPLES.items():
            kind = name.split("/")[0]
            self.assertEqual({"en", "fa", "ms"}, set(pages), name)
            self.assertIn(starter.KINDS[kind].layout, LAYOUTS)
            self.assertIn(starter.KINDS[kind].voice, VOICES)
            self.assertLessEqual(set(starter.KINDS[kind].colors), set(COLORS))
            self.assertIn(starter.KINDS[kind].picture, {None, "", *ART})
            shapes = [[part["type"] for part in pages[language]["sections"]] for language in ("en", "fa", "ms")]
            self.assertTrue(shapes[0] == shapes[1] == shapes[2], f"{name}: the examples hold different sections")

    def test_every_example_is_a_sound_offline_page_without_notes(self):
        for kind in starter.KINDS:
            for language in ("en", "fa", "ms", "tr"):
                with self.subTest(kind=kind, language=language):
                    content, _ = starter.draft("something", kind, language)
                    page = starter.render_starter(content)
                    self.assertEqual(page.notes, ())
                    self.assertTrue(page.leftovers, "a fresh draft must say that it holds example text")
                    read = _Page(page.html)
                    self.assertEqual(read.faults, [])
                    self.assertEqual(len(read.ids), len(set(read.ids)))
                    self.assertLessEqual(set(read.targets), set(read.ids))
                    self.assertEqual(read.headings.count("h1"), 1)
                    root = next(values for tag, values in read.tags if tag == "html")
                    self.assertEqual((root["lang"], root["dir"]), (language, "rtl" if language == "fa" else "ltr"))
                    self.assertEqual([source for source in read.sources if not source.startswith("data:")], [])
                    self.assertNotRegex(page.html, r"<script|@import|url\(\s*[\"']?(?!data:|#)|https?://(?!www\.w3\.org/)")
                    self.assertLess(len(page.html.encode("utf-8")), 48 * 1024)

    def test_every_word_of_every_example_is_on_its_page(self):
        """A section once showed its title and lost its rows, and nothing said so."""
        for name, pages in starter.EXAMPLES.items():
            for language, example in pages.items():
                with self.subTest(example=name, language=language):
                    page = starter.render_starter({"page": name.split("/")[0], "language": language, "brief": "", "picture": "pattern", **deepcopy(example)})
                    shown = re.sub(r"<[^>]+>|\s", "", unescape(re.sub(r"<(style|svg)\b.*?</\1>", "", page.html, flags=re.DOTALL)))
                    for path, text in starter._leaves(example):
                        if not path.endswith((".points", ".menu", ".pick", ".answer", ".highlight", ".unit", ".shape", ".bar", ".sum", ".series")) and ".states" not in path:
                            self.assertIn(re.sub(r"\s", "", text), shown, path)

    def test_the_guide_names_every_choice(self):
        text = starter.help_text()
        for name in (*starter.KINDS, *COLORS, *VOICES, *ART):
            self.assertRegex(text, rf"\b{re.escape(name)}\b")
        for example in SECTIONS.values():
            self.assertIn(example, text)
        self.assertLess(len(text), 7_500)

    def test_every_section_example_of_the_guide_renders(self):
        for name, line in SECTIONS.items():
            with self.subTest(section=name):
                value = json.JSONDecoder().raw_decode(line)[0]
                page = page_of(sections=[value])
                self.assertEqual(_Page(page.html).faults, [])
                self.assertEqual([note for note in page.notes if "photo" not in note], [])


class LookTests(unittest.TestCase):
    PAIRS = (("ink", "bg"), ("ink", "tint"), ("ink", "panel"), ("soft", "bg"), ("soft", "tint"), ("soft", "panel"), ("lead", "bg"),
             ("lead", "tint"), ("lead", "panel"), ("on-main", "main"), ("on-band", "band"), ("on-band-soft", "band"), ("on-deep", "deep"),
             ("on-deep-soft", "deep"), ("on-accent", "accent"), ("good", "good-bg"), ("warn", "warn-bg"), ("bad", "bad-bg"),
             ("good", "panel"), ("bad", "panel"), ("ink", "wash"), ("ink", "good-bg"), ("ink", "warn-bg"), ("ink", "bad-bg"))

    def assert_readable(self, colors, name):
        for mode in ("light", "dark"):
            tokens = color_tokens(colors, mode)
            for text, background in self.PAIRS:
                self.assertGreaterEqual(round(contrast(tokens[text], tokens[background]), 2), 4.5, f"{name} {mode}: {text} on {background}")
            for surface in ("bg", "panel", "tint"):
                self.assertGreaterEqual(contrast(tokens["focus"], tokens[surface]), 3, f"{name} {mode}: focus on {surface}")

    def test_text_is_readable_in_every_colour_set(self):
        for name, colors in COLORS.items():
            self.assert_readable(colors, name)

    def test_text_is_readable_for_any_brand_colour(self):
        for value in ("#FFE600", "#FFFFFF", "#000000", "#00FF66", "#FF3B30", "#7F7F7F", "#0A84FF", "#F0E", "#6A0DAD", "#C8F7DC"):
            self.assert_readable(resolve_color(value), value)

    def test_an_unknown_colour_type_or_mode_is_named_and_replaced(self):
        page = page_of(look={"color": "mauve-ish", "type": "comic", "mode": "night"})
        self.assertEqual(len(page.notes), 3)
        self.assertIn("forest", page.notes[0])

    def test_mode_auto_follows_the_reader(self):
        css = starter_css("wide", COLORS["forest"], "plain", "auto", "en")
        self.assertTrue("@media screen and (prefers-color-scheme:dark)" in css)
        self.assertNotIn("prefers-color-scheme", starter_css("wide", COLORS["forest"], "plain", "light", "en"))

    def test_joined_scripts_get_their_own_type(self):
        css = starter_css("wide", COLORS["forest"], "poster", "light", "fa")
        self.assertIn("--t-track:0", css)
        self.assertIn("Vazirmatn", css)

    def test_drawings_and_icons_are_complete(self):
        for name in ART:
            self.assertEqual(_Page(art_svg(name)).faults, [], name)
        for name in ICONS:
            self.assertEqual(_Page(icon_svg(name)).faults, [], name)
        self.assertEqual(pattern_svg("a"), pattern_svg("a"))
        self.assertIn('aria-hidden="true"', art_svg("dog"))
        self.assertIn('aria-label="Our dog &quot;Bo&quot;"', art_svg("dog", 'Our dog "Bo"'))


TWO_MEANINGS = """
report about funeral costs in Portugal|report|en
wedding checklist|plan|en
funeral checklist|memorial|en
birthday party budget|numbers|en
weekly homework timetable|plan|en
resume tips for students|explainer|en
exam results of my class|report|en
complaint letter to the landlord|notice|en
sick leave note for school|notice|en
warning: slippery stairs|notice|en
a thank-you letter to my nurse|invitation|en
lunch menu for the school|menu|en
İki günlük İstanbul gezisi|trip|tr
what to do as a new manager|!business|en
engagement dinner for Sara and Tom|invitation|en
employee engagement results|!invitation|en
funeral home in our town|business|en
wedding dress for sale|!invitation|en
lost cat, black with white paws|notice|en
receita mensal da minha loja|numbers|pt
دعوت به همکاری|!invitation|fa
счёт матча|!invoice|ru
счет матча|!invoice|ru
学生日记|!invitation|zh
生日派对|invitation|zh
birthday party for my son|invitation|en
wedding photographer|business|en
how a wedding cake is made|!invitation|en
death of a star|explainer|en
in memory of my grandfather|memorial|en
computer memory explained|!memorial|en
memory game rules|!memorial|en
bill of rights explained|explainer|en
invoice for garden work|invoice|en
lost and found rules for our school|!memorial|en
quiz about planets|quiz|en
kenduri kesyukuran|invitation|ms
kucing hilang di Taman Melati|notice|ms
resepi nasi lemak|recipe|ms
menu kedai makan saya|menu|ms
jualan bulan ini|numbers|ms
گزارش فروش ماه گذشته|numbers,report|fa
گربه‌ام گم شده|notice|fa
مراسم ختم پدربزرگم|memorial|fa
آموزش پخت قورمه سبزی|recipe|fa
رزومه من به عنوان راننده|person|fa
سفر به شیراز|trip|fa
خرید گوشی: سامسونگ یا آیفون|compare|fa
my plumbing business|business|en
piano teacher|business|en
sales of my shop in March|numbers|en
tuntutan bajet bulan ini|numbers|ms
jualan online saya|business,numbers|ms
menu makan malam|menu|ms
harga makan siang di warung|business|id
Dan and Ada are getting married|invitation|en
سه‌شنبه یا چهارشنبه برای جلسه|compare|fa
berita duka cita ayah saya meninggal|memorial|id,ms
annemin vefatı|memorial|tr
दादी का निधन|memorial|hi
पिताजी का देहांत हो गया|memorial|hi
murió mi abuela|memorial|es
esquela de mi madre|memorial|es
توفي أبي|memorial|ar
we lost our baby and want to tell our friends|memorial|en
my dog Rex died|memorial|en
my mother has died|memorial|en
سگم مرد|memorial|fa
mein Hund ist gestorben|memorial|de
ma grand-mère est morte|memorial|fr
our cat Luna passed away|memorial|en
letter to tell staff that 12 people are being laid off|notice|en
overdue payment reminder to customer|notice|en
company bankruptcy announcement|notice|en
eviction notice|notice|en
surat pemutusan hubungan kerja karyawan|notice|id
Kündigung an Mitarbeiter|notice|de
اخراج کارکنان شرکت|notice|fa
إنهاء خدمات الموظفين|notice|ar
تعطیلی مدرسه به خاطر برف|notice|fa
स्कूल बंद रहेगा|notice|hi
okul yarın kapalı|notice|tr
sekolah ditutup kerana banjir|notice|ms
kedai saya tutup esok|notice|ms
toko tutup besok karena sakit|notice|id
cerrado por vacaciones|notice|es
our shop is closing down for good|notice|en
new opening hours of our library|notice|en
rent increase letter to tenants|notice|en
rules for the swimming pool|notice|en
mercimek çorbası tarifi|recipe|tr
geçen haftanın satışları|numbers|tr
borç ödeme planı|plan|tr
3 günlük İstanbul gezisi|trip|tr
su döngüsü|explainer|tr
fiyat listesi kuaför|menu|tr
funeral de mi abuelo|memorial|es
fallecimiento de mi padre|memorial|es
mi hijo tiene cáncer|notice,explainer|es
lista de precios de mi peluquería|menu|es
aviso de despido|notice|es
mon CV|person|fr
chien perdu|notice|fr
Umsatz letzte Woche|numbers|de
falecimento do meu pai|memorial|pt
babam vefat etti|memorial|tr
notis kematian bapa saya|memorial,notice|ms
cara melunasi utang|explainer|id
rencana perjalanan 3 hari ke Bali|trip|id
comparar iPhone y Samsung|compare|es
meeting notes from the budget meeting|plan|en
photosynthesis for grade 5|explainer|en
results of our customer survey|report|en
cleaning rota for our shared flat|plan|en
thank you page for my teacher|invitation|en
سالگرد ازدواج پدر و مادرم|invitation|fa
سيرتي الذاتية|person|ar
tagihan jasa cat rumah|invoice|id
se perdió mi perro|notice|es
मेरा कुत्ता खो गया है|notice|hi
make me a CV for a nurse, thank you|person|en
my grandmother's soup recipe, she died last year|recipe|en
maths tutor for grade 5|business|en
swimming lessons for kids|business|en
birthday party for kids|invitation|en
how the dinosaurs died|explainer|en
پدرم مرد خوبی است|!memorial|fa
my phone died|!memorial|en
rules of chess|!notice|en
برنامه تعطیلات تابستان|!notice|fa
a page for my bakery|business|en
my son plays football|!memorial|en
cat scan explained|explainer|en
why did my plant die|!memorial|en
our dog had puppies|!memorial|en
employment contract explained|explainer|en
Mon to Fri lunch menu|menu|en
young people and money|!notice|en
gravity for class 6|explainer|en
class 6 farewell party|invitation|en
our flat rental, closed on Mondays|notice,business|en
Weihnachtsfeier der Firma|invitation|de
kapalıçarşı gezisi|trip|tr
baba ghanoush recipe|recipe|en
barış nedir|explainer|tr
program for our concert|invitation|en
cat|!notice|en
I run a small bakery and need a website with our breads and prices|business,menu|en
we're launching an app that reminds you to drink water|product|en
why is the sky blue, for a 7 year old|explainer|en
personal website, I'm a freelance photographer looking for work|person,business|en
the shop is closed from Monday to Thursday because we are renovating|notice|en
I have to tell the team that we are letting 12 people go|notice|en
my mum's lasagne so I can share it with my sisters|recipe|en
bill for a customer, I painted two rooms for 450 dollars|invoice|en
how do I say thanks to my son's teacher who is leaving|notice,explainer,invitation|en
یک صفحه برای آرایشگاه زنانه‌ام می‌خواهم با قیمت‌ها و شماره تماس|business|fa
تولد پسرم پنج‌شنبه است، یک کارت دعوت می‌خواهم|invitation|fa
سه روز سفر به اصفهان با بچه‌ها|trip|fa
jemputan kahwin adik saya bulan Jun|invitation|ms
nak bandingkan beli kereta baru dengan kereta terpakai|compare|ms
saya buka jasa cuci AC dan mau bikin halaman biar orang gampang pesan|business|id
resep nasi goreng buat anak kos|recipe|id
daftar harga makanan dan minuman warung kopi saya|menu|id
دعوة زفاف أختي الشهر القادم|invitation|ar
أحتاج سيرة ذاتية، أنا مهندس كهرباء|person|ar
kuaför dükkanım için fiyatların olduğu bir sayfa istiyorum|business,menu|tr
annemin mercimek çorbası tarifi|recipe|tr
deprem nasıl olur, ilkokul çocuklarına anlat|explainer|tr
invitación para el bautizo de mi sobrina|invitation|es
qué me conviene más, coche eléctrico o gasolina|compare|es
la recette des crêpes de ma grand-mère|recipe|fr
chiffres de vente du trimestre pour la réunion de demain|numbers,report|fr
Einladung zum Grillfest bei uns im Garten|invitation|de
wie funktioniert eine Wärmepumpe, einfach erklärt|explainer|de
मेरी सिलाई की दुकान के लिए एक पेज बना दो|business|hi
माँ के राजमा चावल की रेसिपी|recipe|hi
बारिश कैसे होती है, बच्चों को समझाना है|explainer|hi
we have to let some staff go this month|notice|en
announcement to staff about job cuts|notice|en
we are cutting 30 jobs, page for the employees|notice|en
company is downsizing, tell the team|notice|en
tenemos que despedir a 10 personas del equipo|notice|es
nous devons licencier dix personnes de l'équipe|notice|fr
wir müssen zehn Leute aus dem Team entlassen|notice|de
ekibimizden on kişiyi işten çıkarmak zorundayız|notice|tr
kami terpaksa berhentikan 15 pekerja kedai|notice|ms
pengumuman pengurangan karyawan di toko kami|notice|id
مضطرون للاستغناء عن عشرة موظفين في الفريق|notice|ar
مجبوریم ده نفر از تیم را تعدیل کنیم|notice|fa
हमें टीम के दस लोगों को नौकरी से निकालना पड़ रहा है|notice|hi
my mum has cancer, page to keep the family updated|notice,explainer,plan|en
grandad's funeral tea, who brings which cake|memorial,plan|en
we have to put our dog down and want to say goodbye|memorial,notice|en
in memory of our dog Max|memorial|en
ma grand-mère est morte, la cérémonie est jeudi|memorial|fr
mon père nous a quittés, messe samedi|memorial|fr
se nos fue mi padre, el velatorio es mañana|memorial|es
ha muerto mi tío, el entierro es el lunes|memorial|es
mein Opa ist eingeschlafen, Trauerfeier am Montag|memorial|de
babamı kaybettik, cenaze namazı ikindi vakti|memorial|tr
annemi kaybettik, helva cumartesi günü evde|memorial|tr
انتقلت والدتي إلى رحمة الله، العزاء غدا|memorial|ar
ماتت جدتي أمس والدفن بعد صلاة الظهر|memorial|ar
مادرم از دنیا رفته، مراسم سوم روز جمعه است|memorial|fa
پدرم را از دست دادیم، مراسم فردا در خانه است|memorial|fa
मेरे पिताजी नहीं रहे, तेरहवीं शनिवार को है|memorial|hi
दादी गुजर गईं, अंतिम यात्रा कल सुबह है|memorial|hi
ayah kami telah kembali ke rahmatullah, solat jenazah lepas Zohor|memorial|ms
bapa saya sudah tiada, kenduri arwah malam ini|memorial|ms
bapak saya meninggal, pemakaman besok pagi|memorial|id
ibu kami sudah berpulang, tahlilan malam ini di rumah|memorial|id
my dog got out last night, please help us find him|notice|en
my cat didn't come home, posters for the street|notice|en
the dog ran off in the park|notice|en
lost my grey cat near the station|notice|en
notre chat a disparu depuis dimanche|notice|fr
mon chien s'est échappé hier soir|notice|fr
se escapó mi perro ayer en el parque|notice|es
mi gata no aparece desde el lunes|notice|es
unsere Katze ist seit Montag weg|notice|de
wir suchen unseren Hund, er ist seit gestern verschwunden|notice|de
kedim kaçtı, bulana ödül|notice|tr
فقدنا قطتنا يوم الجمعة|notice|ar
كلبي ضايع من يومين|notice|ar
سگم از خانه فرار کرده|notice|fa
मेरा कुत्ता कल से नहीं मिल रहा|notice|hi
kucing saya tak balik rumah sejak semalam|notice|ms
anjing saya kabur tadi malam|notice|id
we won't be open on Christmas day|notice|en
the shop is shut on Monday|notice|en
our cafe will not open tomorrow|notice|en
la tienda no abre el lunes|notice|es
la boulangerie n'ouvre pas demain|notice|fr
pas d'eau demain matin dans l'immeuble|notice|fr
unser Laden macht am Montag zu|notice|de
Laden bleibt morgen zu|notice|de
dükkan bayramda kapalı|notice|tr
kedai cuti sampai hari Rabu|notice|ms
warung libur dulu sampai Senin|notice|id
المحل مسكر بكرا|notice|ar
فردا مغازه باز نیست|notice|fa
सोमवार को दुकान नहीं खुलेगी|notice|hi
lista de tareas de la semana|plan|es
tareas de la casa, quién hace qué|plan|es
liste des tâches pour le déménagement|plan|fr
liste de choses à faire avant les vacances|plan|fr
To-do-Liste für den Umzug|plan|de
Aufgabenliste für das Team diese Woche|plan|de
taşınma için yapılacaklar listesi|plan|tr
daftar tugas pindahan rumah minggu ini|plan|id
senarai tugas untuk pindah rumah|plan|ms
قائمة مهام الأسبوع|plan|ar
لیست کارهای اسباب‌کشی|plan|fa
इस हफ्ते के कामों की सूची|plan|hi
mes tarifs de plomberie|menu,business|fr
tarifs du salon de coiffure|menu,business|fr
tarifs des cours de piano|menu,business|fr
welcher Tarif passt, Strom Vergleich|compare|de
tarifas de mi taller de coches|menu,business|es
a week in Rome with my parents|trip|en
long weekend in Paris, what to see|trip|en
cinco días en Roma con mis padres|trip|es
trois jours à Paris, que faire|trip|fr
drei Tage in Wien mit der Familie|trip|de
ein Wochenende in Hamburg, Tag für Tag|trip|de
beş günlük İstanbul programı|trip,plan|tr
3 hari 2 malam di Langkawi|trip|ms
ثلاثة أيام في إسطنبول مع العائلة|trip|ar
چهار روز در شیراز چه کار کنیم|trip|fa
जयपुर में तीन दिन क्या करें|trip|hi
should we rent or buy|compare|en
help me choose a laptop, Mac or Windows|compare|en
is it cheaper to lease or buy a car|compare|en
what's better, gas or electric stove|compare|en
alquilar o comprar piso, qué es mejor|compare|es
diferencia entre crédito y débito|compare,explainer|es
acheter ou louer, qu'est-ce qui est mieux|compare|fr
différence entre pompe à chaleur et chaudière|compare,explainer|fr
mieten oder kaufen, was ist besser|compare|de
was ist besser, Mac oder Windows|compare|de
kiralamak mı satın almak mı|compare|tr
أيهما أفضل آيفون أم سامسونج|compare|ar
آیفون بخرم یا سامسونگ|compare|fa
आईफोन लूँ या सैमसंग|compare|hi
nak pilih iPhone atau Samsung|compare|ms
mending beli motor atau mobil bekas|compare|id
diez preguntas sobre animales para mis hijos|quiz|es
dix questions sur les capitales pour tester mes élèves|quiz|fr
zehn Fragen über Tiere für meine Kinder|quiz|de
çocuklar için on soruluk hayvanlar testi|quiz|tr
sepuluh soalan pasal haiwan untuk anak saya|quiz|ms
sepuluh soal tentang hewan buat anak saya|quiz|id
عشرة أسئلة عن الحيوانات للأطفال|quiz|ar
ده سوال درباره حیوانات برای بچه‌ها|quiz|fa
जानवरों पर दस सवाल बच्चों के लिए|quiz|hi
la carta de mi restaurante|menu,business|es
carta de vinos y tapas|menu|es
la carte de mon restaurant|menu,business|fr
carte des boissons du bar|menu|fr
Getränkekarte für unsere Kneipe|menu|de
marketing plan for next year|plan|en
report on our marketing campaign|report|en
gotong-royong kampung kami hari Ahad ini|invitation,notice|ms
homestay di kampung, bilik dan harga|business|ms
a page for my barber shop, open 9 to 5, closed on Sunday|business|en
my restaurant, address, phone, we are closed on Mondays|business|en
página de mi peluquería, cerrado los domingos|business|es
page pour mon restaurant, fermé le lundi|business|fr
Seite für meine Bäckerei, sonntags geschlossen|business|de
laman kedai gunting saya, buka 10 pagi tutup 8 malam|business|ms
halaman warung saya, buka jam 8 tutup jam 9 malam|business|id
صفحه برای رستورانم، جمعه‌ها تعطیل|business|fa
berber dükkanım için sayfa, pazar günleri kapalı|business|tr
मेरी दुकान का पेज, रविवार को बंद|business|hi
فروش عسل طبیعی از روستای ما|business,product|fa
فروش لباس بچه دست دوم|business,product|fa
فروش کیک خانگی در تهران|business,product|fa
saya jualan kue di rumah, mau bikin halaman|business,product|id
jualan murah hujung tahun di kedai kasut kami|business,product,notice,invitation|ms
el yapımı sabun satışı yapıyorum|business,product|tr
घर के बने अचार की बिक्री|business,product|hi
mi taller de bicis, horario y teléfono|business|es
horario y precios de mi peluquería|business,menu|es
klinik gigi kami, jadual dan harga|business|ms
I lost my daughter's teddy bear at the airport|notice|en
lost my son's blue jacket at the playground|notice|en
we lost our son's school bag on the bus|notice|en
enterrement de vie de jeune fille de ma sœur, programme du samedi|invitation,plan,trip|fr
invitation à l'enterrement de vie de garçon de Paul|invitation|fr
wie war unser Sommerfest, Fotos und Dank an alle|invitation,notice,report|de
so war das erste Halbjahr, Umsatz und Kosten|numbers,report|de
Star Wars birthday party for my son|invitation|en
resumen del libro Don Quijote para clase|report,project|es
resumen de la reunión de vecinos|plan,report|es
resumen de gastos del mes|report,numbers|es
we will resume normal hours on Monday|notice|en
I need a CV for a job opening at a hotel|person|en
currículum para una oferta de trabajo de camarero|person|es
une page pour ma boutique avec les prix|business|fr
le magasin est fermé demain car il neige|notice|fr
je vends mon canapé de salon, 200 euros|business,product|fr
apprendre les chiffres en anglais, pour maternelle|explainer,quiz|fr
جدول الضرب للأطفال|explainer,quiz,project|ar
cara hilangkan kesan kopi pada baju|explainer|ms
unsere Angebote im Juli für den Friseursalon|business,menu|de
birthday present ideas for my dad|explainer,compare,plan,links|en
anniversary trip to Paris, 3 days|trip|en
what to pack for 10 days in hospital|plan,explainer|en
chore chart for my kids|plan|en
Arsenal vs Chelsea on Saturday, come watch at our pub|invitation|en
homework help for kids, 20 dollars an hour|business|en
love letter to my girlfriend|notice,person,invitation,explainer|en
wedding speech for my brother|invitation,explainer,person|en
report a broken street light, who to call|notice,explainer|en
landing page for my podcast|product,business|en
landing page for our new ebook|product|en
landing page for a smart water bottle|product|en
landing page for my mobile game|product|en
website for my thesis about bees|report,project,explainer,person|en
our costs this year by month|numbers|en
how much we spent on heating each month|numbers|en
visitors to our website per month, last year against this year|numbers,compare,report|en
potluck at our place on Friday, bring a dish|invitation|en
come to our housewarming next Saturday|invitation|en
movie night at my place, Friday 8pm|invitation|en
how to register a death|explainer|en
العزاء غدا في بيت العائلة|memorial|ar
الجنازة يوم الجمعة بعد الصلاة|memorial|ar
الفاتورة رقم 12 للزبون أحمد|invoice|ar
المطعم الجديد في حينا|business|ar
التقرير الشهري للمدير|report|ar
المبيعات في آخر ثلاثة أشهر|numbers,report|ar
الدعوة لحفل تخرج أخي|invitation|ar
رحلتنا إلى المغرب خمسة أيام|trip|ar
my grandpa is no longer with us, details for the family|memorial|en
our dad died on Sunday, we need a page with the church and time|memorial|en
remembering my best friend Anna, 1990 to 2026|memorial|en
we lost mum last week, page with the details for friends|memorial|en
mi abuelo nos dejó ayer, misa el sábado|memorial|es
wir haben unseren Vater verloren, Abschied am Dienstag|memorial|de
Oma ist von uns gegangen, Trauerkaffee bei uns|memorial|de
cérémonie d'adieu pour notre papa|memorial|fr
अंतिम यात्रा कल सुबह 9 बजे घर से निकलेगी|memorial|hi
माताजी की तेरहवीं का कार्ड|memorial|hi
पापा गुजर गए, सबको बताना है|memorial|hi
eşimi kaybettim, mevlit cuma günü camide|memorial|tr
majlis bacaan Yasin untuk arwah ayah|memorial|ms
undangan tahlilan 40 hari almarhum bapak|memorial|id
مراسم چهلم مادربزرگم، پنج‌شنبه در مسجد محله|memorial|fa
مرد خانواده|!memorial|fa
"""


class WordsTests(unittest.TestCase):
    def test_a_brief_finds_its_kind_and_subject(self):
        for brief, kind, picture in (
            ("a landing page for a dog walking service in Leeds", "business", "dog"),
            ("physiotherapy clinic in Porto", "business", "health"),
            ("sales numbers for my bakery last week", "numbers", "bread"),
            ("explain the water cycle to 10 year olds", "explainer", "water"),
            ("birthday invitation for my son", "invitation", "birthday"),
            ("quarterly support report", "report", "chart"),
            ("which laptop should I buy", "compare", ""),
            ("a 3 day trip to Istanbul", "trip", "bridge"), ("سفر سه روزه به اصفهان", "trip", "bridge"), ("menu for our istanbul kebab shop", "menu", "shop"),
            ("a page for our mosque", "business", "bridge"), ("صفحه ای برای مسجد ما", "business", "bridge"), ("visit Istanbul", "trip", "bridge"), ("Isfahan and Shiraz in 7 days", "trip", "bridge"),
            ("فروش فرش در شیراز", "business", "shop"), ("دستور پخت سالاد شیرازی", "recipe", ""),
            ("a weekend trip to Prague", "trip", "plane"),
            ("lentil soup recipe", "recipe", "meal"),
            ("quiz about planets", "quiz", "planets"),
            ("my cv, I am a welder", "person", ""),
            ("mobile app for farmers", "product", "phone"),
            ("price list for my nail salon", "menu", "scissors"),
            ("invoice for a customer", "invoice", "people"),
            ("meeting notes", "plan", ""),
            ("link page for my band", "links", "music"),
            ("school science project about volcanoes", "project", "volcano"),
            ("swimming lessons for kids", "business", "sea"),
            ("صفحه‌ای درباره چرخه آب برای کلاس پنجم", "explainer", "water"),
            ("دعوت‌نامه تولد دخترم", "invitation", "birthday"),
            ("laman jemputan hari jadi anak saya", "invitation", "birthday"),
            ("una página para mi panadería", "business", "bread"),
            ("صفحة عن مخبز في عمان", "business", "bread"),
        ):
            with self.subTest(brief=brief):
                match = match_brief(brief)
                self.assertEqual((match.kind, match.picture), (kind, picture))
                self.assertIn(match.color, {"", *COLORS})

    def test_requests_that_once_got_the_wrong_page(self):
        """Found by letting a small model make pages from ordinary requests."""
        for brief, language, kind, picture in (
            ("Physiotherapy practice in Porto for home visits; treats back pain and sports injuries.", "en", "business", "health"),   # French "pain" is bread
            ("last week's sales for my bakery, to show my partner", "en", "numbers", "bread"),
            ("Laser or inkjet printer for a small office", "en", "compare", ""),
            ("خرید یا اجاره خانه", "fa", "compare", "house"),
            ("Jemputan hari jadi untuk Aisyah, hari Sabtu 14 Mac pukul 3 petang di rumah kami di Ipoh. Ada kek.", "ms", "invitation", "birthday"),
            ("undangan ulang tahun anak saya di rumah", "id", "invitation", "birthday"),
            ("یک صفحه برای درس علوم کلاس پنجم بساز که توضیح بدهد آتشفشان چطور فوران می‌کند.", "fa", "explainer", "volcano"),
            ("A page for my grandfather explaining how to spot scam text messages", "en", "explainer", "phone"),
            ("une page pour mon chat perdu", "fr", "notice", "paws"),
            ("coworking space in Lagos", "en", "explainer", ""),
            ("I have to explain to my class (age 12) why we have seasons. It should fit on one page and have a little quiz at the end.", "en", "explainer", "school"),
            ("Hazme un cartel: vendo bicicleta de montaña talla M, 2 años de uso, frenos nuevos, 180 €.", "es", "product", "bike"),
            ("A CV for my cousin, 19, who wants a job in a cafe. He finished school in 2026.", "en", "person", "coffee"),
            ("اعمل لي صفحة عن دورة رياضيات صيفية لطلاب الصف التاسع في عمّان، ٦ أسابيع، السعر ٩٠ دينارا.", "ar", "business", "school"),
            ("Weekly support numbers: tickets received and solved, and average time to first answer, this week compared with last week", "en", "numbers", "people"),
            ("Babysitter page for Mia (4) and Tom (7): dinner at 6, Tom is allergic to nuts, bed at 7:30 for Mia", "en", "notice", "meal"),
        ):
            with self.subTest(brief=brief):
                match = match_brief(brief)
                self.assertEqual((guess_language(brief), match.kind, match.picture), (language, kind, picture))

    def test_words_with_two_meanings_find_the_right_page(self):
        """An exclamation mark names the page a careless match would give."""
        for row in TWO_MEANINGS.strip().splitlines():
            brief, kinds, language = row.split("|")
            with self.subTest(brief=brief):
                kind = match_brief(brief).kind
                self.assertIn(guess_language(brief), language.split(","))
                if kinds.startswith("!"):
                    self.assertNotEqual(kind, kinds[1:])
                else:
                    self.assertIn(kind, kinds.split(","))

    def test_a_death_a_layoff_and_a_war_start_calmly_and_a_party_does_not(self):
        for brief in ("we lost mum last week, page with the details for friends", "eşimi kaybettim, mevlit cuma günü camide", "العزاء غدا في بيت العائلة",
                      "company is downsizing, tell the team", "nous devons licencier dix personnes de l'équipe", "how to talk to kids about war"):
            self.assertTrue(match_brief(brief).grave, brief)
            self.assertIn(match_brief(brief).picture, {"", *starter.CALM_PICTURES}, brief)
        for brief in ("I lost my daughter's teddy bear at the airport", "Star Wars birthday party for my son", "wie war unser Sommerfest, Fotos und Dank an alle",
                      "enterrement de vie de jeune fille de ma sœur, programme du samedi"):
            self.assertFalse(match_brief(brief).grave, brief)

    def test_arabic_words_match_with_the_article(self):
        for plain, joined in (("فاتورة رقم 12", "الفاتورة رقم 12"), ("مطعم جديد", "المطعم الجديد"), ("جنازة أبي", "والجنازة يوم الجمعة")):
            self.assertEqual(match_brief(plain).kind, match_brief(joined).kind, joined)

    def test_opening_hours_are_no_closure(self):
        self.assertEqual(match_brief("a page for my barber shop, open 9 to 5, closed on Sunday").kind, "business")
        self.assertEqual(match_brief("the shop is closed on Sunday").kind, "notice")

    def test_figures_in_a_row_are_numbers(self):
        self.assertEqual(match_brief("Tickets: Mon 42, Tue 51, Wed 38, Thu 66").kind, "numbers")
        self.assertEqual(match_brief("Solved: 39, 48, 38, 52, 45").kind, "numbers")
        self.assertEqual(match_brief("Coffee €3, tea €2, cake €4.50").kind, "menu")

    def test_the_drawing_fits_the_words(self):
        for brief, picture in (("guitar lessons", "guitar"), ("app for the kitchen", "phone"), ("handmade candles link page", "candle"), ("lost cat poster", "paws"),
                               ("notice: vaccination day for dogs", "dog"), ("my motorbike for sale", ""), ("three days in Vienna with the family", "")):
            self.assertEqual(match_brief(brief).picture, picture, brief)

    def test_a_very_long_brief_is_read_quickly(self):
        for text in ("1", "a mi b ", "या ", "lost my x "):
            started = time.perf_counter()
            match_brief(text * (200_000 // len(text)))
            self.assertLess(time.perf_counter() - started, 10, text)

    def test_a_short_word_does_not_match_inside_a_longer_one(self):
        for brief, wrong in (("example", "school"), ("start your day", "planets"), ("essential oils", "meal"), ("a hundred reasons", "dog"), ("mobile phones", "car")):
            self.assertNotEqual(match_brief(brief).picture, wrong, brief)
        self.assertFalse(match_brief("example").sure)

    def test_the_language_of_a_brief(self):
        for brief, language in (("a page for my shop", "en"), ("دعوت‌نامه تولد دخترم", "fa"), ("صفحة عن مخبز في عمان", "ar"), ("دکان کے لیے صفحہ", "ur"),
                                ("una página para mi tienda", "es"), ("eine seite für meine bäckerei", "de"), ("laman untuk kedai saya", "ms"),
                                ("halaman untuk toko saya", "id"), ("страница для магазина", "ru"), ("パン屋のページ", "ja"), ("面包店", "zh"), ("मेरी दुकान", "hi"), ("", "en"),
                                ("Rechnung für Webdesign", "de"), ("Müll trennen", "de"), ("Doğum günü", "tr"), ("Geburtstagsfeier und Grillen am Samstag", "de"), ("receita da minha avó", "pt"), ("apresentação do projeto para a turma", "pt"),
                                ("fırınım için bir menü", "tr"), ("strona dla mojej piekarni", "pl"), ("una pagina per il mio negozio", "it"), ("een pagina voor mijn winkel", "nl"),
                                ("trang web cho quán cà phê của tôi", "vi"), ("আমার দোকান", "bn"), ("ร้านกาแฟ", "th"), ("η σελίδα μου", "el"), ("내 가게 소개", "ko"),
                                ("a trip to São Paulo with the kids", "en"), ("the jalapeño recipe of my aunt", "en"), ("how to visit Zürich and Kraków with kids", "en")):
            self.assertEqual(guess_language(brief), language, brief)

    def test_a_brief_becomes_a_title(self):
        self.assertEqual(brief_title("Make me a landing page for a dog walking service in Leeds."), "A dog walking service in Leeds")
        self.assertEqual(brief_title("explain the water cycle to 10 year olds"), "The water cycle")
        self.assertEqual(brief_title("x" * 90), "")

    def test_numbers_are_read_the_way_people_write_them(self):
        for text, number in (("$4,860", 4860), ("1.240,5", 1240.5), ("1.240", 1240), ("12.5", 12.5), ("0.125", 0.125), ("12%", 12), ("−3", -3), ("۱۲۳٫۵", 123.5),
                             ("٬۱", 1), ("۴٬۸۶۰", 4860), ("7 hours", 7), ("none", None), (True, None), (None, None), (3, 3), ("1 240", 1240), ("1,240,000", 1240000)):
            self.assertEqual(read_number(text), number, text)

    def test_numbers_are_written_the_way_the_language_does(self):
        self.assertEqual(show_number(12345.5, "en"), "12,345.5")
        self.assertEqual(show_number(12345.5, "de"), "12.345,5")
        self.assertEqual(show_number(12345.5, "fa", True), "۱۲٬۳۴۵٫۵")
        self.assertEqual(show_number(-3, "en"), "−3")
        for value, shown in ((0.00012, "0.00012"), (0.0345, "0.035"), (-0.001, "−0.001"), (-1e-20, "0"), (0.1, "0.1"), (0.005, "0.005"), (99.999, "100"), (1.5, "1.5")):
            self.assertEqual(show_number(value, "en"), shown)
        self.assertEqual(show_number(1234.5, "en", places=2, marks=(".", ",")), "1.234,50")
        self.assertTrue(uses_native_digits("هفتهٔ ۲", "fa"))
        self.assertFalse(uses_native_digits("هفته 2 از 5", "fa"))
        self.assertFalse(uses_native_digits("week 2", "en"))

    def test_labels_fall_back_to_english(self):
        self.assertEqual(label("total", "fa-IR"), "جمع")
        self.assertEqual(label("total", "sw"), "Total")


class CarefulStartTests(unittest.TestCase):
    """A confident wrong start is worse than a plain one: a funeral once got smiling people and a free first visit."""

    def test_a_sad_occasion_gets_a_calm_page_of_its_own(self):
        for brief in ("Funeral service for my father", "obituary for my grandmother who ran a flower shop", "celebration of life for Tom, with music and cake",
                      "مراسم ختم پدربزرگم", "Pengebumian ayah saya", "Beerdigung meines Vaters", "velorio de mi abuela", "мой дедушка, похороны в пятницу"):
            content, match = starter.draft(brief)
            self.assertEqual((match.kind, match.sure, match.grave), ("memorial", True, True), brief)
            self.assertNotIn("picture", content, "a card of mourning has two twigs and no drawing")
            self.assertIn(content["look"]["color"], CALM_COLORS, brief)
            self.assertIn("[", content["title"], "the brief is no headline for this page")
        self.assertNotEqual(match_brief("Memorial Day sale").kind, "memorial")

    def test_a_grave_subject_starts_without_a_picture(self):
        for brief in ("a support group for people with cancer", "how to talk to teens about suicide", "refugee centre: free lessons and a warm meal"):
            content, match = starter.draft(brief)
            self.assertTrue(match.grave, brief)
            self.assertEqual(content.get("picture"), "none", brief)
            self.assertIn(content["look"]["color"], CALM_COLORS)

    def test_one_vague_word_is_a_guess_and_says_so(self):
        for brief, sure in (("moving service", False), ("our service", False), ("a dog walking service in Leeds", True), ("my bakery", True), ("coworking space", False)):
            self.assertEqual(match_brief(brief).sure, sure, brief)

    def test_the_example_fits_the_subject(self):
        for brief, name in (("my bakery in Porto", "business/place"), ("piano lessons for beginners", "business/lessons"), ("a dog walking service", "business/"),
                            ("wedding invitation for Sara and Tom", "invitation/wedding"), ("street party on our road", "invitation/event"), ("birthday party", "invitation/"),
                            ("birthday party with a concert", "invitation/"), ("lost cat, grey, near the station", "notice/lost"), ("no water on Thursday", "notice/"),
                            ("کافه‌ای کوچک در شیراز", "business/place"), ("دعوت عروسی", "invitation/wedding"), ("kelas gitar untuk kanak-kanak", "business/lessons"), ("kucing hilang", "notice/lost")):
            match = match_brief(brief)
            self.assertEqual(f"{match.kind}/{match.variant}", name, brief)

    def test_a_brief_too_long_for_a_headline_never_keeps_the_headline_of_the_example(self):
        brief = "a page for my small shop that repairs shoes and bags while people wait, near the central station, open every day"
        for language, blank in (("en", "[the main point in one line]"), ("fa", "[نکتهٔ اصلی در یک خط]"), ("tr", "[the main point in one line]")):
            content, _ = starter.draft(brief, None, language)
            self.assertEqual(content["title"], blank)
            self.assertIn(blank, starter.render_starter(content).blanks)

    def test_a_link_in_brackets_is_a_missing_fact(self):
        page = page_of(sections=[{"type": "contact", "title": "Hello", "button": {"label": "Write", "link": "[email]"}}, {"type": "links", "items": [["Shop", "[address of the shop]"]]},
                                 {"type": "text", "text": "See [our map]([link to the map])."}])
        self.assertEqual(set(page.blanks), {"[email]", "[address of the shop]", "[link to the map]"})
        self.assertIn('class="btn open"', page.html)
        self.assertEqual(page.notes, ())
        page = page_of(sections=[{"type": "contact", "title": "Hello", "button": {"label": "Write"}}])
        self.assertIn('"Write" has no "link", so it goes to the top', page.notes[0])


class ForgivingInputTests(unittest.TestCase):
    def test_other_names_and_short_forms_work(self):
        page = page_of(sections=[
            {"type": "FAQ", "title": "Q", "questions": [["Why?", "Because."]]},
            {"type": "pricing", "plans": [{"name": "Basic", "price": 5, "features": ["One"]}]},
            {"type": "schedule", "items": {"9:00": "Start", "10:00": "Coffee"}},
            {"type": "list", "items": "- one\n- two"},
            {"type": "chart", "data": {"Mon": 1, "Tue": "2"}},
        ])
        self.assertEqual(page.notes, ())
        for words in ("Because.", "Basic", "Coffee", "<li><i></i><span>two</span></li>"):
            self.assertIn(words, page.html)

    def test_plain_names_for_titles_prices_and_colours_work(self):
        page = page_of(page="business", picture="none", look={"color": "dark red"}, sections=[
            {"type": "prices", "heading": "What it costs", "items": [{"name": "Basic", "cost": "$12"}]},
            {"type": "menu", "menu": "Food", "headline": "Soups", "items": [{"name": "Lentil", "cost": "$5"}]}])
        self.assertEqual(page.notes, ())
        for words in ("What it costs</h2>", "$12", "Soups</h2>", "Lentil", "$5"):
            self.assertIn(words, page.html)
        self.assertEqual(resolve_color("green"), COLORS["forest"])

    def test_what_is_missing_is_said(self):
        page = page_of(sections=[{"type": "numbers", "items": [{"label": "Paid", "value": "$5"}, {"label": "Open", "value": ""}]},
                                 {"type": "chart", "kind": "line", "points": [["Jan", 4], ["Feb", None], ["Mar", 6]]}])
        self.assertIn('"Open" has no value, so its card is left out', page.notes[0])
        self.assertIn('no number for "Feb"', page.notes[1])
        self.assertNotIn(">Open<", page.html)
        self.assertIn("shown only under a picture", page_of(page="report", caption="A map").notes[0])

    def test_all_repairs_are_reported_together_with_their_place(self):
        with self.assertRaises(ValueError) as caught:
            page_of(sections=[{"type": "grph"}, {"type": "chart"}, {"type": "table", "columns": ["a"], "rows": [["1", "2"]]}, "text", {"type": "quiz", "items": [
                {"question": "?", "options": ["A", "B"], "answer": "C"}]}])
        message = str(caught.exception)
        self.assertIn('Did you mean "chart"?', message)
        for index in range(5):
            self.assertIn(f"sections[{index}]", message)

    def test_values_that_are_no_numbers_get_a_message_or_stay_as_written(self):
        for points, words in (([["Mon", [1, 2]], ["Tue", 2]], 'point 1 ("Mon") needs a number'), ([["Mon", 1], ["Tue", True]], 'point 2 ("Tue") needs a number'),
                              ([[False, 1], ["Tue", 2]], "point 1 must be a pair")):
            with self.assertRaisesRegex(ValueError, re.escape(words)):
                page_of(sections=[{"type": "chart", "points": points}])
        with self.assertRaisesRegex(ValueError, 'has no number for "This year"'):
            page_of(sections=[{"type": "chart", "kind": "line", "series": ["Last year", "This year"], "points": [["Mon", 1, None], ["Tue", 2, None]]}])
        page = page_of(sections=[{"type": "chart", "unit": "$", "points": [["Mon", 4], ["Tue", "-"], ["Wed", 6]]}])
        self.assertIn(">-<", page.html)

    def test_times_in_a_chart_get_a_recipe(self):
        with self.assertRaisesRegex(ValueError, '"7:30" is a time: write 7.5'):
            page_of(sections=[{"type": "chart", "points": [["Mon", "7:30"], ["Tue", "8:15"]]}])
        page = page_of(sections=[{"type": "chart", "points": [["Mon", "7h 30"], ["Tue", "8h"]]}])
        self.assertIn('"7h 30" is a time', " ".join(page.notes))

    def test_kind_is_another_name_for_page(self):
        self.assertEqual(starter.render_starter({"kind": "menu", "title": "Tea"}).html, starter.render_starter({"page": "menu", "title": "Tea"}).html)

    def test_nan_and_infinity_are_left_out_with_a_note(self):
        page = page_of(sections=[{"type": "chart", "points": [["Mon", 4], ["Tue", float("nan")], ["Wed", 6]]}, {"type": "big", "value": 5, "text": float("inf")}])
        self.assertEqual(len(page.notes), 2)
        self.assertIn("2 values are NaN, Infinity or too large", page.notes[0])
        self.assertIn('no number for "Tue"', page.notes[1])
        self.assertNotRegex(page.html, ">(nan|inf|None)<")

    def test_broken_content_never_ends_in_a_python_error(self):
        junk = [None, "", 0, -1, 1e30, True, [], {}, [[]], [None], "<b>x</b>", "[a](javascript:alert(1))", "[", "%", "-", {"title": {"a": 1}}, ["a", ["b"]]]
        rnd = random.Random(20261224)

        def spots(value):
            children = list(value.items()) if isinstance(value, dict) else list(enumerate(value)) if isinstance(value, list) else []
            return [(value, key) for key, _ in children] + [spot for _, child in children for spot in spots(child)]

        for kind in starter.KINDS:
            for _ in range(12):
                content = starter.draft("last week", kind, "en")[0]
                for _ in range(2):
                    holder, key = rnd.choice(spots(content))
                    holder[key] = deepcopy(rnd.choice(junk))
                try:
                    page = starter.render_starter(content)
                except ValueError:
                    continue
                self.assertNotIn('href="javascript:', page.html)

    def test_a_misspelled_field_and_a_dead_link_are_named(self):
        page = page_of(buttons=[{"label": "Write", "link": "#kontact"}], sections=[{"type": "contact", "title": "Hello", "butons": 1}])
        self.assertTrue(any('did you mean "buttons"' in note for note in page.notes), page.notes)
        self.assertTrue(any('"#kontact"' in note for note in page.notes))
        self.assertIn('href="#contact"', page.html)

    def test_the_page_kind_must_be_known(self):
        with self.assertRaisesRegex(ValueError, 'Did you mean "business"'):
            starter.render_starter({"page": "busines", "title": "x"})
        with self.assertRaisesRegex(ValueError, "title"):
            starter.render_starter({"page": "business"})

    def test_text_is_escaped_and_small_markup_works(self):
        page = page_of(title="<script>alert(1)</script>", text="**bold** [site](https://example.com) [price]")
        self.assertNotIn("<script", page.html)
        self.assertIn("<strong>bold</strong>", page.html)
        self.assertIn('<a href="https://example.com">site</a>', page.html)
        self.assertIn('<span class="todo">[price]</span>', page.html)
        self.assertEqual(page.blanks, ("[price]",))

    def test_unsafe_links_are_refused(self):
        for link in ("javascript:alert(1)", "data:text/html,x", " JavaScript:alert(1)", "vbscript:x"):
            with self.assertRaisesRegex(ValueError, "link this page cannot use"):
                page_of(buttons=[{"label": "x", "link": link}])

    def test_a_mail_address_or_phone_number_is_enough_for_a_link(self):
        html = page_of(sections=[{"type": "contact", "items": [["Mail", "me@example.com"], ["Phone", "+351 912 345 678"], ["Hours", "9 to 5"]]}]).html
        self.assertIn('href="mailto:me@example.com"', html)
        self.assertIn('href="tel:+351912345678"', html)
        self.assertNotIn(">9 to 5</a>", html)

    def test_an_unknown_drawing_or_a_missing_photo_becomes_a_pattern(self):
        for picture in ("unicorn", "me.jpg"):
            page = page_of(picture=picture)
            self.assertEqual(len(page.notes), 1)
            self.assertIn('class="art"', page.html)

    def test_a_photo_is_embedded(self):
        media = next((Path(starter.__file__).parent / "template_media").glob("*.jpg"))
        page = starter.render_starter({"page": "business", "title": "x", "picture": {"file": media.name, "alt": "A table"}, "sections": [{"type": "text", "text": "Words."}]}, media.parent)
        self.assertEqual(page.notes, ())
        self.assertRegex(page.html, r'<img class="photo" src="data:image/jpeg;base64,[^"]+" alt="A table" width="\d+" height="\d+">')


class NothingIsLostTests(unittest.TestCase):
    """What an author wrote is on the page, or a line says that it is not."""

    def shown(self, words, **values):
        page = section(**values)
        for word in words:
            self.assertIn(word, page.html)
        self.assertEqual(page.notes, ())
        return page

    def named(self, message, **values):
        page = section(**values)
        self.assertTrue(any(message in note for note in page.notes if note not in page.hints), page.notes)

    def test_two_fields_for_one_place(self):
        self.shown(["12 July, 14:20"], type="timeline", items=[{"date": "12 July", "time": "14:20", "title": "Vows"}])
        self.shown(["Monday, 9:15"], type="timeline", items=[{"day": "Monday", "time": "9:15", "title": "Maths"}])
        self.shown(["Saturday<br>3 pm"], type="facts", items=[{"label": "When", "value": "Saturday", "text": "3 pm"}])
        self.shown(["+3% · estimate only"], type="numbers", items=[{"label": "Rev", "value": "$10", "change": "+3%", "note": "estimate only"}])
        self.shown(["Ann", "Head baker"], type="people", items=[{"name": "Ann", "title": "Head baker"}])
        self.shown(["71%", "Water"], type="big", title="Water", value="71%", text="of the Earth")
        self.named('"details" is not shown, because "text" already stands there', type="cards", items=[{"title": "A", "text": "short", "details": "only by appointment"}])
        self.named('"fee" is not shown, because "price" already stands there', type="prices", items=[{"title": "A", "price": "$10", "fee": "$3"}])
        self.named('"points" is not shown', type="points", items=["a"], points=["b"])
        self.assertIn('"content" is not shown, because "sections"', page_of(content=[{"type": "text", "text": "More"}]).notes[0])
        self.assertIn('"subtitle" is not shown', page_of(text="One", subtitle="Two").notes[0])
        self.assertEqual(page_of(page="person", title="Ann Lee", text="One", subtitle="Nurse").notes, ())

    def test_lists_of_objects_keep_both_parts(self):
        self.shown(["<strong>Free delivery</strong>: over $30", "<strong>Open today?</strong> yes"], type="points", items=[{"title": "Free delivery", "text": "over $30"}, {"title": "Open today?", "text": "yes"}])
        self.named('"level" is not used here', type="tags", items=[{"name": "Python", "level": "expert"}])

    def test_buttons_are_drawn_or_named(self):
        self.shown(['href="https://a.co"'], type="text", text="We bake at five.", button=[{"label": "Go", "link": "https://a.co"}])
        self.named("the button must be an object", type="text", text="x", button=True)
        button = {"label": "Go", "link": "https://a.co"}
        self.assertIn("only the first three are shown", page_of(buttons=[button] * 5).notes[0])

    def test_an_empty_section_is_not_finished(self):
        for values in ({"type": "text", "title": "About us"}, {"type": "note", "tone": "danger"}, {"type": "quote", "name": "Ann"}, {"type": "contact", "title": "Answer us"}, {"type": "big", "text": "x"}):
            self.named("Example: {", **values)
        self.named('has no "answer"', type="questions", items=["Open on Sunday?", "Do you deliver?"])
        self.named('"Phone" has no value', type="facts", items=[["Phone", ""]])
        self.shown(["012-345 6789"], type="contact", title="Coming?", text="WhatsApp 012-345 6789")

    def test_a_dead_or_made_up_link_is_named(self):
        for link in ("#", "#top", "https://..", "https://...", "https://", "mailto:", "mailto:..", "tel:", "link", "N/A", "none", "https://yourwebsite.com", "https://example.com", "mailto:you@example.com", "https://your-link-here"):
            with self.subTest(link=link):
                self.named('"Order now" leads nowhere', type="text", text="x", button={"label": "Order now", "link": link})
        self.assertEqual(section(type="text", text="x", button={"label": "Order now", "link": "TODO"}).blanks, ("TODO",))
        self.assertEqual(section(type="text", text="x", button={"label": "Back to the top", "link": "#top"}).notes, ())
        self.assertEqual(section(type="text", id="prices", text="x", button={"label": "Prices", "link": "prices"}).notes, ())
        self.named('the link "#number" has no section', type="text", text="Call [phone](number)")
        # A bare address gets its https://, or the browser would look for a file next to the page.
        self.shown(['href="https://bakery-otley.co.uk/shop"'], type="text", text="x", button={"label": "Shop", "link": "bakery-otley.co.uk/shop"})

    def test_a_link_finds_a_section_by_the_name_the_reader_sees(self):
        page = page_of(buttons=[{"label": "Allergy", "link": "#allergy"}, {"label": "Who to call", "link": "#who-to-call"}], sections=[
            {"type": "note", "title": "Important", "menu": "Allergy", "text": "No nuts."}, {"type": "facts", "title": "Who to call", "items": [["Mum", "1"]]}])
        self.assertEqual(page.notes, ())
        self.assertIn('href="#note"', page.html)
        self.assertIn('href="#facts"', page.html)

    def test_html_and_markdown_become_plain_words(self):
        def words(text, **more):
            html = section(type="text", text=text, **more).html
            return re.search(r'<div class="text">(.*?)</div>', html)[1]
        self.assertEqual(words("# Heading\n- a\n- b\n*italic* __bold__"), '<p>Heading</p><ul class="bullets"><li><i></i><span>a</span></li><li><i></i><span>b</span></li></ul><p>italic <strong>bold</strong></p>')
        self.assertEqual(words("<b>Hello</b><br>new <a href='https://a.co/x'>link</a> &amp; more"), '<p><strong>Hello</strong><br>new <a href="https://a.co/x">link</a> &amp; more</p>')
        self.assertEqual(words("<p>One</p><p>Two <em>three</em></p>"), "<p>One</p><p>Two three</p>")
        for text in ("5 * 3 * 2", "a_file_name and _x", "#1 of 5", "The <b> tag makes words bold", "R&D at AT&T", "2 < 3"):
            self.assertEqual(words(text), "<p>" + escape(text) + "</p>")
        self.assertEqual(words("Write `<b>bold</b>` and `*x*`"), "<p>Write <code>&lt;b&gt;bold&lt;/b&gt;</code> and <code>*x*</code></p>")
        html = section(type="steps", items=["1. Mix", "Step 2: Bake", "3 eggs"]).html
        self.assertEqual(re.findall(r"inherit\">([^<]*)<", html), ["Mix", "Bake", "3 eggs"])
        self.assertIn("<span>Buy milk", section(type="checklist", items=["[ ] Buy milk"]).html)


class SectionTests(unittest.TestCase):
    def test_a_table_adds_up_its_column(self):
        def total(*cells):
            html = section(type="table", columns=["Work", "Amount"], sum="Amount", rows=[["a", cell] for cell in cells]).html
            return re.search(r'<tfoot.*?class="r">([^<]*)</td>', html)[1].replace("\u00a0", " ")
        self.assertEqual(total("$150", "$100", "$86"), "$336")
        self.assertEqual(total("$12.50", "$7.50"), "$20.00")
        self.assertEqual(total("$12.50", "$7.20"), "$19.70")
        self.assertEqual(total("120 kr", "30 kr"), "150 kr")
        self.assertEqual(total(3, 4), "7")

    def test_a_total_is_written_like_its_cells(self):
        def total(*cells, language="en"):
            html = page_of(language=language, sections=[dict(type="table", columns=["Work", "Amount"], sum="Amount", rows=[["a", cell] for cell in cells])]).html
            return re.search(r'<tfoot.*?class="r">([^<]*)</td>', html)[1].replace("\u00a0", " ")
        self.assertEqual(total("1.234,56 €", "87,10 €"), "1.321,66 €")
        self.assertEqual(total("$1,234.50", "$0.50", language="de"), "$1,235.00")
        self.assertEqual(total(0.00012, 0.00034), "0.00046")
        self.assertEqual(total("0.5 kg", "0.25 kg"), "0.75 kg")

    def test_a_wide_or_long_table_gets_the_whole_width_of_a_board(self):
        rows = [[index + 1, "Amir", 71, 64, 88, 90] for index in range(4)]
        points = {"type": "points", "title": "Next", "items": ["One", "Two", "Three", "Four"]}
        html = page_of(page="numbers", sections=[points, {"type": "table", "columns": ["No.", "Name", "a", "b", "c", "d"], "rows": rows}]).html
        self.assertNotIn('class="panel w', html)
        self.assertIn('<th scope="row" role="rowheader">Amir</th>', html, "a counting column does not name the row")
        html = page_of(page="numbers", sections=[points, {"type": "table", "columns": ["Name", "a"], "rows": [["Amir", 71], ["Bella", 64]]}]).html
        self.assertIn('class="panel w7"', html)

    def test_a_line_of_many_steps_runs_down_the_page(self):
        def shape(*titles):
            return re.search(r'<ol class="(flow[^"]*)"', section(type="diagram", items=[[title, "x"] for title in titles]).html)[1]
        self.assertEqual(shape("Order", "Pack", "Send"), "flow line")
        self.assertEqual(shape("One", "Two", "Three", "Four", "Five", "Six"), "flow")
        self.assertEqual(shape("Order", "Customers", "Warehouses", "Send", "Arrive"), "flow", "no word may be cut in two")

    def test_every_line_of_a_chart_can_be_told_apart(self):
        points = [["Jan", 5, 9, 14, 20], ["Feb", 6, 8, 15, 24]]
        html = section(type="chart", kind="line", series=["North", "South", "East", "West"], points=points).html
        self.assertEqual(len(set(re.findall(r'<path class="line ?[^"]*"[^>]*?(?= d=)', html))), 4)
        self.assertEqual(html.count('<span class="end'), 4)
        page = section(type="chart", series=list("ABCDE"), points=[["Jan", 1, 2, 3, 4, 5], ["Feb", 1, 2, 3, 4, 5]])
        self.assertIn("5 values per point", page.notes[0])

    def test_money_keeps_its_cents(self):
        html = section(type="chart", unit="$", points=[["Jan", 902.3], ["Feb", 41], ["Mar", 6834.5]]).html
        for shown in ("$902.30", "$41.00", "$6,834.50"):
            self.assertIn(shown, html)

    def test_a_total_with_an_unknown_amount_is_left_out(self):
        page = section(type="table", columns=["Work", "Amount"], sum="Amount", rows=[["a", "$5"], ["b", "[price]"]])
        self.assertNotIn("<tfoot", page.html)
        self.assertIn("total", page.notes[0])

    def test_shares_add_up_to_one_hundred(self):
        html = section(type="chart", kind="share", points=[["a", 214], ["b", 61], ["c", 37]]).html
        self.assertEqual(sum(int(value) for value in re.findall(r'class="pct">(\d+)%', html)), 100)

    def test_charts_carry_their_numbers_as_text(self):
        for kind in ("columns", "bars", "line"):
            html = section(type="chart", kind=kind, unit="$", points=[["Mon", 480], ["Tue", 1520], ["Wed", 610]]).html
            self.assertIn("$1,520", html)
            self.assertEqual("<table" in html, kind != "bars", kind)

    def test_negative_and_equal_values_are_drawn(self):
        for points in ([["a", -5], ["b", 10]], [["a", 0], ["b", 0]], [["a", 7], ["b", 7]], [["a", 0.001], ["b", 0.002]], [["a", 5_000_000], ["b", 1]]):
            for kind in ("columns", "bars", "line"):
                self.assertNotRegex(section(type="chart", kind=kind, points=points).html, r"\b(nan|inf)\b")

    def test_a_quiz_marks_the_right_answer_however_it_is_given(self):
        for answer in ("Mercury", "mercury", "B"):
            html = section(type="quiz", items=[{"question": "?", "options": ["Venus", "Mercury"], "answer": answer}]).html
            self.assertRegex(html, r'<label class=ok><input[^>]*><span>Mercury</span>')
        self.assertRegex(section(type="quiz", items=[{"question": "2 + 2?", "options": [3, 4], "answer": 4}]).html, r'<label class=ok><input[^>]*><span>4</span>')
        with self.assertRaisesRegex(ValueError, 'may count from 0 or from 1. Write the words of the right option: "Venus" or "Mercury"'):
            section(type="quiz", items=[{"question": "?", "options": ["Venus", "Mercury"], "answer": 1}])

    def test_a_table_says_a_state_in_words_and_colour(self):
        html = section(type="table", columns=["Topic", "State"], states={"Slow": "bad", "Fine": "good"}, rows=[["Pay", "Slow"], ["Ship", "Fine"]]).html
        self.assertRegex(html, r'<span class="chip bad"><svg.*?</svg>Slow</span>')

    def test_dates_are_not_aligned_like_amounts(self):
        html = section(type="table", columns=["Job", "By", "Cost"], rows=[["a", "2 June", "$5"], ["b", "14 June", "$12"]]).html
        self.assertIn('<td role="cell" data-label="By">2 June</td>', html)
        self.assertIn('<td role="cell" data-label="Cost" class="r">$5</td>', html)

    def test_persian_numbers_follow_the_words(self):
        content = {"page": "numbers", "language": "fa", "title": "هفتهٔ ۱۲", "sections": [{"type": "chart", "points": [["شنبه", 1480], ["یکشنبه", 520]]}]}
        self.assertIn("۱٬۴۸۰", starter.render_starter(content).html)

    def test_sections_of_one_type_get_their_own_address(self):
        html = page_of(sections=[{"type": "menu", "items": [["a", 1]]}, {"type": "menu", "items": [["b", 2]]}]).html
        self.assertIn('id="menu"', html)
        self.assertIn('id="menu-2"', html)


class ArithmeticTests(unittest.TestCase):
    """The page works out totals and shares, because a small model gets them wrong or leaves them out."""

    def sums(self, **values):
        page = section(type="chart", total=True, **values)
        return re.findall(r"<dt>([^<]*)</dt><dd>([^<]*)</dd>", page.html), page.notes

    def test_a_chart_adds_its_total_average_and_best_share(self):
        week = [["Mon", 410], ["Tue", 395], ["Wed", 520], ["Thu", 480], ["Fri", 760], ["Sat", 1130], ["Sun", 640]]
        for kind in ("columns", "bars", "line"):
            self.assertEqual(self.sums(kind=kind, unit="€", points=week), ([("Total", "€4,335"), ("Average", "€619")], ()))
            self.assertEqual(self.sums(kind=kind, unit="€", points=week, highlight="Sat")[0][2:], [("Sat / Total", "26%")], "the share of a point only if the author names it")
        self.assertEqual(self.sums(points=[["Mon", 1.5], ["Tue", "2.25"]])[0], [("Total", "3.75"), ("Average", "1.88")])
        self.assertEqual(self.sums(points=[["Rent", 1.5], ["Food", "2.25"]])[0], [("Total", "3.75")], "nobody needs the average of rent and food")

    def test_a_total_that_would_be_wrong_is_left_out_and_said(self):
        for points, unit, word in (([["a", 40], ["b", 60]], "%", "percentages"), ([["a", "40%"], ["b", "60%"]], "", "percentages"),
                                   ([["a", 4], ["b", "[number]"]], "", "every point"), ([["a", 4], ["b", -6]], "", "below zero")):
            sums, notes = self.sums(points=points, unit=unit)
            self.assertEqual(sums, [])
            self.assertTrue(any(word in note for note in notes), notes)

    def test_without_the_field_nothing_is_added(self):
        self.assertNotIn('class="sums"', section(type="chart", points=[["a", 1], ["b", 2]]).html)


def total_of(*cells, **values):
    html = page_of(sections=[dict(type="table", columns=["Work", "Amount"], sum="Amount", rows=[["a", cell] for cell in cells])], **values).html
    found = re.search(r'<tfoot.*?class="r">(.*?)</td>', html)
    return found and re.sub("<[^>]+>", "", found[1]).replace("\u00a0", " ")       # no line breaks inside an amount


class CarefulArithmeticTests(unittest.TestCase):
    """Each of these once gave a wrong figure on a finished page."""

    def test_an_amount_below_zero_is_subtracted(self):
        for cells, total in ((("$500", "-$120"), "$380"), (("$500", "−$120"), "$380"), (("$500", "($50)"), "$450"), (("-$50", "-$20"), "−$70"),
                             (("$20 (paid)", "$30"), "$50"), (("5 (2 pcs)", "4 (1 pc)"), "9"), (("1 box", "3 boxes"), "4 boxes")):
            with self.subTest(cells=cells):
                self.assertEqual(total_of(*cells), total)

    def test_different_units_are_never_added_or_drawn_together(self):
        for cells in (("$1.2M", "$850K"), ("$100", "€100"), ("500 g", "3 kg"), ("$1.2M", "$900"), ("10%", "5%")):
            with self.subTest(cells=cells):
                self.assertIsNone(total_of(*cells))
        with self.assertRaisesRegex(ValueError, "mixes units or sizes"):
            section(type="chart", points=[["a", "$1.2M"], ["b", "$850K"]])
        self.assertEqual(total_of("3 boxes", "1 box"), "4 boxes")
        self.assertEqual(total_of("$20", "30"), "$50")
        self.assertEqual(section(type="chart", points=[["a", "12 people"], ["b", "1 person"]]).notes, ())

    def test_a_time_a_fraction_or_a_date_is_not_a_plain_number(self):
        for value in ("7:30", "1 1/2", "5 3/4", "2026-03-14", "2 h 30 min", "½", "2-3 days", "$10-15", "12 of 20", "2 x $5", "1 kg 500 g", "5'11\"", "+60 12-345 6789", "4,860 vs 4,200",
                      "۲ میلیون و ۳۰۰ هزار"):
            self.assertIsNone(read_number(value), value)
        for value, number in (("$5/month", 5), ("100 (was 80)", 100), ("12 kg CO2", 12), ("50+", 50), ("minus 8", -8), ("$(120)", -120), ("(20 USD)", -20), ("\u201120", -20), ("(3 boxes)", 3), ("(120)", -120), ("-3%", -3), ("CHF 1'250", 1250), (".5 kg", 0.5)):
            self.assertEqual(read_number(value), number, value)
        self.assertIsNone(total_of("7:30", "8:15"))

    def test_the_column_says_what_a_point_means(self):
        for cells, language, total in ((("0.750 KD", "0.250 KD"), "en", "1.000 KD"), (("1.250 kg", "0.750 kg"), "en", "2.000 kg"), (("1,250 kg", "0,750 kg"), "de", "2,000 kg"),
                                       (("Rp 15.000", "Rp 20.000"), "en", "Rp 35.000"), (("15.000 €", "20.000 €"), "it", "35.000 €"), (("1.250.000 đ", "20.000 đ"), "vi", "1.270.000 đ"),
                                       (("1,250 €", "20 €"), "fr", "1,270 €"), (("$12.50", "$540"), "en", "$552.50"), (("$0.5", "$1"), "en", "$1.50")):
            with self.subTest(cells=cells):
                self.assertEqual(total_of(*cells, language=language), total)

    def test_a_total_is_not_added_to_itself(self):
        for name, language in (("Total", "en"), ("Subtotal", "en"), ("Total (incl. VAT)", "en"), ("جمع", "fa"), ("Jumlah", "ms")):
            page = page_of(language=language, sections=[{"type": "table", "columns": ["", "Amount"], "sum": "Amount", "rows": [["a", 5], ["b", 6], [name, 11]]}])
            self.assertNotIn("<tfoot", page.html, name)
            self.assertIn("is itself a total", page.notes[0])
        self.assertIn("is itself a total", section(type="chart", total=True, points=[["a", 5], ["b", 6], ["Total", 11]]).notes[0])
        self.assertIn("<tfoot", section(type="table", columns=["", "Amount"], sum="Amount", rows=[["a", 5], ["Totally new roof", 6]]).html)

    def test_a_negative_value_never_looks_like_a_positive_one(self):
        for kind in ("bars", "before-after"):
            points = [["Jan", -50, 20], ["Feb", 50, 10]] if kind == "before-after" else [["Jan", -50], ["Feb", 50]]
            self.assertIn('<i class="down">', section(type="chart", kind=kind, series=["A", "B"], points=points).html, kind)
        page = section(type="table", columns=["Month", "Profit"], bar="Profit", rows=[["Jan", -50], ["Feb", 50]])
        self.assertNotIn('class="meter"', page.html)
        self.assertIn('"bar" is left out', page.notes[0])

    def test_progress_needs_a_goal_or_a_percentage(self):
        def percent(*point):
            return re.search(r"</b><b>([^<]*)</b>", section(type="chart", kind="progress", points=[["Read", *point]]).html)[1]
        self.assertEqual([percent(68), percent("96.5%"), percent(998, 1000), percent(1000, 1000), percent(3400, 5000)], ["68%", "96.5%", "99%", "100%", "68%"])
        with self.assertRaisesRegex(ValueError, "needs a value and a goal"):
            percent(3400)
        self.assertIn(">50%<", section(type="chart", kind="progress", points=[{"label": "Raised", "value": 50, "target": 100}]).html)

    def test_the_percentages_of_the_author_stay(self):
        html = section(type="chart", kind="share", unit="%", points=[["a", 33.4], ["b", 33.3], ["c", 33.3]]).html
        self.assertEqual(re.findall(r'class="pct">([^<]*)<', html), ["33.4%", "33.3%", "33.3%"])
        page = section(type="chart", kind="share", unit="%", points=[["Tea", 70], ["Coffee", 50]])
        self.assertIn("do not add up to 100", page.notes[0])
        self.assertIn('class="val">70%<', page.html)

    def test_a_missing_value_keeps_its_place(self):
        html = section(type="chart", kind="columns", series=["Last year", "This year"], points=[["Q1", 4, 5], ["Q2", 6]]).html
        slot = html.split('<div class="slot">')[2]
        self.assertTrue(slot.startswith('<b class="quiet-fill"'))
        html = section(type="chart", kind="line", points=[["Mon", 5], ["Tue", None], ["Wed", 3], ["Thu", None], ["Fri", 4]]).html
        self.assertGreaterEqual(html.count('class="dot'), 3)

    def test_small_numbers_do_not_become_zero(self):
        html = section(type="chart", kind="line", points=[["a", 1.001], ["b", 1.002], ["c", 1.004]]).html
        ticks = re.findall(r"<span[^>]*>([^<]*)</span>", re.search(r'<div class="ticks".*?</div>', html)[0])
        self.assertEqual(len(ticks), len(set(ticks)), ticks)
        self.assertIn("1.004", html)

    def test_a_year_is_not_an_amount(self):
        html = section(type="table", columns=["", 2023, 2024], rows=[["Visitors", 1500, 2000], ["Members", 900, 950]]).html
        self.assertIn(">2023</th>", html)
        self.assertIn(">2,000</td>", html)
        self.assertIn(">2019<", section(type="timeline", items=[[2019, "Opened"]]).html)
        self.assertIn(">1998</td>", section(type="table", columns=["Shop", "Since"], rows=[["A", 1998], ["B", 2004]]).html)
        self.assertIn(">20260114<", section(type="facts", items=[["Invoice", 20260114]]).html)

    def test_the_arrow_follows_the_words(self):
        for change, trend, arrow in (("Decreased 12%", "good", "down"), ("–5%", "bad", "down"), ("Up 4%, still below target", "good", "up"), ("5%", "down", "down"),
                                     ("8% higher", "down", "up"), ("12% fewer complaints", "up", "down"), ("reduced by 3", "good", "down")):
            page = section(type="numbers", items=[{"label": "a", "value": "1", "change": change, "trend": trend}])
            shown = re.search(r'<dd class="change[^>]*>(<svg.*?</svg>)', page.html)[1]
            self.assertEqual(shown, icon_svg(f"arrow-{arrow}"), change)
        self.assertIn('class="hide">Warning: <', section(type="numbers", items=[{"label": "a", "value": "1", "change": "up 2", "trend": "bad"}]).html)

    def test_rows_may_be_objects(self):
        def cells(**values):
            page = section(type="table", **values)
            return re.findall(r'<t[hd] (?:scope="row" )?role="(?:rowheader|cell)"[^>]*>(.*?)</t[hd]>', page.html), page.notes
        self.assertEqual(cells(columns=["Item", "Sold"], rows=[{"item": "Rye", "SOLD": 14}]), (["Rye", "14"], ()))
        self.assertEqual(cells(columns=[{"key": "name", "label": "Item"}, {"key": "qty", "label": "Sold"}], rows=[{"name": "Rye", "qty": 14}])[0], ["Rye", "14"])
        self.assertEqual(cells(rows=[{"Item": "Rye"}, {"Item": "Bun", "State": "Sold out"}])[0], ["Rye", "", "Bun", "Sold out"])
        self.assertIn('also have "id"', cells(columns=["Item"], rows=[{"item": "Rye", "id": 7}])[1][0])
        with self.assertRaisesRegex(ValueError, 'has the column "Price", but no row has that key. The rows have item, cost'):
            cells(columns=["Item", "Price"], rows=[{"item": "Rye", "cost": 4}])


class NothingLostTests(unittest.TestCase):
    """What an author wrote stands on the page, or a line names it."""

    def page(self, kind="notice", language="en", title="A plain title", **content):
        return starter.render_starter({"page": kind, "language": language, "title": title, "picture": "none", **content})

    def shown(self, page):
        body = page.html.split("<body>")[1]
        return re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", body)))

    def test_a_chart_that_lost_its_thousands_is_named(self):
        table = {"type": "table", "columns": ["Pos", "Jumlah"], "rows": [["Lampu", 420000], ["Santunan", "Rp300.000"], ["Kerja bakti", 275000]]}
        chart = {"type": "chart", "kind": "share", "points": [["Lampu", 420], ["Santunan", 300], ["Kerja bakti", 275]]}
        page = self.page("numbers", "id", sections=[chart, table])
        self.assertTrue(any("(chart)" in note and "420.000" in note for note in page.notes), page.notes)
        for change in ({"unit": "ribu"}, {"text": "Dalam ribu rupiah"}, {"points": [["Lampu", 420000], ["Santunan", 300000], ["Kerja bakti", 275000]]},
                       {"points": [["Lampu", 41], ["Santunan", 30], ["Kerja bakti", 29]]}):
            with self.subTest(change=change):
                self.assertEqual([note for note in self.page("numbers", "id", sections=[{**chart, **change}, table]).notes if "another section" in note], [])

    def test_opening_hours_are_no_phone_number(self):
        page = self.page(language="fa", sections=[{"type": "facts", "items": [["شنبه", "9:00-17:00"], ["تلفن", "021-1234-5678"]]}])
        self.assertIn("9:00-17:00", page.html)
        self.assertIn('<bdi dir="ltr">021-1234-5678</bdi>', page.html)

    def test_more_values_than_fields_are_joined(self):
        for kind, item, said in (("facts", ["When", "Saturday 14 March", "3 pm"], "Saturday 14 March, 3 pm"), ("timeline", ["9:00", "Doors open", "Coffee", "Room 12"], "Coffee, Room 12"),
                                 ("contact", ["Phone", "+44 20 7946 0958", "ask for Rosa"], "ask for Rosa"), ("cards", ["Haircut", "Wash and cut", "$30"], "Wash and cut, $30"),
                                 ("menu", ["Soup", "$4", "with bread", "vegan"], "with bread, vegan")):
            with self.subTest(kind=kind):
                page = self.page(sections=[{"type": kind, "title": "Here", "items": [item]}])
                self.assertIn(said, self.shown(page))
                self.assertEqual(page.notes, page.hints)

    def test_a_value_written_as_an_object_is_shown_or_named(self):
        page = self.page(sections=[{"type": "facts", "items": [{"label": "Where", "value": {"name": "Hall", "address": "12 Mill Lane"}}]}])
        self.assertTrue(any("12 Mill Lane" in note and "not on the page" in note for note in page.notes))
        page = self.page(sections=[{"type": "prices", "items": [{"title": "Cut", "price": {"amount": 12, "currency": "USD"}, "features": {"Storage": "10 GB", "Users": 5}}]}])
        for words in ("12 USD", "Storage: 10 GB", "Users: 5"):
            self.assertIn(words, self.shown(page))
        page = self.page(sections=[{"type": "menu", "items": {"Soup": "$4", "Pie": {"price": "$5", "text": "apple"}}}])
        for words in ("Soup", "$4", "Pie", "$5", "apple"):
            self.assertIn(words, self.shown(page))
        self.assertTrue(any("Part one" in note for note in self.page(sections=[{"type": "text", "text": [{"title": "Part one", "text": "We began small."}]}]).notes))
        self.assertIn("kept words", self.shown(self.page(text={"main": "kept words"})))

    def test_other_parts_that_were_dropped_in_silence(self):
        page = self.page(sections=[{"type": "quote", "items": ["Great bread!", "Lovely staff"]}])
        self.assertIn("Great bread!", page.html)
        self.assertIn("Lovely staff", page.html)
        self.assertIn("Customer since 2019", self.page(sections=[{"type": "quote", "text": "Great bread!", "role": "Customer since 2019"}]).html)
        chart = {"type": "chart", "title": "Sales", "points": [["Mon", 3], ["Tue", 4], {"label": "Fri", "value": 890, "note": "heavy rain"}], "note": ["Source: till", "No data on Monday"]}
        page = self.page("numbers", sections=[chart])
        self.assertIn("Source: till", page.html)
        self.assertTrue(any("heavy rain" in note for note in page.notes))

    def test_a_name_a_date_and_a_description_have_a_place_on_every_kind(self):
        for kind in starter.KINDS:
            with self.subTest(kind=kind):
                page = self.page(kind, site={"name": "Green Street School", "date": "Friday 12 May"}, description="We bake bread every morning.",
                                 sections=[{"type": "text", "text": "The office stays closed."}])
                for words in ("Green Street School", "Friday 12 May", "We bake bread every morning."):
                    self.assertIn(words, self.shown(page))

    def test_ranges_and_sums_keep_their_first_number(self):
        page = self.page("recipe", sections=[{"type": "steps", "items": ["1 - 2 cups of flour go into the bowl", "2 - 3 minutes of stirring", "3 - Bake it"]},
                                             {"type": "quiz", "items": [{"question": "1 - 1 = ?", "options": ["0", "2"], "answer": "0"}]}])
        for words in ("1 - 2 cups of flour", "2 - 3 minutes", "1 - 1 = ?"):
            self.assertIn(words, self.shown(page))
        self.assertNotIn("3 - Bake", self.shown(page))

    def test_only_a_total_is_a_total(self):
        page = self.page("invoice", sections=[{"type": "table", "columns": ["Work", "Amount"], "rows": [["Total body massage", 60], ["Manicure", 25], ["Pedicure", 30]], "sum": "Amount"}])
        self.assertIn(">115</td>", page.html)
        page = self.page("invoice", sections=[{"type": "table", "columns": ["Work", "Amount"], "rows": [["Paint", 60], ["Total for paint", 60], ["Tape", 5]], "sum": "Amount"}])
        self.assertIn(">65</td>", page.html)
        page = self.page("numbers", sections=[{"type": "chart", "kind": "share", "points": [["Total cereal", 40], ["Milk", 35], ["Bread", 25]]}])
        self.assertIn("Total cereal", page.html)
        self.assertIn(">40%<", page.html)

    def test_a_bar_of_kilometres_is_no_percentage(self):
        with self.assertRaisesRegex(ValueError, "needs a value and a goal"):
            self.page("numbers", sections=[{"type": "chart", "kind": "progress", "unit": "km", "points": [["Run", 45]]}])

    def test_phone_links_dial(self):
        for given, wanted in (("112", "tel:112"), ("+44 (0)20 7946 0958", "tel:+442079460958"), ("+49 (0)30 123456", "tel:+4930123456"), ("030/123456", "tel:030123456"), ("(020) 7946 0958", "tel:02079460958")):
            with self.subTest(given=given):
                page = self.page(buttons=[{"label": "Call us", "link": given}])
                self.assertIn(f'href="{wanted}"', page.html)
        self.assertTrue(any("1-800-FLOWERS" in note for note in self.page(buttons=[{"label": "Call us", "link": "1-800-FLOWERS"}]).notes))

    def test_cleaning_changes_no_meaning(self):
        page = self.page(sections=[{"type": "points", "items": "-5 °C at night\n12 °C by day\n- **Flour** 200 g"}, {"type": "facts", "items": [["# of guests", "40"]]},
                                   {"type": "text", "text": "See https://x.com/_next_/b. Python calls __init__ first, [here](https://x.com/_next_/a) and __now__."}])
        for words in ("-5 °C at night", "# of guests", "https://x.com/_next_/b", "__init__", "Flour"):
            self.assertIn(words, self.shown(page))
        self.assertIn('href="https://x.com/_next_/a"', page.html)
        self.assertIn("<strong>now</strong>", page.html)
        self.assertNotIn("**", page.html)

    def test_thousands_with_a_point_next_to_small_amounts(self):
        page = self.page("numbers", sections=[{"type": "chart", "points": [["Fri", "890 $"], ["Sat", "1.120 $"], ["Sun", "600 $"]], "total": True}])
        self.assertRegex(self.shown(page), r"2[,.]610")
        self.assertEqual(read_number("20-"), -20)
        self.assertEqual(read_number("20,-"), read_number("20"))

    def test_whatever_is_marked_as_missing_is_asked_for(self):
        page = self.page(sections=[{"type": "table", "columns": ["type", "price"], "rows": [{"type": "[room type]", "price": "$10"}]}, {"type": "facts", "items": {"[day]": "9 to 5"}}])
        self.assertIn("[room type]", page.blanks)
        self.assertIn("[day]", page.blanks)

    def test_boxes_to_tick(self):
        page = self.page("person", sections=[{"type": "points", "items": ["[X] years of experience in nursing"]}, {"type": "checklist", "items": ["[x] Paid", "[ ] Not done", "- [x] Sent"]}])
        self.assertIn("[X]", page.blanks)
        self.assertEqual(page.html.count("checked>"), 2)
        self.assertEqual(page.notes, ())
        self.assertNotIn("[x]", page.html)
        self.assertNotIn("[ ]", page.html)

    def test_example_text_without_its_full_stop_is_example_text(self):
        def bare(value):
            if isinstance(value, dict):
                return {key: bare(part) for key, part in value.items()}
            if isinstance(value, list):
                return [bare(part) for part in value]
            return value.rstrip(".") if isinstance(value, str) and len(value) >= 36 else value
        for name in starter.EXAMPLES:
            with self.subTest(name=name):
                content = bare(starter.example(name))
                self.assertGreaterEqual(len(starter.open_points(content)[1]), len(starter.open_points(starter.example(name))[1]))

    def test_example_figures_under_new_names_are_named(self):
        rows = [["Monday", 480], ["Tue", 520], ["Wed", 610], ["Thu", 640], ["Fri", 890], ["Sat", 1120], ["Sun", 600]]
        content = {"page": "numbers", "language": "en", "title": "My week", "sections": [{"type": "chart", "title": "Own title", "points": rows}]}
        self.assertEqual(starter.open_points(content)[1], ("sections[0].points",))
        content["sections"][0]["points"] = [[name, value + 13] for name, value in rows]
        self.assertEqual(starter.open_points(content)[1], ())

    def test_real_addresses_are_not_called_made_up(self):
        for link in ("https://www.gov.uk/register-your-company", "https://www.facebook.com/business/claim-your-page", "https://my-link.com", "no-name@rosas.com", "my-name@gmail.com", "https://yourself.com", "https://nameless.com/a"):
            with self.subTest(link=link):
                self.assertEqual(self.page("links", sections=[{"type": "links", "items": [{"title": "Register", "link": link}]}]).notes, ())
        for link in ("https://example.com", "you@gmail.com", "https://your-shop.com/a", "https://instagram.com/yourname", "https://www.yourwebsite.com", "hello@yourdomain.com", "info@example.org", "https://t.me/@your_channel"):
            with self.subTest(link=link):
                self.assertTrue(self.page("links", sections=[{"type": "links", "items": [{"title": "Register", "link": link}]}]).notes)

    def test_a_line_that_starts_later_may_stay_so(self):
        page = self.page("numbers", sections=[{"type": "chart", "kind": "line", "series": ["Shop", "Online"], "points": [["2019", 5, None], ["2020", 6, None], ["2021", 7, 3], ["2022", 8, 4]]}])
        self.assertEqual(page.notes, page.hints)
        page = self.page("numbers", sections=[{"type": "chart", "points": [["Mon", "7:30"], ["Tue", 8], ["Wed", 9]]}])
        self.assertNotEqual(page.notes, page.hints)

    def test_html_and_markdown_become_text_or_a_line(self):
        page = self.page("explainer", sections=[{"type": "text", "text": "Water is H<sub>2</sub>O, 5 m<sup>2</sup>, <s>$20</s> $15. See [Rome](https://en.wikipedia.org/wiki/Rome_(city)) or [call us](+44 20 7946 0958), <rosa@rosas.com>. <h2>Intro</h2><p>Hello</p>"}])
        for words in ("H₂O", "5 m²", "<s>$20</s>", 'href="https://en.wikipedia.org/wiki/Rome_(city)"', 'href="tel:+442079460958"', 'href="mailto:rosa@rosas.com"'):
            self.assertIn(words, page.html)
        self.assertNotIn("IntroHello", page.html)
        self.assertEqual(page.notes, page.hints)
        for raw in ("<table><tr><td>1</td></tr></table>", "<hr>", "![a cat](cat.jpg)"):
            with self.subTest(raw=raw):
                self.assertTrue(any("is code" in note for note in self.page(sections=[{"type": "text", "text": "Look: " + raw}]).notes))
        self.assertEqual(self.page(sections=[{"type": "text", "text": "Write `<hr>` for a line."}]).notes, ())

    def test_a_field_written_twice_in_python_is_refused_too(self):
        with self.assertRaisesRegex(ValueError, "twice in one object"):
            starter._parse("{'page':'notice','title':'First title','title':'Second title','sections':[]}", "x")


class FormTests(unittest.TestCase):
    """Five kinds have a first screen of their own: quiz, menu, trip, plan and invoice."""

    def page(self, kind, language="en", change=None, **fields):
        content = starter.example(kind, language)
        content.update(fields)
        if change:
            change(content)
        content["page"] = kind
        return starter.render_starter(content).html

    def test_an_invoice_shows_its_total_beside_the_title(self):
        html = self.page("invoice")
        self.assertRegex(html, r'<dl class="sumup"><div><dt>Total</dt><dd class="num">\$336</dd>')
        self.assertLess(html.index('class="sumup"'), html.index("<table"))

        def rupiah(content):
            content["sections"][1]["rows"] = [["Roof", 1, "Rp 98.000.000", "Rp 98.000.000"], ["Door", 2, "Rp 1.250.000", "Rp 2.500.000"]]
        self.assertIn('<dd class="num long">Rp\u00a0100.500.000</dd>', self.page("invoice", change=rupiah))

    def test_the_day_to_pay_by_stands_under_the_total(self):
        html = self.page("invoice")
        self.assertRegex(html, r'<dd class="num">\$336</dd><dd class="fine">Please pay by <span class="todo">\[date\]</span>\.</dd>')
        self.assertEqual(html.count("Please pay by"), 1)

    def test_an_invoice_without_amounts_has_no_total_box(self):
        def empty(content):
            content["sections"][1]["rows"] = [["Roof", "[hours]", "[price]", "[amount]"]]
        self.assertNotIn('class="sumup"', self.page("invoice", change=empty))

    def test_a_plan_counts_what_is_done(self):
        self.assertIn('<span class="num" dir="ltr">1 / 4</span>', self.page("plan"))
        self.assertIn('<span class="num">۱ از ۴</span>', self.page("plan", "fa"))        # ۱/۴ can be read as 1.4

        def all_done(content):
            content["sections"][0]["rows"] = [[*row[:3], "Done"] for row in content["sections"][0]["rows"]]
        self.assertIn("--part:100%", self.page("plan", change=all_done))

        def no_states(content):
            content["sections"][0].pop("states")
        self.assertNotIn('class="sumup"', self.page("plan", change=no_states))

    def test_a_picture_and_the_sum_do_not_share_the_first_screen(self):
        html = self.page("invoice", picture="tools")
        self.assertIn("<figure>", html)
        self.assertNotIn('class="sumup"', html)

    def test_only_questions_reach_into_the_colour_of_a_quiz(self):
        plain = self.page("quiz")
        self.assertIn('<section class="over"', plain)
        self.assertIn("wrap hero low", plain)
        for change in (lambda content: content["sections"][0].update(title="Ready?"),
                       lambda content: content["sections"].insert(0, {"type": "text", "text": "Read this first."}),
                       lambda content: content.update(sections=[])):
            html = self.page("quiz", change=change)
            self.assertNotIn('class="over"', html)
            self.assertNotIn("wrap hero low", html)

    def test_the_facts_of_a_trip_are_the_stub_of_its_ticket(self):
        html = self.page("trip")
        ticket = html[html.index('<div class="wrap ticket">'):html.index("Day by day")]
        self.assertIn('class="facts', ticket)
        self.assertEqual(html.count("[hotel or address]"), 1)

        def later(content):
            content["sections"].append(content["sections"].pop(0))
        html = self.page("trip", change=later)
        self.assertEqual(html.count("[hotel or address]"), 1)
        self.assertLess(html.index("Day by day"), html.index("[hotel or address]"))
        self.assertIn('<div class="wrap ticket">', self.page("trip", sections=[]))

    def test_a_menu_is_a_printed_card(self):
        html = self.page("menu", site={"name": "Corner Café"})
        self.assertEqual(html.count('<div class="carte">'), 1)
        self.assertTrue(html.rstrip().endswith("</main></div>\n</body>\n</html>"), "the name at the top is enough")

    def test_no_short_word_stands_alone_at_the_end_of_a_headline(self):
        for title, kept in (("3 postes supprimés à l'atelier", "à\u00a0l&#x27;atelier"), ("نان و شیرینی", "و\u00a0شیرینی"), ("Rent a bike", "a\u00a0bike")):
            with self.subTest(title=title):
                self.assertIn(kept, self.page("notice", title=title, picture="none"))
        self.assertIn("Questions\u00a0?", self.page("notice", title="Questions ?", picture="none"))

    def test_paper_names_an_address_once(self):
        contact = {"type": "contact", "title": "Call us", "button": {"label": "Call", "link": "tel:+442079460958"}}
        alone = self.page("notice", sections=[contact])
        self.assertIn(" data-to=", alone)
        twice = self.page("notice", sections=[{**contact, "items": [["Phone", "+442079460958"]]}])
        self.assertNotIn(" data-to=", twice)


class HardInputTests(unittest.TestCase):
    """Found by a reviewer who tried to break the page: endless loops, slow texts, clashing ids and unreadable cards."""

    def page(self, *sections, kind="notice", language="en", title="A plain title", **content):
        return starter.render_starter({"page": kind, "language": language, "title": title, "picture": "none", "sections": list(sections), **content})

    def text(self, page):
        return re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", page.html.split("<body>")[1])))

    def test_a_line_with_almost_equal_values_ends(self):
        for values in ((36.6, 36.60000000000001, 36.6), (0.3, 0.30000000000000004, 0.3), (1e16, 1e16 + 2, 1e16), (-5.1, -5.1, -5.100000000000001), (1e-300, 2e-300, 3e-300)):
            with self.subTest(values=values):
                html = self.page({"type": "chart", "kind": "line", "points": [[f"Day {index}", value] for index, value in enumerate(values)]}).html
                self.assertLess(html.count('class="rule"'), 12)

    def test_a_number_beyond_every_page_is_named(self):
        for value in (10 ** 400, 1e308, float("inf")):
            with self.subTest(value=str(value)[:8]), self.assertRaisesRegex(ValueError, "too large to be shown"):
                self.page({"type": "chart", "points": [["a", value], ["b", -1e308]]})
        page = self.page({"type": "table", "columns": ["a", "b"], "rows": [["x", "9" * 400], ["y", "2"]], "sum": "b"})
        self.assertTrue(any("total" in note for note in page.notes))

    def test_long_runs_of_blanks_take_no_time_and_a_book_is_refused(self):
        began = time.perf_counter()
        for text in ("&" + " " * 100_000 + "x", "a" + "\n" * 100_000 + "x", "a" + " \n" * 50_000 + "x"):
            page = self.page({"type": "text", "text": text}, {"type": "table", "columns": ["a", "b"], "rows": [[text, text]]}, title=text)
            self.assertLess(len(page.html), 60_000)
        self.assertLess(time.perf_counter() - began, 5)
        with self.assertRaisesRegex(ValueError, "Use at most 20,000 in one text"):
            self.page({"type": "text", "text": "word " * 5_000})

    def test_half_an_emoji_and_old_line_ends_do_no_harm(self):
        page = self.page({"type": "text", "text": "a\rb"}, title="Hello \ud83d")
        page.html.encode("utf-8")
        self.assertNotIn("\r", page.html)

    def test_every_id_stands_once(self):
        cycle = {"type": "diagram", "shape": "cycle", "items": [["a", "b"], ["c", "d"], ["e", "f"]]}
        cards = {"type": "cards", "items": [["a", "b"]]}
        html = self.page({**cards, "id": "cards"}, cards, {**cards, "id": "cards-2"}, {"type": "text", "id": "top", "text": "x"}, {"type": "text", "id": "main", "text": "x"},
                         {"type": "note", "id": "tip", "text": "x"}, cycle, cycle).html
        ids = re.findall(r' id="([^"]+)"', html)
        self.assertEqual(sorted(ids), sorted(set(ids)))
        for target in re.findall(r"url\(#([^)]+)\)", html):
            self.assertIn(target, ids)

    def test_markdown_inside_markdown_works(self):
        page = self.page({"type": "text", "text": "**[Call us](https://a.de)** or [**Write**](mailto:me@a.de), and **[phone]** ~~[old](https://b.de)~~"})
        self.assertIn('<strong><a href="https://a.de">Call us</a></strong>', page.html)
        self.assertIn('<a data-at="me@a.de" href="mailto:me@a.de"><strong>Write</strong></a>', page.html)
        self.assertIn('<strong><span class="todo">[phone]</span></strong>', page.html)
        self.assertNotIn("**", self.text(page))
        self.assertEqual(page.notes, page.hints)

    def test_numbers_with_an_exponent_are_not_added_up(self):
        page = self.page({"type": "table", "columns": ["Item", "Amount"], "rows": [["a", "1.5e3"], ["b", "2"]], "sum": "Amount"})
        self.assertNotIn("3.5", self.text(page))
        self.assertTrue(any("total" in note for note in page.notes))

    def test_lakhs_stay_lakhs(self):
        rows = [["a", "₹1,00,000"], ["b", "₹2,50,000"]]
        self.assertIn("₹3,50,000", self.text(self.page({"type": "table", "columns": ["Item", "Amount"], "rows": rows, "sum": "Amount"}, language="hi")))
        self.assertIn("Rs 1,50,000", self.text(self.page({"type": "table", "columns": ["Item", "Amount"], "rows": [["a", "Rs 1,00,000"], ["b", "Rs 50,000"]], "sum": "Amount"})))
        for value, language, shown in ((12345678, "hi", "1,23,45,678"), (1234, "hi", "1,234"), (999, "hi", "999"), (-150000.5, "hi", "−1,50,000.5"), (12345678, "en", "12,345,678")):
            with self.subTest(value=value, language=language):
                self.assertEqual(show_number(value, language), shown)

    def test_device_names_and_unknown_homes_are_no_photos(self):
        for name in ("con.png", "NUL.jpg", "com1.webp", "~nobody.png"):
            with self.subTest(name=name):
                page = self.page({"type": "text", "text": "x", "picture": name})
                self.assertTrue(any("was not found" in note for note in page.notes))

    def test_the_best_offer_can_be_read_on_a_board(self):
        css = self.page({"type": "prices", "items": [{"title": "Pro", "price": "$30", "strong": True}]}, kind="numbers").html
        self.assertIn(".grid .cards .card:not(.strong)", css)

    def test_a_chart_that_lost_its_thousands_is_named(self):
        table = {"type": "table", "columns": ["What", "Amount"], "rows": [["Rent", "420.000"], ["Food", "300.000"]]}
        chart = {"type": "chart", "points": [["Rent", 420], ["Food", 300]]}
        note = 'sections[1] (chart): "Rent" is 420 here and 420.000 in another section'
        self.assertTrue(self.page(table, chart, language="id").notes[0].startswith(note))
        for fine in ({**chart, "unit": "ribu"}, {**chart, "title": "Dalam ribu rupiah"}, {**chart, "points": [["Rent", 420000], ["Food", 300000]]}):
            with self.subTest(chart=fine):
                self.assertEqual(list(self.page(table, fine, language="id").notes), [])

    def test_a_long_value_gets_room_beside_its_bar(self):
        html = self.page({"type": "chart", "kind": "bars", "unit": "people", "points": [["Museum", 12500], ["Zoo", 22500]]}).html
        self.assertRegex(html, r'<ul class="rows" style="--room:(?:9|1\d)\.\d')
        self.assertIn('<ul class="rows">', self.page({"type": "chart", "kind": "bars", "points": [["a", 1], ["b", 2]]}).html)

    def names(self, kind, points, **more):
        """Return the names a reader sees under a chart, for each width in rem from which it is laid out anew."""
        html = self.page({"type": "chart", "kind": kind, "points": points, **more}).html
        found = re.findall(r'<span class="name([^"]*)"[^>]*>([^<]+)</span>', html[html.index('class="names'):])
        return {low: [name for css, name in found if f"x{step}" not in css.split()] for step, low in enumerate(_STEPS, 1)}

    def test_long_names_under_columns_leave_room_on_a_phone(self):
        points = [[f"{day} Mar", 100 * day] for day in range(1, 15)]
        seen = self.names("columns", points)
        self.assertEqual(seen[21.8], ["2 Mar", "6 Mar", "10 Mar", "14 Mar"])
        self.assertEqual(seen[35], [name for name, _ in points])        # on a wide page a name takes two lines and none is hidden
        days = "Montag Dienstag Mittwoch Donnerstag Freitag Samstag Sonntag".split()
        # Up to eight names stand on two or three lines in turn, so that a phone shows them all.
        self.assertTrue(all(seen == days for low, seen in self.names("columns", [[day, 5] for day in days]).items() if 19 < low < 32))
        self.assertRegex(self.page({"type": "chart", "kind": "columns", "points": [[day, 5] for day in days]}).html, r'class="names[^"]* z5')

    def test_no_name_is_hidden_that_has_room(self):
        """In a card of half the page, in a report and on paper these names once disappeared although they fit."""
        for kind, points, low in (("columns", [["Last year", 5], ["This year", 20], ["Goal for 2027", 4]], 0), ("columns", [["Bread", 3], ["Pastries", 9], ["Coffee", 5], ["Sandwich", 4], ["Cakes", 2]], 0),
                                  ("line", [[name, 5] for name in "January February March April May June".split()], 39), ("line", [["Mon", 1], ["Tue", 4], ["Wed", 2]], 0),
                                  ("line", [["Before the new road was opened", 140], ["After the new road was opened", 90]], 25),
                                  ("columns", [[name, 5] for name in "Engineering Marketing Accounting Production Logistics Reception Purchasing".split()], 45)):
            with self.subTest(first=points[0][0], kind=kind):
                self.assertTrue(all(len(seen) == len(points) for width, seen in self.names(kind, points).items() if width >= low))
        both = self.names("before-after", [["Shop", -200, 400]], series=["Same quarter last year", "This quarter so far"])
        self.assertTrue(all(seen == ["Same quarter last year", "This quarter so far"] for seen in both.values()))

    def test_the_marked_name_is_never_hidden(self):
        quarters = [["January to March", 5], ["April to June", 20], ["July to September", 7], ["October to December", 8]]
        weeks = [["1 to 7 Jan.", 1], ["8 to 14 Jan.", 2], ["15 to 21 Jan.", 1], ["22 to 28 Jan.", 1], ["29 Jan. to 4 Feb.", 6], ["5 to 11 Feb.", 3]]
        months = [[name, index % 5] for index, name in enumerate("January February March April May June July August September October November December".split())]
        for kind, points, mark in (("line", quarters, "April to June"), ("line", weeks, "22 to 28 Jan."), ("line", months, "May"), ("columns", months, "May"), ("line", months, "November")):
            with self.subTest(kind=kind, mark=mark):
                self.assertTrue(all(mark in seen for seen in self.names(kind, points, highlight=mark).values()))
        self.assertEqual(self.names("line", quarters)[50], [name for name, _ in quarters])
        self.assertEqual(self.page({"type": "chart", "kind": "line", "points": weeks}).notes, ())

    def test_long_names_under_a_line_are_fewer(self):
        points = [[name, 1000 + index] for index, name in enumerate(("September 2025", "October 2025", "November 2025", "December 2025", "January 2026"))]
        seen = self.names("line", points)
        self.assertEqual(seen[14.4], ["October 2025", "January 2026"])       # on two lines each
        self.assertEqual(seen[21.8], ["September 2025", "November 2025", "January 2026"])
        self.assertEqual(seen[50], [name for name, _ in points])

    def test_names_do_not_touch_and_stay_inside(self):
        """Lay the names out as the style does, with their estimated widths, for charts of 2 to 40 points."""
        sets = {"en": lambda count: [f"Week {index}" for index in range(1, count + 1)], "de": lambda count: [f"{index}. Kalenderwoche" for index in range(1, count + 1)],
                "fa": lambda count: [f"هفتهٔ {index}" for index in range(1, count + 1)], "zh": lambda count: [f"2026年{index}月" for index in range(1, count + 1)]}
        for language, name in sets.items():
            for count in (2, 3, 5, 8, 13, 24, 40):
                sizes = [_ems(word) for word in name(count)]
                for keep in ([0], [1], [count - 2, count - 1], [count // 2, count - 1]):
                    for room in (12, 17, 26, 48, 66):
                        with self.subTest(language=language, count=count, keep=keep, room=room):
                            spans = sorted(_beside(sizes, [index / (count - 1) for index in range(count)], room, 0.75, keep).values())
                            self.assertTrue(all(left[1] < right[0] for left, right in zip(spans, spans[1:])))
                            self.assertTrue(spans[0][0] >= -0.76 and spans[-1][1] <= room + 0.76)

    def test_a_currency_with_a_dot_changes_no_amount(self):
        """KD.1.250 is one dinar and a quarter, and a discount of -Rs. 5,000 is taken off."""
        for language, cells, total in (("en", ("KD.1.250", "KD.0.750"), "KD.2.000"), ("ar", ("د.ك.1.250", "د.ك.0.750"), "د.ك.2.000"), ("de", ("Fr.45.50", "Fr.12.50"), "Fr.58.00"), ("en", ("Rs. 20,000", "-Rs. 5,000"), "Rs. 15,000"),
                                       ("id", ("Rp. 200.000", "-Rp. 50.000"), "Rp. 150.000"), ("en", ("KSh. 2,000", "-KSh. 500"), "KSh. 1,500"), ("ar", ("د.ك.20", "-د.ك.5"), "د.ك.15"), ("es", ("S/.50", "S/.120"), "S/.170"),
                                       ("en", ("₹.500", "₹.1500"), "₹.2,000"), ("en", ("$.50", "$1.25"), "$1.75")):
            with self.subTest(cells=cells):
                html = self.page({"type": "table", "columns": ["Item", "Price"], "rows": [["a", cells[0]], ["b", cells[1]]], "sum": "Price"}, kind="invoice", language=language).html
                self.assertIn(total, unescape(re.sub(r"<[^>]+>", "", re.search(r"<tfoot.*?</tfoot>", html, re.S)[0])))

    def test_a_link_finds_the_id_as_it_was_written(self):
        first = {"type": "points", "items": ["a"]}
        for wanted, link, goal in (("Preise", "#Preise", "preise"), ("Our Team", "#Our Team", "our-team"), ("our_team", "#our-team", "our_team"), ("قیمت ها", "#قیمت ها", "قیمت-ها"), (None, "#Prices", "prices")):
            with self.subTest(wanted=wanted):
                page = self.page(first, {"type": "prices", "title": "What it costs", "items": [["Bread", "$3"]], **({"id": wanted} if wanted else {})}, buttons=[{"label": "Go", "link": link}])
                self.assertEqual(page.notes, ())
                self.assertIn(f'href="#{goal}">Go', page.html)
        # An id wins over the title of another section and over the name that a section got by itself, and the first of two wins.
        prices = {"type": "prices", "id": "Prices", "title": "What it costs", "items": [["Bread", "$3"]]}
        for before in ({"type": "text", "title": "Prices", "text": "We keep them low."}, {"type": "prices", "title": "Old", "items": [["Bread", "$2"]]}):
            html = self.page(before, prices, buttons=[{"label": "Go", "link": "#Prices"}]).html
            self.assertRegex(html, r'<section id="prices"[^>]*>(?:(?!</section>).)*What it costs')
            self.assertIn('href="#prices">Go', html)
        self.assertIn('href="#about-us">Go', self.page({"type": "text", "id": "About Us", "text": "One."}, {"type": "text", "id": "About Us", "text": "Two."}, buttons=[{"label": "Go", "link": "#About Us"}]).html)

    def test_code_may_be_the_words_of_a_link(self):
        page = self.page({"type": "text", "text": "See [`requests`](https://docs.python-requests.org)."}, title="How [`map()`](https://react.dev/map) works", kind="explainer")
        self.assertEqual(page.notes, ())
        self.assertIn("<title>How map() works</title>", page.html)
        self.assertIn('<a href="https://docs.python-requests.org"><code>requests</code></a>', page.html)
        self.assertEqual(sum("has no \"link\"" in note for note in self.page({"type": "text", "text": "[Instagram]()[Facebook]()[TikTok]()"}).notes), 3)

    def test_a_remark_on_a_point_is_shown_or_named(self):
        page = self.page({"type": "chart", "kind": "columns", "points": [{"label": "Week 1", "value": 12}, {"label": "Week 2", "value": 18, "note": "2 days closed for repairs"}, {"label": "Week 3", "value": 30, "comment": "30 is a record"}]})
        self.assertIn("2 days closed for repairs", page.notes[0])
        self.assertIn("30 is a record", page.notes[0])

    def test_a_checklist_in_one_text_keeps_its_ticks(self):
        for items in ("- [x] Milk\n- [ ] Eggs", "[x] Milk\n[ ] Eggs", ["- [x] Milk", "- [ ] Eggs"]):
            with self.subTest(items=items):
                self.assertEqual(re.findall(r'<input type="checkbox"( checked)?><span>(\w+)', self.page({"type": "checklist", "items": items}, kind="plan").html), [(" checked", "Milk"), ("", "Eggs")])

    def test_a_remark_in_look_hides_no_mistake(self):
        self.assertIn('"colr" is not used', self.page({"type": "points", "items": ["a"]}, look={"_comment": "our house colours", "colr": "red"}).notes[0])

    def test_a_value_does_not_stand_beside_the_name_of_another_line(self):
        """ "71 North" on one line says that 71 belongs to North."""
        points = [["Jan", 40, 30], ["Feb", 48, 38], ["Mar", 55, 41], ["Apr", 61, 50], ["May", 70, 60], ["Jun", 78, 71]]
        html = self.page({"type": "chart", "kind": "line", "series": ["North", "South"], "points": points}).html
        self.assertRegex(html, rf'<span class="val x{_STEPS.index(28) + 1} [^"]*x{len(_STEPS)}"[^>]*>71<')
        self.assertRegex(html, r'<span class="end on"[^>]*>South 71<')
        self.assertRegex(self.page({"type": "chart", "kind": "line", "series": ["North", "South"], "points": [[name, low, high] for name, high, low in points]}).html, r'<span class="val"[^>]*>78<')
        falling = [["Jan", 78, 80], ["Feb", 70, 74], ["Mar", 60, 66], ["Apr", 40, 30]]
        self.assertRegex(self.page({"type": "chart", "kind": "line", "series": ["North", "South"], "points": falling}).html, r'<span class="(?:val low|end on)"[^>]*>(?:South )?30<')

    def test_values_that_would_touch_are_left_to_the_table(self):
        people = [[f"W{index}", f"{1200 + index} people"] for index in range(8)]
        html = self.page({"type": "chart", "kind": "columns", "points": people}).html
        self.assertRegex(html, r'<div class="cols few v1 v2 [^"]*v\d')
        self.assertNotIn(" v1", self.page({"type": "chart", "kind": "columns", "points": [["Mon", 5], ["Tue", 7], ["Wed", 9]]}).html.split("</style>")[1])
        # A pair below zero has a table only where a value may be hidden.
        for value, table in (("-120.5 million ringgit", 1), ("-5", 0)):
            html = self.page({"type": "chart", "kind": "before-after", "series": ["Before", "After"], "points": [["Shop", value, value]]}).html
            self.assertEqual(html.count('<details class="data"'), table)

    def test_two_values_beside_a_line_never_touch(self):
        """The marked value is always written; the last one gives way where both would stand on each other."""
        points = [[f"Week {index}", value] for index, value in enumerate((41000, 45200, 49400, 44600, 48800, 44000, 48200, 52400, 47600, 51800), 1)]
        html = self.page({"type": "chart", "kind": "line", "points": points, "unit": "$"}).html
        found = {text: css.split() for css, text in re.findall(r'<span class="val([^"]*)"[^>]*>([^<]+)</span>', html)}
        self.assertEqual(found["$52,400"], [])
        self.assertTrue({"x1", "x3", "x5"} <= set(found["$51,800"]))
        self.assertNotIn(f"x{len(_STEPS)}", found["$51,800"])
        self.assertEqual(html.count('<span class="dot"'), 2)
        self.assertTrue(_touch((0.8, 3.5, 9), (1, 3.5, 9), 15))
        self.assertFalse(_touch((0.8, 3.5, 9), (1, 3.5, 6), 15))        # one stands well above the other
        self.assertFalse(_touch((0.2, 3.5, 9), (1, 3.5, 9), 15))

    def test_the_value_of_a_marked_column_stays_inside_the_card(self):
        """Among many thin columns the value of the first or last one once stood on the axis or outside the card."""
        for language, first in (("en", "3.12%"), ("fa", "96.88%")):
            html = self.page({"type": "chart", "kind": "columns", "points": [[f"{index}", 90000 - index] for index in range(1, 17)]}, language=language).html
            with self.subTest(language=language):
                self.assertRegex(html, rf'<span class="val on" style="--x:{re.escape(first)};--at:[^"]+;--w:\d+\.\drem">')
        self.assertIn(".cols .plot>.val{position:absolute;left:clamp(var(--w)/2 - var(--before,0rem),var(--x),100% + var(--after,0rem) - var(--w)/2)", html)

    def test_lines_that_carry_their_names_leave_room_for_them(self):
        """The room was once written as a bare number into the tag, and the names ran out of the card."""
        for language in ("en", "fa", "ms"):
            html = starter.render_starter({"page": "project", "language": language, **deepcopy(starter.EXAMPLES["project"][language])}).html
            self.assertRegex(html, r'<div class="linebox named" style="--room:\d+\.\drem"><div class="ticks"')
            self.assertNotRegex(html, r'<div class="linebox[^"]*"[^ >]')

    def test_a_long_note_does_not_push_the_title_of_an_invoice_away(self):
        table = {"type": "table", "columns": ["Work", "Amount"], "rows": [["Hedge", "$1,140"], ["Lawn", "$220"]], "sum": "Amount"}
        short, long = "Please pay by 5 May.", "Please pay by 5 May 2026 by bank transfer to Garden Care, account 12345678, sort code 12-34-56, and quote the number of this invoice."
        for note, inside in ((short, True), (long, False)):
            with self.subTest(note=note):
                html = self.page(table, kind="invoice", note=note).html
                self.assertEqual(note in re.search(r'<dl class="sumup">.*?</dl>', html)[0], inside)
                self.assertEqual(html.split("</style>")[-1].count(note), 1)
        self.assertRegex(html, r"\.sumup \.fine\{[^}]*width:0;min-width:100%")

    def test_part_of_a_whole_in_persian_and_arabic_is_on_the_page(self):
        for language, value in (("fa", "۱٬۲۰۰ / ۲٬۰۰۰"), ("ar", "٣٫٥ / ٤"), ("fa", "۳ از ۴"), ("fa", "۳ / ۴"), ("fa", "۳٫۵ از ۴"), ("ar", "٣ من ٤"), ("en", "8 of 10")):
            with self.subTest(value=value):
                self.assertEqual(self.page({"type": "chart", "kind": "progress", "title": "x", "points": [["a", value]]}, language=language).notes, ())
                self.assertEqual(self.page({"type": "chart", "kind": "progress", "title": "x", "points": {"a": value}}, language=language).notes, ())

    def test_blanks_beside_bold_words_stay(self):
        self.assertIn("<strong>Note: </strong>this", self.page({"type": "text", "text": "**Note: **this"}).html)

    def test_a_link_to_a_section_that_got_another_id(self):
        page = self.page({"type": "points", "id": "main", "title": "Dishes", "items": ["a"]}, {"type": "links", "title": "y", "items": [{"title": "See them", "link": "#main"}]})
        self.assertEqual(page.notes, ())
        self.assertIn('href="#main-2"', page.html)
        # A title wins over the kind of another section.
        page = self.page({"type": "questions", "title": "Allergy", "items": [["q", "a"]]}, {"type": "contact", "title": "Questions", "items": [["Phone", "+44 161 555 0100"]]},
                         {"type": "links", "title": "y", "items": [{"title": "See", "link": "#Questions"}]})
        self.assertIn('href="#contact"', page.html)

    def test_an_embedded_picture_is_named_as_such(self):
        page = self.page({"type": "points", "title": "P", "items": ["a"]}, picture="data:image/png;base64," + "iVBORw0KGgo" * 3000)
        self.assertIn("is not a file on this computer", page.notes[0])

    def test_names_of_fields_are_cleaned_like_their_values(self):
        self.page({"type": "chart", "title": "x", "points": {"Mon \ud83d": 3, "b": 4}}).html.encode("utf-8")
        self.assertIn(">2</td>", self.page({"type": "table", "title": "A", "columns": ["N", "V    x"], "rows": [{"N": "a", "V    x": 1}, {"N": "b", "V    x": 2}]}).html)

    def test_huge_negative_numbers_are_no_numbers(self):
        for digits in (150, 400):
            self.assertEqual(parse_number("-" + "9" * digits), (None, 0))
        page = self.page({"type": "chart", "kind": "columns", "title": "x", "points": [["a", "-" + "9" * 400], ["b", 5], ["c", 7]]})
        self.assertLess(len(page.notes[0]), 250)

    def test_totals_follow_the_groups_of_their_amounts(self):
        for amounts, language, total in ((["$1,000,000", "$1,500,000"], "ta", "$2,500,000"), (["100,000", "150,000"], "hi", "250,000"),
                                         (["200000", "150000"], "hi", "3,50,000"), (["₹1,00,000", "₹2,50,000"], "en", "₹3,50,000")):
            with self.subTest(amounts=amounts):
                self.assertEqual(write_like(sum(parse_number(amount)[0] for amount in amounts), amounts, language, False), total)
        self.assertIn("₹3,50,000", self.page({"type": "chart", "unit": "₹", "total": True, "points": [["a", "₹1,00,000"], ["b", "₹2,50,000"]]}).html)

    def test_what_the_guide_promises(self):
        """Statements of docs/templates/starters.md that a reviewer found to be wrong."""
        ticks = self.page({"type": "checklist", "items": ["[x] Paid", "[ ] Open", "[when]"]}, kind="plan")
        self.assertEqual(ticks.blanks, ("[when]",))
        for listed in ({"type": "Checklist", "items": ["[x] Paid", "[ ] Open"]}, {"kind": "checklist", "items": ["[x] Paid", "[ ] Open"]}, {"type": "checklist", "items": "[x] Milk\n[ ] Eggs"}):
            self.assertEqual(self.page(listed, kind="plan").blanks, ())
        blank = self.page({"type": "facts", "items": [["Where", "<your address>"]]})
        self.assertEqual((blank.notes, blank.blanks), ((), ("<your address>",)))
        for text, note in (("See [our shop]() today", 'has no "link"'), ("| a | b |\n|---|---|\n| 1 | 2 |", "is code")):
            self.assertIn(note, self.page({"type": "text", "text": text}).notes[0])
        self.assertIn("<p>Well said</p>", self.page({"type": "text", "text": "> Well said"}).html)
        self.assertIn("<p>Our guests say:</p><p>We loved the garden.</p><p>Come and see it.</p>", self.page({"type": "text", "text": "Our guests say:\n\n> We loved the garden.\n\nCome and see it."}).html)
        self.assertIn("<p>one</p><p>two</p>", self.page({"type": "text", "text": "> one\n>\n> two"}).html)
        self.assertIn("<p>First.</p><p>Second</p>", self.page({"type": "text", "text": "First.\n\n# Second"}).html)
        self.assertIn("&gt; 5 years", self.page({"type": "text", "text": "> 5 years"}).html)
        self.assertIn('shows no "picture"', self.page({"type": "points", "items": ["a"]}, kind="numbers", picture="cat").notes[0])
        self.assertIn('look: "background" is not used', self.page({"type": "points", "items": ["a"]}, look={"color": "teal", "background": "red"}).notes[0])
        self.assertIn("$70", re.search(r'<dl class="sums">.*?</dl>', self.page({"type": "chart", "kind": "share", "unit": "$", "total": True, "points": [["a", 10], ["b", 20], ["c", 40]]}).html)[0])

    def test_phone_numbers_in_a_contact_section(self):
        for value, link in (("0161 555 0100", "tel:01615550100"), ("(555) 010-0000", "tel:5550100000"), ("+44 161 555 0100", "tel:+441615550100"), ("۰۲۱ ۱۲۳۴۵۶۷۸", "tel:02112345678"),
                            ("555-0100 12", "tel:555010012"), ("012-345 6789", "tel:0123456789"), ("۰۹۱۲-۱۲۳-۴۵۶۷", "tel:09121234567"), ("0812-3456-7890", "tel:081234567890"), ("010-88886666", "tel:01088886666"),
                            ("030/1234567", "tel:0301234567"), ("555 0100 / 555 0101", ""), ("0161 555 0100 / 0101", ""), ("8-12 / 14-18", ""), ("8.30-12.00 13.00-17.30", ""), ("0900-1700", ""), ("09.00-17.00", ""), ("01-02-2024", ""), ("01-02-03", ""), ("2024", "")):
            with self.subTest(value=value):
                html = self.page({"type": "contact", "items": [["Phone", value]]}).html
                self.assertEqual(re.findall(r'href="(tel:[^"]*)"', html), [link] if link else [])
        self.assertNotIn('href="tel:', self.page({"type": "facts", "items": [["Order", "0161 555 0100"]]}).html)
        # Any name will do for a number that begins like one, but opening hours, tax numbers, post codes, accounts and dates are none.
        for name in ("Tél.", "Mobil", "Cell", "موبايل", "تليفون", "واتس\u200cاپ", "Điện thoại", "Rufnummer", "Contact number", "Anna", "Reception"):
            with self.subTest(name=name):
                self.assertIn('href="tel:015112345678"', self.page({"type": "contact", "items": [[name, "0151 12345678"]]}).html)
        for name, value in (("Jam buka", "09.00-17.00"), ("NPWP", "01.234.567.8-901.000"), ("P. IVA", "01234567890"), ("CEP", "01310-100"), ("Kontonummer", "0123 456 789"), ("Urlaub", "01.08. - 15.08."),
                            ("Date", "01 02 2027"), ("Sort code and account", "04-00-04 12345678")):
            with self.subTest(name=name):
                self.assertNotIn('href="tel:', self.page({"type": "contact", "items": [[name, value]]}).html)

    def test_more_than_is_no_quote(self):
        """The sign of "> RM 100" was once taken away as the mark of a quote."""
        for value in ("> RM 100", "> two years", "> EUR 50", "> US$100 orders", "> 5 years"):
            shown = value.replace(">", "&gt;")
            for content in ({"type": "table", "columns": ["Order", "Delivery"], "rows": [[value, "free"]]}, {"type": "facts", "items": [["Age", value]]}, {"type": "text", "text": value + " gratis ongkir hari ini"}):
                with self.subTest(value=value, type=content["type"]):
                    self.assertIn(shown, self.page(content).html.replace("\u00a0", " "))
        for text in ("> We loved the garden.", "> Wonderful!", "> In 2019 we moved here and never looked back.", "> best pizza in town", "> Ab 1. Mai geschlossen.", "> Two thumbs up!", "> 面包非常好吃，我们还会再来。", "> عالی!"):
            for content in ({"type": "quote", "text": text}, {"type": "text", "text": f"Our guests say:\n\n{text}\n\nCome and see."}):
                with self.subTest(text=text, type=content["type"]):
                    self.assertNotIn("&gt;", self.page(content).html.split("</style>")[1])
        for content in ({"type": "quote", "text": "> 5 stars"}, {"type": "quote", "items": ["> We loved the garden."]}, {"type": "questions", "items": [["What do guests say?", "> We loved the garden."]]}):
            with self.subTest(content=content):
                self.assertNotIn("&gt;", self.page(content).html.split("</style>")[1])
        page = self.page({"type": "table", "columns": ["Item", "> RM 100"], "rows": [{"Item": "a", "> RM 100": "yes"}]})
        self.assertEqual(page.notes, ())

    def test_only_a_link_back_to_the_top_may_go_there(self):
        for name in ("Sign up", "Start", "Start now", "Get started", "Home", "Top offers", "Pick up times", "网上预订", "Order"):
            with self.subTest(name=name):
                self.assertIn("leads nowhere", self.page({"type": "text", "text": f"[{name}](#) now"}).notes[0])
        for name in ("Back to top", "Top", "↑ Up", "بازگشت به بالا", "Kembali ke atas", "回到顶部", "Nach oben", "Back up to the top", "Back to start", "العودة للأعلى", "رفتن به بالای صفحه", "Voltar ao topo da página",
                     "Naik ke atas", "Перейти наверх", "上に戻る", "回到页面顶部", "ऊपर जाएं", "맨 위로", "Volver al inicio"):
            with self.subTest(name=name):
                self.assertEqual(self.page({"type": "text", "text": f"[{name}](#)"}).notes, ())

    def test_code_with_brackets_is_no_link(self):
        page = self.page({"type": "text", "text": "Call list[0]() now, then handlers[name]()."}, title="What `list[0]()` returns")
        self.assertIn("Call list[0]() now, then handlers[name]().", page.html)
        self.assertIn("<title>What list[0]() returns", page.html)
        self.assertEqual(page.notes, ())

    def test_a_long_name_of_a_picture_makes_a_short_note(self):
        for field, value in (("picture", "A" * 60_000), ("buttons", [{"label": "Go", "link": "#" + "b" * 50_000}])):
            with self.subTest(field=field):
                notes = self.page({"type": "points", "items": ["a"]}, kind="business", **{field: value}).notes
                self.assertTrue(notes and all(len(note) < 1500 for note in notes))


class FourthReviewTests(unittest.TestCase):
    """Found by the fourth independent check: signs that got lost, amounts misread and values missing on paper."""

    page, text = HardInputTests.page, HardInputTests.text

    def total(self, *cells, language="en"):
        page = self.page(dict(type="table", columns=["Item", "Price"], rows=[[f"Part {index}", cell] for index, cell in enumerate(cells)], sum="Price"), kind="invoice", language=language)
        foot = re.search(r"<tfoot.*?</tfoot>", page.html, re.S)
        return re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", foot[0]))).strip() if foot else ""

    def test_a_sign_that_is_the_whole_text_stays(self):
        table = dict(type="table", columns=["Sign", "Meaning"], rows=[["<", "less"], [">", "greater"]])
        self.assertIn("> greater", self.text(self.page(table)))
        quiz = dict(type="quiz", items=[{"question": "5 __ 3", "options": ["<", ">", "="], "answer": ">"}])
        self.assertIn("Answer: >", self.text(self.page(quiz, kind="quiz")))

    def test_a_quiz_marks_the_option_that_was_named(self):
        for options, answer in ((["< pH 7", "pH 7", "> pH 7"], "> pH 7"), (["> We loved it.", "No."], "> We loved it.")):
            quiz = dict(type="quiz", items=[{"question": "Which?", "options": options, "answer": answer}])
            html = self.page(quiz, kind="quiz").html
            with self.subTest(answer=answer):
                self.assertIn(unescape(answer).strip("> ."), unescape(re.search(r"<label class=ok>.*?</label>", html, re.S)[0]))
                self.assertEqual(html.count("<label class=ok>"), 1)

    def test_more_than_an_amount_never_loses_its_sign(self):
        for text in ("> R500", "> Tk 1000", "> LKR 5,000: free delivery", "> UGX 50,000", "> FCFA 5000", "> Age 65: free entry", "> Size 42",
                     "> half of the members voted yes.", "> two thirds of the guests came back.", "> twice as many visitors as last year.", "> two years", "> نیمی از اعضا رای دادند."):
            for block in (dict(type="text", text=text), dict(type="note", text=text), dict(type="facts", items=[["Delivery", text]])):
                with self.subTest(text=text, block=block["type"]):
                    self.assertIn(text, self.text(self.page(block)))
        self.assertEqual(self.text(self.page(dict(type="text", text="Prices:\n> Adults: 10 €\n> 65 years: 5 €"))).count(">"), 2)
        for text in ("> One day we will come back!", "> One year later I still use it every day.", "> Three years in a row the best pizza in town.", "> In 2019 we moved here and never looked back."):
            with self.subTest(quote=text):
                self.assertNotIn(">", self.text(self.page(dict(type="text", text="Our guests say:\n\n" + text))))

    def test_every_way_to_write_a_currency_adds_up_and_takes_off(self):
        before = "$|€|£|₹|₹.|Rs.|Rs |₨|रु.|रु |ரூ.|రూ.|৳|Tk |Tk. |GH₵|₡|₸|₦|Rp|Rp. |RM |R$ |U$S |US$ |S/.|S/ |Bs. |Fr. |CHF |kr. |KSh |UGX |FCFA |د.ك |د.إ. |ر.س |ETB |COL$ |₲|₮|₾|฿|₫|₩|R|Q".split("|")
        after = "€|zł|kr|Ft|₽|грн|₸|TL|تومان|DH|DT|FCFA|元|円|원".split("|")
        for form in [lambda number, unit=unit: unit + number for unit in before] + [lambda number, unit=unit: f"{number} {unit}" for unit in after]:
            with self.subTest(cell=form("500")):
                self.assertEqual(re.sub(r"\D", "", self.total(form("500"), form("20"))), "520")
                for minus in ("-", "−", "- "):
                    self.assertEqual(re.sub(r"\D", "", self.total(form("500"), minus + form("20"))), "480")

    def test_a_dinar_has_a_thousand_fils(self):
        for cells, total in ((("KD 12", "KD 1.500"), "KD 13.500"), (("BD 45", "BD 3.500"), "BD 48.500"), (("KD.1.250", "KD.2", "KD.4.500"), "KD.7.750"), (("KD 1,500", "KD 300"), "KD 1,800"),
                             (("€1.250", "€900"), "€2.150")):
            with self.subTest(cells=cells):
                self.assertIn(total, self.total(*cells).replace("\u00a0", " "))
        for cells, total in ((("45 DT", "3,500 DT"), "48,500 DT"), (("45 DT", "3.500 DT"), "48.500 DT"), (("35.000 DT", "1200 DT"), "36.200 DT")):
            with self.subTest(cells=cells):
                self.assertIn(total, self.total(*cells, language="fr").replace("\u00a0", " "))

    def test_nothing_that_is_drawn_is_called_missing(self):
        for block, kind in ((dict(type="checklist", items="- [ ] Milk\n- [x] Eggs\n- [x] Bread"), "plan"),
                            (dict(type="chart", kind="bars", unit="$", points=[["Jan", "1200"], ["Feb", "1500.50"]]), "report"),
                            (dict(type="chart", kind="columns", unit="kg", points=[["Jan", "1200"], ["Feb", "1500"]]), "report")):
            with self.subTest(block=block):
                self.assertEqual(self.page(block, kind=kind).notes, ())

    def test_a_number_with_a_stroke_is_dialled_and_two_numbers_are_not(self):
        def call(name, value):
            found = re.search(r'href="tel:([^"]*)"', self.page(dict(type="contact", title="Contact", items=[[name, value]])).html)
            return found[1] if found else ""

        for name, value, number in (("Telefon", "089/123 45 67", "0891234567"), ("Telefon", "+49 89/12 34 56 78", "+498912345678"), ("Telefon", "02/123.45.67", "021234567"), ("Mobil", "0905/123 456", "0905123456"),
                                    ("Telefon", "06-1/234-5678", "0612345678"), ("Teléfono", "912 345 678", "912345678"), ("Tlf.", "12 34 56 78", "12345678"), ("Τηλέφωνο", "210 1234567", "2101234567")):
            with self.subTest(value=value):
                self.assertEqual(call(name, value), number)
        for name, value in (("Betriebsferien", "01.08. - 15.08.2026"), ("Beginn", "05.03.2026 18.30"), ("传真", "010-88886666"), ("فکس", "۰۲۱-۸۸۷۷۶۶۵۵"), ("Mã số thuế", "0312345678"), ("KRS", "0000123456"),
                            ("Phone", "555 0100 / 555 0101"), ("Phone", "0161 555 0100 / 0101"), ("Telefon", "030 1234567 / 68"), ("Wi-Fi password", "0123456789")):
            with self.subTest(name=name, value=value):
                self.assertEqual(call(name, value), "")

    def test_only_a_link_to_the_top_may_lead_nowhere(self):
        def notes(label):
            return self.page(dict(type="links", items=[{"title": label, "link": "#"}]), kind="links").notes

        for label in ("Top up", "صفحه اول", "トップページ", "Página de inicio", "Start page", "Get started"):
            with self.subTest(label=label):
                self.assertTrue(notes(label))
        for label in ("YUKARI ÇIK", "Back to top", "Início da página", "رفتن به بالای صفحه", "ページトップへ", "Nach oben"):
            with self.subTest(label=label):
                self.assertEqual(notes(label), ())

    def test_the_words_of_a_link_with_an_address_ask_for_nothing(self):
        page = self.page(dict(type="text", text="[Enter the raffle here](https://bakery-raffle.co.uk/go) or [add your name here](mailto:raffle@bakery-raffle.co.uk)."))
        self.assertEqual((page.blanks, page.notes), ((), ()))
        self.assertTrue(self.page(dict(type="facts", items=[["Name", "Add your name here"]])).blanks)

    def test_a_trip_with_the_family_is_a_trip_and_a_mosque_looks_like_one(self):
        for brief in ("راهنمای شیراز با خانواده", "melawat Istanbul bersama keluarga", "Istanbul in 3 days, art and history"):
            with self.subTest(brief=brief):
                self.assertEqual((match_brief(brief).kind, match_brief(brief).picture), ("trip", "bridge"))
        for brief in ("our community mosque", "مسجد محله ما", "Moschee in unserer Stadt"):
            with self.subTest(brief=brief):
                self.assertEqual(match_brief(brief).picture, "bridge")

    def invoice(self, cells, language="en", others=(), **values):
        """The amount beside the title, the rows under the table, and the page."""
        table = {"type": "table", "columns": ["Item", "Price"], "rows": [[f"Part {index}", cell] for index, cell in enumerate(cells)], "sum": "Price", **values}
        page = self.page(table, *others, kind="invoice", language=language)
        plain = lambda html: re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", html))).strip()
        return plain(re.search(r'<dl class="sumup">.*?</dl>', page.html, re.S)[0]), plain(re.search(r"<tfoot.*?</tfoot>", page.html, re.S)[0]), page

    def test_a_tax_is_added_to_the_total(self):
        """A small model wrote a quote whose large total was without its tax, 451,50 € instead of 496,65 €."""
        for cells, tax, language, head, foot in (
                (["216 €", "180 €", "95,50 €", "-40 €"], "IVA 10 %", "es", "Total 496,65 €", "Subtotal 451,50 € IVA 10 % 45,15 € Total 496,65 €"),
                (["$150", "$100", "$86"], "VAT 20%", "en", "Total $403.20", "Subtotal $336.00 VAT 20% $67.20 Total $403.20"),
                (["$150", "$100"], "10% GST", "en", "Total $275", "Subtotal $250 10% GST $25 Total $275"),
                (["₹1,00,000"], ["CGST 9%", "SGST 9%"], "en", "Total ₹1,18,000", "Subtotal ₹1,00,000 CGST 9% ₹9,000 SGST 9% ₹9,000 Total ₹1,18,000"),
                (["1.000 €"], ["IVA 21 %", "IRPF -15 %"], "es", "Total 1.060 €", "Subtotal 1.000 € IVA 21 % 210 € IRPF -15 % −150 € Total 1.060 €"),
                (["Rp 250.000", "Rp 125.555"], "PPN 11%", "id", "Total Rp 416.866", "Subtotal Rp 375.555 PPN 11% Rp 41.311 Total Rp 416.866"),
                (["KD 12", "KD 1.500"], "VAT 5%", "en", "Total KD 14.175", "Subtotal KD 13.500 VAT 5% KD 0.675 Total KD 14.175"),
                (["۱۲۰٬۰۰۰ تومان", "۳۵٬۵۰۰ تومان"], "مالیات ۹٪", "fa", "جمع ۱۶۹٬۴۹۵ تومان", "جمع پیش از مالیات ۱۵۵٬۵۰۰ تومان مالیات ۹٪ ۱۳٬۹۹۵ تومان جمع ۱۶۹٬۴۹۵ تومان"),
                (["₺1.200,50"], "KDV %20", "tr", "Toplam ₺1.440,60", "Ara toplam ₺1.200,50 KDV %20 ₺240,10 Toplam ₺1.440,60")):
            with self.subTest(tax=tax, cells=cells):
                shown = self.invoice(cells, language, tax=tax)
                self.assertEqual((shown[0].replace("\u202f", " "), shown[1], shown[2].notes), (head, foot, ()))
        for tax in ("VAT", "10%", 10, "20% of VAT 10%"):
            with self.subTest(refused=tax):
                head, _, page = self.invoice(["$100"], tax=tax)
                self.assertEqual((head, len(page.notes)), ("Total $100", 1))
        taxed = self.page({"type": "table", "columns": ["Item", "Price"], "rows": [["Work", "$100"], ["VAT 20%", "$20"]], "sum": "Price", "tax": "VAT 20%"}, kind="invoice")
        self.assertIn("a row of the table already", taxed.notes[0])
        self.assertIn("Total $120", self.text(taxed))

    def test_a_tax_beside_the_table_is_reported(self):
        facts = {"type": "facts", "items": [["Base imponible", "451,50 €"], ["IVA (10 %)", "45,15 €"], ["Total con IVA", "496,65 €"]]}
        notes = self.invoice(["411,50 €", "40 €"], "es", [facts])[2].notes
        self.assertEqual(len(notes), 1)
        self.assertIn('"tax": "VAT 20%"', notes[0])
        for items in ([["Tax number", "12345678"], ["Paid", "$20"], ["Still to pay", "$80"]], [["VAT included (10%)", "$9.09"], ["Net", "$90.91"]]):
            with self.subTest(items=items):
                self.assertEqual(self.invoice(["$100"], others=[{"type": "facts", "items": items}])[2].notes, ())

    def test_what_cost_a_small_model_a_second_try(self):
        bars = dict(type="chart", kind="bar", unit="cm", series=["Height after 10 days"], points=[["Window", 18], ["Room", 11]])
        page = self.page(bars, kind="project")
        self.assertEqual(page.notes, ())
        self.assertIn('<p class="cap">Height after 10 days</p>', page.html)
        self.assertNotIn('<p class="cap">', self.page({**bars, "title": "Height after 10 days"}, kind="project").html.split("<body>")[1])
        prices = self.page(dict(type="prices", items=[{"title": "One", "price": "$8", "icon": "book"}, {"title": "Both", "price": "$14", "badge": "Best", "icon": "star"}]), kind="business")
        self.assertEqual(prices.notes, ())
        odd = self.page(dict(type="prices", items=[{"title": "One", "price": "$8"}, {"title": "Both", "price": "$14", "colour": "red"}]), kind="business").notes
        self.assertIn('item 2, "Both": "colour" is not used here', odd[0])

    def test_a_number_and_its_unit_stay_on_one_line_of_the_headline(self):
        for title, kept in (("Tallest at the window, 18 cm in 10 days", "18\u00a0cm"), ("Presupuesto de 496,65 € con IVA", "496,65\u00a0€"), ("Up 12 % in May", "12\u00a0%")):
            with self.subTest(title=title):
                self.assertIn(kept, self.page(dict(type="text", text="A"), title=title).html)
        for title in ("From 2 to 5 pupils", "Part 3 gives answers"):
            with self.subTest(title=title):
                self.assertIn(title, self.page(dict(type="text", text="A"), title=title).html)

    def chart(self, points, language="en", **values):
        return self.page(dict(type="chart", points=points, **values), kind="report", language=language).html.split("<body>")[1]

    def test_values_stand_on_paper_or_the_table_does(self):
        """A sheet of A4 leaves a chart in a wide card some 27.6 rem, where six amounts such as $12,500 have room."""
        step = next(index for index, low in enumerate(_STEPS, 1) if low == 27.4)
        rising = self.chart([[month, 12500 + index * 100] for index, month in enumerate("Jan Feb Mar Apr May Jun".split())], unit="$", kind="columns")
        self.assertNotIn(f" v{step} ", re.search(r'class="cols([^"]*)"', rising)[1] + " ")
        self.assertIn("display:var(--paper,none)", self.page(dict(type="chart", kind="columns", points=[["A", 1], ["B", 2]]), kind="report").html)
        crowded = self.chart([[f"Week {index}", f"{12500 + index} people"] for index in range(8)], kind="columns")
        self.assertIn(f" v{step} ", re.search(r'class="cols([^"]*)"', crowded)[1] + " ")
        self.assertIn('class="data"', crowded)

    def test_neighbours_at_other_heights_keep_their_values(self):
        """Two wide values side by side touch only where their columns are about as high."""
        def steps(*numbers):
            return len(re.findall(r" v\d+", re.search(r'class="cols([^"]*)"', self.chart([[f"D{index}", number] for index, number in enumerate(numbers)], kind="columns"))[1]))

        self.assertGreater(steps(123456, 123400, 123300, 123000), steps(123456, 23456, 99456, 13456))

    def test_the_value_of_the_marked_point_is_never_dropped(self):
        """It stands above, below or behind the name of its line; where that is too long, the names go above the chart."""
        crossing = [["Jan", 60, 40], ["Feb", 62, 45], ["Mar", 66, 52], ["Apr", 68, 60], ["May", 70, 66], ["Jun", 71, 69]]
        for series, unit in ((["Last year", "This year"], "visitors"), (["Class 8", "Class 9"], ""), (["2024", "2025"], ""), (["North", "South"], "")):
            html = self.chart(crossing, series=series, unit=unit, kind="line")
            shown = [value for value in re.findall(r'class="val([^"]*)"', html) if not re.search(r"\bx(?:9|1\d)\b", value)]
            behind = re.search(r'class="end on"[^>]*>([^<]*)', html)
            with self.subTest(series=series):
                self.assertTrue(shown or behind and re.search(r"\D 69", behind[1]), html[:3000])
                self.assertNotRegex(html, r"Class 9 69|2025 69")

    def test_the_value_before_the_last_never_stands_beside_another_name(self):
        """With 40 points the last but one is as close to the names of the lines as the last."""
        above = 0
        for end in range(90, 136, 3):
            points = [[f"W{index}", 80, 100] for index in range(38)] + [["W38", 82, 113], ["W39", end, 100]]
            html = self.chart(points, series=["Last year", "This year"], kind="line")
            low, at = re.search(r'class="val( low)?[^"]*" style="[^"]*--at:([\d.]+)%[^"]*">113<', html).groups()
            names = re.findall(r'class="end" style="--at:([\d.]+)%', html)
            above += not names
            with self.subTest(end=end):
                self.assertIn('class="legend', html)
                for name in names:
                    self.assertGreaterEqual(abs(0.15 * (float(name) - float(at)) - (-1.35 if low else 1.5)), 1.1)
        self.assertLess(above, 8)

    def test_an_old_browser_shows_no_values_that_touch(self):
        css = self.page(dict(type="chart", kind="columns", points=[["A", 1], ["B", 2]]), kind="report").html
        self.assertRegex(css, r"@supports not \(container-type:inline-size\)\{\.linebox \.x1\{display:none\}@media\(max-width:40rem\)\{\.cols\.v\d+ \.slot \.val\{display:none\}\}@media\(min-width:40\.01rem\)\{\.grid \.cols\.v\d+ \.slot \.val\{display:none\}\}\}")


class FifthReviewTests(unittest.TestCase):
    """Found by the fifth independent check. Most of it was as old as the tool, and nobody had tried it."""

    page, text, total = HardInputTests.page, HardInputTests.text, FourthReviewTests.total

    def bill(self, *rows, language="en", **more):
        page = self.page(dict(type="table", columns=["Work", "Amount"], rows=list(map(list, rows)), sum="Amount", **more), kind="invoice", language=language)
        foot = re.search(r"<tfoot.*?</tfoot>", page.html, re.S)
        return re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", foot[0]))).strip().split(" ", 1)[1] if foot else "", page.notes

    def test_three_digits_behind_a_comma_beside_whole_amounts_are_thousands(self):
        for language in "es de fr pt it nl tr id vi ru pl da cs".split():
            with self.subTest(language=language):
                self.assertEqual(re.sub(r"\D", "", self.total("3,500", "200", language=language)), "3700")
                self.assertEqual(re.sub(r"\D", "", self.total("3,500", 900, language=language)), "4400")
        for cells, language, total in ((("S/ 3,500", "S/ 200"), "es", "S/ 3,700"), (("RD$3,500", "RD$200"), "es", "RD$3,700"), (("3,500 FCFA", "200 FCFA"), "fr", "3,700 FCFA"), (("3.500", "200"), "da", "3.700"),
                                       (("3.500 Ft", "200 Ft"), "hu", "3.700 Ft"), (("3.500 лв.", "200 лв."), "bg", "3.700 лв."), (("1,250 kg", "0,750 kg"), "de", "2 kg")):
            with self.subTest(cells=cells):
                self.assertIn(total, self.total(*cells, language=language).replace("\u00a0", " ").replace("2,000 kg", "2 kg"))

    def test_the_unit_of_a_chart_says_how_its_numbers_are_read(self):
        for unit, language, points, shown in (("€", "es", [["Alquiler", "1,200"], ["Harina", "1,500"], ["Luz", "1,050"]], "€3.750"), ("kr", "da", [["Husleje", "3.500"], ["Mad", "1.200"], ["Bus", "200"]], "4.900 kr")):
            page = self.page(dict(type="chart", kind="bars", unit=unit, total=True, points=points), language=language)
            with self.subTest(unit=unit):
                self.assertIn(shown, self.text(page).replace("\u00a0", " "))
                self.assertEqual(page.notes, ())

    def test_a_bill_counts_every_amount_once(self):
        for rows, language, total in (
                ((("Subtotal", "$450.00"), ("Sales tax 8%", "$36.00")), "en", "$486.00"),
                ((("Subtotal", "$450.00"), ("Sales tax 8%", "$36.00"), ("Discount", "-$50.00")), "en", "$436.00"),
                ((("A", "60 €"), ("B", "40 €"), ("Nettobetrag", "100 €"), ("MwSt. 19 %", "19 €")), "de", "119 €"),
                ((("A", "60 €"), ("B", "40 €"), ("Base imponible", "100 €"), ("IVA 21 %", "21 €")), "es", "121 €"),
                ((("Wood", "$200"), ("Nails", "$100"), ("Subtotal materials", "$300"), ("Monday", "$150"), ("Tuesday", "$50"), ("Subtotal labour", "$200")), "en", "$500")):
            with self.subTest(rows=rows):
                self.assertEqual(self.bill(*rows, language=language)[0].replace("\u00a0", " "), total)
        foot, notes = self.bill(("A", "60 €"), ("B", "40 €"), ("Netto", "100 €"), ("MwSt.", "19 €"), ("Rechnungsbetrag", "119 €"), language="de")
        self.assertEqual(foot, "")
        self.assertIn("is itself a total", " ".join(notes))
        foot, notes = self.bill(("A", "$60"), ("B", "$40"), ("Subtotal", "$90"), ("Tax", "$9"))
        self.assertEqual(foot, "")
        self.assertIn('"Subtotal" is called a total, but $90 is not the sum', " ".join(notes))

    def test_a_discount_without_a_minus_is_not_added(self):
        for name, amount, language in (("Discount", "$45.00", "en"), ("Less discount (10%)", "$45", "en"), ("Rabatt", "45 €", "de"), ("Remise", "45 €", "fr"), ("Descuento", "45 €", "es"), ("Diskaun", "RM45", "ms"),
                                       ("تخفیف", "۴۵ تومان", "fa"), ("Deposit paid", "$200", "en"), ("Voucher", "$50 off", "en")):
            foot, notes = self.bill(("Catering", amount.replace("45", "400").replace("50 off", "400")), (name, amount), language=language)
            with self.subTest(name=name):
                self.assertEqual(foot, "")
                self.assertIn("would be added to the total", " ".join(notes))
        for name in ("Discount card printing", "Rental deposit", "Credit card fee", "Off-season cleaning", "Paid parking"):
            with self.subTest(name=name):
                self.assertEqual(self.bill(("Catering", "$400"), (name, "$45"))[0], "$445")

    def test_accountants_write_a_loss_in_parentheses_in_every_script(self):
        for cells, language, total in ((("۴۵۰٬۰۰۰ تومان", "(۱۲۰٬۰۰۰) تومان"), "fa", "۳۳۰٬۰۰۰"), (("۴۵۰٬۰۰۰ تومان", "(۱۲۰٬۰۰۰ تومان)"), "fa", "۳۳۰٬۰۰۰"), (("۴۵۰٬۰۰۰ تومان", "۱۲۰٬۰۰۰- تومان"), "fa", "۳۳۰٬۰۰۰"),
                                       (("500 ريال", "(50 ريال)"), "ar", "450"), (("500 zł", "(50 zł)"), "pl", "450"), (("5,000円", "▲500円"), "ja", "4,500"), (("500 €", "menos 50 €"), "es", "450"),
                                       (("500 ₽", "минус 50 ₽"), "ru", "450"), (("$500", "—$50"), "en", "$450"), (("$500", "(-$50)"), "en", "$450"), (("500 €", "20,-"), "de", "520")):
            with self.subTest(cells=cells):
                self.assertIn(total, self.total(*cells, language=language))

    def test_what_has_no_sum_gets_none(self):
        for cells in (("3x40", "20"), ("$15 x2", "$10"), ("$500/yr", "$20/mo"), ("$500 one-time", "$20 per month"), ("$500", "$20 a month")):
            with self.subTest(cells=cells):
                self.assertEqual(self.total(*cells), "")
        for cells, total in ((("$1,500 CAD", "$200 CAD"), "$1,700 CAD"), (("€900 p/m", "€120 p/m"), "€1,020 p/m"), (("$20 a month", "$5 a month"), "$25 a month")):
            with self.subTest(cells=cells):
                self.assertIn(total, self.total(*cells))

    def test_a_remark_in_parentheses_changes_no_amount(self):
        page = self.page(dict(type="chart", kind="share", total=True, points=[["Rent", "$600 (60%)"], ["Food", "$250 (25%)"], ["Bus", "$150 (15%)"]]))
        self.assertEqual(page.notes, ())
        self.assertIn("Total $1,000", self.text(page))
        for change, arrow in (("(+8%)", True), ("(up 8%)", True), ("(from $4,200)", None), ("(8%)", False), ("-8%", False)):
            html = self.page(dict(type="numbers", items=[dict(label="Revenue", value="$4,860", change=change, trend="good")])).html
            up, down = icon_svg("arrow-up") in html, icon_svg("arrow-down") in html
            with self.subTest(change=change):
                self.assertEqual((up, down), {True: (True, False), False: (False, True), None: (False, False)}[arrow])

    def quiz(self, options, answer, **more):
        return self.page(dict(type="quiz", items=[dict(question="Which?", options=options, answer=answer, **more)]), kind="quiz")

    def test_a_quiz_takes_the_answer_letter_for_letter(self):
        for options, answer in ((["CO", "Co", "C"], "Co"), (["monday", "Monday"], "Monday"), (["Strasse", "Straße"], "Straße"), ([1789, 1815, 1848], "1789"), ([1789, 1815, 1848], 1789), (["Group A", "Group B"], "Group B")):
            with self.subTest(answer=answer):
                self.assertIn(f"Answer: {answer}.", self.text(self.quiz(options, answer)))
        self.assertIn("Answer: Paris.", self.text(self.quiz(["Paris", "Rome"], "paris")))
        self.assertIn("Answer: Group B.", self.text(self.quiz(["Group A", "Group B"], "B")))
        self.assertIn("Answer: A dog.", self.text(self.quiz(["A cat", "A dog"], "b")))
        for options, answer in ((["Vitamin A", "Vitamin C", "Vitamin D"], "C"), (["Team B", "Team A"], "A"), (["CO", "Co"], "co")):
            with self.subTest(answer=answer), self.assertRaises(ValueError):
                self.quiz(options, answer)

    def test_a_quiz_about_code_shows_the_code(self):
        self.assertIn("Answer: <br>", self.text(self.quiz(["<br>", "<p>", "<div>"], "<br>")))
        page = self.quiz(["**bold**", "*bold*", "_bold_"], "**bold**", why="> means greater than.")
        self.assertIn("**bold** Correct *bold*", self.text(page))
        self.assertIn("> means greater than.", self.text(page))
        self.assertIn("Answer: 5.", self.text(self.quiz([5, float("inf"), ""], 5)))        # what is no number is left out here as well

    def test_a_phone_number_is_dialled_without_what_stands_behind_it(self):
        def call(name, value, kind="contact"):
            found = re.search(r'href="tel:([^"]*)"', self.page(dict(type=kind, title="Contact", items=[[name, value]])).html)
            return found[1] if found else ""

        for name, value, number in (("Phone", "020 7946 0123 (9-5)", "02079460123"), ("Phone", "+1 555 010 0100 (8-5)", "+15550100100"), ("Phone", "0161 496 0000 (1)", "01614960000"), ("Telefon", "030 - 1234567", "0301234567"),
                                    ("Telefon", "22/123-45-67", "221234567"), ("Tel/Fax", "030 1234567", "0301234567"), ("Phone", "+44 (0)20 7946 0123", "+442079460123"), ("Phone", "555-0100 - 555-0101", ""), ("Phone", "61234 / 61235", ""),
                                    ("Telefax", "030 1234568", ""), ("Faks", "03-1234 5679", ""), ("TIN", "012-345-678-000", ""), ("BCA", "0123456789", ""), ("Immobilien-Nr.", "12345678", ""), ("Call us by", "14-03-26", "")):
            with self.subTest(name=name, value=value):
                self.assertEqual(call(name, value), number)
        for value in ("+10.000", "+10 000", "+100.000", "+1 250 000"):        # "more than 10,000 clients"
            with self.subTest(value=value):
                self.assertEqual(call("Clientes", value, "facts"), "")
        self.assertEqual(call("Ana", "+34 600 123 456", "facts"), "+34600123456")
        self.assertIn('href="tel:+49301234567"', self.page(dict(type="text", text="Hello."), button=dict(label="Call us", link="+49 30 1234567 (8-12)")).html)

    def test_arabic_digits_keep_the_order_in_which_they_are_dialled(self):
        self.assertIn('<bdo dir="ltr">٠٥٠-١٢٣-٤٥٦٧</bdo>', self.page(dict(type="contact", items=[["جوال", "٠٥٠-١٢٣-٤٥٦٧"]]), language="ar").html)
        self.assertIn('<bdi dir="ltr">۰۲۱-۸۸۷۷۶۶۵۵</bdi>', self.page(dict(type="text", text="با شماره ۰۲۱-۸۸۷۷۶۶۵۵ تماس بگیرید"), language="fa").html)

    def test_a_contact_line_may_be_one_text(self):
        page = self.page(dict(type="contact", title="Contact", items=["Phone: 030 1234567", "Email: rosa@rosa-bakery.de", "Main Street 5, Berlin", ["Web", "www.rosa-bakery.de"]]))
        self.assertEqual(page.notes, ())
        for address in ("tel:0301234567", "mailto:rosa@rosa-bakery.de", "https://www.rosa-bakery.de"):
            self.assertIn(f'href="{address}"', page.html)

    def test_stars_and_signs_stay(self):
        page = self.page(dict(type="table", columns=["Hotel", "Stars"], rows=[["Adler", "*****"], ["Post", "***"], ["Krone", "****"]]), title="Hotel Adler *****")
        self.assertIn("Adler ***** Post *** Krone ****", self.text(page))
        self.assertIn("<h1>Hotel Adler *****</h1>", re.sub(r"<h1[^>]*>", "<h1>", page.html))
        self.assertIn("<strong>Note:</strong>", self.page(dict(type="text", text="**Note:** closed on Monday.")).html)
        self.assertIn("> means greater than", self.text(self.page(dict(type="text", text="> means greater than\n< means less than"))))

    def test_words_that_only_look_like_a_gap(self):
        for text, language in (("Tres noches en Roma, TODO INCLUIDO", "es"), ("XXX Carrera Popular de Lugo", "es"), ("TODO dia, às 18h.", "pt"), ("If x<y and y>z, then x<z.", "en"), ("Enter through the gate here", "en")):
            with self.subTest(text=text):
                self.assertEqual(self.page(dict(type="note", text=text), language=language).blanks, ())
        for text in ("TODO: add the price", "TODO", "Price: TODO", "RM XXX a month", "Ask <your name>", "Enter your name here"):
            with self.subTest(text=text):
                self.assertTrue(self.page(dict(type="note", text=text)).blanks)
        page = self.page(dict(type="text", text="Hello."), button=dict(label="Add your review here", link="https://bakery-raffle.co.uk/review"))
        self.assertEqual((page.blanks, page.notes), ((), ()))

    def test_what_the_page_writes_itself_is_not_called_missing(self):
        for block, language in ((dict(type="steps", items=[{"title": "Step 1: Call us"}, {"title": "Step 2: Pick it up"}]), "en"), (dict(type="steps", items=["مرحله ۱: زنگ بزنید", "مرحله ۲: تحویل بگیرید"]), "fa"),
                                (dict(type="questions", items=[["1. Do you deliver?", "Yes, every day."]]), "en"), (dict(type="compare", columns=["", "A", "B"], rows=[["گارانتی", "دارد", "ندارد"]]), "fa"),
                                (dict(type="compare", columns=["", "A", "B"], rows=[["Wi-Fi", "✓", "x"], ["Bar", "true", "false"]]), "en")):
            with self.subTest(block=block):
                self.assertEqual(self.page(block, language=language).notes, ())

    def test_a_shop_in_a_famous_city_is_no_trip(self):
        for brief in ("غذای خانگی در شیراز، ۷ روز هفته", "visit our art gallery in Isfahan", "food delivery in Istanbul within 2 days", "car parts Istanbul, delivery in 2 days"):
            with self.subTest(brief=brief):
                self.assertEqual(match_brief(brief).kind, "business")
        for brief in ("یک هفته در شیراز با خانواده", "visit Isfahan with kids, 4 days", "our 3 days in Istanbul with the kids"):
            with self.subTest(brief=brief):
                self.assertEqual(match_brief(brief).kind, "trip")

    def test_columns_above_and_below_zero_hide_values_that_touch(self):
        def hidden(points, unit, step, language="en"):
            html = self.page(dict(type="chart", kind="columns", points=points, unit=unit), language=language).html
            return f"v{step}" in re.search(r'<div class="cols([^"]*)"', html)[1].split()

        months = "Jan Feb Mar Apr May Jun Jul Aug".split()
        phone, wide = _STEPS.index(21.8) + 1, len(_STEPS)
        cash = [[month, value] for month, value in zip(months, (125000, -48000, 131000, -52000, 118000, -15000, 129000, -9000))]
        self.assertTrue(hidden(cash, "USD", phone))
        self.assertFalse(hidden(cash, "USD", wide))
        self.assertTrue(hidden([["بهار", 12500], ["تابستان", -3400], ["پاییز", 8900], ["زمستان", -1200]], "هزار تومان", phone, "fa"))
        self.assertFalse(hidden([["Jan", 12], ["Feb", -4], ["Mar", 13]], "", phone))

    def test_a_name_stands_beside_its_own_line_or_in_the_legend(self):
        def named(ends):
            start = [["Aug", *(end - 9 - index for index, end in enumerate(ends))], ["Dec", *ends]]
            return re.findall(r'<span class="end[^"]*" style="--at:([\d.]+)%', self.page(dict(type="chart", kind="line", series=["Reds", "Blues", "Greens", "Whites"][:len(ends)], points=start)).html)

        for ends in ((21, 21, 20, 23), (50, 61, 51, 50), (70, 70)):
            with self.subTest(ends=ends):
                self.assertEqual(named(ends), [])
        self.assertEqual(len(named((20, 40, 60))), 3)
        self.assertEqual(len(named((60, 64))), 2)

    def test_paper_has_the_answers_of_a_quiz(self):
        quiz = dict(type="quiz", questions=[dict(question="Which planet is the largest?", options=["Mars", "Jupiter"], answer="Jupiter", why="It is eleven times as wide as the Earth.")])
        html = self.page(quiz, kind="quiz").html
        self.assertRegex(html, r'<ol class="solved"[^>]*><li><b>[^<]+</b></li><li>1\. <b>Jupiter</b> It is eleven times')
        self.assertIn(".solved{display:none}@media print{.solved{display:grid", html)

    def test_two_buttons_with_numbers_that_a_sentence_names_are_printed_once_but_twice_on_a_notice(self):
        page = dict(language="en", page="business", title="Lost: Rex", buttons=[dict(label="Ellie: 07700 900 341", link="07700 900 341")], sections=[
            dict(type="steps", items=["Ring Ellie on [07700 900 341](tel:07700900341)."]), dict(type="contact", button=dict(label="Ellie: 07700 900 341", link="07700 900 341"))])
        buttons = re.findall(r'<a class="btn[^>]*>', starter.render_starter(page, ".").html)
        self.assertEqual([' data-to=""' in button for button in buttons], [False, True])
        buttons = re.findall(r'<a class="btn[^>]*>', starter.render_starter({**page, "page": "notice"}, ".").html)
        self.assertEqual([' data-to=""' in button for button in buttons], [True, True], "whoever finds the dog must see the number at the top")

    def test_paper_shows_every_name_and_value_of_many_columns(self):
        votes = [[name, 400 - 30 * index] for index, name in enumerate("Alvarez Brown Chen Dubois Eriksson Fernandez Goldberg Hoffmann Ivanova Johnson".split())]
        self.assertIn('<details class="data printed">', self.page(dict(type="chart", kind="columns", points=votes)).html)
        self.assertIn('<details class="data printed">', self.page(dict(type="chart", kind="columns", series=["2024", "2025"], points=[["North", 20, 24], ["South", 30, 33]])).html)
        months = [[name, 200 + 9 * index] for index, name in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split())]
        for points in (votes[:4], months):       # the drawing itself says it all
            self.assertNotIn('class="data printed"', self.page(dict(type="chart", kind="columns", points=points)).html)

    def test_the_lines_of_a_total_stand_below_each_other_on_a_phone(self):
        html = self.page(dict(type="table", columns=["Work", "Hours", "Price", "Amount"], rows=[["Paint", 2, "€50", "€100"], ["Floor", 1, "€50", "€50"]], sum="Amount", tax="VAT 20%"), kind="invoice").html
        self.assertIn(".stack tfoot{display:block;width:100%}.stack tfoot tr{display:flex", html)
        self.assertEqual(len(re.findall(r"<tr", re.search(r"<tfoot.*?</tfoot>", html, re.S)[0])), 3)


class SixthReviewTests(unittest.TestCase):
    """Two readers compared the code before and after the fifth repairs. These are the things that had become worse."""

    page, text, total, bill = HardInputTests.page, HardInputTests.text, FourthReviewTests.total, FifthReviewTests.bill

    def test_the_amounts_beside_a_number_with_three_decimals_decide(self):
        for cells, language, total in ((("1,250", "2", "1,500"), "de", "4,750"), (("1,500", 3, "1,250"), "es", "5,750"), (("1,250 km", "300 km"), "sv", "1,550 km"), (("1,250 kg", "300 kg"), "da", "1,550 kg"),
                                       (("1,250 kg", "2 kg"), "da", "3,250 kg"), (("3,500", "200", "60"), "es", "3,760")):
            with self.subTest(cells=cells, language=language):
                self.assertIn(total, self.total(*cells, language=language).replace("\u00a0", " "))
        page = self.page(dict(type="table", columns=["Concepto", "Importe (€)"], rows=[["Alquiler", "3,500"], ["Luz", "20"]], sum="Importe (€)"), language="es")
        self.assertIn("3,520", self.text(page))

    def test_the_unit_of_a_chart_does_not_change_what_was_written(self):
        for unit, values, language, shown in (("€/l", ("1.799", "1.859"), "en", "1.799 €/l"), ("€/l", ("1,799", "1,859"), "de", "1,799 €/l"), ("$", ("1.085", "1.092"), "en", "$1.085"), ("Mio. €", ("1,250", "1,300"), "de", "1,25 Mio. €"),
                                              ("km", ("1,250", "1,400", "900"), "de", "1.250 km"), ("kg", ("2,500", "3,100", "850"), "pt", "2.500 kg"), ("kg", ("1,250", "2", "0,900"), "de", "1,25 kg"), ("ft", ("1,250", 2, 3), "es", "1,25 ft"),
                                              ("Besucher", ("1,200", "1,500", "1,050"), "de", "1.200 Besucher")):
            page = self.page(dict(type="chart", kind="columns", unit=unit, points=[[f"M{index}", value] for index, value in enumerate(values)]), language=language)
            with self.subTest(unit=unit, values=values):
                self.assertIn(shown, self.text(page).replace("\u00a0", " "))
                self.assertEqual(page.notes, ())

    def test_a_total_above_or_between_its_parts_is_counted_once(self):
        for rows in ((("Total project", "$900"), ("Design", "$600"), ("Build", "$300")), (("Design", "$600"), ("Total project", "$900"), ("Build", "$300"))):
            with self.subTest(rows=rows):
                self.assertEqual(self.bill(*rows)[0], "$900")
        self.assertEqual(self.bill(("Ball set", "$25"), ("Net", "$25"), ("Two rackets", "$80"))[0], "$130")         # a net for tennis

    def test_less_than_five_is_not_minus_five(self):
        for cells, language, total in ((("menos de 5 €", "12 €"), "es", "17"), (("meno di 5 €", "12 €"), "it", "17"), (("moins de 5 €", "12 €"), "fr", "17"), (("12 €", "menos 5 €"), "es", "7")):
            with self.subTest(cells=cells):
                self.assertIn(total + "\u00a0€", self.total(*cells, language=language).replace(" €", "\u00a0€"))

    def test_only_what_is_taken_off_needs_a_minus(self):
        for name, language in (("Paid social ads", "en"), ("Paid leave", "en"), ("Less than truckload freight", "en"), ("Potongan rambut", "ms")):
            with self.subTest(name=name):
                self.assertEqual(self.bill(("Work", "$400"), (name, "$45"), language=language)[0], "$445")
        for amount in ("$45 (10% off)", "$45 (off-peak)", "$45 (no discount)", "$45 after discount", "$45 (less than 1 hour)", "$45 (3 x 15)", "$45 (10x15 cm)", "$45 an item"):
            with self.subTest(amount=amount):
                self.assertEqual(self.bill(("Work", "$400"), ("Coat", amount))[0], "$445")
        for name, amount, advice in (("Voucher", "$45.00 off", '"-$45.00"'), ("Voucher", "less $45", '"-$45"'), ("Voucher", "$45 (discount)", '"-$45"'), ("Paid already", "$45", '"-$45"'), ("Paid (cash)", "$45", '"-$45"')):
            foot, notes = self.bill(("Work", "$400"), (name, amount))
            with self.subTest(name=name, amount=amount):
                self.assertEqual(foot, "")
                self.assertIn(f"with a minus sign, such as {advice}", " ".join(notes))

    def test_prices_per_foot_and_factors_can_be_drawn(self):
        for values in (("$210 per sq ft", "$185 per sq ft"), ("$20 per ft", "$30 per ft"), ("x2", "x3"), ("12 (2x6)", "24 (4x6)")):
            with self.subTest(values=values):
                self.assertEqual(self.page(dict(type="chart", kind="bars", points=[["Oak", values[0]], ["Elm", values[1]]])).notes, ())

    def link(self, name, value, kind="contact"):
        found = re.search(r'href="tel:([^"]+)"', self.page(dict(type=kind, title="Contact", items=[[name, value]]), kind="business").html)
        return found[1] if found else ""

    def test_a_number_keeps_its_link_however_it_is_grouped(self):
        for value, number in (("+1 (555) 123 - 4567", "+15551234567"), ("(555) 123 - 4567", "5551234567"), ("0812 - 3456 - 7890", "081234567890"), ("+7 (495) 123 - 45 - 67", "+74951234567"), ("+49 89 1234 - 0", "+498912340"), ("011 4321 - 5678", "01143215678"),
                              ("038456/12345", "03845612345"), ("038456 / 12345", "03845612345"), ("04321/1234", "043211234"), ("030/12 34 56", "030123456")):
            page = self.page(dict(type="contact", title="Contact", items=[["Address", "Main St 1"]], button={"label": "Call us", "link": value}), kind="business")
            with self.subTest(value=value):
                self.assertEqual(self.link("Phone", value), number)
                self.assertIn(f'href="tel:{number}"', page.html)
        for value in ("555 0100 / 555 0101", "030 1234567 / 68", "555 0100 - 555 0101", "030 1234567 - 68"):
            with self.subTest(value=value):
                self.assertEqual(self.link("Phone", value), "")
                with self.assertRaisesRegex(ValueError, "two phone numbers"):
                    self.page(dict(type="contact", title="Contact", items=[["Address", "Main St 1"]], button={"label": "Call us", "link": value}), kind="business")
        for name, value, number in (("Mobilnummer", "912 34 567", "91234567"), ("Mobiltlf", "912 34 567", "91234567"), ("Телефон", "22-33-44", "223344"), ("Reception", "+376 712 345", "+376712345"), ("Mobilität", "912 34 567", ""), ("Call us by", "14-03-26", "")):
            with self.subTest(name=name):
                self.assertEqual(self.link(name, value), number)
        self.assertEqual(self.link("Clients", "+250 000 000", "facts"), "")

    def gaps(self, *sections, language="en"):
        return starter.open_points({"page": "business", "language": language, "title": "Bakery", "sections": list(sections)})[0]

    def test_a_gap_is_found_wherever_it_stands(self):
        for text in ("Call us at TODO", "Phone TODO", "Address (TODO)", "TODO phone number", "TODO - address", "Our address is TODO and we open at 9", "Phone: TODO, ask Ann", "Invoice INV<number>", "Price (in €)<amount>", "2026<month>", "Dear<your name>"):
            with self.subTest(text=text):
                self.assertEqual(len(self.gaps({"type": "facts", "items": [["Item", text]]})), 1)
        for text in ("PARA TODO EL MUNDO", "Hay de TODO", "TODO incluido", "O DIA TODO", "TODO a 1 €", "Make a TODO list", "if x<y and y>z", "if (a)<b and b>c"):
            with self.subTest(text=text):
                self.assertEqual(self.gaps({"type": "facts", "items": [["Item", text]]}), ())

    def test_a_link_does_not_hide_a_gap_in_its_name(self):
        address = "https://bakery-raffle.co.uk"
        self.assertEqual(len(self.gaps({"type": "links", "items": [{"title": "[Name of the shop]", "link": address}, {"title": "TBD", "link": address}]})), 2)
        for label, open_ in (("Insert button text here", True), ("Your text here", True), ("Enter label here", True), ("Add your review here", False), ("Order here", False)):
            section = {"type": "text", "title": "Bread", "text": "Fresh every day.", "button": {"label": label, "link": address}}
            with self.subTest(label=label):
                self.assertEqual(bool(self.gaps(section)), open_)
                self.assertEqual('class="todo"' in self.page(section, kind="business").html, open_)

    def test_a_name_without_a_value_is_reported_in_a_plain_line_too(self):
        notes = self.page(dict(type="contact", title="Contact", items=["Address: Main St 1", "Phone:", "Email:", "Monday to Friday"]), kind="business").notes
        self.assertEqual([note.split('"')[1] for note in notes if "has no value" in note], ["Phone", "Email"])

    def right(self, options, answer):
        page = self.page(dict(type="quiz", title="Quiz", items=[dict(question="What is it?", options=options, answer=answer, why="Because.")]), kind="quiz")
        return unescape(re.search(r"<label class=ok>.*?<span>(.*?)</span>", page.html)[1])

    def test_an_article_is_no_name(self):
        for options, answer, right in ((["Our nearest star", "A planet", "A moon"], "A", "Our nearest star"), (["Por la mañana", "A mediodía", "A medianoche"], "a", "Por la mañana"), (["100 °C", "50 °C", "212 K"], "C", "212 K")):
            with self.subTest(options=options):
                self.assertEqual(self.right(options, answer), right)
        for options, answer in ((["Vitamin C", "Vitamin A", "Vitamin D"], "A"), (["C major", "A minor", "G major"], "A"), (["Type O", "Type A", "Type B"], "A")):
            with self.subTest(options=options), self.assertRaisesRegex(ValueError, "may be a place in the list or a name"):
                self.right(options, answer)

    def test_travellers_speak_of_themselves(self):
        for brief in ("Our holiday in Istanbul, 5 days", "The best parts of Istanbul: a city guide", "We are going to Istanbul for 4 days", "Our visit to Isfahan"):
            with self.subTest(brief=brief):
                self.assertEqual(match_brief(brief).kind, "trip")
        self.assertNotEqual(match_brief("Car parts in Istanbul, visit our shop").kind, "trip")

    def test_marks_stay_out_of_the_words(self):
        self.assertNotIn("&gt; We", self.page(dict(type="quote", text="<b>Anna wrote:</b>\n> We loved it.")).html)
        self.assertIn("&gt; means more", self.page(dict(type="text", title="Signs", text="< means less\n> means more")).html)
        self.assertIn("<strong>Total:</strong><strong>$50</strong>", self.page(dict(type="text", title="Bill", text="**Total:****$50**")).html)


class SeventhReviewTests(unittest.TestCase):
    """What the reviewers of the short way found on the JSON way too."""

    def test_a_heading_between_the_jobs_is_no_job(self):
        rows = [["Kitchen"], ["Doors", "Done"], ["Tiles", "Done"], ["Bath"], ["Tap", "Open"]]
        html = page_of(page="plan", sections=[{"type": "table", "columns": ["Job", "State"], "states": {"Done": "good", "Open": "open"}, "rows": rows}]).html
        self.assertRegex(re.sub(r"<[^>]+>", " ", html), r"2\s*/\s*3")

    def test_a_count_before_a_price_is_not_the_price(self):
        for text in ("2 x RM300", "2 pcs RM300", "3 days, RM300"):
            self.assertIsNone(read_number(text), text)
        self.assertEqual(read_number("RM300 (2 pcs)"), 300)

    def test_three_decimals_in_every_number(self):
        self.assertEqual(decimal_sign(["7.352 km", "6.125 km", "8.250 km"], "en"), ".")

    def test_what_has_no_sum_gets_none(self):
        for values in (("12 °C", "14 °C"), ("18 €/kg", "9 €/kg"), ("50 km/h", "60 km/h")):
            page = section(type="chart", total=True, points=[["a", values[0]], ["b", values[1]]])
            self.assertNotIn('class="sums"', page.html)
            self.assertIn("have no sum", str(page.notes))

    def test_a_tax_that_is_included_is_not_added(self):
        page = section(type="table", columns=["Work", "Amount"], sum="Amount", rows=[["Doors", "$600"], ["Fitting", "$180"]], tax="VAT 20% included")
        self.assertIn("$780", page.html)
        self.assertNotIn("$936", page.html)
        self.assertIn("adds no tax", str(page.notes))

    def test_a_discount_in_percent_is_worked_out_for_the_author(self):
        page = section(type="table", columns=["Work", "Amount"], sum="Amount", rows=[["Doors", "$600"], ["Fitting", "$180"], ["Discount", "-10%"]])
        self.assertIn("-$78", str(page.notes))

    def test_a_deposit_comes_off_behind_the_tax(self):
        table = {"type": "table", "columns": ["Work", "Amount"], "sum": "Amount", "rows": [["Doors", "$600"], ["Fitting", "$180"]], "tax": "VAT 20%"}
        html = page_of(page="invoice", sections=[{**table, "paid": [["Deposit", "$300"]]}]).html
        self.assertRegex(html, r"<dt>Still to pay</dt><dd[^>]*>\$636<")
        self.assertIn("$936", html)
        self.assertIn('"paid" needs', str(page_of(page="invoice", sections=[{**table, "paid": "$300"}]).notes))

    def test_bold_and_italic_at_once(self):
        self.assertIn("<strong>very</strong> good", section(type="text", text="***very*** good").html)


class FigureTests(unittest.TestCase):
    """What two sceptics fed to the finished tool. Every line gave a wrong figure without a word."""

    def test_units_and_currencies_that_differ_are_not_added(self):
        for cells, language in ((("50p", "£2.50"), "en"), (("20 USD", "30 EUR"), "en"), (("RM 20", "AED 30"), "en"), (("500 MB", "2 GB"), "en"), (("₹1.2 Cr", "₹50 L"), "en"), (("10 hours", "3 pages"), "en"),
                                (("30 Minuten", "2 Stunden"), "de"), (("۳۰ دقیقه", "۲ ساعت"), "fa"), (("۵۰۰ گرم", "۲ کیلوگرم"), "fa"), (("30 minit", "2 jam"), "ms"), (("$5/month", "$60/year"), "en"),
                                (("5000円", "3万円"), "ja"), (("$1.2M", 900), "en")):
            with self.subTest(cells=cells):
                self.assertIsNone(total_of(*cells, language=language))
        with self.assertRaisesRegex(ValueError, "mixes units"):
            section(type="chart", kind="bars", points=[["A", "500 MB"], ["B", "2 GB"]])

    def test_the_decimal_sign_is_the_one_the_text_proves(self):
        for cells, language, total in ((("1.085", "1.041", 1), "en", "3.126"), (("3.875", "4"), "en", "7.875"), (("$4,607.260", "$675.929"), "en", "$5,283.189"), (("۱٫۲۵۰", "۵"), "fa", "۶٫۲۵۰"),
                                       (("1 250,500", "900"), "fr", "2 150,500"), (("1.250.000 تومان", "750.000 تومان"), "fa", "2,000,000 تومان"), (("5万円", "3万円"), "ja", "8万円")):
            with self.subTest(cells=cells):
                self.assertEqual(total_of(*cells, language=language).replace("٬", ",").replace(".000.000", ",000,000"), total)
        self.assertEqual((decimal_sign(["1.250"], "de"), decimal_sign(["1,250 kg"], "de"), decimal_sign(["1,250", "900"], "fr"), decimal_sign(["12", "x"], "en")), (",", ",", ".", ""))

    def test_a_dot_after_a_currency_is_no_decimal_sign(self):
        """Rs.500 was once read as 0.5, and the invoice showed Rs0.65 thousand."""
        for amounts, language, total in ((["Rs.500", "Rs.1500"], "en", 2000), (["Rs.1,500", "Rs.500"], "en", 2000), (["Rp.50.000", "Rp.20.000"], "id", 70000), (["kr.500", "kr.20"], "da", 520), (["$.50", "$.25"], "en", 0.75)):
            with self.subTest(amounts=amounts):
                mark = decimal_sign(amounts, language)
                self.assertEqual(sum(parse_number(amount, mark)[0] for amount in amounts), total)
        self.assertIn("2,000", total_of("Rs.500", "Rs.1500"))

    def test_a_total_carries_only_what_is_true_for_all(self):
        for cells, total in ((("$100 paid", "$50 due"), "$150"), (("Deposit $50", "Balance $100"), "$150"), (("2 adults", "3 children"), "5"), (("5 kg", 3), "8 kg"), (("US$20", "30 USD"), "US$50"),
                             (("(20 USD)", "100 USD"), "80 USD"), (("$1.2M", "$2.3M", "$0.5M"), "$4.0M")):
            with self.subTest(cells=cells):
                self.assertEqual(total_of(*cells), total)

    def test_a_subtotal_is_not_counted_twice(self):
        page = section(type="table", columns=["Item", "Amount"], sum="Amount", rows=[["Design", "$100"], ["Print", "$50"], ["Subtotal", "$150"], ["Tax 10%", "$15"]])
        self.assertIn(">$165</td>", page.html)
        self.assertEqual(page.notes, page.hints)
        page = section(type="table", columns=["No", "Item", "Amount"], sum="Amount", rows=[["1", "Design", "$100"], ["2", "Print", "$50"], ["", "Total", "$150"]])
        self.assertNotIn("<tfoot", page.html)
        page = section(type="table", columns=["", "Amount"], sum="Amount", rows=[["a", 100], ["b", 50], ["c", 30], ["Everything", 180]])
        self.assertNotIn("<tfoot", page.html)
        self.assertIn("is the sum of the others", page.notes[0])
        # Of three amounts the last one may be as much as the others by chance, so it counts, with a note.
        page = section(type="table", columns=["Work", "Amount"], sum="Amount", rows=[["Design", "$10"], ["Print", "$20"], ["Delivery", "$30"]])
        self.assertIn(">$60</td>", page.html)
        self.assertIn("as much as the others together", page.hints[0])
        self.assertIn("<tfoot", section(type="table", columns=["", "Amount"], sum="Amount", rows=[["a", 1], ["b", 1], ["c", 2]]).html)
        for name in ("Net total", "Amount due", "Zwischensumme", "Montant total", "Suma total", "جمع نهایی", "مبلغ کل", "المجموع الكلي", "कुल योग", "Genel toplam", "Jumlah besar", "Jumlah keseluruhan", "Общий итог", "合计"):
            self.assertTrue(is_total(name), name)
        for name in ("Totally new roof", "Jumlah pelawat", "مجموعه تلویزیونی", "Summer hats", "Balance bike", "Gesamtschule"):
            self.assertFalse(is_total(name), name)

    def test_progress_reads_a_value_and_its_goal(self):
        def percent(point):
            return re.search(r"</b><b>([^<]*)</b>", section(type="chart", kind="progress", points=[point]).html)[1]
        for point, shown in ((["Tasks", "8 of 10"], "80%"), (["Tests", "45 out of 60"], "75%"), (["Tests", "3/4"], "75%"), ({"label": "Tasks", "value": 8, "total": 10}, "80%"), (["Done", 1, 8], "13%"), (["Done", "40%"], "40%")):
            self.assertEqual(percent(point), shown, point)
        with self.assertRaisesRegex(ValueError, "needs a value and a goal"):
            percent(["Books", "12 books"])

    def test_a_share_is_a_part_of_the_whole(self):
        def shares(points, **more):
            page = section(type="chart", kind="share", points=points, **more)
            return re.findall(r'class="pct">([^<]*)<', page.html), page.notes
        found, notes = shares([["A", 30], ["B", 70], ["Total", 100]])
        self.assertEqual(found, ["30%", "70%"])
        self.assertIn("is the whole", notes[0])
        found, notes = shares([["A", 50], ["B", "n/a"], ["C", 50]])
        self.assertEqual(found, ["50%", "50%"])
        self.assertIn('no number for "B"', notes[0])
        self.assertIn("only the first is drawn", shares([["A", 30, 40], ["B", 70, 60]])[1][0])
        self.assertIn("do not add up to 100", shares([["A", 60], ["B", 55]], unit="percent")[1][0])
        with self.assertRaisesRegex(ValueError, "below zero"):
            shares([["A", 50], ["B", -10], ["C", 60]])

    def test_only_the_point_that_was_named_is_marked(self):
        def marked(asked, points):
            page = section(type="chart", kind="columns", highlight=asked, points=points)
            return re.findall(r'class="name on">([^<]*)<', page.html), page.notes
        self.assertEqual(marked(2022, [["2021", 5], ["2022", 3], ["2023", 9]]), (["2022"], ()))
        found, notes = marked("Sunday", [["Sat", 5], ["Sun", 3], ["Mon", 9]])
        self.assertEqual(found, [])
        self.assertIn('"highlight" is "Sunday", which is not one of the points Sat, Sun, Mon', notes[0])

    def test_a_value_stays_as_it_was_written(self):
        def shown(unit, *values):
            return re.findall(r'class="val[^"]*">([^<]*)<', section(type="chart", kind="bars", unit=unit, points=[[f"p{index}", value] for index, value in enumerate(values)]).html)
        self.assertEqual(shown("hours", "3-5", "10", "50+"), ["3-5 hours", "10 hours", "50+ hours"])
        self.assertEqual(shown("$", 0.0025, 0.01), ["$0.0025", "$0.01"])
        self.assertEqual(shown("€", 1.759, 1.9), ["€1.759", "€1.90"])

    def test_a_chart_total_keeps_its_currency_and_size(self):
        def sums(points, **more):
            return re.findall(r"<dd>([^<]*)</dd>", section(type="chart", total=True, points=points, **more).html)[:2]
        self.assertEqual(sums([["Mon", "$1.2M"], ["Tue", "$2.3M"], ["Wed", "$0.5M"]]), ["$4.0M", "$1.33M"])
        self.assertEqual(sums([["2019", "1.2 million"], ["2020", "3 million"]]), ["4.2 million", "2.1 million"])
        self.assertEqual(sums([["Mon", "$890"], ["Tue", "$1,120"]]), ["$2,010", "$1,005"])
        self.assertEqual(sums([["Mon", 100], ["Tue", 101]], unit="$"), ["$201", "$100.50"])
        html = section(type="chart", total=True, points=[["A", 1], ["B", 1], ["C", 1]], highlight="A").html
        self.assertIn("<dt>A / Total</dt><dd>33%</dd>", html)

    def test_the_bars_of_a_table_use_the_sign_of_the_column(self):
        def bars(*cells, language="en"):
            page = page_of(language=language, sections=[{"type": "table", "columns": ["Item", "W"], "bar": "W", "rows": [[f"r{index}", cell] for index, cell in enumerate(cells)]}])
            return re.findall(r'style="width:([\d.]+)%"', page.html), page.notes
        self.assertEqual(bars("1.250 kg", "0.750 kg")[0], ["100.0", "60.0"])
        self.assertEqual(bars("1,250 kg", "0,750 kg", language="de")[0], ["100.0", "60.0"])
        found, notes = bars("7:30", "8", "6")
        self.assertEqual(found, [])
        self.assertIn("not every value", notes[0])

    def test_a_number_that_only_names_something_has_no_thousands_sign(self):
        table = section(type="table", columns=["Year", "Event"], rows=[[1789, "Revolution"], [1914, "War"], [1969, "Moon"]]).html
        self.assertIn(">1789</th>", table)
        self.assertIn(">1914</th>", table)
        self.assertIn(">1885</dd>", section(type="numbers", items=[{"label": "Founded", "value": 1885}]).html)
        html = section(type="table", columns=["Client", "Order no.", "Postcode", "Phone", "Visits"], rows=[["A", 10234, 50450, 60123456789, 12400]]).html
        for shown in (">10234<", ">50450<", ">60123456789<", ">12,400<"):
            self.assertIn(shown, html)
        self.assertIn(">1885<", section(type="compare", columns=["A", "B"], rows=[["Founded", 1885, 1920]]).html)
        for name, number in (("Last year", 1885), ("Number of visitors", 12400), ("Mobile", 12400), ("Average order", 12400), ("Número de visitas", 12400), ("سال گذشته", 12400)):
            self.assertFalse(is_reference(name, number), name)

    def test_before_and_after_keep_a_scale_of_their_own_below_zero(self):
        html = section(type="chart", kind="before-after", series=["Before", "After"], points=[["Profit", "-$5M", "$10M"], ["Staff", "900", "1000"]]).html
        self.assertEqual(html.count('class="cols'), 2)
        self.assertNotIn("--size:0.", html)


class ChangeArrowTests(unittest.TestCase):
    def test_the_arrow_follows_the_words_and_not_the_verdict(self):
        for change, down in {"3 more": False, "3 fewer": True, "5 hours shorter": True, "naik 8%": False, "bertambah 12": False, "berkurang 3": True, "lebih rendah": True, "5 jam lebih rendah": True,
                             "daha az": True, "daha fazla": False, "más bajo": True, "más que ayer": False, "plus bas": True, "plus que hier": False, "۱۲ تا بیشتر": False, "۵ ساعت کمتر": True}.items():
            with self.subTest(change=change):
                page = page_of(sections=[{"type": "numbers", "items": [{"label": "A", "value": "4", "change": change, "trend": "good"}]}])
                self.assertEqual(icon_svg("arrow-down") in page.html, down)
                self.assertEqual(icon_svg("arrow-up") in page.html, not down)

    def test_a_fall_never_gets_an_arrow_up_and_no_direction_gets_none(self):
        def arrows(change, trend):
            html = section(type="numbers", items=[{"label": "A", "value": "4", "change": change, "trend": trend}]).html
            return icon_svg("arrow-down") in html, icon_svg("arrow-up") in html
        for change in ("lost 40 customers", "shrank by 5%", "dipped 3%", "5% under target", "8% loss", "↓ 8%", "▼ 8%", "minus 8%", "\u20118% vs May", "bajó un 8%", "baisse de 8 %", "um 8 % gesunken",
                       "8 % düştü", "۸٪ افت", "انخفاض ٨٪", "8% गिरावट", "turun 8%"):
            self.assertEqual(arrows(change, "bad"), (True, False), change)
        for change in ("no change", "same as last week", "30% faster than last year", "12 of 24 million", "حدود ۱۴٪ از درآمد"):
            self.assertEqual(arrows(change, "good"), (False, False), change)
        self.assertEqual(arrows("halved since May", "good"), (True, False))
        self.assertEqual(arrows("5%", "up"), (False, True))


class MarkupTests(unittest.TestCase):
    """What a reader with a phone, a keyboard, a screen reader or a right-to-left page would meet."""

    def test_a_phone_number_keeps_its_order_on_a_right_to_left_page(self):
        def shown(text, language="fa"):
            return re.search(r'<div class="text"><p>(.*?)</p>', page_of(language=language, sections=[{"type": "text", "text": text}]).html)[1]
        for number in ("+98 912 345 6789", "0912 345 6789", "0912-345-6789", "۰۹۱۲ ۳۴۵ ۶۷۸۹", "6037 9911 2233 4455", "IR06 0170 0000 0010", "-3%"):
            self.assertIn(f'<bdi dir="ltr">{number}</bdi>', shown(f"با {number} تماس"), number)
            self.assertNotIn("<bdi", shown(f"Call {number}", "en"))
        for plain in ("۲۰۲۴ ۱۵ نفر", "از 10-15 نفر", "کد ۱۲۳۴"):
            self.assertNotIn("<bdi", shown(plain), plain)

    def test_looking_at_a_quiz_answer_does_not_choose_it(self):
        html = section(type="quiz", items=[{"question": "2+2?", "options": ["3", "4"], "answer": "4", "why": "Count."}]).html
        self.assertNotIn('type="radio"', html)
        self.assertEqual(html.count('<input type="checkbox">'), 2)
        self.assertRegex(html, r'<div aria-live="polite"><p class="why">')

    def test_a_link_never_stands_in_a_link(self):
        words = "See the [map](https://map.example)"
        page = page_of(site={"name": words}, sections=[
            {"type": "links", "items": [{"title": words, "link": "https://a.example", "text": words}]},
            {"type": "gallery", "items": [{"title": words, "link": "https://b.example"}]},
            {"type": "facts", "items": [{"label": "Where", "value": words, "link": "https://c.example"}]},
            {"type": "contact", "button": {"label": words, "link": "https://d.example"}}])
        depth = 0
        for sign in re.findall(r"<(/?)a[ >]", page.html):
            depth += -1 if sign else 1
            self.assertIn(depth, (0, 1))

    def test_a_cycle_says_that_it_starts_again(self):
        page = section(type="diagram", shape="cycle", items=[["Sun", "a"], ["Vapour", "b"], ["Rain", "c"]])
        self.assertIn('</span> 1. Sun</p></li></ol>', page.html)
        self.assertNotIn('class="again"', section(type="diagram", items=[["Sun", "a"], ["Rain", "c"]]).html)

    def test_no_heading_is_empty_or_skips_a_level(self):
        page = page_of(sections=[
            {"type": "timeline", "items": [{"when": "9:00", "text": "Doors open"}]}, {"type": "cards", "items": [{"text": "Only text"}]},
            {"type": "people", "items": [{"name": "Ada", "role": "Cook"}]}, {"type": "menu", "items": [{"price": "$5"}]},
            {"type": "chart", "title": "Work", "kind": "before-after", "series": ["Before", "After"], "points": [["Calls", 4, 5]]}])
        self.assertNotRegex(page.html, r"<h\d[^>]*></h\d>|<h4")
        self.assertIn('<h3 aria-level="2">Ada</h3>', page.html)
        self.assertIn("item 1 has no title", " ".join(page.notes))

    def test_steps_say_their_number(self):
        html = section(type="steps", items=[["Mix", "well"], ["Bake", "long"]]).html
        self.assertIn('<ol class="steps" role="list"><li><span class="n">1</span>', html)

    def test_the_drawing_of_a_chart_stays_in_high_contrast(self):
        self.assertIn("@media(forced-colors:active)", page_of().html)

    def test_the_menu_of_a_page_stays_on_a_narrow_screen(self):
        css = starter_css("wide", COLORS["forest"], "plain", "light", "en")
        self.assertNotRegex(css.split("@media print")[0], r"\.top nav\{display:none")

    def test_a_picture_elsewhere_is_never_opened(self):
        with patch.object(Path, "read_bytes", side_effect=AssertionError("opened")):
            for name in ("https://a.example/x.jpg", "//host/share/x.png", "\\\\host\\share\\x.png", "/\\host/x.png", "file://host/x.jpg", "data:image/png;base64,AA"):
                page = page_of(picture=name)
                self.assertIn("is not a file on this computer", page.notes[0], name)
                self.assertNotIn("x.jpg", page.html)
            for name in ("shop.heic", "logo.svg", "cat.gif"):
                self.assertIn("Save it as JPG, PNG or WebP", page_of(picture=name).notes[0])


class FirstScreenTests(unittest.TestCase):
    def test_a_short_word_with_a_hyphen_stays_on_one_line_of_the_headline(self):
        def headline(title):
            return re.search(r"<h1[^>]*>(.*?)</h1>", page_of(title=title).html)[1]
        self.assertEqual(headline("Jom gotong-royong di taman"), 'Jom <span class="keep">gotong-royong</span> di taman')
        self.assertEqual(headline("**Kanak-kanak** & 5-10"), '<strong><span class="keep">Kanak-kanak</span></strong> &amp; <span class="keep">5-10</span>')
        # A line may end between a box and the sign beside it, so that brackets, quotes and commas are in the box.
        self.assertEqual(headline('Our (kanak-kanak), "kura-kura"!'), 'Our <span class="keep">(kanak-kanak),</span> <span class="keep">&quot;kura-kura&quot;!</span>')
        self.assertNotIn("keep", headline("See **Wi-Fi**, please"))
        self.assertEqual(headline("See [our web-site](https://my-shop.example/a-b), please"), 'See <a href="https://my-shop.example/a-b">our web-site</a>, please')
        self.assertNotIn("keep", re.search(r"<h1[^>]*>(.*?)</h1>", page_of(language="fa", title="راهنمای Wi-Fi 6").html)[1])
        for title in ("A state-of-the-art-machine-for-bread", "Well - no", "a-", "x < y-z > w-"):
            self.assertNotIn("<h1", headline(title))
        self.assertNotIn("keep", headline("A state-of-the-art-machine-for-bread"))
        for layout in LAYOUTS:
            # A box breaks after its hyphen where it is wider than the page, as "Санкт-Петербург" is on a small phone.
            self.assertIn(".keep{display:inline-block;max-width:100%}", starter_css(layout, COLORS["forest"], "plain", "light", "en"))

    def test_a_long_word_in_a_headline_gets_letters_that_fit(self):
        """ "CONGRATULATIONS" was divided in the middle on every phone."""
        for title, wide in (("CONGRATULATIONS", True), ("Neighbourhood clean-up", True), ("Wohnungsbesichtigung", True), ("Поздравляем вас", True), ("Fresh bread every day", False), ("新鲜面包每天早上六点开始供应", False), ("Экскурсия", False)):
            with self.subTest(title=title):
                html = page_of(title=title, sections=[{"type": "points", "title": title, "items": ["a"]}]).html
                self.assertEqual('<h1 class="fits">' in html, wide)
                self.assertIn(title, unescape(re.sub(r"<[^>]+>", "", re.search(r"<h1.*?</h1>", html)[0])))
        html = page_of(title="Wohnungsbesichtigung", sections=[{"type": "points", "title": "Wohnungsbesichtigung", "items": ["a"]}, {"type": "note", "title": "Wohnungsbesichtigung", "text": "x"}]).html
        self.assertEqual(len(re.findall(r'<h2[^>]*class="fits"[^>]*><span style="--word:1\d\.\d">', html)), 2)
        self.assertIn(";hyphens:auto", page_of(title="Donaudampfschifffahrtsgesellschaft").html)
        self.assertRegex(page_of(title="Congratulations to all of you who finished the long course this summer").html, r'<h1 class="fits longer?"><span')
        self.assertIn("--t-wide:1.16", page_of(look={"type": "poster"}).html)

    def test_a_page_without_a_picture_gets_the_drawing_of_its_subject(self):
        page = page_of(page="business", title="Physiotherapy at home")
        self.assertIn('no "picture" is named, so the page shows "health"', page.notes[0])
        self.assertIn('class="art"', page.html)
        for value in ("none", "", False):
            page = page_of(page="business", title="Physiotherapy at home", picture=value)
            self.assertEqual((page.notes, 'class="art"' in page.html), ((), False))
        self.assertNotIn('class="art"', page_of(page="report", title="Physiotherapy at home").html)

    def test_a_long_headline_is_smaller(self):
        for title, size in (("Sales up 8%", "<h1>"), ("Sales up 8% last week, and Saturday led with 1130 euros", '<h1 class="long">'),
                            ("آب " * 23, '<h1 class="longer">'), ("水" * 25, '<h1 class="long">')):
            self.assertIn(size, page_of(title=title).html)

    def test_icons_are_on_every_card_or_on_none(self):
        items = [{"title": "First visit", "price": "45", "icon": "home"}, {"title": "Follow-up", "price": "35"}]
        page = section(type="prices", items=items)
        self.assertIn("only some items have an icon", page.notes[0])
        self.assertNotIn("<svg", re.search(r'<ul class="cards.*?</ul>', page.html)[0])
        items[1]["badge"] = "Popular"
        self.assertEqual(section(type="prices", items=items).notes, ())


class LeftoverTests(unittest.TestCase):
    def test_replaced_words_are_no_longer_reported(self):
        page = page_of(brief="water", title="My own words about the sea", sections=[{"type": "points", "items": ["Something that nobody wrote before."]}])
        self.assertEqual((page.leftovers, page.blanks), ((), ()))

    def test_a_title_that_repeats_the_request_may_stay(self):
        page = page_of(page="notice", brief="our shop is closed on Monday 5 May", title="Our shop is closed on Monday 5 May", sections=[{"type": "facts", "items": [["Open again", "Tuesday 6 May"]]}])
        self.assertEqual(page.leftovers, ())
        self.assertEqual(page.notes, page.hints)
        self.assertIn('the "title" is still the request', page.hints[0])

    def test_a_true_fact_is_no_leftover_only_because_the_example_has_it_too(self):
        page = page_of(page="invitation", title="Omar is 40, and there will be cake", picture="cake", sections=[
            {"type": "facts", "items": [["Day", "Saturday 6 June"], ["Start", "15:00"], ["Address", "12 Mill Lane, Leeds"]]}])
        self.assertEqual((page.leftovers, page.alike), ((), ("15:00",)))
        page = page_of(page="invitation", eyebrow="We are getting married", title="Sara and Tom", picture="wedding", sections=[
            {"type": "timeline", "items": [["16:20", "Ceremony in the garden"], ["20:20", "Music and dancing"]]}])
        self.assertEqual(page.leftovers, ())
        self.assertIn("We are getting married", page.alike)
        page = page_of(page="invoice", title="Invoice 77 for Lake Hotel", sections=[
            {"type": "table", "columns": ["Item", "Amount"], "sum": "Amount", "rows": [["Paint two rooms", "$150"], ["New door", "$430"], ["Paint", "$86"]]}])
        self.assertEqual((page.leftovers, set(page.alike)), ((), {"$150", "$86"}))

    def test_an_untouched_section_is_a_leftover_even_without_a_sentence(self):
        example = starter.example("menu")
        section = next(part for part in example["sections"] if part["type"] == "menu")
        found = starter.open_points({"page": "menu", "title": "Soup and more", "sections": [section]})
        self.assertTrue(found[1])
        self.assertEqual(found[2], ())
        own = {**section, "items": [{"title": "Fish soup", "price": "$9"}, *section["items"][1:]]}
        texts = [text for _, text in starter._leaves(section)]
        if not any(len(text) >= 36 for text in texts):
            self.assertEqual(starter.open_points({"page": "menu", "title": "Soup and more", "sections": [own]})[1], ())

    def test_whatever_stands_for_a_missing_fact_is_asked_for(self):
        for value in ("TODO: add address", "TBD", "XXX", "Lorem ipsum dolor sit amet", "<your address>", "{address}", "{{name}}", "...", "_____", "[ ]", "[]", "[...]", "[?]", "[+1 555 010 0000]", "[0.00]", "[€]",
                      "Your name here", "[Phone\nnumber]"):
            with self.subTest(value=value):
                page = section(type="facts", items=[["Where", value]])
                self.assertTrue(page.blanks)
                self.assertIn('class="todo"', page.html)
        for value in ("a note [1]", "`arr[0]` and `{name}`", "a < b and b > c", "{1, 2, 3}", "The TODO list", "Wait ... then go", "[our map](https://maps.app/x)"):
            self.assertEqual(section(type="text", text=value).blanks, (), value)
        self.assertEqual(page_of(page="business", picture="[photo of the shop]").blanks, ("[photo of the shop]",))

    def test_example_numbers_are_reported(self):
        content, _ = starter.draft("bakery sales numbers")
        self.assertIn("sections[1].points", starter.open_points(content)[1])

    def test_an_example_is_recognised_however_its_kind_is_written(self):
        content = starter.example("menu")
        for kind in ("menu", "Menu", "business"):
            self.assertTrue(starter.open_points({**content, "page": kind})[1], kind)

    def test_short_words_of_the_example_are_named_as_a_question(self):
        words = starter.open_points({"page": "numbers", "title": "x", "site": {"name": "Rosa's Bakery"}, "sections": [
            {"type": "numbers", "items": [{"label": "Orders", "value": "46"}]}, {"type": "table", "rows": [["Sourdough loaf", 3, 1], ["My own cake", 4, 2]]}]})
        self.assertEqual(words[1], ())
        self.assertIn("Sourdough loaf", words[2])
        self.assertNotIn("My own cake", words[2])

    def test_a_sentence_of_the_example_with_a_few_words_changed_is_named(self):
        page = {"page": "memorial", "title": "Peter Dunn", "brief": "Funeral of Peter Dunn. In loving memory.", "eyebrow": "In loving memory", "sections": [
            {"type": "text", "text": "If you cannot come, a few lines about your time with Peter would mean a great deal to us."},
            {"type": "text", "text": "Peter built half of the kitchens in this street, and he never lost a pencil."}]}
        blanks, leftovers, alike = starter.open_points(page)
        self.assertEqual((blanks, leftovers), ((), ()))
        self.assertEqual(len(alike), 1)       # and the words of the request itself are not named
        self.assertTrue(alike[0].startswith("If you cannot come"))

    def test_the_written_json_reads_back_the_same(self):
        for kind in starter.KINDS:
            content, _ = starter.draft("something", kind, "fa")
            text = starter.write_content(content)
            self.assertEqual(json.loads(text), content)
            self.assertLess(len(text.splitlines()), 110, kind)


class CommandTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(folder.name)
        self.folder = Path(folder.name)

    def run_cli(self, *arguments, stdin=""):
        out, err = io.StringIO(), io.StringIO()
        with patch.object(sys, "argv", ["render_page.py", *map(str, arguments)]), patch.object(sys, "stdin", io.StringIO(stdin)), redirect_stdout(out), redirect_stderr(err):
            try:
                render_page.main()
                code = 0
            except SystemExit as error:
                code = error.code or 0
        return code, out.getvalue(), err.getvalue()

    def test_the_command_says_the_language_and_prints_a_command_every_shell_reads(self):
        code, out, _ = self.run_cli("Rechnung für Webdesign", "--output", "my pages/a b.html")
        self.assertEqual(code, 0)
        self.assertIn("Language: German. If that is wrong", out)
        self.assertIn('--content "my pages/a b.content.json"', out)
        self.assertNotIn("\\", next(line for line in out.splitlines() if line.startswith("2. Run: ")))
        code, out, _ = self.run_cli("Funeral service for my father")
        self.assertIn("Kind: memorial", out)
        self.assertIn("calm colours", out)

    def test_a_guess_shows_every_kind_and_a_choice_shows_none(self):
        out = self.run_cli("things and stuff", "--output", "a.html")[1]
        self.assertIn("This is a guess", out)
        for kind in starter.KINDS:
            self.assertRegex(out, rf"\n  {kind} ")
        out = self.run_cli("things and stuff", "--layout", "plan", "--language", "en", "--output", "b.html")[1]
        self.assertIn("Kind: plan", out)
        self.assertNotIn("--layout", out)
        self.assertNotIn("If that is wrong", out)

    def test_one_sentence_makes_a_page_and_its_words(self):
        code, out, err = self.run_cli("a dog walking service in Leeds")
        self.assertEqual((code, err), (0, ""))
        self.assertEqual(sorted(os.listdir()), ["business.content.json", "business.html"])
        self.assertIn("--content business.content.json", out)
        code, out, _ = self.run_cli("--content", "business.content.json")
        self.assertEqual(code, 0)
        self.assertIn("Still the example's words", out)
        self.assertIn("[price]", out)

    def test_the_end_is_said_clearly(self):
        code, out, _ = self.run_cli("--content", '{"page":"menu","title":"Soup by [name]","sections":[{"type":"text","text":"Hot"}]}')
        self.assertEqual(code, 0)
        self.assertIn("Example text: none left. The page is ready except for the facts below. Ask the person for them, or take out the lines that hold them.", out)
        self.assertIn("Example text: none left. No fact is missing. The page is ready.", self.run_cli("--content", '{"page":"menu","title":"Soup","sections":[{"type":"text","text":"Hot"}]}')[1])
        out = self.run_cli("--content", '{"page":"menu","title":"Soup"}')[1]
        self.assertIn('Not finished yet: repair the lines that begin with "Fix".', out)
        self.assertIn('Fix: page: there are no "sections"', out)
        self.assertNotIn("page is ready", out)
        out = self.run_cli("--content", '{"page":"invitation","title":"Omar is 40","picture":"cake","sections":[{"type":"facts","items":[["Start","15:00"],["Where","At home"]]}]}')[1]
        self.assertIn("The page is ready, if what the last line names is true for it.", out)
        self.assertTrue(out.strip().endswith("check that they are true for this page: 15:00"))
        # A hint does not keep the page from being ready.
        out = self.run_cli("--content", '{"page":"business","title":"Fresh bread","sections":[{"type":"text","text":"Hot"}]}')[1]
        self.assertIn("The page is ready.", out)
        self.assertIn('Note: page: no "picture" is named', out)

    def test_a_second_page_never_replaces_the_first(self):
        self.run_cli("a dog walking service")
        first = Path("business.html").read_bytes()
        self.run_cli("a cat hotel, with prices")
        self.assertEqual(Path("business.html").read_bytes(), first)
        self.assertIn("business-2.html", os.listdir())

    def test_a_page_changed_by_hand_is_kept_unless_forced(self):
        self.run_cli("a dog walking service")
        page = Path("business.html")
        page.write_text(page.read_text(encoding="utf-8").replace("Leeds", "York") + "<!-- mine -->", encoding="utf-8")
        code, _, err = self.run_cli("--content", "business.content.json")
        self.assertEqual(code, 2)
        self.assertIn("business.html already exists and may hold your changes", err)
        self.assertNotIn("usage:", err)
        self.assertEqual(self.run_cli("--content", "business.content.json", "--force")[0], 0)
        self.assertNotIn("<!-- mine -->", page.read_text(encoding="utf-8"))

    def test_edited_words_are_never_replaced(self):
        self.run_cli("a dog walking service", "--output", "shop.html")
        words = Path("shop.content.json")
        self.assertEqual(self.run_cli("a dog walking service", "--output", "shop.html", "--layout", "report")[0], 0)   # nobody edited them yet
        words.write_text(words.read_text(encoding="utf-8").replace('"title": "', '"title": "MY ', 1), encoding="utf-8")
        edited = words.read_bytes()
        for flags in ((), ("--force",), ("--layout", "menu", "--force")):
            code, _, err = self.run_cli("a dog walking service", "--output", "shop.html", *flags)
            self.assertEqual((code, words.read_bytes()), (2, edited))
            self.assertIn("--content shop.content.json", err)
        self.run_cli("a cat hotel")
        self.run_cli("a cat hotel", "--force")
        self.assertIn("business-2.html", os.listdir())

    def test_a_new_sentence_does_not_replace_a_finished_page(self):
        words = '{"page":"notice","title":"Water off on Tuesday","sections":[{"type":"text","text":"My real words"}]}'
        self.assertEqual(self.run_cli("--content", words, "--output", "page.html")[0], 0)
        self.assertEqual(self.run_cli("lost cat", "--layout", "notice", "--output", "page.html")[0], 2)
        self.assertIn("My real words", Path("page.html").read_text(encoding="utf-8"))
        self.assertEqual(self.run_cli("--content", words, "--output", "page.html")[0], 0)        # the same words again may
        self.assertEqual(self.run_cli("lost cat", "--layout", "notice", "--output", "page.html", "--force")[0], 0)
        # Nor does it when an example that nobody edited lies beside a page with other words.
        self.assertEqual(self.run_cli("--content", words, "--output", "page.html")[0], 0)
        self.assertEqual(self.run_cli("a bakery", "--output", "page.html")[0], 2)
        self.assertIn("My real words", Path("page.html").read_text(encoding="utf-8"))
        # A page that still shows the example beside it may be replaced.
        self.assertEqual([self.run_cli(brief, "--output", "new.html")[0] for brief in ("lost cat", "a bakery")], [0, 0])

    def test_a_refused_page_leaves_nothing_behind(self):
        Path("index.html").write_text("mine", encoding="utf-8")
        self.assertEqual(self.run_cli("a dog walking service", "--output", "index.html")[0], 2)
        self.assertEqual(os.listdir(), ["index.html"])

    def test_an_output_name_always_makes_a_page_that_opens(self):
        os.mkdir("site")
        for given, made in (("old.htm", "old.html"), ("noext", "noext.html"), ("v1.2", "v1.2.html"), ("v1.3", "v1.3.html"), ("site", "site/business.html"),
                            ("words.json", "words.html"), ("w2.content.json", "w2.html")):
            code, out, _ = self.run_cli("a dog walking service", "--output", given)
            self.assertEqual((code, out.splitlines()[0]), (0, f"Page: {made}"))
            self.assertTrue(Path(made).with_suffix(".content.json").is_file())

    def test_a_language_may_be_given_by_name(self):
        for name, tag in (("Persian", "fa"), ("german", "de"), ("pt_BR", "pt-BR"), ("zh-Hant-TW", "zh-Hant-TW"), ("Farsi", "fa")):
            self.assertEqual(starter.language_code(name), tag)
        self.assertEqual(self.run_cli("a bakery", "--language", "Persian")[0], 0)
        self.assertIn('lang="fa" dir="rtl"', Path("business.html").read_text(encoding="utf-8"))
        self.assertIn('dir="rtl"', page_of(language="Persian").html)
        code, _, err = self.run_cli("a bakery", "--language", "Klingon")
        self.assertEqual(code, 2)
        self.assertIn("Use its short tag, such as en, fa, ms or pt-BR", err)

    def test_words_are_read_as_utf8_and_utf16(self):
        words = '{"page":"menu","title":"Café یک","sections":[{"type":"text","text":"a\nb"}]}'
        for encoding in ("utf-8", "utf-8-sig", "utf-16"):
            data = words.encode(encoding)
            Path("x.json").write_bytes(data)
            self.assertEqual(self.run_cli("--content", "x.json", "--force")[0], 0, encoding)
            self.assertIn("Café یک", Path("x.html").read_text(encoding="utf-8"))
            with patch.object(sys, "stdin", io.TextIOWrapper(io.BytesIO(data), encoding="cp1252")):
                self.assertEqual(starter.read_content("-")[0]["title"], "Café یک")

    def test_a_field_written_twice_and_an_empty_file_are_named(self):
        for text, message in (('{"page":"menu","title":"a","text":"b","text":"c"}', '"text" twice in one object'), ("  ", "is empty")):
            Path("x.json").write_text(text, encoding="utf-8")
            code, _, err = self.run_cli("--content", "x.json")
            self.assertEqual(code, 2)
            self.assertIn(message, err)

    def test_the_likely_wrong_calls_say_the_right_one(self):
        for call, message in ((("numbers.content.json",), "put --content in front of it"), ((), "Say in one sentence what the page is about"), (("",), "Say in one sentence"),
                              (("a", "cafe", "menu"), 'put the whole sentence in quotes, such as "a cafe menu"')):
            code, _, err = self.run_cli(*call)
            self.assertEqual(code, 2, call)
            self.assertIn(message, err)
        self.assertIn("unrecognized arguments: --colour", self.run_cli("a cafe", "--colour", "red")[2])
        self.assertEqual(os.listdir(), [])

    def test_a_printed_path_can_be_pasted(self):
        for path, shown in (("a/b.json", "a/b.json"), ("O'Brien/b.json", '"O\'Brien/b.json"'), ("a(b)&c.json", '"a(b)&c.json"'), ("$home/b.json", "'$home/b.json'"), ("hey!.json", "'hey!.json'")):
            self.assertEqual(starter._quoted(Path(path)), shown)

    def test_the_kind_the_look_and_the_output_can_be_chosen(self):
        code, out, _ = self.run_cli("a dog walking service", "--layout", "invitation", "--palette-mode", "dark", "--brand-color", "#8A2BE2", "--language", "de", "--output", "a/b.html")
        self.assertEqual(code, 0)
        self.assertIn("all in German", out)
        content = json.loads(Path("a/b.content.json").read_text(encoding="utf-8"))
        self.assertEqual((content["page"], content["look"]["mode"], content["look"]["color"], content["language"]), ("invitation", "dark", "#8A2BE2", "de"))

    def test_content_may_come_from_standard_input_or_the_command(self):
        words = '```json\n{"page":"menu","title":"Soup","sections":[{"type":"menu","items":[["Soup","$5"],]}]}\n```'
        self.assertEqual(self.run_cli("--content", "-", stdin=words)[0], 0)
        self.assertIn("$5", Path("menu.html").read_text(encoding="utf-8"))
        self.assertEqual(self.run_cli("--content", '{"page":"menu","title":"Tea"}')[0], 0)
        self.assertIn("Tea", Path("menu-2.html").read_text(encoding="utf-8"))

    def test_an_answer_with_words_around_the_json_is_read(self):
        whole = '{"page":"notice","title":"No water today","sections":[{"type":"text","text":"Until six."}]}'
        for text in (f"Sure! Here is it:\n```json\n{whole}\n```\nHope it helps", f"```\n{whole}\n``` Done", f"[{whole}]", whole + " // the end", whole.replace('"', "'"),
                     whole.replace('"title"', '"note": None, "title"'), whole.replace('"page"', "\u201cpage\u201d")):
            self.assertEqual(starter._parse(text, "x")["title"], "No water today", text)
        for text, advice in (("no braces", "no { ... }"), (whole[:-3], "The end is missing"), (whole.replace("Until six.", 'Until "six" o'), 'Write \\"'), ('{"page": None, "title": "a" "b"}', "null"),
                             (whole.replace('"title"', '// a note\n"title"').replace("today", 'to"day'), "comments")):
            with self.assertRaises(ValueError) as caught:
                starter._parse(text, "x")
            self.assertIn(advice, str(caught.exception))

    def test_broken_json_shows_the_place(self):
        Path("x.json").write_text('{"page":"menu","title":"a" "b"}', encoding="utf-8")
        code, _, err = self.run_cli("--content", "x.json")
        self.assertEqual(code, 2)
        self.assertIn('"a"  >>> "b"', err)
        self.assertIn("comma", err)
        self.assertEqual(os.listdir(), ["x.json"])

    def test_options_of_the_library_templates_are_refused(self):
        code, _, err = self.run_cli("a dog walking service", "--design-theme", "atelier")
        self.assertEqual(code, 2)
        self.assertIn("--design-theme works with the library templates", err)
        self.assertEqual(os.listdir(), [])

    def test_the_guide_prints(self):
        code, out, _ = self.run_cli("--starters")
        self.assertEqual(code, 0)
        self.assertIn("Kinds of page", out)
        self.assertEqual(self.run_cli("--starters", "--force")[0], 2)

    def test_the_library_templates_still_need_an_output(self):
        code, _, err = self.run_cli("a shop", "--layout", "landing")
        self.assertEqual(code, 2)
        self.assertIn("--layout and --output", err)


class SheetOfPaperTests(unittest.TestCase):
    def size(self, kind, **page):
        html = starter.render_starter({"language": "en", "page": kind, "title": "Water off on Thursday", **page}, ".").html
        return int(re.search(r"@media print\{html:root\{font-size:(\d+)%", html)[1])

    def test_a_notice_fills_its_sheet_and_stays_on_it(self):
        row = lambda count: [dict(type="steps", title="Before", items=[f"Fill a bucket, number {index}" for index in range(count)])]
        sizes = [self.size("notice", sections=row(count)) for count in (1, 8, 12, 16, 20, 60)]
        self.assertEqual((sizes[0], sizes[-1]), (145, 78), "a short one is large, and one that needs two sheets has the usual size")
        self.assertEqual(sizes[:-1], sorted(sizes[:-1], reverse=True))
        self.assertGreaterEqual(min(sizes), 70)

    def test_a_photo_gets_the_room_that_the_words_leave_free(self):
        def room(count, picture="tom.jpg"):
            with TemporaryDirectory() as folder:
                Path(folder, "tom.jpg").write_bytes(next((Path(starter.__file__).parent / "template_media").glob("*.jpg")).read_bytes())
                html = starter.render_starter({"language": "en", "page": "notice", "title": "Lost: Tom", "picture": picture, "sections": [dict(type="steps", title="Seen", items=[f"Look in shed {index}" for index in range(count)])]}, folder).html
            found = re.search(r"--photo:(\d+)px", html)
            return int(found[1]) if found else 0

        self.assertEqual((room(1), room(60), room(1, "[photo]")), (420, 0, 0), "a page of two sheets needs no rule, and an empty place is not printed")
        self.assertTrue(126 <= room(20) < 420, room(20))
        self.assertNotIn("--photo:", starter.render_starter({"language": "en", "page": "notice", "title": "No water", "picture": "tap", "sections": [dict(type="text", text="On Monday.")]}, ".").html)

    def test_a_cv_does_too_and_other_pages_keep_their_size(self):
        self.assertGreater(self.size("person", title="Ada Cole", sections=[dict(type="points", title="Skills", items=["Cooking"])]), 90)
        self.assertNotIn("html:root{font-size", starter.render_starter({"language": "en", "page": "report", "title": "Sales up", "sections": [dict(type="text", text="Yes.")]}, ".").html)

    def test_the_number_under_the_headline_is_printed_once(self):
        call = dict(label="Call Ada: 0161 496 0123", link="tel:01614960123")
        page = lambda **more: starter.render_starter({"language": "en", "page": "notice", "title": "Lost: Tom", "buttons": [call], "sections": [dict(type="contact", title="Seen him?", buttons=[call], **more)]}, ".").html
        self.assertIn('class="contact again"', page())
        self.assertNotIn('class="contact again"', page(items=[["Vet", "0161 496 0999"]]), "it says more than that number")

    def test_a_timeline_without_times_has_no_empty_column(self):
        page = lambda **more: starter.render_starter({"language": "en", "page": "person", "title": "Ada Cole", "sections": [dict(type="timeline", items=[dict(title="Cook", **more), dict(title="Baker")])]}, ".").html
        self.assertIn('<ol class="timeline bare">', page())
        self.assertIn('<ol class="timeline">', page(when="2016"))

    def test_the_initials_are_those_of_the_name(self):
        page = lambda kind, title, section: starter.render_starter({"language": "en", "page": kind, "title": title, "sections": [section]}, ".").html
        self.assertIn('aria-hidden="true">AC</span>', page("business", "Our team", dict(type="people", items=[dict(name="Ada Cole, cook in Leeds")])))
        self.assertNotIn('class="face"', page("person", "Ada Cole", dict(type="text", text="Yes.")), "on a CV they look like the place of a photo that somebody left out")

    def test_contact_lines_belong_to_a_person(self):
        page = {"language": "en", "title": "Ada Cole", "contact": [["Phone", "0161 496 0123"], "E-mail: ada@cole.example"], "sections": [dict(type="text", text="Cook.")]}
        made = starter.render_starter({**page, "page": "person"}, ".")
        self.assertIn('<a href="tel:01614960123">', made.html.split("</header>")[0])
        self.assertIn('href="mailto:ada@cole.example"', made.html.split("</header>")[0])
        self.assertIn('page: "contact" is shown only on a person page; write a contact section', starter.render_starter({**page, "page": "notice"}, ".").notes)

    def test_short_facts_on_a_notice_stand_beside_each_other(self):
        facts = lambda count, value="Grey": dict(type="facts", items=[[f"Fact {index}", value] for index in range(count)])
        page = lambda kind, section: starter.render_starter({"language": "en", "page": kind, "title": "Lost: Tom", "sections": [section]}, ".").html
        self.assertIn('<dl class="facts pair">', page("notice", facts(4)))
        self.assertIn('<dl class="facts later">', page("notice", facts(2)))
        self.assertIn('<dl class="facts">', page("notice", facts(4, "Grey with white socks and a blue collar with a bell")))
        self.assertIn('<dl class="facts">', page("memorial", facts(4)))


class MonthNameTests(unittest.TestCase):
    def names(self, months):
        from template_starter_charts import _short_months
        return " ".join(name for name, _ in _short_months([(month, ["1"]) for month in months.split()]))

    def test_the_months_of_a_year_are_short_where_nobody_can_mistake_them(self):
        for months, shown in (("January February March April May June July August September October November December", "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec"),
                              ("janvier février mars avril mai juin juillet août septembre octobre novembre décembre", "jan fév mar avr mai juin juil aoû sep oct nov déc"),
                              ("Ocak Şubat Mart Nisan Mayıs Haziran Temmuz Ağustos Eylül Ekim Kasım Aralık", "Oca Şub Mar Nis May Haz Tem Ağu Eyl Eki Kas Ara")):
            with self.subTest(shown):
                self.assertEqual(self.names(months), shown)
        for months in ("Monday Tuesday Wednesday Thursday Friday Saturday Sunday", "leden únor březen duben květen červen červenec srpen září říjen listopad prosinec", "فروردین اردیبهشت خرداد تیر مرداد شهریور مهر آبان آذر دی بهمن اسفند",
                       "Alvarez Brown Chen Dubois Eriksson Fernandez Goldberg Hoffmann Ivanova Johnson"):
            with self.subTest(months):
                self.assertEqual(self.names(months), months)


class RingTests(unittest.TestCase):
    def test_no_arrow_starts_or_ends_below_a_box(self):
        from template_starter_sections import _cycle_geometry
        for count in (3, 4, 5, 6):
            places, arrows = _cycle_geometry(count)
            half, tall = (15 if count == 6 else 17), 9
            boxes = [(x - half, x + half, y - tall, y + tall) for x, y in places]
            self.assertEqual((len(places), len(arrows)), (count, count))
            for index, one in enumerate(boxes):
                for other in boxes[index + 1:]:
                    self.assertTrue(one[1] <= other[0] or other[1] <= one[0] or one[3] <= other[2] or other[3] <= one[2], (count, one, other))
            for x1, y1, x2, y2, _ in arrows:
                for left, right, top, bottom in boxes:
                    for x, y in ((x1, y1), (x2, y2)):
                        self.assertFalse(left < x < right and top < y < bottom, (count, x, y))


if __name__ == "__main__":
    unittest.main()
