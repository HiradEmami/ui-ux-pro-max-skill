"""A small CSS selector engine: a parser, a matcher and a tiny HTML tree.

The theme checks need to know whether two decoration targets can select the
same element. A browser answers that for one page; this module answers it for
rendered markup without a browser, so a test can measure the whole template
library. Standard library only, no network.

What it understands:

- type, ``*``, ``.class``, ``#id`` and attribute selectors (``[a]``, ``=``,
  ``~=``, ``|=``, ``^=``, ``$=``, ``*=``, with an ``i`` or ``s`` flag);
- the combinators descendant, ``>``, ``+`` and ``~``;
- ``:is()``, ``:where()``, ``:not()`` (selector lists, with complex
  selectors inside), ``:has()``, ``:root``, ``:dir()``, ``:lang()``, the
  structural pseudo-classes (``:first-child``, ``:nth-child(2n+1 of S)``,
  ``:nth-of-type()``, ``:only-child``, ``:empty`` and the rest) and the
  form-state ones (``:checked``, ``:disabled``, ``:required``, ``:link``);
- state pseudo-classes such as ``:hover`` and ``:focus-visible`` match every
  element, because a theme asks "can this element be hovered", not "is it
  hovered now". An unknown pseudo-class matches too. For the same reason
  ``:not(:hover)`` matches every element: it can also be out of that state;
- pseudo-elements (``::before``, ``::marker``, ``:before``) are parsed and
  recorded on the compound, but the subject of a selector is the element they
  hang on, so they never change what matches.

Two kinds of use:

- Matching: ``parse_html(markup).select(selector)`` returns the elements.
- Static analysis, with no markup: ``subject_tags`` gives the tag names a
  selector's subject can have, and ``provably_disjoint`` says when two
  compounds can never match one element (``[x="a"]`` against ``[x="b"]``,
  ``X`` against ``:not(X)``). ``template_themes`` builds its conflict model
  on these two.

This module is layer L3 and imports only the standard library.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from functools import lru_cache


VOID_ELEMENTS = frozenset(
    "area base br col embed hr img input link meta param source track wbr".split()
)
# The pseudo-classes ``_match_pseudo`` decides from the markup. Any other one is a state the element may be in.
_DECIDED_PSEUDOS = frozenset(
    "root first-child last-child only-child first-of-type last-of-type only-of-type empty link any-link "
    "required optional".split()
)
# States of a form control, with the tags that can be in them. The markup shows only the first moment: the
# templates render a submit button as disabled and their script enables it, and a visitor ticks a checkbox.
_CONTROLS = frozenset({"button", "input", "select", "textarea", "option", "optgroup", "fieldset"})
_CONTROL_STATES = {
    "checked": frozenset({"input", "option"}), "disabled": _CONTROLS, "enabled": _CONTROLS,
    "read-only": frozenset({"input", "textarea"}), "read-write": frozenset({"input", "textarea"}),
}
# Of the states, these need an element that can take the focus, which the markup does show.
_FOCUS_STATES = frozenset({"focus", "focus-visible", "focus-within"})
# Elements without a tabindex in the markup that a template script gives one (template_preset_tabs).
_FOCUSED_BY_SCRIPT = frozenset({"preset-tabs-panel"})
_LEGACY_PSEUDO_ELEMENTS = frozenset({"before", "after", "first-line", "first-letter"})
_SELECTOR_LIST_PSEUDOS = frozenset({"is", "where", "matches", "any", "-webkit-any", "-moz-any"})
_NTH_CHILD = frozenset({"nth-child", "nth-last-child"})
_NTH_TYPE = frozenset({"nth-of-type", "nth-last-of-type"})
_CASE_INSENSITIVE_ATTRIBUTES = frozenset({"type", "dir", "rel", "method", "target", "align"})

_CLOSING = {"(": ")", "[": "]", "{": "}"}

_ESCAPED = r"\\(?:[0-9a-fA-F]{1,6}[ \t\n]?|.)"
_IDENT = re.compile(rf"(?:--|-?(?:[^\W\d]|{_ESCAPED}))(?:[\w-]|{_ESCAPED})*", re.S)
_ESCAPE = re.compile(r"\\([0-9a-fA-F]{1,6}[ \t\n]?|.)", re.S)
_NTH = re.compile(r"([+-]?\d*)n([+-]\d+)?")
_NTH_OF = re.compile(r"\s+of\s+", re.I)


class SelectorError(ValueError):
    """A selector this module cannot parse."""


# ---------------------------------------------------------------------------
# Parsed selectors


@dataclass(frozen=True)
class Compound:
    """One compound selector: an optional tag, simple selectors and a pseudo-element.

    ``simples`` holds tuples whose first item names the kind: ``("class", name)``,
    ``("id", name)``, ``("attr", name, operator, value, case_insensitive)``,
    ``("is", list)``, ``("not", list)``, ``("has", list)``,
    ``("nth", kind, a, b, of_list)``, ``("dir", value)``, ``("lang", value)`` and
    ``("pseudo", name)``. ``list`` is a tuple of ``Complex``.
    """

    tag: str | None
    simples: tuple
    pseudo_element: str | None = None


@dataclass(frozen=True)
class Complex:
    """Compounds joined by combinators: ``parts`` is ``((combinator, compound), ...)``.

    The combinator of a part joins it to the part before; the first one is
    empty (or the leading combinator of a relative selector inside ``:has()``).
    """

    parts: tuple

    @property
    def subject(self):
        return self.parts[-1][1]


def _unescape(text):
    def replace(match):
        body = match.group(1)
        digits = body.strip()
        if digits and all(char in "0123456789abcdefABCDEF" for char in digits) and (len(body) > 1 or body in "0123456789abcdefABCDEF"):
            try:
                return chr(int(digits, 16))
            except (ValueError, OverflowError):
                return "�"
        return body

    return _ESCAPE.sub(replace, text)


class _Parser:
    def __init__(self, text):
        self.text = text
        self.pos = 0

    def error(self, message):
        raise SelectorError(f"{message} at position {self.pos} of {self.text!r}")

    def peek(self):
        return self.text[self.pos] if self.pos < len(self.text) else ""

    def skip_space(self):
        while self.pos < len(self.text) and self.text[self.pos] in " \t\r\n\f":
            self.pos += 1

    def ident(self):
        match = _IDENT.match(self.text, self.pos)
        if not match:
            self.error("Expected a name")
        self.pos = match.end()
        return _unescape(match.group(0))

    def expect(self, char):
        if self.peek() != char:
            self.error(f"Expected {char!r}")
        self.pos += 1

    def parse_list(self, relative=False):
        items = []
        while True:
            items.append(self.parse_complex(relative))
            self.skip_space()
            if self.peek() != ",":
                break
            self.pos += 1
        return tuple(items)

    def parse_complex(self, relative):
        self.skip_space()
        parts = []
        combinator = ""
        if relative and self.peek() and self.peek() in ">+~":
            combinator = self.peek()
            self.pos += 1
            self.skip_space()
        while True:
            parts.append((combinator, self.parse_compound()))
            before = self.pos
            self.skip_space()
            char = self.peek()
            if char == "" or char in ",)":
                break
            if char in ">+~":
                combinator = char
                self.pos += 1
                self.skip_space()
            elif self.pos > before:
                combinator = " "
            else:
                self.error("Unexpected character")
        return Complex(tuple(parts))

    def parse_compound(self):
        start = self.pos
        tag = None
        simples = []
        pseudo_element = None
        char = self.peek()
        if char == "*":
            self.pos += 1
        elif char and _IDENT.match(self.text, self.pos):
            tag = self.ident().lower()
        if self.peek() == "|":
            self.error("Namespaces are not supported")
        while True:
            char = self.peek()
            if char == ".":
                self.pos += 1
                simples.append(("class", self.ident()))
            elif char == "#":
                self.pos += 1
                simples.append(("id", self.ident()))
            elif char == "[":
                simples.append(self.parse_attribute())
            elif char == ":":
                element, simple = self.parse_pseudo()
                if element is not None:
                    pseudo_element = element
                if simple is not None:
                    simples.append(simple)
            else:
                break
        if self.pos == start:
            self.error("Expected a selector")
        return Compound(tag, tuple(simples), pseudo_element)

    def parse_attribute(self):
        self.expect("[")
        self.skip_space()
        name = self.ident().lower()
        self.skip_space()
        operator, value, flag = "", "", ""
        char = self.peek()
        if char == "]":
            self.pos += 1
            return ("attr", name, "", "", False)
        if char == "=":
            operator = "="
            self.pos += 1
        elif char and char in "~|^$*" and self.text[self.pos + 1:self.pos + 2] == "=":
            operator = char + "="
            self.pos += 2
        else:
            self.error("Bad attribute selector")
        self.skip_space()
        quote = self.peek()
        if quote in ("'", '"'):
            self.pos += 1
            start = self.pos
            while self.pos < len(self.text) and self.text[self.pos] not in (quote, "\n", "\r", "\f"):
                self.pos += 2 if self.text[self.pos] == "\\" else 1
            if self.peek() != quote:
                self.error("Unclosed string")
            value = _unescape(self.text[start:self.pos])
            self.pos += 1
        else:
            # Without quotes CSS takes a name only. Anything else, such as card", spoils the rules after it.
            value = self.ident()
        self.skip_space()
        if self.peek() and self.peek() in "iIsS":
            flag = self.peek().lower()
            self.pos += 1
            self.skip_space()
        self.expect("]")
        insensitive = flag == "i" or (flag != "s" and name in _CASE_INSENSITIVE_ATTRIBUTES)
        return ("attr", name, operator, value.lower() if insensitive else value, insensitive)

    def raw_arguments(self):
        """Consume ``( ... )`` at the cursor and return the text inside, keeping nested brackets whole."""
        self.expect("(")
        start, open_brackets, quote = self.pos, [")"], ""
        while self.pos < len(self.text):
            char = self.text[self.pos]
            if char == "\\":
                self.pos += 1
            elif quote:
                if char in "\n\r\f":
                    self.error("Unclosed string")
                if char == quote:
                    quote = ""
            elif self.text.startswith("/*", self.pos):
                self.error("A comment is not allowed here")
            elif char in "\"'":
                quote = char
            elif char in _CLOSING:
                open_brackets.append(_CLOSING[char])
            elif char in ")]}":
                if char != open_brackets.pop():
                    self.error("Brackets do not match")
                if not open_brackets:
                    inner = self.text[start:self.pos]
                    self.pos += 1
                    return inner
            self.pos += 1
        self.error("Unclosed parenthesis")

    def nested_list(self, relative=False):
        self.expect("(")
        items = self.parse_list(relative)
        self.skip_space()
        self.expect(")")
        return items

    def parse_pseudo(self):
        self.expect(":")
        double = self.peek() == ":"
        if double:
            self.pos += 1
        name = self.ident().lower()
        if double or (name in _LEGACY_PSEUDO_ELEMENTS and self.peek() != "("):
            if self.peek() == "(":
                self.raw_arguments()
            return f"::{name}", None
        if name in _SELECTOR_LIST_PSEUDOS and self.peek() == "(":
            return None, ("is", self.nested_list())
        if name == "not" and self.peek() == "(":
            return None, ("not", self.nested_list())
        if name == "has" and self.peek() == "(":
            return None, ("has", self.nested_list(relative=True))
        if name in _NTH_CHILD and self.peek() == "(":
            raw = self.raw_arguments()
            first, *rest = _NTH_OF.split(raw, maxsplit=1)
            a, b = _parse_nth(first, self)
            of_list = parse(rest[0].strip()) if rest else None
            return None, ("nth", name, a, b, of_list)
        if name in _NTH_TYPE and self.peek() == "(":
            a, b = _parse_nth(self.raw_arguments(), self)
            return None, ("nth", name, a, b, None)
        if name in ("dir", "lang") and self.peek() == "(":
            return None, (name, self.raw_arguments().strip().strip("\"'").lower())
        if self.peek() == "(":
            self.raw_arguments()
        return None, ("pseudo", name)


def _parse_nth(text, parser):
    compact = text.strip().lower().replace(" ", "")
    if compact == "odd":
        return 2, 1
    if compact == "even":
        return 2, 0
    match = _NTH.fullmatch(compact)
    if match:
        first = match.group(1)
        a = 1 if first in ("", "+") else -1 if first == "-" else int(first)
        return a, int(match.group(2) or 0)
    if re.fullmatch(r"[+-]?\d+", compact):
        return 0, int(compact)
    parser.error(f"Bad an+b expression {text!r}")


@lru_cache(maxsize=4096)
def parse(text):
    """Parse a selector list into a tuple of ``Complex``. Raises ``SelectorError``."""
    if not isinstance(text, str) or not text.strip():
        raise SelectorError("A selector must be a non-empty string.")
    parser = _Parser(text)
    items = parser.parse_list()
    parser.skip_space()
    if parser.pos != len(text):
        parser.error("Unexpected character")
    return items


# ---------------------------------------------------------------------------
# The tree


class Node:
    """One element of a parsed page. The document node has the tag ``#document`` and no parent."""

    __slots__ = (
        "tag", "attrs", "parent", "children", "position", "classes", "uid", "memo", "has_text", "text", "_direction",
    )

    def __init__(self, tag, attrs, parent):
        self.tag = tag
        self.attrs = attrs
        self.parent = parent
        self.children = []
        self.position = 0
        self.classes = frozenset(attrs.get("class", "").split())
        self.uid = 0
        self.memo = None
        self.has_text = False
        self.text = ""    # the text inside the element (its first characters), for messages
        self._direction = None

    def __repr__(self):
        return f"<{self.tag}{' ' + self.attrs['class'] if 'class' in self.attrs else ''}>"

    @property
    def is_element(self):
        return self.parent is not None

    def ancestors(self):
        node = self.parent
        while node is not None and node.parent is not None:
            yield node
            node = node.parent

    def descendants(self):
        for child in self.children:
            yield child
            yield from child.descendants()

    @property
    def direction(self):
        if self._direction is None:
            node = self
            while node is not None and node.parent is not None:
                value = node.attrs.get("dir", "").strip().lower()
                if value in ("ltr", "rtl"):
                    self._direction = value
                    break
                node = node.parent
            else:
                self._direction = "ltr"
        return self._direction


