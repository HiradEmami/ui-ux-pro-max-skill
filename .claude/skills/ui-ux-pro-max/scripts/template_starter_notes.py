"""Notes in simple Markdown, read as a title, settings and parts, however loosely they are written.

Small language models write the same thing in many ways: "**Phone:** 0123" and "- Phone: 0123", "### Day 1" and "**Day 1**",
a list with a name above it that ends in a colon, a quiz with A) B) C) or with bullets. All of them are read alike here.

- ``read_facts(text) -> Facts``: the notes as a title, settings and parts.
- ``quiz_notes(text) -> str``: questions with options in any usual form, in the form the reader knows.
- ``split_name(text)``, ``split_amount(text)``, ``split_price(text)``: "Name: value", and the amount at the start of a value.
- ``multiplied(text, language)``, ``result_first(text)``: "3 × $1,800" as "$5,400 (3 × $1,800)".
"""

import re

from template_starter_art import ART
from template_starter_figures import FREE, decimal_sign, is_money, is_total, plain_digits, read_number, units, uses_native_digits, write_like
from template_starter_sections import MISSING, way_to_reach
from template_starter_times import DATED, TIME_FIRST, is_time


# Reading ----------------------------------------------------------------------------------------------------

class Item:
    """One line of a list, one line such as "When: Saturday", or one ### heading with what stands under it."""

    def __init__(self, mark, text, ticked=None):
        self.mark, self.text, self.ticked = mark, text.strip(), ticked      # mark: "-", "1" for a number, ":" for a named fact, "#" for a heading
        self.under, self.more = [], []      # the lines of a list below this one, and further text
        self.indent, self.apart = 0, False      # apart: a blank line stands above it
        self.warn = ""      # the warning that belongs to this step

    @property
    def said(self):
        return "\n".join([self.text, *self.more]).strip()


class Part:
    def __init__(self, title, blocks):
        self.title, self.blocks = title, blocks      # a block is (kind, value): text, list, table, quote, note


class Facts:
    def __init__(self, settings, title, top, parts, body):
        self.settings, self.title, self.top, self.parts, self.body = settings, title, top, parts, body


_SETTINGS = {
    "name": "name", "business": "name", "brand": "name", "date": "date", "period": "date", "title": "title", "language": "language", "lang": "language", "kind": "kind", "page": "kind", "layout": "kind",
    "color": "color", "colour": "color", "picture": "picture", "image": "picture", "photo": "picture", "type": "type", "font": "type", "mode": "mode", "tax": "tax", "pick": "pick", "caption": "caption", "strips": "strips", "strip": "strips",
}
_ALWAYS = ("language", "kind", "color", "picture", "type", "mode")      # these are settings wherever they stand; "Date: Saturday" under a title is a fact
# "Latte:$4" and "叉燒飯:$48" have no blank behind the colon, and "10:30" and "https://" are no names.
_TIGHT_COLON = r"(?:：\s*|:(?=[$€£¥₹₺₽₩฿]|(?:RM|Rp|Rs)\s?\d)|(?<=[^\x00-\u024f\s\d]):(?=[^\s/]))"
_FIELD = re.compile(rf"\s*([^:：\n|]{{1,48}}?)\s*(?::[ \t]+|{_TIGHT_COLON})(\S.*)\Z")
_HEADING = re.compile(r"\s{0,3}(#{1,6})(?:\s+|(?<=##)(?=[^\s#]))(.+?)\s*#*\s*\Z")
_ITEM = re.compile(r"(\s*)(?:([-*+•●▪◦‣·–])|(\d{1,2})(?:[.)]|\s?-(?=\s)))\s+(\S.*)\Z")
_TICK = re.compile(r"\[([ xX✓✔]?)\]\s+(?=\S)")
_RULE = re.compile(r"\s*(?:-{3,}|={3,}|\*{3,}|_{3,})\s*\Z")
_ALERT = re.compile(r"\A(?:!(?!\[)\s*|⚠️?\s*|❗\s*|\[!(?:NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]\s*)", re.IGNORECASE)
_BOLD_LINE = re.compile(r"\s*\*\*([^*]{2,80}?)\s*[:：]?\*\*\s*[:：]?\s*")
# "– Paolo" or "— Anna, a neighbour" at the end of a quote.
_SIGNED = re.compile(r"(?:\A|.*\s)(?:[—–]|--)\s*[^\W\d_][^—–\n]{1,60}\Z|.*[.!?…؟。\"”»“]\s+-\s+[^\W\d_][^—–\n.!?]{1,50}\Z", re.DOTALL)

RIGHT = re.compile(r"\s*(?:\*|✓|✔|✅|\((?:correct|right|answer|✓|x|درست|صحیح|پاسخ|betul|jawapan|benar|jawaban|correcta?|juste|richtig|doğru|صحيح|सही|верно)\))\s*\Z", re.IGNORECASE)
ANSWER = re.compile(r"\s*(?:\*\*)?(?:(?:the )?(?:right |correct )?answer|correct|پاسخ(?: درست)?|جواب|betul|jawapan|jawaban|respuesta|réponse|antwort|resposta|risposta|cevap|doğru|الإجابة|الجواب|उत्तर|ответ|答案)(?:\*\*)?\s*[:：]\s*(?:\*\*)?\s*", re.IGNORECASE)
WHY = re.compile(r"\s*(?:>\s*)?(?:(?:\*\*)?(?:why|because|explanation|reason|چرا|توضیح|دلیل|sebab|kenapa|penjelasan|por ?qué|explicación|pourquoi|explication|warum|erklärung|perché|neden|açıklama|لماذا|الشرح|क्यों|почему)(?:\*\*)?\s*[:：]\s*)?", re.IGNORECASE)


