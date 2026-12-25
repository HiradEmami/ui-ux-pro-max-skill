"""Starter pages: from one sentence to a finished offline HTML page, with the least possible work for the author.

A starter page is one self-contained HTML file (no script, no request) made from a short JSON file: a title, a
picture, and a list of sections. ``render_page.py "<brief>"`` chooses the kind of page, its colours and its drawing,
writes the page and the JSON, and says what is still example text. The author (often a small language model) edits
only the words and runs the same tool on the JSON.

- ``KINDS``: the kinds of page, each with one line that says when to use it.
- ``draft(brief, kind=None, language=None) -> (content, Match)``: the JSON to start from.
- ``render_starter(content, base_dir=".") -> StarterPage``: the page, notes for the author, and what is left to fill in.
- ``run(args)``: the command-line route used by ``render_page.py``.
"""

import ast
from collections import Counter
from copy import deepcopy
from difflib import SequenceMatcher, get_close_matches
from functools import lru_cache
from hashlib import sha256
from html import escape, unescape
from io import StringIO
import json
from math import ceil
from pathlib import Path
import re
import sys
from tokenize import NEWLINE, NL, STRING, TokenError, generate_tokens
from typing import NamedTuple
from urllib.parse import quote

from template_locale import resolve_locale
from template_starter_art import ART, ICONS
from template_starter_charts import _ems, chart_style
from template_starter_examples import EXAMPLES
from template_starter_figures import LARGEST, TAX, begins_with_amount, decimal_sign, holds_words, is_money, is_percent, plain_digits, read_number, uses_native_digits
from template_starter_look import COLORS, FORMS, MODES, PARTS, SHEETS, VOICES, compare_css, resolve_color, starter_css
from template_starter_sections import (
    HERE, MISSING, NO, OWN_HEADING, SECTIONS, YES, Context, StarterProblem, heading, mail_parts, reach_lines, render_section, section_type, without_number,
)
from template_starter_times import is_time
from template_starter_words import (
    CALM_COLORS, CALM_PICTURES, LANGUAGE_NAMES, brief_title, guess_language, label, language_code, match_brief, primary, sure_language,
)


class Kind(NamedTuple):
    use: str          # when to choose it
    layout: str
    voice: str
    colors: tuple     # colour sets to choose from when the brief names no subject
    picture: str      # drawing when the brief names no subject; "" for a pattern, None for no picture


KINDS = {
    "business": Kind("a shop, service or club: what it offers, prices, how it works, contact", "wide", "friendly", ("forest", "ocean", "teal", "brick"), "shop"),
    "product": Kind("one product, app or idea: the offer, features, a comparison, questions", "wide", "plain", ("cobalt", "violet", "teal", "ink"), "rocket"),
    "numbers": Kind("figures at a glance: key numbers with their change, charts, a table", "board", "plain", ("ocean", "cobalt", "teal", "violet"), None),
    "report": Kind("a conclusion with its evidence, for a boss, client or teacher", "paper", "classic", ("cobalt", "slate", "teal", "plum"), None),
    "explainer": Kind("how something works, or what it is, with a diagram", "story", "friendly", ("ocean", "violet", "forest", "brick"), ""),
    "project": Kind("a school or science project: question, method, result", "story", "friendly", ("cobalt", "forest", "berry", "teal"), "science"),
    "compare": Kind("two to four options side by side, with a recommendation", "paper", "plain", ("teal", "cobalt", "plum", "slate"), None),
    "person": Kind("a CV or a page about one person", "profile", "plain", ("ocean", "ink", "teal", "plum"), None),
    "invitation": Kind("a party, wedding or event: what, when, where, how to answer", "card", "friendly", ("berry", "violet", "plum", "ocean"), "party"),
    "notice": Kind("something people must know or do: a closure, a change, a warning, a lost pet", "card", "plain", ("cobalt", "brick", "teal", "ocean"), None),
    "memorial": Kind("a funeral, a memorial or an obituary, in calm colours", "card", "classic", CALM_COLORS, None),
    "trip": Kind("a travel plan or a programme, day by day", "story", "friendly", ("ocean", "teal", "brick", "forest"), "plane"),
    "recipe": Kind("a recipe: ingredients to tick off, and steps", "story", "classic", ("brick", "honey", "olive", "berry"), "meal"),
    "plan": Kind("a plan or meeting notes: who does what by when, what was decided", "paper", "plain", ("teal", "ocean", "violet", "slate"), None),
    "menu": Kind("a menu or price list with its opening hours", "story", "classic", ("brick", "olive", "plum", "forest"), "meal"),
    "invoice": Kind('an invoice, quote or receipt; the total is added up for you, and "tax": "VAT 20%" in its table adds a tax', "paper", "plain", ("ink", "slate", "cobalt", "forest"), None),
    "links": Kind("a page of links to share, for one person or shop", "card", "friendly", ("violet", "teal", "berry", "ocean"), ""),
    "quiz": Kind("questions that show the right answer at once", "story", "friendly", ("violet", "cobalt", "teal", "berry"), "school"),
}

# Another drawing for an example that is not the plain one of its kind, when the brief names no subject.
_VARIANT_VOICES = {"invitation/wedding": "classic"}
_VARIANT_PICTURES = {"business/lessons": "school", "invitation/wedding": "wedding", "invitation/event": "people", "notice/lost": ""}
# What a headline must say, where the brief is too long to be one.
_TITLE_BLANK = {"en": "[the main point in one line]", "fa": "[نکتهٔ اصلی در یک خط]", "ms": "[isi utama dalam satu baris]"}

_TOP_FIELDS = ("page", "language", "direction", "look", "site", "eyebrow", "title", "text", "buttons", "note", "picture", "caption",
               "role", "contact", "sections", "brief", "description")
_MARK = re.compile(r"\n<!-- made by render_page\.py ([0-9a-f]{16})(?: from ([0-9a-f]{16}))? -->\n\Z")


class StarterPage(NamedTuple):
    html: str
    notes: tuple        # things the author may want to correct
    blanks: tuple       # facts still in [brackets]
    leftovers: tuple    # places that still hold the example's text
    hints: tuple = ()   # the notes that may stay as they are
    alike: tuple = ()   # short words and numbers that also stand in the example, which may be right here too


# Starting content -------------------------------------------------------------------------------------------

def example(name, language="en"):
    """Return the finished example of a kind, or of a variant such as ``invitation/wedding``, in English if need be."""
    pages = EXAMPLES[name]
    return deepcopy(pages.get(primary(language), pages["en"]))


def _seeded(options, seed):
    return options[int(sha256(seed.encode("utf-8")).hexdigest(), 16) % len(options)]


def _example_name(match):
    return f"{match.kind}/{match.variant}" if match.variant else match.kind


_FOOD = ("meal", "bread", "cake", "birthday", "coffee", "nowruz", "lantern", "party", "wedding")


def _first_look(match, spec, brief):
    """Return the colour set and the picture (None for no picture) a brief starts with."""
    picture = _VARIANT_PICTURES.get(_example_name(match), spec.picture)
    if picture is not None and not (match.kind in ("menu", "recipe") and match.picture not in _FOOD):       # "Casa Lola" sells no houses
        picture = match.picture or picture or "pattern"
    if match.kind == "memorial":
        return _seeded(("slate", "ink"), brief), None       # the twigs above the name are enough
    if match.grave:
        return _seeded(CALM_COLORS, brief), None if picture is None else "none"
    urgent = "brick" if match.variant == "lost" else ""       # somebody passing by has to notice it
    return urgent or match.color or _seeded(spec.colors, brief), picture


def draft(brief, kind=None, language=None):
    """Return the content a brief starts from, and what the brief matched.

    The words are the finished example of that kind, because a small model copies quality better than it follows
    rules. Facts nobody gave (prices, names, addresses) are in [brackets].
    """
    if not isinstance(brief, str) or not brief.strip():
        raise ValueError("Say in one sentence what the page is about.")
    if kind is not None and kind not in KINDS:
        raise ValueError(f"Unknown starter page {kind!r}. Choose one of {', '.join(KINDS)}.")
    match = match_brief(brief, kind)
    language = language_code(language) if language else guess_language(brief)
    spec = KINDS[match.kind]
    content = example(_example_name(match), language)
    color, picture = _first_look(match, spec, brief)
    ordered = {"page": match.kind, "language": language, "brief": re.sub(r"\s+", " ", brief).strip(),
               "look": {"color": color, "type": _VARIANT_VOICES.get(_example_name(match), spec.voice), "mode": "light"}}
    # An example that asks for its title, such as "[Full name]", asks for something better than the brief.
    if "[" not in content["title"]:
        content["title"] = brief_title(brief) or _TITLE_BLANK.get(primary(language), _TITLE_BLANK["en"])
    if picture is not None:
        content["picture"] = picture
    ordered.update(content)
    return ordered, match


# Page -------------------------------------------------------------------------------------------------------

# Fields that are addresses or names of files and not words for the reader.
_NOT_WORDS = ("link", "href", "url", "id", "picture", "image", "photo", "file", "src", "art", "color", "brief")
_PAIR = re.compile(r"<(?P<tag>b|strong|h[1-6]|p|div|span|i|em|u|small|ul|ol|li|font|section|center|mark|s|del|strike|code|blockquote|sub|sup)(?:\s[^<>]*)?>(?P<words>(?:(?!<(?P=tag)\b).)*?)</(?P=tag)\s*>", re.IGNORECASE | re.DOTALL)
_LINK = re.compile(r"<a\s[^<>]*?href\s*=\s*[\"']([^\"'<>\s]*)[\"'][^<>]*>(.*?)</a\s*>", re.IGNORECASE | re.DOTALL)
_MARKS = tuple((re.compile(pattern, re.MULTILINE), new) for pattern, new in (
    (r"\A\s*[-*]\s+\[[ xX✓]?\]\s+(?=\S)", ""),                                     # a box to tick in markdown
    (r"^[^\S\n]{0,3}#{1,6}[^\S\n]+(?!of\b)(?=\S)", ""),
    (r"(?<!\w)__(?!(?:init|main|name|str|repr|len|call|file|doc|dict|enter|exit|eq|iter|getitem)__)(?=[^\s_])(.+?)(?<=[^\s_])__(?!\w)", r"**\1**"),
    (r"<(https?://[^<>\s]+|[^<>\s@]+@[^<>\s@]+\.[^\W\d_]+)>", r"[\1](\1)"),
    (r"(?<![\w*])\*(?=[^\s*])([^*\n]+?)(?<=[^\s*])\*(?![\w*])", r"\1"),
    (r"(?<![\w_])_(?=[^\s_])([^_\n]+?)(?<=[^\s_])_(?![\w_])", r"\1")))


_LOW, _HIGH = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉"), str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹")
# Web addresses, also those of [links](address), keep every sign.
_KEPT = re.compile(r"(?:https?://|www\.)[^\s<>\"'`]+?(?=[)\]]*(?:[\s<>\"'`]|\Z))|(?<=\]\()[^()\s]+(?=\))", re.IGNORECASE)


# "> We loved the garden." is a quote in markdown, but "> RM 100" and "> two years" say how much. In a quote section
# every ">" is a sign of markdown. A short field, such as a cell, only loses it before a whole sentence.
_QUOTE = re.compile(r"(?:^[^\S\n]{0,3}>(?:[^\S\n][^\n]*)?(?:\n|\Z))+", re.MULTILINE)
_SENTENCE = re.compile(r"[.!?…。！？؟۔।][\"”»’'」』*)]*\s*\Z")
_SAID = ("quote", "quotes", "testimonial", "testimonials")
_RUNNING = frozenset(("text", "body", "paragraphs", "quote", "note", "intro", "answer", "description"))      # fields of whole sentences


def _unquoted(text, key, said):
    """Take the ">" of markdown off the quotes in a text."""
    if ">" not in text or key in ("question", "why") and "\n" not in text.strip() or re.search(r"^\s*(?:[=≥≤]|<(?![a-zA-Z/!]))", text, re.MULTILINE):       # a lesson about signs
        return text

    def bare(match):
        lines = match[0].split("\n")
        words = [line.strip(" \t>") for line in lines]
        if not any(words):       # the sign itself, as in a table of signs
            return match[0]
        paragraphs = any(line.strip() == ">" for line in lines)
        if not said and not paragraphs and (any(map(begins_with_amount, words)) or key not in _RUNNING and not _SENTENCE.search(match[0])):
            return match[0]
        return "\n".join(re.sub(r"\A\s*>[^\S\n]*", "", line) for line in lines)

    return _QUOTE.sub(bare, text)


