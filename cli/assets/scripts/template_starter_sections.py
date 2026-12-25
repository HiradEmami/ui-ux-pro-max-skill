"""Sections of the starter pages: read what a small model wrote, and return finished markup.

The input is written by people and by small language models, so reading is forgiving: common other names for a
section or a field work, a plain string is enough where only a title is needed, and numbers may be text. What cannot
be shown is collected as problems and reported together, each with the place and the repair.

- ``SECTIONS``: every section type with one line of example JSON, for the command line.
- ``Context``: language, direction, notes and helpers for one page.
- ``Node``: a dict that remembers which keys were read, so that unused ones can be named.
- ``render_section(node, ctx) -> str``: the inner markup of one section.
"""

from base64 import b64encode
from difflib import get_close_matches
from html import escape, unescape
from itertools import groupby
from pathlib import Path
import re
from types import SimpleNamespace

from template_shop_media import MAX_IMAGE_BYTES, _dimensions
from template_starter_art import ART, ICONS, art_svg, icon_svg, pattern_svg
from template_starter_charts import _ems, longest_word, render_chart
from template_starter_figures import (
    CURRENCY, FREE, INCLUDED, PHONE_NAME, another_money, under_heading, decimal_sign, ends_in_its_sum, is_discount, is_money, is_percent, is_reference, is_total, own_decimals, parse_number, plain_digits, read_number, show_number, to_native, once_and_again, subtotals, lost_minus, TAKEN_OFF, totals_among, units, with_taxes, write_like,
)
from template_starter_words import label, primary


SECTIONS = {
    "prices": '{"type":"prices","title":"..","items":[{"title":"..","price":"$12","unit":"an hour","text":"..","points":["..",".."],"strong":true,"badge":".."}]}',
    "menu": '{"type":"menu","title":"Soups","items":[{"title":"Lentil soup","price":"$5","text":"with bread"}]}  a price list in rows',
    "links": '{"type":"links","items":[{"title":"Our shop","link":"[web address]","text":"..","icon":"cart"}]}',
    "cards": '{"type":"cards","title":"..","items":[{"title":"..","text":"..","icon":"clock"}]}',
    "steps": '{"type":"steps","title":"..","items":[{"title":"..","text":"..","warn":".."}]}  warn is a warning that belongs to this step, and most steps need none',
    "timeline": '{"type":"timeline","title":"..","items":[{"when":"9:00","title":"..","text":".."}]}',
    "numbers": '{"type":"numbers","items":[{"label":"Revenue","value":"$4,860","change":"8% more than last week","trend":"good"}]}',
    "chart": '{"type":"chart","title":"..","kind":"columns","unit":"$","highlight":"Sat","total":true,"points":[["Fri",890],["Sat",1120],["Sun",600]]}  kinds: columns, bars, line, share, before-after, progress; columns for days or months, bars for a ranking, line for a trend, share for parts of a whole; total adds the sum, the average and the share of the marked point',
    "table": '{"type":"table","title":"..","columns":["Item","Sold"],"rows":[["Rye",14]],"bar":"Sold","sum":"Sold","states":{"Paid":"good","Late":"bad"}}  sum adds a column up and writes the total; "tax":"VAT 20%" beside it adds the tax',
    "compare": '{"type":"compare","columns":["Bus","Bike"],"rows":[["Cost","$60","$10"],["Works in rain",true,false]],"pick":"Bike","text":"why"}',
    "points": '{"type":"points","title":"..","items":["..",".."]}',
    "checklist": '{"type":"checklist","title":"..","items":["200 g lentils","1 onion"]}',
    "facts": '{"type":"facts","items":[["When","Saturday 14 March, 3 pm"],["Where","[address]"]]}',
    "text": '{"type":"text","title":"..","text":["paragraph","paragraph"],"picture":"plant"}',
    "diagram": '{"type":"diagram","shape":"cycle","items":[["Sun","It warms the sea."],["Vapour","It rises."],["Rain","It falls."]]}  shapes: cycle, line',
    "big": '{"type":"big","value":"97%","text":"of the water on Earth is salty"}',
    "note": '{"type":"note","title":"..","text":"..","tone":"warn"}  tones: info, good, warn, bad',
    "quote": '{"type":"quote","text":"..","name":"..","role":".."}',
    "questions": '{"type":"questions","title":"..","items":[["Question?","Answer."]]}',
    "quiz": '{"type":"quiz","items":[{"question":"..?","options":["A","B"],"answer":"B","why":".."}]}',
    "gallery": '{"type":"gallery","items":[{"picture":"photo.jpg","title":"..","text":".."}]}',
    "people": '{"type":"people","items":[{"name":"..","role":"..","text":".."}]}',
    "tags": '{"type":"tags","title":"Skills","items":["..",".."]}',
    "contact": '{"type":"contact","title":"..","text":"..","button":{"label":"Write to us","link":"[email]"},"items":[["Phone","[phone]"]]}',
}
_ALIASES = {
    "price": "prices", "pricing": "prices", "price-list": "menu", "pricelist": "menu", "dishes": "menu", "link": "links", "buttons": "links", "plans": "prices", "services": "cards", "features": "cards", "card": "cards",
    "benefits": "cards", "step": "steps", "how": "steps", "process": "steps", "method": "steps", "instructions": "steps",
    "schedule": "timeline", "agenda": "timeline", "history": "timeline", "experience": "timeline", "education": "timeline",
    "program": "timeline", "itinerary": "timeline", "number": "numbers", "stats": "numbers", "metrics": "numbers", "kpis": "numbers",
    "graph": "chart", "charts": "chart", "comparison": "compare", "versus": "compare", "list": "points", "bullets": "points",
    "ingredients": "checklist", "todo": "checklist", "tasks": "checklist", "checks": "checklist", "details": "facts", "info": "facts",
    "paragraph": "text", "about": "text", "content": "text", "cycle": "diagram", "flow": "diagram", "fact": "big", "highlight": "big",
    "callout": "note", "alert": "note", "warning": "note", "decision": "note", "testimonial": "quote", "testimonials": "quote",
    "faq": "questions", "faqs": "questions", "images": "gallery", "photos": "gallery", "projects": "gallery", "work": "gallery",
    "team": "people", "speakers": "people", "skills": "tags", "cta": "contact", "call-to-action": "contact", "footer": "contact",
}
_IMAGE_TYPES = {".jpg": "jpeg", ".jpeg": "jpeg", ".png": "png", ".webp": "webp"}
_OTHER_IMAGES = (".gif", ".heic", ".heif", ".avif", ".bmp", ".tif", ".tiff", ".svg")
# An address on the web or on another computer. Opening \\host\file would contact that host, so it is never read.
_ELSEWHERE = re.compile(r"[\\/]{2}|[a-z][a-z0-9+.-]+:", re.IGNORECASE)
# A mail address, with the signs around it that belong on its line.
_MAIL = r"[(«“\"]?(?<![\w.%+-])(?P<mail>[\w.%+-]{1,64}@[\w-]+(?:\.[\w-]+){1,9})(?:\u00a0?[.,;:!?)»”\"]+(?!\S))?"
# A telephone number, and any other row of seven to fifteen digits in groups, such as a customer number.
_ONE_LINE = re.compile(_MAIL + r"|(?<![\w.,/+-])(?<!\d )(?:\+|\((?=\+?\d{1,5}\)))?\+?\d(?:[\s()./-]{0,3}\d){6,14}(?!\w|[ \u00a0]?\d)")
# Phone, card and account numbers, and a minus before a number. In a right-to-left line their groups would change places.
_LEFT_TO_RIGHT = re.compile(_MAIL +
    r"|\+\d{1,4}(?:[ \u00a0.-]?\(?\d+\)?)+|(?<![\w-])(?:[A-Za-z]{2})?\(?\d{2,}\)?(?:[ \u00a0]\d{2,})+|(?<![\w:-])[0٠۰]\d+(?:-\d+)+(?![\w:])"
    r"|(?<![\w)])[-−][$£€¥₹₺₽₩﷼฿₫₦₱₴₪৳]?[0-9۰-۹][0-9۰-۹.,٬٫]*[%٪]?")
_TAGS = "a|abbr|article|b|blockquote|body|br|button|center|code|div|em|font|footer|form|h[1-6]|head|header|hr|html|i|img|input|label|li|link|main|mark|meta|nav|ol|option|p|pre|script|section|select|small|span|strong|style|sub|sup|svg|table|tbody|td|textarea|th|thead|title|tr|u|ul|video"
# A fact nobody gave yet: [address], but also what other tools write, such as <your address>, {name} or TBD. [1] is a footnote.
MISSING = re.compile(
    r"\[(?!\d{1,3}\]|\^)[^\[\]]{0,160}\](?!\()|\{\{?\s*[^\W\d_][\w .'’/-]{1,40}\}\}?"
    # INV<number> has a gap; "if x<y and y>z" has none.
    rf"|(?:(?<![\w)])|(?<=\w\w|.\))(?!<[^<>]* (?:and|or) ))<(?!(?:{_TAGS})\b|[^<>]*(?:@|://))[^\W\d_][^<>\n=]{{2,60}}>"
    # In Spanish TODO is "everything" (PARA TODO EL MUNDO, hay de TODO), and the XXX festival is the thirtieth.
    r"|\b(?:TBD|FIXME)\b|\bTODO\b(?=\s*[:(\]])"
    r"|(?<![A-ZÁÉÍÓÚÑÊÇ] )(?<!\b[Dd]e )(?<!\b[Ee]n )(?<!\bcon )(?<!\bpor )(?<!\bsobre )(?<!\b[Pp]ara )(?<!\b[Ee]s )(?<!\blo )(?<!\b[ey] )(?<!\bd[ií]a )(?<!\ba[nñ]o )\bTODO\b"
    r"(?! (?:[A-ZÁÉÍÓÚÑÊÇ]+|list|app|el|la|lo|los|las|un|una|o|os|as|a \d|en|es|est[aá]|tipo|incluido|incluído|el mundo|dia|día|mes|mês|ano|año|tu|su|mi|nuestro|vuestro|para|por|con|sobre|que)(?!\w))"
    r"|\bXXX+\b(?! (?:[Aa]nivers|[Ee]di[cç]|[Cc]ongres|[Jj]ornad|[Cc]arrera|[Ff]eria|[Ff]estival|[Oo]limp|[Cc]oncurso|[Ss]emana|[Mm]arat|[Tt]orneo|[Tt]rofeo|[Cc]ertamen|[Cc]ampeonato|[Ee]n[ck]|[Gg]ala|[Ff]iesta|[Ff]esta|[Pp]remio|[Ss]imposi|[Ss]iglo))|\b[Ll]orem ipsum\b[^.\n]*"
    r"|\A\s*(?:(?:[Yy]our|[Ii]nsert|[Ee]nter|[Aa]dd) (?!(?:through|by|at|from|via|into|on|in)\b)(?:[\w-]+ ){1,4}here|_{2,9}|\.{2,}|…|\?{2,}|-{3,})\W*\Z")
# "Add your review here" is a good name for a button; "Your text here" and "Insert button text here" are none.
HERE = re.compile(r"(?!\W*(?:insert|your)\b)(?!.*\b(?:text|label|title|button|heading|headline|caption|description|content|copy|placeholder|words?)\b)[\w\s'’-]+\bhere\W*", re.IGNORECASE)
_ADDRESS = r"\+?\d[\d .()-]{4,24}\d|(?:[^()\s]|\([^()\s]*\)){1,400}"
_MARKUP = re.compile(rf"\[([^\[\]\n]{{1,120}})\]\(({_ADDRESS}|\s*)\)|(?:(?<!\*)|(?<=[^\s*]\*\*))\*\*(?!\*+(?:\s|\Z))(.+?)\*\*|`([^`\n]+)`|~~(\S(?:[^~\n]*\S)?)~~|(" + MISSING.pattern + ")")
# Addresses that people and tools write when they have none.
_YOURS = r"your[-_.]?(?:web-?site|site|domain|shop|store|company|business|name|user-?name|link|page|email|profile|channel)"
_MADE_UP = re.compile(
    rf"\A(?:https?://|mailto:)?(?:[^/?#\s]*[@.])?(?:www\.)?(?:example\.(?:com|org|net)|{_YOURS}(?:[-.][\w.-]*)?|(?:website|domain|url|link)\.com)(?=[/?#:]|\Z)"
    rf"|\A(?:mailto:)?(?:you|name|{_YOURS})@|/@?{_YOURS}/?\Z|\A{_YOURS}(?:-here)?\Z", re.IGNORECASE)
_NO_ADDRESS = re.compile(r"n/?a|none|null|link|url|nan|here", re.IGNORECASE)
# Only a link with such words may lead to the top of the page: one of the first list, or one of the second with another
# word beside it, and no word but these. So "Sign up", "Start" and "Start now" with the link "#" are reported.
_TOP = frozenset(("top up oben hoch seitenanfang haut arriba topo cima sopra atas puncak yukari üst üste наверх вверх верх boven omhoog góry górę ऊपर đầu 위로 맨위로 상단으로 "
                  "بالا بالای أعلى اعلى الأعلى الاعلى للأعلى للاعلى لأعلى لاعلى اوپر").split())