_IMPLICIT_END = {
    "li": ("li",),
    "dt": ("dt", "dd"),
    "dd": ("dt", "dd"),
    "tr": ("tr", "td", "th"),
    "td": ("td", "th"),
    "th": ("td", "th"),
    "option": ("option",),
    "thead": ("tbody", "tfoot"),
    "tbody": ("thead", "tbody", "tfoot"),
}
_IMPLICIT_SCOPE = {
    "li": ("ul", "ol", "menu"),
    "dt": ("dl",),
    "dd": ("dl",),
    "tr": ("table", "thead", "tbody", "tfoot"),
    "td": ("tr", "table"),
    "th": ("tr", "table"),
    "option": ("select", "datalist", "optgroup"),
    "thead": ("table",),
    "tbody": ("table",),
}


_BUILDER = None


def _builder_class():
    """The ``HTMLParser`` subclass that builds the tree, created on first use so that importing this module stays light."""
    global _BUILDER
    if _BUILDER is None:
        from html.parser import HTMLParser

        class _Builder(HTMLParser):
            def __init__(self):
                super().__init__(convert_charrefs=True)
                self.document = Node("#document", {}, None)
                self.stack = [self.document]
                self.elements = []

            def _open(self, tag, attrs):
                closes = _IMPLICIT_END.get(tag)
                if closes:
                    scope = _IMPLICIT_SCOPE[tag]
                    for index in range(len(self.stack) - 1, 0, -1):
                        name = self.stack[index].tag
                        if name in scope:
                            break
                        if name in closes:
                            del self.stack[index:]
                            break
                parent = self.stack[-1]
                node = Node(tag, {name: (value if value is not None else "") for name, value in attrs}, parent)
                node.position = len(parent.children)
                node.uid = len(self.elements)
                parent.children.append(node)
                self.elements.append(node)
                return node

            def handle_starttag(self, tag, attrs):
                node = self._open(tag, attrs)
                if tag not in VOID_ELEMENTS:
                    self.stack.append(node)

            def handle_startendtag(self, tag, attrs):
                self._open(tag, attrs)

            def handle_endtag(self, tag):
                if tag in VOID_ELEMENTS:
                    return
                for index in range(len(self.stack) - 1, 0, -1):
                    if self.stack[index].tag == tag:
                        del self.stack[index:]
                        return

            def handle_data(self, data):
                if data.strip():
                    self.stack[-1].has_text = True
                    piece = " ".join(data.split()) + " "
                    for node in self.stack[1:]:
                        if len(node.text) < 120:
                            node.text += piece

        _BUILDER = _Builder
    return _BUILDER


