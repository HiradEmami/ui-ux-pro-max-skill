"""An invoice or a quote from plain notes: which lines are work, what each of them comes to, and what is left to pay.

People write the same bill in many ways: "3 x $200", "4 chairs: $20 each", "5 pages, $900", a table with a quantity and a
price, "Discount: 10%", "Delivery: free", "Deposit paid: $300". A wrong sum on a bill costs somebody money, so a line that
cannot be counted is named and never dropped in silence.

``read_bill(facts, language)`` takes the lines of the bill out of the notes and returns a ``Bill``, or None when there is none.
"""

import re

from template_starter_bill_words import OPTIONAL, Name, codes, comes_again, each, goal, is_rate, judge
from template_starter_figures import (
    FREE, INCLUDED, TAKEN_OFF, a_thousand, another_money, under_heading, worth_in, decimal_sign, is_money, is_percent, is_reference, is_total, plain_digits, read_number, show_number, units, uses_native_digits, with_taxes, write_like,
)
from template_starter_notes import Facts, Item, Part, multiplied, priced_end, split_amount, split_name
from template_starter_sections import MISSING, way_to_reach
from template_starter_words import label


_PAYMENT_TITLE = re.compile(r"\b(?:payments?|bank|zahlung\w*|bezahlung|pagos?|paiements?|règlement|pagament[oi]|betaling\w*|betalning\w*|ödeme|bayaran|pembayaran|оплат\w*|płatność|thanh toán|platba|plată)\b|پرداخت|الدفع|भुगतान|ادائیگی|תשלום|付款|支払|결제", re.IGNORECASE)
_ONE_NUMBER = r"\d(?:[\d.,٬٫'’ \u00a0\u202f]*\d)?"
_TIMES = r"(?:\s*[@×✕]|\s*(?<=[\s\d²³])[xX*]|\s(?:at|à|je|zu je|zu|a|por|per|til|dari|da|kali|mal|fois|voor|po|za|по|в|برابر|ضرب در|بـ|cada una? a)(?=\s))"
_AT = re.compile(rf"(?P<count>\D{{0,3}}{_ONE_NUMBER}\s?[^\d,;()@]{{0,24}}?)\s*(?:@|\s(?:at|à|je|zu je|zu|a|da|por|per|til|dari|kali|mal|fois|voor|برابر|ضرب در|بـ|в|по|za|po|cada una? a)\s)\s*(?P<price>[^\d,;،()]{{0,12}}{_ONE_NUMBER}[^\d,;،()]{{0,30}}?)(?P<more>\s*(?:[,;،(].*)?)\Z", re.DOTALL | re.IGNORECASE)
# "2 men x 3 hours x $10"
_TWICE = re.compile(rf"(?P<one>{_ONE_NUMBER}\s?[^\d,;()@]{{0,24}}?){_TIMES}\s*(?P<two>{_ONE_NUMBER}\s?[^\d,;()@]{{0,24}}?){_TIMES}\s*(?P<price>[^\d,;،()]{{0,12}}{_ONE_NUMBER}[^\d,;،()]{{0,30}}?)(?P<more>\s*(?:[,;،(].*)?)\Z", re.DOTALL | re.IGNORECASE)
_FOR = re.compile(rf"(?P<price>\D{{0,5}}{_ONE_NUMBER}\D{{1,24}}?)\s+(?:for|x|×|\*|pour|für|para|por|per|voor|untuk|selama|için|برای|لمدة|за)\s+(?P<count>\d[\d.,٬٫]*\s?[^\d,;()]{{0,24}}?)(?P<more>\s*(?:[,;،(].*)?)\Z", re.DOTALL | re.IGNORECASE)
# "$1,200 for 3 hours" and "£240 in 2 weeks" are one price, whatever number the words behind it hold.
_WORKED = re.compile(r"([^=]*\d[^=]*?)\s*=\s*([^=]*\d[^=]*)")
_THEN_WORDS = re.compile(rf"(?P<price>[^\d,;،()]{{0,6}}{_ONE_NUMBER}(?:\s?[^\s\d,;،()]{{1,5}}(?=\s))?)\s+(?P<more>[^\W\d_].*\d.*)\Z", re.DOTALL)
# The dot of "Rs. 12,000" and "Rp. 2.500.000" ends no sentence.
_PIECES = re.compile(r"\s*[;؛\n，、]\s*|[,،](?=\s)|\s[–—-]\s|\s·\s|(?<!\brs)(?<!\brp)(?<!\btk)(?<!\bkr)(?<!\bfr)(?<!\bsh)\.\s|\s*[()]\s*", re.IGNORECASE)
_HALVES = {"½": 0.5, "¼": 0.25, "¾": 0.75}
_HOURS_AND = re.compile(r"(?<![\d.,])(\d{1,3})\s*([^\W\d_]{1,8})\.?\s*(?:(?:and|und|et|y|e|en|и|و|dan)\s+)?(\d{1,2})\s*([^\W\d_]{1,8})(?![^\W\d_])")
# A discount "on labor" is one on the lines with that name, and "on everything" is one on all.
_AIM = re.compile(r"\b(?:on|off|of|auf|sobre|en|sur|su|op|voor|na|за|на|pada|untuk|de|från|på)\s+(?:the |our |all |der |die |das |den |la |el |le |les |los |las |il |de |het )?([^\W\d_].*)", re.IGNORECASE)
_SCALE_WORDS = {
    "thousand ribu rb bin tsd tausend mille mila mil тыс тысяч тысячи k هزار ألف آلاف الف हज़ार हजार ہزار": 1e3, "lakh lakhs lac लाख لاکھ": 1e5,
    "million millions mio juta jt milyon millones millón milhões milhão milioni млн миллион миллиона миллионов میلیون مليون ملايين ملین": 1e6, "crore crores करोड़ کروڑ": 1e7, "billion miliar milyar میلیارد مليار": 1e9,
}
_SCALE = {word: size for words, size in _SCALE_WORDS.items() for word in words.split()}
_SCALED = re.compile(rf"(\d[\d.,٬٫]*)\s*({'|'.join(sorted(map(re.escape, _SCALE), key=len, reverse=True))})(?![^\W\d_])(?:\s*(?:و|and|dan|y|e|et|und|ve|और)?\s*(\d[\d.,٬٫]*)\s*({'|'.join(sorted(map(re.escape, _SCALE), key=len, reverse=True))})(?![^\W\d_]))?", re.IGNORECASE)

_COUNTS = re.compile(r"\b(?:q(?:uanti)?ty|quantity|no\.?|number(?: of \w+)?|count|how many|guests?|people|persons?|nights?|hours?|hrs?|days?|weeks?|months?|units?|pcs|pieces?|m²|m2|sq\w*|kuantiti|bilangan|kuantitas|unit|jam|hari|malam|tamu|tetamu|orang|cant(?:idad)?\.?|horas|días|noches|personas|unidades|invitados"
                     r"|menge|anzahl|stunden|std|tage|nächte|personen|gäste|stück(?:zahl)?|quantité|qté|nombre|heures|jours|nuits|personnes|invités|quantidade|qtde?|dias|noites|pessoas|quantità|q\.tà|ore|giorni|notti|persone|pezzi|aantal|uren|dagen|nachten|gasten|stuks|ilość|liczba|godziny|osoby|dni|sztuki|noce"
                     r"|adet|miktar|saat|gün|kişi|gece|кол-?во|количество|часы|часов|дней|дни|штук|человек|гости|số lượng|số giờ|số người)(?!\w)|تعداد|مقدار|ساعت|متراژ|روز|نفر|شب|الكمية|كمية|العدد|عدد|ساعات|मात्रा|संख्या|घंटे|数量|時間|人数|수량|시간|인원", re.IGNORECASE)
