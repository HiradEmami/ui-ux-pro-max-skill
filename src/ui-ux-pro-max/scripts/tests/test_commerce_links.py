"""Regression coverage for the optional, native shopping path."""

from pathlib import Path
import sys
import tempfile
import unittest


SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))

from render_page import page_example, render_page
from render_site import export_site
from site_composition import resolve_site_pages


BRIEF = "stationery shop"


class CommerceLinkTests(unittest.TestCase):
    def test_landing_and_product_keep_native_targets_until_configured(self):
        for template, css_class, default_target in (
            ("landing", "landing-cta", "#landing-features"),
            ("shop-product", "catalog-button", "#template-section-1"),
        ):
            content = page_example(template)
            with self.subTest(template=template):
                default = render_page(BRIEF, template, content=content)
                self.assertIn(f'class="{css_class}" href="{default_target}">', default)

                content["action_url"] = "../next/index.html"
                options = [None] if template == "landing" else [None, {"composition": "split"}]
                for presentation in options:
                    page = render_page(BRIEF, template, content=content, presentation=presentation)
                    self.assertIn(f'class="{css_class}" href="../next/index.html" data-preset-nav-link>', page)
                    self.assertNotIn("<script", page)

    def test_only_products_with_destinations_become_links_with_or_without_images(self):
        content = page_example("shop-catalog")
        products = next(section for section in content["sections"] if section["kind"] == "products")
        row_count = len(products["rows"])
        products["rows"][0][0] = "Planner & tray"
        products["links"] = ["../detail/index.html"] + [None] * (row_count - 1)
        for image_mode in ("default", "none"):
            with self.subTest(images=image_mode):
                if image_mode == "none":
                    products["images"] = [None] * row_count
                page = render_page(BRIEF, "shop-catalog", content=content)
                self.assertIn(
                    '<h3><a class="catalog-product-link" href="../detail/index.html" '
                    'data-preset-nav-link>Planner &amp; tray</a></h3>', page,
                )
                self.assertEqual(page.count('class="catalog-product-link"'), 1)

    def test_product_summary_precedes_gallery_and_checkout_links_to_both_sections(self):
        detail = page_example("shop-product")
        detail["sections"][1]["rows"].append(["Paper option", "Recycled stock"])
        detail = dict(detail, action="Continue to checkout", action_url="../checkout/index.html")
        product = render_page(BRIEF, "shop-product", content=detail)
        self.assertIn('class="discovery-product-summary"', product)
        self.assertLess(product.index("<dt>Price</dt><dd>$14</dd>"), product.index(">Product views</h2>"))
        self.assertIn("<dt>Paper option</dt><dd>Recycled stock</dd>", product)
        self.assertIn('href="../checkout/index.html" data-preset-nav-link>Continue to checkout', product)
        checkout = render_page(BRIEF, "shop-checkout")
        self.assertIn('href="#template-section-1">Review shipping fields', checkout)
        self.assertIn('class="checkout-summary-link" href="#template-section-2">Order summary</a>', checkout)
        self.assertLess(checkout.index('<section id="template-section-1"'),
                        checkout.index('<section id="template-section-2"'))

    def test_links_reject_invalid_shape_wrong_section_and_missing_anchors(self):
        content = page_example("shop-catalog")
        products = next(section for section in content["sections"] if section["kind"] == "products")
        row_count = len(products["rows"])
        for links, message in (
            (["../detail/index.html"] * (row_count + 1), "one URL or null"),
            (["//shop.invalid/"] * row_count, "valid HTTPS URL"),
            (["#not-on-page"] * row_count, "missing page targets"),
        ):
            with self.subTest(links=links), self.assertRaisesRegex(ValueError, message):
                products["links"] = links
                render_page(BRIEF, "shop-catalog", content=content)
        products.pop("links")
        other = next(section for section in content["sections"] if section["kind"] != "products")
        other["links"] = [None] * len(other["rows"])
        with self.assertRaisesRegex(ValueError, "only for product sections"):
            render_page(BRIEF, "shop-catalog", content=content)

    def test_site_checks_the_actual_destinations_for_hero_actions_and_product_links(self):
        home = dict(page_example("landing"), action_url="../list/index.html")
        listing = page_example("shop-catalog")
        products = next(section for section in listing["sections"] if section["kind"] == "products")
        products["links"] = ["../detail/index.html"] + [None] * (len(products["rows"]) - 1)
        detail = dict(page_example("shop-product"), action_url="../order/index.html")
        pages = [
            {"template": "landing", "slug": "home", "content": home},
            {"template": "shop-catalog", "slug": "list", "content": listing},
            {"template": "shop-product", "slug": "detail", "content": detail},
            {"template": "shop-checkout", "slug": "order"},
        ]
        with tempfile.TemporaryDirectory() as temp:
            destination = Path(temp) / "site"
            export_site(BRIEF, destination, pages=pages)
            for source, target in (("home", "list"), ("list", "detail"), ("detail", "order")):
                folder = destination / "pages" / source
                href = f"../{target}/index.html"
                self.assertIn(f'href="{href}" data-preset-nav-link', (folder / "index.html").read_text("utf-8"))
                self.assertTrue((folder / href).is_file())

            missing = Path(temp) / "missing"
            with self.assertRaisesRegex(ValueError, "missing site pages"):
                export_site(BRIEF, missing, pages=pages[:-1])
            self.assertFalse(missing.exists())

    def test_shared_product_sections_can_override_validated_row_links(self):
        blocks = {
            "offer": {"kind": "products", "title": "Offer", "rows": [["Pad", "$4", "Paper"]], "links": [None]},
        }
        pages = [{"content": {"sections": [{"$block": "offer", "overrides": {"links": {"$data": "links"}}}]}}]
        link = "../detail/index.html"
        resolved = resolve_site_pages(pages, blocks=blocks, data={"links": [link]})
        self.assertEqual(resolved[0]["content"]["sections"][0]["links"], [link])
        self.assertEqual(blocks["offer"]["links"], [None])
        with self.assertRaisesRegex(ValueError, "one URL or null"):
            resolve_site_pages(pages, blocks=blocks, data={"links": []})


if __name__ == "__main__":
    unittest.main()
