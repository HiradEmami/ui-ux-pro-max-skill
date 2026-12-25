"""Figures of the starter pages: read numbers the way people write them, and write them back the same way.

A wrong figure on a finished page is worse than a missing one, so whatever is not one plain number (a range, a time,
"2 x $5") is not read at all, and amounts with different units are never added or drawn to one scale.

- ``read_number(value, decimal)`` and ``parse_number(value, decimal)``: the number in a text, or None.
- ``decimal_sign(cells, language)``: which mark is the decimal sign of a column.
- ``show_number(value, language, native)``: a number with the signs and digits of the language.
- ``units(cells)``: whether amounts may be added up; ``is_percent``, ``is_total`` and ``is_reference`` judge a text.
- ``write_like(value, cells, ...)``: a sum with the sign, the size word and the unit its amounts share.
"""

from math import floor, log10
import re
import unicodedata

from template_starter_words import primary


_NATIVE_DIGITS = {"fa": "۰۱۲۳۴۵۶۷۸۹", "ur": "۰۱۲۳۴۵۶۷۸۹", "ar": "٠١٢٣٤٥٦٧٨٩", "hi": "०१२३४५६७८९"}
_SEPARATORS = {  # thousands, decimal
    "de": (".", ","), "es": (".", ","), "pt": (".", ","), "id": (".", ","), "tr": (".", ","),
    "it": (".", ","), "nl": (".", ","), "vi": (".", ","), "fr": ("\u202f", ","), "ru": ("\u00a0", ","), "pl": ("\u00a0", ","), "fa": ("٬", "٫"), "ar": ("٬", "٫"),
    **dict.fromkeys("da ro hr sr sl bs mk el az ca gl eu is".split(), (".", ",")), **dict.fromkeys("nb no nn sv fi hu bg cs sk uk be lt lv et kk uz ka hy".split(), ("\u00a0", ",")),
    # From Mexico to Peru people write 1,234.50, and in Switzerland 1’234.50.
    **dict.fromkeys("es-mx es-us es-pr es-gt es-hn es-sv es-ni es-pa es-do es-pe".split(), (",", ".")), "de-ch": ("’", "."), "it-ch": ("’", "."),
}
# No page needs a larger number, and sums beyond it break.
LARGEST = 1e100
# Languages of India and its neighbours write 1,50,000: the last three digits, then pairs.
_IN_PAIRS = frozenset(("hi", "bn", "mr", "ne", "pa", "gu", "ta", "te", "kn", "ml"))


def _separators(language):
    return _SEPARATORS.get(language.lower()) or _SEPARATORS.get(primary(language), (",", "."))


CURRENCY = "$£€¥₹₺₽₩﷼฿₫₦₱₴₪৳₨₵₡₸₲₮₾"
# Hyphens and minus signs that look alike: hyphen, non-breaking hyphen, minus, small and wide hyphen.
_DASHES = str.maketrans(dict.fromkeys("\u2010\u2011\u2212\ufe63\uff0d", "-"))
_NUMBER = re.compile(r"[-+]?(?:\d[\d.,٬٫\s\u00a0\u202f'’]*|[.٫]\d+)")
# The dot of "Rs.500", "KD.1.250", "S/.900" and "₹.500" belongs to the currency. In "$.50" it is a decimal sign.
_SHORT_FORM = re.compile(r"(?:(?<=[^\W\d_])|(?<=[\u0900-\u0dff₹₨৳₦₱₵₡₸])|(?<=\b[SB]/))\.(?=\s*\d)", re.IGNORECASE)
_GROUPED = re.compile(r"[-+]?\d{1,3}(?:[\s\u00a0\u202f'’]\d{3})+(?:[.,٫]\d+)?")

# What may stand around a number. Each list holds the names of one unit, in the languages people write here.
_MONEY = {name: sign for sign, names in {
    "$": "$ us$ usd dollar dollars dólar dólares dolar دلار دولار डॉलर", "€": "€ eur euro euros یورو يورو евро", "£": "£ gbp", "¢": "¢ ct cent cents p pence penny sen céntimos centimes",
    "₹": "₹ inr rs rupee rupees रुपये रुपए रु", "¥": "¥ jpy cny rmb yen yuan 円 元", "₺": "₺ try tl lira", "₽": "₽ rub руб рублей рубля", "₩": "₩ krw 원", "₫": "₫ vnd đ đồng", "₱": "₱ php",
    "₦": "₦ ngn naira", "฿": "฿ thb baht บาท", "﷼": "﷼ irr rial ریال", "toman": "toman tomans تومان تومن", "RM": "rm myr ringgit", "Rp": "rp idr rupiah", "R$": "r$ brl reais",
    "AED": "aed dh dhs درهم د.إ", "SAR": "sar ريال ر.س", "KD": "kd kwd د.ك", "JD": "jd jod د.أ", "BD": "bd bhd د.ب", "OMR": "omr ر.ع", "LD": "ld lyd د.ل", "QAR": "qar", "EGP": "egp جنيه ج.م", "dinar": "dinar دينار دینار دنانير",
    "TND": "tnd dt د.ت", "MAD": "mad", "CHF": "chf fr.", "kr": "kr sek nok dkk", "zł": "zł zl pln", "Kč": "kč czk", "RON": "ron lei", "HUF": "huf ft", "BGN": "bgn лв", "RSD": "rsd din", "CFA": "fcfa cfa xof xaf", "RD$": "rd$ dop", "CA$": "ca$ cad", "A$": "a$ aud", "S$": "s$ sgd",
    "HK$": "hk$ hkd", "NZ$": "nz$ nzd", "MXN": "mxn", "ZAR": "zar", "KSh": "ksh kes", "PKR": "pkr ₨ روپے روپیہ روپیے", "BDT": "৳ bdt taka", "₴": "₴ uah грн", "₪": "₪ ils nis", "GHS": "ghs ₵", "₡": "₡ crc", "₸": "₸ kzt", "₲": "₲ pyg", "₮": "₮ mnt", "₾": "₾ gel", "BTC": "btc",
}.items() for name in names.split()}
_SCALES = {name: size for size, names in {
    "K": "k thousand tsd mil mille mila ribu rb bin тыс هزار ألف آلاف हज़ार हजार ہزار 千 천 nghìn", "10K": "万 萬 만", "M": "m mn mm mio million millions juta jt milyon milhão milhões millón millones milioni mln млн میلیون مليون ملايين ملین triệu",
    "100M": "亿 億 억", "B": "b bn billion billions miliar milyar bilion mrd milliard milliards milliarde milliarden miliardi млрд میلیارد مليار tỷ", "T": "tn trillion triliun trilyon تریلیون",
    "lakh": "lakh lakhs لاکھ लाख", "crore": "cr crore crores کروڑ करोड़ करोड़",
}.items() for name in names.split()}
_MEASURES = {name: unit for unit, names in {
    "%": "% ٪ percent pct prozent persen peratus درصد بالمئة بالمائة प्रतिशत فیصد процент процента процентов",
    "kg": "kg kilo kilos kilogram kilograms kilogramm kilogramme kilogrammes کیلو کیلوگرم كيلو كيلوغرام كجم किलो किलोग्राम кг 公斤", "g": "g gr gram grams gramm gramme grammes gramos gramas grammi گرم غرام جرام ग्राम г 克", "mg": "mg",
    "lb": "lb lbs", "oz": "oz ounce ounces", "t": "t ton tons tonne tonnes tonnen toneladas تن طن тонн", "l": "l litre litres liter liters litro litros litri لیتر لتر लीटर л", "ml": "ml cc", "cl": "cl", "dl": "dl",
    "km": "km kilometre kilometres kilometer kilometers kilometros kilómetros کیلومتر كيلومتر كم км", "metre": "metre metres meter meters metro metros mètre mètres متر أمتار", "cm": "cm سانتیمتر سانت سم", "millimetre": "millimetre millimeter",
    "ft": "ft foot feet", "inch": "inch inches", "mile": "mile miles", "yard": "yard yards yd", "acre": "acre acres", "hectare": "ha hectare hectares هکتار",
    "bit": "kbps mbps gbps", "KB": "kb kib", "MB": "mb mib مگابایت", "GB": "gb gib گیگ گیگابایت", "TB": "tb tib", "byte": "byte bytes",
    "W": "w watt watts", "kW": "kw", "MW": "mw", "Wh": "wh", "kWh": "kwh", "MWh": "mwh", "kcal": "kcal cal calories calorías کالری سعرة", "kJ": "kj",
    "second": "s sec secs second seconds sekunde sekunden sek segundo segundos seconde secondes detik ثانیه ثانية ثوان सेकंड секунд сек 秒 초 giây",
    "minute": "min mins minute minutes minuten minuto minutos minuti minuut minit menit dakika минут минуты минута мин minuta minuty minut دقیقه دقيقة دقائق मिनट 分 分钟 分鐘 분 phút",
    "hour": "h hr hrs hour hours stunde stunden std hora horas heure heures ora ore uur uren jam час часа часов ч godzina godziny godzin ساعت ساعة ساعات घंटे घंटा 小时 小時 時間 시간 giờ", "saat": "saat",
    "day": "day days tag tage tagen día días dia dias jour jours giorno giorni dag dagen hari gün день дня дней dzień dni روز يوم أيام दिन 天 日 일 ngày",
    "week": "week weeks wk wks woche wochen semana semanas semaine semaines settimana settimane weken minggu hafta неделя недели недель tydzień tygodnie tygodni هفته أسبوع أسابيع सप्ताह हफ्ते 周 週 주 tuần",
    "month": "month months mo mos mth monat monate monaten mes meses mês mois mese mesi maand maanden bulan ay месяц месяца месяцев miesiąc miesiące miesięcy ماه شهر أشهر महीने महीना 月 개월 tháng",
    "year": "year years yr yrs jahr jahre jahren año años ano anos an ans année années anno anni jaar tahun yıl год года лет rok lata lat سال سنة سنوات वर्ष साल 年 년 năm",
}.items() for name in names.split()}
_EAST = r"\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af"
_WORD = re.compile(rf"[^\W\d_](?:\.[^\W\d_])+|[A-Za-z]{{1,2}}\$|[{CURRENCY}¢%٪]|[{_EAST}]+|(?:(?![{_EAST}])[^\W\d_]|[\u0900-\u0963])+")
_EAST_NAMES = sorted((name for table in (_MONEY, _SCALES, _MEASURES) for name in table if re.match(f"[{_EAST}]", name)), key=len, reverse=True)

