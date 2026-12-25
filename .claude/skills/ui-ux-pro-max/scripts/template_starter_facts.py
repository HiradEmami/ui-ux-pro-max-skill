"""A page from plain notes: the author writes the facts once, as simple Markdown, and this module chooses how each part looks.

    # Sales up 8%, and Saturday did it
    A good week. Friday and Saturday carry it.
    - Sales: $4,860 (8% more than last week)

    ## Sales by day
    - Mon: $480
    - Tue: $510
    - Sat: $1,120

Any language model writes such notes without a guide to a format, in one go and in any language, and so does a person in
a text editor. A list of names with amounts becomes a chart or a price list, numbered lines become steps, lines that begin
with a time a timetable, and so on. Nothing on the page comes from an example: what the notes do not say is not there.

- ``content_of(facts, kind, language) -> (content, remarks)``: the content of a starter page.
- ``run(args, script)``: the command-line route of ``render_page.py --facts``.
"""

import argparse
from collections import Counter
from html import unescape
import os
from pathlib import Path
import re
import sys
from tempfile import NamedTemporaryFile

from template_starter import (
    KINDS, _VARIANT_VOICES, _decoded, _example_name, _first_look, _own_notes, _page_path, _quoted, _shown, _stamp, _untouched, render_starter,
)
from template_starter_art import ART
from template_starter_figures import (
    as_read_there, ends_in_its_sum, holds_words, is_money, is_percent, is_total, plain_digits, read_number, show_number, to_native, totals_among, units, uses_native_digits,
)
from template_starter_bill import BillReader, read_bill, read_costs, read_options
from template_starter_bill_words import beside_costs, comes_again, is_budget, is_left, is_rate
from template_starter_notes import ANSWER, RIGHT, WHY, Item, Part, capital, first_sentence, has_amount, multiplied, priced_end, quiz_notes, read_facts, result_first, split_amount, split_name, split_price
from template_starter_sections import BARE_SITE, MISSING, NO, NO_CALL, YES, way_to_reach, without_number
from template_starter_times import AROUND, CLOCK, HOURS, MONTHS, WHEN_IN_TEXT, is_day, is_time
from template_starter_words import CALM_PICTURES, LANGUAGE_NAMES, bill_word, guess_language, label, language_code, drawing_color, match_brief, one_animal, primary, reach_word


# Choosing how a part looks ----------------------------------------------------------------------------------

_LINK = re.compile(rf"\[([^\[\]\n]{{1,120}})\]\(([^()\s]+)\)|(?<![\w(])((?:https?://|www\.)[^\s<>()]*[^\s<>().,;:!?]|(?<![\w@.-]){BARE_SITE})")
_GOOD = re.compile(r"\W*(?:done|paid|finished|completed?|ready|booked|confirmed|bought|sent|✓|✔|✅|انجام ?شده?|پرداخت ?شده?|تمام|آماده|خریده? شد|siap|selesai|sudah(?: \w+)?|dah(?: \w+)?|dibayar|hecho|listo|pagado|reservado|fait|payé|terminé|réservé|erledigt|fertig|bezahlt|gebucht|feito|pronto|pago"
                   r"|tamam(?:landı)?|bitti|ödendi|yapıldı|تم(?: \w+)?|مدفوع|جاهز|हो गया|पूरा|भुगतान हो गया|готово|сделано|оплачено|fatto|pagato|klaar|betaald|gotowe|zapłacone|xong|完成|已付)\W*\Z", re.IGNORECASE)
_WAIT = re.compile(r"\W*(?:in progress|started|pending|open|waiting|soon|to ?do|not (?:started|yet|done)|half done|در حال انجام|در انتظار|مانده|انجام ?نشده|شروع ?نشده|هنوز نه|belum(?: \w+)?|dalam (?:proses|tindakan)|menunggu|sedang(?: \w+)?|pendiente|en curso|por hacer|en cours|à faire|offen|in arbeit|geplant|pendente|em andamento"
                   r"|devam ediyor|bekliyor|yapılacak|قيد التنفيذ|معلق|لم يبدأ|बाकी|चल रहा है|в работе|не начато|in corso|da fare|bezig|w toku|do zrobienia|đang làm|进行中|未开始)\W*\Z", re.IGNORECASE)
_LATE = re.compile(r"\W*(?:late|overdue|unpaid|not paid|cancelled|canceled|blocked|missing|failed|عقب ?افتاده|لغو ?شده?|پرداخت ?نشده|lewat|tertunggak|belum (?:di)?bayar|atrasado|impagado|cancelado|en retard|impayé|annulé|überfällig|unbezahlt|abgesagt|atrasada|gecikti|ödenmedi|iptal|متأخر|غير مدفوع|ملغى|просрочено|отменено|in ritardo|te laat|逾期)\W*\Z", re.IGNORECASE)
# "(2017 – 2021)" or "| Mar 2021 – Present" behind the name of a job.
_SPAN = (rf"(?P<years>(?:(?:from|von|vom|de|du|dari|dal|da|di|van|od|с|от|از|من)\s+)?(?:{MONTHS})\.?\s*(?:–|—|-|to|until|bis|a|à|au|hingga|sampai|s/d|tot|do|до|تا|إلى|से)\s*(?:{MONTHS})\.? (?:19|20|1[34])\d\d|(?:(?:from|since|von|vom|seit|ab|de|du|des|dès|desde|depuis|dari|sejak|dal|da|di|van|sinds|od|с|от|از|من|منذ|से)\s+)?(?:[^\W\d_]{{3,12}}\.? )?(?:19|20|1[34])\d\d(?:\s*(?:–|—|-|to|bis|a|à|hingga|sampai|تا|إلى|से)\s*(?:(?:[^\W\d_]{{3,12}}\.? )?(?:(?:19|20|1[34])\d\d|[^\W\d_]{{3,12}}))?)?)")
# "Weekends, since 2023: helping in my father's shop"
_AT_WEEKENDS = re.compile(r"(?:on |at |am |les |en |los |nos |aos |setiap |tiap |آخر )?(?:weekends?|week-ends?|wochenenden?|fin(?:es)? de semana|fi(?:m|ns|nais) de semana|(?:akhir|ujung) (?:pekan|minggu)|hujung minggu|hafta sonları?|weekendy|выходные|هفته(?:\u200c?ها)?|عطلة نهاية الأسبوع|evenings|school holidays|holidays|summers)[ ,،|·(–—-]*", re.IGNORECASE)
_YEARS = re.compile(rf"(?:\A|[\s,|·(–—-])\s*{_SPAN}\)?\Z", re.IGNORECASE)
_YEARS_LONG = re.compile(rf"\b(?:{MONTHS})\.?\s*(?:–|—|-|to|until|bis|a|à|au|hingga|sampai|s/d|tot|do|до|تا|إلى|से)\s*(?:{MONTHS})\.? (?:19|20|1[34])\d\d|" r"\b(?:19|20|1[34])\d\d\s*(?:–|—|-|to|bis|a|à|hingga|sampai|تا|إلى|से)\s*(?:(?:[^\W\d_]{3,12}\.? )?(?:19|20|1[34])\d\d|[^\W\d_]{3,12})|\b(?:since|seit|depuis|desde|dal|sinds|sejak|od|с|از|منذ)\s+(?:[^\W\d_]{3,12}\.? )?(?:19|20|1[34])\d\d\b", re.IGNORECASE)       # from one year to another: a job or a school
_CALLED_PRESSURE = re.compile(r"blood|\bbp\b|mm\s?hg|systol|diastol|فشار|ضغط الدم|tekanan|blutdruck|tensi[oó]n|presi[oó]n|press[ãa]o|pressione|tansiyon|давлен|血圧|血压|血壓|혈압|रक्तचाप|बीपी|bloeddruk|ciśnieni|huyết áp|بلڈ ?پریشر|לחץ דם|tablet|\bpills?\b|doctor|medicine", re.IGNORECASE)
_YEARS_FIRST = re.compile(rf"\(?{_SPAN}\)?\s*(?P<end>[.;:,،؛])\s+(?=\S)", re.IGNORECASE)
# "152/94", "152/94 mmHg (with a cold)"
_PRESSURE = re.compile(r"(\d{2,3})\s?/\s?(\d{2,3})(?:\s*mm\s?hg)?\s*(?:\((.+)\)|[,;،–—-]\s*(.+))?", re.IGNORECASE)
_PICKED = re.compile(r"\b(?:recommend\w*|(?:our|my) (?:pick|choice|favou?rite|advice)|we(?:'d| would)? (?:suggest|chose|choose|pick)|best (?:choice|pick|value|for)|winner|go (?:with|for)|disyorkan|cadangan|pilihan (?:kami|terbaik)|rekomendasi|recomenda\w*|nuestra elección|mejor opción|recommand\w*|notre choix|meilleur choix|empfehl\w*|unsere wahl|beste wahl"
                     r"|escolha|consigli\w*|scelta|aanrad\w*|onze keuze|öner\w*|tercihimiz|рекоменд\w*|советуем|лучший выбор)\b|پیشنهاد|انتخاب ما|بهترین انتخاب|ننصح|اختيارنا|الأفضل|सुझाव|सिफारिश|推荐|推薦|おすすめ|추천", re.IGNORECASE)
_CYCLE = re.compile(r"cycle|circle|چرخه|kitaran|siklus|ciclo|kreislauf|döngü|دورة|चक्र|круговорот|цикл|循环|循環|순환|chu trình", re.IGNORECASE)
_BY_NAME = re.compile(r"(.+?)\s+(?:[—–]|-{1,2})\s*([^—–\n]{2,80})\Z", re.DOTALL)
_WIDE = ("business", "product", "menu", "links")
# An amount with such a name is there to be measured against the others, or is what remains of them, so it belongs to no sum.
_MEASURED = re.compile(r"\b(?:target|goal|quota|average|median|previous|remain\w*|shortfall|last (?:year|month|week)|(?:budget|plan|limit|before|after|left(?: over)?|difference|gap|profit|balance|media|meta|rest|resta|reste)\W*\Z(?<!\w\W(?:plan|rest|meta))(?<!\w\Wmedia)"
                       r"|ziel|soll|vorjahr|differenz|objetivo|presupuesto|promedio|falta|diferencia|objectif|moyenne|écart|orçamento|média|diferença|obiettivo|differenza|hedef|bütçe|ortalama|kalan|fark|sasaran|anggaran|purata|baki|sisa|beza|selisih|цель|бюджет|остаток|разница)\b"
                       r"|هدف|بودجه|میانگین|باقی|مانده|کسری|اختلاف|پارسال|الهدف|ميزانية|المتبقي|الفرق|लक्ष्य|बजट|औसत|बाकी|目标|目標|预算|予算|平均|剩余", re.IGNORECASE)


# What comes in again and again or is used up has a sum: sales, visitors, kilometres.
_FLOW = re.compile(r"\b(?:sales?|sold|orders?|visitors?|visits|customers?|guests|earn\w*|income|revenue|takings|spen[dt]\w*|costs?|expenses?|paid|kept|saved|raised|donat\w*|collected|harvest\w*|deliver\w*|baked|made|walked|ran|cycled|ridden|steps|votes?|answers?|calls|tickets|hours|km|miles|rain\w*"
                   r"|jualan|terjual|pesanan|pelanggan|pelawat|pengunjung|belanja|pendapatan|perbelanjaan|hasil|penjualan|pengeluaran|langkah|undi|suara|derma|ventas?|vendid\w*|pedidos|visitantes|clientes|ingresos|gastos|pasos|votos|ventes|vendus?|commandes|visiteurs|clients|recettes|dépenses|pas|voix|dons"
                   r"|verkauf\w*|umsatz|bestellungen|besucher\w*|kunden|einnahmen|ausgaben|schritte|stimmen|spenden|vendas|visitas|receitas|despesas|passos|doações|vendite|ordini|visitatori|clienti|incassi|spese|passi|voti|satış\w*|sipariş\w*|ziyaretçi\w*|müşteri\w*|gelir\w*|gider\w*|adım\w*|oy"
                   r"|продаж\w*|продано|заказ\w*|посетител\w*|клиент\w*|доход\w*|расход\w*|шаг\w*|голос\w*)\b"
                   r"|فروش|سفارش|مشتری|بازدید|درآمد|هزینه|خرج|قدم|رأی|کمک|جمع ?آوری|المبيعات|مبيعات|الطلبات|الزوار|الزبائن|الدخل|المصاريف|خطوات|أصوات|बिक्री|ऑर्डर|ग्राहक|आय|खर्च|कदम|वोट|销售|订单|访客|收入|支出|步数|票|売上|注文|来客|販売|방문|매출|주문", re.IGNORECASE)
# What is measured again and again is a state: the weight of a person, the balance of an account, the price of a flat.
_LEVEL = re.compile(r"\b(?:weigh\w*|height|tall|length|size|balance|account|savings|followers|subscribers|members|population|price[sd]?|rents?|average|mean|median|temperatures?|mood|scores?|marks?|grades?|ratings?|stars|pulse|heart ?rate|pressure|speed|pace|level|readings?|meter|age|ages|rate|rank\w*|stock|inventory|at the end of|per (?:hour|day|month|week|year|person|kg)"
                    r"|berat|tinggi|baki|simpanan|tabungan|pengikut|ahli|harga|sewa|purata|rata-rata|suhu|markah|nilai|umur|kadar|peso|altura|estatura|saldo|ahorros|seguidores|miembros|precios?|alquiler|promedio|temperaturas?|notas?|puntuación|edad|poids|taille|solde|épargne|abonnés|prix|loyers?|moyenne|température|notes?|âge"
                    r"|gewicht|größe|höhe|kontostand|ersparnisse|follower|mitglieder|preise?|mieten?|durchschnitt|temperatur|noten?|alter|stand|zählerstand|preços?|aluguel|média|seguidores|poupança|idade|altezza|prezzi|affitto|media|voti|età|kilo\w*|boy|bakiye|takipçi|fiyat\w*|kira|ortalama|sıcaklık|notu?|yaş"
                    r"|вес|рост|остаток|подписчик\w*|цен[аы]|аренда|средн\w*|температур\w*|оценк\w*|возраст)\b"
                    r"|وزن|قد|موجودی|پس‌?انداز|دنبال ?کننده|فالوور|عضو|قیمت|اجاره|میانگین|دما|نمره|امتیاز|ضربان|سرعت|سن|الوزن|الطول|الرصيد|المتابع|السعر|أسعار|الإيجار|متوسط|الحرارة|الدرجات|العمر|वज़न|वजन|ऊंचाई|शेष|कीमत|किराया|औसत|तापमान|अंक|उम्र|体重|身高|余额|粉丝|价格|租金|平均|温度|分数|年龄|身長|残高|価格|家賃|気温|点数|체중|키|잔액|가격|평균|온도|점수", re.IGNORECASE)
_COMES_IN = re.compile(r"\W*(?:(?:my|our|net|total|other|monthly|weekly) )*(?:income|salary|sales|revenue|takings|earnings?|earned|turnover|pension|allowance|refunds?|deposit back|gaji|pendapatan|jualan|hasil|penjualan|pemasukan|ingresos?|sueldo|salario|ventas|revenus?|salaire|recettes|einkommen|gehalt|einnahmen|umsatz|lohn"
                       r"|renda|salário|receitas?|vendas|entrate|stipendio|ricavi|vendite|gelir|maaş|satışlar?|доход\w*|зарплата|выручка|продажи|درآمد|حقوق|فروش|الدخل|الراتب|المبيعات|आय|वेतन|आमदनी|बिक्री|收入|工资|売上|給料|수입|월급|매출)\b.*", re.IGNORECASE)
_LEVEL_UNITS = frozenset(("%", "cm", "millimetre", "KB", "MB", "GB", "TB"))
# What is said about a sum below it, and no part of it: "Per person", "Average per day", "Best day".
_ABOUT_SUM = re.compile(r"\W*(?:per |each\b|(?:daily |weekly |monthly |the )?average|mean\b|median|best|worst|highest|lowest|busiest|quietest|record|share|left\b|remaining|still |purata|rata-rata|setiap|seorang|sehari|terbaik|paling|por persona|por día|promedio|mejor|peor|par personne|par jour|moyenne|meilleur|pire|pro (?:person|kopf|tag)"
                        r"|durchschnitt|bester|schlechtester|por pessoa|por dia|média|melhor|pior|a persona|al giorno|miglior|peggior|kişi başı|günlük ortalama|ortalama|en iyi|en kötü|на человека|в день|средн|лучш|худш|نفری|هر نفر|سهم هر|میانگین|بهترین|بدترین|روزانه|لكل|للشخص|المتوسط|متوسط|أفضل|أسوأ|प्रति|औसत|सबसे|每人|平均|最高|最低|一人|1人)", re.IGNORECASE)