def _tidy(lines):
    """Bring what small models write in several ways into one form, line by line."""
    kept = []
    for line in lines:
        if re.fullmatch(r"\s*(?:`{3,}|~{3,})[\w-]*\s*|\s{0,3}#{1,6}\s*", line):       # the fence around the notes, and a heading without words
            continue
        line = re.sub(r"\*\*\*(\S(?:[^*]*\S)?)\*\*\*", r"**\1**", line)
        mark = _ITEM.match(plain_digits(line))
        if mark and re.match(r"\|.*\|\s*\Z", line[mark.start(4):]):       # "- | Doors | 3 | $200 |" is a row of a table
            line, mark = line[mark.start(4):], None
        parts = re.split(r"\s+[|·•]\s+", line.strip()) if not mark else []
        if len(parts) > 1 and all(re.match(r"\**[^|:：*\d][^|:：]{0,30}(?::\**|\*\*:|：)\s*\S", part) for part in parts):       # "Prep: 5 min | Cook: 15 min | Serves: 4"
            kept += _tidy(parts)
            continue
        whole = re.fullmatch(r"\*\*([^*:：]{1,60}[:：]\s*[^*]+)\*\*", line[mark.start(4):].strip() if mark else line.strip())
        if whole and (mark or is_money(split_name(whole[1])[1])):       # "**Total: $284**" is a name with its amount
            line = (line[:mark.start(4)] if mark else "") + whole[1]
        elif not mark:
            line = re.sub(r"\A(\s*)\*\*([^*:：]{1,48}?)\s*(?:[:：]\*\*|\*\*\s*[:：])\s*(?=\S.{0,79}\Z)", r"\1\2: ", line)       # "**Phone:** 0123"
        kept.append(line)
    return kept


def _cells(line):
    line = line.strip()
    line = line[1:] if line.startswith("|") else line
    line = line[:-1] if line.endswith("|") and not line.endswith("\\|") else line
    return [cell.replace("\\|", "|").strip() for cell in re.split(r"(?<!\\)\|", line)]


def _has_heads(rows):
    """Say whether the first row of a table names its columns. Without a |---| line it may be the first row of the data."""
    first, others = rows[0], rows[1:]
    data = lambda cell: bool(re.search(r"\d", plain_digits(cell))) and not re.fullmatch(r"\W*(?:19|20|1[34])\d\d\W*", plain_digits(cell)) and (split_amount(cell) is not None or is_time(cell))
    return not any(data(cell) and sum(len(row) > place and data(row[place]) for row in others) * 2 > len(others) for place, cell in enumerate(first))


def _is_listed(line):
    return bool(_ITEM.match(plain_digits(line))) or line.lstrip().startswith("|")


def _loose_heads(lines, titled):
    """Lines that stand for a heading without a #: a bold line, or a name with a colon right above a list. Returns {place: heading}."""
    found = {}
    for index, line in enumerate(lines):
        bare = line.strip()
        if not bare or _is_listed(line) or bare.startswith((">", "#", "!")):
            continue
        under = next((other for other in lines[index + 1:] if other.strip()), "")
        bold, beside = _BOLD_LINE.fullmatch(line), [other for other in lines[max(0, index - 1):index] + lines[index + 1:index + 2] if _BOLD_LINE.fullmatch(other)]
        if bold:
            if not beside and under and not _HEADING.match(under) and not _BOLD_LINE.fullmatch(under):
                found[index] = bold[1]
            continue
        dated = re.fullmatch(r"\*\*([^*]{2,80})\*\*(\s*[(|,·–—-].{2,48})", bare)       # "**Nurse, City Hospital** (2017 – 2021)"
        named = re.fullmatch(r"([^:：|]{2,60}?)\s*[:：]", bare)
        if _is_listed(under) and (dated or named):
            found[index] = dated[1] + dated[2] if dated else named[1].strip("* ")
    if len(found) == 1:
        index = next(iter(found))
        under = next((other for other in lines[index + 1:] if other.strip()), "")
        if not _is_listed(under) or titled and not lines[index].lstrip().startswith("**") and not any(map(str.strip, lines[:index])):       # "You need:" above the only list says more than a heading
            return {}
    return found


def _nested(lines):
    """Lines under a ### heading: a name above a list becomes an item with that list below it."""
    heads, kept, inside = _loose_heads(lines, True), [], False
    for index, line in enumerate(lines):
        if index in heads:
            kept.append(f"- {heads[index]}")
            inside = True
        elif inside and _ITEM.match(plain_digits(line)):
            kept.append("    " + line)
        else:
            inside = inside and not line.strip()
            kept.append(line)
    return kept


_SAID = re.compile(r"[\"“«„][^\"”»]{8,400}[\"”»“]\s*(?:[—–-]|--)\s*[^\W\d_][^.!?]{1,58}")      # "Plant something for me." — Lucia


