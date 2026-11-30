"""Coverage for native empty and error states in generated pages."""

import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest


SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))

from render_page import render_page, render_page_data
from render_site import export_site


def definitions(*kinds):
    return [{"preset": kind, "key": kind} for kind in kinds]


class TemplateStateTests(unittest.TestCase):
    def test_state_messages_are_escaped_and_optional_actions_stay_native(self):
        html = render_page(
            "stationery ecommerce", "dashboard", rtl=True, palette_mode="dark",
            content={"presets": {
                "empty-state": {"title": "سبد خرید خالی است", "message": "کالاها <اینجا> نمایش داده می‌شوند.",
                                "action": {"label": "مشاهدهٔ کالاها", "url": "#dashboard-reports"}},
                "error-state": {"title": "خطا در دریافت گزارش", "message": "گزارش قابل دریافت نبود.",
                                "action": {"label": "دریافت دوباره", "url": "https://example.com/reports"}},
            }},
            presentation={"presets": definitions("empty-state", "error-state")},
        )
        self.assertIn('data-preset="empty-state"', html)
        self.assertIn('data-preset="error-state"', html)
        self.assertIn('class="preset-state" data-state="empty"', html)
        self.assertIn('class="preset-state" data-state="error"', html)
        self.assertIn("کالاها &lt;اینجا&gt; نمایش داده می‌شوند.", html)
        self.assertIn('href="#dashboard-reports" data-preset-action', html)
        self.assertIn('href="https://example.com/reports"', html)
        self.assertIn('dir="rtl"', html)
        self.assertNotIn("<script", html)

    def test_rejects_invalid_state_content_and_unresolved_local_actions(self):
        for message, action, error in (
            (" ", {"label": "Browse", "url": "#dashboard-reports"}, "nonblank"),
            ("No products yet.", {"label": "Browse", "url": "javascript:alert(1)"}, "valid HTTPS"),
            ("No products yet.", {"label": "Browse", "url": "#no-such-section"}, "missing page targets"),
        ):
            with self.subTest(error=error), self.assertRaisesRegex(ValueError, error):
                render_page(
                    "operations dashboard", "dashboard",
                    content={"presets": {"empty-state": {"title": "Products", "message": message, "action": action}}},
                    presentation={"presets": definitions("empty-state")},
                )

    def test_empty_cart_links_to_an_exported_shop_page(self):
        pages = [
            {"template": "content", "slug": "cart", "presentation": {"presets": definitions("empty-state")},
             "content": {"presets": {"empty-state": {
                 "title": "Cart", "message": "Your cart is empty.",
                 "action": {"label": "Go shopping", "url": "../shop/index.html"},
             }}}},
            {"template": "shop-catalog", "slug": "shop"},
        ]
        with TemporaryDirectory() as folder:
            destination = Path(folder) / "site"
            export_site("stationery ecommerce", destination, pages=pages)
            cart = destination / "pages/cart/index.html"
            self.assertIn('href="../shop/index.html"', cart.read_text(encoding="utf-8"))
            self.assertTrue((cart.parent / "../shop/index.html").is_file())
            self.assertNotIn("<script", cart.read_text(encoding="utf-8"))
            with self.assertRaisesRegex(ValueError, "missing site pages"):
                export_site("stationery ecommerce", Path(folder) / "broken", pages=pages[:1])

    def test_table_empty_message_from_data_folder_follows_the_actual_csv(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "config.json").write_text(json.dumps({
                "brief": "office inventory", "template": "content",
                "presentation": {"presets": definitions("table")},
            }), encoding="utf-8")
            (root / "content.json").write_text(json.dumps({"content": {"presets": {
                "table": {"title": "Inventory", "rows": {"$file": "stock.csv"}, "empty": {
                    "message": "No products in stock.",
                    "action": {"label": "Browse products", "url": "https://example.com/products"},
                }},
            }}}), encoding="utf-8")
            csv = root / "stock.csv"
            csv.write_text("Product,Count\n", encoding="utf-8")
            html = render_page_data(root)
            self.assertNotIn("<table", html)
            self.assertNotIn("Scroll sideways if some columns are out of view.", html)
            self.assertIn("No products in stock.", html)
            self.assertIn('href="https://example.com/products"', html)
            self.assertNotIn("<script", html)

            csv.write_text("Product,Count\nPaper,3\n", encoding="utf-8")
            html = render_page_data(root)
            self.assertIn('<th scope="row">Paper</th>', html)
            self.assertIn("<td>3</td>", html)
            self.assertNotIn("No products in stock.", html)

    def test_table_with_only_headings_preserves_the_default_if_empty_state_is_unspecified(self):
        html = render_page(
            "office inventory", "content",
            content={"presets": {"table": {"title": "Inventory", "rows": [["Product", "Count"]]}}},
            presentation={"presets": definitions("table")},
        )
        self.assertIn("<table", html)
        self.assertIn("No rows to display.", html)

    def test_demo_confirmation_is_an_empty_live_region_initially(self):
        html = render_page("stationery ecommerce", "shop-checkout")
        self.assertIn('data-confirmation="Sample fields checked. No information was submitted."', html)
        self.assertIn('<p role="status" lang="en" data-form-outcome="success"></p>', html)


if __name__ == "__main__":
    unittest.main()