_CODES = "|".join(sorted((re.escape(name) for name in _MONEY if name.isascii() and 2 <= len(name) <= 4), key=len, reverse=True))
# A minus may stand before any currency. Accountants write a negative amount in parentheses, and some programs as 20-.
_BELOW = r"(?:[-–—]|(?:minus|menos(?! de\b)|meno(?! di\b)|moins(?! de\b)|минус|eksi|tolak|منفی|سالب|ناقص)\s|[减減]|マイナス)"
_MINUS = re.compile(rf"\s*{_BELOW}([^\d()–—-]*?)[.٫]?\d", re.IGNORECASE)
_NEGATIVE = (re.compile(r"([^\d()]*)\(\s*-?([^\d()]*)[.٫]?\d[\d.,٬٫'’\s\u00a0\u202f]*([^\d()]*)\)([^\d()]*)"),
             re.compile(r"([^\d()-]*)\d[\d.,٬٫'’]*(?<=\d)([^\d().,-]*)-([^\d()-]*)"))
# 7:30, 1/2, 3x40, 2026-03-14 and "2 h 30 min" are not one plain number.
_NOT_PLAIN = re.compile(r"\d\s*[:/]\s*\d|\d[eE][+-]?\d|[½¼¾⅓⅔]|\d\s*(?:h\s*\d|m\s*\d\d)", re.IGNORECASE)
_FACTOR = re.compile(r"\d\s*[x×]\s*\d|\d\S*\s+[x×]\s?\d", re.IGNORECASE)       # 3x40 and $15 x2; "$12 (10x15 cm)" is the price of one thing
_DECIMALS = re.compile(r"(?<![\d.,٬٫])(?:0([.,٫])\d+|\d+([.,٫])(?:\d\d?|\d{4,}))(?!\d|[.,٬٫]\d)")
_THREE = re.compile(r"(?<![\d.,٬٫])\d{1,3}([.,])\d{3}(?!\d|[.,٬٫]\d)")
_IN_THOUSANDTHS = frozenset(("KD", "JD", "BD", "OMR", "TND", "LD"))      # a dinar has a thousand fils, so 1.500 is one and a half


def plain_digits(text):
    """Turn any script's decimal digits into 0 to 9."""
    return "".join(str(unicodedata.digit(char)) if char.isdigit() and unicodedata.digit(char, None) is not None else char
                   for char in text)


def _plain(text):
    """The same text, sign for sign, with the digits 0 to 9, one kind of minus and no dot after a currency."""
    return _SHORT_FORM.sub(" ", plain_digits(text).translate(_DASHES))


# Reading ----------------------------------------------------------------------------------------------------

def _spread(cells, decimal):
    """How many times the largest number is larger than the smallest, when ``decimal`` is the decimal sign."""
    numbers = [abs(number) for number in (read_number(cell, decimal) for cell in cells) if number]
    return max(numbers) / min(numbers) if numbers else 1


# Prices in these have no cents: rupiah, won, dong, rial, toman, forint, guarani, and the francs of Africa.
_WHOLE = frozenset(("Rp", "₩", "₫", "﷼", "toman", "HUF", "₲"))


def with_taxes(total, rates, cells, language, native, unit=""):
    """Return a total, the amount of each tax on it, given in percent, and the sum of them all: as numbers, and as they are written."""
    texts = [cell for cell in cells if isinstance(cell, str)]
    coins = {sign for cell in texts for sign in _around(cell)[0]}
    whole = coins & _WHOLE or primary(language) == "ja" or any(re.search(r"\b(?:F ?CFA|CFA|XOF|XAF|CLP|ISK)\b", cell) for cell in texts)
    cents = 0 if whole and total == int(total) else 3 if coins and coins <= _IN_THOUSANDTHS else 2
    taxes = [(-1 if rate < 0 else 1) * floor(round(abs(total * rate) / 100 * 10 ** cents, 6) + 0.5) / 10 ** cents for rate in rates]
    numbers = [total, *taxes, round(total + sum(taxes), 6)]
    places = 0 if all(number == int(number) for number in numbers) else cents
    return numbers, [write_like(number, cells, language, native, places=places, unit=unit) for number in numbers]