class Document:
    """A parsed page: its elements in document order, indexed by tag (and, on first use, by class and attribute)."""

    def __init__(self, root, elements):
        self.root = root
        self.elements = elements
        self.by_tag = {}
        for node in elements:
            self.by_tag.setdefault(node.tag, []).append(node)
        self._by_class = None
        self._by_attribute = None
        self._alive = []

    def _indexes(self):
        if self._by_class is None:
            self._by_class, self._by_attribute = {}, {}
            for node in self.elements:
                for name in node.classes:
                    self._by_class.setdefault(name, []).append(node)
                for name in node.attrs:
                    self._by_attribute.setdefault(name, []).append(node)
        return self._by_class, self._by_attribute

    def _candidates(self, compound):
        """The elements that can match a subject compound: narrowed by tag, class or attribute name."""
        tags = compound_tags(compound)
        if tags is not None:
            return [node for tag in tags for node in self.by_tag.get(tag, ())]
        by_class, by_attribute = self._indexes()
        for simple in compound.simples:
            if simple[0] == "class":
                return by_class.get(simple[1], ())
        for simple in compound.simples:
            if simple[0] == "attr":
                return by_attribute.get(simple[1], ())
        return self.elements

    def select(self, selector):
        """Return the elements that match a selector list, in document order."""
        parsed = parse(selector) if isinstance(selector, str) else selector
        self._alive.append(parsed)
        found = {}
        for item in parsed:
            for node in self._candidates(item.subject):
                if node.uid not in found and _match_complex(node, item):
                    found[node.uid] = node
        return [found[uid] for uid in sorted(found)]

    def matches(self, node, selector):
        parsed = parse(selector) if isinstance(selector, str) else selector
        self._alive.append(parsed)
        return matches(node, parsed)


