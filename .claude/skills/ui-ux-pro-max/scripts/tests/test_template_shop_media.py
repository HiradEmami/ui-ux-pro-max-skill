"""Regression checks for self-contained shop imagery."""

from html.parser import HTMLParser
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest


SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))

from render_page import page_example, render_page
from render_site import export_site
from template_shop_media import MAX_IMAGE_BYTES


_PNG = (
    "data:image/png;base64,"
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jR9sAAAAASUVORK5CYII="
)


class _Page(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.elements = []
        self.feed(html)

    def handle_starttag(self, tag, attributes):
        self.elements.append((tag, dict(attributes)))

    def tags(self, tag):
        return [attrs for element, attrs in self.elements if element == tag]


class ShopMediaTests(unittest.TestCase):
    def test_shipped_card_photos_and_gallery_are_raster_and_embedded(self):
        for key, count in (("shop-catalog", 3), ("shop-product", 2), ("shop-collections", 2)):
            with self.subTest(key=key):
                html = render_page("desk essentials", key)
                page = _Page(html)
                images = page.tags("img")
                self.assertEqual(len(images), count)
                self.assertTrue(all(img["src"].startswith("data:image/jpeg;base64,") for img in images))
                self.assertTrue(all(img["alt"] and int(img["width"]) > 0 for img in images))
                if key == "shop-product":
                    self.assertEqual(len(page.tags("figure")), count)
                else:
                    self.assertIn('class="catalog-price"', html)

    def test_fallback_is_exact_and_an_authored_image_replaces_it(self):
        content = page_example("shop-catalog")
        section = content["sections"][0]
        section["rows"][0][0] = "Different desk item"
        page = _Page(render_page("desk essentials", "shop-catalog", content=content))
        self.assertEqual(len(page.tags("img")), 2)
        alt = 'A sample "image" <with quotation marks>'
        section["images"] = [{"src": _PNG, "alt": alt}, None, None]
        page = _Page(render_page("desk essentials", "shop-catalog", content=content))
        self.assertEqual(
            page.tags("img"),
            [{"src": _PNG, "alt": alt, "width": "1", "height": "1",
              "class": "catalog-raster", "decoding": "async"}],
        )

    def test_site_export_uses_the_same_offline_image_support(self):
        content = page_example("shop-product")
        content["sections"][0]["images"] = [{"src": _PNG, "alt": "Custom desk pad"}, None]
        with TemporaryDirectory() as temp:
            site = Path(temp) / "site"
            export_site(
                "desk essentials", site,
                pages=[{"template": "shop-product", "content": content}],
            )
            file = site / "pages/shop-product/index.html"
            self.assertEqual([img["src"] for img in _Page(file.read_text(encoding="utf-8")).tags("img")], [_PNG])

    def test_rejects_remote_active_mislabeled_and_oversize_images(self):
        for invalid in (
            "https://example.com/photo.jpg",
            "data:image/svg+xml;base64,PHN2Zy8+",
            _PNG.replace("image/png", "image/jpeg"),
            "data:image/png;base64," + "A" * (2 * MAX_IMAGE_BYTES),
        ):
            with self.subTest(media_format=invalid[:30]):
                content = page_example("shop-product")
                content["sections"][0]["images"] = [{"src": invalid, "alt": "Example"}, None]
                with self.assertRaisesRegex(ValueError, r"content.sections\[0\].images\[0\].src"):
                    render_page("desk essentials", "shop-product", content=content)

    def test_rejects_images_on_other_sections_and_alignment_mismatch(self):
        content = page_example("shop-product")
        content["sections"][0]["images"] = [None]
        with self.assertRaisesRegex(ValueError, "one entry per row"):
            render_page("desk essentials", "shop-product", content=content)
        del content["sections"][0]["images"]
        content["sections"][1]["images"] = [None] * len(content["sections"][1]["rows"])
        with self.assertRaisesRegex(ValueError, "only for products and gallery"):
            render_page("desk essentials", "shop-product", content=content)


if __name__ == "__main__":
    unittest.main()