def _tidy(text):
    """Turn the HTML and markdown that tools write out of habit into plain words, **bold** and [links](address)."""
    def pair(match):
        tag, words = match["tag"].lower(), match["words"].strip()
        if tag in ("sub", "sup") and words.isascii() and words.isdigit():
            return words.translate(_LOW if tag == "sub" else _HIGH)
        around = {"b": "**", "strong": "**", "s": "~~", "del": "~~", "strike": "~~", "code": "`"}.get(tag, "") if words else ""
        return f"{around}{words}{around}" if around else f"\n- {words}" if tag == "li" else f"{words}\n\n" if tag[0] == "h" or tag in ("p", "div", "ul", "ol", "section", "blockquote") else words

    if not re.search(r"[<>&*_#\[]", text):
        return text
    parts = re.split(r"(`[^`\n]+`)", text)         # code stays as it is
    for index in range(0, len(parts), 2):
        part = re.sub(r"\s*<br\s*/?>\s*", "\n", parts[index], flags=re.IGNORECASE)
        part = _LINK.sub(r"[\2](\1)", part)
        for _ in range(4):
            part, count = _PAIR.subn(pair, part)
            if not count:
                break
        kept = []
        part = _KEPT.sub(lambda match: kept.append(match[0]) or f"\ue000{len(kept) - 1}\ue001", part) if "_" in part or "*" in part else part
        for pattern, new in _MARKS:
            part = pattern.sub(new, part)
        part = re.sub("\ue000(\\d+)\ue001", lambda match: kept[int(match[1])], part)
        parts[index] = re.sub(r"&(?:#\d{1,7}|#[xX][0-9a-fA-F]{1,6}|[a-zA-Z][a-zA-Z0-9]{1,30});", lambda match: unescape(match[0]).replace("\u00a0", " "), part)
    tidy = "".join(parts)
    return tidy.strip() if tidy != text else text


def _leaves(value, path=""):
    if isinstance(value, dict):
        for key, part in value.items():
            if key not in ("type", "kind", "shape", "icon", "tone", "trend", "link", "id", "picture", "states", "strong"):
                yield from _leaves(part, f"{path}.{key}" if path else key)
    elif isinstance(value, list):
        if value and all(isinstance(row, list) and len(row) == 2 and isinstance(row[1], (int, float)) for row in value):     # the points of a chart
            yield path, "; ".join(f"{row[0]} {row[1]}" for row in value)
            return
        for index, part in enumerate(value):
            yield from _leaves(part, f"{path}[{index}]")
    elif isinstance(value, str) and value.strip():
        yield path, value.strip()
    elif isinstance(value, (int, float)) and not isinstance(value, bool) and path.endswith((".value", ".price")):
        yield path, str(value)


_TICKED = ("checklist", "todo", "tasks", "checks", "ingredients")       # there "[x] Paid" is a box with its tick
_BOX = re.compile(r"^\s*(?:[-*]\s+)?\[[ xX✓✔]?\]\s+(?=\S)", re.MULTILINE)


def _kind_of(section):
    return str(section.get("type") or section.get("kind") or "").strip().lower()


def _ticks(section):
    return _kind_of(section) in _TICKED


def _missing(text):
    """The facts a text still asks for, such as [address]. Code in `backticks` asks for nothing."""
    return [re.sub(r"\s+", " ", match[0]).strip() for match in MISSING.finditer(re.sub(r"`[^`\n]+`", "", text))]


def _under(value, names):
    """Yield every text that stands in one of the named fields."""
    if isinstance(value, dict):
        for key, part in value.items():
            if key in names and isinstance(part, str):
                yield part
            else:
                yield from _under(part, names)
    elif isinstance(value, list):
        for part in value:
            yield from _under(part, names)


# Short words that name something on a page: a shop, a product, a price, a cell. The names of facts, such as "When", are not among them.
_NAMING = re.compile(r"site\.name|.*\.(?:value|price|name)|.*\bitems\[\](?:\.title|\[\])?|.*\brows\[\]\[\]")


def _bare(text):
    """A text without its capitals, marks and stops, to compare it with the example."""
    return " ".join(re.findall(r"[^\W_]+|[$€£%٪]", text.casefold()))


def _amounts(section):
    """The numbers of a chart or a table, in their order."""
    rows = section.get("points") if section.get("type") == "chart" else section.get("rows") if section.get("type") == "table" else None
    rows = [list(row.values()) if isinstance(row, dict) else row for row in rows] if isinstance(rows, list) else []
    cells = [read_number(cell) for row in rows if isinstance(row, list) for cell in row[1:] if not isinstance(cell, (dict, list))]
    return [number for number in cells if number is not None]


@lru_cache(maxsize=None)
def _example_amounts(kind):
    return [amounts for name, pages in EXAMPLES.items() if name.split("/")[0] == kind for page in pages.values()
            for section in page["sections"] for amounts in [_amounts(section)] if len(amounts) > 3]


def _same_amounts(section, kind):
    """Say whether the numbers of a chart or a table are still those of the example, whatever its names are."""
    own = _amounts(section) if isinstance(section, dict) else []
    return len(own) > 3 and any(sum((Counter(own) & Counter(given)).values()) >= 0.7 * max(len(own), 4) for given in _example_amounts(kind))


def _place(path):
    return re.sub(r"\[\d+\]", "[]", path)


def _parts(content):
    """Yield the texts of a page part by part: what stands at the top, then every section."""
    top = {key: value for key, value in content.items() if key not in ("page", "language", "look", "brief", "direction", "sections")}
    yield list(_leaves(top))
    sections = content.get("sections")
    for index, section in enumerate(sections if isinstance(sections, list) else ()):
        leaves = list(_leaves(section, f"sections[{index}]"))
        if isinstance(section, dict) and section.get("type") in ("facts", "contact"):       # ["When", "Saturday"]: the first is the name of the fact
            leaves = [(re.sub(r"(items\[\d+\])\[0\]\Z", r"\1.label", path), text) for path, text in leaves]
        elif isinstance(section, dict) and _ticks(section):
            leaves = [(path, _BOX.sub("", text)) for path, text in leaves]
        yield leaves


@lru_cache(maxsize=None)
def _example_words(kind):
    """Return what the examples say: (whole sentences and charts, shorter texts of this kind, naming words by place,
    sentences with a [fact] in them as a pattern, whole sections, the words of the sentences of this kind)."""
    sentences, phrases, short, filled, whole, words = set(), set(), set(), set(), set(), set()
    for name, pages in EXAMPLES.items():
        own = name.split("/")[0] == kind
        for page in pages.values():
            for part in _parts(page):
                if len(part) > 1:
                    whole.add(tuple(_bare(text) for _, text in part))
                for path, text in part:
                    if "[" in text:
                        if own and len(MISSING.sub("", text)) >= 16:
                            filled.add("(.+?)".join(map(re.escape, MISSING.split(text))))
                    elif len(text) >= 36 or path.endswith("points"):
                        sentences.add(_bare(text))
                        if own and not path.endswith("points"):
                            words.add(tuple(re.findall(r"\w+", text.casefold())))
                    elif own and not path.endswith(".label") and (len(text) >= 16 or len(text) >= 3 and any(char.isdigit() for char in text)):
                        phrases.add(_bare(text))
                    elif own and _NAMING.fullmatch(_place(path)):
                        short.add((_place(path), text.casefold()))
    return sentences, phrases, short, re.compile("|".join(sorted(filled)) or r"(?!)"), whole, words


def _nearly(text, own):
    """Say whether a text is a sentence of the example with a few words changed."""
    words = re.findall(r"\w+", text.casefold())
    return any(SequenceMatcher(None, words, other, autojunk=False).ratio() >= 0.7 for other in own
               if len(set(words) & set(other)) * 10 >= 6 * min(len(set(words)), len(set(other))))


def _linked(value):
    """Yield the names of everything that has an address."""
    if isinstance(value, dict):
        address = next((value[key] for key in ("link", "href", "url") if isinstance(value.get(key), str)), "")
        if address.strip() and not MISSING.search(address):
            yield from (value[key] for key in ("label", "title", "text", "name") if isinstance(value.get(key), str))
        value = list(value.values())
    if isinstance(value, list):
        for part in value:
            yield from _linked(part)


def open_points(content):
    """Return (facts still missing, places that still hold the example's text, short words that the example holds as well).

    A whole sentence of the example gives it away. A short text such as "15:00" or "What does it cost?" may be just as
    true for this page, so it counts only where a sentence of the example still stands beside it, or where a whole
    section is still the example's.
    """
    blanks, leftovers, alike = [], [], []
    kind = str(content.get("page") or "").strip().lower()
    sentences, phrases, short, filled, whole, own = _example_words(kind)
    said = str(content.get("brief") or "").casefold()
    for part in _parts(content):
        near, untouched = [], len(part) > 1 and tuple(_bare(text) for _, text in part) in whole
        kept = len(leftovers)
        for path, text in part:
            blanks += _missing(text)
            bare = _bare(text)
            if bare in sentences or path == "title" and bare in phrases:
                leftovers.append(path)
            elif bare in phrases or (_place(path), text.casefold()) in short or "[" not in text and filled.fullmatch(text):
                near.append((path, text))
            elif len(text) >= 36 and _nearly(text, own):
                alike.append(text if len(text) <= 60 else text[:text.rfind(" ", 0, 56)] + " …")
        if len(leftovers) > kept or untouched:
            leftovers += [path for path, _ in near]
        else:
            alike += [text for _, text in near if text.casefold() not in said]       # what the person said is no leftover
    sections = content.get("sections")
    for index, section in enumerate(sections if isinstance(sections, list) else ()):
        path = f"sections[{index}].{'points' if isinstance(section, dict) and section.get('type') == 'chart' else 'rows'}"
        if not any(place.startswith(path) for place in leftovers) and _same_amounts(section, kind):
            leftovers.append(path)
    # A button that leads nowhere looks finished, so a link still in brackets counts as well, and so does a picture.
    for address in _under({key: value for key, value in content.items() if key != "look"}, _NOT_WORDS[:3] + _NOT_WORDS[4:10]):
        blanks += _missing(address)
    for text in filter(None, (text for part in _parts(content) for _, text in part)):
        blanks += [found for address in re.findall(r"\]\(([^()\s]*\[[^()]*)\)", text) for found in _missing(address)]
    linked = {name.strip() for name in _linked(content) if HERE.fullmatch(name)}       # "Add your review here" on a button with an address asks for nothing
    return tuple(dict.fromkeys(blank for blank in blanks if blank not in linked)), tuple(leftovers), tuple(dict.fromkeys(alike))


def _all_text(value):
    if isinstance(value, dict):
        return " ".join(_all_text(part) for key, part in value.items() if key not in ("link", "id", "page", "language", "look", "picture"))
    if isinstance(value, list):
        return " ".join(_all_text(part) for part in value)
    return value if isinstance(value, str) else ""


def _look(content, kind, notes):
    raw = content.get("look")
    if isinstance(raw, str):
        raw = {"color": raw}
    raw = raw if isinstance(raw, dict) else {}
    color = raw.get("color", raw.get("colour", raw.get("colors")))
    try:
        colors = resolve_color(color) if color else COLORS[KINDS[kind].colors[0]]
    except ValueError as error:
        notes.append(f"look: {error} The page uses {KINDS[kind].colors[0]}.")
        colors = COLORS[KINDS[kind].colors[0]]
    unknown = [str(name) for name in raw if name not in ("color", "colour", "colors", "type", "font", "mode") and not str(name).startswith("_")]
    if unknown:
        notes.append(f'look: "{unknown[0]}" is not used. "look" takes color, type and mode.')
    voice = str(raw.get("type", raw.get("font", KINDS[kind].voice))).strip().lower()
    if voice not in VOICES:
        notes.append(f'look: type "{voice}" is not known. Use one of {", ".join(VOICES)}. The page uses {KINDS[kind].voice}.')
        voice = KINDS[kind].voice
    mode = str(raw.get("mode", "light")).strip().lower()
    if mode not in MODES:
        notes.append(f'look: mode "{mode}" is not known. Use light, dark or auto. The page uses light.')
        mode = "light"
    return colors, voice, mode


def _buttons(value, ctx):
    raw = value if isinstance(value, list) else [value] if value else []
    if len(raw) > 3:
        ctx.warn(f"there are {len(raw)} buttons, and only the first three are shown; keep one or two")
    drawn = "".join(ctx.button(button, "" if index == 0 else " quiet") for index, button in enumerate(raw[:3]))
    return f'<div class="actions">{drawn}</div>' if drawn else ""


def _site(content, ctx):
    raw = content.get("site")
    if isinstance(raw, str):
        raw = {"name": raw}
    node = ctx.node(raw if isinstance(raw, dict) else {}, "site")
    return node, ctx.words(node.take("name", "title", default="")), ctx.words(node.take("date", "period", "when", default=""))


# "18 cm" and "496,65 €" stay on one line of a headline.
_WITH_UNIT = re.compile(r"(?<![\w.,/-])(\d[\d.,'’]{0,7}) ((?:%|[€£₽₺₴₸₹₫]|[cmk]?m[²³]?|kg|g|ml|l|kWh|°[CF]|min|h|am|pm|zł|kr|Kč|Ft|DT|DH|CHF|EUR|USD|MYR)(?![\w])[^\s<]*)")
_JOINED = re.compile(r"(?<![\w-])(?=[\w-]{3,16}(?![\w-]))\w+(?:-\w+)+")
_WORD_OR_TAG = re.compile(r"(?<!\S)((?:<[^>]*>)*)([^\s<>]+)((?:<[^>]*>)*)(?!\S)|<[^>]*>")