_PER_HEAD = re.compile(r"[?？؟]\s*\Z|\b(?:(?:per|a) (?:head|person)|each|per persoon|pro (?:kopf|person|nase)|por (?:persona|cabeza|pessoa|cabeça)|cada uno|cada um|par (?:personne|tête)|chacun|a testa|a persona|ciascuno|na (?:głowę|osobę)|kişi başı\w*|seorang|per orang|на (?:человека|каждого)|mỗi người)\b"
                       r"|نفری|هر نفر|لكل شخص|للشخص|प्रति व्यक्ति|每人|一人(?:当たり|あたり)|1인당", re.IGNORECASE)


def _kinds(lines):
    """Say how much alike the cells of each line are: a line of prices, one of days or one of yes and no counts as 1."""
    shares = []
    for line in lines:
        looks = ["money" if is_money(cell) or (split_amount(cell) or ("",))[0] and is_money(split_amount(cell)[0]) else "yes" if cell.strip().casefold() in YES | NO else "number" if re.search(r"\d", plain_digits(cell)) else "words"
                 for cell in line if cell.strip() and not MISSING.search(cell)]
        if looks:
            shares.append(max(map(looks.count, looks)) / len(looks))
    return sum(shares) / len(shares) if shares else 0


def _worked(name):
    """The years at the end of the name of a job: "Nurse, City Hospital (2016 - 2019)"."""
    found = _YEARS.search(plain_digits(name))
    return found if found and re.search(r"[^\W\d_]", name[:found.start()] or "a") else None


def _no_costs(names, numbers):
    """The places of the lines in a list of costs that are none: what there is to spend, what is left of it, and what is paid already."""
    budget = {index for index, name in enumerate(names) if _BUDGET.fullmatch(name) or is_budget(name)}
    left = {index for index, name in enumerate(names) if is_left(name)}
    others = [number for number in numbers[1:] if number is not None]
    if not budget and left and not is_total(names[0]) and len(others) > 2 and numbers[0] is not None and any(
            abs(sum(others) - total - numbers[0]) < 0.006 for total in (0, *(numbers[index] for index in totals_among(names[1:], numbers[1:]) if numbers[index] is not None))):
        budget = {0}       # "We have: 500" is all the costs and what is left
    if not budget:       # a reserve is a cost, unless the money it comes from stands there as well
        left = {index for index in left if not _RESERVE.search(names[index])}
    share = {index for index, name in enumerate(names) if numbers[index] and _PER_HEAD.search(name)}
    if len(share) == 1:       # "What is it per head? 538", when the lines above it make four times as much
        one = numbers[min(share)]
        times = sum(number for index, number in enumerate(numbers) if number and index not in share | budget | left and not is_total(names[index]) and not beside_costs(names[index])) / one
        share = share if times > 1.5 and abs(times - round(times)) * abs(one) < 0.5 else set()
    else:
        share = set()
    return budget | left | share | {index for index, name in enumerate(names) if beside_costs(name)}


def _joined(name, rest):
    """A line of notes as one line of the page. A question needs no colon behind it."""
    return (" " if re.search(r"[?？؟]\Z", name) else ": ").join(filter(None, (name, rest)))


def _told_behind(words, language):
    """What the notes say behind a total: "4,700 visitors, an average of 392 a month. August was the busiest"."""
    words = capital(words.strip(), language)
    return words + "." if re.search(r"[.!?؟।]\s", words) and not re.search(r"[.!?؟।]\Z", words) else words


def _for_all(price):
    """"€630 for 3 nights" costs 630, and "€210 per night" costs nobody knows how much."""
    return (price[0], "", " · ".join(filter(None, price[1:]))) if price and price[1] and not is_rate(price[1]) else price


_HELP = re.compile(r"\b(?:police|ambulance|fire(?: brigade| service| department| fighters)?|doctor|emergency|hotline|helpline|polizei|feuerwehr|notruf|notarzt|krankenwagen|rettung\w*|policía|bomberos|ambulancia|emergencias|pompiers|samu|urgences?|polícia|bombeiros|polizia|vigili del fuoco|ambulanza|politie|brandweer|policja|straż\w*|pogotowie"
                   r"|polis|itfaiye|ambulans|bomba|polisi|pemadam\w*|полиция|пожарн\w*|скорая\w*|cảnh sát|cứu hỏa|cấp cứu)\b|پلیس|اورژانس|آتش ?نشانی|الشرطة|الإسعاف|الإطفاء|الطوارئ|पुलिस|एम्बुलेंस|अग्निशमन|दमकल|警察|消防|救急|急救|报警|경찰|소방|구급", re.IGNORECASE)


def _no_amounts(names, values, said):
    """Say whether numbers are ones to call or years, "phone" or "year": in a chart the police would be longer than the fire brigade."""
    plain = [plain_digits(value).strip() for value in values]
    if any(re.fullmatch(r"0\d{4,}|[+(]?\d[\d ()/-]{6,}\d", value) for value in plain) and all(re.fullmatch(r"[+(]?\d[\d ()/.-]*", value) and not re.fullmatch(r"\d{1,3}(?:[ .]\d{3})+", value) for value in plain):
        return "phone"
    if all(re.fullmatch(r"\d{3,6}", value) for value in plain) and sum(bool(_HELP.search(name)) for name in names) * 3 >= len(names):
        return "phone"
    years = all(re.fullmatch(r"1\d\d\d|20\d\d", value) for value in plain) and any("1700" <= value <= "2099" for value in plain) and not any(map(is_time, names))
    return "year" if years and not _FLOW.search(said) and not _LEVEL.search(said) and not _COSTS.search(said) else ""