def parse_html(markup):
    """Build a ``Document`` from HTML text. Void elements and common implied end tags are handled."""
    builder = _builder_class()()
    builder.feed(markup)
    builder.close()
    return Document(builder.document, builder.elements)


# ---------------------------------------------------------------------------
# Matching
#
# Markup does not say whether an element is hovered or focused, so matching has two strengths. By default an
# element matches when it can match in some state. With ``sure`` it must match in every state. ``:not(X)``
# turns one into the other: an element can match ``:not(X)`` unless it is sure to match X.


def matches(node, selector):
    """True when an element matches any selector of the list (a string or a parsed list)."""
    parsed = parse(selector) if isinstance(selector, str) else selector
    return any(_match_complex(node, item) for item in parsed)


def _match_complex(node, item, sure=False):
    return _match_from(node, item.parts, len(item.parts) - 1, sure)


def _match_from(node, parts, index, sure):
    combinator, compound = parts[index]
    if not _match_compound(node, compound, sure):
        return False
    if index == 0:
        return True
    if combinator == ">":
        parent = node.parent
        return parent.parent is not None and _match_from(parent, parts, index - 1, sure)
    if combinator == " ":
        parent = node.parent
        while parent.parent is not None:
            if _match_from(parent, parts, index - 1, sure):
                return True
            parent = parent.parent
        return False
    siblings = node.parent.children
    if combinator == "+":
        return node.position > 0 and _match_from(siblings[node.position - 1], parts, index - 1, sure)
    if combinator == "~":
        return any(
            _match_from(siblings[earlier], parts, index - 1, sure) for earlier in range(node.position - 1, -1, -1)
        )
    raise SelectorError(f"Unknown combinator {combinator!r}")