def _sort(items):
    """What a list is made of: ticks, times, amounts or words."""
    names = [split_name(item.said) for item in items]
    for sort, count in (("ticks", sum(item.ticked is not None for item in items)), ("times", sum(is_time(name) for name, _ in names)), ("amounts", sum(split_amount(rest) is not None for _, rest in names))):
        if count * 2 > len(items):
            return sort
    return "words"


def _groups(items):
    """Cut a list at the blank line above "- Phone: 555 0133", when what stands below the line is of another sort than the list."""
    cuts = [index for index, item in enumerate(items) if index and item.apart]
    if len(cuts) == 1 and cuts[0] > 1 and items[0].mark == "-":
        above, below = items[:cuts[0]], items[cuts[0]:]
        if _sort(above) != "words" != _sort(above) != _sort(below) and not is_total(split_name(below[0].said)[0]) and all(split_name(item.said)[0] for item in below):
            return [above, below]
    return [items]


def _blocks(lines, top=False):
    """Read the lines of one part as blocks."""
    blocks, gap, ruled = [], True, set()
    fields = [bool(_FIELD.match(line)) and not _ITEM.match(plain_digits(line)) and "](" not in line.split(":")[0] for line in lines]

    def is_field(index):
        """One named line among sentences is a sentence, such as "Remember: bring water". Several are facts."""
        if not fields[index]:
            return False
        name, value = _FIELD.match(lines[index]).groups()
        beside = any(0 <= place < len(lines) and fields[place] for place in (index - 1, index + 1))
        said = re.search(r"(?:\S+\s+){4,}\S+[.!]\Z", value)       # "He is shy: please do not try to catch him." is a sentence too
        return beside or top and len(value) < 60 and len(name.split()) < 4 and not said or bool(way_to_reach(name, value)) or split_amount(value) is not None

    def goes_on(index, item):
        """Say whether a line without a mark, right below an item, is more of that item and no line of its own."""
        bare, above, below = lines[index].strip(), lines[index - 1].rstrip(), lines[index + 1] if index + 1 < len(lines) else ""
        if _ALERT.match(bare) or bare.startswith(">"):
            return bare.startswith(">") and bool(item.under)
        if way_to_reach(*split_name(bare)):       # "Call Sam: 01632 960 111"
            return False
        wrapped = len(above) > 60 and not re.search(r"[.!?؟。:：]\Z", above)
        return bare[0].islower() or wrapped or bool(_ITEM.match(plain_digits(below))) or item.text.endswith(("?", "؟", "？"))

    for index, line in enumerate(lines):
        bare = line.strip()
        if not bare or _RULE.match(line):
            gap = True
            continue
        item = _ITEM.match(plain_digits(line))
        before = next((place for place in range(len(blocks) - 1, -1, -1) if blocks[place][0] != "note"), None) if item and item[3] else None
        if before is not None and before < len(blocks) - 1 and blocks[before][0] == "list" and blocks[before][1][0].mark == "1" and int(item[3]) == len(blocks[before][1]) + 1:       # step 3 goes on below a warning
            steps = blocks[before]
            steps[1][-1].warn = "\n\n".join(filter(None, [steps[1][-1].warn, *(text for _, text in blocks[before + 1:])]))       # "Do not lift the lid from here on" belongs where it stands
            blocks[before:] = [steps]
        kind, value = blocks[-1] if blocks else ("", None)
        if kind == "quote" and re.match(r"\s*(?:[—–]|--)\s*[^\W\d_].{1,60}\Z", line) and not _SIGNED.match(value):       # who said it, on a line of its own
            blocks[-1] = (kind, f"{value}\n{bare}")
        elif bare.startswith("|") or kind == "table" and not gap and " | " in bare:
            if re.fullmatch(r"[\s|:–-]+", bare):       # the line under the names of the columns
                ruled.update([id(value)] if kind == "table" else [])
            elif kind == "table" and not gap:
                value.append(_cells(bare))
            else:
                blocks.append(("table", [_cells(bare)]))
        elif item and (item[2] or kind == "list" and value[-1].mark == "1" or int(item[3]) < 2 or len(item[1]) > 1 and kind == "list"):
            text, ticked = line[item.start(4):], None
            if item[2] and kind == "list" and value[-1].mark == "1" and re.match(r"!(?!\[)\s*\S", text):
                value[-1].warn = "\n\n".join(filter(None, [value[-1].warn, text[1:].strip()]))
                gap = False
                continue
            if item[2] and re.match(r"!(?!\[)\s*\S", text):       # the list goes on below it
                blocks.insert(len(blocks) - (kind == "list"), ("note", text[1:].strip()))
                gap = False
                continue
            box = _TICK.match(text)
            if box:
                text, ticked = text[box.end():], box[1].strip() != ""
            text = re.sub(r"\A!(?!\[)\s*(?=\S)", "", text)       # a step stays a step
            new = Item("-" if item[2] else "1", text, ticked)
            new.indent, new.apart = len(item[1].expandtabs(4)), gap
            if kind == "list" and new.indent > value[0].indent + 1:
                value[-1].under.append(new)
            elif kind == "list" and value[0].mark == new.mark:
                value.append(new)
            else:
                blocks.append(("list", [new]))
        elif kind == "list" and line[:1].isspace() and re.match(r"!(?!\[)\s*\S", bare):       # a warning below one step
            if value[-1].mark == "1":
                value[-1].warn = "\n\n".join(filter(None, [value[-1].warn, bare[1:].strip()]))
            else:
                blocks.insert(len(blocks) - 1, ("note", bare[1:].strip()))
        elif kind == "list" and value[-1].mark != ":" and (line[:1].isspace() or not gap and goes_on(index, value[-1])):       # further text of the line above
            value[-1].more.append(bare)
        elif _ALERT.match(bare.lstrip("> ")) and _ALERT.sub("", bare.lstrip("> ")):
            blocks.append(("note", _ALERT.sub("", bare.lstrip("> "))))
        elif bare.startswith(">"):
            words = bare.lstrip("> ")
            if _ALERT.fullmatch(words):
                blocks.append(("note", ""))
            elif kind in ("quote", "note") and not gap and not (kind == "quote" and _SIGNED.match(value)):
                blocks[-1] = (kind, f"{value}\n{words}".strip())
            elif words:
                blocks.append(("quote", words))
        elif _SAID.fullmatch(bare):
            blocks.append(("quote", bare))
        elif is_field(index):
            new = Item(":", bare)
            if kind == "list" and value[0].mark == "-" and is_total(split_name(bare)[0]) and sum(split_amount(split_name(item.said)[1]) is not None for item in value) * 2 > len(value):       # the sum below a list of costs
                value.append(Item("-", bare))
                continue
            if kind == "list" and value[0].mark == ":":
                value.append(new)
            else:
                blocks.append(("list", [new]))
        elif kind == "text" and not gap:
            blocks[-1] = (kind, value + (" " if len(value.split("\n")[-1]) > 60 else "\n") + bare)       # a long line was only wrapped
        else:
            blocks.append(("text", bare))
        gap = False
    blocks = [(kind, group) for kind, value in blocks for group in (_groups(value) if kind == "list" else [value])]
    for kind, value in blocks:
        if kind == "table" and len(value) > 1 and id(value) not in ruled and not _has_heads(value):
            value.insert(0, [""] * max(map(len, value)))
    return blocks