class _Maker:
    """Turns the parts of one page into sections."""

    def __init__(self, facts, kind, language):
        self.facts, self.kind, self.language = facts, kind, language
        self.reach, self.sections, self.remarks = [], [], []
        self.used = set()       # what a page shows only once, such as the diagram of an explanation
        self.beside = ""        # what stands behind the name of a business, such as its street
        self.tips = []          # what the author may want to know, although the page is good
        self.headline, self.numbers = ({number for number in map(read_number, re.findall(r"\d(?:[\d.,٬٫ \u00a0\u202f'’]*\d)?", plain_digits(text))) if number} for text in (facts.title, f"{facts.title}\n{facts.body}"))
        self.headline_money = set(_amounts(facts.title))
        name = facts.settings.get("name", "")
        if KINDS[kind].layout == "wide" and len(name) > 36 and ", " in name and not MISSING.search(name.split(", ")[0]):
            facts.settings["name"], self.beside = name.split(", ", 1)

    def add(self, section, title="", text=""):
        """Put a section on the page, with the heading and the sentences that belong to it."""
        if title and isinstance(section.get("text"), str) and section["text"].casefold().startswith(f"{title.casefold()}:"):       # "Payment: half in advance" below "Payment"
            section["text"] = capital(section["text"][len(title) + 1:].strip(), self.language)
        if section["type"] == "note":
            section.update({key: capital(section[key], self.language) for key in ("title", "text") if key in section})
        for item in section.get("items", ()):
            if isinstance(item, dict):
                item.update({key: capital(item[key], self.language) for key in ("title", "text", "change", "question") if isinstance(item.get(key), str)})
            elif isinstance(item, list) and section["type"] in ("facts", "questions"):
                item[1] = capital(item[1], self.language)
        only = section["items"][0] if section["type"] in ("facts", "questions") and len(section.get("items", ())) == 1 and not text else None
        if only and title.strip(" ?؟:").casefold() == (only[0] if isinstance(only, list) else str(only.get("question") or only.get("label") or "")).strip(" ?؟:").casefold():
            title = ""       # "Reward" above "Reward: 150 euros" says it twice
        if title:
            section = {"type": section["type"], "title": title, **{key: value for key, value in section.items() if key != "type"}}
        if text:
            section["text"] = f'{text}\n\n{section["text"]}' if section.get("text") else text
        self.sections.append(section)

    # Lists
    def list(self, items, title=""):
        """Return the section for a list."""
        if any(item.warn for item in items) and self.kind != "quiz":
            return self.steps(items, title)
        if self.kind == "recipe" and "ingredients" not in self.used and items[0].mark == "-" and len(items) > 2 and sum(bool(name) and split_amount(rest) is not None for name, rest in (split_name(item.said) for item in items)) * 2 > len(items):       # "Flour: 450 g"
            return self.ingredients(items)
        for shape in (self.quiz, self.checklist, self.links, self.contact, self.questions, self.times, self.figures, self.steps, self.pairs):
            section = shape(items, title)
            if section:
                return section
        return self.points(items)

    def body(self, item, rest):
        """The text of an item, with the lines below it as a list. One line alone is a sentence and needs no dash."""
        if len(item.under) == 1:
            return "\n".join(filter(None, [rest, item.under[0].said.replace("\n", " ")]))
        return "\n".join(filter(None, [rest, *("- " + under.said.replace("\n", " ") for under in item.under)]))

    def quiz(self, items, title):
        if self.kind != "quiz" and not (all(item.under for item in items) and any(RIGHT.search(under.text) for item in items for under in item.under)):
            return None
        asked, warned = [], [item.warn for item in items if item.warn]
        for item in items:
            question, why, answer = item.text, [], ""
            options = [re.sub(r"\A(?:\(?[A-Za-z][.)]|[آابپتجدهـ][.)-])\s+", "", under.text) for under in item.under]
            for line in [*item.more, *(line for under in item.under for line in under.more)]:
                line = line.lstrip("> ")
                if ANSWER.match(line):
                    answer = ANSWER.sub("", line, count=1).strip(" *")
                else:
                    why.append(WHY.sub("", line, count=1))
            said = [index for index, option in enumerate(options) if ANSWER.match(option)]
            if said:
                answer = ANSWER.sub("", options.pop(said[0]), count=1).strip(" *")
            if len(options) < 2:
                return None
            ticked = [index for index, under in enumerate(item.under) if under.ticked]
            right = ticked if len(ticked) == 1 else [index for index, option in enumerate(options) if RIGHT.search(option) or re.fullmatch(r"\*\*.+\*\*", option)]
            clean = [RIGHT.sub("", option).strip("* ") for option in options]
            if len(right) == 1:
                answer = clean[right[0]]
            elif not answer:
                self.remarks.append(f'the question "{question[:60]}" does not say which answer is right. Put a * behind the right one')
                answer = clean[0]
            asked.append({"question": without_number(question.strip("* ")), "options": clean, "answer": answer, **({"why": " ".join(why)} if why else {})})
        return {"type": "quiz", **({"text": "\n".join(warned)} if warned else {}), "items": asked}

    def checklist(self, items, title):
        if self.kind == "notice" or sum(item.ticked is not None for item in items) * 2 < len(items) or not any(item.ticked is not None for item in items):
            return None
        rows = []
        for item in items:
            name, rest = split_name(item.said)
            if name and _dialled(name, rest):       # "Tell Nuria by Friday: 612 555 014"
                rest = f"[{rest}](tel:{re.sub(r'[^0-9+]', '', plain_digits(rest))})"
            if name and rest and is_time(name):       # what happens on a day counts as much as the day
                row = {"title": f"**{name.strip('* ')}** {self.body(item, capital(rest, self.language))}"}
            else:
                row = {"title": name, "text": self.body(item, rest)} if name and rest else {"title": self.body(item, item.said)}
            rows.append({**row, "done": True} if item.ticked else row)
        return {"type": "checklist", "items": rows}

    def links(self, items, title):
        found = [_LINK.search(item.said) for item in items]
        if sum(map(bool, found)) * 2 <= len(items) or len(items) < 2 and self.kind != "links" or self.kind not in ("links", "report", "project", "explainer", "person", "product", "trip", "plan"):
            return None
        rows = []
        for item, link in zip(items, found):
            name, rest = split_name(item.said)
            if link and link[1]:
                before, after = item.said[:link.start()].strip(" *:–—-"), item.said[link.end():].strip(" *:–—-,()")
                row = {"title": link[1], "link": link[2], "text": " ".join(filter(None, (before, after)))}
            elif link:
                words = _bare(re.sub(r"([:：])\s*[,;،.–—-]\s*(?=\S|\Z)", r"\1 ", item.said[:link.start()] + item.said[link.end():]))
                first, more = split_name(words)
                bare = re.sub(r"\Ahttps?://(?:www\.)?|/\Z", "", link[3])       # on paper nobody can tap, so a short address stands there
                row = {"title": first or words or bare, "link": link[3], "text": " · ".join(filter(None, (bare if len(bare) <= 34 and (first or words) else "", more if first else "")))}
            else:
                missing = MISSING.search(rest)
                row = {"title": name or item.said, "link": missing[0] if missing else way_to_reach(name, rest) or "[web address]", "text": "" if missing and missing[0] == rest.strip() else rest if name else ""}
            rows.append({key: value for key, value in row.items() if value})
        return {"type": "links", "items": rows}

    def way(self, name, rest):
        """The number or address in a line. An invitation or a notice names no large sums, so "Lupita: 33 5555 0162" is one there too."""
        found = [] if KINDS[self.kind].layout != "card" or not name or len(name) > 30 else list(_phones(plain_digits(rest), True))
        return way_to_reach(name, rest) or (rest if found == [(0, len(rest))] else "")

    def ways(self, said):
        """The name, the rest and the way of a line. "Janet: 07700 900555, office@maplecourt.example" holds two ways, and each gets a row."""
        name, rest = _way_named(said, self.language)
        halves = _TWO_WAYS.fullmatch(rest)
        phone, mail = (halves[1], halves[2]) if halves and "@" in halves[2] else (halves[2], halves[1]) if halves else ("", "")
        if halves and _dialled("", phone) and "@" not in phone and re.fullmatch(r"[^\s@]+@[^\s@]+\.\w+", mail):
            second = reach_word("Email" if halves[2] == mail else "Phone", self.language)
            return [(name, halves[1], halves[1]), (second, halves[2], halves[2])]
        return [(name, rest, self.way(name, rest))]

    def contact(self, items, title):
        reached = [row for item in items for row in self.ways(item.said)]
        if not any(way for _, _, way in reached) or _told(items) or sum(split_price(rest) is not None for _, rest, _ in reached) * 2 > len(items):
            return None
        if KINDS[self.kind].layout == "card" and self.kind != "links":       # "Mass streamed on: stbrigids.example" among the hours is one more fact
            ways = [way for *_, way in reached if way]
            if len(ways) * 2 < len(reached) and not any("@" in way or re.search(r"[0-9]{3}", plain_digits(way)) for way in ways):
                return None
        if self.kind == "invoice":       # a bill has no buttons
            return {"type": "facts", "items": [_plain_way(*row) for row in reached]}
        rows = [[name, rest] if not way or way == rest else {"label": name, "value": rest, "link": way} for name, rest, way in reached]
        return {"type": "contact", "items": rows}

    def questions(self, items, title):
        asked = [split_name(item.said) for item in items]
        if len(items) < (1 if self.kind != "quiz" else 2) or not all(re.search(r"[?؟？]\W*\Z", name) and (rest or item.under) for (name, rest), item in zip(asked, items)):
            return None
        return {"type": "questions", "items": [[without_number(name), self.body(item, rest)] for (name, rest), item in zip(asked, items)]}

    def times(self, items, title):
        """Lines that begin with a day, a year or a time of day."""
        rows = [split_name(item.said) for item in items]
        if len(rows) > 2 and _DAY_OF.fullmatch(rows[0][0]) and 3 < len(rows[0][1]) < 50 and _A_DAY.search(plain_digits(rows[0][1])) and not items[0].under and all(CLOCK.match(plain_digits(name)) for name, _ in rows[1:]):
            section = self.times(items[1:], title)
            if section and section["type"] == "timeline":
                if self.kind in ("invitation", "notice") and not self.facts.settings.get("date"):
                    self.facts.settings["date"] = capital(rows[0][1], self.language)       # it stands above the headline
                else:
                    section["text"] = capital(rows[0][1], self.language)
                return section
        clocks = [bool(CLOCK.match(plain_digits(name))) for name, _ in rows]
        first = clocks.index(True) if True in clocks else 0
        if 0 < first < 3 and len(rows) > first + 1 and all(clocks[first:]) and not any(is_time(name) or _AFTERWARDS.match(name) or not name or not rest or item.under for (name, rest), item in zip(rows[:first], items)):
            section = self.times(items[first:], title)       # "Place: the school hall" is no hour of the day
            if section and section["type"] == "timeline" and "text" not in section:
                section["text"] = "\n".join(f"{name}: {rest}" if re.search(r"[*`[]", rest) else f"{name}: **{rest}**" for name, rest in rows[:first])
                return section
        alone = self.kind == "memorial" and len(items) == 1 and clocks[0] and bool(rows[0][1])       # the wake on one day and the mass on the next look alike
        if any(is_time(name) for name, _ in rows) and len(items) < 2 and not alone or sum(is_time(name) or bool(_AFTERWARDS.match(name)) and any(is_time(other) for other, _ in rows) for name, _ in rows) * 3 < 2 * len(items) or len(items) < 2 and not alone or sum(has_amount(item) for item in items) * 2 > len(items):
            return None
        if sum(bool(HOURS.match(_FROM_HOUR.sub("", plain_digits(rest)))) and len(rest) < 36 for _, rest in rows) * 2 > len(items):       # opening hours
            return {"type": "facts", "items": [[name, rest] for name, rest in rows]}
        drawn = self.pressure(rows)
        if drawn:
            return drawn
        entries = []
        for (name, rest), item in zip(rows, items):
            aside = re.match(r"\(([^()\n]{2,40})\)\s*[:,،]?\s+(\S.*)\Z", rest, re.DOTALL)       # "11:00 (Saturday): Lunch"
            head, more = (aside[2], aside[1]) if aside else split_name(rest) if rest else ("", "")
            if not head or len(head) > 60:
                sentence = first_sentence(rest)
                comma = re.match(r"([^,،\n]{3,60})[,،]\s+([^,،]+)(.*)\Z", rest, re.DOTALL) if not sentence and len(rest) > 70 else None
                if comma and len(comma[1].split()) > 2 and len(comma[2].split()) > 2:       # but not "Meet Anna, Ben, Cleo and the drivers"
                    sentence = comma[1], comma[2] + comma[3]
                work = re.match(r"([^,،\n]{3,60})[,،]\s+(?!(?:Ltd|Inc|LLC|GmbH|Corp|S\.?[AL]|jr|sr)\b)(\S.*)\Z", rest, re.DOTALL | re.IGNORECASE) if self.kind == "person" else None
                sentence = (work[1], work[2]) if work else sentence       # one job must not look unlike the next, only because its line is longer
                head, more = (sentence[0], capital(sentence[1], self.language)) if sentence else (rest, "") if len(rest) <= 70 else ("", rest)
            place = re.match(r"([^,،]+)[,،]\s+([^\d]+)\Z", name) if self.kind == "person" else None
            if place and (is_time(place[1]) or _YEARS.search(place[1])) and not is_time(place[2]):       # "2019 - 2022, Trattoria da Gino: waiter"
                name, more = place[1], "\n".join(filter(None, (f"**{place[2]}**" if more else place[2], more)))
            entry = {"when": name, "title": head, "text": more, "points": [under.said for under in item.under]}
            entries.append({key: value for key, value in entry.items() if value})
        return {"type": "timeline", "items": entries}

    def pressure(self, rows, called=""):
        """Blood pressure from day to day, such as 152/94, is a chart of two lines. In a list nobody sees whether it goes down."""
        found = [_PRESSURE.fullmatch(plain_digits(rest).strip()) for _, rest in rows]
        if len(rows) < 3 or None in found or not all(70 <= int(pair[1]) <= 260 and 30 <= int(pair[2]) <= int(pair[1]) - 10 for pair in found) or not all(is_time(name) for name, _ in rows) or not _CALLED_PRESSURE.search(f"{self.facts.title} {self.facts.body}"):       # 88/74 may be the result of a game
            return None
        said = called if called and called.casefold() not in self.facts.title.casefold() else ""
        said += " (mmHg)" if said and not re.search(r"mm\s?hg", said, re.IGNORECASE) and any(re.search(r"mm\s?hg", rest, re.IGNORECASE) for _, rest in rows) else ""
        remarks = [f"{name}: {pair[3] or pair[4]}" for (name, _), pair in zip(rows, found) if pair[3] or pair[4]]
        section = {"type": "chart", "kind": "line", "open": True, "series": [label("lower", self.language), label("upper", self.language)], "points": [[name, int(pair[2]), int(pair[1])] for (name, _), pair in zip(rows, found)]}
        said = said or ("mmHg" if any(re.search(r"mm\s?hg", rest, re.IGNORECASE) for _, rest in rows) else "")
        return {**section, "text": "\n".join(filter(None, [said, *remarks]))} if said or remarks else section

    def figures(self, items, title):
        """Names with amounts: prices, key figures or a chart."""
        rows = [split_name(item.said) for item in items]
        rows = [priced_end(item.said) if not name else (name, rest) for item, (name, rest) in zip(items, rows)]
        priced = [split_price(rest) for _, rest in rows]
        if all(price is None or MISSING.search(price[0]) for price in priced):       # nothing but [brackets] is no price list
            priced = [None] * len(rows)
        costs = read_costs(items, self.language) if self.kind in ("numbers", "plan", "project", "report", "trip") and _COSTS.search(f"{title} {self.facts.title}") else None
        if costs:
            self.remarks += costs.fixes
            self.tips += costs.tips
            return costs.section()
        whole = self.whole_cost(rows, priced, title)
        if whole:
            return whole
        named = all(name and rest for name, rest in rows) and _no_amounts([name for name, _ in rows], [rest for _, rest in rows], f"{title} {self.facts.title}")
        if named:
            return {"type": "facts", "items": [{"label": name, "value": rest, "link": "tel:" + re.sub(r"[^0-9+]", "", plain_digits(rest))} if named == "phone" else [name, rest] for name, rest in rows]}
        if self.kind in ("menu", "business", "product") and sum(map(bool, priced)) * 3 >= 2 * len(items) or self.kind not in ("numbers", "report", "project", "plan", "invoice", "compare") and len(items) > 1 and all(priced):
            return self.prices(items, rows, priced)
        found = [split_amount(rest) for _, rest in rows]
        if self.kind in ("menu", "business", "product") and len(items) > 1 and sum(map(bool, found)) * 3 >= 2 * len(items) and _PRICED.search(title):       # "6.000 per kg" below "Prices"
            return self.prices(items, rows, found)
        if not all(name for name, _ in rows) or sum(map(bool, found)) * 5 < 4 * len(items):
            return None
        if self.kind in ("invitation", "notice", "memorial", "recipe", "person", "invoice") or not all(found):
            return None
        names, values = [name for name, _ in rows], [part[0] + (f" {part[1]}" if part[1] else "") for part in found]
        remarks = [part[2] for part in found]
        odd = [index for index, value in enumerate(values) if not is_money(value)]
        spare = _no_costs(names, [read_number(value) for value in values])
        odd = odd or sorted(spare)
        if odd and (spare == set(odd) or len(odd) * 3 <= len(names)) and len(names) - len(odd) >= 3 and not any(remarks):       # the number of bills among the sales stands beside the chart and not in it
            kept = [index for index in range(len(names)) if index not in odd]
            section = self.chart([names[index] for index in kept], [values[index] for index in kept], (), title)
            return {**section, "text": "\n".join(filter(None, [section.get("text", ""), *(f"{names[index]}: {values[index]}" for index in odd)]))} if section else self.tiles(names, values, remarks)
        if odd and len(odd) < len(names):
            return self.tiles(names, values, remarks)
        return self.chart(names, values, remarks, title) or self.tiles(names, values, remarks)

    def whole_cost(self, rows, priced, title):
        """A list of costs with their sum: the budget of a journey, or amounts whose sum the notes themselves name, such as the fee for a school trip."""
        apart = _no_costs([name for name, _ in rows], [price and read_number(price[0]) for price in priced])
        beside = [index in apart or bool(_ABOUT_SUM.match(name)) for index, (name, _) in enumerate(rows)]
        if self.kind not in ("menu", "business", "product", "compare", "invoice"):
            priced = [self.worked(name, rest) or _for_all(price) if name and not aside else price for (name, rest), price, aside in zip(rows, priced, beside)]
        good = [bool(name and price and is_money(price[0]) and not price[1] and not aside) for (name, _), price, aside in zip(rows, priced, beside)]
        paid = [(name, price) for (name, _), price, own in zip(rows, priced, good) if own]
        strange = sum(not own and not aside for own, aside in zip(good, beside))
        if any(any(map(is_money, re.split(r"(?<=[\d\W])\s*[–—-]\s*(?=\W?\d)", rest)[:2])) and re.search(r"\d[^\d\n]{0,4}[–—-]\s*\W?\d", rest) and not _ABOUT_SUM.match(name) for name, rest in rows):       # "Food: €40–60" belongs to the sum, and nobody knows with how much
            return None
        amounts = [read_number(price[0]) for _, price in paid]
        if len(paid) < 2 or None in amounts or min(amounts) <= 0 or units([price[0] for _, price in paid])[0]:
            return None
        unknown = any(not own and not aside and re.search(r"\d", plain_digits(rest)) for own, aside, (_, rest) in zip(good, beside, rows))       # "$80 per night": nobody knows how many
        found, right = self.checked([name for name, _ in paid], [price[0] for _, price in paid], silent=unknown)
        if not right or self.kind in ("menu", "business", "product", "compare"):
            return None
        above = [index for index in range(len(paid)) if found and index < found[0]]
        below = [index for index in range(len(paid)) if found and index > found[0] and index not in found] if len(above) > 1 and abs(sum(amounts[index] for index in above) - amounts[found[0]]) < 0.006 else []       # who still owes what: said below the sum and not added to it
        whole = sum(amount for index, amount in enumerate(amounts) if index not in found and index not in below)
        named = self.kind in ("numbers", "plan", "project", "report", "trip") and _COSTS.search(title) and not any(_EACH.search(name) for name, _ in paid) and not unknown
        places = [index for index, own in enumerate(good) if own]
        counted = {places[index] for index in range(len(paid)) if index not in below and (index not in found or abs(amounts[index] - whole) < 0.006)}       # "Total for all eight" below the total for one stays as well
        other = [_joined(*row) for index, row in enumerate(rows) if index not in counted]
        other += [_told_behind(paid[index][1][2], self.language) for index in found if places[index] in counted and "\u00d7" not in paid[index][1][2] and re.search(r"[^\W\d_]{2}", paid[index][1][2])]
        paid = [pair for index, pair in enumerate(paid) if index not in found and index not in below]
        amounts = [amount for index, amount in enumerate(amounts) if index not in found and index not in below]
        drawn = self.kind in ("numbers", "plan", "project", "report") and len(paid) > 2 and not strange and not any(price[2] for _, price in paid)       # a chart, which adds up as well
        if len(paid) < 2 or strange * 2 > len(paid) or drawn or not (found or named or any(abs(sum(amounts) - number) < 0.006 for number in _amounts(f"{self.facts.title}\n{self.facts.body}") - _amounts("\n".join(rest for _, rest in rows)))):
            return None         # "£5" and "£1, or 6 for £5" are prices, although their sum stands there as a 6
        columns = [label("item", self.language), label("amount", self.language)]
        section = {"type": "table", "columns": columns, "rows": [[f"{name} ({price[2]})" if price[2] else name, price[0]] for name, price in paid], "sum": columns[1]}
        return {**section, "note": "\n".join(other)} if other else section

    def worked(self, name, rest):
        """What "€60 a day, 5 days" and "€630 for 3 nights" come to, as (amount, "", how), or None when there is nothing to work out."""
        line = BillReader([rest], self.language).line(name, rest) if re.search(r"\d\D+\d", plain_digits(rest)) else None
        return (line.cell, "", line.remark) if line and line.kind == "work" and line.number and (split_amount(rest) is None or re.search(r"\d[^×]*×\D*\d", plain_digits(line.remark))) else None

    def tiles(self, names, values, remarks):
        if len(names) > 6:
            return None
        return {"type": "numbers", "items": [{"label": name, "value": value, **({"change": remark} if remark else {})} for name, value, remark in zip(names, values, remarks)]}

    def remark(self, text):
        if text not in self.remarks:
            self.remarks.append(text)

    def checked(self, names, values, silent=False):
        """Return the places of the totals among amounts, and whether the others add up to the first of them."""
        numbers = [read_number(value) for value in values]
        whole = [index for index in totals_among(names, numbers) if numbers[index] is not None]
        if not whole or any(map(is_percent, values)):
            return whole, True
        first, own = whole[0], numbers[whole[0]]
        apart = _no_costs(names, numbers)
        others = [index for index in range(len(names)) if index not in whole and index not in apart and not _ABOUT_SUM.match(names[index]) and numbers[index] is not None]
        above = [index for index in others if index < first]
        come, go = ([numbers[index] for index in others if bool(_COMES_IN.fullmatch(names[index])) is side] for side in (True, False))
        sums = [sum(numbers[index] for index in others), *([sum(numbers[index] for index in above)] if len(above) > 1 else []), *([sum(come) - sum(go), sum(come), sum(go)] if come and go else [])]
        if len(others) < 2 or any(abs(number - own) <= 0.005 * abs(own) for number in sums):
            return whole, True
        if not silent:
            self.remark(f'"{names[first]}: {values[first]}" is not what the other lines add up to ({sums[1] if len(above) > 1 else sums[0]:,.10g}). Correct the line that is wrong, or take the total out')
        return whole, False

    def chart(self, names, values, remarks=(), title=""):
        """Three or more amounts of one kind make a chart. A total among them is taken out, and the page adds it up itself."""
        numbers = [read_number(value) for value in values]
        if sorted(numbers) == list(range(1, len(numbers) + 1)):       # places in an order are no amounts
            return None
        whole, right = self.checked(names, values)
        if not right:
            return None
        apart = _no_costs(names, numbers)
        beside = [index for index in range(len(names)) if index not in whole and (index in apart or _ABOUT_SUM.match(names[index]) or whole and index > whole[0])]
        rest = [index for index in range(len(names)) if index not in whole and index not in beside]
        if len(rest) < 3 and beside and not apart:
            beside, rest = [], [index for index in range(len(names)) if index not in whole]
        if len(rest) < 3 or any(remarks[index] for index in rest if remarks) or units([values[index] for index in rest])[0] or any(number is None for number in numbers) or max(map(len, names)) > 46:
            return None
        points = [[names[index], values[index]] for index in rest]
        shares = all(is_percent(value) for _, value in points)
        behind = [_joined(names[index], values[index]) for index in beside] + [_told_behind(remarks[index], self.language) for index in whole if remarks and re.search(r"[^\W\d_]{2}", remarks[index])]
        section = {"type": "chart", "points": points, **({"text": "\n".join(behind)} if behind else {})}
        if shares and abs(sum(numbers[index] for index in rest) - 100) <= 1 and len(points) <= 7:
            section["kind"] = "share"
        elif not all(is_time(name) for name, _ in points):
            section["kind"] = "bars"
        total = sum(numbers[index] for index in rest)
        if not shares and min(numbers[index] for index in rest) >= 0 and any(numbers) and (whole or self.adds_up(points, [numbers[index] for index in rest], title)):
            near = next((number for number in self.headline if 0.93 * total < number < 1.07 * total and abs(number - total) > 0.006 and number not in numbers and (number not in self.headline_money or is_money(points[0][1]))), None)       # "Keep the £4,500" says nothing about 4,700 visitors
            if near is None:
                section["total"] = True
            else:       # two sums for one thing confuse, and only the author knows what lies between them
                self.tips.append(f'the amounts from "{points[0][0]}" to "{points[-1][0]}" add up to {total:,.10g}, and the headline says {near:,.10g}, so the page adds no total there')
        said = f"{self.facts.title}\n{title}"
        named = [name for name in names if any(word.casefold() == name.casefold() or is_time(word) and is_time(name) and len(name) > 2 and word.casefold().startswith(name.casefold()) for word in re.findall(r"[^\W_]+", said))
                 or len(name.split()) > 1 and re.search(rf"(?<!\w){re.escape(name)}(?!\w)", said, re.IGNORECASE)]
        if len(named) == 1 and named[0] in [name for name, _ in points] and section.get("kind") != "share":
            section["highlight"] = named[0]
        return section

    def adds_up(self, points, numbers, title):
        """Money that is spent or earned has a sum, and so have the visitors of a week. The weight of a person has none, nor have income and rent together.

        A page without a sum is a good page, and one with a senseless sum is not, so a doubt means no.
        """
        values, names = [value for _, value in points], [name for name, _ in points]
        if self.kind == "compare":       # nobody takes all three offers
            return False
        if any(_MEASURED.search(name) for name, _ in points) or any(ends_in_its_sum(numbers[:index] + numbers[index + 1:] + [number]) for index, number in enumerate(numbers)):
            return False
        if any(abs(sum(numbers) - number) < 0.006 for number in self.numbers - set(numbers)):       # the notes name this sum
            return True
        measures = units([re.sub(r"\A\D*[\d.,٬٫]+", "1 ", plain_digits(value)) for value in values])[1]
        come = sum(bool(_COMES_IN.fullmatch(name)) for name in names)
        if 0 < come < len(names) or re.search(r"°|/|\b(?:bpm|km/h|mph|kph|points?|stars?|marks?)\b", values[0]) or measures & _LEVEL_UNITS or any(re.search(r"\b(?:an?|per|each)\b|هر|لكل|प्रति", value) for value in values):
            return False
        said = " ".join([title, *re.findall(r"[^\W\d_]{3,}", values[0])])
        level, flow = bool(_LEVEL.search(said)), bool(_FLOW.search(f"{self.facts.title} {said} {' '.join(names)}"))
        rising = len(numbers) > 3 and all(map(is_time, names)) and max(numbers) < 1.6 * min(numbers) and (numbers == sorted(numbers) or numbers == sorted(numbers, reverse=True))
        if level or rising and not flow:
            return False
        way = bool(measures & {"km", "mile", "hour", "minute"}) and all(map(is_time, names))       # what somebody runs or works from day to day
        return is_money(values[0]) and not _LEVEL.search(self.facts.title) or flow or way

    def prices(self, items, rows, priced):
        entries = []
        for item, (name, rest), price in zip(items, rows, priced):
            entry = {"title": name or item.text, "price": price[0], "unit": price[1], "text": price[2]} if price else {"title": name or item.text, "text": rest if name else ""}
            if item.under:
                entry["points"] = [under.said for under in item.under]
            entries.append({key: value for key, value in entry.items() if value})
        if self.kind in ("business", "product") and len(entries) <= 4 and (any(len(entry) > 2 for entry in entries) or "prices" not in self.used and len(entries) > 1):
            self.used.add("prices")
            return {"type": "prices", "items": entries}
        self.used.add("prices")
        for entry in entries:
            if "points" in entry:
                points = entry.pop("points")
                entry["text"] = "\n".join(filter(None, [entry.get("text", ""), *(points if len(points) == 1 else ("- " + point for point in points))]))
        return {"type": "menu", "items": entries}

    def steps(self, items, title):
        numbered = all(item.mark == "1" for item in items) or any(item.warn for item in items) or all(item.mark == "#" and without_number(item.text) != item.text for item in items)
        if not numbered or len(items) < 2 and not items[0].warn:
            return None
        rows = []
        for item in items:
            name, rest = (without_number(item.text), "\n".join(item.more)) if item.mark == "#" else split_name(item.said)
            name, rest = (name, rest) if name else (rest, "")
            rest = self.body(item, rest)
            rows.append({"title": name, "text": rest} if rest else {"title": name})
            if item.warn:
                rows[-1]["warn"] = capital(item.warn, self.language)
        drawn = not any(item.warn for item in items) and 3 <= len(rows) <= 6 and all(len(row["title"]) <= 34 and len(row.get("text", "")) <= 110 and not re.search(r"^- ", row.get("text", ""), re.MULTILINE) for row in rows)
        if self.kind == "explainer" and drawn and "diagram" not in self.used:
            self.used.add("diagram")
            return {"type": "diagram", "shape": "cycle" if _CYCLE.search(f"{title} {self.facts.title}") else "line", "items": rows}
        return {"type": "steps", "items": rows}

    def pairs(self, items, title):
        """Names with a text: facts in a row, or cards."""
        rows = [(item.text, "\n".join(item.more)) if item.mark == "#" else split_name(item.said) for item in items]
        if self.kind == "person":       # "Staff Nurse, City Hospital (2021 - 2026)"
            rows = [(rest, "") if not name and _worked(rest) else (name, rest) for name, rest in rows]
        if not all(name and (rest or item.under or self.kind == "person" and _worked(name)) for (name, rest), item in zip(rows, items)):
            return None
        if self.kind == "menu" and title and items[0].mark == "-" and not any(item.under or HOURS.search(plain_digits(rest)) or way_to_reach(name, rest) for item, (name, rest) in zip(items, rows)):       # the dishes of a set menu have no prices
            return {"type": "menu", "items": [{"title": name, "price" if is_money(rest) else "text": rest} for name, rest in rows]}
        length = sum(len(rest) for _, rest in rows) / len(rows)
        jobs = self.kind == "person" and sum(bool(_YEARS_LONG.search(plain_digits(f"{name} {rest}"))) for name, rest in rows) * 2 > len(rows) or not all(rest or item.under for (_, rest), item in zip(rows, items))
        facts = items[0].mark == ":" or not jobs and (length <= 44 and self.kind not in ("business", "product", "explainer") or length <= 24)
        narrow = KINDS[self.kind].layout == "card" and length <= 90 and all(rest for _, rest in rows) and len(rows) > 1
        if (facts or narrow) and items[0].mark != "#" and not any(item.under for item in items):
            return {"type": "facts", "items": [[name, rest] for name, rest in rows]}
        if self.kind == "person":
            entries = []
            for (name, rest), item in zip(rows, items):
                plain, line = plain_digits(name), plain_digits(rest).split("\n")[0]
                when, years = "", _worked(plain) or _YEARS.fullmatch(line)
                if years and years.string == plain and rest and _AT_WEEKENDS.fullmatch(name[:years.start("years")]):
                    when, (name, rest) = name, first_sentence(rest, most=70) or re.split(r"[,،]\s+", rest, maxsplit=1) if first_sentence(rest, most=70) or len(re.split(r"[,،]\s+", rest, maxsplit=1)) == 2 else (rest, "")
                    rest = capital(rest, self.language)
                elif years and years.string == plain:
                    when, name = name[years.start("years"):years.end("years")], name[:years.start()].rstrip(" ,|·–—-(")
                    name += ")" * (name.count("(") - name.count(")"))       # "Diploma (UPSI, 2016)"
                    if not name and rest:       # "2014 to 2021: Osei & Sons, carpenter. Built 120 kitchens."
                        name, rest = first_sentence(rest, most=70) or (rest.split("\n", 1) if "\n" in rest else (rest, ""))
                elif years:
                    when, rest = rest[years.start("years"):years.end("years")], rest[len(line):].strip()
                elif _YEARS_FIRST.match(plain + " "):       # "Since 2019, Hallam Fixings: warehouse"
                    years = _YEARS_FIRST.match(plain + " ")
                    when, name = name[years.start("years"):years.end("years")], capital(name[years.end():], self.language) or rest
                else:
                    years = _YEARS_FIRST.match(plain_digits(rest))
                    when = rest[years.start("years"):years.end("years")] if years else ""
                    if years and years["end"] not in ",،":       # "2014 to 2021, when the shop closed" stays whole
                        rest = capital(rest[years.end():], self.language)
                entries.append({key: value for key, value in (("when", when.strip()), ("title", name), ("text", rest), ("points", [under.said for under in item.under])) if value})
            return {"type": "timeline", "items": entries}
        if len(rows) == 1 and items[0].mark != "#":
            return None
        return {"type": "cards", "items": [{key: value for key, value in (("title", name), ("text", rest), ("points", [under.said for under in item.under])) if value} for (name, rest), item in zip(rows, items)]}

    def ingredients(self, items):
        self.used.add("ingredients")
        return {"type": "checklist", "items": [" ".join(filter(None, split_name(item.said))) if not item.under else self.body(item, item.said) for item in items]}

    def points(self, items):
        words = [self.body(item, item.said) for item in items]
        if self.kind == "person" and len(items) > 2 and all(len(word) <= 34 for word in words) or self.kind in ("business", "product") and 1 < len(items) < 9 and all(len(word) <= 22 for word in words):
            return {"type": "tags", "items": words}
        if self.kind == "recipe" and "ingredients" not in self.used and items[0].mark == "-":
            return self.ingredients(items)
        if any(item.under for item in items) and len(items) > 1:
            return {"type": "cards", "items": [{"title": item.said, "points": [under.said for under in item.under]} if item.under else {"title": item.said} for item in items]}
        return {"type": "points", "items": words}

    # Tables
    def table(self, rows, title):
        width = max(map(len, rows))
        rows = [row + [""] * (width - len(row)) for row in rows]
        columns, rows = [cell.strip("*") if self.kind != "compare" else cell for cell in rows[0]], rows[1:]
        if rows and width > 2 and not any(columns):
            self.tips.append("a table has no line with the names of its columns. Write one as its first line, and |---|---| below it")
        if not rows:
            return {"type": "points", "items": [" · ".join(filter(None, columns))]}
        drawn = self.pressure(rows, columns[1]) if width == 2 else None
        if drawn:
            return drawn
        if width > 2 and (self.kind == "compare" and "compare" not in self.used or all(cell.strip().casefold() in YES | NO for row in rows for cell in row[1:])):
            self.used.add("compare")
            self.column_sums(columns, rows)
            return self.compare(columns, rows)
        rows = [[re.sub(r"\A\*\*(.+)\*\*\Z", r"\1", cell) for cell in row] for row in rows]
        if self.kind in ("numbers", "report", "project", "explainer") and width in (2, 3, 4) and len(rows) >= 3:
            chart = self.series(columns, rows, title)
            if chart:
                return chart
        self.column_sums(columns, rows)
        section = {"type": "table", "columns": columns, "rows": rows}
        words = {cell for row in rows for cell in row[1:] if cell and len(cell) <= 28}
        states = {word: tone for tone, pattern in (("bad", _LATE), ("good", _GOOD), ("warn", _WAIT)) for word in words if pattern.match(word)}
        if states:
            section["states"] = states
        return section

    def column_sums(self, columns, rows):
        """Compare the last line of a table, when it is a total, with the lines above it."""
        sums = [index for index, row in enumerate(rows) if is_total(row[0].strip("* "))]
        if sums != [len(rows) - 1] or len(rows) < 3 or self.kind == "compare" and re.search(r"\d", plain_digits(rows[-1][0])):
            return
        for place in range(1, len(columns)):
            cells = [row[place].strip("* ") for row in rows]
            numbers = [read_number(cell) for cell in cells]
            if self.kind == "compare" and not (all(map(is_money, cells)) and not any(comes_again(name) or _EACH.search(name) for name, *_ in rows)):       # "Per month" and "Setup" need not add up
                continue
            if None not in numbers and all(split_amount(cell) for cell in cells) and not any(map(is_percent, cells)) and not units(cells)[0] and abs(sum(numbers[:-1]) - numbers[-1]) > 0.005 * abs(numbers[-1]):
                below = f' under "{RIGHT.sub("", columns[place]).strip("* ")}"' if len(columns) > 2 and columns[place] else ""
                self.remark(f'"{rows[-1][0]}: {cells[-1]}"{below} in the table is not what the lines above it add up to ({sum(numbers[:-1]):,.10g}). Correct the line that is wrong')

    def series(self, columns, rows, title):
        """A table of nothing but names and amounts of one kind is a chart."""
        cells = [row[1:] for row in rows]
        numbers = [read_number(cell) for row in cells for cell in row]
        if any(number is None for number in numbers) or any(split_amount(cell) is None or split_amount(cell)[2] for row in cells for cell in row) or units([cell for row in cells for cell in row])[0]:
            return None
        names = [row[0] for row in rows]
        if sorted(numbers) == list(range(1, len(numbers) + 1)):       # places in an order are no amounts
            return None
        if any(_no_amounts(names, column, f"{title} {name} {self.facts.title}") for name, column in zip(columns[1:], zip(*cells))):
            return None
        if len(columns) == 2:
            found = self.chart(names, [row[0] for row in cells], (), f"{title} {columns[1]}")
            if found and columns[1] and columns[1].casefold() not in title.casefold():
                found["text"] = "\n".join(filter(None, [columns[1], found.get("text", "")]))
            return found
        if not all(columns[1:]) or not all(map(is_time, names)) or totals_among(names, [read_number(row[0]) for row in cells]) or max(numbers) > 12 * max(1e-9, min(max(read_number(row[index]) for row in cells) for index in range(len(columns) - 1))):
            return None
        return {"type": "chart", "kind": "line" if len(rows) > 4 else "columns", "series": columns[1:], "points": [list(row) for row in rows]}

    def compare(self, columns, rows):
        if len(rows) < 5 and _kinds(zip(*(row[1:] for row in rows))) > _kinds(row[1:] for row in rows):       # each row is an option: turn the table
            columns, *rows = [list(line) for line in zip(columns, *rows)]
        elif sum(bool(RIGHT.search(row[0])) for row in rows) == 1 and not any(RIGHT.search(name) for name in columns[1:]) and len(rows) < 6:       # the star stands behind the name of an option
            columns, *rows = [list(line) for line in zip(columns, *rows)]
        marked = [index for index, name in enumerate(columns) if index and (RIGHT.search(name) or re.fullmatch(r"\*\*.+\*\*", name.strip()))]
        clean = [RIGHT.sub("", name).strip("* ") for name in columns]
        section = {"type": "compare", "columns": clean, "rows": [[re.sub(r"\A\*\*(.+)\*\*\Z", r"\1", cell) for cell in row] for row in rows]}
        asked = self.facts.settings.get("pick", "").strip("* ").casefold()
        said = [line.casefold() for line in self.facts.body.split("\n") if _PICKED.search(line) and "|" not in line]
        said = [name for name in clean[1:] if name and any(name.casefold() in line for line in said)]       # "We recommend Little Oaks" counts more than a bold name
        pick = next((name for name in clean[1:] if asked and (name.casefold() in asked or asked in name.casefold())), "") or (said[0] if len(said) == 1 else clean[marked[0]] if len(marked) == 1 else "")
        if pick:
            section["pick"] = pick
        return section

    # The page
    def reached(self, items):
        """Keep ways to reach somebody for the end of the page. Returns the other lines."""
        ways = [self.ways(item.said) for item in items]
        if self.kind == "invoice" or not any(way for rows in ways for *_, way in rows) or _told(items):
            return items
        keep = [index for index, ((_, rest, way), *_) in enumerate(ways) if not way and (self.kind not in _WIDE or split_price(rest) is not None)]
        self.reach += [row for index, rows in enumerate(ways) if index not in keep for row in rows]
        return [items[index] for index in keep]

    def top(self, content):
        """What stands under the title: sentences, key figures and facts."""
        texts, first = [], True
        for kind, value in _one_note(self.facts.top.blocks):
            if kind == "text":
                texts.append(value)
                continue
            if kind == "list" and self.kind == "links" and self.cards(value):
                continue
            if kind == "list" and value[0].mark != "1" and value[0].ticked is None:
                rest = self.reached(value)
                if not rest:
                    continue
                listed = self.figures(rest, "") if self.kind in ("menu", "business", "product") and len(rest) > 1 else None
                if listed and listed["type"] in ("menu", "prices"):
                    self.add(listed)
                    continue
                found = [split_amount(split_name(item.said)[1]) for item in rest]
                if self.kind == "recipe" and len(rest) > 3 and sum(map(bool, found)) * 2 >= len(rest):
                    self.add(self.ingredients(rest))
                    continue
                names, amounts = [split_name(item.said)[0] for item in rest], [part and part[0] for part in found]
                if all(amounts) and all(map(is_money, amounts)):       # a wrong total has to be found here too
                    self.checked(names, amounts)
                if self.kind in ("numbers", "report", "project", "explainer", "plan", "product") and 1 < len(rest) <= 6 and sum(map(bool, found)) * 3 >= 2 * len(rest):
                    self.add({"type": "numbers", "items": [
                        {"label": split_name(item.said)[0], "value": " ".join(filter(None, part[:2])) if part else split_name(item.said)[1], **({"change": part[2]} if part and part[2] else {})} for item, part in zip(rest, found)]})
                    continue
                if all(name and len(more) <= 160 for name, more in (split_name(item.said) for item in rest)) and not any(item.under for item in rest) and not all(is_time(split_name(item.said)[0]) for item in rest):
                    pairs = [split_name(item.said) for item in rest]
                    self.add({"type": "facts", "items": [_plain_way(name, more, way_to_reach(name, more)) if self.kind == "invoice" else [name, more] for name, more in pairs], **({"top": True} if self.kind == "person" else {})})
                    continue
                self.add(self.list(rest))
            else:
                self.block(kind, value)
        if self.kind == "memorial" and len(texts) == 1 and "\n" not in texts[0] and len(texts[0]) <= 340:
            left, lines = texts[0], []
            while cut := first_sentence(left, most=200):
                lines, left = [*lines, cut[0] + "."], cut[1]
            texts = ["\n".join([*lines, left])] if len(lines) < 5 else texts
        if texts:
            content["text"] = texts[0] if len(texts) == 1 else texts

    def cards(self, items, title="", text=""):
        """The rows of a page of links: every way to reach somebody is one, and what leads nowhere, such as opening hours, stands below them."""
        rows, others = [], []
        for item in items:
            name, rest = _way_named(item.said, self.language)
            way = "" if _LINK.search(item.said) else _account(name, rest) or _whatsapp(name, way_to_reach(name, rest), self.language)
            if way:
                way = way if re.search(r"[^\W\d]", way) else "tel:" + re.sub(r"[^0-9+]", "", plain_digits(way))
                rows.append(Item(item.mark, f"[{name or rest}]({way}) {rest if name else ''}"))
            elif name and rest and not _LINK.search(item.said) and not MISSING.search(rest):
                others.append(item)
            else:
                rows.append(item)
        section = self.links(rows, title) if rows else None
        if not section:
            return False
        self.add(section, title, text)
        if others:
            self.add(self.list(others))
        return True

    def block(self, kind, value, title="", text=""):
        if kind == "list" and self.kind == "links" and self.cards(value, title, text):
            return
        if kind == "list":
            section = self.list(value, title)
            if section["type"] == "points" and len(section["items"]) == 1 and isinstance(section["items"][0], str) and KINDS[self.kind].layout == "card":       # a dot under a heading in the middle looks lost
                section = {"type": "text", "text": section["items"][0]}
            main = section["type"] == "contact" and self.last_word(section, title)
            if main and self.kind in _WIDE:
                title = title or self.facts.settings.get("name", "")
            self.add(section, title, text)
            if main:
                self.met = self.sections[-1]
        elif kind == "table":
            self.add(self.table(value, title), title, text)
        elif kind == "bill":
            self.add(value.section(), title, text)
        elif kind == "note":
            head, rest = split_name(value) if not value.startswith("- ") and re.match(r"[^:：=\n]{1,60}[:：]", value) else ("", "")
            note = {"title": head, "text": rest} if head and rest and len(head) <= 60 else {"text": value}
            self.add({"type": "note", **({"tone": "warn"} if self.kind == "notice" else {}), **note}, title, text)
        elif kind == "quote":
            said = self.quote(value)
            self.add({"type": "quote", **said} if "name" in said or self.kind in ("person", "memorial", "business") else {"type": "note", "text": value}, title, text)

    def quote(self, value):
        """The words of somebody, and the name behind them."""
        said = _BY_NAME.match(value)
        if not said:
            return {"text": value.strip("\"“”«» ")}
        name, _, role = said[2].partition(",")
        return {"text": said[1].strip("\"“”«» "), "name": name.strip("* "), **({"role": role.strip()} if role.strip() else {})}

    def part(self, part):
        if self.kind == "compare" and RIGHT.search(part.title):
            part.title = f"{RIGHT.sub('', part.title)} ({label('pick', self.language)})"
        texts = [value for kind, value in part.blocks if kind == "text"]
        others = [(kind, value) for kind, value in part.blocks if kind != "text"]
        if not others:
            if texts and split_amount(part.title) and len(part.title) <= 16 and len(texts) == 1:
                self.add({"type": "big", "value": part.title, "text": texts[0]})
            elif texts:
                self.add({"type": "text", "text": texts if len(texts) > 1 else texts[0]}, part.title)
            elif part.title:
                self.remarks.append(f'the heading "{part.title}" has nothing under it, so it is left out')
            return
        title, text, waiting = part.title, "", list(part.blocks)
        if others[0][0] == "note" and any(kind != "note" for kind, _ in others):       # the list keeps the heading, and the warning stands below it
            waiting.sort(key=lambda other: other[0] == "note")
        waiting = _one_note(waiting)
        while waiting:
            kind, value = waiting.pop(0)
            if kind == "text" and any(name != "note" for name, _ in waiting):       # a text belongs to what stands below it, and a warning stands by itself
                text = f"{text}\n\n{value}" if text else value
                continue
            if kind == "text" or kind == "quote" and text:
                self.add({"type": "text", "text": "\n\n".join(filter(None, [text, value if kind == "text" else ""]))}, title)
                title = text = ""
                if kind == "text":
                    continue
            if kind == "quote":
                said = [value]
                while waiting and waiting[0][0] == "quote":
                    said.append(waiting.pop(0)[1])
                if len(said) > 1:
                    self.add({"type": "quote", "items": [self.quote(words) for words in said]}, title)
                    title = ""
                    continue
            if kind == "list" and self.kind in ("business", "product", "menu"):       # "Phone: 555 0133" below the prices
                ways = [item for item in value if way_to_reach(*_way_named(item.said, self.language))]
                if ways and len(ways) * 2 < len(value) and any(split_price(split_name(item.said)[1]) for item in value):
                    self.reached(ways)
                    value = [item for item in value if item not in ways]
            if kind == "list" and value[0].mark == ":" and (waiting or not title):       # "Call Sam: 01632 960 111" below a price list
                value = self.reached(value)
                if not value:
                    continue
            self.block(kind, value, title, text)
            title = text = ""
        if text:
            self.add({"type": "text", "text": text}, title)

    def last_word(self, section, title):
        """Join what the top of the page said about reaching somebody with the first section that is about it. What stands under a later heading is about somebody else, such as the undertaker or a reference."""
        if getattr(self, "met", None) or self.kind == "person" and _REFEREES.search(title):
            return False
        rows = [row if isinstance(row, dict) else {"label": row[0], "value": row[1]} for row in section["items"]]
        known = {plain_digits(row["value"]) for row in rows}
        above = [{"label": name, "value": rest, "link": way} for name, rest, way in self.reach if plain_digits(rest) not in known]
        rows = above + rows if self.kind == "person" else rows + above
        self.reach = [(row["label"], row["value"], row.get("link") or self.way(row["label"], row["value"])) for row in rows]
        return True

    def called(self):
        """The phone numbers in the sentences of a page, with the name before each, when no line of its own gives one."""
        found, unnamed = [], reach_word("Phone", self.language)
        unnamed = "" if unnamed == "Phone" and primary(self.language) != "en" else unnamed
        for line in self.facts.body.split("\n"):
            plain, end = plain_digits(line), 0
            for start, stop in _phones(plain, KINDS[self.kind].layout == "card"):
                before = _BEFORE_NUMBER.sub("", line[end:start])
                end = stop
                words = re.findall(r"[^\W\d_]+|[^\w\s]", before)[-3:]
                name = []       # "Ring us: Ellie 07700 …" is about Ellie, and "Ring 07700 …" about nobody
                while len(words) > 1 and words[-1][:1].isupper() and len(words[-1]) > 1 and len(name) < 2 and words[-2] not in ".!?":
                    name.insert(0, words.pop())
                if plain[start:stop] not in [way for *_, way in found]:
                    found.append((" ".join(name) or unnamed, line[start:stop], plain[start:stop]))
        return found if len(found) < 4 else []

    def call(self, content):
        """A line of a notice that says only whom to call becomes the box with the large number, with what stands behind the number below it."""
        lede = content.get("text") or ""
        above = lede if isinstance(lede, list) else lede.split("\n") if isinstance(lede, str) else []
        lines = [(place, section.get("text")) for place, section in enumerate(self.sections) if section["type"] == "text"]
        for place, said in ([(-1, above[-1])] if len(above) > 1 else []) + lines:
            if not isinstance(said, str) or len(said) > 100 or "\n" in said:
                continue
            said = re.sub(r"\[([^\]]+)\]\(tel:[^)]*\)", r"\1", said)
            found = list(_phones(plain_digits(said), True))
            if len(found) != 1:
                continue
            start, stop = found[0]
            before, after = _BEFORE_NUMBER.sub("", said[:start]).strip(" *"), said[stop:].strip(" ,;،.()–—-*")
            asked = re.fullmatch(r"([^?؟]{3,40}[?؟])\s+(\S.*)", before)       # "Questions? Call Ruth on 01632 960 555"
            title = self.sections[place].get("title") if place >= 0 else None
            title, before = (asked[1], asked[2]) if asked and not title else (title, before)
            if len(before) <= 34 and len(after) <= 44 and not re.search(r"[.!?؟。]\s|[.!?؟。]\Z", before):
                self.reach.append((before, f"{said[start:stop]}, {after}" if after else said[start:stop], said[start:stop]))
                self.met = {"type": "contact", **({"title": title} if title else {})}
                if place >= 0:
                    self.sections[place] = self.met
                else:
                    self.sections.append(self.met)
                    content["text"] = above[:-1] if isinstance(lede, list) and len(above) > 2 else "\n".join(above[:-1])
                return

    def reward(self):
        """The reward for something lost is the largest word of its notice. Returns the section, and takes a line of its own out of its place."""
        for part in (self.facts.top, *self.facts.parts):
            for place, (kind, value) in enumerate(part.blocks):
                for line in value if kind == "list" else [value] if kind in ("note", "text") else []:
                    said = line.said if kind == "list" else line
                    named, amounts = _REWARD.search(said), _sums_in(said)
                    if not named or len(amounts) != 1:
                        continue
                    name, rest = split_name(said)
                    if kind == "text" and part is not self.facts.top and len(part.blocks) == 1 and len(said) <= 160 and _REWARD.search(part.title):       # a part about nothing else
                        part.blocks.pop(place)
                        return {"type": "big", "value": amounts[0], "text": said}
                    if kind == "text" and len(part.blocks) > 1 and len(said) <= 80 and not re.search(r"[.!?]\s+\S", said):       # "Es gibt 50 Euro Finderlohn." and nothing else
                        part.blocks.pop(place)
                        only = set(re.findall(r"[^\W\d_]+", said.replace(amounts[0], " ").casefold())) - set(re.findall(r"[^\W\d_]+", named[0].casefold())) <= _SMALL_WORDS
                        return {"type": "big", "value": amounts[0], "text": capital(named[0], self.language) if only else said.rstrip(".")}
                    if kind == "text" or len(said) > 160:       # it stays in its sentence, and is shown by itself too
                        return {"type": "big", "value": amounts[0], "text": capital(named[0], self.language)}
                    if len(said) <= 60 and set(re.findall(r"[^\W\d_]+", said.replace(amounts[0], " ").casefold())) - set(re.findall(r"[^\W\d_]+", named[0].casefold())) <= _SMALL_WORDS:       # "Récompense de 150 euros" below "150 euros" says it twice
                        said, name, rest = capital(named[0], self.language), "", ""
                    if kind == "note" or len(value) == 1:
                        part.blocks.pop(place)
                    else:
                        value.remove(line)
                    return {"type": "big", "value": amounts[0], "text": " ".join([name, rest[len(amounts[0]):].strip(" .,;")]).strip() if name and rest.startswith(amounts[0]) else said}
        return None

    def finish(self, content):
        """Buttons for the ways to reach somebody, and the section that holds them."""
        card = KINDS[self.kind].layout == "card" and self.kind != "links"
        lost = self.kind == "notice" and match_brief(f"{self.facts.title} {content.get('text', '')}", "notice").variant == "lost"
        if self.kind == "notice" and not any(way for *_, way in self.reach):
            self.call(content)
        if self.kind in ("notice", "business", "product", "menu") and not any(way for *_, way in self.reach):
            called = self.called()
            if self.kind == "notice" and len(called) > 1 and any(_JUST_PHONE.fullmatch(name) for name, *_ in called):       # nobody knows whose the second number is, and its sentence says it
                called = called[:1] if lost else []
            self.reach += called
        ways = [(name, rest, way) for name, rest, way in self.reach if way]
        section = getattr(self, "met", None)
        if section is None and self.reach:
            section = {"type": "contact"}
            title = self.facts.settings.get("name", "")
            self.add(section, title)
            section = self.sections[-1]
        if section is None:
            return
        section = next((part for part in self.sections if part is section), None) or next(part for part in self.sections if part["type"] == "contact")
        if self.kind == "person" and self.reach and len(self.reach) < 6 and not section.get("text") and all(len(name) <= 24 and len(rest) <= 48 for name, rest, _ in self.reach):
            self.sections.remove(section)
            homes = [part for part in self.sections if part["type"] == "facts" and part.get("top") and len(part["items"]) + len(self.reach) < 9 and all(isinstance(item, list) and len(item[1]) <= 40 for item in part["items"])]
            self.sections = [part for part in self.sections if part not in homes]
            content["contact"] = [{"label": name, "value": rest, "link": _whatsapp(name, way, self.language)} if way else [name, rest] for name, rest, way in self.reach] + [item for part in homes for item in part["items"]]
            return
        if self.beside:
            section["text"] = "\n".join(filter(None, [self.beside, section.get("text", "")]))
        # A short number or address is a button and then needs no line of its own, but "only at night" has to stand beside its number.
        room = 24 if self.kind == "person" else 34
        said = lambda rest, way: rest.replace(way, "", 1).strip(" ,;،()–—-")
        short = [(name, rest, way) for name, rest, way in ways if (max(len(name), len(way)) if card else len(name) + len(way)) <= room and not _numbers(said(rest, way))][:2]
        who = self.facts.settings.get("name", "")
        if self.kind == "notice" and 0 < len(who) <= 34 and not MISSING.search(who) and len(short) == 1 and _JUST_PHONE.fullmatch(short[0][0]) and (lost or section.get("title") in (None, "", who)):       # "City Water" above the number, and not "City Water" and "Phone"
            self.reach = [(who, *row[1:]) if row == short[0] else row for row in self.reach]
            ways, short = [(who, *row[1:]) if row == short[0] else row for row in ways], [(who, *short[0][1:])]
            section.pop("title", None)
        below = {way: capital(said(rest, way), self.language) for name, rest, way in short if card and 0 < len(said(rest, way)) <= 44}       # a card shows it in the box of the number
        buttons = [{"label": f"{name}: {way}" if name else way, "link": _whatsapp(name, way, self.language), **({"note": below[way]} if way in below else {})} for name, rest, way in short]
        if any(_WHATSAPP.search(button["label"]) and "wa.me" not in button["link"] and _whatsapp("WhatsApp", button["link"], "") == button["link"] and re.search(r"\d{4}", plain_digits(button["link"])) for button in buttons):
            self.tips.append("the WhatsApp button only opens a chat when the number begins with its country code, such as +60 12-555 0134. Now it makes a call")
        remarks = [said(rest, way) and capital(f"{name}: {said(rest, way)}" if name and len(ways) > 1 and not holds_words(said(rest, way), name) else said(rest, way), self.language) for name, rest, way in short if way not in below]
        first = next((index for index, row in enumerate(self.reach) if row[2]), 0)       # what to do stands above the number, and not below it
        told = [row for index, row in enumerate(self.reach) if index < first and (not row[0] or card and len(row[1]) > 40)]
        remarks = [f"**{name}:** {rest}" if name else rest for name, rest, _ in told] + remarks
        rows = [[name, _numbers(rest) or rest] if way and _numbers(said(rest, way)) else {"label": name, "value": rest, "link": way} if way and way != rest else [name, rest] for name, rest, way in self.reach if (name, rest, way) not in short and (name, rest, way) not in told]
        if any(remarks):
            section["text"] = "\n".join(filter(None, [section.get("text", ""), *remarks]))
        section.pop("items", None)
        if buttons:
            section["button"] = buttons
        if rows:
            section["items"] = rows
        if buttons and (KINDS[self.kind].layout == "wide" or lost):
            content["buttons"] = buttons[:1]
        if buttons and lost:       # the number stands once, and large, right below the words about the cat
            section.pop("button")
            if buttons[1:]:
                section["button"] = buttons[1:]
            elif not rows and section.get("text"):
                section["type"] = "text"
                if section.get("title") == self.facts.settings.get("name"):
                    section.pop("title", None)
            elif not rows:
                self.sections.remove(section)


