"""Read section links from the rendered specimen's existing focus targets."""

from html.parser import HTMLParser


_HEADINGS = {"h1", "h2", "h3", "h4", "h5", "h6"}


class _SectionParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.targets = {}
        self.headings = {}
        self._heading = None

    def handle_starttag(self, tag, attributes):
        if tag not in _HEADINGS and tag != "section":
            return
        attrs = dict(attributes)
        target_id = attrs.get("id")
        if not target_id or "hidden" in attrs:
            return
        if tag in _HEADINGS:
            self._heading = (tag, target_id, [])
        if attrs.get("tabindex") in {"-1", "0"}:
            self.targets.setdefault(target_id, (attrs.get("aria-labelledby"), attrs.get("aria-label")))

    def handle_data(self, data):
        if self._heading is not None:
            self._heading[2].append(data)

    def handle_endtag(self, tag):
        if self._heading is not None and tag == self._heading[0]:
            _, heading_id, chunks = self._heading
            self.headings.setdefault(heading_id, "".join(chunks))
            self._heading = None


def site_page_sections(body):
    """Return ordered (id, label) pairs for focusable headings and sections."""
    parser = _SectionParser()
    parser.feed(body)
    parser.close()
    links = []
    for target_id, (references, explicit_label) in parser.targets.items():
        label = " ".join(parser.headings.get(ref, "") for ref in (references or "").split()).strip()
        label = " ".join((label or explicit_label or parser.headings.get(target_id, "")).split())
        if label:
            links.append((target_id, label))
    return links
