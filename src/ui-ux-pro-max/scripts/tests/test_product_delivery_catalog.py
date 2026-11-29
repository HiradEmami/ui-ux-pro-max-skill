"""Exercise the chaptered catalog through the normal renderer entry points."""

from base64 import b64decode
import json
from html.parser import HTMLParser
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from render_page import library_index, page_example, render_page, render_page_data
from render_site import export_site_data


LAYOUT = "product-delivery-catalog"
BRIEF = "release delivery documentation"


class IndexMarkup(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.ids = []
        self.links = []
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.append(attrs["id"])
        if tag == "a" and "href" in attrs:
            self.links.append(attrs["href"])


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False), encoding="utf-8")


class ProductDeliveryCatalogTests(unittest.TestCase):
    def test_catalog_item_produces_addressable_pages_in_chapter_order(self):
        entry = next(entry for entry in library_index() if entry["key"] == LAYOUT)
        self.assertEqual("Product Delivery Catalog", entry["title"])
        html = render_page(BRIEF, LAYOUT)
        markup = IndexMarkup(html)
        self.assertEqual(1, markup.ids.count("book-cover"))
        self.assertEqual(
            ["book-page-handoff-path", "book-page-readiness", "book-page-first-day"],
            [identifier for identifier in markup.ids if identifier.startswith("book-page-")],
        )
        self.assertEqual(len(markup.ids), len(set(markup.ids)))
        self.assertTrue(all(link[1:] in markup.ids for link in markup.links))
        self.assertIn('<meter max="6" value="5" aria-label="Unaided handoffs">', html)
        self.assertNotIn('<div class="book-work">', html)
        self.assertNotIn('<div class="book-artifacts">', html)

    def test_optional_delivery_blocks_keep_the_chapter_contents_and_paging_addressable(self):
        content = page_example(LAYOUT)
        new_page = dict(content["chapters"][1]["pages"][-1], key="receipt", title="Release receipt", sources=[])
        new_page.update({
            "milestones": [{"label": "Recovery & review", "status": "Complete", "detail": "Owner named."}],
            "acceptance_results": [{"label": "Keyboard <review>", "status": "Passed",
                                    "url": "#book-page-readiness"}],
            "artifacts": [{"label": "Walkthrough", "url": "#book-page-first-day"}],
        })
        content["chapters"].append({"title": "Receipt chapter", "pages": [new_page]})
        added = render_page(BRIEF, LAYOUT, content=content, rtl=True)
        markup = IndexMarkup(added)
        self.assertIn("book-cover", markup.ids)
        self.assertIn("book-page-receipt", markup.ids)
        self.assertTrue(all(link[1:] in markup.ids for link in markup.links))
        self.assertIn('class="book-command book-next" href="#book-page-receipt"', added)
        self.assertIn('class="book-command" href="#book-page-first-day"', added)
        self.assertIn("نقاط عطف", added)
        self.assertIn("نتایج پذیرش", added)
        self.assertIn("مستندات تحویل", added)
        self.assertIn("Recovery &amp; review", added)
        self.assertIn("Keyboard &lt;review&gt;", added)

        content["chapters"].pop()
        removed = render_page(BRIEF, LAYOUT, content=content)
        self.assertNotIn("book-page-receipt", removed)
        self.assertNotIn("Receipt chapter", removed)

    def test_delivery_blocks_reject_missing_or_unresolved_links(self):
        content = page_example(LAYOUT)
        page = content["chapters"][0]["pages"][0]
        for artifact, error in (
            ({"label": "Missing URL"}, "artifacts.*needs url"),
            ({"label": "Unknown page", "url": "#book-page-unknown"}, "missing page targets: book-page-unknown"),
            ({"label": "Unsafe URL", "url": "http://example.test"}, "artifacts.*HTTPS"),
        ):
            with self.subTest(artifact=artifact):
                page["artifacts"] = [artifact]
                with self.assertRaisesRegex(ValueError, error):
                    render_page(BRIEF, LAYOUT, content=content)

    def test_weekly_report_reads_decision_and_primary_evidence_before_metrics(self):
        content = page_example("dev-report-owner-weekly")
        content["sections"] = [
            {"key": "metrics", "kind": "stats", "title": "Verification totals", "rows": [["4", "Passed"]]},
            {"key": "evidence", "kind": "table", "title": "Acceptance evidence", "rows": [["Case", "Result"], ["Retry", "Passed"]]},
            {"key": "decision", "kind": "callout", "title": "Decision requested", "rows": [["Approve copy", "Use the reviewed version."]]},
        ]
        source = render_page(BRIEF, "dev-report-owner-weekly", content=content)
        sections = [identifier for identifier in IndexMarkup(source).ids if identifier in
                    ("template-section-metrics", "template-section-evidence", "template-section-decision")]
        self.assertEqual(["template-section-decision", "template-section-evidence", "template-section-metrics"], sections)
        self.assertIn('class="weekly-report-action" href="#template-section-decision"', source)

    def test_payload_renders_from_single_site_input_and_escapes_text(self):
        with TemporaryDirectory() as parent:
            root = Path(parent)
            data = root / "data"
            data.mkdir()
            content = page_example(LAYOUT)
            (data / "cover.png").write_bytes(b64decode(
                "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+aKZsAAAAASUVORK5CYII="
            ))
            content["cover_image"] = {"src": "cover.png", "alt": "Planning pad & notes"}
            content["title"] = "<Task> & handoff"
            content["chapters"][0]["pages"][0]["findings"] = ["Evidence <img>"]
            content["chapters"][0]["pages"][0]["sources"] = [
                {"label": "Write-up", "url": "https://example.org/release?a=1&b=2"},
            ]
            write_json(data / "config.json", {"brief": BRIEF, "template": LAYOUT, "rtl": True})
            write_json(data / "content.json", {"content": content})
            result = render_page_data(data)
            self.assertIn('data-specimen="product-delivery-catalog" lang="fa" dir="rtl"', result)
            self.assertIn("&lt;Task&gt; &amp; handoff", result)
            self.assertIn("Evidence &lt;img&gt;", result)
            cover = r'<figure class="book-cover-image"><img\b[^>]*src="data:image/png;base64,'
            self.assertRegex(result, cover)
            self.assertIn('alt="Planning pad &amp; notes"', result)
            self.assertIn('href="https://example.org/release?a=1&amp;b=2"', result)
            write_json(data / "config.json", {"brief": BRIEF, "pages": [{"template": LAYOUT, "slug": "delivery"}]})
            write_json(data / "content.json", {"pages": {"delivery": content}})
            export_site_data(data, root / "site")
            generated = root / "site/pages/delivery/index.html"
            generated_html = generated.read_text(encoding="utf-8")
            self.assertIn("&lt;Task&gt; &amp; handoff", generated_html)
            self.assertRegex(generated_html, cover)
            self.assertIn(".book-sheet:target", generated.with_name("page.css").read_text(encoding="utf-8"))

    def test_invalid_content_reports_where_validation_failed(self):
        invalid = (
            ("key", "bad key", r"pages\[0\]\.key"),
            ("findings", [], r"pages\[0\]\.findings"),
            ("metrics", [{"label": "Evidence", "value": 4, "max": 3}], r"metrics\[0\]\.max"),
            ("sources", [{"label": "Unsafe", "url": "javascript:alert(1)"}], r"sources\[0\]\.url"),
            ("sources", [{"label": "Missing", "url": "#book-page-missing"}], r"missing page targets: book-page-missing"),
        )
        for field, value, message in invalid:
            with self.subTest(field=field, value=value):
                content = page_example(LAYOUT)
                content["chapters"][0]["pages"][0][field] = value
                with self.assertRaisesRegex(ValueError, message):
                    render_page(BRIEF, LAYOUT, content=content)

    def test_duplicate_page_keys_across_chapters_are_rejected(self):
        content = page_example(LAYOUT)
        content["chapters"][1]["pages"][0]["key"] = content["chapters"][0]["pages"][0]["key"]
        with self.assertRaisesRegex(ValueError, "Duplicate page key"):
            render_page(BRIEF, LAYOUT, content=content)