# "07700 900555, office@maplecourt.example"
_TWO_WAYS = re.compile(r"(\S(?:.*?\S)?)\s*(?:[,،;/|·]|\s(?:or|and|o|ou|oder|und|e|y|et|atau|dan|یا|و|أو|veya|of|en|или|и|lub)\s)\s*(\S+(?:[\d ()-]*\d)?)[.]?")
_BEFORE_NUMBER = re.compile(r"\s*[:,،(]?\s*(?:(?:on|at|under|unter|al|au|no\.?|di(?: talian| nomb?or)?|pada|op|på|na|по|با شماره)\s*)?\Z")
_JUST_PHONE = re.compile(r"|(?:tele)?phone|tel\.?|call|ring|mobile|cell|t[ée]l[ée]phone|tel[ée]fono?|telepon|hp|telefoon|cep|тел\w*|تلفن|هاتف|الهاتف|फ़?ोन|फोन|电话|電話|전화", re.IGNORECASE)
_SMALL_WORDS = {"of", "de", "di", "da", "do", "von", "van", "a", "an", "the", "is", "for", "en", "w", "sebanyak", "sebesar", "un", "una", "une", "la", "el", "le", "der", "die", "das", "به", "مبلغ", "قدرها", "bir", "es", "gibt", "there", "we", "offer", "offered", "wir", "bieten", "il", "y", "nous", "offrons", "on", "offre", "se", "ofrece", "ofrecemos", "damos", "oferecemos", "kami", "tawarkan", "diberi"}
# Where "@name" leads, when the line says which place it is.
_PLACES = ((r"insta\w*|اینستا\w*|انستغرام|انستقرام|इंस्टाग्राम", "https://www.instagram.com/"), (r"tik ?tok|تیک ?تاک|تيك ?توك", "https://www.tiktok.com/@"), (r"youtube|یوتیوب|يوتيوب", "https://www.youtube.com/@"),
           (r"telegram|تلگرام|تيليجرام|تليجرام|телеграм\w*", "https://t.me/"), (r"threads", "https://www.threads.net/@"), (r"facebook|فیسبوک|فيسبوك", "https://www.facebook.com/"), (r"x|twitter|x \(twitter\)|توییتر|تويتر", "https://x.com/"),
           (r"pinterest", "https://www.pinterest.com/"), (r"github", "https://github.com/"), (r"snapchat", "https://www.snapchat.com/add/"))