# Nobody counts a quarter of a visitor, so "1,250 Besucher" are more than a thousand on a German page too.
_COUNTED = re.compile(
    r"\b(?:people|persons?|visit\w*|guests?|customers?|clients?|users?|followers?|members?|pupils|students|votes?|copies|pieces|pcs|besuch\w*|gäste|kunden|personen|menschen|einwohner|schüler\w*|stimmen|stück|habitantes|clientes?|alumnos"
    r"|personas|votos|personnes|habitants|élèves|visitatori|persone|clienti|abitanti|bezoekers|klanten|inwoners|ziyaretçi|kişi|müşteri|orang|pengunjung|pelanggan|người|khách|посетител\w*|человек|клиент\w*|osób|klient\w*|pessoas|alunos)\b", re.IGNORECASE)


def decimal_sign(cells, language="", unit=""):
    """Say which mark is the decimal sign of a column, so that 1.250 next to 0.750 is not read as 1250; "" when none shows.

    A cell that proves it decides. Without one, 1.250 means what a reader of the language would read. ``unit`` is what
    stands beside every number of a chart, or the heading of a column, such as "Amount (€)".
    """
    whole = [str(abs(cell)) for cell in cells if isinstance(cell, int) and not isinstance(cell, bool) and cell]
    cells = [_plain(cell) for cell in cells if isinstance(cell, str)]
    if any("٫" in cell for cell in cells):
        return "."
    for cell in cells:
        both = re.search(r"\d([.,])\d{3}([.,])\d", cell)
        if both and both[1] != both[2]:
            return both[2]
        after_groups = re.search(r"\d[\s\u00a0\u202f'’]\d{3}([.,])\d", cell)
        if after_groups:
            return after_groups[1]
    for cell in cells:
        match = _DECIMALS.search(cell)
        if match:
            return match[1] or match[2]
    for cell in cells:
        twice = re.search(r"\d([.,])\d{3}\1\d{3}(?!\d)", cell)
        if twice:
            return "," if twice[1] == "." else "."
    marks = {mark for cell in cells for mark in _THREE.findall(cell)}
    if len(marks) != 1:
        return ""
    mark = marks.pop()
    other = "," if mark == "." else "."
    unit = re.sub(r"\bft\b", "feet", unit)         # Ft is the forint
    beside = [_around(cell) for cell in (f"1 {unit}", f"{unit} 1")] if unit else []
    around = [_around(cell) for cell in cells] + beside
    money = {sign for part in around for sign in part[0]}
    own = _separators(language)[1].replace("٫", ".") if language else ""
    if money and money <= _IN_THOUSANDTHS and own:
        # In Tunis "3.500 DT" is the price of a coffee and "35.000 DT" that of a car, so the amounts around it decide.
        return mark if mark == own or mark == "." and _spread(cells, mark) <= _spread(cells, other) * (1 + 1e-9) else other
    if mark != own or any(_around(cell)[0] for cell in cells):       # "1,250 €" is no price with three decimals
        return other if own else ""
    if money and mark == "," and not any(part[1] or part[2] for part in beside):       # but 1,799 €/l and 1,250 Mio. € have three, and so has a rate of $1.085
        return other
    # English habits slip into other languages. The amounts around it tell: 1,250 stands beside 2 as one and a quarter, and beside 900 as a thousand.
    parts, groups = _spread(cells + whole, mark), _spread(cells + whole, other)
    if _COUNTED.search(" ".join((*cells, unit))):
        return other
    if any(part[2] for part in around):             # 1,250 kg
        return mark if parts <= groups * (1 + 1e-9) else other       # both are the same but for the last binary digit when every number has three decimals
    if whole or any(re.fullmatch(r"\D*[1-9]\d*\D*", cell) for cell in cells):        # whoever writes three decimals mostly writes them in every row
        return other if groups < 10 * parts else mark
    return other if parts >= 10 * groups else mark


def own_decimals(number):
    """How many decimals a number needs, six at most."""
    return len(f"{float(number):.6f}".rstrip("0").split(".")[1])


def _is_negative(plain):
    """Say whether an amount without a leading minus is below zero: ($50), (50 ريال), 50- and, in Japan, ▲500円."""
    for shape in _NEGATIVE:
        match = shape.fullmatch(plain)
        if match and all(_known(word, _MONEY) or word in "%٪" for word in _words(" ".join(match.groups()))):
            return True
    return bool(re.match(r"\s*[▲△]", plain) and re.search("[¥円]", plain))


def read_number(value, decimal=""):
    """Return the one number in ``value`` as a float, or None. Accepts 1,240, 1.240,5, $4,860, -$120, ($120), 12% and ۱۲۳."""
    return parse_number(value, decimal)[0]


def parse_number(value, decimal=""):
    """Return (number, digits after the decimal sign) of the number in ``value``, or (None, 0) when it is not one plain number."""
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return (float(value), own_decimals(value)) if abs(value) <= LARGEST else (None, 0)
    if not isinstance(value, str):
        return None, 0
    plain = _plain(value)
    match = _NUMBER.search(plain)
    if not match or _NOT_PLAIN.search(plain) or _FACTOR.search(re.sub(r"\([^()]*\)", "", plain)):
        return None, 0
    minus = _MINUS.match(plain)
    if minus and len(re.findall(r"[^\W\d_]", minus[1])) > 4 and not _around(plain)[0]:       # "- about 500 people" is no amount below zero
        return None, 0
    # A second number makes a range, a product or a date of it: 3-5, 2 x $5, 1 kg 500 g. A remark in parentheses and CO2 do not.
    behind = re.sub(r"\([^()]*\)?", "", plain[match.end():])
    if re.search(rf"(?<![^\W_])\d|(?<![^\W\d_])(?:{_CODES})\d", behind, re.IGNORECASE):       # and neither do "2 x RM300" and "3 days, RM300"
        return None, 0
    text = match[0].strip(" \t\n\u00a0\u202f'’").rstrip(".,٬٫").strip()
    if re.search(r"[\s\u00a0\u202f'’]", text):
        if not _GROUPED.fullmatch(text):        # 5'11 and 12 34 are no thousands
            return None, 0
        text = re.sub(r"[\s\u00a0\u202f'’]", "", text)
        text, places = _split_at(text, max(text.rfind("."), text.rfind(","), text.rfind("٫")))
    elif "٫" in text:
        text, places = _split_at(text, text.rfind("٫"))
    else:
        text = text.replace("٬", "")
        last = max(text.rfind("."), text.rfind(","))
        mark, tail = text[last:last + 1], text[last + 1:]
        # 1,240 and 1.240 are thousands, unless the column says otherwise; 12.5, 0.125 and 1.240,5 have a decimal part.
        alone = {".", ","} - {mark} and not ({".", ","} - {mark}) & set(text)
        grouped = len(tail) == 3 and alone and not text.lstrip("+-").startswith(("0", ".")) and mark != decimal
        text, places = _split_at(text, -1 if last < 0 or text.count(mark) > 1 or grouped else last)
    try:
        number = float(text)
    except ValueError:
        return None, 0
    if abs(number) > LARGEST:
        return None, 0
    return (-abs(number) if minus or _is_negative(plain) else number), places


def _split_at(text, place):
    """Remove every mark but the decimal sign at ``place`` (-1 for none). Returns (text for float, number of decimals)."""
    whole, tail = (text, "") if place < 0 else (text[:place], text[place + 1:])
    return re.sub(r"[.,٬٫]", "", whole) + ("." + tail if tail else ""), len(tail)