_PRICES = re.compile(r"\b(?:price|rate|each|per|unit (?:price|cost)|\w*preis|einzel\w*|\w*satz|\w*lohn|tarif\w*|\w*tarief|taux|prix|pu|p\.u\.?|precio|preço|prezzo|prijs|cena|stawka|fiyat\w*|ücret\w*|harga|цена|ставка|(?:đơn )?giá)(?!\w)|قیمت|فی|نرخ|بهای|سعر|السعر|दर|कीमत|मूल्य|单价|单價|単価|단가", re.IGNORECASE)
_AMOUNTS = re.compile(r"\b(?:amount|total|sum|subtotal|line total|betrag|gesamt\w*|summe|montant|importe|valor|importo|totale|bedrag|totaal|kwota|wartość|razem|tutar|toplam|amaun|jumlah|сумма|итого|thành tiền)(?!\w)|مبلغ|جمع|المبلغ|الإجمالي|المجموع|राशि|कुल|金额|金額|合计|合計|금액", re.IGNORECASE)
# "Price per guest", "Unit price", "Stückpreis" and "Uurtarief" are for one, whatever else the heading says.
_FOR_ONE = re.compile(r"\b(?:per|pro|par|por|each|unit\w*|je|einzel\w*|stück\w+|stunden\w+|uur\w+|tarif\w*|rate|a persona|all['’ ]ora|al giorno|za|na|se(?:orang|unit|jam|buah)|satuan|başı|birim|saat ücreti|taux|за|mỗi|đơn)\b|هر|فی|واحد|प्रति|单价|單價|単価|단가|每|毎|당", re.IGNORECASE)


_SHARE = re.compile(r"(\d+(?:[.,٫]\d+)?)\s*(?:[%٪]|(?:per ?cent|prozent|por ?cien(?:to)?|por ?cento|pour ?cent|per ?cento|procent|persen|peratus|процент\w*)\b|درصد|प्रतिशत|فیصد)|[%٪]\s*(\d+(?:[.,٫]\d+)?)", re.IGNORECASE)


def _share(text):
    """The percentage in a text as (number, as it is written), or None."""
    found = _SHARE.search(plain_digits(text))
    return (float((found[1] or found[2]).replace(",", ".").replace("٫", ".")), found[0]) if found else None


def _with_sign(text):
    """Write "20 percent" with the sign that stands for it."""
    found = _SHARE.search(plain_digits(text))
    return text if re.search("[%٪]", found[0]) else f"{text[:found.start()]}{text[found.start(1):found.end(1)]}{'٪' if re.search('[۰-۹٠-٩]', text) else '%'}{text[found.end():]}"


_TIMES_OF_DAY = {"hour", "saat", "day", "week", "month", "year"}
_EVERY = (("hour", r"hourly|saat(?:i|lik)|ساعتی|sejam|시간당"), ("day", r"daily|täglich|gün(?:ü|lük|lüğü)|روزی|روزانه|sehari"), ("week", r"weekly|wöchentlich|haftalık|هفته‌?ای|seminggu"), ("month", r"monthly|monatlich|mtl|ay(?:lık|da|lığı)|ماهی|ماهانه|sebulan|mensuel\w*|mensual\w*|mensil[ei]|mensa(?:l|is)"))


def _clock(text):
    """The spans of time in a text: hour for "6 hrs", "per hour" and "hourly"."""
    words = re.findall(r"(?!an\s\w)[^\W\d_]+", text)       # "an" is a year in French
    found = set().union(*(units([f"1 {word}"])[1] & _TIMES_OF_DAY for word in words)) if words else set()
    found |= {name for name, pattern in _EVERY if re.search(rf"(?<![^\W\d_])(?:{pattern})(?![^\W\d_])", text, re.IGNORECASE)}
    return {"hour" if name == "saat" else name for name in found}


class Line:
    """One line of a bill."""

    def __init__(self, name, kind="work", number=None, cell="", remark="", cells=None):
        self.name, self.kind, self.number, self.cell, self.remark, self.cells = name, kind, number, cell, remark, cells
        self.said = Name(kind)       # what its name says, and what is unsure about it
        self.below, self.fix, self.tabled = [], "", False       # whether it was a row of a table

    @property
    def called(self):
        return f"{self.name} ({self.remark})" if self.remark else self.name


_PRICE_WORD = re.compile(r"price|amount|cost|fee|charge|how much|preis|betrag|kosten|precio|importe|coste|prix|montant|coût|preço|valor|prezzo|importo|prijs|bedrag|cena|kwota|fiyat|tutar|ücret|harga|jumlah|biaya|цена|сумма|стоимость|giá|قیمت|مبلغ|هزینه|سعر|المبلغ|السعر|कीमत|राशि|दाम|价格|金额|価格|金額|料金|가격|금액", re.IGNORECASE)
_DETAIL = re.compile(r"\b(?:date|day|number|no|iban|bic|bank|account|address|name|phone|e-?mail|details?|link|reference|ref|id|datum|nummer|konto|kontonummer|adresse|telefon|fecha|número|cuenta|dirección|nombre|teléfono|datos|numéro|compte|nom|téléphone|data|numero|conto|indirizzo|nome|conta|endereço|rekening\w*|tarih|hesap|adres|tanggal|tarikh|nomor|nombor|alamat|nama|akaun|дата|номер|счёт|счет|адрес|имя)\b"
                     r"|شماره|تاریخ|حساب|آدرس|نشانی|نام|شبا|کارت|رقم|تاريخ|عنوان|اسم|तारीख|नंबर|खाता|पता|नाम|日期|号码|账号|账户|地址|姓名|日付|番号|口座|住所|날짜|번호|계좌|주소|이름", re.IGNORECASE)


def _is_price_gap(name, gap):
    """Say whether "[...]" stands where a price belongs. The IBAN of a bill may be missing as well, and that is no reason to show no total."""
    words = lambda text: set(re.findall(r"[^\W_]+", text.casefold()))
    return bool(_PRICE_WORD.search(gap)) or not (_DETAIL.search(gap) or _DETAIL.search(name) or words(gap) and words(gap) <= words(name))


class Bill:
    def __init__(self):
        self.columns, self.rows, self.place = [], [], 0
        self.taxes, self.paid, self.notes = [], [], []
        self.left = ""       # what is still to pay, as the notes say it, when a payment has another currency
        self.fixes, self.tips = [], []      # what the author has to correct, and what is good to know
        self.open = []      # work without a price
        self.option = False      # one of several bills to choose from

    def section(self):
        section = {"type": "table", "columns": self.columns, "rows": self.rows}
        if not self.open:
            section["sum"], section["counted"] = self.columns[self.place], "option" if self.option else True       # the lines are judged here already
            if self.taxes:
                section["tax"] = self.taxes if len(self.taxes) > 1 else self.taxes[0]
            if self.paid:
                section["paid"] = self.paid
            if self.left:
                section["left"] = self.left
        if self.notes:
            section["note"] = "\n".join(self.notes)
        return section