def _account(name, rest):
    """The address behind "Instagram: @tinapottery", and behind a short address such as t.me/tina."""
    if re.fullmatch(r"(?:https?://)?[\w-]+(?:\.[\w-]+)+/\S*", rest):
        return rest if rest.startswith("http") else f"https://{rest}"
    found = re.fullmatch(r"@([\w.-]{2,40})", rest.strip())
    return next((place + found[1] for words, place in _PLACES if re.fullmatch(words, name.strip(), re.IGNORECASE)), "") if found else ""


_BY = re.compile(r"(whats ?app|viber|telegram|signal|sms|call|phone|tel\.?|telefon|واتساپ|واتس ?اب|واتساب|تلفن)\b\s*:?\s+(?=[+(]?\d)", re.IGNORECASE)
_A_NUMBER = re.compile(r"(?<![\w.,/:+-])\+?\(?\d[\d ()/.-]{5,20}\d(?![\w/:]|[.,-]\d)")


def _plain_way(name, rest, way):
    """A line of a list of facts, in which a phone number can be called."""
    number = re.sub(r"[^0-9+]", "", plain_digits(way))
    return {"label": name, "value": rest, "link": f"tel:{number}"} if re.fullmatch(r"\+?\d{6,15}", number) and not re.search(r"[^\W\d_]|@", way) else [name, rest]