_FIRST = frozenset("start beginning anfang début inicio principio início inizio su subir superior awal başa başina начало началу начала begin początek początku ابتدا ابتدای اول بداية البداية 처음으로".split())
_WAY = frozenset(("go back return scroll jump take me to the of this page site zurück nach zum zur an den der seite en vers le la retour revenir remonter au tout de du volver ir vuelve regresar al a hacia "
                  "parte página pagina voltar para o ao da do torna vai ritorna in alla all inizio della kembali balik naik pergi ke bahagian bagian halaman laman sayfa sayfanin dön çik git en "
                  "вернуться перейти назад к в на страницы terug naar de het van powrót wróć do na strony वापस जाएं जाएँ पर पृष्ठ के lên về trở trang 맨 페이지 가기 이동 돌아가기 "
                  "بازگشت برگشت برگرد برگردید برو بروید رفتن به صفحه صفحهٔ العودة عودة الرجوع رجوع ارجع اذهب انتقل إلى الى الصفحة صفحة واپس جائیں پر").split())
_UP_EAST = re.compile(r"(?:回到?|返回|前往|本?页面?|本?頁面?|网页|網頁|ページ|トップ|最?上|部|顶部?|頂部?|顶端|頂端|页首|頁首|先頭|一番|の|的|に|へ|まで|戻る|もどる)+")


_PAGE = frozenset("page site seite página pagina halaman laman sayfa sayfasi страница страницу страницы strona strony صفحه صفحهٔ الصفحة صفحة पृष्ठ trang".split())
# These name the first page of a site, or buying credit.
_NO_WAY_UP = frozenset(("top up", "start page", "トップページ", "トップ"))


def _leads_up(name):
    folded = name.casefold().replace("ı", "i").replace("i\u0307", "i")
    words = re.findall(r"[\w\u0900-\u0963]+", folded)
    east = "".join(words)
    if " ".join(words) in _NO_WAY_UP:
        return False
    if _UP_EAST.fullmatch(east):
        return bool(re.search("上|顶|頂|首|トップ|先頭", east))
    if not words or not set(words) <= _TOP | _FIRST | _WAY:
        return False
    if _TOP & set(words):
        return True
    first = next((index for index, word in enumerate(words) if word in _FIRST), 0)
    # "Início da página" is its start, and "Página de inicio" is another page.
    return len(words) > 1 and words[first] in _FIRST and not _PAGE & set(words[:first])


_OF = {"fa": "از", "ar": "من"}
_DASH = r"\s*[-•*–]\s+(?=\S)"
_EMAIL = re.compile(r"[^@\s/:]+@[^@\s/:]+\.[^@\s/:]+\Z")
_PHONE = re.compile(r"\+?[\d\s()./-]{6,24}\Z")
# What has to follow a scheme before it leads anywhere.
_NEEDS = {"mailto:": r"[^@\s]@[^@\s]+\.\w", "tel:": r"\d\D*\d\D*\d", "sms:": r"\d\D*\d\D*\d", "http:": r"\A(?:localhost|[^/?#\s]*\w[.:]\w)", "https:": r"\A(?:localhost|[^/?#\s]*\w[.:]\w)"}
# "bakery.co.uk/shop" is a web site; "menu.pdf" is a file next to the page.
_SITE = re.compile(r"(?:[\w-]+\.)+([^\W\d_]{2,24})(?=[/?#:]|\Z)")
_FILES = frozenset("html htm pdf jpg jpeg png webp gif svg avif json csv txt md zip doc docx xls xlsx ppt pptx odt ods mp3 mp4 ics php".split())
_ENDINGS = ("com|org|net|edu|gov|info|biz|io|co|app|dev|me|tv|ai|shop|store|online|site|blog|page|school|museum|int|example|uk|us|ca|au|nz|ie|de|at|ch|fr|be|nl|lu|es|pt|it|gr|pl|cz|sk|hu|ro|bg|hr|si|rs|se|no|dk|fi|is|ee|lv|lt|ru|ua|tr|ir|iq|ae|sa|eg|ma|tn|dz|jo|lb|il"
            "|in|pk|bd|lk|np|my|id|sg|th|vn|ph|cn|tw|hk|jp|kr|za|ng|ke|gh|tz|ug|et|br|mx|ar|cl|pe|uy|ec|ve")
# A web address as people write it, without https.
BARE_SITE = rf"(?:[a-z0-9-]{{2,}}\.)+(?:{_ENDINGS})(?![\w@-]|\.\w)(?:/[^\s<>()]*[^\s<>().,;:!?])?"
# No line may break inside "1 228 €", "50 EUR", "RM 12" or "US$ 40".
_AMOUNT_GAP = re.compile(rf"(?<=\d) (?=\d{{3}}(?!\d)(?: \d{{3}})*[ \u00a0]?(?:[{CURRENCY}]|EUR|kr|zł|Kč|FCFA|CFA|DH)(?!\w))|(?<=\d) (?=(?:[{CURRENCY}]|EUR|USD|CHF|kr|zł|Kč|Ft|FCFA|CFA|TL)(?!\w))"
                         rf"|(?<!\w)(?:Rp|RM|KSh|Rs|R\$|S/|C\$|A\$) (?=\d)|(?<=[{CURRENCY}]) (?=\d)")
_SAFE_LINK = re.compile(r"(?:https?://|mailto:|tel:|sms:|geo:|#|\./|\.\./|[\w%~-]+(?:[/.?#]|\Z))", re.IGNORECASE)


def mail_parts(address):
    """Cut a mail address where a line may end: behind the @ and before a dot, with at least three letters in every part."""
    parts = []
    for part in re.split(r"(?<=@)|(?=\.)", address):
        if parts and min(len(re.sub(r"\W", "", piece)) for piece in (parts[-1], part)) < 3:
            parts[-1] += part
        else:
            parts.append(part)
    return parts


def _unbroken(part):
    """One part of a mail address. It is divided only where it is wider than the whole line, and then never at its last letters."""
    if "-" not in part and len(part) <= 18:
        return escape(part)
    middle = 0 if "-" in part else len(part) // 2
    return f'<span class="keep">{escape(part[:middle])}{"<wbr>" * bool(middle)}{escape(part[middle:])}</span>'


def _is_call(text, link):
    """Say whether [name]() is code such as list[0]() and no link without an address."""
    return not link[2].strip() and bool(re.search(r"[A-Za-z0-9_\]]\Z", text[:link.start()]))


class StarterProblem(ValueError):
    """Something in the content that cannot be shown."""


class Node(dict):
    """A dict that remembers which keys were read."""

    def __init__(self, value, place):
        super().__init__(value)
        self.place, self.seen, self.origin = place, set(), value
        self.lost = {}      # fields that hold something, while another name for the same thing was shown

    def get(self, key, default=None):
        self.seen.add(key)
        return super().get(key, default)

    def __contains__(self, key):
        self.seen.add(key)
        return super().__contains__(key)

    def __getitem__(self, key):
        self.seen.add(key)
        return super().__getitem__(key)

    def take(self, *names, default=None):
        """Return the first of several names that holds something, and count them all as read."""
        found, shown = default, ""
        for name in names:
            value = self.get(name)
            if value is None or value == "":
                continue
            if not shown:
                found, shown = value, name
            elif value != found:
                self.lost[name] = shown
        return found

    def unused(self):
        return [key for key in self if key not in self.seen and not key.startswith("_")]