# Writing ----------------------------------------------------------------------------------------------------

def uses_native_digits(text, language):
    """Say whether numbers this module writes should use the language's own digits: follow the author's text."""
    digits = _NATIVE_DIGITS.get(primary(language))
    if not digits:
        return False
    native = sum(char in digits for char in text)
    latin = sum(char in "0123456789" for char in text)
    return native >= latin and (native > 0 or primary(language) in ("fa", "ar"))


def show_number(value, language, native=False, places=None, marks=None, pairs=None):
    """Write a number the way the language groups it.

    At most two decimals, or two telling digits when the number is smaller than 0.1. ``places`` asks for an exact
    number of decimals, ``marks`` for other signs than those of the language: (thousands, decimal), and ``pairs``
    for lakhs and crores (True) or thousands (False), whatever the language does.
    """
    value = float(value)
    digits = 2 if places is None else places
    if places is None and 0 < abs(value) < 0.1:
        digits = min(9, 1 - floor(log10(abs(value))))
    text = f"{value:,.{digits}f}"
    if places is None and "." in text:
        text = text.rstrip("0").rstrip(".")
    if not text.strip("-0.,"):
        text = text.lstrip("-")
    primary_language = primary(language)
    if primary_language in _IN_PAIRS if pairs is None else pairs:
        text = re.sub(r"\d+(?:,\d{3})+", lambda match: re.sub(r"(?<=\d)(?=(?:\d\d)*\d{3}\Z)", ",", match[0].replace(",", "")), text)
    if marks is None and primary_language in _SEPARATORS and (native or primary_language not in ("fa", "ar")):
        marks = _separators(language)
    if marks:
        text = text.replace(",", "\0").replace(".", marks[1]).replace("\0", marks[0])
    if native:
        text = to_native(text, language)
    return text.replace("-", "−")


_SIGN_LAST = frozenset(("es", "de", "fr", "it", "pt", "pl"))
_WITH_POINT = re.compile(r"\d{1,3}(?:,\d{3})+(?:\.\d{1,2})?|\d+\.\d{1,2}")
_IN_TEXT = r"\d+(?:[.,'’\u202f\u00a0]\d+)*"
_EURO_FIRST = re.compile(rf"(?<![\w€])€\s?({_IN_TEXT}(?:\s?[–-]\s?{_IN_TEXT})?)(?![\d%]|[.,]\d)(?!\s?(?:m(?:il|io|rd|rds|ln)?|k|bn|tsd|mi|tys)(?![^\W\d_]|\.?\d)|\s?(?:mil|Mio|Mrd|Tsd)\w*)", re.IGNORECASE)


def as_read_there(text, language):
    """Write amounts in euros the way readers of the language do: €1,466.52 is 1.466,52 € on a Spanish page."""
    thousands, decimal = _separators(language)
    if "€" not in text or decimal != ",":
        return text

    if not thousands.strip():       # "€1 450" is one number where a blank stands between the thousands
        text = re.sub(r"(?<=€)\s?\d{1,3}(?: \d{3})+(?!\d)", lambda match: match[0].replace(" ", thousands), text)

    def turned(match):
        return match[0].replace(",", "\0").replace(".", decimal).replace("\0", thousands) if _WITH_POINT.fullmatch(match[0]) else match[0]
    text = re.sub(rf"(€\s?{_IN_TEXT}\s?[–-]\s?)({_IN_TEXT})(?![\d%])", lambda match: match[1] + (match[2].replace(".", decimal) if re.fullmatch(r"\d+\.\d\d", match[2]) else match[2]), text)       # the second price of "€13.50-15.00"
    text = re.sub(rf"(?<=€){_IN_TEXT}(?![\d%])|(?<=€\s){_IN_TEXT}(?![\d%])|(?<![\d.,€]){_IN_TEXT}(?=\s?€)", turned, text)
    return _EURO_FIRST.sub("\\1\u00a0€", text) if primary(language) in _SIGN_LAST else text


def to_native(text, language):
    digits = _NATIVE_DIGITS.get(primary(language))
    return text.translate({ord("0") + index: digit for index, digit in enumerate(digits)}) if digits else text


# Units ------------------------------------------------------------------------------------------------------

def _words(text):
    """The words and signs of a text, folded. A run of Chinese, Japanese or Korean is cut at the units it holds."""
    found = []
    for word in _WORD.findall(text.casefold()):
        if re.match(f"[{_EAST}]", word):
            while word:
                name = next((name for name in _EAST_NAMES if word.startswith(name)), word[0])
                found.append(name)
                word = word[len(name):]
        else:
            found.append(word)
    return found


def _known(word, table):
    return table.get(word) or (table.get(word[:-1]) if len(word) > 3 and word.endswith("s") else None)


def _parts(cell):
    """Split a written value into the text before its number and the text after it, without a remark in parentheses."""
    match = _NUMBER.search(_plain(cell))
    if not match:
        return cell, ""
    end = match.start() + len(match[0].rstrip(" \t\n\u00a0\u202f'’.,"))
    before = re.sub(rf"\A\s*(?:[−+‑(▲△]|{_BELOW})\s*-?|[-−–+‑(]\s*\Z", "", cell[:match.start()], flags=re.IGNORECASE)
    return before, re.sub(r"\s*\([^()]*\)?|\)|(?<!\w)-\s*\Z", "", cell[end:])


def _around(cell):
    """Return what stands around the number of a written value: (currencies, sizes, measures, whether another word follows it)."""
    before, after = _parts(cell)
    first = _words(before)[-2:]
    after, stroke, per = re.sub(r"(?<!\w)p(?=\s?/)", "", after).partition("/")       # "p/m" is a month, not a penny
    words, per = _words(after)[:3], _words(per)[:1] if stroke else []
    money = {_known(word, _MONEY) for word in first + words} - {None}
    if len(money) == 2:       # "$1,500 CAD" and "Rs 1,500 PKR" are one currency each, and "$20 per ft" is no forint
        money.discard("HUF")
        money -= {"$"} if money & _DOLLARS else {"₹"} if "PKR" in money else {"£"} if "EGP" in money else set()
    if "₹" in money:        # ₹50 L is fifty lakh
        words = ["lakh" if word == "l" else word for word in words]
    # The size word stands right after the number, or after the currency: 1.2 M, 5 USD million.
    sizes = {_known(word, _SCALES) for word in words[:2]} - {None}
    rest = [word for word in words if not _known(word, _MONEY)]
    timed = [word for index, word in enumerate(rest[:2]) if not (word == "an" and index + 1 < len(rest))]        # "500 € par an", but "$20 an item"
    measures = {_known(word, _MEASURES) for word in timed} - {None} | {_known(word, _MEASURES) or f"/{word}" for word in per}
    return money, sizes, measures, bool(words) and not (money or sizes or measures)


_DOLLARS = frozenset(("CA$", "A$", "S$", "HK$", "NZ$", "MXN", "RD$"))
_TIMES = frozenset(("hour", "day", "week", "month", "year", "/m", "/h", "/d", "/w", "/y"))


def once_and_again(cells):
    """Say whether some amounts are for a month or an hour and others are not: "$500" and "$20 a month" have no sum."""
    paid = [bool(part[2] & _TIMES) for part in (_around(cell) for cell in cells if isinstance(cell, str) and re.search(r"\d", cell)) if part[0]]
    return any(paid) and not all(paid)