def _headline(html, rtl=False):
    """Keep short words with a hyphen, such as "gotong-royong", on one line of a headline, and no "à" or "و" alone at its end."""
    parts = re.split(r"(<[^>]+>)", html)
    parts[::2] = [re.sub(r"(?<!\S)([^\W\d_]) (?=\S)", "\\1\u00a0", part) for part in parts[::2]]       # but not the "s" of "Pemberton&#x27;s Cobblers"
    parts = re.split(r"(<[^>]+>|&[^;\s]+;)", "".join(parts))

    def kept(match):        # with its brackets and commas, for a line may end between a box and the sign beside it
        word = match[2] and _JOINED.search(re.sub(r"&[^;\s]+;", " ", match[2]))
        if not word:
            return match[0]
        # Not even the blank before a French colon holds a box back, so there the word is none.
        joined = "\u00a0" in (match.string[match.end():match.end() + 1], match.string[max(0, match.start() - 1):match.start()]) and len(match[2]) < 13
        return f'{match[1]}<span class="{"one" if joined else "keep"}">{match[2]}</span>{match[3]}'
    if not rtl:
        parts[::2] = [_WITH_UNIT.sub("\\1\u00a0\\2", part) for part in parts[::2]]
    # On a page that reads from right to left a box could change the order of "Wi-Fi 6".
    return "".join(parts) if rtl else _WORD_OR_TAG.sub(kept, "".join(parts))


def _title_size(title):
    """A long headline gets a smaller size, so that it stays a headline and not a wall of words."""
    width = sum(2 if ord(char) > 0x2E80 else 1 for char in title)
    return "" if width <= 44 else ' class="long"' if width <= 66 else ' class="longer"'


def _picture_for(page, spec, ctx):
    """The picture the author named. Without one, the drawing of the subject, when the brief or title names a subject."""
    named = page.take("picture", "image", "art", "photo")
    if named is not None or spec.picture is None or "picture" in page:
        return "" if str(named).strip().lower() in ("none", "no", "false") else named
    match = match_brief(f'{ctx.words(page.get("brief"))} {ctx.plain(page.get("title"))}')
    subject = "" if match.grave else match.picture
    if subject:
        ctx.warn(f'no "picture" is named, so the page shows "{subject}". Write "picture": "none" to leave it out', hint=True)
    return subject


# Above the name on a card of mourning: two twigs in the colour of the page, and no coloured picture.
SPRIG = (
    '<svg class="sprig" viewBox="0 0 200 42" aria-hidden="true" fill="currentColor">'
    '<g><path d="M100 33C72 35 42 27 16 8" fill="none" stroke="currentColor" stroke-width="1.3"/><ellipse rx="8.2" ry="2.5" cx="8.4" transform="translate(86.4 33.2)rotate(-211)"/><ellipse rx="7.6" ry="2.5" cx="7.9" transform="translate(74.4 32.1)rotate(-136)"/><ellipse rx="7.1" ry="2.5" cx="7.4" transform="translate(63.2 30.0)rotate(-198)"/><ellipse rx="6.5" ry="2.5" cx="6.9" transform="translate(52.1 26.8)rotate(-127)"/><ellipse rx="6.0" ry="2.5" cx="6.4" transform="translate(41.2 22.5)rotate(-192)"/><ellipse rx="5.4" ry="2.5" cx="5.9" transform="translate(31.2 17.6)rotate(-117)"/><ellipse rx="4.9" ry="2.5" cx="5.4" transform="translate(21.5 11.8)rotate(-182)"/></g>'
    '<g transform="matrix(-1 0 0 1 200 0)"><path d="M100 33C72 35 42 27 16 8" fill="none" stroke="currentColor" stroke-width="1.3"/><ellipse rx="8.2" ry="2.5" cx="8.4" transform="translate(86.4 33.2)rotate(-211)"/><ellipse rx="7.6" ry="2.5" cx="7.9" transform="translate(74.4 32.1)rotate(-136)"/><ellipse rx="7.1" ry="2.5" cx="7.4" transform="translate(63.2 30.0)rotate(-198)"/><ellipse rx="6.5" ry="2.5" cx="6.9" transform="translate(52.1 26.8)rotate(-127)"/><ellipse rx="6.0" ry="2.5" cx="6.4" transform="translate(41.2 22.5)rotate(-192)"/><ellipse rx="5.4" ry="2.5" cx="5.9" transform="translate(31.2 17.6)rotate(-117)"/><ellipse rx="4.9" ry="2.5" cx="5.4" transform="translate(21.5 11.8)rotate(-182)"/></g></svg>')


def _shout(headline):
    """In "Lost: our cat Tom" on a notice the first word fills the width of the sheet, and the rest is the line below it."""
    wide = re.fullmatch(r'<h1[^>]*class="fits[^>]*><span style="([^"]*)">(.*)</span></h1>', headline, re.DOTALL)
    found = re.fullmatch(r"([^<>:&]{3,16}?)(?:\s|&nbsp;)?[:：]\s+(\S.*)", wide[2] if wide else re.sub(r"\A<h1[^>]*>|</h1>\Z", "", headline), re.DOTALL)
    if not found or re.search(r"\d", found[1]) or len(found[1].split()) > 2 or is_time(found[1]):
        return headline
    rest = f'<span class="then fits"><span style="{wide[1]}">{found[2]}</span></span>' if wide else f'<span class="then">{found[2]}</span>'
    return f'<h1><span class="shout" style="--word:{max(4.0, _ems(found[1].upper()) + 0.2):.1f}"><span>{found[1]}<span class="hide">: </span></span></span>{rest}</h1>'


def _hero(page, layout, ctx):
    title = page.take("title", "headline", "heading", default="")
    if not ctx.words(title):
        raise StarterProblem('page needs a "title": the main point of the page in one line')
    eyebrow = page.take("eyebrow", "kicker")
    # On a page about a person the subtitle is the role.
    text = page.take("text", "lead", *(() if layout == "profile" else ("subtitle",)), default="") or page.get("description") or ""
    lede = "".join(f'<p class="lede">{ctx.text(block)}</p>' for block in (text if isinstance(text, list) else [text]) if ctx.words(block))
    actions = _buttons(page.take("buttons", "button"), ctx)
    note = page.get("note")
    fine = f'<p class="fine">{ctx.text(note)}</p>' if note else ""
    top = f'<p class="eyebrow">{ctx.text(eyebrow)}</p>' if eyebrow else ""
    raw_picture, caption = _picture_for(page, KINDS[ctx.page_kind], ctx), page.get("caption")
    headline = ctx.title("h1", title, 5.5, _headline(ctx.text(title), ctx.rtl), _title_size(ctx.plain(title)))
    if ctx.page_kind == "memorial":       # "(née Devane)" is said more quietly than the name
        headline = re.sub(r"\s+(\([^()<>]{3,40}\))(?=</h1>|</span>)", r' <span class="also">\1</span>', headline)
    if layout == "profile":
        role = page.take("role", "subtitle")
        face = ctx.face(title, raw_picture) if raw_picture else ""       # initials in a circle look like the place of a missing photo
        return (f'<header class="wrap hero" id="top">{face}<div>{top}{headline}'
                + (f'<p class="role">{ctx.text(role)}</p>' if role else "") + lede + reach_lines(page, ctx) + actions + fine + "</div></header>")
    for own in ("role", "contact"):
        if page.get(own):
            ctx.warn(f'"{own}" is shown only on a person page' + ("; write a contact section" if own == "contact" else ""))
    if raw_picture and caption and ctx.words(caption) == ctx.words(raw_picture):       # the frame for a photo says "photo" already
        caption = ""
    if raw_picture and layout == "board":
        ctx.warn('a numbers page starts with its figures and shows no "picture"; put a photo in a "gallery" section, or leave "picture" out')
    drawn = ctx.picture(raw_picture, alt=ctx.plain(caption or "")) if raw_picture and layout != "board" else ""
    figure = f"<figure>{drawn}" + (f'<figcaption class="cap">{ctx.text(caption)}</figcaption>' if caption else "") + "</figure>" if drawn else ""
    if caption and not drawn:
        ctx.warn('"caption" is shown only under a picture')
    words = f"{top}{headline}{lede}{actions}{fine}"
    if layout == "wide":
        return f'<div class="wrap hero{"" if figure else " bare"}"><div>{words}</div>{figure}</div>'
    if layout == "card":
        figure = figure or (SPRIG if ctx.page_kind == "memorial" else "")
        if ctx.page_kind == "notice":       # the words first, for whoever passes by reads them and then looks at the photo
            return f'<header class="hero"><div class="mast"><div class="wrap">{top}{_shout(headline)}</div></div>{figure}<div class="wrap">{lede}{actions}{fine}</div></header>'
        return f'<header class="hero">{figure}<div class="wrap">{words}</div></header>'
    return f'<header class="wrap hero{"" if figure else " bare"}"><div>{words}</div>{figure}</header>'


# On a wide page these put their title beside the content instead of above it.
_BESIDE = ("steps", "questions", "timeline", "facts", "checklist", "points")
# On a page about a person, or beside a recipe, these belong in the narrow column.
_NARROW = ("facts", "tags", "contact", "checklist")
_FULL_ON_BOARD = ("numbers", "compare", "cards", "gallery", "prices", "people", "diagram")


class _Section(NamedTuple):
    kind: str
    id: str
    title: str
    menu: str
    html: str
    size: str
    height: float     # about how many lines it fills, to pair sections of a like size


def _name_title(section, kind):
    """Accept the other names people use for the title of a section."""
    if section.get("title"):
        return
    for name in ("heading", "headline", "name", "label"):
        if isinstance(section.get(name), str) and section[name].strip() and not (name == "name" and kind == "quote"):
            section["title"] = section[name]
            return


def _is_large(section):
    """A table that is hard to read in half the width."""
    columns, rows = section.get("columns"), section.get("rows")
    return isinstance(columns, list) and len(columns) > 5 or isinstance(rows, list) and len(rows) > 10


def _height(kind, section, html):
    """Estimate how many lines a section fills on a board."""
    if kind == "chart":
        points = section.get("points")
        return 13 if str(section.get("kind")) in ("columns", "line", "None") else 4 + 2 * (len(points) if isinstance(points, list) else 4)
    rows = html.count("<tr") + html.count("<li") + html.count("<details") + html.count("<dt")
    words = re.sub(r"<[^>]+>", " ", html)
    return 2 + 1.7 * rows + len(re.sub(r"\s+", " ", words)) / 90


# What stands on a page, how many letters wide a line of it is, how tall such a line is and what stands around it, in rem.
# The numbers come from 141 pages measured on paper. A line of notes that a model wrote is a paragraph, a point or a fact.
_TALL = (
    (r"<h1>(.*?)</h1>", 10.2, 4.5, 2.2), (r"<h1 [^>]*>(.*?)</h1>", 12.5, 3.8, 2.2), (r'<p class="lede">(.*?)</p>', 35, 1.9, 0.9), (r'<p class="eyebrow">(.*?)</p>', 32, 1.8, 0.7), (r"<h2[^>]*>(.*?)</h2>", 28, 1.9, 0.5),
    (r"<h3[^>]*>(.*?)</h3>", 33, 1.6, 0.9), (r'<p(?! class="(?:lede|eyebrow))[^>]*>(.*?)</p>', 41, 1.6, 0.5), (r"<li>(<i></i>.*?|[^<].*?)</li>", 40, 1.6, 0.9), (r"<summary[^>]*>(.*?)</summary>", 20, 0.8, 0.5),
    (r"<dd>(.*?)</dd>", 30, 1.8, 1.8), (r'<dd class="num[^>]*>(.*?)</dd>', 14, 2.6, 2.8), (r'<a class="btn[^>]*>(.*?)</a>', 28, 2.2, 0.4), (r"<li><a [^>]*>(.*?)</a>", 99, 5.0, 1.0), (r'<ul class="menu.*?</ul>', 9999, 2.6, 0), (r"<legend[^>]*>(.*?)</legend>", 20, 0.9, 1.2),
    (r"<label[^>]*>(.*?)</label>", 40, 1.6, 0.9), (r"<tr[^>]*>(.*?)</tr>", 99, 2.8, 0), (r"<blockquote>(.*?)</blockquote>", 34, 1.9, 4.2), (r'<div class="num[^>]*>(.*?)</div>', 12, 3.4, 2.9), (r'(<div class="note)', 99, 2.4, 0), (r"(<section )", 99, 1.0, 0),
    (r'(<figure class="chart)', 99, 14, 0), (r'(<svg viewBox="0 0 160 100")', 99, 24, 0),
)