class Context:
    def __init__(self, language, rtl, native, base_dir, seed):
        self.language, self.rtl, self.native = language, rtl, native
        self.base_dir, self.seed = Path(base_dir), seed
        self.place = "page"
        self.notes, self.hints, self.nodes, self.ids, self.links = [], set(), [], {"top", "main"}, []
        self.kind = self.page_kind = ""        # the type of the section being made, and the kind of the page
        self.renamed = {}       # the id a section asked for, and the one it got
        self.total, self.done = "", None        # what the first table adds up to, and how many of its rows are done
        self.due = ""        # what is left of it to pay, when something is paid already
        self.summed = 0, False        # the same total as a number, and whether it holds a tax
        self.phone_width = 0        # how wide a phone must be, in rem, to show the comparison of this page as a table
        self.image_bytes = 0

    # Messages
    def warn(self, message, hint=False):
        """Note something for the author. A hint may stay as it is; any other note means that the page lacks something."""
        note = f"{self.place}: {message}"
        if note not in self.notes:
            self.notes.append(note)
        if hint:
            self.hints.add(note)

    def problem(self, message):
        return StarterProblem(f"{self.place} {message}")

    def node(self, value, place):
        node = Node(value, place)
        self.nodes.append(node)
        return node

    # Words and numbers
    def label(self, name):
        return label(name, self.language)

    def show(self, number):
        return show_number(number, self.language, self.native)

    def given(self, number):
        """Write a number of the author with all the decimals it has."""
        places = own_decimals(number)
        return show_number(number, self.language, self.native, places if places > 2 else None)

    def digits(self, text):
        return to_native(text, self.language) if self.native else text

    read = staticmethod(read_number)

    def named(self, value, name):
        """The words of a value under a name: a year or an order number is no amount, so 1885 stays 1885."""
        if isinstance(value, (int, float)) and not isinstance(value, bool) and value == int(value) and is_reference(self.words(name), value):
            return self.digits(str(int(value)))
        return value

    def words(self, value):
        """Return any simple value as text."""
        if value is None:
            return ""
        if isinstance(value, bool):
            return self.label("yes" if value else "no")
        if isinstance(value, int) and (1900 <= value <= 2100 or self.kind in ("timeline", "facts", "contact")):
            return self.digits(str(value))      # a year or a reference number is not an amount: 2026, not 2,026
        if isinstance(value, (int, float)):
            return self.given(value)
        if isinstance(value, str):
            return re.sub(r"\*\*\*([^\s*](?:[^*\n]*[^\s*])?)\*\*\*", r"**\1**", value.strip())       # bold and italic at once
        if isinstance(value, (list, tuple)):
            return ", ".join(self.words(part) for part in value)
        if isinstance(value, dict):
            known = next((value[key] for key in ("text", "title", "label", "name", "value") if key in value), None)
            return self.words(known) if known is not None else " ".join(filter(None, map(self.words, value.values())))      # {"amount": 12, "currency": "USD"}
        return str(value)

    def _run(self, words):
        """Escape plain text. A telephone number stays on one line, and a mail address breaks only between its parts.

        On a right-to-left page such a number also keeps the order of its groups.
        """
        words = re.sub(r"(?<!\s) (?=[:;?!»][^\w\s]*(?:\s|$))|(?<=«) ", "\u00a0", words)       # French sets a space there, and no line may break at it
        words = re.sub(r"(?<=[^\W\d_]):(?=\s)", "\u00a0:", words) if self.language == "fr" else words
        words = _AMOUNT_GAP.sub(lambda match: match[0].replace(" ", "\u00a0"), words)
        parts, start = [], 0
        for match in (_LEFT_TO_RIGHT if self.rtl else _ONE_LINE).finditer(words):
            run, count = match[0], sum(map(str.isdigit, match[0]))
            one = 7 <= count <= 15 and len(run) <= 24 and re.search(r"[ ()/-]", run)
            if match["mail"]:
                inside = "<wbr>".join(map(_unbroken, mail_parts(match["mail"])))
                inside = f'<bdi dir="ltr">{inside}</bdi>' if self.rtl else inside
                before, after = map(escape, run.split(match["mail"]))
                shown = f'<span class="mail" style="--w:{_ems(run):.1f}">{before}{inside}{after}</span>'
            elif not self.rtl and one:
                shown = f'<span class="one">{escape(run)}</span>'
            # "2024 15" may be a year and a count, so a short run of plain digits stays as it is.
            elif not self.rtl or re.fullmatch(r"[\d \u00a0]+", run) and count < 7:
                continue
            else:
                # Browsers set the groups of Arabic digits from right to left even in a line from left to right, unless told otherwise.
                tag = "bdo" if re.search("[٠-٩]", run) else "bdi"
                shown = f'<{tag} dir="ltr">{escape(run)}</{tag}>'
                shown = f'<span class="one">{shown}</span>' if one else shown
            parts += [escape(words[start:match.start()]), shown]
            start = match.end()
        return "".join(parts) + escape(words[start:])

    def _ruled(self, words):
        """Lines to write on: "Signature: ____________". Alone, only a long one is; "____" is a gap that somebody has to fill in."""
        return "".join('<span class="ruled"></span>' if part.startswith("___") else self._run(part) for part in re.split(r"(_{3,})", words))

    def _inner(self, value):
        """Bold or struck words with the blank at either end, which keeps them apart from their neighbours."""
        return " " * value[:1].isspace() + self.text(value) + " " * value[-1:].isspace()

    def inside_link(self, value, given=""):
        """The same as ``text`` for words that already stand in a link, where no other link may be.

        The words of a button that has an address, ``given``, ask for nothing, not even "Add your review here".
        """
        if given and HERE.fullmatch(self.words(value)) and not MISSING.search(self.words(given)):
            return self._run(self.words(value))
        return re.sub(r"</?a\b[^>]*>", "", self.text(value))

    def text(self, value):
        """Escape a value and turn the little markup people use into HTML; facts in [brackets] get a marker."""
        words = self.words(value)
        parts, start = [], 0
        for match in _MARKUP.finditer(words):
            parts.append(self._ruled(words[start:match.start()]))
            name, address, strong, code, gone, todo = match.groups()
            if name and _is_call(words, match):
                parts.append(escape(match[0]))
            elif name:
                href = self.link(address, name)
                # The words of a link that has an address ask for nothing, not even "Add your name here".
                parts.append(f'<a href="{escape(href, quote=True)}">{self._run(name) if HERE.fullmatch(name) else self.text(name)}</a>')
            elif strong:
                parts.append(f"<strong>{self._inner(strong)}</strong>")
            elif code:
                parts.append(f"<code>{escape(code)}</code>")
            elif gone:
                parts.append(f"<s>{self._inner(gone)}</s>")
            else:
                parts.append(f'<span class="todo">{escape(todo)}</span>')
            start = match.end()
        parts.append(self._ruled(words[start:]))
        return re.sub(r"\s*\n\s*", "<br>", "".join(parts))

    def plain(self, value):
        """The same text without markup, for attributes and titles."""
        def bare(words):
            parts, start = [], 0
            for match in _MARKUP.finditer(words):
                name, _, strong, code, gone, todo = match.groups()
                parts += [re.sub(r"\*\*|~~|`", "", words[start:match.start()]), code or todo or (match[0] if name and _is_call(words, match) else bare(name or strong or gone))]
                start = match.end()
            return "".join(parts) + re.sub(r"\*\*|~~|`", "", words[start:])

        return re.sub(r"\s+", " ", bare(self.words(value))).strip()

    def title(self, tag, value, room=9, html="", more=""):
        """A heading. One with a word that is wider than its column on a phone, such as "CONGRATULATIONS", gets letters that fit.

        ``room`` is the narrowest column in parts of the size of the heading.
        """
        html, word = html or self.text(value), longest_word(self.plain(value))
        if word <= room:
            return f"<{tag}{more}>" + (f"<span>{html}</span>" if tag == "h2" and "<" in html else html) + f"</{tag}>"       # one box, for on a menu it stands between two lines
        more = more.replace('class="', 'class="fits ') if 'class="' in more else more + ' class="fits"'
        # Even small letters cannot hold a word of twenty letters and more, so that one is divided.
        divided = ";hyphens:auto" if word > 11.5 else ""
        return f'<{tag}{more}><span style="--word:{word:.1f}{divided}">{html}</span></{tag}>'

    def of(self, part, whole):
        """3 / 4. Between Persian or Arabic digits a stroke is also a decimal sign, so there it is a word."""
        return f'{part} {_OF.get(primary(self.language), "/") if self.native else "/"} {whole}'

    def paragraphs(self, value, css=""):
        words = "\n\n".join(map(self.words, value)) if isinstance(value, (list, tuple)) else self.words(value)
        words = re.sub(rf"(?m)^({_DASH}.*)\n\s*\n(?={_DASH})", r"\1\n", words)
        attribute, parts = f' class="{css}"' if css else "", []
        for block in re.split(r"\n\s*\n", words):
            for listed, lines in groupby(filter(str.strip, block.split("\n")), key=lambda line: bool(re.match(_DASH, line))):
                lines = list(lines)
                if listed and len(lines) > 1:       # lines that begin with "- " are a list
                    parts.append(_bullets([re.sub(_DASH, "", line, count=1) for line in lines], self))
                else:
                    joined = "\n".join(lines)
                    parts.append(f"<p{attribute}>{self.text(joined)}</p>")
        return "".join(parts)

    # Links and pictures
    def link(self, value, name=""):
        """Return a safe address for the words ``name``: a mail address or a phone number is enough."""
        address = self.words(value)
        if not address:
            self.warn(f'"{self.plain(name)}" has no "link", so it goes to the top of the page. Give it a web address, a mail address, a phone number or #section')
            return "#top"
        if MISSING.search(address):
            return "#top"
        rest = re.sub(r"\A(?:https?:/*|mailto:|tel:|sms:|geo:|#)", "", address, flags=re.IGNORECASE)
        if rest in ("", "top") and address.startswith("#") and _leads_up(self.plain(name)):
            return "#top"
        scheme = address[:len(address) - len(rest)].lower().rstrip("/")
        nowhere = not re.search(r"\w", rest) or rest == "top" or bool(_NO_ADDRESS.fullmatch(address)) or scheme in _NEEDS and not re.search(_NEEDS[scheme], rest)
        if nowhere or _MADE_UP.search(address):
            self.warn(f'"{self.plain(name) or address}" leads nowhere, because its link is "{address[:60]}". Give it the real web address, mail address or phone number, or #section; '
                      "if nobody gave you one, write what is missing in [brackets], or delete it")
        if nowhere:
            return "#top"
        if _EMAIL.match(address):
            return "mailto:" + address
        site = _SITE.match(address)
        if address.lower().startswith("www.") or site and site[1].lower() not in _FILES and not (self.base_dir / address).exists():
            return "https://" + address
        latin = "".join(str(int(char)) if char.isdigit() else char for char in address if not char.isdigit() or char.isdecimal())
        number = latin if re.fullmatch(r"\d{3,5}", latin) else _one_number(latin)
        if number and (len(number) < 6 or sum(char.isdigit() for char in number) >= 6) and not (self.base_dir / address).exists():
            return "tel:" + re.sub(r"[^\d+]", "", re.sub(r"(?<=\d)[\s.-]*\(0\)", "", number) if number[:1] == "+" else number)
        if not number and _PHONE.match(latin) and re.match(r"(?:\D*\d){6,}\D*(?:/|\s-\s)", latin) and not (self.base_dir / address).exists():
            raise self.problem(f'has a link with two phone numbers: "{address[:60]}". Give each number a link of its own')
        if address.startswith("#") or re.fullmatch(r"[^\W_][\w-]*", address):      # "prices" means #prices
            self.links.append((self.place, address.lstrip("#")))
            return "#" + address.lstrip("#")
        if ":" in address.split("/")[0] and not re.match(r"(?:https?|mailto|tel|sms|geo):", address, re.IGNORECASE):
            raise self.problem(f'has a link this page cannot use: "{address[:60]}". Use https:, mailto:, tel: or #section')
        if not _SAFE_LINK.match(address):
            raise self.problem(f'has a link this page cannot use: "{address[:60]}". Use https:, mailto:, tel: or #section')
        return address

    def button(self, value, css=""):
        if isinstance(value, list):
            return "".join(self.button(part, css) for part in value)
        if isinstance(value, str):
            value = {"label": value}
        if not value:
            return ""
        if not isinstance(value, dict):
            self.warn(f'the button must be an object such as {{"label":"Call us","link":"[phone]"}}, not {self.words(value)}')
            return ""
        node = self.node(value, self.place + " button")
        name = node.take("label", "text", "title", "name")
        if not name:
            self.warn('a button has no "label", so it is left out')
            return ""
        given = node.take("link", "href", "url", default="")
        if MISSING.search(self.words(given)):
            css += " open"
        href = self.link(given, name)
        # Paper has no buttons, so there the address stands next to the words.
        shown = self.words(given) if MISSING.search(self.words(given)) else "" if href.startswith("#") else re.sub(r"^(?:mailto:|tel:|sms:|https?://)|[?].*$|/$", "", self.words(given), flags=re.IGNORECASE)
        paper = f' data-to="{escape(shown, quote=True)}"' if shown else ""
        if self.page_kind in ("notice", "invitation", "memorial"):
            below, way = node.take("note"), self.words(given).strip()
            words = self.words(name).strip()
            if way and plain_digits(words).endswith(plain_digits(way)) and re.match(r"(?:tel|mailto|https://wa\.me)", href):       # who it is, the number, and when to call
                who, way = words[:-len(way)].rstrip(" :：،,"), words[-len(way):]       # "۰۲۱ ۵۵۵" in the words may be "021 555" in the address
                small = lambda text: f"<small>{self.inside_link(text)}</small>" if text else ""
                css += " call post" if "@" in way else " call"
                return (f'<a class="btn{css}" href="{escape(href, quote=True)}"{paper} style="--long:{len(way)}">{small(who)}<b>{self.inside_link(way, given)}</b>{small(below)}</a>')
        inside = self.inside_link(name, given)
        inside = f"<span>{inside}</span>" if "<" in inside else inside       # or the parts of a button lose the blanks between them
        return f'<a class="btn{css}" href="{escape(href, quote=True)}"{paper}>{inside}</a>'

    def icon(self, name):
        if not name:
            return ""
        key = str(name).strip().lower().replace("_", "-")
        if key not in ICONS:
            near = get_close_matches(key, ICONS, 1)
            self.warn(f'icon "{name}" is not known' + (f'; did you mean "{near[0]}"?' if near else "") + f' Icons: {", ".join(ICONS)}.', hint=True)
            return ""
        return icon_svg(key)

    def picture(self, value, css="", alt=None):
        """Return a drawing, a pattern or an embedded photo for a picture value, or ""."""
        if not value:
            return ""
        given = self.node(value, self.place + " picture") if isinstance(value, dict) else {"name": value}
        name = given.take("file", "photo", "src", "image", "art", "name", "picture") if isinstance(given, Node) else value
        described = given.take("alt", "description") if isinstance(given, Node) else None
        described = self.plain(described or alt or "")
        name = self.words(name)
        if not name:
            return f'<div class="art">{pattern_svg(self.seed + self.place)}</div>'
        if MISSING.fullmatch(name):       # an empty frame, for the photo that is still to come
            asked = name.strip("[] ")
            asked = asked if " " in asked and name[0] == "[" else self.label("photo").strip("[]")
            return f'<span class="art frame">{icon_svg("camera")}<span>{escape(asked[:1].upper() + asked[1:])}</span></span>'
        if _ELSEWHERE.match(name):
            self.warn(f'the picture "{name[:60]}" is not a file on this computer, and the page loads nothing from elsewhere, so it shows a pattern. '
                      "Save the picture next to the content file and write its file name")
            return pattern_svg(name)
        suffix = Path(name).suffix.lower()
        if suffix in _OTHER_IMAGES:
            self.warn(f'the picture "{name}" has a format this page cannot show, so it shows a pattern. Save it as JPG, PNG or WebP')
            return pattern_svg(name)
        if suffix in _IMAGE_TYPES:
            return self._photo(name, _IMAGE_TYPES[suffix], described, css)
        key = name.lower().replace("_", "-").replace(" ", "-")
        if key in ("pattern", "shapes"):
            return pattern_svg(described or self.seed + self.place)
        if key not in ART:
            near = get_close_matches(key, ART, 1)
            self.warn(f'there is no drawing "{name[:60]}", so the page shows a pattern'
                      + (f'; did you mean "{near[0]}"?' if near else "") + f' Drawings: {", ".join(ART)}. A photo file works too.')
            return pattern_svg(name)
        return art_svg(key, described, self.page_kind == "notice")       # crossed out where the water is off, and not on the page of a plumber

    def _photo(self, name, mime, described, css):
        try:
            path = Path(name).expanduser() if re.match(r"~[/\\]", name) else Path(name)
            path = path if path.is_absolute() else self.base_dir / path
            # Windows opens a device for con.png and waits for ever.
            if re.fullmatch(r"con|prn|aux|nul|com\d|lpt\d", path.name.split(".")[0].strip(), re.IGNORECASE) or not path.is_file():
                raise FileNotFoundError(name)
            data = path.read_bytes()
        except (OSError, RuntimeError):
            self.warn(f'the photo "{name[:120]}" was not found next to the content file, so the page shows a pattern in its place')
            return pattern_svg(name)
        if len(data) > 4 * MAX_IMAGE_BYTES:
            raise self.problem(f'has a photo of {len(data) // 1024} KB, "{name}". Make it smaller than {4 * MAX_IMAGE_BYTES // 1024} KB')
        size = _dimensions(mime, data)
        if size is None:
            raise self.problem(f'has a file that is not a {mime.upper()} picture: "{name}"')
        self.image_bytes += len(data)
        if not path.resolve().is_relative_to(self.base_dir.resolve()):
            self.warn(f"the photo {path.resolve().as_posix()} lies outside the folder of the content file. It is now part of the page", hint=True)
        if not described:
            self.warn(f'the photo "{name}" has no "alt" text that says what it shows', hint=True)
        return (f'<img class="photo{css}" src="data:image/{mime};base64,{b64encode(data).decode("ascii")}" '
                f'alt="{escape(described, quote=True)}" width="{size[0]}" height="{size[1]}">')

    def face(self, name, picture=None):
        """A round photo, or the initials of a name. The drawing "people" shows three strangers, so it is no face."""
        if picture and self.words(picture).lower() != "people":
            drawn = self.picture(picture, " face", name)
            return drawn if drawn.startswith("<img") else f'<span class="face" aria-hidden="true">{drawn}</span>'
        words = [word for word in re.split(r"[\s\[\]().,]+", re.split(r"(?<=\w)[,،:]\s|\s[–—-]\s", self.plain(name))[0]) if word]       # "Ada Cole, cook" is AC
        initials = "".join(word[0] for word in (words[:1] + words[-1:] if len(words) > 1 else words[:1])).upper()
        if self.rtl:
            initials = initials[:1]
        return f'<span class="face" aria-hidden="true">{escape(initials)}</span>'


# Readers ----------------------------------------------------------------------------------------------------

def _items(section, ctx, *names, required=True):
    raw = section.take("items", *names, "list", "entries")
    if "menu" in names and not isinstance(raw, (list, dict)):      # "menu" is also the name of the section in the menu
        raw = next((value for value in (section.get("items"), section.get("dishes")) if value), None)
    if isinstance(section.get("menu"), str):
        section.lost.pop("menu", None)
    if isinstance(raw, dict):       # {"Soup": "$4", "Pie": {"price": "$5"}}
        raw = [{"title" if "title" not in value else "when": name, **value} if isinstance(value, dict) else [name, value] for name, value in raw.items()]
    if isinstance(raw, str):
        raw = [re.sub(r"\A(?:[-*–]\s+|•\s*|-(?=[^\W\d_]))", "", line.strip()) for line in raw.splitlines() if line.strip(" -•*")]
    if not isinstance(raw, list) or not raw:
        if required:
            raise ctx.problem(f'needs "items". Example: {SECTIONS[ctx.kind]}')
        return []
    return [item for item in raw if item not in (None, "", {}, [])]