def _dialled(name, rest):
    """Say whether what stands behind a task is one phone number and nothing else."""
    plain = plain_digits(rest).strip()
    return bool(re.fullmatch(r"[+(]?\d[\d ()/.-]{5,20}\d", plain)) and not plain.endswith("000") and not NO_CALL.search(name) and way_to_reach("Phone", rest) == rest.strip()


_CONTACT = re.compile(r"\W*(?:(?:your )?contacts?(?: person)?|cont[ao]c?to|contatto|kontakt(?:person)?|ansprechpartner(?:in)?|contactpersoon|personne à contacter|iletişim|hubungi|kontak|liên hệ|контакт\w*|تماس|للتواصل|رابطہ|संपर्क|联系人?|連絡先|연락처|איש קשר)\W*", re.IGNORECASE)
_WHO_CALLED = re.compile(r"([^\W\d][^\d\n,،:(]{1,40}?)\s*(?:[,،:–—-]\s*|\s)([+(]?\d[\d ()/.-]{5,20}\d)")


def _told(items):
    """Say whether numbered lines are steps, such as "1. Call us on 0800 123 4567", and no list of ways to reach somebody."""
    names = [split_name(item.said) for item in items]       # "1. WhatsApp: 013-555 0142" is a way
    return len(items) > 1 and items[0].mark == "1" and not any(way_to_reach(name, rest) and 0 < len(name) < 25 for name, rest in names)


def _way_named(said, language="en"):
    """The name and the rest of a line, also of "Call 912 555 012", "Order: WhatsApp 0300 555 0123" and "Contact: Rodrigo, 43 99555-0127"."""
    name, rest = split_name(said)
    who = _WHO_CALLED.match(plain_digits(rest)) if name and _CONTACT.fullmatch(name) else None
    if who and way_to_reach("Phone", who[2]):
        return f'{reach_word("Phone", language)} ({rest[:who.end(1)]})', rest[who.start(2):]
    if not name:
        called = re.fullmatch(r"([^\d\n]{2,30}?)\s+([+(]?\d[\d ()/.-]{5,20}\d)[.!]?", plain_digits(rest))
        if called and way_to_reach(called[1], called[2]):
            return rest[:called.end(1)].rstrip(" :,،"), rest[called.start(2):called.end(2)]
    by = _BY.match(rest) if name else None
    return (f"{name} ({by[1]})", rest[by.end():]) if by and by[1].casefold() not in name.casefold() else (name.rstrip(" ,،"), rest[by.end():] if by else rest)


def _numbers(text):
    """A text with every phone number in it as a link, or "" when it holds none."""
    plain, parts, end = plain_digits(text), [], 0
    for found in _A_NUMBER.finditer(plain):
        if way_to_reach("Phone", found[0]) and not is_time(found[0]):
            parts += [text[end:found.start()], f"[{text[found.start():found.end()]}](tel:{re.sub(r'[^0-9+]', '', found[0])})"]
            end = found.end()
    return "".join([*parts, text[end:]]) if parts else ""


_WHATSAPP = re.compile(r"whats ?app|\bwa\b|واتس|واتساپ|व्हाट्स", re.IGNORECASE)
# Mobile numbers that can only be from one country, given the language of the page.
_MOBILE = {"fa": (r"0(9\d{9})", "98"), "ms": (r"0(1\d{8,9})", "60"), "id": (r"0(8\d{8,11})", "62"), "tr": (r"0(5\d{9})", "90"), "hi": (r"0?([6-9]\d{9})", "91"), "de": (r"0(1[567]\d{8,9})", "49"), "it": (r"(3\d{9})", "39")}


def _bare(text):
    """What is left around a link, without the marks that joined them. A bracket goes only when its other half is gone."""
    text = re.sub(r"\(\s*\)", "", text).strip(" *:–—-,")
    whole = re.search(r"(?:\A|(?<=:\s))\(([^()]*)\)\Z", text)
    text = text[:whole.start()] + whole[1] if whole else text
    return text.strip(" ()") if text.count("(") != text.count(")") else text


def _whatsapp(name, way, language):
    """The address that opens a chat, when the number says its country or can only be from one."""
    digits, at_home = re.sub(r"\D", "", plain_digits(way)), _MOBILE.get(primary(language))
    if not _WHATSAPP.search(name):
        return way
    if plain_digits(way).strip().startswith("+"):
        return f"https://wa.me/{digits}"
    found = at_home and re.fullmatch(at_home[0], digits)
    return f"https://wa.me/{at_home[1]}{found[1]}" if found else way


def _one_note(blocks):
    """Warnings that follow each other stand in one box, for each box of its own looks like the only one."""
    joined = []
    for kind, value in blocks:
        if kind == "note" and joined and joined[-1][0] == "note":
            joined[-1] = ("note", "\n".join(line if line.startswith("- ") else f"- {line}" for line in (*joined[-1][1].split("\n"), " ".join(value.split("\n")))))
        else:
            joined.append((kind, " ".join(value.split("\n")) if kind == "note" else value))
    return joined


_SAID = re.compile(r"([^:\"“„«\n]{2,40}?)\s*(?:said|says|wrote|told me)?\s*[:：]\s*[\"“„«]([^\"“”„«»\n]{15,300})[\"”“»][.!]?\s*", re.IGNORECASE)


def _spoken(blocks, language):
    """Turn lines such as 'His daughter said: "He was never so calm."' into quotations."""
    for kind, value in blocks:
        lines = [value] if kind == "text" else [item.said for item in value if not item.under and item.ticked is None] if kind == "list" and value[0].mark != "1" else []
        found = [_SAID.fullmatch(line.strip()) for line in lines]
        if found and all(found) and (kind == "text" or len(found) == len(value)):
            yield from (("quote", f'"{said[2]}" - {capital(said[1], language)}') for said in found)
        else:
            yield kind, value


def _by_day(parts):
    """Join headings such as "Day 1: Arrival" and "Friday" to one timetable."""
    joined = []
    for part in parts:
        plain = is_time(split_name(part.title)[0] or part.title) and all(kind in ("text", "list") for kind, _ in part.blocks)
        if not plain:
            joined.append(part)
            continue
        name, rest = split_name(part.title)
        item = Item("day", part.title)
        entry = {"when": name or part.title, "title": rest if name else "", "text": "\n\n".join(value for kind, value in part.blocks if kind == "text"),
                 "points": [(f"**{pair[0]}** {pair[1]}" if pair[0] and pair[1] else line.said) for kind, value in part.blocks if kind == "list" for line in value for pair in (split_name(line.said),)]}
        item.entry = {key: value for key, value in entry.items() if value}
        if joined and getattr(joined[-1], "days", None):
            joined[-1].days.append((part, item.entry))
        else:
            days = Part("", [])
            days.days = [(part, item.entry)]
            joined.append(days)
    return [part for one in joined for part in ([one] if not getattr(one, "days", None) or len(one.days) > 1 else [one.days[0][0]])]


# These drawings suit every page of their kind. Any other page without a drawing of its subject gets a pattern.
_FITTING = ("invitation", "trip", "recipe", "menu", "quiz", "memorial")


_COSTS = re.compile(r"\b(?:budget|costs?|expenses?|spending|coûts?|dépenses|frais|gastos|costes?|costos|presupuesto|kosten|ausgaben|spese|costi|custos|despesas|orçamento|kosten|uitgaven|masraf\w*|gider\w*|bütçe\w*|kos|belanja|perbelanjaan|bajet|biaya|anggaran|pengeluaran|расход\w*|бюджет|стоимость|chi phí|koszty|wydatki|budżet)\b"
                    r"|هزینه|بودجه|مخارج|تكاليف|التكلفة|مصاريف|ميزانية|खर्च|बजट|लागत|费用|預算|预算|予算|費用|비용|예산|اخراجات|بجٹ", re.IGNORECASE)
# Prices for one person each: nobody pays one of every kind.
_EACH = re.compile(r"\b(?:adults?|child(?:ren)?|kids?|bab(?:y|ies)|seniors?|students?|members?|famil(?:y|ies)|person|dewasa|kanak\w*|anak\w*|pelajar|adultos?|niñ[oa]s?|crianças?|adultes?|enfants?|erwachsene?|kinder|adulti|bambini|volwassenen|kinderen|yetişkin|çocuk|öğrenci|взрослы\w*|дет\w*)\b"
                   r"|بزرگسال|کودک|دانش ?آموز|بالغ|الأطفال|طفل|वयस्क|बच्च", re.IGNORECASE)


def _no_photo_line(facts, kind, language):
    """"- Photo: [photo of Filou]" asks for the picture of the page. It is a frame at the top, not a fact in a list."""
    if kind not in ("notice", "person", "product", "memorial"):
        return
    called = {"photo", "foto", "picture", label("photo", language).strip("[]").casefold()}
    for part in (facts.top, *facts.parts):
        for place, (block, value) in enumerate(part.blocks):
            if block == "list":
                kept = [item for item in value if not (split_name(item.said)[0].casefold() in called and MISSING.fullmatch(split_name(item.said)[1].strip()))]
                if len(kept) < len(value):
                    part.blocks[place] = (block, kept)
                    if kind == "notice" or not facts.settings.get("picture"):
                        facts.settings["picture"] = label("photo", language)
        part.blocks = [(block, value) for block, value in part.blocks if value]
    facts.parts = [part for part in facts.parts if part.blocks or not part.title]


