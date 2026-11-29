"""Regression coverage for optional presentation settings on generated pages."""

from html.parser import HTMLParser
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))

from render_page import render_page
from render_site import export_site, export_site_data


class PageMarkup(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.tags = []
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))

    def matching(self, tag):
        return [attrs for name, attrs in self.tags if name == tag]

    def section_ids(self):
        return [attrs["id"] for attrs in self.matching("section") if "data-section-kind" in attrs]


def catalog_content():
    return {
        "title": "Stationery",
        "description": "A curated range of products.",
        "action": "Browse stationery",
        "sections": [
            {"kind": "products", "title": "Product range", "rows": [["Weekly pad", "$12", "Plan the week."]]},
            {"key": "delivery", "kind": "list", "title": "Delivery", "rows": [["Shipping", "Ships on Tuesday."]]},
            {"key": "details", "kind": "list", "title": "Details", "rows": [["Paper", "Recycled."]]},
            {"key": "notes", "kind": "list", "title": "Notes", "rows": [["Care", "Keep dry."]]},
        ],
    }


class TemplatePresentationTests(unittest.TestCase):
    def test_default_presentation_preserves_purpose_and_unnamed_section_ids(self):
        baseline = render_page("stationery ecommerce", "shop-catalog")
        explicit = render_page("stationery ecommerce", "shop-catalog", presentation={})
        self.assertEqual(baseline, explicit)
        markup = PageMarkup(baseline)
        self.assertEqual("discovery-collection", markup.matching("main")[0]["data-template-workflow"])
        self.assertIn("template-section-1", markup.section_ids())

    def test_composed_sections_follow_authored_dom_order_and_keep_valid_targets(self):
        for composition in ("stack", "split"):
            with self.subTest(composition=composition):
                page = render_page("stationery ecommerce", "shop-catalog", content=catalog_content(), rtl=True,
                                   presentation={
                                       "composition": composition,
                                       "sections": {"order": ["delivery", "section-1"], "hide": ["details"]},
                                   })
                markup = PageMarkup(page)
                main, = markup.matching("main")
                self.assertEqual("rtl", main["dir"])
                self.assertEqual(composition, main["data-presentation-composition"])
                self.assertEqual(1, len(markup.matching("h1")))
                self.assertEqual(["template-section-delivery", "template-section-1", "template-section-notes"],
                                 markup.section_ids())
                ids = [attrs["id"] for _, attrs in markup.tags if "id" in attrs]
                self.assertEqual(len(ids), len(set(ids)))
                anchors = {attrs["href"] for attrs in markup.matching("a") if "href" in attrs}
                self.assertEqual({f"#{section_id}" for section_id in markup.section_ids()}, anchors)
                for _, attrs in markup.tags:
                    for attr in ("aria-labelledby", "aria-describedby", "for"):
                        if attr in attrs:
                            self.assertTrue(set(attrs[attr].split()).issubset(ids))

    def test_hiding_in_purpose_layout_removes_old_navigation_target(self):
        page = render_page("stationery ecommerce", "shop-catalog", content=catalog_content(),
                           presentation={"sections": {"hide": ["section-1"]}})
        markup = PageMarkup(page)
        self.assertEqual("discovery-collection", markup.matching("main")[0]["data-template-workflow"])
        self.assertNotIn("template-section-1", markup.section_ids())
        self.assertNotIn("#template-section-1", [attrs.get("href") for attrs in markup.matching("a")])

    def test_rejects_conflicting_keys_and_invalid_section_settings(self):
        content = catalog_content()
        content["sections"][1]["key"] = "section-1"
        with self.assertRaises(ValueError):
            render_page("stationery ecommerce", "shop-catalog", content=content)

        content = catalog_content()
        content["sections"][2]["key"] = "delivery-heading"
        with self.assertRaises(ValueError):
            render_page("stationery ecommerce", "shop-catalog", content=content)

        for settings in (
            {"sections": {"order": ["delivery"]}},
            {"composition": "stack", "sections": {"order": ["missing"]}},
            {"sections": {"hide": ["section-1", "delivery", "details", "notes"]}},
        ):
            with self.subTest(presentation=settings), self.assertRaises(ValueError):
                render_page("stationery ecommerce", "shop-catalog", content=catalog_content(),
                            presentation=settings)

    def test_site_data_keeps_presentation_separate_from_content_and_merges_page_settings(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            data = root / "data"
            data.mkdir()
            (data / "config.json").write_text(json.dumps({
                "brief": "stationery ecommerce",
                "presentation": {"density": "compact", "width": "wide"},
                "pages": [
                    {"template": "shop-catalog", "slug": "shop", "presentation": {
                        "composition": "split", "width": "reading",
                        "sections": {"order": ["delivery"], "hide": ["notes"]},
                    }},
                    {"template": "dashboard", "presentation": {"density": "spacious"}},
                ],
            }), encoding="utf-8")
            shop_content = catalog_content()
            delivery = shop_content["sections"][1]
            shop_content["sections"][1] = {"$block": "fulfillment", "overrides": {"key": "delivery"}}
            (data / "content.json").write_text(json.dumps({
                "blocks": {"fulfillment": {**delivery, "key": "shared-delivery"}},
                "pages": {"shop": shop_content},
            }), encoding="utf-8")
            output = root / "site"
            export_site_data(data, output)

            shop = PageMarkup((output / "pages/shop/index.html").read_text(encoding="utf-8"))
            main, = shop.matching("main")
            self.assertEqual("split", main["data-presentation-composition"])
            self.assertEqual("compact", main["data-presentation-density"])
            self.assertEqual("reading", main["data-presentation-width"])
            self.assertEqual(["template-section-delivery", "template-section-1", "template-section-details"],
                             shop.section_ids())

            dashboard = PageMarkup((output / "pages/dashboard/index.html").read_text(encoding="utf-8"))
            main, = dashboard.matching("main")
            self.assertEqual("spacious", main["data-presentation-density"])
            self.assertEqual("wide", main["data-presentation-width"])

    def test_invalid_site_wide_or_builtin_options_do_not_write_a_site(self):
        with TemporaryDirectory() as directory:
            output = Path(directory) / "site"
            with self.assertRaises(ValueError):
                export_site("stationery ecommerce", output, pages=[{"template": "shop-catalog"}],
                            presentation={"composition": "split"})
            self.assertFalse(output.exists())

        with self.assertRaises(ValueError):
            render_page("operations dashboard", "dashboard", presentation={"composition": "stack"})

    def test_media_crop_inherits_and_can_restore_natural_ratio_per_page(self):
        plain = PageMarkup(render_page("stationery", "shop-product"))
        self.assertNotIn("data-presentation-media-ratio", plain.matching("main")[0])
        with self.assertRaisesRegex(ValueError, "media_fit"):
            render_page("stationery", "shop-product", presentation={"media_fit": "stretch"})
        with TemporaryDirectory() as directory:
            output = Path(directory) / "site"
            export_site("stationery", output, presentation={"media_ratio": "square", "media_fit": "cover"},
                        pages=[{"template": "shop-product", "slug": "square"},
                               {"template": "shop-product", "slug": "natural",
                                "presentation": {"media_ratio": "natural", "media_fit": "contain"}}])
            for slug, ratio, fit in (("square", "square", "cover"), ("natural", "natural", "contain")):
                raw = (output / "pages" / slug / "index.html").read_text(encoding="utf-8")
                main = PageMarkup(raw).matching("main")[0]
                self.assertEqual(ratio, main["data-presentation-media-ratio"])
                self.assertEqual(fit, main["data-presentation-media-fit"])


if __name__ == "__main__":
    unittest.main()