def _match_compound(node, compound, sure=False):
    memo = node.memo
    if memo is None:
        memo = node.memo = {}
    key = ~id(compound) if sure else id(compound)
    result = memo.get(key)
    if result is None:
        result = memo[key] = _compute_compound(node, compound, sure)
    return result


def _compute_compound(node, compound, sure):
    if compound.tag is not None and node.tag != compound.tag:
        return False
    return all(_match_simple(node, simple, sure) for simple in compound.simples)


def _match_simple(node, simple, sure):
    kind = simple[0]
    if kind == "class":
        return simple[1] in node.classes
    if kind == "id":
        return node.attrs.get("id") == simple[1]
    if kind == "attr":
        return _match_attribute(node, simple)
    if kind == "is":
        return any(_match_complex(node, item, sure) for item in simple[1])
    if kind == "not":
        return not any(_match_complex(node, item, not sure) for item in simple[1])
    if kind == "has":
        return any(_match_relative(node, item, sure) for item in simple[1])
    if kind == "nth":
        if simple[4] is not None and any(_depends_on_state(item) for item in simple[4]):
            # Which siblings count changes with their states, so any place is possible and none is sure.
            return not sure and matches(node, simple[4])
        return _match_nth(node, simple)
    if kind == "dir":
        return node.direction == simple[1]
    if kind == "lang":
        return _match_lang(node, simple[1])
    if simple[1] in _DECIDED_PSEUDOS:
        return _match_pseudo(node, simple[1])
    if simple[1] in _CONTROL_STATES:
        if node.tag in _CONTROL_STATES[simple[1]]:
            return not sure
        editable = node.attrs.get("contenteditable", "false").lower() != "false"
        return simple[1] == ("read-write" if editable else "read-only")
    # A state, or a pseudo-class this module does not know: never sure, and possible unless the markup rules it out.
    return not sure and (simple[1] not in _FOCUS_STATES or _can_take(node, simple[1]))


def _can_take(node, state):
    """True when an element can be in a focus state: it, or for ``:focus-within`` something in it, takes the focus."""
    return _focusable(node) or state == "focus-within" and any(_focusable(inner) for inner in node.descendants())


def _focusable(node):
    attrs = node.attrs
    if "tabindex" in attrs or not _FOCUSED_BY_SCRIPT.isdisjoint(node.classes):
        return True
    if attrs.get("contenteditable", "false").lower() != "false":
        return True
    if node.tag in ("a", "area"):
        return "href" in attrs
    if node.tag == "input":
        return attrs.get("type", "").lower() != "hidden"    # a disabled control counts: a script may enable it
    if node.tag in ("audio", "video"):
        return "controls" in attrs
    return node.tag in ("button", "select", "textarea", "summary", "iframe", "dialog")