def _node(item, ctx, index, *order):
    """Turn a string, a pair or an object into a Node. ``order`` names the fields of the short forms."""
    if isinstance(item, dict):
        return ctx.node(item, f"{ctx.place} item {index + 1}")
    values = list(item) if isinstance(item, (list, tuple)) else [item]
    if len(values) > len(order) > 1 and not any(isinstance(value, (dict, list)) for value in values[len(order) - 1:]):       # ["When", "Saturday", "3 pm"]
        values[len(order) - 1:] = [("، " if ctx.rtl else ", ").join(filter(None, map(ctx.words, values[len(order) - 1:])))]
    return ctx.node(dict(zip(order, values)), f"{ctx.place} item {index + 1}")


def _title(node):
    return node.take("title", "name", "label", "heading", default="")


def _heading(title, ctx):
    """The heading of one item. Without a title there is none, because an empty heading leads nowhere."""
    return f"<h3>{ctx.text(title)}</h3>" if ctx.words(title) else ""


def _body(node):
    return node.take("text", "description", "body", "detail", "details", "subtitle", "summary", default="")


_NUMBERED = re.compile(r"\s*(?:(?:step|paso|étape|schritt|passo|langkah|adım|шаг|گام|مرحله|مرحلهٔ|الخطوة|خطوة|चरण)\s+)?(\d{1,2})\s*(?:[.):،:]|[–-](?!\s*\d))\s+(?=\S)", re.IGNORECASE)


def without_number(text):
    match = _NUMBERED.match(plain_digits(text))
    return text[match.end():] if match else text


def _unnumbered(value, index):
    """The words without the number the page itself writes in front: "2. Bake" is only "Bake" as the second step."""
    if not isinstance(value, str):
        return value
    match = _NUMBERED.match(plain_digits(value))
    return value[match.end():] if match and int(match[1]) == index + 1 else value


def _line(item, ctx, index):
    """One line of a list. An object becomes its title in bold and its text after it."""
    if not isinstance(item, dict):
        return ctx.text(item)
    node = _node(item, ctx, index)
    title, body = _title(node), _body(node) or node.take("value", default="")
    if not ctx.words(title) or not ctx.words(body):
        return ctx.text(title or body)
    return f'<strong>{ctx.text(title)}</strong>{"" if ctx.words(title)[-1:] in ".:!?؟।。" else ":"} {ctx.text(body)}'


def _price(node):
    return node.take("price", "cost", "value", "amount", "fee", default="")


def _bullets(values, ctx, icon=""):
    if isinstance(values, dict):
        values = [f"{name}: {ctx.words(value)}" for name, value in values.items()]
    if isinstance(values, (str, int, float)) and not isinstance(values, bool):
        values = [values]
    if not isinstance(values, list) or not values:
        return ""
    mark = icon_svg(icon) if icon else "<i></i>"
    return '<ul class="bullets">' + "".join(f"<li>{mark}<span>{_line(value, ctx, index)}</span></li>" for index, value in enumerate(values)) + "</ul>"


_GOOD, _WARN, _BAD = ("good", "up", "ok", "positive", "success", "better"), ("warn", "warning", "attention", "soon", "medium"), ("bad", "down", "negative", "worse", "error", "danger", "critical", "late")


def _tone(value):
    name = str(value).strip().lower()
    return "good" if name in _GOOD else "warn" if name in _WARN else "bad" if name in _BAD else ""


def _even_icons(items, ctx, instead=()):
    """Icons on only some cards of a row look like a mistake, so it is every card or none."""
    has = [isinstance(item, dict) and any(item.get(name) for name in ("icon", *instead)) for item in items]
    if all(has) or not any(isinstance(item, dict) and item.get("icon") for item in items):
        return items
    ctx.warn("only some items have an icon, so none is shown; give every item one", hint=True)
    return [{key: value for key, value in item.items() if key != "icon"} if isinstance(item, dict) else item for item in items]


def _prices(section, ctx):
    cards = []
    items = _even_icons(_items(section, ctx, "prices", "plans"), ctx, ("badge", "tag"))
    for index, item in enumerate(items):
        node = _node(item, ctx, index, "title", "price", "text")
        badge, icon = node.take("badge", "tag"), node.take("icon")       # a badge stands where the icon would
        strong = bool(node.take("strong", "featured", "highlight", default=False))
        price = _price(node)
        unit = node.take("unit", "per", "period", "duration", default="")
        cards.append(
            f'<li class="card price{" strong" if strong else ""}">'
            + (f'<span class="tag">{ctx.text(badge)}</span>' if badge else ctx.icon(icon))
            + _heading(_title(node), ctx)
            + (f'<div class="num">{ctx.text(price)}' + (f" <small>{ctx.text(unit)}</small>" if unit else "") + "</div>" if ctx.words(price) else "")
            + ctx.paragraphs(_body(node)) + _bullets(node.take("points", "features", "includes"), ctx, "check")
            + ctx.button(node.take("button", "action")) + "</li>")
    return f'<ul class="cards n{len(cards)}">{"".join(cards)}</ul>'


def _menu(section, ctx):
    rows, priced = [], False
    for index, item in enumerate(_items(section, ctx, "menu", "dishes")):
        node = _node(item, ctx, index, "title", "price", "text")
        price, unit, badge = _price(node), node.take("unit", "per", default=""), node.take("badge", "tag")
        title = ctx.text(_title(node)) + (f' <span class="tag">{ctx.text(badge)}</span>' if badge else "")
        if not title:
            ctx.warn(f"item {index + 1} has no title")
        priced = priced or bool(ctx.words(price))
        rows.append("<li>" + (f"<h3>{title}</h3>" if title else "<span></span>") +
                    f'<b>{ctx.text(price)}{f" <small>{ctx.text(unit)}</small>" if unit else ""}</b>{ctx.paragraphs(_body(node))}</li>')
    return f'<ul class="menu{" even" if len(rows) % 3 else ""}{"" if priced else " free"}">{"".join(rows)}</ul>'       # a set menu names no price for a dish


def _links(section, ctx):
    rows = []
    for index, item in enumerate(_items(section, ctx, "links", "buttons")):
        node = _node(item, ctx, index, "title", "link", "text")
        body, given = _body(node), node.take("link", "href", "url", default="")
        state = ' class="open"' if MISSING.search(ctx.words(given)) else ""
        rows.append(f'<li><a{state} href="{escape(ctx.link(given, _title(node)), quote=True)}">{ctx.icon(node.take("icon"))}'
                    f'<span>{ctx.inside_link(_title(node), given)}' + (f"<small>{ctx.inside_link(body)}</small>" if body else "") + f'</span>{icon_svg("arrow-right")}</a></li>')
    return f'<ul class="links">{"".join(rows)}</ul>'


def _cards(section, ctx):
    cards = []
    for index, item in enumerate(_even_icons(_items(section, ctx, "cards", "features"), ctx, ("picture", "image", "photo", "art"))):
        node = _node(item, ctx, index, "title", "text")
        title = _title(node)
        picture = ctx.picture(node.take("picture", "image", "photo", "art"), alt=title)
        cards.append(f'<li class="card">{picture}{ctx.icon(node.take("icon"))}{_heading(title, ctx)}'
                     + ctx.paragraphs(_body(node)) + _bullets(node.take("points"), ctx)
                     + ctx.button(node.take("button", "action"), " quiet") + "</li>")
    return f'<ul class="cards n{len(cards)}">{"".join(cards)}</ul>'


_WARN = ("warn", "warning", "caution")


def _cautious(items):
    return any(isinstance(item, dict) and any(map(item.get, _WARN)) for item in items)


def _caution(node, ctx):
    """The warning that belongs to one step."""
    warn = node.take(*_WARN, default="")
    if isinstance(warn, bool):
        ctx.warn('"warn" must be the words of the warning, so it is left out')
        warn = ""
    words = ctx.paragraphs(warn)
    return f'<div class="caution">{icon_svg("alert")}<div><span class="hide">{escape(ctx.label("warning"))}: </span>{words}</div></div>' if words else ""


def _steps(section, ctx):
    rows = []
    for index, item in enumerate(_items(section, ctx, "steps")):
        node = _node(item, ctx, index, "title", "text")
        title, body = _unnumbered(_title(node), index), _body(node)
        if not title:
            body = _unnumbered(body, index)
        heading = f"<h3>{ctx.text(title)}</h3>" if body and title else f"<p>{ctx.text(title or body)}</p>"
        if not (body and title):
            heading = heading.replace("<p>", '<p style="margin:0;color:inherit">', 1)
        rows.append(f'<li><span class="n">{ctx.show(index + 1)}</span><div>{heading}'
                    + (ctx.paragraphs(body) if title and body else "") + _caution(node, ctx) + "</div></li>")
    return f'<ol class="steps" role="list">{"".join(rows)}</ol>'


def _timeline(section, ctx):
    rows = []
    for index, item in enumerate(_items(section, ctx, "events", "days")):
        node = _node(item, ctx, index, "when", "title", "text")
        when, time = node.take("when", "date", "day", "year", "period", default=""), node.take("time", "hours", default="")
        if ctx.words(when) and ctx.words(time):
            when = f'{ctx.words(when)}{"، " if ctx.rtl and ctx.language[:2] != "he" else ", "}{ctx.words(time)}'
        rows.append(f'<li><div class="when">{ctx.text(when or time)}</div>'
                    f'<div class="what">{_heading(_title(node), ctx)}'
                    + (f'<p>{ctx.text(node.take("place", "where", "company", "school"))}</p>' if node.take("place", "where", "company", "school") else "")
                    + ctx.paragraphs(_body(node)) + _bullets(node.take("points", "items"), ctx) + "</div></li>")
    bare = " bare" if all('<div class="when"></div>' in row for row in rows) else ""
    return f'<ol class="timeline{bare}">{"".join(rows)}</ol>'


def _numbers(section, ctx):
    tiles, longest = [], 0
    for index, item in enumerate(_items(section, ctx, "numbers", "metrics")):
        node = _node(item, ctx, index, "label", "value", "change")
        name = node.take("label", "title", "name", default="")
        value = node.take("value", "number", "amount", default="")
        change, remark = node.take("change", "delta", default=""), node.take("note", "text", default="")
        trend = ctx.words(node.take("trend", "tone", "state", default="")).casefold()
        tone = _tone(trend)
        if not ctx.words(value):
            ctx.warn(f'"{ctx.plain(name) or f"item {index + 1}"}" has no value, so its card is left out')
            continue
        icon = ""
        if (change or remark) and tone in ("good", "bad"):
            words = ctx.words(change or remark).casefold()
            # The first word that tells a direction decides. Without one, "trend": "down" does, and "no change" has no arrow.
            falling, rising = _FALLING.search(words), _RISING.search(words)
            if falling or rising or trend in ("up", "down"):
                down = falling is not None and (rising is None or falling.start() <= rising.start()) if falling or rising else trend == "down"
                icon = icon_svg("arrow-down" if down else "arrow-up")
            if tone == "bad":       # not by colour alone
                icon += f'{icon_svg("alert")}<span class="hide">{escape(ctx.label("warning"))}: </span>'
        change = f"{ctx.words(change)} · {ctx.words(remark)}" if ctx.words(change) and ctx.words(remark) else change or remark
        longest = max(longest, *map(len, ctx.plain(value).split()), len(ctx.plain(value)) * 0.6)
        tiles.append(f'<div><dt>{ctx.text(name)}</dt><dd class="num">{ctx.text(ctx.named(value, name))}</dd>'
                     + (f'<dd class="change {tone}">{icon}<span>{ctx.text(change)}</span></dd>' if ctx.words(change) else "") + "</div>")
    if not tiles:
        raise ctx.problem(f'has no value to show. Example: {SECTIONS["numbers"]}')
    # A long amount gets a smaller size, so that it stays on one line.
    size = " long" if longest > 11 else " mid" if longest > 7 else ""
    return f'<dl class="numbers n{len(tiles)}{size}">{"".join(tiles)}</dl>'


# The direction of a change, from its words. "Faster" and "better" are none: a time that falls is faster too.
_RISING = re.compile(
    r"^\s*(?:\(\s*)?\+|[↑▲⬆]|\b(?:up|more|higher|highest|rose|rise[ns]?|rising|gain\w*|grew|grow[ns]?|growth|increas\w*|above|over|doubled|tripled|added|plus|climb\w*|jump\w*"
    r"|más|subió|sube|aumento|aumentó|creció|hausse|augment\w*|mehr|höher|gestiegen|steigt|mais|subiu|cresceu|più|aumentat\w*|meer|gestegen|więcej|wzrost"
    r"|lebih (?:banyak|tinggi|besar|ramai)|naik|bertambah|meningkat|daha (?:çok|fazla|yüksek)|arttı|artış|yükseldi|tăng|cao hơn|nhiều hơn)\b"
    r"|بیشتر|افزایش|بالاتر|رشد|أكثر|ارتف|زيادة|أعلى|больше|выше|вырос|рост|多|増|增|上升|上がっ|बढ़|ज़्यादा|अधिक|늘|증가", re.IGNORECASE)