def content_of(facts, kind, language):
    """Return the content of a starter page and what the author has to correct."""
    if kind == "quiz":
        read = read_facts(quiz_notes(facts.body))
        facts.top, facts.parts = read.top, read.parts
    if kind not in ("quiz", "invoice", "compare"):
        for part in facts.parts:
            part.blocks = list(_spoken(part.blocks, language))
    _no_photo_line(facts, kind, language)
    maker, settings = _Maker(facts, kind, language), facts.settings
    if kind == "invoice":
        for part in (facts.top, *facts.parts):
            for item in [item for name, value in part.blocks if name == "list" for item in value if item.more]:
                told = next((place for place, line in enumerate(item.more) if re.search(r"[^\W\d_]{2}[.!]\Z", line) and len(line.split()) > 2), None)
                if told is not None:       # "- To: Mrs Rossi" and right below it "Work starts on 20 January."
                    part.blocks.append(("text", "\n".join(item.more[told:])))
                    del item.more[told:]
    if kind == "invoice" and primary(language) != "en":
        for item in (item for part in (facts.top, *facts.parts) for name, value in part.blocks if name == "list" for item in value):
            name, rest = split_name(item.text)
            if bill_word(name, language) != name:
                item.text = f"{bill_word(name, language)}: {rest}"
    bill = read_bill(facts, language) if kind == "invoice" else None
    bills = [bill] if bill else read_options(facts, language) if kind == "invoice" else []
    for one in bills:
        maker.remarks += one.fixes
        maker.tips += one.tips
    if kind == "invoice" and not bills:
        maker.tips.append('the page adds up no total, because no line of work has a price. Write each such as "- Doors: 3 x $200"')
    settings.pop("tax", None) if bills else None
    for part in (facts.top, *facts.parts):
        for item, like in ((item, like) for name, value in part.blocks if name == "list" for like in (BillReader([split_name(item.text)[1] for item in value], language).like,) for item in value):
            name, rest = split_name(item.text)
            if kind == "compare" and name and (RIGHT.search(name) or re.match(r"\*\s*[:：]", rest)):       # "**Plan B** *: $15 a month"
                name = f"{RIGHT.sub('', name).strip('* ')} ({label('pick', language)})"
                item.text = f"**{name}** " + re.sub(r"\A\*\s*[:：]\s*", "", rest)
            if reach_word(name, language) != name:       # "Phone" on a Persian page
                name = reach_word(name, language)
                item.text = f"{name}: {rest}"
            worked, wrong = multiplied(rest, language, like) if name else (rest, False)
            worked = result_first(worked) if name and worked == rest else worked
            if worked != rest:
                item.text = f"**{name}** {worked}"
            if wrong:
                maker.remarks.append(f'"{name}: {rest}" is not worked out right, so the page says {worked.split(" (")[0]}. Correct the line if that is wrong')
    # A gap at the top asks for something, so it stands there only where the page needs it. On a page of links nobody misses a date.
    for field, needed in (("name", _NEEDS_NAME), ("date", _NEEDS_DATE)):
        if MISSING.fullmatch(settings.get(field, "").strip()) and kind not in needed:
            del settings[field]
    content = {"page": kind, "language": language}
    name = settings.get("name", "")
    role, day_said, opening = "", "", settings.pop("above", "")
    if opening and kind not in ("memorial", "invitation"):       # there it is a sentence like any other
        facts.top.blocks.insert(0, ("text", opening))
        opening = ""
    if kind in ("notice", "invitation"):       # "Lost: Tom: Saturday 8 May, about 9 pm" is a headline and a line above it
        parted = re.match(r"(\S.{5,}?)\s?(?:[:,،]|\s[–—-])\s+(\S.*)\Z", facts.title)
        while parted and not is_day(parted[2]) and re.search(r"[:,،]\s|\s[–—-]\s", parted[2]):
            parted = re.match(rf"(.{{{len(parted[1]) + 2},}}?)\s?(?:[:,،]|\s[–—-])\s+(\S.*)\Z", facts.title)
        if parted and is_day(parted[2]) and (kind == "invitation" or match_brief(parted[1], kind).variant == "lost"):
            facts.title, day_said = parted[1], parted[2]
    if kind == "person" and name and not holds_words(facts.title, name):       # the name is the title of a CV, and the point of it stands below
        facts.title, role = name, facts.title
        del settings["name"]
    elif kind == "person" and name and re.match(rf"{re.escape(name)}\s?(?:[,،:]|[–—-](?=\s))\s*\S", facts.title, re.IGNORECASE):       # "Ada Cole, cook"
        facts.title, role = facts.title[:len(name)], capital(facts.title[len(name):].strip(" ,،:–—-"), language)
    if not facts.title:
        raise ValueError('The notes need a title in their first line, such as "# Sales up 8%, and Saturday did it".')
    above = " ".join([facts.title, *(value for name, value in facts.top.blocks if name == "text")])
    lost = kind == "notice" and match_brief(above, kind).variant == "lost" and one_animal(facts.title, f'{settings.get("name", "")} {above}', True)
    reward = maker.reward() if lost else None
    facts.parts = [part for part in facts.parts if part.blocks or not reward]
    if reward:
        maker.add(reward)
    maker.top(content)
    for part in _by_day(facts.parts):
        if getattr(part, "days", None):
            maker.add({"type": "timeline", "items": [entry for _, entry in part.days]})
        else:
            maker.part(part)
    maker.finish(content)
    for section in maker.sections:
        section.pop("top", None)
    if kind == "quiz" and not any(section["type"] == "quiz" for section in maker.sections):
        maker.remarks.append('the page has no question to answer. Write each question as "1. Question?" and its options below it as "   - Option", with * behind the right one')
    words = " ".join(filter(None, (settings.get("name", ""), facts.title, str(content.get("text", "")))))[:700]
    match = match_brief(words, kind)
    color, picture = _first_look(match, KINDS[kind], words)
    if not match.grave and match.variant != "lost" and kind != "memorial":       # "picture: bonfire" wants the colours of a fire, unless the notes name others
        color = drawing_color(settings.get("picture", "")) or color
    if kind not in _FITTING and not match.picture and picture not in (None, "none"):
        picture = "pattern"
    content["look"] = {"color": settings.get("color") or color, "type": settings.get("type") or _VARIANT_VOICES.get(_example_name(match), KINDS[kind].voice), "mode": settings.get("mode") or "light"}
    site = {key: settings[key] for key in ("name", "date") if settings.get(key)}
    if site:
        content["site"] = site
    content["title"] = facts.title
    if kind in ("invitation", "notice", "memorial") and site.get("date") and not MISSING.search(site["date"]):
        first = " ".join([facts.title, *(str(section.get("items", "")) for section in maker.sections[:1] if section["type"] == "facts"), str(content.get("text", "")) if kind == "notice" else ""])
        where = site.get("name", "") if kind == "invitation" and re.search(r",.*\d|\d.*,", site.get("name", "")) else ""       # a name with its street
        above = [said for said in (site["date"], where) if said and not holds_words(first, said)]
        if above and kind == "invitation" and _names_all(f'{first} {" ".join(_all_texts(content.get("text", "")))}', site["date"]):       # the sentence below says the day and the hour, and there they are bold
            above.remove(site.pop("date"))
        served = next((section for section in maker.sections if section["type"] in ("facts", "timeline")), None) if kind == "memorial" else None
        if above and served:
            told, day = str(served["items"]), site["date"]
            hour = re.search(r"[,،]?\s*(?:(?:at|um|à|a las|alle|às|om|saat|pukul|jam|ساعت|الساعة)\s+)?\d{1,2}\s?[:.h]\s?[0-5]\d(?:\s?[ap]\.?m\.?)?\s*(?:uhr)?\Z", plain_digits(day), re.IGNORECASE)
            day = day[:hour.start()] if hour and re.sub(r"\D", "", hour[0]) in re.sub(r"(?<=\d)\D(?=\d)", "", plain_digits(told)) else day
            if day.strip() and not holds_words(told, day):
                served["text"] = "\n".join(filter(None, [capital(day.strip(), language), served.get("text", "")]))
                site["date"] = day.strip()       # the last line of the page need not say it again
        elif above:
            content["eyebrow"] = capital("\n".join(above), language)
            said = content.get("text")
            if kind == "invitation" and isinstance(said, str) and site.get("date") in above:       # "Saturday 18 September, behind the fire station." below "Saturday 18 September, 15:00"
                ends = [stop.end() for stop in re.finditer(r"[,،.]\s+(?=\S)|\s+(?=(?:at|in|behind|near|im|in|bei|hinter|en|au|chez|em|no|na|di|w|we|przy|в|на|در|في)\s)", said[:90]) if re.search(r"\d", said[:stop.start()]) and _names_all(site["date"], said[:stop.start()])]
                content["text"] = capital(said[ends[-1]:], language) if ends else said
    if day_said and not content.get("eyebrow") and not all(number in re.findall(r"\d+", plain_digits(f'{site.get("date", "")} {content.get("text", "")}')) for number in re.findall(r"\d+", plain_digits(day_said))):
        content["eyebrow"] = capital(day_said, language)
    if kind == "notice" and not lost and settings.get("name") and len(settings["name"]) <= 60 and not MISSING.search(settings["name"]) and not holds_words(f"{facts.title} {content.get('text', '')}", settings["name"]):
        content["eyebrow"] = "\n".join(filter(None, [settings["name"], content.get("eyebrow")]))
    if opening:       # "With great sadness we announce the death of", above the name
        content["eyebrow"] = "\n".join(filter(None, [opening, content.get("eyebrow")]))
    asked = settings.get("picture")
    if asked == "lantern":       # its old name, which says nothing about Ramadan
        asked = "ramadan" if match.picture == "ramadan" else None
    if asked in ART and KINDS[kind].layout in ("paper", "board", "profile"):       # a report or an invoice begins with its words and figures, and a CV has a photo or none
        asked = "none"
    if asked in ART and match.grave and asked not in CALM_PICTURES:       # no smiling people on the page of a funeral
        asked = None
    if kind == "notice":       # when it is cut off, nobody wants to see the journey of water or a wind turbine
        asked = _CUT_OFF.get(asked or match.picture, asked)
    if kind == "memorial" and (asked in ART and asked != "candle" or not asked):       # a drawing of school books hurts whoever has lost their teacher
        asked = "none"
    if lost and (asked in ART or not asked):       # nobody finds a tortoise by a pattern
        asked = label("photo", language)
        settings.setdefault("caption", asked)
    if kind == "notice" and {asked, match.picture} & {"cat", "dog", "paws"} and asked not in ("none", "no") and (not asked or asked in ART) and one_animal(facts.title, words, match.variant == "lost"):       # a drawn cat would show another cat
        asked = label("photo", language)
        settings.setdefault("caption", asked)
    if asked or picture is not None:
        content["picture"] = asked or picture
    if settings.get("caption"):
        content["caption"] = settings["caption"]
    if role and len(role) <= 90:
        content["role"] = role
    elif role:
        content["text"] = [role, *([content["text"]] if isinstance(content.get("text"), str) else content.get("text", []))]
    elif kind == "person" and isinstance(content.get("text"), (str, list)):       # the first short line under a name is the role
        texts = content["text"] if isinstance(content["text"], list) else content["text"].split("\n", 1)
        if len(texts[0]) <= 70 and not texts[0].endswith("."):
            content["role"] = texts[0]
            content["text"] = texts[1:]
            if not content["text"]:
                del content["text"]
    if kind == "invoice":
        for section in maker.sections:
            for item in section["items"] if section["type"] == "facts" else ():
                if isinstance(item, list) and re.search(r"\d", item[1]) and len(re.findall(r",\s", item[1])) > 1 and len(item[1]) < 130 and not re.search(r"[.!?]\s", item[1]):
                    item[1] = re.sub(r",\s+", "\n", item[1])
    if kind == "memorial" and name:       # "On behalf of Truus, Marieke and Jeroen" is the last line of the card
        those = set(re.findall(r"\w+", name.casefold()))
        signed = next((section for section in maker.sections if section["type"] in ("text", "facts", "timeline") and isinstance(section.get("text"), str) and len(section["text"]) < 90 and those <= set(re.findall(r"\w+", section["text"].casefold()))), None)
        if signed:
            content.setdefault("site", {})["footer"] = signed.pop("text")
            maker.sections = [section for section in maker.sections if len(set(section) - {"type", "title"})]
    if kind in ("notice", "invitation"):
        _show_when(content, maker.sections if kind == "notice" else [])
    if settings.get("strips") and KINDS[kind].layout == "card":
        number = next((str(way) for *_, way in maker.reach if len(re.findall(r"\d", plain_digits(str(way)))) > 6), "")
        content["strips"] = settings["strips"] if re.search(r"\d{2}|@", plain_digits(settings["strips"])) else number or settings["strips"]
    content["sections"] = maker.sections
    for section in [section for section in content["sections"] if section["type"] == "facts"]:       # "Bank details: [to be written in by hand]"
        for item in [item for item in section["items"] if isinstance(item, list) and MISSING.fullmatch(item[1].strip()) and _BY_HAND.search(item[1])]:
            item[1] = "_" * 12
            if kind == "invoice" and _BANK.search(item[0]):       # an account number needs the width of the page
                section["items"].remove(item)
                content["sections"].append({"type": "text", "title": item[0], "text": "\n".join(["_" * 12] * 3)})
                if not section["items"]:
                    content["sections"].remove(section)
    if any(ord(char) > 0x7F and char.isdecimal() for char in facts.title + facts.body):       # 320 beside ۷۰۰ looks like a slip
        content = _own_digits(content, language)
    order = ("page", "language", "look", "site", "eyebrow", "title", "role", "text", "contact", "buttons", "picture", "caption", "sections", "strips")
    content = {key: _legible(content[key], language) if key != "look" else content[key] for key in order if key in content}
    if kind != "invoice":
        content.update({key: _to_call(content[key], KINDS[kind].layout == "card") for key in ("text", "sections") if key in content})
    return content, maker


NBSP = "\u00a0"


def _all_texts(value):
    return value if isinstance(value, list) else [value]


def _names_all(text, day):
    """Say whether a text names a day with its hour, in any order: every word and number of it."""
    words = lambda said: set(re.findall(r"[^\W_]+", plain_digits(said).casefold())) - AROUND
    return bool(words(day)) and words(day) <= words(text)


def _show_when(content, sections):
    """On a notice the days and hours stand out, wherever its sentences name them."""
    def strong(words):
        plain = plain_digits(words)
        found = [match for match in WHEN_IN_TEXT.finditer(plain) if not _is_amount(plain, match)] if isinstance(words, str) and not re.search(r"[*`\[~]|https?:|@", words) and len(plain) == len(words) else []
        if not 0 < len(found) < 6 or sum(len(match[0]) for match in found) > 0.7 * len(words):
            return words
        for match in reversed(found):
            end = match.end() - (match[0].endswith(".") and "." not in match[0][:-1])       # the full stop behind "7pm." ends the sentence
            when = words[match.start():end]
            words = f"{words[:match.start()]}**{when.replace(' ', NBSP) if len(when) < 26 else when}**{words[end:]}"       # a day on one line
        return words
    if content.get("text"):
        content["text"] = strong(content["text"]) if isinstance(content["text"], str) else [strong(words) for words in content["text"]]
    for section in sections:
        if section["type"] not in ("text", "steps", "points", "note", "contact"):
            continue
        for key in ("text", "points"):
            if key in section:
                section[key] = [strong(item) if isinstance(item, str) else item for item in section[key]] if isinstance(section[key], list) else strong(section[key])
        if isinstance(section.get("items"), list) and section["type"] != "contact":
            section["items"] = [strong(item) if isinstance(item, str) else {**item, "text": strong(item["text"])} if isinstance(item, dict) and isinstance(item.get("text"), str) else item for item in section["items"]]


_CUT_OFF = {"water": "tap", "energy": "plug"}
# Money by its name behind the number. Only for writing it: "won" and "rand" mean other things too.
_COIN = re.compile(r"\s?(?:shillings?|pesos?|francs?|dongs?|đồng|won|birr|cedis?|dirhams?|dinars?|riyals?|rials?|tenge|kwacha|rands?|pounds?|crowns?|schillings?)\b", re.IGNORECASE)
_LONG = re.compile(r"(?<![\d.,٬٫/:-])\d{5,12}(?![\d/:-]|[.,٬٫]\d{3})")


def _is_amount(plain, match):
    """Say whether the number that a pattern found is an amount of money, from what stands around it."""
    before = re.search(r"(?:(?<![^\W_])(?:[^\W\d_]{1,4}\.?|[^\W\d_]{0,3}[^\w\s.,:;()])\s?)?\Z", plain[:match.start()])[0]       # a currency, and not the end of "Mohammad, "
    after = re.match(r"\s?[^\W\d_]{0,8}[^\w\s]?", plain[match.end():])[0]
    return bool(is_money(before + match[0]) or is_money(match[0] + after) or _COIN.match(plain, match.end()))


def _amounts(text):
    """Count the amounts of money in a text."""
    plain = plain_digits(text)
    return Counter(read_number(match[0]) for match in re.finditer(r"\d(?:[\d.,٬٫ \u00a0\u202f'’]*\d)?", plain) if _is_amount(plain, match))


def _with_thousands(text, language):
    """Write 22000000 تومان as 22,000,000 تومان, because nobody can count the zeros. Only amounts of money: a phone number stays as it is."""
    plain, written, end = plain_digits(text), [], 0
    for match in _LONG.finditer(plain):
        if match[0][0] != "0" and _is_amount(plain, match):
            own = uses_native_digits(text[match.start():match.end()], language)
            written += [text[end:match.start()], show_number(int(match[0]), language, own, 0, None, True if "₹" in plain[max(0, match.start() - 2):match.end() + 2] else None)]
            end = match.end()
    return "".join([*written, text[end:]])


_NEEDS_NAME = ("invoice", "person", "project", "report", "notice", "invitation", "business", "product", "menu")
_NEEDS_DATE = ("invoice", "project", "report", "notice")
_RESERVE = re.compile(r"spare|reserve|buffer|cushion|puffer|marge|zapas|запас|over\b|free|frei|lebihan|بچت|बचत", re.IGNORECASE)
# What there is to spend, beside what things cost.
_BUDGET = re.compile(r"\W*(?:(?:our|my|the|total|max(?:imum)?) )?(?:budget|bajet|anggaran|presupuesto|orçamento|bütçe|bütçemiz|ميزانية|الميزانية|بودجه|बजट|бюджет|预算|予算|예산|بجٹ|budżet|begroting|ngân sách)\W*", re.IGNORECASE)


def _own_digits(node, language):
    """Write every number of a page in one kind of digits, when the notes mix two. Addresses and words such as "A4" stay as they are."""
    if isinstance(node, dict):
        return {key: value if key in ("link", "language", "page", "picture", "look") else _own_digits(value, language) for key, value in node.items()}
    if isinstance(node, list):
        return [_own_digits(value, language) for value in node]
    return "".join(word if re.search(r"[A-Za-z@]", word) else to_native(word, language) for word in re.split(r"(\s+)", node)) if isinstance(node, str) else node


def _legible(node, language):
    """The same for every text on the page, but not for a link."""
    if isinstance(node, dict):
        return {key: value if key in ("link", "language", "page", "picture") else _legible(value, language) for key, value in node.items()}
    if isinstance(node, list):
        return [_legible(value, language) for value in node]
    return _with_links(as_read_there(_with_thousands(node, language), language)) if isinstance(node, str) else node


def _sums_in(text):
    """The amounts of money in a sentence, as written: ["£50"] in "A reward of £50 is offered"."""
    amounts = []
    for number in re.finditer(r"(?<![\d.,٬٫])\d", plain_digits(text)):
        sign = re.search(r"(?=\S)(?:(?<![^\W\d_])[^\W\d_]{1,3})?[^\w\s:,.;()\"'*-]{0,2}\s?\Z", text[:number.start()])
        for start in filter(None, (number.start() + 1, sign and sign.start() + 1)):       # "200 €" in "de 200 €", and "Rp 500.000"
            found = split_amount(text[start - 1:])
            if found and is_money(found[0]):
                amounts.append(found[0])
                break
        else:
            named = re.match(rf"\d[\d.,٬٫]*{_COIN.pattern}", text[number.start():], _COIN.flags)       # "50.000 pesos"
            amounts += [named[0]] if named else []
    return amounts


def _phones(plain, notice=False):
    """The phone numbers among the words of a text in plain digits: those that begin as a number does that anybody can call.

    A notice names no large sums, so "612 345 678" is one there too.
    """
    for found in _A_NUMBER.finditer(plain):
        start = found.start() + (found[0][0] == "(" and ")" not in found[0])       # "Sharon (0705550199)"
        if (re.match(r"\+|\(?0", found[0]) or notice and not found[0].endswith("000") and re.fullmatch(r"\(?\d{2,4}\)?(?:[ .-]\d{2,4}){2,4}", found[0])) and 9 <= sum(map(str.isdigit, found[0])) <= 13 and not NO_CALL.search(re.search(r"(?:\S+\s+){0,2}\S*\Z", plain[:found.start()])[0]) and way_to_reach("Phone", found[0]) and not is_time(found[0]):
            yield start, found.end()


def _to_call(node, notice=False, alone=False):
    """Make the phone numbers in the sentences of a page links, so that a phone can call them. One that stands alone is a link already, but not among steps."""
    if isinstance(node, dict):
        alone = (alone or node.get("type") in ("steps", "points", "checklist", "timeline")) and not NO_CALL.search(str(node.get("title", "")))
        return node if "link" in node else {key: value if key in ("language", "page", "picture", "look", "site", "buttons", "button", "eyebrow", "caption") else _to_call(value, notice, alone) for key, value in node.items()}
    if isinstance(node, list):
        return [_to_call(value, notice, alone) for value in node]
    if not isinstance(node, str) or "](" in node:
        return node
    plain, parts, end = plain_digits(node), [], 0
    mails = [found.span() for found in re.finditer(r"[^\s@()<>,;:]+@[\w-]+(?:\.[\w-]+)+", plain)] if notice else []
    for start, stop in sorted([*_phones(plain, notice), *mails]):
        if (start, stop) in mails and (alone or stop - start + 3 < len(plain.strip())):
            parts += [node[end:start], f"[{node[start:stop]}](mailto:{plain[start:stop]})"]
            end = stop
        elif (start, stop) not in mails and alone or (start, stop) not in mails and stop - start + 3 < len(plain.strip()):
            parts += [node[end:start], f"[{node[start:stop]}](tel:{re.sub(r'[^0-9+]', '', plain[start:stop])})"]
            end = stop
    return "".join([*parts, node[end:]])


def _with_links(text):
    """Web addresses among other words, to tap. One that stands alone is a link already."""
    return re.sub(r"(?<![\w@\[/])(?<!\]\()(?:https?://|www\.)[^\s<>()\[\]]*[^\s<>()\[\].,;:!?]", lambda found: found[0] if found[0] == text.strip() else f"[{found[0]}]({found[0]})", text)