def _is_whole(part):
    """Say whether what stands under a ### heading is a part of the page and no entry of a list: a table, prices, steps, a long list."""
    def full(kind, value):
        if kind != "list":
            return kind == "table"
        return len(value) > 1 and (sum(map(has_amount, value)) * 2 > len(value) or any(item.under for item in value) or value[0].mark == "1" or any(item.ticked is not None for item in value) or len(value) > 5)
    return any(full(kind, value) for kind, value in part.blocks)


def _part(title, lines):
    """Read one part. Its ### headings become the items of a list, or parts of their own when they hold lists of prices or tables."""
    heads = {index: _HEADING.match(line)[2] for index, line in enumerate(lines) if _HEADING.match(line)}
    nested = bool(heads)
    heads = heads or _loose_heads(lines, bool(title))
    if not heads:
        return [Part(title, _blocks(lines))]
    cut = sorted(heads)
    before, subs = _blocks(lines[:cut[0]]), []
    for index, end in zip(cut, cut[1:] + [len(lines)]):
        inner = lines[index + 1:end]
        subs.append(Part(heads[index], _blocks(_nested(inner) if nested else inner)))
    if any(map(_is_whole, subs)):
        first = [Part(title, before)] if before else []
        if not before and title:
            subs[0].title = f"{title}: {subs[0].title}"
        return first + subs
    items = []
    for part in subs:
        item = Item("#", part.title)
        for kind, value in part.blocks:
            if kind == "list":
                item.under += value
            else:
                item.more.append(value)
        items.append(item)
    return [Part(title, [*before, ("list", items)])]


def _settings(lines):
    """Take the title and the lines such as "name: Rosa's Bakery" out of the notes. Returns (settings, title, the other lines)."""
    settings, title, kept = {}, "", []
    fields = [_FIELD.match(line) for line in lines]
    names = [_SETTINGS.get(field[1].strip(" *-").lower()) if field and field[1].isascii() else None for field in fields]
    small = [bool(name) and fields[index][1].strip().islower() for index, name in enumerate(names)]
    for index, line in enumerate(lines):
        field, name, alone = fields[index], names[index], not any(map(str.strip, kept))
        beside = any(0 <= place < len(lines) and small[place] for place in (index - 1, index + 1))
        if name and name not in settings and (
                name in _ALWAYS and small[index] or name == "tax" and small[index] and re.search(r"[%٪]|\A(?:no|none|0)\Z", field[2].strip())
                or alone and (not title or small[index] and (name == "name" or beside))):       # "name: Aunt Carol" may stand right below the title as well
            settings[name] = field[2].strip().strip("*").strip()
            continue
        if not title and line.strip() in ART and "picture" not in settings:       # "house" instead of "picture: house"
            settings["picture"] = line.strip()
            continue
        head = _HEADING.match(line)
        if head and len(head[1]) == 1 and not title:
            title = head[2]
            above = [other.strip() for other in kept if other.strip()]
            if above and len(" ".join(above)) <= 160 and not any(_is_listed(other) or _FIELD.match(other) or _HEADING.match(other) or other[0] in ">!|" for other in above):       # "With great sadness we announce the death of"
                settings["above"] = "\n".join(above)
                kept.clear()
        else:
            kept.append(line if not head or len(head[1]) > 1 else f"## {head[2]}")
    return settings, title, kept