_FALLING = re.compile(
    r"^\s*(?:\(\s*)?[-−–‐‑]|^\s*\(\s*[$€£¥₹]?\s?\d[\d.,]*\s*[%٪]?\s*\)\s*$|[↓▼⬇]|\b(?:down|less|fewer|lower|lowest|below|under|behind|drop\w*|fell|fall\w*|decreas\w*|declin\w*|reduc\w*|cut|cuts|lost|loss|losses|shrank|shrunk|dip\w*|sank|halved|cheaper|shorter|minus|slump\w*|missing"
    r"|menos|bajó|baja|bajaron|cayó|caída|disminu\w*|moins|baiss\w*|diminu\w*|weniger|niedriger|gesunken|gefallen|sinkt|rückgang|caiu|queda|meno|calat\w*|calo|minder|gedaald|mniej|spad\w*"
    r"|kurang|berkurang\w*|menurun|merosot|turun|jatuh|lebih (?:rendah|sedikit|kecil|murah|pendek)|daha (?:az|düşük|ucuz)|düştü|düşüş|azaldı|más baj\w*|plus bas\w*|mais baix\w*|più bass\w*|giảm|thấp hơn|ít hơn)\b"
    r"|کمتر|کاهش|پایین|افت|ارزان|أقل|انخف|تراجع|هبط|نقص|меньше|ниже|упал|сниз|паден|少|減|减|下降|下が|घट|कम|गिर|줄|감소", re.IGNORECASE)


def _states(section):
    raw = section.take("states", "status", "tones")
    return {str(key).strip().casefold(): _tone(value) for key, value in raw.items()} if isinstance(raw, dict) else {}


_STATE_ICONS = {"good": "check", "warn": "clock", "bad": "alert"}


def _chip(text, tone, ctx):
    icon = icon_svg(_STATE_ICONS[tone]) if tone else ""
    return f'<span class="chip {tone}">{icon}{ctx.text(text)}</span>'


def _named(row, ctx):
    """The name of a row: its first cell with a word in it, because the first column may only count the rows."""
    return next((ctx.words(cell) for cell in row if any(char.isalpha() for char in ctx.words(cell))), "")


def _total_rows(rows, column, ctx):
    """The places of the rows that are sums of others, judged by their name and by the amounts in one column."""
    cells = [row[column] for row in rows]
    sign = decimal_sign(cells, ctx.language)
    return totals_among([_named(row, ctx) for row in rows], [ctx.read(cell, sign) for cell in cells])


def _total(section, columns, rows, ctx):
    """Add up the column that ``sum`` names, so that no author has to calculate, and write it like its cells."""
    asked, tax, paid = section.take("sum", "total"), section.take("tax", "taxes"), section.take("paid", "deposit")
    left_over = ctx.words(section.take("left"))       # what is still to pay, where the author has worked it out
    judged = section.take("counted")       # the bill reader has judged every line already, with more than its name and amount
    if not asked:
        if tax:
            ctx.warn('"tax" needs "sum" with the name of the column to add up, so the page shows no tax')
        return ""
    names = [ctx.words(name).casefold() for name in columns]
    if ctx.words(asked).casefold() not in names[1:]:
        ctx.warn(f'"sum" must name one of the columns {", ".join(map(ctx.words, columns[1:]))}')
        return ""
    place = names.index(ctx.words(asked).casefold())
    unit = re.sub(r"[()]", " ", ctx.words(columns[place]))
    sign = decimal_sign([row[place] for row in rows], ctx.language, unit)
    amounts, called = [ctx.read(row[place], sign) for row in rows], [_named(row, ctx) for row in rows]
    sums, odd = ([], None) if judged else subtotals(called, amounts)
    if odd is not None:
        ctx.warn(f'"{called[odd]}" is called a total, but {ctx.words(rows[odd][place])} is not the sum of the rows above it. Correct the amounts, or take that row out; until then the page adds no total')
        return ""
    counted = sum(number for index, number in enumerate(amounts) if index not in sums and number is not None)
    if len(rows) - 1 in sums and abs(counted - amounts[-1]) < 0.005:       # a second subtotal is not the total
        ctx.warn('the last row is itself a total; remove it, and "sum" adds the others up')
        return ""
    if sums:
        ctx.warn(", ".join(f'"{called[index]}"' for index in sums) + ' is itself a sum of other rows, so "sum" does not count it again', hint=True)
    lost = None if judged else lost_minus([name for index, name in enumerate(called) if index not in sums], [row[place] for index, row in enumerate(rows) if index not in sums],
                      [number for index, number in enumerate(amounts) if index not in sums], ctx.page_kind == "invoice")
    if lost is not None:
        lost = [index for index in range(len(rows)) if index not in sums][lost]
        amount = ctx.words(rows[lost][place])
        ctx.warn(f'"{called[lost]}" {amount} would be added to the total. Write it with a minus sign, such as "-{TAKEN_OFF.sub("", amount).strip(" ()")}", so that it is taken off; if it is a cost, give the row another name')
        return ""
    cells = [row[place] for index, row in enumerate(rows) if ctx.words(row[place]) and index not in sums and not re.match(rf"(?:{FREE.pattern}|{INCLUDED.pattern})\W*\Z", ctx.words(row[place]), re.IGNORECASE)]
    share = [index for index, row in enumerate(rows) if is_percent(ctx.words(row[place])) and is_discount(called[index])]
    if len(share) == 1 and not judged:
        others = [index for index in range(len(rows)) if index != share[0] and index not in sums and amounts[index] is not None]
        worth = write_like(round(sum(amounts[index] for index in others) * abs(amounts[share[0]] or 0) / 100, 2), [rows[index][place] for index in others], ctx.language, ctx.native, unit=unit)
        ctx.warn(f'"{called[share[0]]}" {ctx.words(rows[share[0]][place])} is no amount, so the total is left out. Write what it takes off, such as "-{worth}"')
        return ""
    mixed, sizes = units(cells)
    again = once_and_again(cells)
    if mixed or "%" in sizes or again:
        ctx.warn(f'the total of "{ctx.words(columns[place])}" is left out, because ' + ("some amounts are paid again and again, such as every month, and others are not" if again and not mixed else "percentages or different units do not add up"))
        return ""
    sign = decimal_sign(cells, ctx.language, unit)
    numbers = [ctx.read(cell, sign) for cell in cells]
    if not cells or None in numbers or any(MISSING.search(ctx.words(cell)) for cell in cells):
        ctx.warn(f'the total of "{ctx.words(columns[place])}" is missing, because not every row has one plain number there')
        return ""
    if not judged and ends_in_its_sum(numbers):
        if len(numbers) > 3:
            last = _named(rows[max(index for index, row in enumerate(rows) if ctx.words(row[place]) and index not in sums)], ctx)
            ctx.warn(f'the last amount, {ctx.words(cells[-1])}, is the sum of the others, so no second total is added. If "{last}" is their total, remove that row; if it is one more cost, move it up by one row')
            return ""
        ctx.warn(f'the last amount, {ctx.words(cells[-1])}, is as much as the others together. If it is their total, remove that row', hint=True)
    names, rates = _taxes(tax, rows, ctx) if tax else ((), ())
    lines = [(escape(ctx.label("total")), write_like(sum(numbers), cells, ctx.language, ctx.native, unit=unit))]
    amounts = [sum(numbers)]
    if rates:
        amounts, written = with_taxes(sum(numbers), rates, cells, ctx.language, ctx.native, unit)
        lines = list(zip([escape(ctx.label("subtotal")), *map(ctx.text, names), escape(ctx.label("total"))], written))
    whole = len(lines) - 1
    if not ctx.total and judged != "option":       # nobody pays option A and option B
        ctx.total, ctx.summed = lines[-1][1], (amounts[-1], bool(rates))
    settled = _settled(paid, sign, ctx) if paid else []
    strange = [f"{name}: {amount}".strip(" :") for name, amount, _ in settled if another_money(amount, under_heading(cells, unit))]
    end = len(lines) - 1
    if strange:       # €100 cannot be taken off $500, so it is named and nothing is worked out
        if not judged and not left_over:
            ctx.warn(f'"{strange[0]}" has another currency or unit than "{ctx.words(columns[place])}", so the page does not take it off. Write in "paid" what it is worth there')
        lines += [(ctx.text(name), amount) for name, amount, _ in settled] + [(escape(ctx.label("due")), left_over)] * bool(left_over)
        ctx.due = left_over
    elif settled:       # what came in already is taken off behind the tax
        cents = _CENTS.search(" ".join(plain_digits(amount) for _, amount in lines))
        settled = [(name, _evenly([amount], 0, cents[1])[0], number) for name, amount, number in settled] if cents else settled
        left = round(amounts[-1] - sum(number for _, _, number in settled), 6)
        left = write_like(left, cells, ctx.language, ctx.native, places=0 if left == int(left) and not cents else 2 if round(left, 2) == left else 3, unit=unit)
        lines += [*((ctx.text(name), f"−{amount}") for name, amount, _ in settled), (escape(ctx.label("due")), left)]
        ctx.due = left
    if not strange or left_over:
        end = len(lines) - 1
    blank = "".join("<td></td>" for _ in columns[place + 1:])
    span = f' colspan="{place}"' if place > 1 else ""
    return '<tfoot role="rowgroup">' + "".join(
        f'<tr role="row"{"" if index == end else " class=mid" if index == whole else " class=part"}><th scope="row" role="rowheader"{span}>{name}</th>'
        f'<td role="cell" class="r">{ctx.text(amount)}</td>{blank}</tr>' for index, (name, amount) in enumerate(lines)) + "</tfoot>"


_CENTS = re.compile(r"\d([.,٫])\d\d(?!\d|[.,٬٫]\d)")       # but not in ₹3,31,200


def _evenly(row, place, sign):
    """A row whose amount shows its cents, because others of the same sum do, with a real minus before what is taken off."""
    cell = row[place]
    if not isinstance(cell, str) or not is_money(cell):
        return row
    plain = plain_digits(cell)
    number, places = parse_number(plain, sign)
    if sign and number is not None and places < 2 and abs(number) == float(re.sub(r"\D", "", plain)) / 10 ** places:       # but not "2 million"
        last = max(index for index, char in enumerate(plain) if char.isdecimal())
        zero = chr(ord(cell[last]) - int(plain[last]))
        cell = cell[:last + 1] + ("" if places else sign) + zero * (2 - places) + cell[last + 1:]
    return [*row[:place], re.sub(rf"\A\s*-(?=[\d{CURRENCY}])", "−", cell), *row[place + 1:]]


def _settled(paid, sign, ctx):
    """Read "paid": [["Deposit", "$300"]] as (name, amount, number)."""
    rows = []
    for row in paid if isinstance(paid, list) and paid and all(isinstance(row, list) for row in paid) else [paid]:
        name, amount = row if isinstance(row, list) and len(row) == 2 else ("", None)
        number = ctx.read(amount, sign) if amount is not None else None
        if not number:
            ctx.warn('"paid" needs a list of names and amounts, such as [["Deposit", "$300"]], so the page does not take it off')
            return []
        rows.append((name, ctx.words(amount).strip(" -−"), abs(number)))
    return rows


_RATE = re.compile(r"([-+]?\d+(?:[.,٫]\d+)?)\s*[%٪]|[%٪]\s*(\d+(?:[.,٫]\d+)?)")


def _taxes(given, rows, ctx):
    """Read "VAT 20%", or a list of such taxes, as their names and their rates in percent."""
    names, rates = [], []
    for tax in given if isinstance(given, list) else [given]:
        name = ctx.words(tax) if isinstance(tax, (str, int, float)) else ""
        if INCLUDED.search(name):
            ctx.warn(f'"tax" says "{name}", so the page adds no tax. Say it in "note" instead')
            continue
        found = _RATE.findall(plain_digits(name).replace("−", "-"))
        plain = re.sub(r"[^\w\s]|\d", " ", name).split()
        if len(found) != 1 or not plain:
            ctx.warn('"tax" needs the name of the tax and its percentage, such as "VAT 20%", so the page shows no tax. Where the prices include it already, say so in "note" instead')
            return (), ()
        row = next((row for row in rows if re.match(rf"\W*{re.escape(plain[0])}(?!\w)", ctx.words(row[0]), re.IGNORECASE)), None)
        if row:
            ctx.warn(f'"{ctx.plain(row[0])}" is a row of the table already, so "tax" is left out; keep one of the two')
            return (), ()
        names.append(name)
        rates.append(float("".join(found[0]).replace(",", ".").replace("٫", ".")))
    return names, rates


def _rows_of_objects(columns, rows, ctx):
    """Turn rows written as objects into lists. A key counts whatever its capitals, and also a column's "key"."""
    folded = [{str(key).strip().casefold(): value for key, value in row.items()} for row in rows]
    found = list(dict.fromkeys(key for row in folded for key in row))
    if not isinstance(columns, list) or not columns:
        columns = list(dict.fromkeys(str(key).strip() for row in rows for key in row))
    places = []
    for column in columns:
        names = [ctx.words(column).casefold()]
        if isinstance(column, dict):
            names = [str(column.get(key)).strip().casefold() for key in ("key", "id", "field") if column.get(key)] + names
        place = next((name for name in names if name in found), None)
        if place is None:
            raise ctx.problem(f'has the column "{ctx.words(column) or names[0]}", but no row has that key. The rows have {", ".join(found)}')
        places.append(place)
    lost = [key for key in found if key not in places]
    if lost:
        ctx.warn(f'the rows also have "{", ".join(lost)}", which is not one of the columns, so it is not shown', hint=True)
    return columns, [[row.get(place, "") for place in places] for row in folded]