def units(cells):
    """Return (whether the amounts have different units, the measures and sizes they have).

    "$20" next to "30" is fine, and "5 kg" next to "3", but "$1.2M" next to "$900" is not. Words nobody knows as a unit,
    such as "adults" and "children", may stand together; next to a known unit they are something else.
    """
    found = [_around(cell) for cell in cells if isinstance(cell, str) and re.search(r"\d", cell)]
    money = set().union(*(part[0] for part in found)) if found else set()
    sizes = {frozenset(part[1]) for part in found}
    if any(isinstance(cell, (int, float)) and not isinstance(cell, bool) for cell in cells):
        sizes.add(frozenset())
    # In a price, "per kg" or "a month" says what it is for, so $5 a month and $60 a year do not add up either.
    measures = {frozenset(part[2]) for part in found if part[2] and not part[0]}
    paid_for = {frozenset(part[2]) for part in found if part[2] and part[0]}
    other = any(part[3] for part in found)
    mixed = len(money) > 1 or len(sizes) > 1 or len(measures) > 1 or len(paid_for) > 1 or bool(measures) and (other or bool(money))
    return mixed, set().union(*sizes, *measures)


# What a sign or a name of money may stand for. "$" on a bill from Toronto is a Canadian dollar, and "Rs" is written in five countries.
_MAY_MEAN = tuple((re.compile(rf"(?<![^\W\d_])(?:{names})(?![^\W\d_])", re.IGNORECASE), frozenset(signs.split())) for names, signs in (
    (r"US\$|USD|US dollars?", "USD"), (r"CA\$|CAD", "CAD"), (r"A\$|AUD", "AUD"), (r"S\$|SGD", "SGD"), (r"HK\$|HKD", "HKD"), (r"NZ\$|NZD", "NZD"), (r"MXN", "MXN"), (r"RD\$|DOP", "DOP"), (r"₱|PHP", "PHP"), (r"COP|CLP|ARS|UYU", "$$"),
    (r"pesos?", "MXN DOP PHP $$"), (r"\$|dollars?", "USD CAD AUD SGD HKD NZD MXN DOP $$"), (r"₹|INR", "INR"), (r"PKR|LKR|NPR|MUR", "PKR"), (r"₨|rs\.?|rupees?", "INR PKR"), (r"EGP", "EGP"), (r"GBP|quid", "GBP"), (r"£|pounds?", "GBP EGP"),
    (r"KWD|KD", "KWD"), (r"JOD|JD", "JOD"), (r"BHD|BD", "BHD"), (r"LYD|LD", "LYD"), (r"TND|DT", "TND"), (r"RSD|DIN", "RSD"), (r"dinars?|دينار|دینار|دنانير", "KWD JOD BHD LYD TND RSD"),
    (r"AED|dhs", "AED"), (r"MAD", "MAD"), (r"dh|dirhams?|درهم", "AED MAD"), (r"SAR", "SAR"), (r"QAR", "QAR"), (r"OMR", "OMR"), (r"IRR|ریال", "IRR"), (r"﷼|riyals?|ريال", "SAR QAR OMR IRR"), (r"CHF", "CHF"), (r"FCFA|CFA|XOF|XAF", "CFA"),
    (r"fr\.|francs?|franken", "CHF CFA"), (r"SEK", "SEK"), (r"NOK", "NOK"), (r"DKK", "DKK"), (r"Kč|CZK|korun\w?", "CZK"), (r"kr|kron(?:a|e|er|or)", "SEK NOK DKK"), (r"JPY|yen|円", "JPY"), (r"CNY|RMB|yuan|元", "CNY"), (r"¥", "JPY CNY"),
    (r"zł|PLN|zl|zlot(?:y|ys|ych|e)", "PLN"), (r"ZAR|rands?", "ZAR"), (r"KSh|KES", "KES"), (r"shillings?", "KES TZS UGX")))


def _coins(cell):
    """The currencies that an amount may have, none when it names no currency."""
    plain = _plain(cell)
    named = [signs for name, signs in _MAY_MEAN if name.search(plain)]
    if len(named) > 1 and frozenset.intersection(*named):       # "$9,000 CAD" is Canadian
        return frozenset.intersection(*named)
    return named[0] if named else frozenset(_around(cell)[0])


def another_money(cell, others):
    """Say whether an amount has another currency or another size than the others, such as €100 beside $500, so that nobody can take it from them."""
    if not isinstance(cell, str):
        return False
    others = [other for other in others if isinstance(other, str) and re.search(r"\d", other)]
    own, size, theirs = _coins(cell), _around(cell)[1], [_coins(other) for other in others]
    if any(one and two and not one & two for one in theirs for two in theirs):       # the work itself has no sum
        return False
    return any(own and their and not own & their or size != _around(other)[1] for other, their in zip(others, theirs))


def under_heading(cells, heading):
    """The amounts of a column with the currency that only its heading names, such as "Amount ($)"."""
    cells = [cell for cell in cells if isinstance(cell, str)]
    known = [word for word in re.sub(r"[()\[\]]", " ", heading).split() if _coins(f"1 {word}") or _known(word.casefold(), _SCALES)]
    return cells if any(_coins(cell) for cell in cells) else [" ".join([cell, *known]) for cell in cells]


_WORTH = re.compile(
    r"(?:(?:=|≈|~|that is|which is|which was|it was|worth|equals|equal to|equivalent to|about|around|approx\.?|approximately|circa|ca\.?|i\.e\.|c'est-à-dire|soit|environ|das sind|entspricht|umgerechnet|etwa|rund"
    r"|equivale a|equivalentes? a|es decir|o sea|unos|pari a|cioè|isto é|ou seja|cerca de|czyli|około|ok\.|yaklaşık|sekitar|setara(?: dengan)?|kira-kira|iaitu|yaitu|معادل|یعنی|حدود|أي|ما يعادل|то есть|около|примерно|लगभग|यानी)\s*)+", re.IGNORECASE)


def worth_in(remark, others):
    """What a payment in other money was worth, when a remark says that and nothing else: "$108" in "3 May, about $108". Returns it and the rest."""
    parts, found = [part.strip() for part in re.split(r"[,،;]\s+|\n", remark) if part.strip()], []
    for part in parts:
        bare = _WORTH.sub("", part, count=1).strip() if _WORTH.match(part) else part
        plain = _plain(bare).casefold()
        only = all(_known(word, _MONEY) or _known(word, _SCALES) or word == "us" for word in re.findall(r"[^\s\d.,'’٬٫+-]+", plain))
        if only and _coins(bare) and read_number(bare) and not another_money(bare, others):       # and not "rate $1.08" or "$392 left"
            found.append((bare, part))
    if len(found) != 1:
        return "", remark
    return found[0][0], ", ".join(part for part in parts if part != found[0][1])


_PERCENT = re.compile(r"[%٪]|\b(?:per ?cent|pct|prozent|por ?cien(?:to)?|por ?cento|pour ?cent|persen|peratus|yüzde|процент\w*)\b|درصد|بالمئة|بالمائة|في المئة|प्रतिशत|فیصد", re.IGNORECASE)