class BillReader:
    """Reads lines such as "4 chairs: $20 each". ``like`` are amounts of the notes that show how they write money."""

    def __init__(self, texts, language):
        self.language = language
        sides = [side.strip() for text in texts for piece in _PIECES.split(text) for side in (piece, *re.split(r"\s*[x×✕*@]\s*|\s(?:at|à|je|a|por|per|po|по)\s", piece)[1:])]       # "3 x $200" says how this bill writes money
        money = [side for side in sides if side and is_money(side)]
        self.money = [(split_amount(text) or (text,))[0] for text in money]
        self.sign = decimal_sign(self.money, language)
        grouped = [text for text in self.money if re.search(r"\d[.,٬'’\u00a0\u202f ]\d{3}(?!\d)", plain_digits(text)) and not re.search(r"\d[.,٫]\d{1,2}(?!\d)", plain_digits(text)) and not _SCALED.search(text)]
        thousand = a_thousand(self.money, self.sign, language)
        self.like = grouped[:1] or [thousand] * bool(thousand)
        self.tips = []
        self.currency = next((text for text in self.money if not _SCALED.search(plain_digits(text))), None)
        scales = {found[2].lower() if found else "" for text in texts if re.search(r"\d", plain_digits(text)) and (is_money(text) or _SCALED.search(plain_digits(text))) for found in (_SCALED.search(plain_digits(text)),)}
        self.in_full = len(scales) > 1 or any(found[3] for text in texts for found in _SCALED.finditer(plain_digits(text)))

    def full(self, text):
        """Write "9 million" as 9,000,000 when the lines of the bill mix the two ways, because only then they add up."""
        plain = plain_digits(text)
        if not self.in_full or not _SCALED.search(plain):
            return text
        parts, end = [], 0
        for found in _SCALED.finditer(plain):
            worth = sum((read_number(found[place]) or 0) * _SCALE[found[place + 1].lower()] for place in (1, 3) if found[place])
            native = uses_native_digits(text[found.start():found.end()], self.language)
            written = show_number(worth, self.language, native, 0)
            if self.currency and not is_money(plain[:found.start()][-6:] + written + plain[found.end():][:12]):
                written = write_like(worth, [self.currency], self.language, native)
            parts += [text[end:found.start()], written]
            end = found.end()
        return "".join([*parts, text[end:]])

    def times(self, count, price, more="", crew=""):
        """Return (number, cell, remark) of a count and a price for one, also for "2 men", each of whom works that long."""
        base, unit, _ = split_amount(price) or (price, "", "")
        one, number = read_number(base, self.sign), read_number(count)
        if one is None or number is None or is_money(count) or is_percent(count):
            return None
        many = read_number(crew) if crew else 1.0
        if many is None or crew and (is_money(crew) or is_percent(crew)):
            return None
        number *= many
        cell = write_like(round(one * number, 6), [base, *self.like], self.language, uses_native_digits(base, self.language))
        remark = "\u00a0×\u00a0".join(side.strip() for side in (crew, count, price) if side) + (f", {more}" if more else "")
        return round(one * number, 6), cell, remark

    def counts(self, name, pieces):
        """What a price for one may be multiplied with: "3 pcs" beside it, or the number in "4 chairs", "Chairs (4)" and "Chairs x4". Returns [(count, its spans of time)]."""
        found = [piece.strip(" x×") for piece in pieces if re.match(r"[x×]?\s*\d", plain_digits(piece)) and not is_money(piece)]
        found = [(piece, _clock(piece)) for piece in found if read_number(piece) is not None or re.match(r"\d+\s\D+\Z", plain_digits(piece))]
        plain = plain_digits(name)
        for pattern in (r"\A\s*(\d+(?:[.,]\d+)?)(\s*[x×]?\s+[^\W\d_]+)", rf"\A\s*(\d+)([{_EAST}]{{1,2}})", rf"(\d+)([{_EAST}]{{1,2}})\s*\Z", r"\(\s*[x×]?\s*(\d[^()]{0,24})()\)", r"[x×]\s*(\d+)()\s*\Z", r"[,،]\s*(\d[^()]{0,24})()\Z"):
            match = re.search(pattern, plain)
            if match and read_number(match[1]) is not None:
                found.append((name[match.start(1):match.end(1)].strip(), _clock(match[1] + match[2])))
        return found

    def line(self, name, rest):
        """Read one line. Returns None when it says no price."""
        written = self.in_hours(self.full(rest.strip()))
        rest = _SHORT_UNIT.sub(r"\1", written)
        said = Name("work") if _ONCE.match(plain_digits(rest)) else judge(name, rest, self.language)
        line, worked = self._read(name, said.kind, rest), _WORKED.fullmatch(rest)
        if line is None and worked and is_money(worked[2]):       # "7 nights at $150 = $1,050"
            line, given = self._read(name, said.kind, worked[1]), read_number(worked[2], self.sign)
            if line is not None and line.number and abs(line.number - given) > 0.006:
                line.fix = f'"{name}: {rest}" is not worked out right, so the page says {line.cell}. Correct the line if that is wrong'
        if line is not None:
            line.said = said
            for short in _SHORT_UNIT.finditer(written):       # "6 Std." keeps its dot on the page
                line.remark = re.sub(re.escape(short[1]).replace("\\ ", "\\s") + r"(?!\w)", lambda found: found[0] + ".", line.remark, count=1)
        return line

    def _read(self, name, kind, rest):
        if not rest or MISSING.match(rest):
            return Line(name, "open", cell=rest) if MISSING.match(rest) and _is_price_gap(name, rest) else None
        if is_percent(rest) and not is_money(rest) and not holds_price(rest):
            if kind == "work" and re.match(r"\W*[-−–]\s*\d", plain_digits(rest)):
                kind = "off"
            return Line(name, "share" if kind == "work" else kind, None, rest) if kind in ("off", "tax", "more", "work", "beside", "within", "aside") else None
        priced_once = kind in ("aside", "due", "paid", "beside", "within", "sum", "net")       # "Deposit: 500 € al reservar" is no price for one
        word, price = each(re.sub(r"\A\s*1\s*[x×]\s*(?=[^\W\d_])", "", rest) if comes_again(rest) else rest)
        if word and not priced_once:
            whole = _AT.fullmatch(price)
            if whole and is_money(whole["price"]):       # "3 helpers: each 6 hours x $20"
                count = next((count for count, spans in self.counts(name, []) if not spans), None)
                made = self.times(whole["count"], whole["price"], whole["more"].strip(" ,;،()"), count)
                if made:
                    return Line(name, kind, *made)
            else:
                pieces = _pieces(price)
                amount = split_amount(pieces[0]) if pieces else None
                if amount and is_money(amount[0]):
                    return self._for_one(name, kind, pieces[0], amount[0], f"{word} {amount[1]}", pieces[1:], rest)
        found = _TWICE.fullmatch(rest)
        if found and is_money(found["price"]) and not is_money(found["one"]) and not is_money(found["two"]):
            made = self.times(found["two"], found["price"], found["more"].strip(" ,;،()"), found["one"])
            if made:
                return Line(name, kind, *made)
        found = _AT.fullmatch(rest)
        if found and is_money(found["price"]) and not is_money(found["count"]):
            made = self.times(found["count"], found["price"], found["more"].strip(" ,;،()"))
            if made:
                return self._crew(Line(name, kind, *made), found["count"], found["price"], [])
        found = _FOR.fullmatch(rest)
        if found and is_money(found["price"]) and is_rate((split_amount(found["price"]) or ("", "", ""))[1]):
            made = self.times(found["count"], found["price"], found["more"].strip(" ,;،()"))
            if made:
                return Line(name, kind, *made)
        found = _THEN_WORDS.fullmatch(rest)
        if found and split_amount(rest) is None and is_money(found["price"]) and (not is_rate(found["more"]) or re.match(r"\w+\s\d", found["more"])) and multiplied(rest, self.language)[0] == rest and not any(map(is_money, re.findall(r"\S{0,3}\s?\d[\d.,]*\s?\S{0,4}", found["more"]))):
            return Line(name, kind, read_number(found["price"], self.sign), found["price"].strip(), found["more"].strip())
        worked, wrong = multiplied(rest, self.language, self.like)
        if worked != rest:
            cell, _, remark = split_amount(worked)
            line = Line(name, kind, read_number(cell, self.sign), cell, remark)
            line.fix = f'"{name}: {rest}" is not worked out right, so the page says {cell}. Correct the line if that is wrong' if wrong else ""
            count, _, price = rest.partition(re.search(r"[xX×✕*@]", rest)[0])
            return line if wrong else self._crew(line, count.strip(), price.strip(), [])
        pieces = _pieces(rest)
        priced = [index for index, piece in enumerate(pieces) if split_amount(piece) and is_money(split_amount(piece)[0])]
        if not priced:
            if FREE.match(rest) or INCLUDED.match(rest):
                return Line(name, "free", 0.0, rest)
            if not self.money and pieces and re.fullmatch(r"[-−]?\d[\d.,٬٫ ]*", plain_digits(pieces[0])) and not way_to_reach(name, rest) and not is_reference(name, read_number(pieces[0]) or 0) and not _ACCOUNT.search(name):       # a bill that names no currency anywhere
                return Line(name, kind, read_number(pieces[0]), pieces[0], ", ".join(pieces[1:]))
            return None
        place = priced[-1] if len(priced) > 1 and re.search(r"[=:→]\s*\S*\Z", rest) else priced[0]
        cell, unit, _ = split_amount(pieces[place])
        others = [piece for index, piece in enumerate(pieces) if index != place]
        word, price = each(pieces[place])
        if word and not priced_once and split_amount(price):       # "6 hours, each $20"
            return self._for_one(name, kind, price, split_amount(price)[0], f"{word} {split_amount(price)[1]}", others, rest)
        if not priced_once and unit and is_rate(unit):
            return self._for_one(name, kind, pieces[place], cell, unit, others, rest)
        if not priced_once and others and is_rate(others[0]) and (re.fullmatch(r"\W*(?:per |a |an )?(?:each|apiece|je|chacune?|cada una?|ciascun[oa])\W*", others[0], re.IGNORECASE) or comes_again(others[0]) and len(others[0].split()) < 4):
            return self._for_one(name, kind, pieces[place], cell, others[0], others[1:], rest)
        return Line(name, kind, read_number(cell, self.sign), cell, ", ".join(filter(None, (unit, *others))))

    def _for_one(self, name, kind, price, cell, unit, others, rest):
        """A price for one: times how many the line says there are. Without a number the line stays out of the sum."""
        asked, counts = _clock(unit), self.counts(name, others)
        fits = [(count, spans) for count, spans in counts if spans == asked or not asked and not comes_again(unit)]
        for count, spans in fits:
            made = self.times(count, price, ", ".join(piece for piece in others if piece.strip(" x×") != count))
            if made:
                line = Line(name, kind, *made)
                return self._crew(line, count, price, [other for other, times in counts if not times]) if spans else line
        line = Line(name, "rate", read_number(cell, self.sign), rest)
        line.one, line.again = cell, comes_again(unit)
        return line

    def _crew(self, line, count, price, others):
        """Look for a second number: "2 waiters: 5 hours x $22" may be the price of one waiter or of both."""
        if not _clock(count):
            return line
        named = [(found, spans) for found, spans in self.counts(line.name, []) if re.match(r"\s*\d", plain_digits(line.name)) and not spans]
        crew = next((other for other in [*others, *(found for found, _ in named)] if (read_number(re.match(r"[\d.,]*", plain_digits(other))[0] or "1") or 1) > 1), None)
        if not crew:
            return line
        many = re.match(r"\d+", plain_digits(crew))[0]
        if each(f"{count} 1")[0] or _EACH_ONE.search(count):       # "2 people, 3 hours each"
            made = self.times(_EACH_ONE.sub("", count), price, "", crew)
            if made:
                line.number, line.cell, line.remark = made
            return line
        count, price = (re.sub(r"\s+", " ", side) for side in (count, price))
        line.fix = f'"{line.name}" counts as {count} x {price}, which is {line.cell}. If every one of the {many} is paid for that, write "{many} x {count} x {price}" behind the name; in both cases leave the {many} out of the name'
        return line

    def unnamed(self, text):
        """Read a line without a colon: "VAT 20%", "10% off for friends", "3 doors x $200", "Paint $85"."""
        counted = re.fullmatch(r"(\d+)\s*[x×]?\s+([^\W\d_][^\d:]{1,40}?)\s*(?:\s[x×]\s?|\s?[@,]\s?|\s(?:at|à|je|a)\s)\s*(\D{0,4}\d.*)", plain_digits(text))
        if counted and is_money(counted[3]) and not is_percent(counted[3]):
            return self.line(text[counted.start(2):counted.end(2)], f"{counted[1]} x {text[counted.start(3):]}")
        alone = split_amount(text)
        if alone and is_money(alone[0]) and TAKEN_OFF.match(alone[1]):       # "$10 off for the wait"
            return Line(text, "off", read_number(alone[0], self.sign), alone[0])
        name, price = priced_end(text)
        if name and is_money(price):
            return None if holds_price(name) else self.line(name, price)       # "The lift costs $30 to $40" is no line of work
        said = judge(text, "", self.language) if len(text) < 60 else None
        share = _share(text) if said else None
        if share and said.kind in ("tax", "off", "more", "beside", "within"):
            line = Line(text, said.kind, None, share[1])
            line.said = said
            return line
        return Line(text, "lost") if said and said.kind == "off" and re.search("折|割引", text) else None

    def in_hours(self, text):
        """Write "2½ hours" and "2 hours 30 minutes" as 2.5 hours, so that they can be multiplied."""
        point = "," if re.search(r"\d,\d", show_number(1.5, self.language)) else "."
        text = re.sub(r"(\d*)\s?([½¼¾])", lambda found: show_number(int(plain_digits(found[1]) or 0) + _HALVES[found[2]], "en").replace(".", point), text)

        def joined(found):
            first, second = (units([f"1 {found[place]}"])[1] for place in (2, 4))
            return f"{show_number(int(plain_digits(found[1])) + int(plain_digits(found[3])) / 60, 'en').replace('.', point)} {found[2]}" if first <= {"hour", "saat"} and first and second == {"minute"} else found[0]
        return _HOURS_AND.sub(joined, text)


