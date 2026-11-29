import json
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from render_page import page_example, render_page, render_page_data


class RenderPageBrandTests(unittest.TestCase):
    def test_data_bundle_uses_repository_identity_on_report(self):
        with TemporaryDirectory() as temporary:
            folder = Path(temporary)
            config = {
                "brief": "release delivery review",
                "template": "product-delivery-catalog",
                "language": "fa-IR",
                "brand": {
                    "name": "میزنو",
                    "description": "گزارش‌های تحویل",
                    "location": "تهران",
                    "contact": {"email": "delivery@example.com"},
                },
            }
            content = page_example("product-delivery-catalog")
            content["title"] = "گزارش تحویل"
            for filename, payload in (("config.json", config), ("content.json", {"content": content})):
                (folder / filename).write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
            html = render_page_data(folder)
        self.assertIn('<html lang="fa-IR" dir="rtl">', html)
        self.assertIn('<a class="book-brand brand-identity" href="#book-cover">', html)
        self.assertIn("<bdi>میزنو</bdi>", html)
        self.assertIn('<h1 id="book-title" dir="auto">گزارش تحویل</h1>', html)
        self.assertIn('<meta name="description" content="گزارش‌های تحویل">', html)
        self.assertIn('href="mailto:delivery@example.com"', html)
        self.assertIn('rel="icon" href="data:image/svg+xml;base64,', html)

    def test_brand_is_optional_and_escaped_in_a_standalone_page(self):
        plain = render_page("product landing page", "landing")
        branded = render_page("product landing page", "landing", brand={"name": "Tools & More"})
        self.assertNotIn('class="standalone-brand"', plain)
        self.assertNotIn('rel="icon"', plain)
        self.assertIn('<header class="standalone-brand">', branded)
        self.assertIn("<bdi>Tools &amp; More</bdi>", branded)
        self.assertIn("<title>Tools &amp; More</title>", branded)


if __name__ == "__main__":
    unittest.main()
