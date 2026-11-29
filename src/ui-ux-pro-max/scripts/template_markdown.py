"""Render the Markdown blocks supported by offline template content."""

from html import escape
import re


_HEADING = re.compile(r"^(#{1,6})\s+(.+)$")
_LIST_ITEM = re.compile(r"^([-+*]|\d+[.)])\s+(.+)$")
_FENCE = re.compile(r"^(\x60{3,}|~{3,})")
_INLINE = re.compile(
    r"(?P<code>\x60[^\x60]+\x60)|(?P<strong>\*\*[^*]+\*\*|__[^_]+__)"
    r"|(?P<em>\*[^*]+\*|(?<!\w)_[^_]+_(?!\w))"
)
_INLINE_TAGS = {"code": ("code", 1), "strong": ("strong", 2), "em": ("em", 1)}


def _inline(text):
    parts = []
    offset = 0
    for token in _INLINE.finditer(text):
        parts.append(escape(text[offset:token.start()]))
        tag, edge = _INLINE_TAGS[token.lastgroup]
        parts.append(f"<{tag}>{escape(token[0][edge:-edge])}</{tag}>")
        offset = token.end()
    parts.append(escape(text[offset:]))
    return "".join(parts)


def render_markdown(text):
    """Render headings, lists, quotes, code, paragraphs and inline emphasis."""
    output = []
    pending = []
    paragraph_kind = "p"
    code_lines = []
    fence = None

    def flush():
        if not pending:
            return
        if paragraph_kind in {"ul", "ol"}:
            items = "".join(f"<li>{_inline(line)}</li>" for line in pending)
            output.append(f"<{paragraph_kind}>{items}</{paragraph_kind}>")
        else:
            body = _inline(" ".join(pending))
            output.append(f"<{paragraph_kind}>{body}</{paragraph_kind}>")
        pending.clear()

    def finish_code():
        code = escape("\n".join(code_lines))
        output.append(f"<pre><code>{code}</code></pre>")
        code_lines.clear()

    for raw_line in text.splitlines():
        line = raw_line.strip()
        marker = _FENCE.match(line)
        if fence is not None:
            if (len(line) >= len(fence) and line.startswith(fence)
                    and all(character == fence[0] for character in line)):
                finish_code()
                fence = None
            else:
                code_lines.append(raw_line)
        elif marker:
            flush()
            fence = marker[1]
        elif not line:
            flush()
        elif heading := _HEADING.fullmatch(line):
            flush()
            level = min(len(heading[1]) + 2, 6)
            output.append(f"<h{level}>{_inline(heading[2])}</h{level}>")
        else:
            item = _LIST_ITEM.fullmatch(line)
            if item:
                kind = "ol" if item[1][0].isdecimal() else "ul"
                body = item[2]
            elif line.startswith("> "):
                kind, body = "blockquote", line[2:]
            else:
                kind, body = "p", line
            if kind != paragraph_kind:
                flush()
                paragraph_kind = kind
            pending.append(body)

    if fence is not None:
        finish_code()
    flush()
    return '<div class="catalog-markdown">' + "".join(output) + "</div>"