def _depends_on_state(item):
    """True when a complex selector holds a pseudo-class that the markup does not decide, at any depth."""
    for _, compound in item.parts:
        for simple in compound.simples:
            if simple[0] == "pseudo" and simple[1] not in _DECIDED_PSEUDOS:
                return True
            nested = simple[1] if simple[0] in ("is", "not", "has") else simple[4] if simple[0] == "nth" else None
            if nested and any(_depends_on_state(inner) for inner in nested):
                return True
    return False


def _match_attribute(node, simple):
    _, name, operator, expected, insensitive = simple
    value = node.attrs.get(name)
    if value is None:
        return False
    if not operator:
        return True
    if insensitive:
        value = value.lower()
    if operator == "=":
        return value == expected
    if operator == "~=":
        return bool(expected) and " " not in expected and expected in value.split()
    if operator == "|=":
        return value == expected or value.startswith(expected + "-")
    if not expected:
        return False
    if operator == "^=":
        return value.startswith(expected)
    if operator == "$=":
        return value.endswith(expected)
    return expected in value


def _match_lang(node, wanted):
    current = node
    while current is not None and current.parent is not None:
        value = current.attrs.get("lang", current.attrs.get("xml:lang"))
        if value is not None:
            value = value.lower()
            return value == wanted or value.startswith(wanted + "-")
        current = current.parent
    return False


def _place_among(node, key, keep):
    """The 1-based place of an element among the siblings ``keep`` accepts, and how many there are.

    The place is None when the element is not one of them. The parent's memo holds the places under ``key``,
    so a long list of siblings is filtered once and not once per element.
    """
    parent = node.parent
    if parent.memo is None:
        parent.memo = {}
    places = parent.memo.get(key)
    if places is None:
        kept = [sibling.position for sibling in parent.children if keep(sibling)]
        places = parent.memo[key] = {position: index for index, position in enumerate(kept, start=1)}
    return places.get(node.position), len(places)


def _place_of_type(node):
    return _place_among(node, ("type", node.tag), lambda sibling: sibling.tag == node.tag)


def _match_nth(node, simple):
    _, kind, a, b, of_list = simple
    if kind in _NTH_TYPE:
        index, count = _place_of_type(node)
    elif of_list is not None:
        index, count = _place_among(node, ("of", id(of_list)), lambda sibling: matches(sibling, of_list))
        if index is None:
            return False
    else:
        index, count = node.position + 1, len(node.parent.children)
    if kind.startswith("nth-last"):
        index = count - index + 1
    if a == 0:
        return index == b
    steps, remainder = divmod(index - b, a)
    return remainder == 0 and steps >= 0


def _match_relative(node, item, sure):
    combinator = item.parts[0][0] or " "
    for candidate in _related(node, combinator):
        if _match_compound(candidate, item.parts[0][1], sure) and _match_forward(candidate, item.parts, 0, sure):
            return True
    return False


def _related(node, combinator):
    if combinator == ">":
        return node.children
    if combinator == " ":
        return list(node.descendants())
    siblings = node.parent.children
    if combinator == "+":
        return siblings[node.position + 1:node.position + 2]
    return siblings[node.position + 1:]


def _match_forward(node, parts, index, sure):
    if index == len(parts) - 1:
        return True
    combinator, compound = parts[index + 1]
    return any(
        _match_compound(candidate, compound, sure) and _match_forward(candidate, parts, index + 1, sure)
        for candidate in _related(node, combinator)
    )


def _match_pseudo(node, name):
    """Decide one of ``_DECIDED_PSEUDOS`` from the markup."""
    siblings = node.parent.children
    if name == "root":
        return node.parent.parent is None
    if name == "first-child":
        return node.position == 0
    if name == "last-child":
        return node.position == len(siblings) - 1
    if name == "only-child":
        return len(siblings) == 1
    if name in ("first-of-type", "last-of-type", "only-of-type"):
        index, count = _place_of_type(node)
        if name == "first-of-type":
            return index == 1
        if name == "last-of-type":
            return index == count
        return count == 1
    if name == "empty":
        return not node.children and not node.has_text
    if name in ("link", "any-link"):
        return node.tag in ("a", "area") and "href" in node.attrs
    if name == "required":
        return "required" in node.attrs
    return node.tag in ("input", "select", "textarea") and "required" not in node.attrs    # optional


# ---------------------------------------------------------------------------
# Static analysis, with no markup


def split_list(text):
    """The parsed complex selectors of a selector list, or ``None`` when the text does not parse."""
    try:
        return parse(text)
    except SelectorError:
        return None