def read_facts(text):
    """Read notes in simple Markdown."""
    text = re.sub(r"<!--.*?-->", "", text.replace("\r\n", "\n").replace("\r", "\n").lstrip("\ufeff"), flags=re.DOTALL)
    lines = _tidy(text.split("\n"))
    settings, title, kept = _settings(lines)
    title = title or settings.pop("title", "")
    if not title:       # the first line has to do
        first = next((index for index, line in enumerate(kept) if line.strip() and not _RULE.match(line)), None)
        head = _HEADING.match(kept[first]) if first is not None else None
        if first is not None and (head or not _is_listed(kept[first])):
            title = head[2] if head else kept[first].strip()
            del kept[first]
    levels = {index: len(_HEADING.match(line)[1]) for index, line in enumerate(kept) if _HEADING.match(line)}
    level = min(levels.values(), default=2)
    for index, name in _loose_heads(kept[:min(levels, default=len(kept))], False).items():
        kept[index], levels[index] = f"{'#' * level} {name}", level
    first = min((index for index, own in levels.items() if own == level), default=0)
    early = [own for index, own in levels.items() if index < first]
    for index, own in levels.items():       # "### Day 1" before the first ## is a heading like any other
        if index < first and own == min(early):
            kept[index] = f"{'#' * level} {_HEADING.match(kept[index])[2]}"
    cut = [index for index, line in enumerate(kept) if _HEADING.match(line) and len(_HEADING.match(line)[1]) == level]
    parts = []
    for index, end in zip(cut, cut[1:] + [len(kept)]):
        parts += _part(_HEADING.match(kept[index])[2], kept[index + 1:end])
    top = Part("", _blocks(kept[:cut[0]] if cut else kept, True))
    return Facts(settings, title.strip().strip("*").strip(), top, parts, "\n".join(lines).strip())


# Questions with options -------------------------------------------------------------------------------------

_LETTERS = {letter: place for row in ("abcdefgh", "ABCDEFGH", "абвг", "АБВГ", "أبجد", "कखगघ") for place, letter in enumerate(row)}
_LETTERS.update({"الف": 0, "ا": 0, "ب": 1, "پ": 2, "ج": 2, "ت": 3, "د": 3, "ه": 4})
_LETTER = "|".join(sorted(map(re.escape, _LETTERS), key=len, reverse=True))
_OPTION = re.compile(rf"\s*(?:[-*+•]\s+)?(?:\[([ xX✓✔]?)\]\s*)?(?:\*\*)?\(?({_LETTER})[.)\]:](?:\*\*)?\s+(\S.*)")
_BULLET = re.compile(r"\s*[-*+•]\s+(?:\[([ xX✓✔]?)\]\s*)?(\S.*)")
_ASKS = re.compile(r"[?؟？]\W*\Z")
_ASKED = re.compile(r"(\s{0,3})(#{1,6}\s*)?(\*\*)?\s*((?:question|q|soalan|pertanyaan|pregunta|frage|pergunta|domanda|soru|vraag|pytanie|سوال|سؤال|السؤال|پرسش|प्रश्न|вопрос|第)\s*)?(\d{1,3})\s*([.):：–-]|题|問)?\s*(?:\*\*)?\s*(.*)", re.IGNORECASE)
_ANSWERS = re.compile(r"\s*(?:#{1,6}\s*|\*\*)\s*(?:(?:the |correct )?answers?(?: key)?|پاسخ\W?(?:ها|نامه)|کلید|jawapan|jawaban|kunci jawaban|respuestas|réponses|lösungen|antworten|respostas|risposte|cevaplar|الإجابات|उत्तर|ответы|答案)\W*\Z", re.IGNORECASE)


class _Asked:
    def __init__(self, text, raw):
        self.text, self.raw = text, [raw]
        self.options, self.answer, self.why = [], "", []

    def lines(self, number):
        """The question in the form of the guide, or as it was written when it has no options."""
        if len(self.options) < 2 or not self.text:
            return self.raw
        letter = re.match(rf"\W*({_LETTER})(?:[.):\]]\s*|\W*\Z|\s+[–—-]\s*|\s*[,،(]\s*)(.*)\Z", self.answer, re.DOTALL)
        place = _LETTERS.get(letter[1]) if letter else None
        said = self.answer.strip(" *.").casefold()
        if place is None or place >= len(self.options):
            place = next((index for index, option in enumerate(self.options) if said and RIGHT.sub("", option).strip(" *.").casefold() == said), None)
            if place is None and said:
                place = next((index for index, option in enumerate(self.options) if said.startswith(option.strip(" *.").casefold())), None)
        elif letter[2] and letter[2].strip(" *.()").casefold() not in self.options[place].casefold():
            self.why.insert(0, letter[2].strip(" ()"))
        if place is not None:
            self.options = [RIGHT.sub("", option) + (" *" if index == place else "") for index, option in enumerate(self.options)]
        return [f"{number}. {self.text}", *(f"   - {option}" for option in self.options), *([f"   > {' '.join(self.why)}"] if self.why else [])]