def _pieces(text):
    return [piece.strip() for piece in _PIECES.split(text) if piece and piece.strip(" ,;،.")]


_EAST = r"\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af"
_ONCE = re.compile(r"\s*1\s*[x×✕*]\s*\D{0,4}\d")       # "1 x $40" is work, whatever its name is
_SHORT_UNIT = re.compile(r"(\d\s?[^\W\d_]{1,6})\.(?=\s*[x×✕*@,]|\s+[^\W\d_]{1,4}\s)")       # the dot of "6 hrs. x $20" and "4 Std. zu je 22 €"
_EACH_ONE = re.compile(r"\s*\b(?:each|apiece|je|jeweils|chacune?|cada una?|ciascun[oa]|elk|każdy|masing-masing|setiap seorang)\b\s*", re.IGNORECASE)
_ACCOUNT = re.compile(r"\b(?:account|customer|client|order|konto\w*|kunde\w*|cuenta|compte|conta|conto|rekening|akaun|hesap|счёт|счет)\b|حساب|खाता|账号|口座|계좌", re.IGNORECASE)


def holds_price(text):
    """Say whether there is an amount of money anywhere in a text."""
    return any(is_money(before + number) or is_money(number + after) for before, number, after in re.findall(r"([^\s\d]{0,4}\s?)(\d[\d.,٬٫]*)(\s?[^\s\d.,;]{0,6}(?:\s[^\s\d.,;]{1,8})?)", re.sub("[()]", " ", text)))