_AFTERWARDS = re.compile(r"(?:after(?:wards)?|then|before|later|nach(?:her)?|danach|dann|vor|después|luego|antes|après|ensuite|puis|avant|dopo|poi|prima|depois|setelah|selepas|kemudian|sebelum|lalu|sonra|ardından|önce|po|potem|przed|daarna|na|voor|после|затем|до|efter|sedan|før|sau khi|बाद)\b|بعد|سپس|قبل|پس از|ثم|之后|然后|その後|다음", re.IGNORECASE)
_PRICED = re.compile(r"\b(?:prices?|price list|rates|fees|tariffs?|preise?|preisliste|precios?|tarifas?|prix|tarifs?|prezzi|listino|preços?|harga|tarif|fiyat\w*|prijzen|tarieven|cen[ay]|cennik|цен[аы]|тариф\w*|giá|priser)\b|قیمت|نرخ|أسعار|الأسعار|दाम|कीमत|价格|價格|料金|価格|가격", re.IGNORECASE)
# What a list of hours may call the day they belong to, and what makes the words behind it a day.
_DAY_OF = re.compile(r"(?:day|date|when|día|dia|fecha|cu[áa]ndo|data|quando|tag|datum|wann|jour|date|quand|giorno|dag|wanneer|tarih|gün|ne zaman|tarikh|tanggal|hari|bila|kapan|dzień|kiedy|дата|день|когда|روز|تاریخ|زمان|کی|التاريخ|اليوم|متى|日期|时间|日付|日時|तारीख|दिनांक|दिन|कब|날짜)", re.IGNORECASE)
_A_DAY = re.compile(r"(?<!\d)(?:[0-2]?\d|3[01])(?![\d:])")
_REFEREES = re.compile(r"refer|réf|rekomend|рекоменд|rujukan|tham khảo|معرّ?ف|مراجع|संदर्भ|推荐|推薦", re.IGNORECASE)
_FROM_HOUR = re.compile(r"\s*(?:from|open|das|de|von|dari|van|dalle|du|od|ab|с|от|من|از)\s+", re.IGNORECASE)
_REWARD = re.compile(r"\b(?:rewards?|finderlohn|belohnung|recompensa|récompense|ricompensa|ganjaran|sagu ?hati|hadiah|imbalan|ödül|вознаграждение|nagroda|beloning|vindersloon|hittelön|findeløn|finnerlønn|thưởng|hậu tạ)\b|مژدگانی|مكافأة|مکافأة|इनाम|انعام|酬谢|酬金|谢金|謝礼|사례", re.IGNORECASE)
_BY_HAND = re.compile(r"\b(?:by hand|hand ?written|written? in|fill(?:ed)? in|von hand|handschriftlich|a mano|à la main|à mão|a mão|met de hand|elle|dengan tangan|tulis tangan|ręcznie|för hand|от руки)\b|با دست|دستی|بخط اليد|हाथ से|手写|手書き|손으로", re.IGNORECASE)
_BANK = re.compile(r"bank|konto|cuenta|compte|conta|conto|iban|rekening|akaun|hesap|حساب|بانک|بنك|खाता|银行|口座|계좌|счёт|счет", re.IGNORECASE)


# The command ------------------------------------------------------------------------------------------------

_KIND_NAMES = {
    "cv": "person", "resume": "person", "profile": "person", "shop": "business", "service": "business", "event": "invitation", "party": "invitation", "wedding": "invitation", "comparison": "compare", "dashboard": "numbers",
    "figures": "numbers", "sales": "numbers", "quote": "invoice", "receipt": "invoice", "bill": "invoice", "itinerary": "trip", "travel": "trip", "funeral": "memorial", "announcement": "notice", "explanation": "explainer",
    "lesson": "explainer", "minutes": "plan", "meeting": "plan", "tasks": "plan", "price-list": "menu", "prices": "menu", "link": "links", "homework": "project",
}


def _kind(name, facts):
    if name:
        name = name.strip().lower()
        name = _KIND_NAMES.get(name, name)
        if name not in KINDS:
            raise ValueError(f'There is no kind of page called "{name}". Choose one of {", ".join(KINDS)}.')
        return name
    return match_brief(f'{facts.title} {" ".join(str(value) for kind, value in facts.top.blocks if kind == "text")}').kind


_NAMED_ENGLISH = re.compile(r"english|انگلیسی|إنجليزي|انجليزي|inggeris|inggris|ingl[eéê]s|anglais|englisch|ingilizce|अंग्रेज|англий|英", re.IGNORECASE)
_STRONG_ENGLISH = frozenset("the and with your this are you from have will each every".split())


def _language(facts):
    """The language the notes are written in. A name that nobody knows in "language:" does not stop the page."""
    try:
        return language_code(facts.settings["language"])
    except (KeyError, ValueError):
        return guess_language(re.sub(r"\]\([^()]*\)|https?://\S+", " ", f"# {facts.title}\n{facts.body}"))


def _in_english(facts, language):
    """The lines of a page in another language that are in English."""
    if primary(language) == "en" or _NAMED_ENGLISH.search(facts.title + facts.body[:600]):
        return []
    found, lines = [], [line for part in (facts.top, *facts.parts) for kind, value in part.blocks for line in
                        ([under.said for item in value for under in (item, *item.under)] if kind == "list" else [" ".join(row) for row in value] if kind == "table" else [str(value)])]
    own = re.search(r"[^\u0000-\u024f\u1e00-\u206f\W\d_]", facts.title)       # a script that is not Latin
    for line in lines:
        words = re.findall(r"(?<![\w@./])[A-Za-z']{2,}(?![\w@/]|\.\w)", re.sub(r"\[[^\]\n]*\]|https?://\S+", " ", line))
        if own and not re.search(r"[^\u0000-\u024f\u1e00-\u206f\W\d_]", line) and sum(word.islower() and len(word) > 2 for word in words) > 1 or len({word.lower() for word in words} & _STRONG_ENGLISH) > 1:
            found.append(line)
    return found if len(found) > 2 or len(found) * 4 > len(lines) else []


def _place(note, sections):
    """Name a section by its heading, because the author wrote headings and no sections[2]."""
    def named(match):
        section = sections[int(match[1])] if int(match[1]) < len(sections) else {}
        title = section.get("title") or next((part.get("title") for part in reversed(sections[:int(match[1])]) if part.get("title")), "")
        return f'under "{title}"' if title else "under the title"
    note = note.replace('"tax" needs the name of the tax and its percentage, such as "VAT 20%", so the page shows no tax. Where the prices include it already, say so in "note" instead',
                        'the line "tax:" needs the name of the tax and its percentage, such as "tax: VAT 20%". Where the prices include it already, take the line out and write "! Prices include tax"')
    return re.sub(r"sections\[(\d+)\](?: \(\w+\))?", named, note)


_HOW_IT_LOOKS = re.compile(r"\s*(?:colou?r|picture|image|photo|type|font|mode|language|kind)\s*:")       # "color: black and white" is obeyed, and no sentence of the page


def _left_out(body, html, told):
    """The lines of the notes that are neither on the page nor named in the answer."""
    words = lambda text: re.findall(r"[^\W\d_]{3,}", text.casefold())
    seen = set(words(unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<(style|svg)\b.*?</\1>|<wbr>|\u00ad", "", html, flags=re.DOTALL))) + " " + " ".join(told)))
    lost = []
    for line in body.split("\n"):
        if _HOW_IT_LOOKS.match(line):
            continue
        said = words(re.sub(r"\]\([^()]*\)|https?://\S+|\S+@\S+|\[[^\]]*\]", " ", line))
        gone = [word for word in said if word not in seen]
        if len(gone) > 3 and len(gone) * 2 >= len(said):
            lost.append(line.strip(" -*#!>|"))
    return lost


def _worked_out(html):
    """The totals and averages the page added by itself, so that the author need not open it."""
    words = lambda text: re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", text))).strip()
    found = [f"{words(name)} {words(value)}" for block in re.findall(r'<dl class="sums">(.*?)</dl>', html, re.DOTALL) for name, value in re.findall(r"<dt>(.*?)</dt><dd>(.*?)</dd>", block, re.DOTALL)]
    foot = re.search(r"<tfoot.*?</tfoot>", html, re.DOTALL)
    found += [words(row) for row in re.findall(r"<tr.*?</tr>", foot[0], re.DOTALL)] if foot else []
    return found


def _same_page(path, facts):
    """Say whether the notes beside a page are an earlier form of these, so that the page is corrected and not written a second time."""
    try:
        old = {line.strip() for line in _decoded(path.read_bytes(), path.name).splitlines() if len(line.strip()) > 3}
    except (OSError, ValueError):
        return False
    new = {line.strip() for line in facts.body.splitlines() if len(line.strip()) > 3}
    return bool(new) and len(old & new) * 2 > len(new)


def read_source(source):
    """Return (text, folder, path) of notes in a file, from the standard input (``-``) or given in place."""
    if source.strip() == "-":
        stream = getattr(sys.stdin, "buffer", None)
        return _decoded(stream.read(), "The standard input") if stream else sys.stdin.read(), Path("."), None
    if "\n" in source or source.lstrip().startswith("#"):
        return source, Path("."), None
    path = Path(source).expanduser()
    if not path.is_file():
        raise ValueError(f'There is no file {_shown(path)}. --facts takes the name of a text file, or - for text from the standard input.')
    return _decoded(path.read_bytes(), _shown(path)), path.parent, path


def _save(path, text):
    """Write the whole file or nothing."""
    with NamedTemporaryFile("w", encoding="utf-8", dir=path.parent, prefix=f".{path.name}.", suffix=".tmp", delete=False) as file:
        file.write(text)
    try:
        os.replace(file.name, path)
    except OSError:
        os.unlink(file.name)
        raise


def run(args, script="render_page.py"):
    """Make a page from notes. Returns the lines to print."""
    text, folder, source = read_source(args.facts)
    if not text.strip():
        raise ValueError("There are no notes. Write a title and the facts, such as:\n# Sales up 8%\n- Mon: $480")
    facts = read_facts(text)
    kind = _kind(args.layout or facts.settings.get("kind"), facts)
    language = language_code(args.language) if args.language else _language(facts)
    for name, value in (("mode", args.palette_mode), ("color", args.brand_color and args.brand_color[0])):
        if value:
            facts.settings[name] = value
    given = facts.settings.get("picture", "")
    if re.search(r"\.(?:jpe?g|png|webp|gif)\Z", given, re.IGNORECASE) and not (folder / given).is_file():       # the photo may lie where the page goes
        beside = next((place / given for place in (args.output.parent if args.output else folder, Path(".")) if (place / given).is_file()), None)
        if beside:
            facts.settings["picture"] = str(beside.resolve())
    content, maker = content_of(facts, kind, language)
    english = _in_english(facts, language)
    if english:
        shown = ", ".join('"' + " ".join(line.split())[:50] + '"' for line in english[:3])
        maker.remarks.insert(0, f"the page is in {LANGUAGE_NAMES.get(primary(language), language)}, but {len(english)} lines are in English, such as {shown}. Write them in {LANGUAGE_NAMES.get(primary(language), language)} too")
    if args.rtl is not None:
        content["direction"] = "rtl" if args.rtl else "ltr"
    page = render_starter(content, folder)
    short = [note for note in page.notes if 'there are no "sections"' in note and content.get("text")]       # a title and two sentences may be all there is to say

    if args.output is not None:
        output = _page_path(args.output, kind)
    elif source is not None:
        stem = re.sub(r"(?:\.facts)?\.(?:md|markdown|txt)\Z", "", source.name, flags=re.IGNORECASE)
        output = source.with_name(f"{kind if stem.lower() in ('facts', 'notes', 'page') else stem}.html")
    else:
        output, number = Path(f"{kind}.html"), 2
        while output.exists() and not (_untouched(output) and _own_notes(output, output.with_suffix(".facts.md")) and _same_page(output.with_suffix(".facts.md"), facts)) or not output.exists() and output.with_suffix(".facts.md").exists():
            output, number = Path(f"{kind}-{number}.html"), number + 1
    if output.exists() and not args.force and not _untouched(output):
        raise FileExistsError(17, "File exists", _shown(output))
    beside = output.with_suffix(".facts.md")
    notes, words, before = source or beside, "", None
    if source is None and notes.exists() and not args.force and not _own_notes(output, notes):
        raise ValueError(f"{_shown(notes)} already exists, and somebody may have changed the words in it. To make the page from them, use --facts {_quoted(notes)}. "
                         "To keep them and make another page, use --output for another file. --force replaces them.")
    output.parent.mkdir(parents=True, exist_ok=True)
    if source is None:
        written = [f"{name}: {value}" for name, value in (("kind", kind), ("language", language)) if name not in facts.settings]
        words = "\n".join(written + [facts.body]) + "\n"
        before = notes.read_bytes() if notes.exists() else b""
        _save(notes, words)
    elif _own_notes(output, beside):       # made again from the words that the command wrote, which stay its own
        words = beside.read_text(encoding="utf-8")
    try:
        _save(output, _stamp(page.html, words))
    except OSError:       # the page is open in another program: its notes stay as they were too
        if before:
            notes.write_bytes(before)
        elif before is not None:
            notes.unlink()
        raise

    pretend = [note for note in page.notes if "leads nowhere" in note and re.search(r"example\.(?:com|org|net)", note)]       # as the person wrote it
    wrong = [_place(note, content["sections"]) for note in (*maker.remarks, *(note for note in page.notes if note not in page.hints and note not in pretend and note not in short))]
    worked = _worked_out(page.html)
    lines = [f"Page: {_shown(output)} " + ("is written, but look at the lines that begin with Fix." if wrong else "is finished. You need not open it.")]
    lines += [f"Fix: {note}" for note in wrong]
    if worked:
        lines.append(f"The page worked out: {'; '.join(worked[:8])}. Compare this with the numbers of the person. If it is wrong, correct the notes")
    if page.blanks:
        lines.append(f"Facts to ask the person for: {', '.join(page.blanks[:20])}")
    if content.get("picture") and MISSING.fullmatch(str(content["picture"]).strip()):
        lines.append(f'Note: a photo belongs at the top. If the person has one, write "picture: path/to/photo.jpg" in the first lines of {_shown(notes)}')
    if pretend:
        lines.append("Note: an address on the page ends in example.com, which nobody can reach. Ask the person for the real one.")
    lines += [f"Note: {tip}" for tip in maker.tips]
    lost = _left_out(facts.body, page.html, [*lines, *page.blanks])
    if lost:
        lines.append("Note: the page does not show " + ", ".join(f'"{line[:70]}{"…" if len(line) > 70 else ""}"' for line in lost[:3]) + ". If it matters, write it as a sentence under a heading of its own")
    if kind in ("business", "product") and not maker.reach and not page.blanks and not _numbers(facts.body) and not re.search(r'href="(?:mailto:|tel:|sms:|https?://)', page.html):
        lines.append("Note: the page names no way to reach the person. Ask for a phone number, an address or a link.")
    lines.append(f"Its words are in {_shown(notes)}. After a change there, run the command with --facts {_quoted(notes)}")
    return lines


def main(arguments=None, script=None):
    """The command line of --facts. It has a small parser of its own, because the template library takes a second to load and is not needed."""
    parser = argparse.ArgumentParser(prog=Path(script or sys.argv[0]).name, description="Make a page from notes in simple Markdown.")
    parser.add_argument("--facts", required=True, metavar="FILE", help="Text file with the notes, or - for the standard input")
    parser.add_argument("--layout", metavar="KIND", help=f"Kind of page: {', '.join(KINDS)}")
    parser.add_argument("--output", type=Path, help="Destination HTML file")
    parser.add_argument("--language", help="Page language tag, such as ar or de-DE. The notes show it without this")
    direction = parser.add_mutually_exclusive_group()
    direction.add_argument("--rtl", dest="rtl", action="store_true", default=None, help="Use right-to-left layout")
    direction.add_argument("--ltr", dest="rtl", action="store_false", default=None, help="Use left-to-right layout")
    parser.add_argument("--brand-color", action="append", help="HEX colour of the page")
    parser.add_argument("--palette-mode", choices=("light", "dark"))
    parser.add_argument("--force", action="store_true", help="Replace an HTML file that was changed by hand")
    args = parser.parse_args(arguments)
    if hasattr(sys.stdout, "reconfigure"):       # Windows gives a program without a window a small character set
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    try:
        print("\n".join(run(args, script or sys.argv[0])))
    except FileExistsError as error:
        parser.exit(2, f"Not written: {error.filename2 or error.filename} already exists and may hold changes made by hand. "
                       "Use --force to replace it, or --output for another file.\n")
    except PermissionError as error:
        parser.exit(2, f"Not written: this computer does not allow writing to {error.filename2 or error.filename}. "
                       "Close the file if a program has it open, or use --output for another place.\n")
    except (OSError, ValueError, RecursionError) as error:
        parser.exit(2, f"Not written: {error}\n")