def _table(section, ctx):
    columns = section.take("columns", "headers", "head")
    rows = section.take("rows", "items", "data")
    if isinstance(rows, list) and rows and all(isinstance(row, dict) for row in rows):
        columns, rows = _rows_of_objects(columns, rows, ctx)
    if not isinstance(columns, list) or not columns or not isinstance(rows, list) or not rows:
        raise ctx.problem(f'needs "columns" and "rows". Example: {SECTIONS["table"]}')
    columns = [ctx.words(column) or str(column.get("key", "")) if isinstance(column, dict) else column for column in columns]
    width = len(columns)
    for index, row in enumerate(rows):
        if not isinstance(row, list):
            raise ctx.problem(f'row {index + 1} must be a list with {width} values')
        if len(row) > width:
            raise ctx.problem(f'row {index + 1} has {len(row)} values for {width} columns')
    groups = {index for index, row in enumerate(rows) if len(row) == 1 < width}       # a row of one cell is a heading for the rows below it
    rows = [row + [""] * (width - len(row)) for row in rows]
    states = _states(section)
    numeric = []
    for column in range(width):
        cells = [row[column] for row in rows if not isinstance(row[column], dict) and ctx.words(row[column])]
        looks = [cell for cell in cells if not isinstance(cell, bool) and read_number(cell) is not None
                 and len(re.sub(r"[\d.,٬٫%٪$£€¥₹\s+−-]", "", ctx.words(cell))) <= 5
                 and not re.search(r"\d\s*[:/–]\s*\d|\d-\d", ctx.words(cell)) and not _MONTH.search(ctx.words(cell))]
        numeric.append(column > 0 and bool(cells) and len(looks) >= 0.6 * len(cells))
    bar_name = section.get("bar")
    bar = next((index for index, name in enumerate(columns) if bar_name and ctx.words(name).casefold() == ctx.words(bar_name).casefold()), None)
    if bar_name and bar is None:
        ctx.warn(f'"bar" names the column "{bar_name}", which is not one of the columns')
    lengths = {}
    if bar is not None:
        cells = [row[bar] for row in rows]
        sign = decimal_sign(cells, ctx.language)
        lengths = {index: ctx.read(cell, sign) for index, cell in enumerate(cells)}
        if units(cells)[0] or any((length or 0) < 0 for length in lengths.values()):
            ctx.warn(f'"bar" is left out, because "{bar_name}" has negative numbers or different units')
            bar = None
        elif any(length is None and re.search(r"\d", plain_digits(ctx.words(cells[index]))) for index, length in lengths.items()):
            ctx.warn(f'"bar" is left out, because not every value of "{bar_name}" is one plain number')
            bar = None
    # A total next to its parts would make every other bar short.
    whole = _total_rows(rows, bar, ctx) if bar is not None else ()
    top = max([length or 0 for index, length in lengths.items() if index not in whole] or [0]) if bar is not None else 0
    # Whole numbers from 1900 to 2100 are written like years, unless other numbers of the column show that they are amounts.
    amounts = {index for index in range(width) for row in rows if isinstance(row[index], (int, float)) and not isinstance(row[index], bool)
               and not (isinstance(row[index], int) and 1900 <= row[index] <= 2100)}
    # A first column of nothing but such numbers holds years, also those before 1900.
    if all(isinstance(row[0], int) and not isinstance(row[0], bool) and 1000 <= row[0] <= 2100 for row in rows):
        amounts.discard(0)
        rows = [[ctx.digits(str(row[0])), *row[1:]] for row in rows]
    # Where the first column only counts the rows, the next one names them.
    counts = all(re.fullmatch(r"\W*\d{1,4}\W*", plain_digits(ctx.words(row[0]))) for row in rows)
    head_at = 1 if counts and width > 2 and not numeric[1] and all(isinstance(row[1], str) and row[1].strip() for row in rows) else 0
    foot = _total(section, columns, rows, ctx)
    if foot:
        place = [ctx.words(name).casefold() for name in columns].index(ctx.words(section.get("sum", "total")).casefold())
        cents = _CENTS.search(plain_digits(re.sub(r"<[^>]*>", " ", foot)))
        rows = [_evenly(row, place, cents[1] if cents else "") for row in rows]
    if states and ctx.done is None:
        good = [next((ctx.words(cell) for cell in row if states.get(ctx.words(cell).casefold()) == "good"), "") for row in rows]
        word = next(filter(None, good), "") or next((name for name, tone in (section.get("states") or {}).items() if _tone(tone) == "good"), "")
        jobs = len(rows) - len(groups)       # a heading between the rows is no job
        ctx.done = (sum(map(bool, good)), jobs, str(word)) if word and jobs > 1 else None
    names = [ctx.text(name) for name in columns]
    plain = [escape(ctx.plain(name), quote=True) for name in columns]
    body, stacked = [], width > 3 and any(names)
    for number, row in enumerate(rows):
        cells = []
        if number in groups:
            body.append(f'<tr role="row" class="group"><th scope="rowgroup" role="rowheader" colspan="{width}">{ctx.text(row[0])}</th></tr>')
            continue
        for index, cell in enumerate(row):
            css = ' class="r"' if numeric[index] else ""
            cell = ctx.named(ctx.named(cell, columns[index]), row[0] if index else "")
            if isinstance(cell, dict):
                state = ctx.node(cell, f"{ctx.place} cell")
                content = _chip(state.take("text", "label", "value", default=""), _tone(state.take("state", "tone", "status", default="")), ctx)
            elif index and ctx.words(cell).casefold() in states:
                content = _chip(cell, states[ctx.words(cell).casefold()], ctx)
            else:
                content = ctx.text(ctx.given(cell) if index in amounts and isinstance(cell, int) and not isinstance(cell, bool) else cell)
            if index == bar and top and number not in whole:
                content += f'<span class="meter" style="width:{(lengths[number] or 0) / top * 100:.1f}%"></span>'
            if stacked and "<" in content:       # one box, for on a phone the cell is a row with the name of its column
                content = f"<div>{content}</div>"
            if index == head_at and foot and not stacked:       # "3 x $200" stands beside the amount it makes, as on a printed bill
                content = re.sub(r"\A(.*\S) \(([^()]*\u00a0×\u00a0[^()]*?)(?:, ([^()]*))?\)\Z", lambda found: f'<span class="work"><span>{found[1]}{f" ({found[3]})" if found[3] else ""}</span> <span class="calc">{found[2]}</span></span>', content)
            if index == head_at:
                cells.append(f'<th scope="row" role="rowheader">{content}</th>')
            else:
                cells.append(f'<td role="cell" data-label="{plain[index]}"{css}>{content}</td>')
        body.append(f'<tr role="row">{"".join(cells)}</tr>')
    head = "".join(f'<th scope="col" role="columnheader"{" class=r" if numeric[index] else ""}>{name}</th>' for index, name in enumerate(names))
    head = f'<thead role="rowgroup"><tr role="row">{head}</tr></thead>' if any(names) else ""
    css = " ".join(filter(None, ("stack" if stacked else "", "summed" if foot else "")))
    stack = f' class="{css}"' if css else ""
    note = section.get("note")
    return (f'<div class="tablewrap"><table role="table"{stack}>{head}'
            f'<tbody role="rowgroup">{"".join(body)}</tbody>{foot}</table></div>' + (f'<p class="cap">{ctx.text(note)}</p>' if note else ""))


_MONTH = re.compile(r"\b(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec|ene|abr|ago|dic|fév|avr|mai|juin|juil|août|déc|okt|dez|mei|ogos|dis)[a-zéû]*\b"
                    r"|فروردین|اردیبهشت|خرداد|تیر|مرداد|شهریور|مهر|آبان|آذر|دی|بهمن|اسفند|يناير|فبراير|مارس|أبريل|مايو|يونيو|يوليو|أغسطس|سبتمبر|أكتوبر|نوفمبر|ديسمبر|月|日", re.IGNORECASE)
YES = {"yes", "true", "✓", "✔", "✅", "بله", "دارد", "نعم", "sí", "si", "oui", "ja", "sim", "ya", "evet", "да", "有", "是", "हाँ"}
NO = {"no", "false", "✗", "✕", "✖", "❌", "x", "خیر", "ندارد", "لا", "non", "nein", "não", "tidak", "hayır", "нет", "没有", "否", "नहीं"}


def _phone_width(rows, chosen, ctx):
    """The width in rem that a comparison needs as a table, so that no word is cut off and no cell takes more than three lines."""
    sizes = []
    for cells in zip(*rows):
        words = [unescape(re.sub(r"<svg.*?</svg>|<[^>]+>", "", cell)) for cell in cells]
        sizes.append(max(max(longest_word(cell), _ems(cell) / 3) for cell in words))
    if chosen is not None:
        sizes[chosen + 1] = max(sizes[chosen + 1], 0.9 * longest_word(ctx.label("pick")) + 0.6)
    return 0.95 * sum(sizes) + 0.7 * len(sizes)


def _compare(section, ctx):
    columns = section.take("columns", "options", "headers")
    rows = section.take("rows", "items")
    if not isinstance(columns, list) or not isinstance(rows, list) or not rows:
        raise ctx.problem(f'needs "columns" and "rows". Example: {SECTIONS["compare"]}')
    columns = [ctx.words(column) for column in columns]
    longest = max(len(row) for row in rows if isinstance(row, list)) if any(isinstance(row, list) for row in rows) else 0
    if longest == len(columns):       # the first column has its own name
        corner, columns = columns[0], columns[1:]
    else:
        corner = ""
    pick = ctx.words(section.take("pick", "winner", "recommended", default=""))
    chosen = next((index for index, name in enumerate(columns) if pick and name.casefold() == pick.casefold()), None)
    if pick and chosen is None:
        ctx.warn(f'"pick" is "{pick}", which is not one of the options {", ".join(columns)}')
    names, plain = [ctx.text(name) for name in columns], [escape(ctx.plain(name), quote=True) for name in columns]
    head = "".join(
        f'<th scope="col" role="columnheader"{" class=pick" if index == chosen else ""}>'
        + (f'<span class="tag">{escape(ctx.label("pick"))}</span>' if index == chosen else "") + f"{name}</th>"
        for index, name in enumerate(names))
    body, shown = [], [[ctx.text(corner), *names]]
    for number, row in enumerate(rows):
        if not isinstance(row, list) or len(row) != len(columns) + 1:
            raise ctx.problem(f'row {number + 1} needs a name and {len(columns)} values')
        cells = [ctx.text(row[0])]
        for index, cell in enumerate(row[1:]):
            word = cell if isinstance(cell, bool) else ctx.words(cell).strip().casefold()
            if word is True or word in YES:
                content = f'<span class="yes">{icon_svg("check")}<span class="hide">{escape(ctx.label("yes"))}</span></span>'
            elif word is False or word in NO:
                content = f'<span class="no">{icon_svg("cross")}<span class="hide">{escape(ctx.label("no"))}</span></span>'
            else:
                content = re.sub(r"(?<=\d) (?=[^\W\d_]{1,5}\Z)", "\u00a0", ctx.text(ctx.named(cell, row[0])))        # "35 min" stays on one line
            cells.append(content)
        shown.append(cells)
        values = "".join(f'<td role="cell" data-label="{plain[index]}"{" class=pick" if index == chosen else ""}>' + (f"<div>{cell}</div>" if "<" in cell else cell) + "</td>"
                         for index, cell in enumerate(cells[1:]))
        body.append(f'<tr role="row"{" class=whole" if is_total(ctx.plain(row[0])) else ""}><th scope="row" role="rowheader">{cells[0]}</th>{values}</tr>')
    ctx.phone_width = max(ctx.phone_width, _phone_width(shown, chosen, ctx))
    verdict = section.take("verdict", "reason")
    # On a phone every row is a block of its own, so there the option to take is named above them.
    chosen = f' data-pick="{escape(ctx.label("pick"))}: {plain[chosen]}"' if chosen is not None else ""
    return (f'<div class="tablewrap" tabindex="0" role="group" aria-label="{escape(ctx.plain(section.get("title")) or ctx.label("pick"), quote=True)}"{chosen}>'
            f'<table class="versus" role="table"><thead role="rowgroup"><tr role="row"><th scope="col" role="columnheader">{ctx.text(corner) or "<span class=hide>·</span>"}</th>{head}</tr></thead>'
            f'<tbody role="rowgroup">{"".join(body)}</tbody></table></div>' + (f'<p class="verdict">{ctx.text(verdict)}</p>' if verdict else ""))


def _points(section, ctx):
    items = _items(section, ctx, "points")
    icon = str(section.get("icon") or "")
    return _bullets(items, ctx, icon if icon in ICONS else "")


_BOX = re.compile(r"\s*(?:[-*]\s+)?\[([ xX✓✔]?)\]\s+(?=\S)")