def _table_lines(rows, reader, language):
    """Read a table of work. Returns (columns, place of the amounts, lines), or None when it holds no amounts."""
    width = max(map(len, rows))
    if width < 2:
        return None
    rows = [[re.sub(r"\A\*\*(.+)\*\*\Z", r"\1", cell.strip()) for cell in row] + [""] * (width - len(row)) for row in rows]
    columns, rows = rows[0], [row for row in rows[1:] if any(row)]
    nameless = width == 3 and not any(columns) and all(re.fullmatch(r"\d{1,4}", plain_digits(row[1])) and is_money(row[2]) for row in rows if row[1] or row[2])       # "| Doors | 3 | $200 |"
    if nameless:
        columns = ["", "no.", "each"]
    rows = [[row[0], *map(reader.full, row[1:])] for row in rows]
    work = [row for row in rows if any(row[1:])]
    if not work:
        return None

    def holds(place, look):
        return sum(bool(row[place] and look(row[place])) for row in work) * 2 > sum(bool(row[place]) for row in work) and any(row[place] for row in work)

    number = lambda cell: read_number(cell) is not None or multiplied(cell, language)[0] != cell or FREE.match(cell)
    numeric = [place for place in range(1, width) if holds(place, number)]
    money = [place for place in numeric if any(is_money(row[place]) for row in work)]
    if not numeric or any(is_money(row[place]) for row in work for place in range(1, width)) and all(_COUNTS.search(columns[place]) and place not in money for place in numeric):       # how many there are is no amount
        return None
    amounts = next((place for place in reversed(numeric) if _AMOUNTS.search(columns[place]) and not _FOR_ONE.search(columns[place]) and (place in money or not money)), None)
    prices = next((place for place in numeric if place != amounts and (_PRICES.search(columns[place]) or _FOR_ONE.search(columns[place]) and place in money) and (place in money or not money)), None)
    counts = next((place for place in numeric if place not in (amounts, prices) and place not in money and _COUNTS.search(columns[place])), None)
    if counts is None and len(money) == 1:       # whole numbers beside the only prices say how many, unless they count the rows or are years
        counts = next((place for place in numeric if place not in (amounts, prices, *money) and _are_counts([row[place] for row in work if row[place]]) and not is_reference(columns[place], 0)), None)
    made = amounts is None and prices is not None and counts is not None
    if made and not nameless and not _FOR_ONE.search(columns[prices]):
        reader.tips.append(f'the page multiplies "{columns[prices]}" by "{columns[counts]}". If it is the price of the whole line already, call that column "Amount"')
    if made:
        taken = {column.strip().casefold() for column in columns}
        columns = [*([label("item", language), "", ""] if nameless else columns), next(word for word in (label("amount", language), label("total", language), "=") if word.casefold() not in taken)]
        rows, amounts = [[*row, ""] for row in rows], width
    elif amounts is None:
        amounts = (money or [place for place in numeric if place != counts] or numeric)[-1]
    lines = []
    for row in rows:
        name = next((cell for cell in row if any(map(str.isalpha, cell))), "")
        if not any(row[1:]):
            lines.append(Line(row[0], "group", cells=row))
            continue
        cell, wrong = row[amounts], ""
        if made and not cell:
            result = reader.times(row[counts], row[prices]) if row[counts] and row[prices] else None
            cell = result[1] if result else row[prices] if not row[counts] else ""
        elif counts is not None and prices is not None and row[counts] and row[prices] and cell:
            result = reader.times(row[counts], row[prices])
            if result and read_number(cell, reader.sign) is not None and abs(result[0] - read_number(cell, reader.sign)) > 0.006:
                wrong = f'"{name}": {row[counts]} × {row[prices]} is {result[1]}, and the table says {cell}. Correct the number that is wrong'
        read = reader.line(name, cell) if cell else None
        line = Line(name, read.kind if read else "work", read_number(cell, reader.sign), cell, cells=row)
        if read:
            line.said, line.fix = read.said, read.fix
        else:
            line.said = judge(name, cell, reader.language)
            line.kind = line.said.kind
        if line.kind == "rate":
            line.kind, line.number = "work", read.number
            line.fix = f'"{name}: {cell}" is a price for one, and the bill counts it once. Write how many, such as "3 x {read.one}"'
        elif line.kind in ("open", "free"):
            line.number = 0.0 if line.kind == "free" else None
        elif read and read.number is not None:
            line.number, line.cell = read.number, read.cell if read.remark and "\u00a0×\u00a0" in read.remark else cell
        elif not cell:
            line.kind = "blank"
        if line.kind == "aside":
            line.kind = "work"
            wrong = f'"{name}: {cell}" stands among the work, so the bill adds it. If it is paid already, write it with a minus: "-{cell}"; if not, write it below the table'
        line.fix = wrong or line.fix
        row[amounts] = line.cell
        lines.append(line)
    return columns, amounts, lines


def _are_counts(cells):
    numbers = [read_number(cell) if re.fullmatch(r"\d{1,4}", plain_digits(cell).strip()) else None for cell in cells]
    return bool(numbers) and None not in numbers and numbers != [float(place + 1) for place in range(len(numbers))] and not all(1900 <= number <= 2100 for number in numbers)


def _texts(facts):
    for part in (facts.top, *facts.parts):
        for kind, value in part.blocks:
            if kind == "list":
                yield from (split_name(item.said)[1] for line in value for item in (line, *line.under))
            elif kind == "table":
                yield from (cell for row in value[1:] for cell in row[1:])


def _list_lines(items, reader):
    """Read the lines of a list. Returns [(item, line, lines below it)]."""
    read = []
    for item in items:
        name, rest = split_name(item.said)
        name, rest = (name, rest) if name else ("", rest)
        line = reader.line(name, rest) if name else reader.unnamed(rest)
        below = [(under, reader.line(*split_name(under.said)) if split_name(under.said)[0] else None) for under in item.under]
        inner = [under_line for _, under_line in below if under_line and under_line.kind == "work"]
        if line is None and inner and len(inner) * 2 >= len(below):       # "Kitchen:" with its work below it
            line = Line((name or item.text).strip(" :*"), "group")
            line.below = [under_line for _, under_line in below if under_line and under_line.kind not in ("aside", "beside", "rate", "share")]
        elif line is not None and item.under:
            line.remark = ", ".join(filter(None, (line.remark, *(under.said.replace("\n", " ") for under in item.under))))
        read.append((item, line))
    return read