def quiz_notes(text):
    """Write questions with options in any usual form as "1. Question?" with "   - Option *" below it."""
    found, asked, key, waiting = [], None, False, False
    for line in _tidy(text.split("\n")):
        bare = line.strip()
        option, bullet, numbered = _OPTION.match(line), _BULLET.match(line), _ASKED.fullmatch(plain_digits(line))
        words = line[numbered.start(7):].strip().strip("*").strip() if numbered else ""
        counted = numbered and (numbered[4] or numbered[6] and (numbered[2] or numbered[3] or numbered[6] in ".)"))
        if not bare:
            if asked is None:
                found.append(line)
            waiting = waiting or bool(asked and asked.options)
            continue
        if _ANSWERS.match(line):
            key, asked = True, None
            continue
        if key:       # "3. B" at the end of the notes
            told = re.match(r"\s*(?:[-*]\s+)?(\d{1,3})\s*[.):–-]?\s*(.+)", plain_digits(line))
            questions = [one for one in found if isinstance(one, _Asked)]
            if told and 0 < int(told[1]) <= len(questions):
                questions[int(told[1]) - 1].answer = told[2].strip()
                continue
            key = False
        if asked and _ALERT.match(bare):
            asked = None
        if asked:
            inner = numbered and len(line) - len(line.lstrip()) >= 2 and numbered[6] and not asked.answer
            if not asked.text and not option and not bullet:       # "## Question 1", and the question below it
                asked.text = re.sub(r"\A[#\s*]+|[\s*]+\Z", "", bare)
            elif ANSWER.match(line) or bullet and ANSWER.match(bullet[2]):
                asked.answer = ANSWER.sub("", bullet[2] if bullet and ANSWER.match(bullet[2]) else line, count=1).strip()
            elif option and not asked.answer:
                asked.options.append(option[3].strip() + (" *" if option[1] and option[1].strip() else ""))
            elif bullet and not _ASKS.search(bullet[2]) and not (waiting and len(asked.options) > 1):
                asked.options.append(bullet[2].strip() + (" *" if bullet[1] and bullet[1].strip() else ""))
            elif inner:
                asked.options.append(line[numbered.start(7):].strip())
            elif asked.options and (bare.startswith(">") or WHY.match(line)[0].strip()):
                asked.why.append(WHY.sub("", line, count=1).strip("> "))
            elif not counted and not bare.startswith("#") and not _ASKS.search(bare) and not (waiting and asked.options):
                if asked.options:
                    asked.why.append(bare)
                else:
                    asked.text = f"{asked.text} {bare.strip('*')}".strip()
            else:
                asked = None
            if asked:
                asked.raw.append(line)
                continue
        head = _HEADING.match(line)
        if counted or _ASKS.search(bare) and (not bullet or not found or isinstance(found[-1], _Asked) or _ASKS.search(bullet[2])) and not bare.startswith("|") and (head and len(head[1]) > 1 or not head):
            asked = _Asked(words if counted else re.sub(r"\A[#\s*-]+|[\s*]+\Z", "", bare), line)
            waiting = False
            found.append(asked)
        else:
            found.append(line)
    lines, number = [], 0
    for one in found:
        number = number + 1 if isinstance(one, _Asked) else 0 if one.strip() else number
        lines += one.lines(number) if isinstance(one, _Asked) else [one]
    return "\n".join(lines)


# Names, amounts and times -----------------------------------------------------------------------------------

# The dot of "MwSt. 19%", "Dr. Lee" and "St. Mary" ends no sentence.
_SHORTENED = re.compile(r"\b(?:rs|rp|tk|kr|fr|sh|ksh|tsh|ush|mwst|ust|inkl|exkl|zzgl|abzgl|ca|nr|nos?|st|str|dr|mr|mrs|ms|prof|tel|std|stk|art|pos|vol|min|max|approx|incl|excl|qty|apt|dept|avda?|núm|sra?|ul|al|godz|szt|jln?|hj|kg|co|ltd|inc|jr|rev|bzw|evtl|gem|lt|sigg?|dott|mme|mlle|vs|etc|rd|ave?|blvd|bd|kl|sv|sf|sto?a?|pl|nám|tř|hr|hl|mt|sgt|capt|gen|ing|mgr|dipl|mag|św|ks|bł|tlf|tfn|kap|kath|ev|pp?|г|ул|пр|д|св|тел|руб|шт|[^\W\d_])\.\Z", re.IGNORECASE)
_DASHED = re.compile(r"\s+[–—]\s*|\s+-\s+|\s+=\s+|\s+\|\s+|\t+|\s+(?:→|=>|->)\s+")
_FROM = re.compile(r"(?:\b(?:19|20|1[34])\d\d|\d{1,2}[:.]\d\d(?:\s?[ap]\.?m\.?)?|\b\d{1,2}\s?[ap]\.?m\.?)\Z", re.IGNORECASE)
_TILL = re.compile(r"(?:(?:19|20|1[34])\d\d|\d{1,2}[:.]\d\d|\d{1,2}\s?[ap]\.?m\b)", re.IGNORECASE)
_CLASS_TIME = re.compile(r"(\D.{1,58}?)\s*\((\d{1,2}[:.]\d\d(?:\s?[ap]m)?\s*(?:–|—|-|to|bis|a|à|hingga|sampai|تا|إلى)\s*\d{1,2}[:.]\d\d(?:\s?[ap]m)?)\)\Z", re.IGNORECASE)