def _checklist(section, ctx):
    rows = []
    for index, item in enumerate(_items(section, ctx, "tasks", "ingredients")):
        node = _node(item, ctx, index, "title", "text")
        body, done = _body(node), node.take("done", "checked", "ticked", default=False)
        for name in ("title", "text"):
            box = _BOX.match(node[name]) if isinstance(node.get(name), str) else None
            if box:
                node[name], done = node[name][box.end():], done or box[1].strip() != ""
        body = _body(node)
        rows.append(f'<li><label><input type="checkbox"{" checked" if done is True or str(done).lower() in ("yes", "true", "1") else ""}><span>{ctx.text(_title(node) or body)}'
                    + (f"<small>{ctx.text(body)}</small>" if body and _title(node) else "") + "</span></label></li>")
    return f'<ul class="checks">{"".join(rows)}</ul>'


_CALL_NAME = re.compile(
    PHONE_NAME.pattern.replace("|fax", "") + r"|telep|telp|(?<!\w)mobil(?!it|iar|iér|heim|i[sz])|(?<!\w)(?:tél|tlfn?|tfno|cell|gsm|mob|моб|тел|τηλ|κιν|sđt|đt|hotline)(?!\w)|τηλέφ|κινητ|móvil|telem|cellul|\b(?:call|text|ring|sms|signal|viber)\b|contact (?:no|number)|rufnummer|festnetz"
    r"|điện thoại|همراه|تماس|واتس|موبا|موبي|تلیف|تليف|تلفون|حمول|मोबाइल|व्हाट्सएप|手机|手機|携帯|휴대폰|핸드폰|연락처", re.IGNORECASE)
# These numbers may look like one, but nobody can call them.
NO_CALL = re.compile(
    r"acc(?:oun)?t|akaun|rekening|konto|cuenta|compte|conta\b|hesap|tài khoản|\bstk\b|sch[eè]t|bank|iban|bic|swift|sort code|card|kart|carte|tarjeta"
    r"|tax|steuer|vat\b|ust\b|mwst|gst|sst|npwp|cukai|pajak|impuesto|fiscal|vergi|mã số|\b(?:tin|tfn|routing|αφμ|bca|bri|bni|mandiri|maybank|cimb|iva|nif|nie|cif|cuit|cnpj|cpf|rfc|ruc|abn|acn|ein|bsn|btw|nip|regon|krs|tva|hrb|nib|nit|mst|kbo|bce|nr|no|инн|кпп|огрн|бик)\b"
    r"|regist|company|firmen|onderneming|entreprise|charity|siret|siren|kvk|licen|permit|post|zip|plz|\bpin\b|code|\bid\b|passport|passwor|kennwort|contraseña|mot de passe|sandi|wi-?fi|customer|kunde|client|member|order|invoice|rechnung|reference|ref\b|serial|isbn|issn|imei|tracking|parcel"
    r"|حساب|شبا|کارت|بطاق|کد|رمز|پستی|بريد|ملی|ثبت|سجل|مالیات|ضريب|账号|帳號|账户|口座|税|邮编|郵便|郵遞|卡号|계좌|사업자|우편|खाता|счет|счёт|индекс", re.IGNORECASE)
_FAX = re.compile(r"\w*fax\w*|\w*faks\w*|facs[ií]mil\w*|факс|φαξ|فاكس|فکس|فاکس|نمابر|دورنگار|פקס|फ़ैक्स|फैक्स|传真|傳真|ファックス|ファクス|팩스", re.IGNORECASE)
_TIME = r"(?:(?:[01]?\d|2[0-4])[.:][0-5]\d|(?:[01]\d|2[0-4])[0-5]\d|[01]?\d|2[0-4])"
_HOURS = re.compile(rf"{_TIME}\s*[-–]\s*{_TIME}(?:[\s/]*{_TIME}\s*[-–]\s*{_TIME})?")
# 05.03.2026, 2026-03-05, "01.08. - " and 18.30-20.00 anywhere in a value
_DATED = re.compile(r"(?<!\d)(?:[0-2]?\d|3[01])[./-](?:0?[1-9]|1[0-2])[./-](?:19|20)\d\d(?!\d)|(?<!\d)(?:19|20)\d\d-\d\d-\d\d(?!\d)|(?<!\d)\d\d?\.\d\d?\.\s*-|(?<!\d)\d\d?\.[0-5]\d\s*-\s*\d\d?\.[0-5]\d(?!\d)")


def _one_number(text):
    """The one phone number in a text, without the hours or the extension behind it: "020 7946 0123 (9-5)". Empty when there are two, or none."""
    number = re.sub(r"(?<=\d)\s*\([\d\s:./–-]+\)\s*\Z", "", text)
    if not _PHONE.match(number):
        return ""
    plus = number.lstrip()[:1] == "+"
    parts = [re.sub(r"\D", "", part) for part in number.split("/")]
    if len(parts) > 1:       # 030/12 34 56 is one number, with its area code; 555 0100 / 555 0101 and 030 1234567 / 68 are two
        area, own = "".join(parts[:-1]), parts[-1]
        if len(parts) > (3 if plus else 2) or len(area) > (8 if plus else 6) or len(own) < 4 or area[:1] != "0" and not plus and len(area) >= len(own) - 1:
            return ""
    parts = [re.sub(r"\D", "", part) for part in re.split(r"\s+-\s+", number)]
    if len(parts) > 1:       # so is (555) 123 - 4567, but not 555 0100 - 555 0101 and 030 1234567 - 68
        last, before = parts[-1], parts[-2]
        if sum(map(len, parts)) > 15 or len(parts) == 2 and min(map(len, parts)) > 5 or len(last) in (1, 2) and len(before) > 5 and 0 < int(last) - int(before[-len(last):]) < 10:
            return ""
    return number


def _calls(name, value, ctx):
    """Say whether a value is one phone number: with its country code or, in a contact section, by its name or its look.

    A number that begins with 0 or an open bracket is taken for one unless its name says something else, such as an account.
    """
    plain = _one_number(plain_digits(value).strip())
    count = sum(map(str.isdigit, plain))
    if not plain or _DATED.search(plain) or re.fullmatch(r"(?:\d\d?[.-](?:0?[1-9]|1[0-2])|(?:0?[1-9]|1[0-2])[.-][0-3]?\d)[.-]\d\d", plain) or _FAX.search(name) and not _CALL_NAME.search(_FAX.sub("", name)):
        return False
    if plain[:1] == "+":       # "+10.000" clients are no number to call
        return count >= 8 and not (count < 10 and ctx.kind != "contact" and re.fullmatch(r"\+\d{1,3}(?:[ .\u00a0]\d{3})+", plain) and not _CALL_NAME.search(name))
    if ctx.kind != "contact" or not 6 <= count <= 15 or _HOURS.fullmatch(plain):
        return False
    american = re.fullmatch(r"(?:1[ .-])?(?:\(?\d{3}\)?[ .-])?\d{3}[ .-]\d{4}", plain)
    return bool(_CALL_NAME.search(name)) or bool(plain[:1] in "0(" and count >= 9 or american) and not NO_CALL.search(name)


def way_to_reach(name, value):
    """The number or address in a line such as "Phone: 030 1234567 (after 5 pm)", or "" when it is no way to reach anybody."""
    for text in (value.strip(), re.split(r"(?<=\S)\s*[(,،;]|\s[–—-]\s|\s*/\s*(?=[\d+(])|\s+(?:ext|x|extension|داخلی)\b", value.strip(), maxsplit=1)[0]):       # one of two numbers, and one without its extension
        if _EMAIL.match(text) or re.fullmatch(rf"(?:https?://|www\.)[^\s/]+\.\S+|{BARE_SITE}", text) or _calls(name, text, SimpleNamespace(kind="contact")):
            return text
    return ""


def _pairs(section, ctx, items):
    rows = []
    for index, item in enumerate(items):
        if isinstance(item, str) and item.strip():       # "Phone: 030 1234567", or an address without a name
            named = re.match(r"\s*([^:：\n]{1,40})(?::\s+(?=\S)|：\s*(?=\S)|[:：]\s*\Z)", item)
            item = [named[1], item[named.end():]] if named else ["", item]
        node = _node(item, ctx, index, "label", "value")
        value, more = node.take("value", "answer", default=""), node.take("text", "description", default="")
        link = node.take("link", "href", "url")
        value, more = (value, more) if ctx.words(value) else (more, "")
        shown = ctx.text(value)
        address, name = ctx.words(link or value), node.take("label", "title", "name", default="")
        if link or _EMAIL.match(address) or re.fullmatch(rf"(?:https?://|www\.)[^\s/]+\.\S+|{BARE_SITE}", address) or _calls(ctx.plain(name), address, ctx):
            shown = f'<a href="{escape(ctx.link(address), quote=True)}">{ctx.inside_link(value)}</a>'
        if ctx.words(more):
            shown += "<br>" + ctx.text(more)
        rows.append(f'<div><dt>{ctx.text(name)}</dt><dd>{shown}</dd></div>' if ctx.words(name) else f'<div><dd>{shown}</dd></div>')
        if not ctx.words(value):
            ctx.warn(f'"{ctx.plain(name) or f"item {index + 1}"}" has no value; fill it in, write [what is missing], or delete the line')
    return "".join(rows)


def _facts(section, ctx):
    items = _items(section, ctx, "facts")
    rows = _pairs(section, ctx, items)
    # On a notice, four short facts and more stand in two columns, and on paper two do as well, so that it stays on one sheet.
    plain = [unescape(re.sub(r"<[^>]+>", "", part)) for part in re.findall(r"<d[td]>(.*?)</d[td]>", rows.replace("<br>", " "), re.DOTALL)]
    short = ctx.page_kind in ("notice", "invitation") and len(items) > 1 and max(map(len, plain), default=99) <= 30
    return f'<dl class="facts{" pair" if short and len(items) > 3 and ctx.page_kind == "notice" else " later" if short else ""}">{rows}</dl>'


def reach_lines(page, ctx):
    """The ways to reach a person, in one row below the name on a page about a person."""
    items = page.take("contact")
    if not items:
        return ""
    before, ctx.kind = ctx.kind, "contact"
    node = ctx.node({"items": items}, "page")
    rows = _pairs(node, ctx, _items(node, ctx, "facts"))
    ctx.kind = before
    return f'<dl class="reach">{rows}</dl>'


def _empty(ctx, needs):
    ctx.warn(f"has nothing to show, because it has no {needs}. Fill it in, or delete the section. Example: {SECTIONS[ctx.kind]}")


def _text(section, ctx):
    picture = section.take("picture", "image", "photo", "art")
    words = ctx.paragraphs(section.take("text", "body", "paragraphs", default="")) + _bullets(section.take("points", "items"), ctx) + ctx.button(section.take("button", "buttons"), " quiet")
    if not words and not picture:
        _empty(ctx, '"text"')
    body = f'<div class="text">{words}</div>'
    if not picture:
        return body
    drawn = ctx.picture(picture, alt=section.get("title"))
    caption = section.get("caption")
    figure = f'<figure>{drawn}' + (f'<figcaption class="cap">{ctx.text(caption)}</figcaption>' if caption else "") + "</figure>"
    return f'<div class="two">{body}{figure}</div>'


def _cycle_geometry(count):
    """Places on an ellipse for the nodes of a cycle, and one arrow from each to the next."""
    from math import cos, pi, sin

    places = [(50 + 33 * sin(2 * pi * index / count), 50 - 37 * cos(2 * pi * index / count)) for index in range(count)]
    if count == 4:
        places = [(50, 13), (82, 50), (50, 87), (18, 50)]
    if count == 5:       # wider apart below, and every arrow ends before the next box
        return [(50, 12), (82, 40), (73, 85), (27, 85), (18, 40)], [
            (69, 14, 80, 25, 0), (82.5, 55, 78, 70, 0), (54.5, 88, 45.5, 88, 0), (22, 70, 17.5, 55, 0), (20, 25, 31, 14, 0)]
    if count == 6:       # narrower boxes, two above and two below
        return [(30, 13), (70, 13), (85, 50), (70, 87), (30, 87), (15, 50)], [
            (46, 9, 54, 9, 0), (79, 27, 84.5, 36, 0), (84.5, 64, 79, 73, 0), (54, 91, 46, 91, 0), (21, 73, 15.5, 64, 0), (15.5, 36, 21, 27, 0)]
    arrows = []
    for index in range(count):
        start, end = 2 * pi * index / count, 2 * pi * (index + 1) / count
        room = (end - start) * (0.32 if count == 3 else 0.36)
        first, last = start + room, end - room
        at = lambda angle: (50 + 33.5 * sin(angle), 50 - 37.5 * cos(angle))
        (x1, y1), (x2, y2) = at(first), at(last)
        arrows.append((x1, y1, x2, y2, last))
    return places, arrows


def _fits_in_a_row(items, ctx):
    """Up to five steps stand side by side, as long as no word of a title is wider than its box; others run down the page."""
    titles = [ctx.plain(next((item[key] for key in ("title", "name", "label", "heading") if item.get(key)), "") if isinstance(item, dict)
                        else item[0] if isinstance(item, list) and item else item) for item in items]
    longest = max((len(word) for title in titles for word in re.split(r"[\s/-]+", title) if not any(ord(char) > 0x2E80 for char in word)), default=0)
    return longest <= {1: 40, 2: 26, 3: 16, 4: 11, 5: 8}.get(len(items), -1) and not (_cautious(items) and len(items) > 3)       # a warning needs a third of the page