def compound_tags(compound):
    """The tag names an element matching a compound can have; ``None`` means any tag."""
    tags = None if compound.tag is None else frozenset({compound.tag})
    for simple in compound.simples:
        found = None
        if simple[0] == "is":
            found = list_tags(simple[1])
        elif simple[0] == "pseudo":
            if simple[1] == "root":
                found = frozenset({"html"})
            elif simple[1] in ("link", "any-link"):
                found = frozenset({"a", "area"})
        if found is not None:
            tags = found if tags is None else tags & found
    return tags


def list_tags(items):
    """The tag names the subjects of a parsed selector list can have; ``None`` means any tag."""
    union = set()
    for item in items:
        tags = compound_tags(item.subject)
        if tags is None:
            return None
        union |= tags
    return frozenset(union)


def subject_tags(selector):
    """The tag names the subject of a selector (text or parsed) can have; ``None`` means any tag or unparsed."""
    parsed = parse(selector) if isinstance(selector, str) else selector
    return list_tags(parsed)


def _positive(compound):
    return {simple for simple in compound.simples if simple[0] != "not"}


def _excluded_by(first, second):
    """True when ``first`` has a ``:not(X)`` that ``second`` always satisfies as X."""
    positive = _positive(second)
    for simple in first.simples:
        if simple[0] != "not":
            continue
        for item in simple[1]:
            if len(item.parts) != 1:
                continue
            inner = item.parts[0][1]
            if any(part[0] == "not" for part in inner.simples):
                continue
            if inner.tag is not None and inner.tag != second.tag:
                continue
            if set(inner.simples) <= positive and (inner.tag is not None or inner.simples):
                return True
    return False


def _exact_values(compound):
    """The values a compound pins exactly: ``[x="v"]``, ``#id`` and ``:dir()``, as {key: (value, case-insensitive)}."""
    values = {}
    for simple in compound.simples:
        if simple[0] == "attr" and simple[2] == "=":
            values[("attr", simple[1])] = (simple[3], simple[4])
        elif simple[0] == "id":
            values[("id",)] = (simple[1], False)
        elif simple[0] == "dir":
            values[("dir",)] = (simple[1], False)
        elif simple[0] == "nth" and simple[2] == 0 and simple[4] is None:
            values[("nth", simple[1])] = (simple[3], False)    # :nth-of-type(2) pins one position
    return values


def provably_disjoint(first, second):
    """True when no element can match both compounds. When in doubt, False."""
    tags_first, tags_second = compound_tags(first), compound_tags(second)
    if tags_first is not None and tags_second is not None and not (tags_first & tags_second):
        return True
    pinned_first, pinned_second = _exact_values(first), _exact_values(second)
    for key in pinned_first.keys() & pinned_second.keys():
        (one, one_folded), (two, two_folded) = pinned_first[key], pinned_second[key]
        if one_folded or two_folded:
            one, two = one.lower(), two.lower()
        if one != two:
            return True
    return _excluded_by(first, second) or _excluded_by(second, first)


def pseudo_element(selector):
    """The pseudo-element a selector part ends in (``::before``), or ``None``."""
    parsed = parse(selector) if isinstance(selector, str) else selector
    found = {item.subject.pseudo_element for item in parsed}
    return found.pop() if len(found) == 1 else None


# ---------------------------------------------------------------------------
# Containment: does one selector provably select everything another does?


def _attribute_implied(wanted, simples):
    """True when one of ``simples`` (the positive simple selectors of a compound) implies the attribute test ``wanted``."""
    _, name, operator, value, insensitive = wanted
    for simple in simples:
        if simple[0] != "attr" or simple[1] != name:
            continue
        _, _, have_operator, have_value, have_insensitive = simple
        if not operator:
            return True
        if have_insensitive and not insensitive:
            continue    # [x="CARD"] matches [x="card" i] and not [x="card"]
        if (have_operator, have_value) == (operator, value) and have_insensitive == insensitive:
            return True
        if insensitive:
            value_here, value_there = value.lower(), have_value.lower()
        else:
            value_here, value_there = value, have_value
        if have_operator in ("=", "^=", "$=", "*=") and value_here:
            if operator == "*=" and value_here in value_there:
                return True
            if have_operator == "=" and (
                (operator == "^=" and value_there.startswith(value_here))
                or (operator == "$=" and value_there.endswith(value_here))
            ):
                return True
            if have_operator == operator == "^=" and value_there.startswith(value_here):
                return True
            if have_operator == operator == "$=" and value_there.endswith(value_here):
                return True
    return False