def _plan(read):
    """Find payments with free names at the end of a list: "On signing: $300" and "When finished: $480" below work for $780."""
    lines = [line for _, line in read if line and line.number]
    for start in range(1, len(lines) - 1):
        end = lines[start:]
        above = sum(line.number for line in lines[:start] if line.kind in ("work", "off"))
        if all(line.kind in ("aside", "due") or line.kind == "work" and re.match("f*[wa]", codes(line.name)) for line in end) and abs(sum(line.number for line in end) - above) < 0.006:
            for line in end:
                line.kind = "aside"
            return


def _take(bill, block, read, behind):
    """Take the lines of the bill out of a list, and say of all others why they stay out of its sum. Returns (the lines, the payments that are asked for)."""
    taken = []
    _plan(read)
    asked = [line for _, line in read if line and line.kind == "aside" and line.number and not line.said.why]
    shares = any(line and line.kind == "aside" and line.number is None for _, line in read)       # "Deposit: 50%"
    halves = (asked or shares) and not any(line and line.kind == "paid" for _, line in read)       # "Deposit: $1,000" and "Balance on completion: $1,000" are the two halves of the sum
    for item, line in read:
        short, (name, rest) = item.said[:70], split_name(item.said)
        if line is None:
            if name and holds_price(rest) and OPTIONAL.search(name):
                bill.tips.append(f'the total leaves out "{short}", because it is optional')
            elif name and holds_price(rest):
                bill.fixes.append(f'the bill does not count "{short}", because its price is not clear. Write it as "name: amount" or "name: 3 x amount"')
            elif holds_price(item.said):
                bill.tips.append(f'the bill does not count "{short}". If it is work, write it as "name: amount"')
            continue
        called = f"{line.name}: {line.cell}"
        if halves and line.kind == "due":
            asked.append(line)
            line.kind = "aside"
        if line.kind == "share":
            bill.fixes.append(f'the bill does not count "{called}". Write the amount: "-20" if it is taken off, "20" if it is added')
        elif line.kind == "lost":
            bill.fixes.append(f'the bill does not count "{short}". Write it with a percentage or an amount, such as "Discount: 10%"')
        elif line.kind == "rate" and line.again:
            bill.tips.append(f'the total leaves out "{called}", because it is paid again and again. To count it once, write "{line.name}: 1 x {line.one}"')
        elif line.kind == "rate":
            bill.tips.append(f'the total leaves out "{called}", because the notes do not say how many. To count it, write a line such as "- {line.name}: 3 x {line.one}"')
        elif line.kind in ("aside", "beside") and line.said.why:
            bill.tips.append(f'the total leaves out "{called}", because {line.said.why}' + (f'. To count it, write "{line.name}: 1 x {line.cell}"' if line.number and line.said.why != "it is optional" else ""))
        elif line.kind == "within":
            bill.notes.append(called)
        if line.kind in ("aside", "beside") and (line.number is not None or line.kind == "beside"):
            behind.append((block, item))
        elif line.kind not in ("aside", "beside", "rate", "share", "lost"):
            taken.append((item, line))
    if len(asked) == 1 and not shares:
        name, cell = asked[0].name, asked[0].cell
        bill.tips.append(f'the total leaves out "{asked[0].called}: {cell}", and the page does not take it off. If it is paid already, write it with a minus: "{name}: -{cell}"; if it is work, write "{name}: 1 x {cell}"')
    for item, _ in taken:
        block[1].remove(item)
    return [line for _, line in taken if line.kind != "within"], [] if shares else asked


def read_bill(facts, language):
    """Take the lines of the bill out of the notes, also when they stand under several headings, so that one total counts them all."""
    texts = [text for text in _texts(facts) if text]
    reader, parts = BillReader(texts, language), [facts.top, *facts.parts]
    groups, kept, left_out, to_pay = [], [], [], []
    for part in parts:
        title = judge(part.title, "", language).kind if part.title else ""
        paying = title in ("paid", "due", "aside") or bool(_PAYMENT_TITLE.search(part.title))
        if OPTIONAL.search(part.title) or _EXTRAS.match(part.title) and _OFFER.search(facts.title):
            if any(holds_price(" ".join(row)) for kind, value in part.blocks if kind in ("list", "table") for row in ([item.said] for item in value) if kind == "list") or any(kind == "table" for kind, _ in part.blocks):
                left_out.append(part.title)
            continue
        for block in part.blocks:
            if block[0] == "table" and not paying:
                read = _table_lines(block[1], reader, language)
                if read and any(line.kind == "work" and line.number is not None for line in read[2]):
                    groups.append((part, block, read, read[2]))
            elif block[0] == "list":
                read = _list_lines(block[1], reader)
                if paying:       # money that came in may stand here, but no work
                    loose = [line for _, line in read if line and line.number and line.kind in ("work", "aside", "net", "rate")]
                    if title == "paid":
                        for line in loose:
                            line.kind = "paid"
                    elif title != "due":
                        to_pay.append((part.title, [line for line in loose if line.kind != "aside"]))
                    kept.append((part, block, read))
                    continue
                known = [line.kind for _, line in read if line]
                work = [line for _, line in read if line and line.kind in ("work", "net", "group", "free", "open") and (line.number is not None or line.kind in ("group", "free", "open"))]
                if any(kind in ("work", "net", "group") for kind in known) and (part is facts.top or len(work) * 2 >= len(read) - sum(kind not in ("work", "net", "group", "free", "open") for kind in known)):
                    groups.append((part, block, None, read))
                else:
                    kept.append((part, block, read))
    if not groups:
        return None
    bill = Bill()
    if left_out:
        bill.tips.append("the total leaves out what stands under " + ", ".join(f'"{title}"' for title in left_out) + ", because it is optional")
    bill.tips += reader.tips
    tables = [group for group in groups if group[2] is not None]
    alone = len(tables) == 1       # the columns of the only table stay, and lines from elsewhere fill two of them
    if alone:
        bill.columns, bill.place, _ = tables[0][2]
    else:
        bill.columns, bill.place = [label("item", language), label("amount", language)], 1

    def beside(read):
        """The lines that belong to the bill. "Deposit: $300" and "Rest: $480" are two payments that are still to come, and stay where they stand."""
        to_come = any(line and line.kind == "aside" for _, line in read) and not any(line and line.kind == "paid" for _, line in read)
        return [(item, line) for item, line in read if line and line.kind in ("off", "more", "tax", "paid", "sum") or line and line.kind == "due" and not to_come]
    # A discount or a deposit may stand below the table or under a heading of its own.
    extra = [(part, block, None, beside(read)) for part, block, read in kept]
    lines, count, behind, parts_of = [], len(groups), [], []      # behind: what is said about the payment stands below the bill
    for part, block, table, read in [*groups, *(group for group in extra if group[3])]:
        if table is None:
            read, asked = _take(bill, block, read, behind)
            parts_of.append(asked)
        else:
            for line in read:
                if line.kind in ("beside", "within"):
                    behind.append((None, Item("-", f"{line.name}: {line.cell}")))
                    bill.tips.append(f'the total leaves out "{line.name}: {line.cell}", because {line.said.why}')
            read = [line for line in read if line.kind not in ("beside", "within")]
            if not alone:       # the other columns go into the name
                columns, amounts, _ = table
                for line in read:
                    more = [cell for place, cell in enumerate(line.cells or []) if place != amounts and cell and cell != line.name]
                    line.tabled = True
                    line.remark, line.cells = ", ".join(more) if line.kind != "group" else "", None
        if part.title and count > 1 and any(line.kind == "work" for line in read):
            lines.append(Line(part.title, "group"))
        for line in read:
            lines += [line, *line.below]
    for part, block, read in kept:
        paying = judge(part.title, "", language).kind in ("paid", "due", "aside") or _PAYMENT_TITLE.search(part.title)
        bill.tips += [f'the bill does not count "{item.said[:70]}", because its price is not clear' for item, line in read if line is None and not paying and split_name(item.said)[0] and judge(split_name(item.said)[0]).kind not in ("paid", "due", "aside") and holds_price(split_name(item.said)[1])]
    _add_up(bill, lines, facts, reader, language, alone, parts_of, to_pay)
    for own, item in behind:
        if own:
            own[1].remove(item)

    first, block = groups[0][0], groups[0][1]
    for part, own, table, _ in groups:
        if table is not None and own is not block:
            part.blocks.remove(own)
    if first is facts.top or count > 1:
        if block in first.blocks and block[0] == "table":
            first.blocks.remove(block)
        place = 0 if first is facts.top else facts.parts.index(first)
        facts.parts.insert(place, Part("", [("bill", bill), ("list", [item for _, item in behind])]))
    else:
        place = first.blocks.index(block)
        first.blocks[place:place + (block[0] == "table")] = [("bill", bill), ("list", [item for _, item in behind])]
    for part in (facts.top, *facts.parts):
        part.blocks = [one for one in part.blocks if one[1]]
    facts.parts = [part for part in facts.parts if part.blocks]
    return bill