# "> two years" and "> RM 100" say how much, "> Two thumbs up!" and "> We loved it" are what somebody said.
_COUNTS = frozenset(("two three four five six seven eight nine ten twelve fifteen twenty thirty forty fifty hundred thousand average zwei drei vier fünf sechs sieben acht neun zehn zwanzig hundert "
                     "dos tres cuatro cinco seis siete ocho nueve diez veinte cien deux trois quatre cinq sept huit neuf dix vingt cent dois três quatro dez vinte cem due tre quattro cinque dieci cento "
                     "dua tiga empat lima enam tujuh lapan delapan sembilan sepuluh puluh seratus iki üç dört beş altı yedi sekiz dokuz on yirmi yüz два две три четыре пять десять сто "
                     "دو سه چهار پنج شش هفت هشت نه ده بیست صد ثلاث ثلاثة أربع أربعة خمس خمسة عشر عشرة مئة दो तीन चार पांच पाँच दस सौ").split())
_SHARES = frozenset(("half third thirds quarter quarters twice double halb hälfte drittel viertel doppelt mitad medio tercio tercios cuarto cuartos doble moitié tiers quart quarts double metade terço terços metà terzo terzi "
                     "setengah separuh sepertiga perempat yarım yarısı половина треть трети четверть نیم نیمی نصف ثلث سوم چهارم ربع आधा आधे").split())
_ONE = frozenset("one a an ein eine einen un una une um uma satu bir один одна یک واحد एक".split())
_SHORT_AMOUNT = re.compile(rf"[-+~≈]?\s*(?:(?:{_CODES}|tk|[SB]/|U\$S|[^\W\d_](?:\.[^\W\d_])+)\.?\s*|[A-Za-z]{{0,2}}[{CURRENCY}]\.?\s*)?[.٫]?\d", re.IGNORECASE)
# R500, LKR 5,000 and TSh 10,000, but not "In 2019". And "Age 65: free entry", "Size 42".
_CODED_AMOUNT = re.compile(r"[^\W\d_]{1,3}\d|[A-Z]\w{0,2}[A-Z]\w{0,2}\.?\s?\d|[^\W\d_]+ \d+(?:[.,]\d+)?\s*(?::|\Z)")


def begins_with_amount(text):
    """Say whether a text starts with an amount: 5 kg, RM 100, $20, two years, half of the guests.

    What only may be one counts as one, for a lost "more than" changes the meaning, and a sign too many does not.
    """
    plain = _plain(text).strip()
    if _SHORT_AMOUNT.match(plain) or _CODED_AMOUNT.match(plain):
        return True
    words = re.findall(r"[^\W\d_]+", plain.casefold())
    if not words or re.search(r"!\W*\Z", plain):
        return False
    sentence = bool(re.search(r"[.?…。？؟۔।]\W*\Z", plain))
    named = len(words) > 1 and _known(words[1], {**_MEASURES, **_SCALES}) is not None
    if words[0] in _SHARES or words[0] in _COUNTS | _ONE and len(words) > 1 and words[1] in _SHARES:
        return True
    return words[0] in _COUNTS and (named and not (sentence and len(words) > 5) or not sentence and len(words) < 5) or words[0] in _ONE and named and not sentence


def holds_words(text, words):
    """Say whether a text says some words: "Lea's party" says "Lea", and "Please come" does not."""
    plain = lambda said: " ".join(re.findall(r"[^\W_]+", said.casefold()))
    if re.search(r"[\u0e00-\u0eff\u1000-\u109f\u1780-\u17ff\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]", words):       # these scripts put no blanks between words
        return words.casefold() in text.casefold()
    return f" {plain(words)} " in f" {plain(text)} "


_FEET = re.compile(r"\b(?:sq|square|cu|cubic|lin|linear|running|board)\.?\s?(?:ft|feet|foot)\b", re.IGNORECASE)


def is_money(text):
    """Say whether a text is one amount of money: $18, 4,50 €, ۲۰ هزار تومان. "120 sq ft" are no forints."""
    return bool(_around(text)[0]) and read_number(text) is not None and not _FEET.search(text)


def is_percent(value):
    if not isinstance(value, str):
        return False
    bare = re.sub(r"\([^()]*\)", " ", value)       # "$600 (60%)" is an amount
    return bool(_PERCENT.search(bare if re.search(r"\d", bare) else value))


_TOTAL = re.compile(
    r"(?:[^\W\d_]+[ -])?(?:sub|sous)?[ -]?tot(?:al|ale|als|aal)\b|(?:amount|balance|total) (?:due|payable|owed)\b|to pay\W*\Z|sum\W*\Z"
    r"|(?:gesamt|zwischen|end)\w*(?:summe|betrag)\b|(?:ins)?gesamt\W*\Z|summe\W*\Z|som(?:me|ma|a)\W*\Z|suma\W*\Z|razem\b|łącznie\b|(?:genel |ara )?toplam\W*\Z|tổng(?: cộng)?\W*\Z"
    r"|jumlah(?: (?:besar|keseluruhan|kecil|semua|total|akhir|bayaran|perlu dibayar))?\W*\Z|итого\b|всего\b|(?:общий |общая )?(?:итог|сумма)\W*\Z"
    r"|جمع(?: (?:کل|نهایی|جزء|جزئی|فاکتور|مبلغ|مبالغ))?\W*\Z|(?:ال)?مجموع(?!\w)|مبلغ (?:کل|نهایی|قابل پرداخت)|قابل پرداخت|کل\W*\Z"
    r"|(?:ال)?[إا]جمالي(?!\w)|المبلغ (?:الكلي|الإجمالي|المستحق)|कुल(?: (?:योग|राशि|जोड़))?\W*\Z|योग\W*\Z|合计|总计|合計|総計|小计|小計|합계|총계|소계"
    r"|(?:i alt|totalt|sammanlagt|til sammen|summa|celkem|dohromady|spolu|yhteensä|összesen|végösszeg|ukupno|sveukupno|skupaj|разом|усього|общо|всичко|kokku|iš viso|kopā|σύνολο|jumla|סה[\"״]כ)\W*\Z", re.IGNORECASE)


# What may follow the word in the name of a real total: "Total incl. VAT", "Total cost", "Total for May".
_OF_TOTAL = re.compile(
    r"\(|\d|(?:cost|price|amount|hours|sum|sales|revenue|income|due|payable|owed|to|in|incl|excl|including|excluding|before|after|with|without|net|gross|for|of|per|this|all"
    r"|ttc|ht|hors|avec|con|sin|iva|por|de|del|du|des|a|à|zu|mit|ohne|für|inkl|exkl|netto|brutto|к|за|с|без|بدون|با|شامل|الكلي|الإجمالي|العام|النهائي|general|geral|final|semua|keseluruhan)\b", re.IGNORECASE)


def is_total(name, amount=None, others=()):
    """Say whether a row or a point is itself a sum of others: Total, Net total, Amount due, Zwischensumme, جمع کل.

    A name that goes on, such as "Total body massage", is one only if its amount is the sum of the ``others``.
    """
    name = name.strip(" :*_-")
    match = _TOTAL.match(name)
    if not match:
        return False
    rest = name[match.end():].strip(" :*_-")
    if not rest or _OF_TOTAL.match(rest):
        return True
    others = [other for other in others if other is not None]
    return amount is not None and bool(others) and abs(sum(others) - amount) < 0.005


def totals_among(names, numbers):
    """The places of those rows or points that are sums of the others."""
    return [index for index, name in enumerate(names)
            if is_total(name, numbers[index], numbers[:index]) or is_total(name, numbers[index], numbers[:index] + numbers[index + 1:])]