def _diagram(section, ctx):
    items = _items(section, ctx, "steps", "nodes")
    shape = str(section.get("shape") or "line").strip().lower()
    cycle = shape in ("cycle", "circle", "loop", "round") and 3 <= len(items) <= 6
    if shape in ("cycle", "circle", "loop", "round") and not cycle:
        ctx.warn("a cycle needs 3 to 6 items, so the page shows a line")
    around = cycle and not (_cautious(items) and len(items) > 4)       # five steps with a warning would lie on each other
    places, arrows = _cycle_geometry(len(items)) if around else ([], [])
    rows, first = [], ""
    for index, item in enumerate(items):
        node = _node(item, ctx, index, "title", "text")
        style = ""
        if around:
            x, y = places[index]
            style = f' style="--x:{100 - x if ctx.rtl else x:.1f}%;--y:{y:.1f}%"'
        first = first or ctx.plain(_title(node))
        rows.append(f'<li{style}><div class="node"><span class="n">{ctx.show(index + 1)}</span>'
                    f'{_heading(_unnumbered(_title(node), index), ctx)}{ctx.paragraphs(_body(node))}{_caution(node, ctx)}</div></li>')
    # On a phone, and for a screen reader, the last row says that it starts again.
    again = f'<li class="again"><p><span aria-hidden="true">↻</span> {ctx.show(1)}. {escape(first)}</p></li>' if cycle and first else ""
    if not around:
        return f'<ol class="flow{" line" if _fits_in_a_row(items, ctx) else ""}" role="list">{"".join(rows)}{again}</ol>'
    drawn = []
    for x1, y1, x2, y2, _ in arrows:
        if ctx.rtl:
            x1, x2 = 100 - x1, 100 - x2
        # The box is 16 by 10, so one unit of height is 0.625 of a unit of width.
        drawn.append(f'<path d="M{x1 * 1.6:.1f} {y1:.1f}A53.6 37.500 0 0 {0 if ctx.rtl else 1} {x2 * 1.6:.1f} {y2:.1f}" marker-end="url(#tip.{ctx.section_id})"/>')
    core = section.take("picture", "center", "art")
    middle = f'<li class="core" role="presentation">{ctx.picture(core)}</li>' if core else ""
    return (f'<ol class="flow cycle{" six" if len(items) == 6 else ""}" role="list">'
            '<li class="arrows" role="presentation"><svg viewBox="0 0 160 100" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1" stroke-linecap="round">'
            f'<defs><marker id="tip.{ctx.section_id}" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M1 1 8 5 1 9" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>'
            f'{"".join(drawn)}</svg></li>{middle}{"".join(rows)}{again}</ol>')


def _big(section, ctx):
    value = section.take("value", "number", default="") or section.get("title")
    if not ctx.words(value):
        _empty(ctx, '"value"')
    return (f'<div class="big"><div class="num">{ctx.text(value)}</div>'
            f'{ctx.paragraphs(section.take("text", "description", default=""))}</div>')


_NOTE_ICONS = {"": "info", "good": "check", "warn": "alert", "bad": "alert"}


def _note(section, ctx):
    tone = _tone(section.take("tone", "state", "kind", default=""))
    title = section.get("title")
    spoken = f'<span class="hide">{escape(ctx.label("warning"))}: </span>' if tone in ("warn", "bad") else ""
    words = ctx.paragraphs(section.take("text", "description", "body", default="")) + _bullets(section.take("points", "items"), ctx, "arrow-right") + ctx.button(section.take("button", "buttons"), " quiet")
    if not words and not title:
        _empty(ctx, '"text"')
    return f'<div class="note {tone}">{icon_svg(_NOTE_ICONS[tone])}<div>{spoken}' + (ctx.title("h2", title) if title else "") + words + "</div></div>"


def _quote(section, ctx):
    items = section.get("items")
    quotes = [ctx.node(item if isinstance(item, dict) else {"text": item}, ctx.place) for item in items if item] if isinstance(items, list) and items else [section]
    figures = []
    for node in quotes:
        name, role = node.take("name", "author", "who", default=""), node.take("role", "from", default="")
        text = ctx.words(node.take("text", "quote", default="")).strip("\"“”«»„")
        if not text:
            _empty(ctx, '"text"')
        marks = {"fa": "«»", "ar": "«»", "fr": "«»", "ru": "«»", "de": "„“", "ja": "「」", "zh": "“”"}.get(ctx.language.split("-")[0], "“”")
        figures.append(f'<figure class="quote"><blockquote>{marks[0]}{ctx.text(text)}{marks[1]}</blockquote>'
                       + (f'<figcaption>{ctx.face(name, node.take("picture", "photo")) if name else ""}<span>{f"<b>{ctx.text(name)}</b>" if name else ""}{ctx.text(role)}</span></figcaption>' if name or role else "") + "</figure>")
    return figures[0] if len(figures) == 1 else f'<div class="cards">{"".join(figures)}</div>'


def _questions(section, ctx):
    rows = []
    for index, item in enumerate(_items(section, ctx, "questions", "faq")):
        node = _node(item, ctx, index, "question", "answer")
        question, answer = _unnumbered(node.take("question", "title", "q", default=""), index), node.take("answer", "text", "a", default="")
        if not ctx.words(answer):
            ctx.warn(f'item {index + 1}, "{ctx.plain(question)[:60]}", has no "answer"')
        rows.append(f'<details{" open" if index == 0 else ""}><summary><span>{ctx.text(question)}</span></summary>'
                    f'<div>{ctx.paragraphs(answer)}</div></details>')
    return f'<div class="faq">{"".join(rows)}</div>'


def _quiz(section, ctx):
    blocks, sizes, solved = [], [], []
    for index, item in enumerate(_items(section, ctx, "questions")):
        node = _node(item, ctx, index, "question", "options", "answer", "why")
        options = node.take("options", "choices", "answers")
        answer = node.take("answer", "correct", "right")
        if not isinstance(options, list) or len(options) < 2:
            raise ctx.problem(f'item {index + 1} needs at least two "options"')
        if all(isinstance(option, int) and 1000 <= option <= 2100 for option in options):       # years take no thousands sign
            options, answer = list(map(str, options)), str(answer)
        words = [ctx.words(option) for option in options]
        # In a quiz about spelling or chemistry "Co" and "CO" are two answers, so capitals count unless only one option fits.
        right = None
        for fold in (str, str.lower, str.casefold):
            fitting = [place for place, option in enumerate(words) if fold(option) == fold(ctx.words(answer))]
            if fitting and right is None:
                right = fitting[0]
                if fold is not str and len(fitting) > 1:
                    raise ctx.problem(f'item {index + 1}: "answer" is "{ctx.words(answer)}", and these options differ from it only in their capitals: ' + ", ".join(f'"{words[place]}"' for place in fitting) + ". Write it like the right one")
        if right is None and re.fullmatch(r"\s*\d{1,2}\s*", ctx.words(answer)):       # nobody can tell whether counting starts at 0 or at 1
            raise ctx.problem(f'item {index + 1}: "answer" is {ctx.words(answer)}, which may count from 0 or from 1. Write the words of the right option: ' + " or ".join(f'"{word}"' for word in words))
        if right is None and isinstance(answer, str) and len(answer.strip()) == 1 and "a" <= answer.strip().lower() < chr(97 + len(words)):
            right, letter = ord(answer.strip().lower()) - 97, re.compile(rf"(?:[^\W\d_][ -]{answer.strip().upper()}\W*|{answer.strip().upper()}[ -](?:major|minor|sharp|flat|positive|negative)\b.*)\Z")
            if not letter.search(words[right]) and any(map(letter.search, words)):       # Vitamin C, Vitamin A, Vitamin D; but "A planet" is no name
                raise ctx.problem(f'item {index + 1}: "answer" is {ctx.words(answer)}, which may be a place in the list or a name. Write the words of the right option: ' + " or ".join(f'"{word}"' for word in words))
        if right is None:
            raise ctx.problem(f'item {index + 1}: "answer" must be one of its options, word for word: ' + " or ".join(f'"{word}"' for word in words))
        choices = "".join(
            f'<label{" class=ok" if place == right else ""}><input type="checkbox"><span>{ctx.text(option)}</span>'
            f'<span class="mark">{icon_svg("check" if place == right else "cross")}<span class="hide">{escape(ctx.label("right" if place == right else "wrong"))}</span></span></label>'
            for place, option in enumerate(words))
        why = node.take("why", "explanation", "text", default="")
        solved.append(f'<li>{ctx.show(index + 1)}. <b>{ctx.text(words[right])}</b> {ctx.text(why)}</li>')
        sizes.append(0 if len(words) <= 4 and max(map(len, words)) <= 48 // len(words) else 1 if max(map(len, words)) <= 30 else 2)
        blocks.append(f'<fieldset><legend>{ctx.show(index + 1)}. {ctx.text(_unnumbered(node.take("question", "title", default=""), index))}</legend><div class="opts">{choices}</div>'
                      f'<div aria-live="polite"><p class="why"><b>{escape(ctx.label("answer"))}: {ctx.text(words[right])}.</b> {ctx.text(why)}</p></div></fieldset>')
    shape = (" short", " pairs", "")[max(sizes, default=2)]       # the same for every question, so that the page keeps one rhythm
    # On paper nobody can choose an answer, so they stand on a sheet of their own.
    return f'<div class="quiz{shape}">{"".join(blocks)}</div><ol class="solved" aria-hidden="true"><li><b>{escape(ctx.label("answer"))}</b></li>{"".join(solved)}</ol>'


def _gallery(section, ctx):
    cards = []
    for index, item in enumerate(_items(section, ctx, "pictures", "images", "photos")):
        node = _node(item, ctx, index, "picture", "title", "text")
        title = _title(node)
        picture = node.take("picture", "image", "photo", "file", "art", "src")
        drawn = ctx.picture(picture, alt=node.take("alt") or title) if picture else pattern_svg(ctx.words(title) + str(index))
        link = node.take("link", "href")
        heading = f"<h3>{ctx.text(title)}</h3>" if title else ""
        if link and title:
            heading = f'<h3><a href="{escape(ctx.link(link), quote=True)}">{ctx.inside_link(title)}</a></h3>'
        cards.append(f"<li>{drawn}{heading}{ctx.paragraphs(_body(node))}</li>")
    return f'<ul class="gallery">{"".join(cards)}</ul>'


def _people(section, ctx):
    rows = []
    for index, item in enumerate(_items(section, ctx, "people")):
        node = _node(item, ctx, index, "name", "role", "text")
        name = node.take("name", default="") or node.get("title")
        role = node.take("role", "job", "position") or (node.get("title") if node.get("title") != name else "")
        rows.append(f'<li>{ctx.face(name, node.take("picture", "photo", "image"))}<div><h3>{ctx.text(name)}</h3>'
                    + (f"<p><b>{ctx.text(role)}</b></p>" if role else "") + ctx.paragraphs(_body(node)) + "</div></li>")
    return f'<ul class="people">{"".join(rows)}</ul>'


def _tags(section, ctx):
    return '<ul class="tags">' + "".join(f"<li>{_line(item, ctx, index)}</li>" for index, item in enumerate(_items(section, ctx, "tags"))) + "</ul>"


def _contact(section, ctx):
    rows = _pairs(section, ctx, _items(section, ctx, "facts", required=False))
    buttons = section.take("buttons", "button", "action")
    buttons = buttons if isinstance(buttons, list) else [buttons] if buttons else []
    drawn = "".join(ctx.button(button, "" if index == 0 else " quiet") for index, button in enumerate(buttons))
    if not rows and not drawn and not re.search(r"[\d@\[]", plain_digits(ctx.words(section.get("text")))):
        ctx.warn(f"has no phone number, address or button. Add one, or delete the section. Example: {SECTIONS['contact']}")
    head = heading(section, ctx)
    return (f"<div>{head}" + (f'<div class="actions">{drawn}</div>' if drawn else "") + "</div>" + (f"<dl>{rows}</dl>" if rows else ""))


def heading(section, ctx):
    """The title of a section and the line under it."""
    title = section.get("title")
    lead = section.take("text", "intro", "subtitle") if ctx.kind not in ("text", "big", "note", "quote") else section.get("intro")
    if not title and not lead:
        return ""
    return ('<div class="sec-head">' + (ctx.title("h2", title, more=f' id="{ctx.section_id}-title"') if title else "")
            + ctx.paragraphs(lead or "") + "</div>")


_RENDER = {
    "prices": _prices, "menu": _menu, "links": _links, "cards": _cards, "steps": _steps, "timeline": _timeline, "numbers": _numbers, "chart": render_chart,
    "table": _table, "compare": _compare, "points": _points, "checklist": _checklist, "facts": _facts, "text": _text,
    "diagram": _diagram, "big": _big, "note": _note, "quote": _quote, "questions": _questions, "quiz": _quiz,
    "gallery": _gallery, "people": _people, "tags": _tags, "contact": _contact,
}
# These print their own heading, or have none.
OWN_HEADING = ("note", "contact", "big")


def section_type(section, ctx):
    """Return the known type of a section, or raise with the nearest names."""
    asked = section.take("type", "kind") if "type" not in section else section.get("type")
    name = str(asked or "").strip().lower().replace("_", "-")
    name = _ALIASES.get(name, name)
    if name in _RENDER:
        return name
    near = get_close_matches(name, [*_RENDER, *_ALIASES], 1)
    hint = f' Did you mean "{_ALIASES.get(near[0], near[0])}"?' if near else ""
    raise ctx.problem(f'has the type "{asked or ""}", which does not exist.{hint} Types: {", ".join(_RENDER)}')


def render_section(section, ctx):
    """Return the inner markup of one section. ``ctx.kind`` and ``ctx.section_id`` are already set."""
    return _RENDER[ctx.kind](section, ctx)