def _is_sentence(name):
    """Say whether words before a colon or dash hold the end of a sentence, and so are no name."""
    for dot in re.finditer(r"[.!؟?]\s+(?=(\S+))", name):
        before = name[:dot.start() + 1]
        day = re.search(r"\b(?:\d{1,2}|20\d\d)\.\Z", before)
        if not (_SHORTENED.search(before) or day and (dot[1][0].isdigit() or is_time(f"{day[0]} {dot[1]}") or is_time(dot[1]))):
            return True
    return False


def first_sentence(text, least=3, most=60):
    """Split a text behind its first short sentence, and not behind "Mr." or "St.". Returns (the sentence, the rest) or None."""
    for stop in re.finditer(r"[.؛;]\s+(?=\S)", text):
        if stop.start() > most or "\n" in text[:stop.start()]:
            return None
        before = text[:stop.start() + 1]
        day = re.search(r"\b\d{1,2}\.\Z", before)
        if stop.start() >= least and not (text[stop.start()] == "." and (_SHORTENED.search(before) or day and is_time(f"{day[0]} {text[stop.end():].split()[0]}"))) and before.count("(") == before.count(")"):
            return text[:stop.start()], text[stop.end():]
    return None


def split_name(text):
    """Split "Name: the rest" at its colon, dash or question mark. Returns ("", text) when there is nothing to split."""
    text = text.strip()
    bold = re.match(r"(\*\*|__)(.+?)\1(?![^\W\d_])\s*(?:[:：]|[–—-](?=\s)|,(?=\s))?\s*(.*)\Z", text, re.DOTALL)
    if bold and len(bold[2]) <= 90:
        name, rest = bold[2].strip(" :："), bold[3].strip()
        words, price = split_name(rest) if re.match(r"(?:\*\*|__).+?(?:\*\*|__)\s*[,(]", text) else ("", "")
        amount = split_amount(price) if words and len(words) < 120 else None
        if amount and is_money(amount[0]):       # "**Mixed board**, ham and cheese for two: 16 €"
            words = re.sub(r"\(([^()]*)\)", r"\1", words)
            return name, f"{price}, {words}" if amount[2] else f"{price} ({words})"
        return name, rest
    timed = TIME_FIRST.match(plain_digits(text))
    if timed and timed.end() < len(text) and (":" in timed[1] or not units([text])[1] and not is_money(text)):
        return text[:timed.end(1)].strip(), text[timed.end():].strip()
    dated = _CLASS_TIME.fullmatch(plain_digits(text))
    if dated:       # "Morning yoga (7:00 - 8:00)"
        return text[:dated.end(1)].strip(), text[dated.start(2):dated.end(2)]
    asked = re.match(r"([^\n]{3,200}?(?:[؟？]|\?(?=[\s*_)\]\"”»])))\s*\n?\s*(\S.*)\Z", text, re.DOTALL)       # the "?" inside an address asks nothing
    if asked and not re.match(r"[)\]\"”]", asked[2]):
        return asked[1], asked[2].strip()
    for colon in re.finditer(rf"\s*(?::(?:\s+|\Z)|{_TIGHT_COLON})", text.partition("\n")[0] if "\n" in text[:71] else text):
        name = text[:colon.start()]
        if len(name) > 70 or "](" in name or _is_sentence(name):
            break
        if name and name.count("(") <= name.count(")"):       # "Soup (contains: milk): $5"
            return name.strip(), text[colon.end():].strip()
    for dash in _DASHED.finditer(text):
        name, rest = text[:dash.start()].strip(), text[dash.end():].strip()
        if not name or not rest:
            continue
        if len(name) > 70 or _is_sentence(name):
            break
        if name.count("(") <= name.count(")") and not (_FROM.search(plain_digits(name)) and _TILL.match(plain_digits(rest))):       # but not inside "(2016 - 2019)"
            return name, rest
    return "", text


_CUT = re.compile(r"\s*\(|\s*[;،؛](?=\s)|,(?=\s)|\s[–—-]\s|\s·\s|:\s|\n|\.\s")


def split_amount(text):
    """Split "$18 an hour, up to four dogs" into the amount, what it is for, and the rest. None when it does not begin with one amount."""
    text = text.strip()
    plain = plain_digits(text)
    first = re.search(r"\d", plain)
    if not first or first.start() > 14:
        return None
    cut = _CUT.search(plain, first.start())
    base, rest = (text[:cut.start()], text[cut.start():]) if cut else (text, "")
    rest = rest.strip(" \n,;،؛–—·:.-")
    rest = rest[1:-1] if rest.startswith("(") and rest.endswith(")") and rest.count("(") == 1 else rest
    if not is_money(base) and DATED.search(plain_digits(base)) or read_number(base) is None or MISSING.search(base):       # "Rp1.250.000" has the dots of a date
        return None
    unit = ""
    if is_money(base):       # the words behind the currency say what the price is for
        words = re.split(r"(?<=\S)\s+|(?<=\S)(?=/)", base)
        for count in range(1, len(words)):
            if is_money(" ".join(words[:count])) and units([" ".join(words[:count])]) == units([" ".join(words[:count + 1])]) or words[count].startswith("/"):
                if is_money(" ".join(words[:count])) and not re.match(r"[\d.,٬٫]+\Z", plain_digits(words[count])):
                    base, unit = " ".join(words[:count]), " ".join(words[count:])
                    break
        if len(unit) > 30:
            unit, rest = "", " ".join(filter(None, (unit, rest)))
    elif len(base) > 26 or len(re.findall(r"[^\W\d_]+", base)) > 3:
        return None
    return base.strip(), unit.strip(), rest