_SUBTOTAL = re.compile(
    r"\W*(?:(?:sub|sous|zwischen|tussen)[ -]?(?:tot|summe|jumlah)|ara toplam|jumlah kecil|подытог|suma częściowa|tạm tính|उप-?योग|小计|小計|소계|جمع (?:جزء|پیش از)|المجموع (?:الفرعي|قبل)|סכום ביניים|ٹیکس سے پہلے)", re.IGNORECASE)
# What stands above and below the tax. These words may name a thing as well, so only their amount makes them a sum.
_NET = re.compile(
    r"\W*(?:net|gross|netto|brutto|bruto|neto|lordo|(?:net|gross|taxable) (?:amount|price|value|total)|(?:netto|brutto|rechnungs)(?:betrag|summe|preis)|(?:montant |prix |total )?(?:net|ht|ttc|hors taxes?)"
    r"|(?:base|importe|total) (?:imponible|neto|bruto)|imponibile|base (?:imponibile|tribut[áa]vel|de cálculo)|valor (?:líquido|bruto)|(?:wartość |kwota )?(?:netto|brutto)|税抜(?:き|金額)?|税込(?:み|金額)?|不含税(?:金额)?|含税(?:金额)?|공급가액"
    r"|(?:مبلغ )?(?:خالص|ناخالص)|الصافي|(?:harga|jumlah) (?:bersih|kasar)|(?:без|с) ндс)\W*(?:\([^()]*\))?\W*", re.IGNORECASE)
_BEFORE_TAX = re.compile(r"\b(?:net|netto|ht|before|excl\w*|without|hors|sin|ohne|sem|senza|tanpa|без)\b|بدون|قبل|پیش", re.IGNORECASE)


def subtotals(names, numbers):
    """Walk down a bill. Return the places of the rows that are sums of rows above them, and the place of one that is called a sum and is none."""
    found, since, counted = [], [], []
    for index, (name, number) in enumerate(zip(names, numbers)):
        if number is None:
            continue
        named = is_total(name) or bool(_SUBTOTAL.match(name))
        rest = [other for place, other in enumerate(numbers) if place != index and other is not None]
        beside_tax = any(TAX.search(names[place]) for place in (index - 1, index + 1) if 0 <= place < len(names))        # else "Net" may be one for tennis
        if (named or beside_tax and _NET.fullmatch(name) or is_total(name, number, counted) or is_total(name, number, rest)) and any(
                part and abs(sum(part) - number) < 0.005 for part in (since, counted, rest if len(rest) > 1 else ())):
            found.append(index)
            since = []
        # A first row may hold what another table adds up to, with the tax under it.
        elif named and (counted or len(rest) > 0 and not (_SUBTOTAL.match(name) or _BEFORE_TAX.search(name) or TAX.search(names[index + 1]))):
            return found, index
        else:
            since.append(number)
            counted.append(number)
    return found, None


TAX = re.compile(r"\b(?:vat|tax(?:es)?|gst|sst|iva|tva|mwst|ust|btw|moms|kdv|ppn|cukai|pajak|ндс|igv|icms|steuer|mehrwertsteuer|umsatzsteuer|impuestos?|impostos?)\b|مالیات|ضريبة|税|부가세|जीएसटी", re.IGNORECASE)
_DISCOUNT = re.compile(
    r"\W*(?:(?:[^\W\d_]+[ -]){0,3}(?:discounts?|rebate|\w*rabatt|\w*korting|nachlass|preisnachlass|ermäßigung|skonto|réduction|rabais|escompte|reducción|rebaja|bonificación|redução|abatimento|riduzione|abbuono|zniżka|upust|bonifikata|знижка|indirimi?|iskonto|割引|値引き?|値下げ|折扣|优惠|折让|할인|छूट|रियायत|رعایت|ڈسکاؤنٹ|הנחה|הנחת \w+)(?:\W*\Z|\s*(?:[\d(%-]|(?:for|of|on|für|auf|voor|van)\b))"
    r"|(?:less(?! than\b)|abzgl\.?|abzüglich)\s|(?:descuento|desconto|sconto|скидка|giảm giá|giảm|chiết khấu)(?!\w)|(?:diskaun|diskon|potongan|rabat)(?: harga)?(?=\W*(?:\Z|[\d(%]))|remise(?:\W*\Z|\s*[\d(%-]| (?:de \d|commerciale|client|fidélité))|تخفیف|(?:ال)?خصم)", re.IGNORECASE)
TAKEN_OFF = re.compile(r"\b(?:off|less|discount|refund(?:ed)?|rabatt|remise|descuento|desconto|sconto|korting|diskaun|diskon|indirim|скидка)\b|تخفیف|خصم", re.IGNORECASE)
_PAID = re.compile(
    r"\W*(?:(?:deposit|advance|amount|retainer)(?: payment)? (?:already )?(?:paid|received)|(?:already |part )?paid(?: (?:already|so far|in advance|on account))?(?=\W*(?:\Z|[\d(])|\s(?:on|by|in|via|with)\b)|down ?payment|anzahlung|(?:bereits |schon )?(?:gezahlt|angezahlt|bezahlt)|acompte|déjà (?:payé|versé)|anticipo|pagado|a cuenta"
    r"|adiantamento|já pago|acconto|aanbetaling|bayaran pendahuluan|deposit (?:dibayar|diterima)|(?:telah |sudah )?dibayar|uang muka|kapora|предоплата|аванс|оплачено|پیش.?پرداخت|بیعانه|پرداخت.?شده|دفعة (?:مقدمة|أولى)|عربون|المدفوع)(?!\w)", re.IGNORECASE)


# What stands in a bill where nothing is to pay.
FREE = re.compile(r"(?:free|gratis|percuma|kostenlos|gratuite?|grátis|ücretsiz|bedava|رایگان|مجان[يا]\w*|मुफ़?्त|бесплатно|免费|無料|무료|miễn phí)(?!\w)", re.IGNORECASE)
INCLUDED = re.compile(r"\b(?:incl\w*|enthalten|inkl\w*|compris\w*|inclu[ií]d[oa]s?|inclus[oi]?|inbegrepen|termasuk|dahil|включ\w*|already in)\b|شامل|لحاظ ?شده|مشمول|شاملة|सहित|शामिल|已含|込み|포함", re.IGNORECASE)


def is_discount(name):
    """Say whether a row takes something off: "Discount", "Discount 10%", "10% off"."""
    bare = re.sub(r"\A\W*[\d.,٫]+\s*[%٪]\s*(?:\w{1,3}\s)?", "", plain_digits(name))
    return bool(_DISCOUNT.match(name) or bare and _DISCOUNT.match(bare) or re.match(r"\W*[\d.,٫]+\s*[%٪]\s*off\b", plain_digits(name), re.IGNORECASE))       # "Sofa, 20% off" is a sofa


def lost_minus(names, cells, numbers, invoice=False):
    """The place of a discount, or in an invoice of something paid already, that is written as an amount to pay."""
    for index, (name, cell, number) in enumerate(zip(names, cells, numbers)):
        if number is not None and number > 0 and len(numbers) > 1:
            # "$90 (10% off)" and "$50 after discount" are to be paid; only "$40 off" and "less $20" are not.
            words = re.sub(r"\([^()]*[^\W\d_][^()]*\)", lambda match: match[0] if TAKEN_OFF.fullmatch(match[0].strip("( )")) or re.fullmatch(r"\W*[\d.,]+\W*", match[0]) else " ", cell) if isinstance(cell, str) else ""
            left = [word for word in _words(words) if any(map(str.isalpha, word)) and not _known(word, _MONEY)]
            paid = invoice and _PAID.match(name) and 0 < index and number <= sum(filter(None, numbers[:index])) + 0.005
            if is_discount(name) or len(left) == 1 and TAKEN_OFF.fullmatch(left[0]) or paid:
                return index
    return None