# What only a card has: the box of a number, the band with the headline and the first word in it, and the hours of a memorial, which stand on lines of their own.
_TALL_ON = {
    "notice": ((r'(<a class="btn[^"]* call")', 99, 3.4, 0), (r'(<a class="btn[^"]* call post")', 99, 1.6, 0), (r"(<small>)", 99, 1.5, 0), (r'(<div class="mast")', 99, 0.6, 0), (r'(<span class="shout")', 99, 3.6, 0), (r"(<figure>)", 99, 0.6, 0)),
    "invitation": ((r'(<a class="btn[^"]* call[ "])', 99, 1.2, 0), (r'(</a><a class="btn[^"]* call[ "])', 99, -5.3, 0), (r"(<small>)", 99, 1.5, 0), (r"(<figure>)", 99, 0.6, 0), (r'(<div class="note)', 99, -2.4, 0), (r"(<tr)", 99, 0.5, 0), (r"(<label)", 99, 0.4, 0)),
    "memorial": ((r'(<a class="btn[^"]* call[ "])', 99, 1.0, 0), (r'(</a><a class="btn[^"]* call[ "])', 99, -5.1, 0), (r"(<small>)", 99, 1.5, 0), (r'(<header class="hero")', 99, -1.4, 0), (r"(<tr)", 99, 0.5, 0), (r'(<div class="when">[^<])', 99, 1.6, 0), (r'(<div class="note)', 99, -2.4, 0)),
}
# A short CV needs no side on paper.
_ONE_COLUMN = "@media print{html .halves{grid-template-columns:minmax(0,1fr)}html .halves aside .facts,html .halves aside .contact dl{display:flex;flex-wrap:wrap;gap:.6rem 2.5rem}html .halves aside h2{font-size:1.45rem}}"
# How large the type may become. Whoever hangs up a notice wants it to be read from afar.
_LARGEST = {"notice": 145, "invitation": 130, "memorial": 125}