def _simple_implied(wanted, compound):
    """True when every element matching ``compound`` must satisfy the simple selector ``wanted``."""
    kind = wanted[0]
    if kind == "attr":
        return _attribute_implied(wanted, compound.simples)
    if kind == "is":
        return any(
            len(item.parts) == 1 and _compound_covers(item.parts[0][1], compound) for item in wanted[1]
        )
    if kind == "not":
        return all(
            len(item.parts) == 1 and provably_disjoint(compound, item.parts[0][1]) for item in wanted[1]
        )
    return wanted in compound.simples


def _compound_covers(general, specific):
    """True when every element matching ``specific`` matches ``general`` (pseudo-elements are ignored)."""
    if general.tag is not None:
        tags = compound_tags(specific)
        if tags is None or not tags <= {general.tag}:
            return False
    return all(_simple_implied(simple, specific) for simple in general.simples)


def _covers_chain(general, specific, g_index, s_index):
    """Match ``general.parts[g_index]`` to ``specific.parts[s_index]`` and the parts to the left."""
    if not _compound_covers(general.parts[g_index][1], specific.parts[s_index][1]):
        return False
    if g_index == 0:
        return True
    combinator = general.parts[g_index][0]
    link = specific.parts[s_index][0]
    if combinator == ">":
        return s_index > 0 and link == ">" and _covers_chain(general, specific, g_index - 1, s_index - 1)
    if combinator == "+":
        return s_index > 0 and link == "+" and _covers_chain(general, specific, g_index - 1, s_index - 1)
    if combinator == "~":
        return s_index > 0 and link in ("+", "~") and _covers_chain(general, specific, g_index - 1, s_index - 1)
    # Descendant: any earlier part of the specific chain that is an ancestor of this one.
    for earlier in range(s_index - 1, -1, -1):
        if specific.parts[earlier + 1][0] not in (">", " "):
            break
        if _covers_chain(general, specific, g_index - 1, earlier):
            return True
    return False


def covers(general, specific):
    """True when every element that matches the selector list ``specific`` also matches ``general``.

    Both are selector text or parsed lists. The answer is sound and incomplete: True is a proof, False
    means "not proven". It reads the parts of each selector (tag, classes, attributes, ``:is()``,
    ``:not()`` and the child and descendant combinators); anything it cannot read counts as not covered.
    """
    general = parse(general) if isinstance(general, str) else general
    specific = parse(specific) if isinstance(specific, str) else specific
    return all(
        any(_covers_chain(item, narrow, len(item.parts) - 1, len(narrow.parts) - 1) for item in general)
        for narrow in specific
    )


def describe(node, *, text_limit=40):
    """A short description of an element for a message: ``<h2 id="x" class="a b"> "Next steps"``."""
    parts = [node.tag]
    if node.attrs.get("id"):
        parts.append(f'id="{node.attrs["id"]}"')
    if node.classes:
        classes = " ".join(sorted(node.classes, key=lambda name: list(node.attrs["class"].split()).index(name))[:3])
        parts.append(f'class="{classes}"')
    text = node.text.strip()
    shown = f' "{text[:text_limit].rstrip()}{"..." if len(text) > text_limit else ""}"' if text else ""
    return f"<{' '.join(parts)}>{shown}"


# ---------------------------------------------------------------------------
# Measuring named selectors across pages


class Measure:
    """What a set of named selectors does across many documents.

    - ``tags``: name -> the tag names of every element the selector matched;
    - ``overlaps``: sorted pairs of names that matched at least one common element;
    - ``nests``: sorted pairs of names where an element of one is a proper ancestor of an element of the other;
    - ``pages``: name -> the number of documents with at least one match.
    """

    def __init__(self, names):
        self.names = tuple(names)
        self.tags = {name: set() for name in names}
        self.overlaps = set()
        self.nests = set()
        self.pages = {name: 0 for name in names}

    def add(self, document, selectors):
        """Measure one ``Document``. ``selectors`` maps a name to a selector list text."""
        matched = {}
        for name in self.names:
            nodes = document.select(selectors[name])
            matched[name] = {node.uid for node in nodes}
            if nodes:
                self.pages[name] += 1
                self.tags[name].update(node.tag for node in nodes)
        elements = document.elements
        names = [name for name in self.names if matched[name]]
        for index, first in enumerate(names):
            for second in names[index + 1:]:
                if matched[first] & matched[second]:
                    self.overlaps.add((first, second))
        for lower in names:
            for node_uid in matched[lower]:
                for ancestor in elements[node_uid].ancestors():
                    for upper in names:
                        if ancestor.uid in matched[upper]:
                            self.nests.add(tuple(sorted((upper, lower))))
        return self

    @property
    def sorted_overlaps(self):
        return sorted(tuple(sorted(pair)) for pair in self.overlaps)

    @property
    def sorted_nests(self):
        return sorted(self.nests)