def read_options(facts, language):
    """A quote of nothing but "Option A" and "Option B" has a bill for each. Returns the bills."""
    bills = []
    for part in facts.parts:
        own = Facts(facts.settings, "", Part("", []), [Part("", part.blocks)], facts.body) if OPTIONAL.search(part.title) else None
        bill = own and read_bill(own, language)
        if bill:
            bill.option = True
            part.blocks = [block for one in own.parts for block in one.blocks]
            bills.append(bill)
    return bills


def _in_coins(number, money, language):
    """Round an amount as people pay it: to cents, and to whole numbers in a currency without them."""
    return with_taxes(100, [number], money, language, False)[0][1]


def _alike(name, aim):
    """Say whether the line "Labor: 3 days" is what a discount "on labor" is meant for."""
    words = lambda text: {word.casefold() for word in re.findall(r"[^\W\d_]{4,}", text)}
    return bool(words(name) & words(aim)) or any(one[:5] == other[:5] for one in words(name) for other in words(aim) if len(one) > 4 and len(other) > 4)


_EXTRAS = re.compile(r"\W*(?:optional )?(?:extras?|add-?ons?|zusätzlich|extra's|tambahan)\W*\Z", re.IGNORECASE)
_OFFER = re.compile(r"\b(?:quot\w*|estimate|offer|proposal|angebot|kostenvoranschlag|devis|presupuesto|cotización|orçamento|preventivo|offerte|teklif|sebut harga|penawaran|предложение|смета|oferta|báo giá)\b|پیش.?فاکتور|عرض سعر|कोटेशन|报价|見積|견적", re.IGNORECASE)


def _near(number, amounts):
    return any(abs(amount - number) <= 0.011 for amount in amounts)


# What the author has to say about a line whose name can mean two things. Both answers end the question.
_ASK = {
    "payment": 'If it is work, write "{name}: 1 x {cell}". If it is paid already, write "{name}: -{cell}"; if it is still to be paid, move it below a heading "## Payments due"',
    "off": 'If it is work, write "{name}: 1 x {cell}". If it is taken off, write "{name}: -{cell}"',
    "due": 'If it is work, write "{name}: 1 x {cell}". If it is what is left to pay, take the line out; the page works that out',
    "sum": 'If it is work, write "{name}: 1 x {cell}". If it is the sum of the lines above, take the line out; the page works that out',
    "penalty": 'If this bill charges it, write "{name}: 1 x {cell}". If not, say when it is paid, such as "{name}: {cell} if paid after 14 days"',
}
_TAKEN = {
    "paid": 'the page takes off "{name}: {cell}" as paid. If it is work, write "{name}: 1 x {cell}"',
    "voucher": 'the page takes off "{name}: {cell}". If it was sold, write "{name}: 1 x {cell}"',
    "early": 'the page takes off "{name}: {cell}". If only somebody who pays early gets it, say so, such as "{name}: {cell} within 10 days"',
}