def _paper_css(hero, columns, width=1.0, drawn=0, photo=False, kind=""):
    """The size of the type on paper, so that a notice or a CV fills one sheet and does not end on a second one.

    On a sheet of A4, or of Letter, there are some 1000 pixels. Where even small type needs more, the page takes a second sheet in the usual size.
    A short text becomes larger, and a photo gets what the words leave free: people look at it first.
    """
    def tall(html, share, narrow=1.0):
        html, count = re.sub(r"<svg (?!viewBox=\"0 0 160 100).*?</svg>|<figcaption.*?</figcaption>|<section [^>]*contact again.*?</section>", "", html, flags=re.DOTALL), 0
        for part in re.findall(r'<dl class="reach">.*?</dl>|<ul class="tags">.*?</ul>', html, re.DOTALL):       # side by side, as many as go into a line
            wide = sum(max(5.5, 2.4 + _ems(re.sub(r"<[^>]+>", " ", item))) for item in re.findall(r"<dd>.*?</dd>|<li>.*?</li>", part, re.DOTALL))
            html, count = html.replace(part, ""), count + (3.4 if "<dd>" in part else 2.6) * ceil(wide / (43 * share))
        for part in re.findall(r'<ol class="timeline">.*?</ol>', html, re.DOTALL) if share < 1 else ():       # on a CV the years stand beside it
            html, count = html.replace(part, ""), count + tall(part.replace("<ol class", "<ol data-class"), share * 0.6) + 0.5 * part.count("<li>")
        for pattern, letters, line, around in (*_TALL, *_TALL_ON.get(kind, ())):
            for part in re.findall(pattern, html, re.DOTALL):
                words = [" ".join(unescape(re.sub(r"<[^>]+>", " ", piece)).split()) for piece in part.split("<br>")]
                count += around + line * sum(max(1, ceil(_ems(piece) / (letters * share * narrow))) for piece in words)
        for pair, part in re.findall(r'<dl class="facts([^"]*)">(.*?)</dl>', html, re.DOTALL):       # large on a notice, and there two may stand beside each other
            count += (part.count("<dd>") - 4.6 * (part.count("<dd>") // 2) * bool(pair)) * (share == 1)
        return count
    if kind in _TALL_ON:       # the larger the type, the fewer letters stand in a line
        torn, pictured = drawn > 170, drawn not in (0, 175)
        least, most = (300, 420) if photo else (160, 280) if pictured else (0, 0)
        least = min(least, 170) if torn else least
        high = lambda size: 0.16 * size * (2 + sum(tall(html, 1.0, min(1.0, (703 / (0.16 * size) - 3.5) / 40)) for html in (hero, *(html for html, _ in columns))))
        wider = 1.1 if re.search("[\u0600-\u06ff]", hero) else 1.0       # and its lines are higher
        heights = [(size, wider * high(size)) for size in range(_LARGEST[kind], 65 if torn else 69, -3)]
        for least in (least, least * 2 // 3):       # rather a smaller drawing than a second sheet
            room = 975 - 175 * torn - least
            size, needed = next(((size, needed) for size, needed in heights if needed <= room * (0.92 if size > 90 else 0.965)), (0, 0))
            if size or not pictured:
                break
        if not size:       # a second sheet, and then no frame around the two
            return "@media print{html:root{font-size:78%}html .sheet,html .sheet main{display:block!important;min-height:0!important;border:0!important;overflow:visible!important}}"
        more = f";--{'photo' if photo else 'art'}:{min(most, round(least + 0.8 * max(0, room - needed)))}px" if pictured else ""
        return f"@media print{{html:root{{font-size:{size}%{more}}}}}"
    rem = 2 + tall(hero, 1.0) + max(tall(html, width * share) for html, share in columns)
    alone = 2 + tall(hero, 1.0) + sum(tall(html, 0.95) for html, _ in columns) + 2 * len(columns) if len(columns) > 1 and columns[1][0] else 99
    if alone < 58:       # a short CV needs no second column on paper
        rem = alone
    if kind == "person":
        def high(size):
            narrow = min(1.0, 703 / (0.16 * size) / 43)
            parts = [tall(html, share if share > 0.5 and alone >= 58 else 0.95 if alone < 58 else share, narrow) for html, share in columns]
            return 0.16 * size * (2 + tall(hero, 1.0, narrow) + (sum(parts) + 2 * len(parts) if alone < 58 else max(parts)))
        size = next((size for size in range(109 if columns[0][1] == 0.74 else 115, 69, -3) if high(size) <= 900), 78)
        return f"@media print{{html:root{{font-size:{size}%}}}}" + (_ONE_COLUMN if alone < 58 else "")
    fits = 100 * (945 - ((150 if drawn > 170 else 190) + (drawn > 170) * 175 if photo else drawn)) / (16 * rem)
    torn = drawn > 170       # strips to tear off belong on the same sheet, so there the type may be smaller
    size = 78 if fits < (52 if torn else 63) else max(66 if torn else 70, int(fits)) if fits < 100 else 100 if photo else min(122, int(100 + 0.55 * (fits - 100)))       # large words also break more often
    if photo and size > 80:
        size = max(80, min(size, int(100 * (945 - 300 - torn * 175) / (16 * rem))))
    room = f";--photo:{min(420, max(150 if torn else 190, round(945 - torn * 175 - 0.16 * size * rem)))}px" if photo else ""
    return f"@media print{{html:root{{font-size:{size}%{room}}}}}"


def _id_from(words):
    return re.sub(r"[^\w-]+", "-", words).strip("-").lower()


def _sections(page, layout, ctx):
    raw = page.take("sections", "blocks", "content", default=[])
    if not isinstance(raw, list):
        raise StarterProblem('page needs "sections" as a list')
    done, problems = [], []
    taken = {_id_from(ctx.words(value["id"])) for value in raw if isinstance(value, dict) and value.get("id")}
    for index, value in enumerate(raw):
        ctx.place = f"sections[{index}]"
        if not isinstance(value, dict):
            problems.append(f'{ctx.place} must be an object such as {SECTIONS["points"]}')
            continue
        section = ctx.node(value, ctx.place)
        try:
            ctx.kind = section_type(section, ctx)
            ctx.place = section.place = f"sections[{index}] ({ctx.kind})"
            _name_title(section, ctx.kind)
            wanted = _id_from(ctx.words(section.get("id"))) or ctx.kind
            ctx.section_id, count = wanted, 1
            while ctx.section_id in ctx.ids or not section.get("id") and ctx.section_id in taken:
                count += 1
                ctx.section_id = f"{wanted}-{count}"
            ctx.ids.add(ctx.section_id)
            if section.get("id"):       # a link to the id as the author wrote it finds its section
                ctx.renamed.setdefault(_slug(ctx.words(section.get("id"))), ctx.section_id)
            inner = render_section(section, ctx)
            if ctx.kind not in OWN_HEADING and not ctx.words(section.get("title")):     # no level of headings is skipped
                inner = inner.replace("<h3", '<h3 aria-level="2"')
            head = "" if ctx.kind in OWN_HEADING else heading(section, ctx)
            title = ctx.plain(section.get("title"))
            if layout == "wide" and head and (ctx.kind in _BESIDE or ctx.kind == "people" and inner.count("<li>") == 1):
                inner = f'<div class="side">{head}<div>{inner}</div></div>'
            else:
                inner = head + inner
            if ctx.kind == "big" and section.get("title") and section.get("value"):
                inner = '<div class="sec-head">' + ctx.title("h2", section.get("title"), more=f' id="{ctx.section_id}-title"') + "</div>" + inner
            size = ctx.words(section.take("size", "width", default="")).lower()
            if not size and ctx.kind == "table" and _is_large(section):
                size = "full"
            done.append(_Section(ctx.kind, ctx.section_id, title, ctx.plain(section.get("menu")), inner, size, _height(ctx.kind, section, inner)))
        except StarterProblem as error:
            problems.append(str(error))
    if problems:
        raise ValueError("The content needs these repairs:\n- " + "\n- ".join(problems + [note for note in ctx.notes if "Infinity" in note]))
    return done


def _tag(section, css="", inner=None):
    named = f' aria-labelledby="{section.id}-title"' if f'id="{section.id}-title"' in section.html else ""
    classes = " ".join(part for part in (css, "contact" if section.kind == "contact" else "") if part)
    classed = f' class="{classes}"' if classes else ""
    return f'<section id="{section.id}"{classed}{named}>{section.html if inner is None else inner}</section>'


def _wide(sections):
    parts, tinted = [], False
    for index, section in enumerate(sections):
        if section.kind == "contact":
            tinted = False
            parts.append(_tag(section, "", f'<div class="wrap">{section.html}</div>'))
            continue
        # Bands alternate, and the first section after the picture is a band, so the page has a rhythm.
        tinted = not tinted if index else section.kind not in ("text", "quote", "steps")
        parts.append(_tag(section, "tinted" if tinted else "", f'<div class="wrap">{section.html}</div>'))
    return "".join(parts)


def _board(sections):
    parts, index = [], 0
    sizes = {"full": "", "half": "w6", "wide": "w7", "narrow": "w5"}
    while index < len(sections):
        section = sections[index]
        panel = "" if section.kind in ("numbers", "note", "big") else "panel"
        following = sections[index + 1] if index + 1 < len(sections) else None
        if section.size in sizes:
            parts.append(_tag(section, f"{panel} {sizes[section.size]}".strip()))
        elif section.kind in _FULL_ON_BOARD or section.kind in ("note", "big") or following is None or following.size in sizes \
                or following.kind in _FULL_ON_BOARD or following.kind in ("note", "big") \
                or max(section.height, following.height) > 2.2 * min(section.height, following.height):   # half a card would stay empty
            parts.append(_tag(section, panel))
        else:
            parts += [_tag(section, "panel w7"), _tag(following, "panel w5")]
            index += 1
        index += 1
    return f'<div class="wrap grid">{"".join(parts)}</div>'


def _plain(sections):
    parts, index = [], 0
    while index < len(sections):
        section = sections[index]
        if section.kind == "checklist" and index + 1 < len(sections) and sections[index + 1].kind == "steps":
            parts.append(f'<div class="wrap beside">{_tag(section)}{_tag(sections[index + 1])}</div>')
            index += 2
            continue
        parts.append(_tag(section, "", f'<div class="wrap">{section.html}</div>'))
        index += 1
    return "".join(parts)


def _profile(sections):
    narrow = [section for section in sections if section.kind in _NARROW]
    wide = [section for section in sections if section.kind not in _NARROW]
    if not wide:       # a short page: the side box alone would leave the middle empty
        wide, narrow = [section for section in narrow if section.kind != "contact"] or narrow, [section for section in narrow if section.kind == "contact"]
        narrow = narrow if wide != narrow else []
    # Two columns look finished when both are filled. A side that is longer than the work of this person hands over its longest part, and what is too little for a side goes with it.
    long = lambda part: sum(section.height for section in part)
    loose = [section for section in narrow if section.kind != "contact"]
    while loose and long(narrow) > long(wide) + 1:
        section = max(loose, key=lambda one: one.height)
        loose.remove(section)
        narrow.remove(section)
        wide.append(section)
    if narrow and len(loose) == len(narrow) and long(narrow) < 0.4 * long(wide) and len(wide) + len(narrow) > 2:
        wide, narrow = wide + narrow, []
    wide.sort(key=sections.index)
    aside = f'<aside>{"".join(_tag(section) for section in narrow)}</aside>' if narrow else ""
    def beside(section):       # in one column the headings stand beside what they name, as on a printed CV
        head = re.match(r'<div class="sec-head">.*?</div>', section.html, re.DOTALL)
        return f'{head[0]}<div>{section.html[head.end():]}</div>' if head else f"<div></div><div>{section.html}</div>"
    if not narrow and len(wide) > 1:
        return f'<div class="wrap halves sole"><div>{"".join(_tag(section, "", beside(section)) for section in wide)}</div></div>'
    return f'<div class="wrap halves"><div>{"".join(_tag(section) for section in wide)}</div>{aside}</div>'


_BESIDE_CSS = """
.beside{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.7fr);gap:3rem;align-items:start}
.beside>section:first-child{background:var(--tint);border-radius:var(--r-card);padding:1.5rem 1.6rem;margin-bottom:3rem;--here:var(--tint)}
.beside h2{font-size:1.55rem}
@media screen and (max-width:52rem){.beside{grid-template-columns:minmax(0,1fr);gap:0}}
"""


# A memorial page does not stand on a strong colour. The extra sheet comes before the layout, hence the longer selector.
_STRIPS_CSS = """
.strips{display:grid;grid-template-columns:repeat(9,1fr);border-top:2px dashed var(--mute);margin-top:.5rem}.strips span{writing-mode:vertical-rl;height:9.5rem;padding:.4rem 0;display:grid;place-content:center;text-align:center;overflow:hidden;border-inline-start:0;border-left:2px dashed var(--mute);font-weight:700;font-size:1rem;line-height:1.25}.strips span:first-child{border-left:0}
@media print{html .sheet{width:100%;display:flex;flex-direction:column;min-height:calc(100vh - 3px)}html .strips{margin-top:auto;color:#000;break-inside:avoid}html .strips span{height:160px;font-size:17px}}
"""
_QUIET_CSS = """
.sprig{width:9.5rem;margin:2.75rem auto -1rem;color:var(--lead);opacity:.75}html .note{background:none;padding:0;box-shadow:none;border:0;display:block;text-align:center}html .note>.icon{display:none}html .note p{font-weight:400;font-style:italic;font-size:1.15rem}
html .timeline,html .timeline>li,html .timeline>li:last-child{display:block;border:0;margin-inline:auto;padding-inline:0}html .timeline{width:auto;text-align:center}html .timeline .when{display:block;font-size:1.05rem}html .timeline .when::first-letter{text-transform:uppercase}
html .sec-head h2{font-size:1.3rem}html .hero .lede{color:var(--ink);line-height:1.6}html footer{border:0;padding-top:0}html footer .wrap{font:var(--t-weight) 1.25rem/1.4 var(--t-head);color:var(--ink)}
@media print{html .sheet .wrap{width:min(100%,33rem)}html .sprig{margin-top:1.5rem}html .sheet .contact .btn[data-to],html .sheet .hero .btn[data-to]{font-size:1.2rem;text-decoration:none}}
@media screen{html body{background:var(--tint)}html .sheet{box-shadow:0 0 0 1px var(--line)}html .sheet .hero>figure .art:not(.frame){width:min(56%,15rem);aspect-ratio:16/11;margin:2.5rem auto 0;border-radius:var(--r-card)}}
html h1{font-size:calc(var(--fit,1)*clamp(2.1rem,1.6rem + 2.4vw,3.1rem))}html .timeline .what{border:0;padding-inline-start:0}html .timeline .what::before{display:none}
html .sheet .btn{background:none;color:var(--lead);box-shadow:none;padding-inline:.5rem;text-decoration:underline;text-underline-offset:.2em;font-size:1.15rem}
"""
# An invitation in the classic type is a printed card: soft paper around it, a fine line inside, and an arched picture.
_ARCH_CSS = """
@media screen{html body{background:var(--wash)}
html .sheet{box-shadow:0 0 0 1px var(--line),0 24px 60px -40px rgb(0 0 0/.4);position:relative;padding-block:1.4rem}
html .sheet::after{content:"";position:absolute;inset:.8rem;border:1.5px solid var(--lead);border-radius:calc(var(--r-big) - .7rem);opacity:.45;pointer-events:none}
html .hero>figure{padding-top:1.9rem}html .hero>figure .art,html .hero>figure .photo{width:min(78%,22rem);aspect-ratio:22/19;object-fit:cover;margin-inline:auto;border-radius:99rem 99rem var(--r-card) var(--r-card)}}
@media screen and (max-width:43rem){html .sheet::after{inset:.45rem;border-radius:1rem}html .sheet .wrap{width:calc(100% - 3.6rem)}}
@media print{html .sheet{background:#fff!important;border:4px double var(--lead)}html .sheet .hero{background:none;color:var(--ink);margin-bottom:0}html .sheet .hero .eyebrow{color:var(--lead)}html .sheet .hero>figure .art,html .sheet .hero>figure .photo{border-radius:99rem 99rem var(--r-card) var(--r-card)}}
"""
# Any other invitation opens like a folded card on a wide screen: the picture and the title on one side, the details on the other.
_SPREAD_CSS = """
@media screen and (min-width:66rem){
html .sheet{width:min(100% - 4rem,70rem);text-align:start}
html .sheet main{display:grid;grid-template-columns:1fr 1fr}
html .sheet .hero{background:var(--tint);padding-bottom:3rem;display:flex;flex-direction:column}html .sheet .hero>figure{flex:1;display:grid;min-height:19rem}html .sheet .hero>figure :is(.art,.photo){height:100%;min-height:0;object-fit:cover}html .sheet .hero .wrap,html .sheet .rest .wrap{width:auto;margin-inline:3rem}
html .sheet .rest{padding-block:3rem .5rem;align-self:center}
html .sheet .facts{text-align:start}html .sheet .timeline{width:auto;margin-inline:0}
html .sheet .actions,html .sheet .quote figcaption{justify-content:start}
html .sheet>footer{border-top:1px solid var(--line)}
}
"""
_LONG_CSS = """
@media screen and (min-width:66rem){
html .sheet main{display:block}
html .sheet .hero{display:grid;grid-template-columns:5fr 6fr;align-items:center;padding:0}html .sheet .hero>.wrap{padding-block:2.5rem}
html .sheet .hero>figure,html .sheet .hero>figure :is(.art,.photo){height:100%;object-fit:cover}
html .sheet .rest{columns:2;column-gap:4rem;padding:3rem 3rem .75rem}html .sheet .rest .wrap{margin:0}
html .sheet .rest section{break-inside:avoid}
}
"""


def _with_sum(hero, kind, ctx):
    """Put the figure that matters most beside the title: the total of an invoice, or how much of a plan is done."""
    if kind == "invoice" and ctx.total:
        size = " long" if len(ctx.plain(ctx.due or ctx.total)) > 11 else ""
        fine = re.search(r'<p class="fine">.*?</p>', hero)      # the day to pay by stands under the amount, but no bank details
        fine = fine if fine and len(re.sub(r"<[^>]+>", "", fine[0])) <= 120 else None
        hero = hero.replace(fine[0], "") if fine and "<figure>" not in hero else hero
        box = f'<dt>{escape(ctx.label("due" if ctx.due else "total"))}</dt><dd class="num{size}">{ctx.text(ctx.due or ctx.total)}</dd>' + (f'<dd class="fine">{fine[0][16:-4]}</dd>' if fine else "")
    elif kind == "plan" and ctx.done:
        done, count, word = ctx.done
        share = ctx.of(ctx.show(done), ctx.show(count))
        way = ' dir="ltr"' if "/" in share else ""
        box = (f'<dt>{ctx.text(word)}</dt><dd><span class="num"{way}>{share}</span>'
               f'<span class="bar" aria-hidden="true"><i style="--part:{done / count * 100:.0f}%"></i></span></dd>')
    else:
        return hero
    if "<figure>" in hero:
        return hero
    return hero.replace('class="wrap hero bare"', 'class="wrap hero bare with"', 1)[:-len("</header>")] + f'<dl class="sumup"><div>{box}</div></dl></header>'


def _again(body, hero):
    """Mark the section that only repeats the number under the headline of a notice. A phone shows it twice, paper once."""
    number = lambda part: set(re.findall(r'<a class="btn[^>]* href="([^"]+)"', part))
    for found in re.finditer(r'<section (?:[^>]* )?class="contact".*?</section>', body, re.DOTALL):
        if number(found[0]) and number(found[0]) <= number(hero) and "<dl" not in found[0] and "<p" not in found[0]:
            body = body.replace(found[0], found[0].replace('class="contact"', 'class="contact again"', 1), 1)
    return body


def _said_once(html):
    """On paper a button shows its address. Where the page says that address anyway, once is enough, and the button itself is not printed.

    A button whose own words hold the number, such as "Phone: 600 555 018", is printed as these words, or nobody could call. When
    two buttons do, the last one is printed, which stands below the heading about reaching somebody. A notice shows both, because
    whoever finds the cat must see the number at once.
    """
    plain = lambda part: " ".join(re.sub(r"<[^>]+>", " ", re.sub(r"<wbr>|</?span\b[^>]*>", "", part)).split())       # a span or a wbr may stand inside an address
    said, left = plain(_BUTTON.sub(" ", html)), Counter(re.findall(r'<a class="btn[^>]* data-to="([^"]*)"', html))
    notice = html.startswith('<div class="sheet"')

    def printed(button):
        address = re.search(r' data-to="([^"]*)"', button[0])
        if not address:
            return button[0]
        left[address[1]] -= 1
        own = plain(button[0])
        number = re.sub(r"\D", "", plain_digits(own)).lstrip("0")
        named = address[1] in own or len(number) > 6 and re.sub(r"\D", "", plain_digits(address[1])).endswith(number)
        if left[address[1]] and not notice if named else address[1] in said:
            return button[0].replace(address[0], "", 1)
        return button[0].replace(address[0], ' data-to=""', 1) if named else button[0]

    def beside(link):
        """The address behind words such as "Call us", which paper cannot open. Words that say it already need no second one."""
        way = re.sub(r"^(?:mailto:|tel:|sms:|https?://)|/$", "", link["href"], flags=re.IGNORECASE)
        way = way.split("?")[0] if link["href"].lower().startswith(("mailto:", "sms:")) else way
        words, digits = plain(link["words"]), re.sub(r"\D", "", way)
        said = way.casefold() in words.casefold() or link["href"].lower().startswith(("tel:", "sms:")) and re.sub(r"\D", "", plain_digits(words)).lstrip("0")[-8:] in digits and re.search(r"\d{4}", re.sub(r"\D", "", plain_digits(words)))
        web = link["href"].lower().startswith("http")
        return link[0] if bool(said) != web else link[0].replace("<a ", f'<a data-at="{"" if web else way}" ', 1)       # the style sheet writes every other web address

    def whole(address):       # where a line may end in it, for the style sheet can write no tags
        return "\u200b".join(mail_parts(address[0])) if "@" in address[0] and len(address[0]) > 22 else address[0].replace(" ", "\u00a0")
    return re.sub(r'(?<= data-(?:to|at)=")[^"]+', whole, _PLAIN_LINK.sub(beside, _BUTTON.sub(printed, html)))


_BUTTON = re.compile(r'<a class="btn[^>]*>.*?</a>', re.DOTALL)
_PLAIN_LINK = re.compile(r'<a (?!class="(?:btn|skip|logo))(?:class="[^"]*" )?href="(?P<href>(?:mailto:|tel:|sms:|https?://)[^"]+)"[^>]*>(?P<words>.*?)</a>', re.DOTALL | re.IGNORECASE)


def _icon_link(name, color, ink):
    """A tab icon: the first letter of the site on its main colour."""
    letter = next((char for char in name if char.isalnum()), "•").upper()
    drawing = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="15" fill="{color}"/>'
               f'<text x="32" y="45" font-family="sans-serif" font-weight="700" font-size="38" text-anchor="middle" fill="{ink}">{escape(letter)}</text></svg>')
    return f'<link rel="icon" href="data:image/svg+xml,{quote(drawing)}">'


def _slug(name):
    return re.sub(r"[\W_]+", "-", str(name).casefold()).strip("-")


def _repair_links(html, ctx, sections):
    """Point a link to a section that does not exist at the closest one that does."""
    known = [section.id for section in sections]
    named = {**{_slug(name): name for name in reversed(known)},
             **{_slug(name): section.id for section in reversed(sections) for name in (section.title, section.menu) if name}, **ctx.renamed}
    for place, target in dict.fromkeys(ctx.links):
        if target in known or target in ("top", ""):
            continue
        if _slug(target) in named:       # "#allergy" is the section whose title or menu word is "Allergy"
            html = html.replace(f'href="#{escape(target, quote=True)}"', f'href="#{named[_slug(target)]}"')
            continue
        near = get_close_matches(target.lower(), known, 1, 0.5)
        goal = near[0] if near else "contact" if "contact" in known else "top"
        ctx.notes.append(f'{place}: the link "#{target[:60]}" has no section, so it goes to "#{goal}". Sections: {", ".join("#" + name for name in known) or "none"}.')
        html = html.replace(f'href="#{escape(target, quote=True)}"', f'href="#{goal}"')
    return html


# About ten pages of a book. One text that is longer belongs in sections of its own.
MAX_TEXT = 20_000


def _even(text, words=True):
    """Leave out half an emoji and long runs of blanks, which no page shows. Only words for the reader have a limit."""
    text = re.sub("[\ud800-\udfff]", "", text.replace("\r\n", "\n").replace("\r", "\n"))
    text = re.sub(r"\n(?:[^\S\n]*\n){2,}", "\n\n", re.sub(r"[^\S\n]{4,}", " ", text))
    if words and len(text) > MAX_TEXT:
        raise ValueError(f'The text that begins with "{text[:50].strip()}" has {len(text):,} characters. Use at most {MAX_TEXT:,} in one text, and put the rest in sections of their own.')
    return text


def _with_code(raw, tidy):
    """Keep the options of a quiz about HTML, such as <br> and <b>text</b>, where tidying would empty them or make two alike."""
    name = next((name for name in ("options", "choices", "answers") if isinstance(raw.get(name), list)), None)
    given, clean = ([_even(part) if isinstance(part, str) else part for part in raw[name]], tidy[name]) if name else ((), ())
    texts = [str(part) for part in given]
    if len(clean) == len(given) and len(set(texts)) == len(texts) and (len(set(map(str, clean))) < len(texts) or any(old.strip() and not str(new or "").strip() for old, new in zip(texts, clean))):
        code = lambda part: f"`{part.strip()}`" if isinstance(part, str) and re.search(r"</?[a-zA-Z]|[*_#~\[]", part) and "`" not in part else part
        tidy[name] = [code(old) if isinstance(old, str) else new for old, new in zip(given, clean)]
        for field in ("answer", "correct", "right"):
            if isinstance(raw.get(field), str) and _even(raw[field]) in given:
                tidy[field] = code(_even(raw[field]))
    return tidy


def _cleaned(value, found, key="", said=False):
    """Return a copy with tidy texts, and without NaN and Infinity, which Python reads from JSON although they are no numbers."""
    if isinstance(value, str):
        if key in _NOT_WORDS:
            return _even(value, False)
        return _tidy(_unquoted(_even(value), key, said))
    if isinstance(value, (int, float)) and not isinstance(value, bool) and not abs(value) <= LARGEST:
        found.append(value)
        return None
    if isinstance(value, dict):
        said = said or _kind_of(value) in _SAID
        if _ticks(value):       # "- [x] Milk"
            plain = lambda part: re.sub(r"(?m)^\s*[-*]\s+(?=\[)", "", part) if isinstance(part, str) else part
            value = {name: list(map(plain, part)) if isinstance(part, list) else plain(part) for name, part in value.items()}
        if {"options", "choices", "answers"} & value.keys():       # the answer of a quiz is one of its options, word for word
            tidy = {_even(str(name)): _cleaned(part, found, "" if name in ("answer", "correct", "right") else str(name), said) for name, part in value.items()}
            return _with_code(value, tidy)
        return {_even(str(name)): _cleaned(part, found, str(name), said) for name, part in value.items()}
    if isinstance(value, (list, tuple)):
        return [_cleaned(part, found, key, said) for part in value]
    return value


# Fields that steer the page. Their words need not stand on it.
_SILENT = frozenset(("type", "kind", "shape", "size", "width", "icon", "tone", "trend", "state", "status", "states", "tones", "highlight", "sum", "tax", "taxes", "total", "bar", "strong",
                     "featured", "page", "language", "direction", "look", "brief", "answer", "correct", "right", "alt", "menu", "key", "field", "pick", "done", "checked", "ticked", *_NOT_WORDS))
_LEFT_OVER = re.compile(r"</?[a-z][a-z0-9]*(?:\s[^<>]*)?/?>|!\[[^\]\n]*\]\([^()\n]*\)|^[ \t]*\|[^\n]*\|[ \t]*\n[ \t]*\|[\s:|-]+\|", re.IGNORECASE | re.MULTILINE)


_POINTS = ("points", "data", "items", "values", "value")       # where a chart has its numbers, and how a point calls them
_AMOUNT_FIELDS = (*_POINTS, "y", "amount", "before", "after", "of", "goal", "target", "total", "max")
_POINT_FIELDS = frozenset((*_AMOUNT_FIELDS, "label", "name", "title", "x", "when"))


def _name_the_lost(content, html, ctx):
    """Name every text of the author that does not stand on the page, so that nothing is dropped in silence."""
    seen = " ".join([re.sub(r"<[^>]+>", " ", html), *re.findall(r' alt="([^"]*)"', html)])
    words = lambda text: re.findall(r"[^\W\d_]+|\d+|[$€£¥₹]", plain_digits(text).casefold())
    page = words(unescape(seen))
    bare = lambda amount: re.sub(r"\D", "", re.sub(r"[.,٫]0+\Z", "", amount))
    amounts = {bare(amount) for amount in re.findall(r"\d(?:[\d.,٬٫'’\u00a0\u202f]*\d)?", plain_digits(unescape(seen)))}       # 1200 stands there as $1,200
    spaced, joined, whole = f" {' '.join(page)} ", "".join(page), plain_digits(unescape(seen))
    unused = {id(node.origin): {*node.unused(), *node.lost} for node in ctx.nodes}
    place, found = "page", {}

    def stands(own):
        return f" {' '.join(own)} " in spaced or len("".join(own)) > 5 and "".join(own) in joined

    def look(value, key):
        nonlocal place
        if isinstance(value, dict):
            named = key in _POINTS and not value.keys() & _POINT_FIELDS       # {"Rent": 420, "Food": 300}
            for name, part in value.items():
                if name not in unused.get(id(value), ()) and name not in _SILENT:
                    look(part, key if key in _POINTS and (named or name in _AMOUNT_FIELDS) else name)
        elif isinstance(value, (list, tuple)):
            for number, part in enumerate(value):
                if key == "sections":
                    place = f"sections[{number}]" + (f" ({part.get('type')})" if isinstance(part, dict) else "")
                look(part, "" if key == "sections" else key)
        elif isinstance(value, str):
            own = words(ctx.plain(_BOX.sub("", value)))       # a tick is drawn
            # "8 of 10" stands in a chart as 8 / 10, and between Persian or Arabic digits with a word of its own.
            drawn = False
            if "(chart)" in place and key in _POINTS:
                halves = re.findall(r"\d(?:[\d.,٬٫ ]*\d)?", plain_digits(value))
                drawn = bool(halves) and (stands(words(ctx.of(*halves) if len(halves) == 2 else " ".join(halves))) or all(bare(half) in amounts or bare(re.sub(r"(?<=[.,٫])(\d*?)0+\Z", r"\1", half)) in amounts for half in halves))        # 1,250 kg stands there as 1,25 kg
            if "(table)" in place and not stands(own) and is_money(value):       # $96 stands there as $96.00
                drawn = all(bare(half) in amounts or re.search(r"(?<!\d)" + r"\D?".join(re.sub(r"\D", "", half)) + r"(?:[.,٫]?0+)?(?!\d)", whole) for half in re.findall(r"\d(?:[\d.,٬٫'’ \u00a0\u202f]*\d)?", plain_digits(value)))
            if not stands(own) and "(compare)" in place and value.strip().casefold() in YES | NO:       # a tick or a cross
                own = []
            if own and re.search(r"\((?:steps|diagram|questions|quiz)\)", place):       # the page numbers them itself
                own = own if stands(own) else words(ctx.plain(without_number(value)))
            if own and not MISSING.fullmatch(value.strip()) and not stands(own) and not drawn and not (key == "unit" and is_percent(value)):
                found.setdefault(place, []).append(value)
            code = next((match[0] for match in _LEFT_OVER.finditer(re.sub(r"`[^`\n]+`", "", value)) if not MISSING.fullmatch(match[0])), "")
            if key and code:
                ctx.notes.append(f'{place}: "{" ".join(code.split())[:40]}" is code, and the reader sees it as it stands. Write plain words, **bold** and [links](address); '
                                 "a picture or a table is a section of its own, and code that readers must see goes in `backticks`")

    look(content, "page")
    for where, texts in found.items():
        shown = ", ".join(f'"{ctx.plain(text)[:60]}"' for text in texts[:3]) + (f" and {len(texts) - 3} more" if len(texts) > 3 else "")
        ctx.notes.append(f"{where}: {shown} {'is' if len(texts) == 1 else 'are'} not on the page, because this section has no place for it. Put it in a \"text\" or in an item of its own")


# A word that says the numbers stand for thousands or millions.
_SCALED = re.compile(r"(?<!\w)(?:k|rb|jt|thousands?|millions?|ribu|juta|bin|milyon|mil|mille|milliers|miles|tausend|tsd|mio|millionen|millones|milhares|milhões|тыс\w*|млн|هزار|میلیون|ألف|آلاف|مليون|हज़ार|हजार|लाख|千|万|萬|천|만)(?!\w)", re.IGNORECASE)


def _name_the_untaxed(content, ctx):
    """An invoice that writes its tax beside the table shows a total that is too small. The amounts prove it: total + tax = another amount."""
    total, taxed = ctx.summed
    if not total or taxed:
        return
    pairs = []
    for section in content.get("sections") or ():
        if isinstance(section, dict) and section.get("type") in ("facts", "numbers", "contact"):
            for item in next((section[key] for key in ("items", "facts", "numbers") if isinstance(section.get(key), list)), ()):
                pair = [item.get("label") or item.get("title") or item.get("name"), item.get("value")] if isinstance(item, dict) else item[:2] if isinstance(item, list) else []
                if len(pair) == 2 and all(isinstance(part, str) for part in pair):
                    pairs.append(pair)
    sign = decimal_sign([value for _, value in pairs], ctx.language)
    amounts = [(name, value, read_number(value, sign)) for name, value in pairs]
    for name, value, tax in amounts:
        if tax and TAX.search(name) and any(amount and abs(total + tax - amount) < 0.006 for _, _, amount in amounts):
            ctx.place = "sections"
            ctx.warn(f'the total of the table, {ctx.plain(ctx.total)}, is shown as the amount to pay, but "{name}" ({value}) stands beside the table. '
                     'Write the tax into the table instead, such as "tax": "VAT 20%" beside "sum", and delete the lines with the tax and the second total')
            return


def _name_the_shrunk(content, ctx):
    """A chart that says 420 beside a table that says 420,000 for the same names has lost its thousands."""
    sections = [section for section in content.get("sections") or () if isinstance(section, dict)] if isinstance(content.get("sections"), (list, tuple)) else []
    amounts = {}
    for index, section in enumerate(sections):
        for row in next((section[key] for key in ("rows", "points", "items", "data") if isinstance(section.get(key), list)), ()):
            cells = [row.get("label") or row.get("name") or row.get("title"), row.get("value", row.get("amount"))] if isinstance(row, dict) else row if isinstance(row, list) else ()
            if len(cells) > 1 and isinstance(cells[0], str):
                sign = decimal_sign(cells[1:], ctx.language)
                numbers = [read_number(cell, sign) for cell in cells[1:] if isinstance(cell, (int, float, str)) and not isinstance(cell, bool)]
                amounts.setdefault(cells[0].strip().casefold(), []).extend((index, cells[0], number) for number in numbers if number)
    for index, section in enumerate(sections):
        if section.get("type") != "chart" or _SCALED.search(" ".join(str(section.get(key) or "") for key in ("unit", "title", "text", "note"))):
            continue
        pairs = []
        for found in amounts.values():
            here = [(name, number) for place, name, number in found if place == index]
            other = [number for place, _, number in found if place != index]
            if len(here) == 1 and other:
                pairs.append((*here[0], next((number for number in other if number in (here[0][1] * 1000, here[0][1] * 1e6)), None)))
        if len(pairs) > 1 and all(full for _, _, full in pairs):
            name, small, full = pairs[0]
            ctx.place = f"sections[{index}] (chart)"
            ctx.warn(f'"{name}" is {ctx.given(small)} here and {ctx.given(full)} in another section. Write the full amounts, or say in "unit" that these are thousands')


def render_starter(content, base_dir="."):
    """Render content to one self-contained page. Raises ValueError that names every repair it needs."""
    if not isinstance(content, dict):
        raise ValueError("The content must be a JSON object with a title and sections.")
    broken = []
    content = _cleaned(content, broken)
    if not content.get("page") and str(content.get("kind")).strip().lower() in KINDS:
        content = {"page": content["kind"], **{key: value for key, value in content.items() if key not in ("page", "kind")}}
    kind = str(content.get("page") or "").strip().lower()
    if content.get("language"):
        content["language"] = language_code(content["language"])
    if kind not in KINDS:
        near = get_close_matches(kind, KINDS, 1)
        raise ValueError(f'"page" must be one of {", ".join(KINDS)}, not "{kind}".' + (f' Did you mean "{near[0]}"?' if near else ""))
    layout = KINDS[kind].layout
    direction = str(content.get("direction") or "").lower()
    locale = resolve_locale(content.get("language") or guess_language(_all_text(content)),
                            {"rtl": True, "ltr": False}.get(direction))
    native = uses_native_digits(_all_text(content), locale.language)
    ctx = Context(locale.language, locale.rtl, native, base_dir, str(content.get("title", "")))
    ctx.page_kind = kind
    if broken:
        ctx.warn(f"{len(broken)} value{'s are' if len(broken) > 1 else ' is'} NaN, Infinity or too large to be shown; left out")
    page = ctx.node(content, "page")
    for field in _TOP_FIELDS:
        page.seen.add(field)
    try:
        site, name, date = _site(content, ctx)
        hero = _hero(page, layout, ctx)
    except StarterProblem as error:
        raise ValueError(f"The content needs a repair: {error}") from error
    sections = _sections(page, layout, ctx)
    ctx.place = "page"
    if not sections and not page.get("contact"):
        ctx.warn('there are no "sections", so the page holds little more than its title')
    colors, voice, mode = _look(content, kind, ctx.notes)

    title = ctx.plain(content.get("title"))
    tab = title if not name or holds_words(title, name) else f"{title} · {ctx.plain(name)}"
    about = ctx.plain(content.get("description") or content.get("text") or title)[:200]
    named = [section for section in sections if section.menu]
    if layout == "wide" and len(named) > 5:
        ctx.warn(f'the menu at the top shows five sections, so {", ".join(section.menu for section in named[5:])} stays out of it', hint=True)
    menu = "".join(f'<a href="#{section.id}">{escape(section.menu)}</a>' for section in named[:5])
    # "Nasi Kerabu Kak Yah" above "Menu Nasi Kerabu Kak Yah" says it twice. A shop has a bar at the top, where its name belongs.
    sign = ctx.inside_link(name)
    sign = f"<span>{sign}</span>" if "<" in sign else sign       # one box, also with a telephone number in it
    logo = f'<a class="logo" href="#top">{sign}</a>' if name and (layout in ("wide", "board") or not holds_words(title, name)) else ""
    ctx.place = "site"
    if layout == "wide":
        body = hero + _wide(sections)
        nav = f'<nav aria-label="{escape(label("menu", locale.language), quote=True)}">{menu}</nav>' if menu else ""
        action = ctx.button(site.take("button", "action"))
        top = f'<header class="wrap top" id="top">{logo}{nav}{action}</header>' if logo or nav or action else '<div id="top"></div>'
    elif layout == "board":
        body = hero + _board(sections)
        letter = next((char for char in ctx.plain(name) if char.isalnum()), "")
        logo = f'<a class="logo" href="#top"><i aria-hidden="true">{escape(letter.upper())}</i>{sign}</a>' if name else ""
        top = (f'<div class="top" id="top"><div class="wrap">{logo}<span class="period">{ctx.text(date)}</span></div></div>'
               if logo or date else '<div id="top"></div>')
    elif layout == "profile":
        body, top = hero + _profile(sections), ""
    elif layout == "card":
        lines = sum(section.height for section in sections)
        spread = kind == "invitation" and voice != "classic" and hero.startswith('<header class="hero"><figure>') and lines > 9
        long = lines > 28 and len(sections) > 2
        body, top = hero + (f'<div class="rest{" long" if long else ""}">{_plain(sections)}</div>' if spread else _plain(sections)), ""
    else:
        body = hero + _plain(sections)
        top = (f'<div class="wrap top" id="top">{logo}' + (f'<span class="period">{ctx.text(date)}</span>' if date else "") + "</div>"
               if logo or date else '<div id="top"></div>')
    if kind in ("plan", "invoice"):
        top, body = "", f'<div class="head">{top}{_with_sum(hero, kind, ctx)}</div>' + body[len(hero):]
    elif kind == "quiz" and sections and sections[0].html.startswith('<div class="quiz'):       # the first question reaches into the colour
        body = body.replace('class="wrap hero', 'class="wrap hero low', 1).replace("<section ", '<section class="over" ', 1)
    elif kind == "trip":
        stub = _tag(sections[0], "", f'<div class="wrap">{sections[0].html}</div>') if sections and sections[0].kind == "facts" else ""
        body = f'<div class="wrap ticket">{hero}{stub}</div>' + body[len(hero) + len(stub):]
    foot = site.take("footer", "note")
    if not foot:
        shown = ctx.plain(re.sub(r"</?strong>", "", top + (body if layout == "card" else hero))).casefold()
        known = holds_words(shown, name)
        given = [name] if name and (kind == "business" or not known) and not (logo and MISSING.fullmatch(name.strip())) else []       # a gap is marked once, and a name at the top is enough
        foot = " · ".join(given + ([date] if date and layout in ("wide", "card", "profile") and not holds_words(shown, date) else [])) if layout in ("wide", "story", "card", "profile") else ""
    strips = ctx.words(page.get("strips")) if layout == "card" else ""       # to tear off below a notice, each with the number
    if page.get("strips") and layout != "card":
        ctx.warn('"strips" stand below a notice, an invitation or another card only')
    footer = f'<footer><div class="wrap"><span>{ctx.text(foot)}</span></div></footer>' if foot else ""
    body = _again(body, hero) if kind == "notice" else body
    frame = f'{top}<main id="main">{body}</main>{footer}'
    if layout == "card":
        torn = f'<div class="strips" aria-hidden="true">{f"<span>{ctx.text(strips)}</span>" * 9}</div>' if strips else ""
        frame = f'<div class="sheet" id="top">{frame}{torn}</div>'
    elif kind == "menu":
        frame = f'<div class="carte">{frame}</div>'
    frame = _said_once(frame)
    frame = _repair_links(frame, ctx, sections)
    for node in ctx.nodes:
        for key, shown in node.lost.items():
            ctx.notes.append(f'{node.place}: "{key}" is not shown, because "{shown}" already stands there; join the two in "{shown}", or delete "{key}"')
        for key in node.unused():
            near = get_close_matches(key, node.seen, 1, 0.75)
            name = next((ctx.plain(dict.get(node, field)) for field in ("title", "label", "name", "question") if isinstance(dict.get(node, field), str) and field != key), "") if " item " in node.place else ""
            ctx.notes.append(f'{node.place}{f", {chr(34)}{name[:40]}{chr(34)}" if name else ""}: "{key}" is not used here' + (f'; did you mean "{near[0]}"?' if near else "."))
    blanks, leftovers, alike = open_points(content)
    marked = [re.sub(r"\s+", " ", unescape(text)).strip() for text in re.findall(r'<span class="todo">(.*?)</span>', frame, re.DOTALL)]
    blanks = tuple(dict.fromkeys((*blanks, *marked)))
    _name_the_lost(content, f"{escape(tab)} {frame}", ctx)
    _name_the_shrunk(content, ctx)
    _name_the_untaxed(content, ctx)
    if ctx.image_bytes > 8_000_000:
        ctx.place = "page"
        ctx.warn(f"the photos make this page {ctx.image_bytes * 4 // 3_000_000} MB large, which is slow to send and to open on a phone. Make them smaller, about 1600 px wide", hint=True)
    if not leftovers and content.get("brief") and title == brief_title(str(content["brief"])):
        ctx.place = "page"
        ctx.warn('the "title" is still the request, word for word. Keep it if it says what the reader must know; if it only names a topic, write the main point', hint=True)
    extra = chart_style(frame) if any(section.kind == "chart" for section in sections) else ""
    if ctx.phone_width:       # with the margins of the page around it, and those of a panel
        extra += compare_css(ctx.phone_width + (5 if layout == "board" else 3))
    extra += "".join(rules for mark, rules in PARTS.items() if mark in frame)
    if 'class="wrap beside"' in frame:
        extra += _BESIDE_CSS
    if kind in SHEETS:
        extra += SHEETS[kind]
    if kind == "memorial":
        extra += _QUIET_CSS
    elif kind == "invitation" and voice == "classic":
        extra += _ARCH_CSS
    elif layout == "card" and spread:
        extra += _SPREAD_CSS + (_LONG_CSS if long else "")
    extra += FORMS.get("head" if kind in ("plan", "invoice") else kind, "")
    if layout == "card":
        photo, empty = "<img" in hero, 'class="art frame"' in hero       # an empty place for a photo is not printed
        extra += _paper_css(hero, [(body[len(hero):] + footer, 1)], drawn=(160 if "<figure>" in hero and not empty else 0) + (175 if strips else 0), photo=photo, kind=kind)
        extra += _STRIPS_CSS if strips else ""
    elif layout == "profile":
        aside = body.index("<aside>") if "<aside>" in body else len(body)
        main, sole = body[len(hero):aside], 'class="wrap halves sole"' in body
        if sole:       # the headings stand beside, and so does every second fact
            main = re.sub(r'(<dl class="facts">)(.*?)</dl>', lambda found: found[1] + "".join(re.findall(r"<div>.*?</div>", found[2], re.DOTALL)[::2]) + "</dl>", re.sub(r'<div class="sec-head">.*?</div>', "", main, flags=re.DOTALL), flags=re.DOTALL)
        extra += _paper_css(hero, [(main, 0.62 if "<aside>" in body else 0.74 if sole else 0.95), (body[aside:], 0.3)], kind=kind)
    css = starter_css(layout, colors, voice, mode, locale.language, extra)
    html = (
        f'<!DOCTYPE html>\n<html lang="{escape(locale.language, quote=True)}" dir="{"rtl" if locale.rtl else "ltr"}">\n<head>\n<meta charset="utf-8">\n'
        f'<meta name="viewport" content="width=device-width,initial-scale=1">\n<title>{escape(tab)}</title>\n'
        f'<meta name="description" content="{escape(about, quote=True)}">\n<meta property="og:title" content="{escape(tab, quote=True)}">\n'
        f'<meta property="og:description" content="{escape(about, quote=True)}">\n<meta property="og:type" content="website">\n'
        f'<meta name="theme-color" content="{colors.main}">\n{_icon_link(ctx.plain(name) or title, colors.main, "#FFFFFF")}\n'
        f'<style>\n{css}\n</style>\n</head>\n<body>\n<a class="skip" href="#main">{escape(label("skip", locale.language))}</a>\n{frame}\n</body>\n</html>'
    )
    return StarterPage(html, tuple(dict.fromkeys(ctx.notes)), blanks, leftovers, tuple(note for note in ctx.notes if note in ctx.hints), alike)


# Command line -----------------------------------------------------------------------------------------------

def _finger(text):
    return sha256(text.encode("utf-8")).hexdigest()[:16]


def _stamp(html, notes=""):
    """Mark a page as made here, and with the ``notes`` that the command wrote beside it."""
    return f'{html}\n<!-- made by render_page.py {_finger(html)}{f" from {_finger(notes)}" if notes else ""} -->\n'


def _untouched(path):
    """Say whether a page is exactly as this tool wrote it, so that replacing it loses nothing."""
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return False
    match = _MARK.search(text)
    return bool(match) and _finger(text[:match.start()]) == match[1]


def _own_notes(page, notes):
    """Say whether the notes beside a page are exactly as the command wrote them. Whoever changed them since wants to keep them."""
    try:
        match = _MARK.search(page.read_text(encoding="utf-8"))
        return bool(match and match[2]) and _finger(notes.read_text(encoding="utf-8")) == match[2]
    except (OSError, UnicodeDecodeError):
        return False


def _unedited(path):
    """Say whether a file of words is still the example as this tool wrote it."""
    try:
        text = path.read_text(encoding="utf-8")
        old = json.loads(text)
        return text == write_content(draft(old["brief"], old["page"], old["language"])[0]) + "\n"
    except (OSError, ValueError, KeyError, TypeError):
        return False


def _shows(page, data):
    """Say whether a page is made from the words of this file."""
    try:
        return page.read_text(encoding="utf-8") == _stamp(render_starter(json.loads(data.read_text(encoding="utf-8")), data.parent).html)
    except (OSError, ValueError):
        return False


def _decoded(data, name):
    """Read UTF-8, with or without its mark, and UTF-16, which some Windows programs write."""
    try:
        return data.decode("utf-16" if data[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8-sig")
    except UnicodeDecodeError:
        raise ValueError(f"{name} is not saved as UTF-8. Save it as UTF-8 and try again.") from None


def read_content(source):
    """Read content from a path, from standard input (``-``) or from JSON given in place. Returns (content, folder, path)."""
    text = source.strip()
    if text.startswith("{"):
        return _parse(text, "--content"), Path("."), None
    if text == "-":
        stream = getattr(sys.stdin, "buffer", None)     # the bytes, because Windows would read them in its own code page
        return _parse(_decoded(stream.read(), "The standard input") if stream else sys.stdin.read(), "The standard input"), Path("."), None
    path = Path(source).expanduser()
    if path.is_dir():
        raise ValueError(f"{path.as_posix()} is a folder. --content takes the path of a JSON file.")
    try:
        data = path.read_bytes()
    except FileNotFoundError:
        raise ValueError(f"There is no content file at {path.as_posix()}. --content takes the path of a JSON file.") from None
    return _parse(_decoded(data, path.as_posix()), path.as_posix()), path.parent, path


def _no_repeats(pairs):
    names = [name for name, _ in pairs]
    twice = next((name for name in names if names.count(name) > 1), None)
    if twice is not None:
        raise _Repeated(twice)
    return dict(pairs)


class _Repeated(Exception):
    pass


_TWICE = '{} has "{}" twice in one object, and only one can count. Join the two, or give one another name.'


def _loads(text, name):
    try:
        return json.loads(text, strict=False, object_pairs_hook=_no_repeats)     # a line break inside a text is fine
    except _Repeated as error:
        raise ValueError(_TWICE.format(name, error)) from None


def _inner(text):
    """The object in an answer that has words around it: from the first { to the last }."""
    start, end = text.find("{"), text.rfind("}")
    return text[start:end + 1] if 0 <= start < end else text


def _repaired(text, name):
    """Read JSON with the slips small models make: words or a fence around it, a comma after the last item, curly quotes, or Python in its place."""
    inner = _inner(text)
    without = re.sub(r",(\s*[}\]])", r"\1", inner)
    for fixed in (inner, without, without.translate({0x201C: '"', 0x201D: '"', 0x201E: '"'})):
        try:
            return _loads(fixed, name)
        except json.JSONDecodeError:
            pass
    try:
        texts = [token.type == STRING for token in generate_tokens(StringIO(inner).readline) if token.type not in (NL, NEWLINE)]
        value = None if any(map(all, zip(texts, texts[1:]))) else ast.literal_eval(inner)      # Python would join "a" "b" to one text
        for node in ast.walk(ast.parse(inner, mode="eval")) if value is not None else ():
            if isinstance(node, ast.Dict):
                names = [key.value for key in node.keys if isinstance(key, ast.Constant)]
                twice = next((key for key in names if names.count(key) > 1), None)
                if twice is not None:
                    raise _Repeated(twice)
    except _Repeated as error:
        raise ValueError(_TWICE.format(name, error)) from None
    except (ValueError, SyntaxError, TokenError, MemoryError, RecursionError):
        return None
    return value if isinstance(value, dict) else None


def _advice(text, error):
    """Say in plain words how to repair the place where reading stopped."""
    before, after = text[:error.pos].rstrip(), text[error.pos:].lstrip()
    if "{" not in text:
        return "It holds no { ... } at all."
    if not after or error.msg.startswith("Unterminated"):
        return "The end is missing: close every text with \", every [ with ] and every { with }."
    if after[0] in "“”„«":
        return 'Use straight quotation marks " and not curly ones.'
    if after[0] == "'":
        return "Use double quotation marks \" and not single ones."
    if after.startswith(("//", "/*", "#")):
        return "JSON has no comments; delete it."
    if after.startswith(("None", "True", "False")):
        return "Write null, true and false in small letters."
    if "escape" in error.msg:
        return "Write \\\\ for one backslash."
    if "delimiter" in error.msg and before.endswith('"') and re.match(r"[^\W\d_]", after):
        return 'Write \\" for a quotation mark inside a text, or add the comma that is missing between two texts.'
    if "delimiter" in error.msg:
        return "A comma or a colon is missing before this place."
    if error.msg.startswith("Extra data"):
        return "Delete everything after the last }."
    return "Every name and every text needs double quotation marks." if after[0] != "{" else ""


def _parse(text, name):
    if not text.strip():
        raise ValueError(f"{name} is empty. It must hold one JSON object with a title and sections.")
    try:
        value = _loads(text, name)
    except json.JSONDecodeError as error:
        value = _repaired(text, name)
        if value is None:
            before, after = text[max(0, error.pos - 50):error.pos], text[error.pos:error.pos + 30]
            place = f"{before.splitlines()[-1] if before.splitlines() else ''} >>> {after.splitlines()[0] if after.splitlines() else ''}".strip()
            raise ValueError(f"{name} is not valid JSON: {error.msg} in line {error.lineno}, at the >>> here: {place}\n{_advice(text, error)}".rstrip()) from None
    if isinstance(value, list) and len(value) == 1:
        value = value[0]
    if not isinstance(value, dict):
        raise ValueError(f"{name} must hold one JSON object.")
    return value


def write_content(value, indent=0, room=116):
    """Write JSON for reading and editing: whatever fits on one line stays on one line."""
    line = json.dumps(value, ensure_ascii=False)
    if not isinstance(value, (dict, list)) or not value or len(line) + indent <= room and indent > 0:
        return line
    pad = " " * (indent + 1)
    if isinstance(value, dict):
        parts = [f"{json.dumps(key, ensure_ascii=False)}: {write_content(part, indent + 1, room - len(key) - 4)}" for key, part in value.items()]
        return "{\n" + ",\n".join(pad + part for part in parts) + "\n" + " " * indent + "}"
    return "[\n" + ",\n".join(pad + write_content(part, indent + 1, room) for part in value) + "\n" + " " * indent + "]"


def kinds_text():
    width = max(map(len, KINDS))
    return "\n".join(f"  {name:{width}}  {kind.use}" for name, kind in KINDS.items())


def help_text(script="render_page.py"):
    """Everything an author needs to write content, short enough to read in one go."""
    return "\n".join((
        f"Starter pages: {_PYTHON} {_quoted(script)} \"what the page is about\" --layout KIND --language CODE",
        f"It writes NAME.html and NAME.content.json. Edit the JSON, then: {_PYTHON} {_quoted(script)} --content NAME.content.json",
        "", "Kinds of page (--layout KIND, or \"page\" in the JSON):", kinds_text(),
        "", "Section types, each with an example. Put them in \"sections\" in the order you want:",
        *(f"  {line}" for line in SECTIONS.values()),
        "  Any section also takes \"text\" (a line under its title), \"id\" (for links such as #prices) and \"menu\" (its name in the menu).",
        "", f"Colours (look.color): {', '.join(COLORS)}, or a hex colour such as #1F6B3B",
        "Type (look.type): " + "; ".join(f"{name}: {use}" for name, use in VOICES.items()),
        "Mode (look.mode): light, dark, auto",
        f"Drawings (picture): {'; '.join(f'{name}: {shown}' for name, shown in ART.items())}",
        "  Also: pattern, none, or the file name of a photo next to the JSON",
        f"Icons (icon): {', '.join(sorted(ICONS))}",
    ))


# What starts Python on this system, for the commands this tool prints.
_PYTHON = "python" if sys.platform == "win32" else "python3"


def _shown(path):
    """Write a path with forward slashes, which every shell reads, also on Windows."""
    return str(path).replace("\\", "/") if sys.platform == "win32" else str(path)


def _quoted(path):
    """Write a path so that it can be pasted into any shell."""
    text = _shown(path)
    if re.fullmatch(r"[\w./:~+-]+", text):
        return text
    # In double quotes a shell still replaces $name and !name.
    return f"'{text}'" if re.search(r"[$`!]", text) and "'" not in text else f'"{text}"'


def _page_path(path, kind):
    """The HTML file for an --output: an existing folder gets a file in it, and every other name ends in .html."""
    if path.is_dir():
        return path / f"{kind}.html"
    name = re.sub(r"(?:\.content)?\.json\Z|\.html?\Z", "", path.name, flags=re.IGNORECASE)
    return path if path.suffix.lower() == ".html" else path.with_name((name or kind) + ".html")


def _verdict(page):
    """One line that says whether the page is finished."""
    if any(note not in page.hints for note in page.notes):
        return 'Example text: none left. Not finished yet: repair the lines that begin with "Fix".'
    if page.blanks:
        return "Example text: none left. The page is ready except for the facts below. Ask the person for them, or take out the lines that hold them."
    return "Example text: none left. No fact is missing. The page is ready" + (", if what the last line names is true for it." if page.alike else ".")


def _left(page):
    lines = []
    if page.leftovers:
        shown = ", ".join(page.leftovers[:12]) + (f" and {len(page.leftovers) - 12} more" if len(page.leftovers) > 12 else "")
        lines.append(f"Still the example's words ({len(page.leftovers)}), replace or delete them: {shown}")
    if page.blanks:
        lines.append(f"Facts to ask for, still missing: {', '.join(page.blanks[:20])}" + (f" and {len(page.blanks) - 20} more" if len(page.blanks) > 20 else ""))
    lines += [f"Fix: {note}" for note in page.notes if note not in page.hints]
    lines += [f"Note: {note}" for note in page.hints]
    if page.alike and not page.leftovers:
        shown = "; ".join(page.alike[:14]) + (f"; and {len(page.alike) - 14} more" if len(page.alike) > 14 else "")
        lines.append(f"The example says these too, so check that they are true for this page: {shown}")
    return lines


def run(args, script="render_page.py"):
    """Make a starter page for the parsed command line. Returns the lines to print."""
    from design_system import _write_persisted_file

    refused = [flag for flag, value in (
        ("--design-theme", args.design_theme), ("--decoration-set", args.decoration_set), ("--motion-profile", args.motion_profile),
        ("--palette-id", args.palette_id), ("--brand-profile", args.brand_profile)) if value is not None]
    if refused:
        raise ValueError(f"{', '.join(refused)} works with the library templates. A starter page takes its look from \"look\" in the content file.")
    if args.brand_color and (len(args.brand_color) > 1 or "=" in args.brand_color[0]):
        raise ValueError("A starter page takes one --brand-color, such as --brand-color #1F6B3B.")
    match = source = None
    folder = Path(".")
    if args.language is not None:
        args.language = language_code(args.language)
    if args.content is not None:
        content, folder, source = read_content(args.content)
        if args.layout:
            content["page"] = args.layout
        if not content.get("page") and str(content.get("kind")).strip().lower() in KINDS:       # the guide speaks of kinds
            content["page"] = content.pop("kind")
        if not content.get("page"):
            content["page"] = match_brief(args.brief or _all_text(content)).kind
    else:
        content, match = draft(args.brief, args.layout, args.language)
    if args.language is not None:
        content["language"] = args.language
    if args.rtl is not None:
        content["direction"] = "rtl" if args.rtl else "ltr"
    if args.palette_mode or args.brand_color:
        look = content.get("look")
        look = dict(look) if isinstance(look, dict) else {"color": look} if isinstance(look, str) else {}
        look.update({key: value for key, value in (("mode", args.palette_mode), ("color", args.brand_color and args.brand_color[0])) if value})
        content["look"] = look
    page = render_starter(content, folder)

    if args.output is not None:
        output = _page_path(args.output, str(content["page"]).strip().lower())
    elif source is not None:
        stem = re.sub(r"(?:\.content)?\.json\Z", "", source.name, flags=re.IGNORECASE)
        output = source.with_name(stem + ".html")
    else:
        name, number = str(content["page"]).strip().lower(), 2
        output = Path(name + ".html")
        while output.exists() or output.with_suffix(".content.json").exists():
            output, number = Path(f"{name}-{number}.html"), number + 1
    if source is not None and output.resolve() == source.resolve():
        raise ValueError("The HTML output must be separate from the JSON input.")
    data = output.with_suffix(".content.json")
    # Every check comes before the first write, so that a refused page leaves no file behind.
    if args.content is None and data.exists() and not _unedited(data):
        raise ValueError(f"{_shown(data)} already holds the words of a page, and they were edited. To make the page from those words: "
                         f"{_PYTHON} {_quoted(script)} --content {_quoted(data)}. To start a new page, choose another --output.")
    # A page that does not show the example beside it holds words from elsewhere, so a new sentence does not replace it either.
    if output.exists() and not args.force and (not _untouched(output) or args.content is None and not _shows(output, data)):
        raise FileExistsError(17, "File exists", _shown(output))
    output.parent.mkdir(parents=True, exist_ok=True)
    if args.content is None:
        _write_persisted_file(data, write_content(content) + "\n", True)
    _write_persisted_file(output, _stamp(page.html), True)

    lines = [f"Page: {_shown(output)}"]
    if match is not None:
        language = primary(content["language"])
        tongue = LANGUAGE_NAMES.get(language, content["language"])
        shown = example(_example_name(match), content["language"])["title"]
        lines += [
            f"Words: {_shown(data)}",
            f"Kind: {match.kind} ({KINDS[match.kind].use})." + (
                "" if args.layout else (" It was chosen by single words of the brief, which can mislead." if match.sure else " This is a guess, because the brief does not say it clearly.")
                + " If one of these fits better, run the command again with --layout and its name:\n" + kinds_text()),
            f"Language: {tongue}." + ("" if args.language else ("" if sure_language(args.brief) else " This is a guess, because the brief is too short to tell.")
                                      + " If that is wrong, run the command again with --language and a code such as en, fa, ms or es."),
            *(["The subject is a serious one, so the page starts in calm colours" + ("." if match.kind == "memorial" else " and without a picture.")] if match.grave else []),
            "",
            "The page now holds an example. To finish it:",
            f"1. Edit {data.name}: " + (f'fill in "title" ({shown})' if "[" in shown else f'put the main point in "title" as a full headline, such as "{shown}"')
            + ", and replace every example text and number"
            + (f", all in {tongue}" if language != "en" else "") + ". Delete sections you have nothing for. Leave [brackets] around facts nobody gave you.",
            f"2. Run: {_PYTHON} {_quoted(script)} --content {_quoted(data)}",
            '3. Repeat until it says "The page is ready", or "ready except for the facts below". A fact that the person did not tell you may stay in [brackets]: say which ones are missing.',
            *([f"Icons: {', '.join(sorted(ICONS))}"] if '"icon"' in json.dumps(content) else []),
            f"All section types, colours and drawings: {_PYTHON} {_quoted(script)} --starters",
        ]
    else:
        lines += _left(page)
        if not page.leftovers:
            lines.insert(1, _verdict(page))
    return lines