def ends_in_its_sum(numbers):
    """Say whether the last number is the sum of those before it, as in a list whose total has an unusual name.

    With three numbers that may be chance, so ``by_chance`` is for the caller to tell.
    """
    if len(numbers) < 3 or None in numbers or abs(numbers[-1]) < 10:       # 1, 1, 2 is no sign of anything
        return False
    return abs(sum(numbers[:-1]) - numbers[-1]) < 0.005


# A year stands alone in the name: "Last year" holds amounts.
_YEAR = re.compile(
    r"(?:(?:model |birth )?year(?: (?:founded|built|opened|started|of birth))?|founded|established|opened|since|born|built|(?:bau|geburts)?jahr|gegründet|seit|año(?: de \w+)?|fundad[ao](?: en)?|desde"
    r"|année(?: de \w+)?|fondée?(?: en)?|depuis|ano(?: de \w+)?|tahun(?: (?:ditubuhkan|berdiri))?|sejak|(?:kuruluş )?yılı?|год(?: основания)?|anno|dal|rok"
    r"|سال(?: (?:تأسیس|تاسیس|ساخت|تولد))?|تأسیس|سنة(?: التأسيس)?|منذ|वर्ष|साल|年|年份|年度|연도)\W*", re.IGNORECASE)
_CODE_NAME = re.compile(
    r"(?<!\w)(?:(?:order|invoice|account|house|room|flat|serial|part|item|ticket|customer|member|reference|passport|licen[cs]e|card|flight|bus|line|model) (?:no\.?|number)|no\.?|nr\.?|n[º°]|id|codes?|zip|post ?codes?|ref\.?|reference"
    r"|sku|isbn|iban|pin|plz|\w*nummer|código|codice|poskod|kode?|nomor|nombor|(?:número|numéro|numero|nº) de (?:pedido|factura|fatura|cliente|serie|orden|commande|facture|client|série|ordine|fattura)|numarası|номер|код"
    r"|شماره|کد|رقم|رمز)(?!\w)(?!\.? (?:of|von|di)\b)|\A(?:order|invoice|account|room|model|ticket)\W*\Z|编号|番号|번호|नंबर|कोड", re.IGNORECASE)
PHONE_NAME = re.compile(r"phone|tel[eé]f|téléph|mobile|whatsapp|handy|(?<!\w)(?:tel|fax|cel(?:ular)?|hp)(?!\w)|تلفن|موبایل|هاتف|جوال|телефон|फ़ोन|फोन|电话|電話|전화", re.IGNORECASE)


def is_reference(name, number):
    """Say whether the number under this name only names something, such as a year or an order, and takes no thousands sign."""
    return bool(1000 <= number <= 2999 and _YEAR.fullmatch(name.strip()) or _CODE_NAME.search(name) or number >= 10 ** 6 and PHONE_NAME.search(name))


def _single(text):
    """The words of a unit without a plural ending, to compare "box" with "boxes"."""
    return " ".join(re.sub(r"(?<=\w\w)(?:es|s)\Z", "", word) for word in text.casefold().split())


def _shared(texts, count, front, tables):
    """What a sum may carry of the words on one side of its amounts. ``texts`` start with the largest amount."""
    filled = [text for text in texts if text.strip()]
    if filled and len(filled) == count and len(set(map(_single, filled))) == 1:
        return filled[0]
    for text in filled:         # "$100 paid" and "$50 due" make $150, and 5 kg next to 3 make 8 kg
        kept = [word[0] for word in _WORD.finditer(text) if any(_known(word[0].casefold(), table) for table in tables)]
        if kept:
            words = " ".join(kept)
            return words + (" " if text[-1:].isspace() else "") if front else (" " if text[:1].isspace() else "") + words
    return ""


def _marks(cells, decimal, language):
    """Return the (thousands, decimal) signs the author writes, or None where the cells do not show them."""
    text = "  ".join(cells)
    if "٫" in text or "٬" in text:
        return "٬", "٫"
    thousands = next((mark for mark in re.findall(r"\d([., '’\u00a0\u202f])\d{3}(?!\d)", text) if mark != decimal), None)
    if not thousands and not (decimal and re.search(rf"\d{re.escape(decimal)}\d", text)):
        return None
    decimal = decimal or ("," if thousands == "." else ".")
    usual = _separators(language)[0]
    return thousands or (usual if usual not in (decimal, "٬") else "," if decimal == "." else "."), decimal


def a_thousand(cells, decimal, language):
    """How somebody writes a thousand whose decimal sign groups thousands in the language: beside 38,50 € on an English page 1.000 €. "" when no such doubt exists."""
    if not decimal or _separators(language)[0] != decimal:
        return ""
    cell = next((cell for cell in cells if re.search(rf"\d{re.escape(decimal)}\d", cell)), "")
    return re.sub(r"\d[\d.,]*", "1.000" if decimal == "," else "1,000", cell, count=1)


def in_pairs(cells):
    """Say whether the author writes lakhs (1,00,000) or thousands (100,000). None when no amount is long enough to tell."""
    text = "  ".join(_plain(cell) for cell in cells if isinstance(cell, str))
    return True if re.search(r"\d,\d\d,\d{3}(?!\d)", text) else False if re.search(r"\d{3},\d{3}(?!\d)", text) else None


def write_like(value, cells, language, native, average=False, places=0, unit=""):
    """Write the sum or the average of ``cells`` the way they are written, with at least ``places`` decimals: $1.2M and $2.3M make $3.5M."""
    sign = decimal_sign(cells, language, unit)
    read = [parse_number(cell, sign) for cell in cells]
    written = sorted(((abs(number or 0), *_parts(cell)) for (number, _), cell in zip(read, cells) if isinstance(cell, str)), key=lambda part: -part[0])
    tables = (_MONEY, _SCALES) if any(_around(cell)[0] for cell in cells if isinstance(cell, str)) else (_SCALES, _MEASURES)
    before = _shared([part[1] for part in written], len(cells), True, tables)
    twice = any(word in _MONEY for word in _words(before)) and not all(isinstance(cell, str) and any(word in _MONEY for word in _words(_parts(cell)[1])) for cell in cells)
    after = _shared([part[2] for part in written], len(cells), False, tables[1:] if twice else tables)        # US$20 and 30 USD make US$50
    places = max(places, *(own for _, own in read))         # as many as the cells have: $12.50 and $540 make $552.50
    money = (bool(re.search(f"[{CURRENCY}]", before + after)) or bool(set(_words(f"{before} {after}")) & _MONEY.keys())) and not units(cells)[1]
    if money and places == 1:
        places = 2
    if average and not places and value >= 200:
        value = round(value)
    if average and value != round(value, places):
        places = max(places, 2 if money or abs(value) < 100 else 1)
        value = round(value, places)
        places = places if money else min(places, own_decimals(value))
    marks = _marks([_plain(cell) for cell in cells if isinstance(cell, str)], sign, language)
    return ("−" if value < 0 else "") + before + show_number(abs(value), language, native, places, None if native else marks, in_pairs(cells)) + after