def capital(text, language):
    """Begin a text on the page with a capital, because what stands behind a colon in the notes often has none."""
    word = re.match(r"[^\W\d_]{2,}(?![\w.@/:])", text)
    if not word or not word[0].islower():
        return text
    return ("İ" if text[0] == "i" and language in ("tr", "az") else text[0].upper()) + text[1:]


_SIDE = r"((?:[^=(,;،]|,(?=\d)){1,28}?)"
_PRODUCT = re.compile(rf"{_SIDE}\s*(?:(?<=[\s\d.²³])[xX×✕*](?=\s|\D?\d)|@)\s*{_SIDE}(?:\s*=\s*{_SIDE})?\s*(?=,(?!\d)|[;،(]|\Z)(.*)\Z", re.DOTALL)


_ONE_NUMBER = re.compile(r"\d(?:[\d.,٬٫'’\u00a0\u202f ]*\d)?")


def multiplied(text, language, like=()):
    """Work out "3 × $1,800" to "$5,400 (3 × $1,800)". Returns (the text, whether a result that stood there was wrong).

    ``like`` are other amounts of the page, which show how it writes its thousands.
    """
    found = _PRODUCT.match(text)
    sides = [found[1].strip(), found[2].strip()] if found else []
    priced = [is_money(side) for side in sides]
    sign = decimal_sign([*sides, *like], language)
    numbers = [read_number(side, sign) for side in sides]
    if sum(priced) != 1 or None in numbers:
        return text, False
    price = sides[priced.index(True)]
    price = (split_amount(price) or (price,))[0]       # three nights at "$80 per night" are $240, and no longer per night
    like = [_ONE_NUMBER.sub(shown[0], price, count=1) for shown in map(_ONE_NUMBER.search, like) if shown]       # their marks, but the currency of this one
    result = write_like(round(numbers[0] * numbers[1], 6), [price, *like], language, uses_native_digits(text, language))
    given = read_number(found[3]) if found[3] else None
    rest = found[4].strip(" ,;،")
    rest = rest[1:-1] if rest.startswith("(") and rest.endswith(")") else rest
    said = re.fullmatch(r"\W*(?:[^\W\d]+\W+){0,2}?(\D{0,4}\d[\d.,٬٫ \u00a0\u202f'’]*\D{0,6})", rest)       # ", so $5,400"
    if said and is_money(said[1]) and abs((read_number(said[1]) or 0) - numbers[0] * numbers[1]) < 0.006:
        rest = ""
    return f"{result} ({sides[0]}\u00a0×\u00a0{sides[1]}{'; ' + rest if rest else ''})", given is not None and abs(given - numbers[0] * numbers[1]) > 0.006


_RESULT = re.compile(r"(.*\d.*?)\s*(?:[=:→]|=>|->|[,;،]?\s(?:soit|so|total|in all|in total|en tout|insgesamt|zusammen|en total|em tudo|jadi|jumlah|totaal|toplam|یعنی|جمعا|أي)(?!\w):?)\s*(\D{0,5}\d[\d.,٬٫ \u00a0\u202f'’]*[^\d,;:(]{0,12})", re.DOTALL | re.IGNORECASE)


def result_first(text):
    """Turn "60 € a day, 5 days: 300 €" round to "300 € (60 € a day, 5 days)", because the result is what counts."""
    found = _RESULT.fullmatch(text)
    if not found or not is_money(found[2]) or found[1].count("(") != found[1].count(")"):
        return text
    words, result = found[1].split(), read_number(found[2])
    first = next((number for number in (read_number(" ".join(words[:count])) for count in (3, 2, 1) if is_money(" ".join(words[:count]))) if number), None)
    if not first or not result or result <= first or abs(result / first - round(result / first)) > 1e-6:
        return text
    if text[found.end(1):].lstrip()[0] == ":" and str(round(result / first)) not in re.findall(r"\d+", plain_digits(found[1])):       # "$10 each, family: $30" are two prices
        return text
    return f"{found[2].strip()} ({found[1].strip()})"


def has_amount(item):
    name, rest = split_name(item.said)
    return bool(name) and split_amount(rest) is not None


def split_price(text):
    """The same for a price list, where a price may also be a range, "free" or still in [brackets]."""
    found = split_amount(text)
    if found:
        return found if is_money(found[0]) else None
    plain = plain_digits(text)
    cut = _CUT.search(plain, 1 + (re.search(r"\d", plain) or re.match("", plain)).start())
    base, rest = (text[:cut.start()], text[cut.start():].strip(" \n,;،–—·:.-")) if cut else (text, "")
    if len(base) <= 40 and (FREE.match(base) or MISSING.match(base) or re.search(r"\d", plain_digits(base)) and any(map(is_money, re.findall(r"\D*\d[\d.,٬٫]*\D*", base)))):
        return base.strip(), "", rest[1:-1] if rest.startswith("(") and rest.endswith(")") else rest
    return None


def priced_end(text):
    """Split "Flat white £3.20" before its price."""
    words = text.split()
    for count in range(min(3, len(words) - 1), 0, -1):
        end = " ".join(words[-count:])
        if is_money(end) and re.match(r"\D{0,4}\d", plain_digits(end)):
            return " ".join(words[:-count]).rstrip(" .:–—-…"), end
    return "", text