def _add_up(bill, lines, facts, reader, language, alone, parts_of=(), to_pay=()):
    """Sort the lines into work, discounts, tax and payments, and compare the sums the author wrote with the right ones.

    The amounts decide before the names do: a line with the sum of the lines above it, with the tax on it or without what is
    paid, is a total or what is left to pay, in whatever language it is named. What stays unclear is counted, and asked about.
    """
    rows, said, sums, before, below, tax, paid, above = [], [], [], 0.0, 0.0, 0.0, 0.0, 0
    money = [line.cell for line in lines if line.number is not None and is_money(line.cell)]
    given = facts.settings.get("tax", "").strip()
    inside = bool(INCLUDED.search(given))
    rate = 0.0 if inside or not _share(given) else sum(float(number.replace(",", ".")) for number in re.findall(r"(\d+(?:[.,]\d+)?)\s*[%٪]", plain_digits(given).replace("٫", ".")))
    working = ("work", "free", "off", "more", "open")
    whole = sum(line.number for line in lines if line.kind in ("work", "free") and line.number)
    last = max((index for index, line in enumerate(lines) if line.kind in working), default=0)
    charged = [line.cell for line in lines if line.kind in (*working, "net") and line.number is not None and re.search(r"\d", line.cell)]
    charged = [cell for cell in charged if is_money(cell)] or under_heading(charged, bill.columns[bill.place] if alone and bill.columns else "")
    paid_in = [line for line in lines if line.kind == "paid" and line.number]
    for line in paid_in:
        if not line.tabled and another_money(line.cell, charged):       # in a table the other columns say something else
            worth, rest = worth_in(line.remark, charged)
            if worth:       # "Deposit paid: €100 ($108)"
                line.cell, line.remark, line.number = worth, ", ".join(filter(None, (line.cell.strip(" -−–()"), rest))), read_number(worth, reader.sign)
    strange = [line for line in paid_in if another_money(line.cell, charged)]

    def show(number):
        return write_like(number, [money[0], *reader.like], language, False, places=0 if number == int(number) else 2)

    def minus(line, worth):
        cell = line.cell.strip()
        return cell if re.match(r"\W*[-−–(]", cell) else f"−{worth}"

    def meant_for(line):
        """The work above a discount or a surcharge given in percent, or the lines it names, or everything when it stands first."""
        aim = _AIM.search(f"{line.name} {line.cell}")
        aim = aim[1] if aim else goal(line.name)
        meant = [one.number for one in lines if one.kind == "work" and one.number and aim and _alike(one.name, aim)]
        return sum(meant) if meant else before if above else whole

    for index, line in enumerate(lines):
        number, unsure = line.number, line.said.unsure
        with_tax = [before + tax] if tax else [before * (1 + rate / 100)] if rate else []
        left = [amount - paid for amount in (before, *with_tax)] if paid else []
        if line.kind == "net":       # "Net: £1,310" below lines that make 1,310, or with the tax on them
            rates = rate + sum(_share(f"{one.name} {one.cell}")[0] for one in lines if one.kind == "tax" and _share(f"{one.name} {one.cell}"))
            line.kind = "sum" if number and _near(number, [before, *with_tax, *left, whole, *(amount * (1 + rates / 100) for amount in (before, whole))]) else "work"
            if line.kind == "work" and above > 1 and index >= last:
                unsure = "sum"
        elif line.kind == "work" and number and number > 0 and above and not _ONCE.match(plain_digits(line.remark.replace("\u00a0", " ") or line.cell)):
            if _near(number, [*left, *with_tax]) and not _near(number, [0]):
                line.kind = "due" if left else "sum"
                bill.tips.append(f'the page does not count "{line.name}: {line.cell}", because it is {"what is left to pay" if left else "the sum with the tax"}. If it is work, write "{line.name}: 1 x {line.cell}"')
            elif above > 1 and index >= last and _near(number, [before]):
                unsure = "sum"
        elif line.kind == "aside" and number:       # in a list these are gone already
            line.kind = "work"
        if line.fix:
            bill.fixes.append(line.fix)
        elif unsure in _TAKEN and line.kind in ("paid", "off"):
            bill.tips.append(_TAKEN[unsure].format(name=line.name, cell=line.cell))
        elif unsure in _ASK and line.kind == "work" and number is not None:
            bill.fixes.append(f'the bill adds "{line.name}: {line.cell}" to the work. ' + _ASK[unsure].format(name=line.name, cell=line.cell))
        if line.kind == "group":
            sums, below = sums + [below], 0.0
            rows.append([line.name])
            continue
        if line.kind in ("sum", "due"):
            said.append(line)
            continue
        if line.kind == "paid":
            if number:
                bill.paid.append([line.called, line.cell.strip(" -−–()")])
                line.number = abs(line.number)
                paid += 0 if strange else line.number
            continue
        if line.kind == "tax":
            share = _share(f"{line.name} {line.remark} {line.cell}")
            tax += number if number is not None else before * share[0] / 100 if share else 0.0
            if share:
                bill.taxes.append(_with_sign(line.name) if _share(line.name) else f"{line.name} {_with_sign(share[1])}")
                continue
        if line.kind in ("off", "more"):
            share = _share(f"{line.cell} {line.name}") if number is None else None
            if share:
                sign = -1 if line.kind == "off" else 1
                line.number = sign * _in_coins(meant_for(line) * share[0] / 100, money, language)
                line.remark = "" if _share(line.name) else line.cell.strip(" -−–")
                line.cell = ("−" if sign < 0 else "") + write_like(abs(line.number), [money[0], *reader.like] if money else [], language, uses_native_digits(line.cell, language), places=0 if line.number == int(line.number) else 2)
            elif number is not None and line.kind == "off":
                line.cell, line.number = minus(line, line.cell), -abs(number)
        if line.kind == "open" or line.number is None:
            bill.open.append(line.name)
        else:
            before, below, above = before + line.number, below + line.number, above + 1
        if alone:
            cells = line.cells or [line.called, *[""] * (len(bill.columns) - 1)]
            cells[bill.place] = line.cell
            rows.append(cells)
        else:
            rows.append([line.called, line.cell])
    bill.rows = rows
    if given and not bill.taxes and not re.fullmatch(r"(?:no|none|0|0\s*[%٪])", given, re.IGNORECASE):
        if inside:
            bill.notes.append(given[0].upper() + given[1:])
        else:
            bill.taxes = [part.strip() for part in re.split(r"\s*(?:\+|;|\n)\s*", given) if part.strip()]
    if bill.open:
        named = ", ".join(f'"{name}"' for name in bill.open[:3])
        bill.tips.append(f"the page shows no total yet, because {named} {'has' if len(bill.open) == 1 else 'have'} no price")
        return
    if not money:
        return
    rates = [_share(tax)[0] * (-1 if re.search(r"[-−]\s?\d", tax) else 1) for tax in bill.taxes if _share(tax)]
    numbers = with_taxes(round(before, 6), rates, money, language, False)[0]
    total = numbers[-1] if rates else round(before, 6)
    due = round(total - sum(line.number for line in paid_in if not strange), 6)
    if strange:       # nobody can take €100 from $500 without knowing what it was worth
        stated = [line for line in said if line.kind == "due" and line.number is not None]
        said, afterwards = [line for line in said if line not in stated], [line for line in lines[lines.index(strange[0]):] if line.kind == "work"]
        named = f'"{strange[0].name}: {strange[0].cell.strip(" -−–()")}" has another currency or unit than the work'
        if len({line.number for line in stated}) == 1 and not another_money(stated[0].cell, charged) and stated[0].number < total:
            bill.left = stated[0].cell
            bill.tips.append(f'{named}, so the page does not take it off. It shows "{stated[0].name}: {stated[0].cell}" as the notes say it')
        else:
            bill.fixes.append(f'{named}, so the page does not take it off and does not say what is still to pay. If the person said what it was worth in the currency of the work, write that in brackets behind it. '
                              "If not, do not convert it yourself: write the payment as a sentence below the bill, and ask the person")
            if stated:
                bill.fixes.append(f'the page does not show "{stated[0].name}: {stated[0].cell}", because it does not fit the total of {show(total)}. Correct the line that is wrong')
            elif len(afterwards) == 1:       # with money of one kind its amount would tell
                bill.fixes.append(f'the bill adds "{afterwards[0].name}: {afterwards[0].cell}" to the work. If it is what is left to pay, call it "{label("due", language)}"')
    right = [*numbers, total, due, *sums, below, sum(line.number for line in lines if line.number and line.kind in ("work", "free"))]
    if due < 0 <= total:
        bill.fixes.append(f"more is paid ({show(total - due)}) than the lines add up to ({show(total)}). Correct the amount that is wrong")
    for line in said:
        if line.number is not None and not _near(line.number, right):
            work = "" if is_total(line.name) else f'. If it is work, write "{line.name}: 1 x {line.cell}"'
            bill.fixes.append(f'"{line.name}: {line.cell}" is not what the lines add up to ({show(due if line.kind == "due" else total)}). Correct the line that is wrong{work}')
    for payments in parts_of:       # the two halves of the sum
        if len(payments) > 1 and not _near(sum(line.number for line in payments), right):
            named = " + ".join(line.cell for line in payments)
            bill.fixes.append(f"the payments {named} are not what the lines add up to ({show(total)}). Correct the line that is wrong")
    for title, loose in to_pay:
        if loose and not _near(sum(line.number for line in loose), [total, due]):
            bill.fixes.append(f'the page does not take off what stands under "{title}", such as "{loose[0].name}: {loose[0].cell}". If it is paid already, call that part "## Payments received"; if it is still to come, "## Payments due"')
    # A headline with another sum than the bill makes both look wrong.
    heads = {read_number(split_amount(text)[0], reader.sign): text for text in re.findall(r"\S{0,3}\s?\d[\d.,٬٫]*(?:\s?[^\s\d]{1,6})?", facts.title) if is_money(text) and split_amount(text)}
    if len(heads) == 1:
        number, text = next(iter(heads.items()))
        known = [*right, *(abs(line.number) for line in lines if line.number)]
        if number and not _near(number, known) and 0.5 * total < number < 2 * total:
            bill.fixes.append(f"the headline says {(split_amount(text) or (text,))[0].strip(' ,;:.()')}, but the lines add up to {show(total)}. Correct the headline or the line that is wrong")
