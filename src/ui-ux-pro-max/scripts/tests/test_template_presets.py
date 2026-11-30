"""Integration coverage for the optional sections in the page and site renderers."""

from base64 import b64encode
from html.parser import HTMLParser
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest


SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))

from render_page import render_page
from render_site import export_site_data


PRESETS = ("about", "contact", "appointment", "table", "image", "slideshow", "gallery")
PHOTO = SCRIPTS / "template_media" / "desk-pad.jpg"


class PageMarkup(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.tags = []
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))

    def attrs(self, tag):
        return [attrs for name, attrs in self.tags if name == tag]

    def presets(self):
        return [attrs for attrs in self.attrs("section") if "data-preset" in attrs]


def definitions(*names):
    return [{"preset": name, "key": name} for name in names]


def content_for(source):
    image = {"src": source, "alt": "A weekly desk pad"}
    items = [
        {"image": image, "caption": "Front"},
        {"image": {"src": source, "alt": "A second view"}, "caption": "Detail"},
    ]
    return {
        "about": {"title": "About", "name": "Rowan & Lee", "bio": "We make small paper goods.", "image": image},
        "contact": {"title": "Contact", "email": "hello@example.com", "phone": "+31 20 555 0123"},
        "appointment": {
            "title": "Studio visits", "timezone": "Europe/Amsterdam",
            "slots": [
                {"label": "10:00", "booking_url": "https://example.com/book/morning"},
                {"label": "14:00", "available": False, "booking_url": "https://example.com/book/afternoon"},
            ],
        },
        "table": {"title": "Stock", "rows": [["Product", "Count"], ["Desk pad", 4]]},
        "image": {"title": "Workstation", "image": image, "caption": "In use", "credit": "Studio photo"},
        "slideshow": {"title": "Product views", "items": items},
        "gallery": {"title": "Recent work", "items": items, "columns": 2},
    }


class TemplatePresetTests(unittest.TestCase):
    def test_all_presets_render_in_native_dashboard_with_accessible_names(self):
        image_url = "data:image/jpeg;base64," + b64encode(PHOTO.read_bytes()).decode("ascii")
        source = render_page("operations dashboard", "dashboard", rtl=True,
                             content={"presets": content_for(image_url)},
                             presentation={"presets": definitions(*PRESETS)})
        markup = PageMarkup(source)
        self.assertEqual("dashboard", markup.attrs("main")[0]["data-specimen"])
        self.assertEqual("rtl", markup.attrs("main")[0]["dir"])
        self.assertEqual("dashboard-overview", markup.attrs("h1")[0]["id"])
        self.assertIn("dashboard-reports", {attrs.get("id") for attrs in markup.attrs("h2")})
        self.assertEqual(list(PRESETS), [attrs["data-preset"] for attrs in markup.presets()])

        ids = [attrs["id"] for _, attrs in markup.tags if "id" in attrs]
        self.assertEqual(len(ids), len(set(ids)))
        for preset in markup.presets():
            self.assertEqual("fa", preset["lang"])
            self.assertEqual(f"template-section-{preset['data-preset']}", preset["id"])
            self.assertIn(preset["aria-labelledby"], ids)

        hrefs = {attrs.get("href") for attrs in markup.attrs("a")}
        self.assertIn("mailto:hello@example.com", hrefs)
        self.assertIn("tel:+31205550123", hrefs)
        self.assertIn("https://example.com/book/morning", hrefs)
        self.assertNotIn("https://example.com/book/afternoon", hrefs)
        self.assertIn("Rowan &amp; Lee", source)
        images = markup.attrs("img")
        self.assertEqual(6, len(images))
        self.assertTrue(all(attrs["src"] == image_url and attrs["alt"] for attrs in images))
        self.assertTrue(any("data-slideshow-next" in attrs for attrs in markup.attrs("button")))

    def test_site_uses_data_folder_assets_and_catalog_section_arrangement(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            data = root / "data"
            (data / "assets").mkdir(parents=True)
            (data / "assets/photo.jpg").write_bytes(PHOTO.read_bytes())
            (data / "assets/stock.csv").write_text("Product,Count\nDesk pad,4\n", encoding="utf-8")
            (data / "config.json").write_text(json.dumps({
                "brief": "stationery ecommerce",
                "pages": [
                    {"template": "shop-catalog", "slug": "store", "presentation": {
                        "composition": "stack",
                        "presets": definitions("table", "gallery", "contact", "slideshow", "tabs"),
                        "sections": {"order": ["gallery", "section-1"], "hide": ["contact", "tabs"]},
                    }},
                    {"template": "dashboard", "slug": "dashboard", "presentation": {
                        "presets": definitions("image"),
                    }},
                ],
            }), encoding="utf-8")
            content = content_for("assets/photo.jpg")
            content["table"]["rows"] = {"$file": "assets/stock.csv"}
            content["tabs"] = {"title": "Hidden tabs", "items": [
                {"label": "Overview", "body": "Start here."},
                {"label": "Details", "body": "Read more."},
            ]}
            (data / "content.json").write_text(json.dumps({"pages": {
                "store": {"presets": {name: content[name]
                                      for name in ("table", "gallery", "contact", "slideshow", "tabs")}},
                "dashboard": {"presets": {"image": content["image"]}},
            }}), encoding="utf-8")

            output = root / "site"
            export_site_data(data, output)
            store_path = output / "pages/store/index.html"
            native_path = output / "pages/dashboard/index.html"
            store_source = store_path.read_text(encoding="utf-8")
            store = PageMarkup(store_source)
            native = PageMarkup(native_path.read_text(encoding="utf-8"))
            section_ids = [attrs["id"] for attrs in store.attrs("section") if "data-section-kind" in attrs]
            self.assertEqual(["template-section-gallery", "template-section-1"], section_ids[:2])
            self.assertEqual(["gallery", "table", "slideshow"], [attrs["data-preset"] for attrs in store.presets()])
            self.assertNotIn("#template-section-contact", [attrs.get("href") for attrs in store.attrs("a")])
            self.assertIn("<td>4</td>", store_source)
            self.assertEqual(["image"], [attrs["data-preset"] for attrs in native.presets()])
            self.assertEqual("dashboard-overview", native.attrs("h1")[0]["id"])

            for markup in (store, native):
                self.assertTrue(all(attrs["src"].startswith("data:image/jpeg;base64,")
                                    for attrs in markup.attrs("img")))
            self.assertEqual(["../../assets/slideshow.js"], [attrs.get("src") for attrs in store.attrs("script")])
            self.assertTrue((output / "assets/slideshow.js").is_file())
            self.assertFalse((output / "assets/tabs.js").exists())
            self.assertEqual([], native.attrs("script"))

    def test_table_preset_works_without_a_script_in_a_standalone_page(self):
        source = render_page("operations dashboard", "dashboard",
                             content={"presets": {"table": content_for("unused")["table"]}},
                             presentation={"presets": definitions("table")})
        markup = PageMarkup(source)
        region, = [attrs for attrs in markup.attrs("div") if attrs.get("class") == "catalog-table"]
        self.assertEqual("0", region["tabindex"])
        self.assertEqual(["col", "col", "row"], [attrs["scope"] for attrs in markup.attrs("th")[-3:]])
        self.assertIn('<th scope="row">Desk pad</th>', source)
        self.assertIn("<td>4</td>", source)
        self.assertEqual([], markup.attrs("script"))

    def test_single_slide_keeps_static_alt_text_without_a_script(self):
        image = "data:image/jpeg;base64," + b64encode(PHOTO.read_bytes()).decode("ascii")
        content = content_for(image)["slideshow"]
        content["items"] = content["items"][:1]
        source = render_page("stationery", "content", content={"presets": {"slideshow": content}},
                             presentation={"presets": definitions("slideshow")})
        markup = PageMarkup(source)
        self.assertEqual("A weekly desk pad", markup.attrs("img")[0]["alt"])
        self.assertEqual([], markup.attrs("script"))

    def test_rejects_unsupported_presets_and_unconfigured_content(self):
        for unsupported in ("search", "filter", "unknown"):
            with self.subTest(unsupported=unsupported), self.assertRaises(ValueError):
                render_page("operations dashboard", "dashboard",
                            presentation={"presets": definitions(unsupported)})

        about = {"title": "About", "name": "Taylor", "bio": "Welcome to my portfolio."}
        for presentation, content in (
            ({"presets": definitions("about")}, {}),
            ({}, {"presets": {"about": about}}),
            ({"presets": definitions("about", "about")}, {"presets": {"about": about}}),
        ):
            with self.subTest(presentation=presentation, content=content), self.assertRaises(ValueError):
                render_page("operations dashboard", "dashboard", presentation=presentation, content=content)

    def test_named_preset_variants_share_defaults_in_standalone_and_site_exports(self):
        presets = definitions("table", "pricing")
        content = {"presets": {
            "table": content_for("unused")["table"],
            "pricing": {"title": "Plans", "plans": [
                {"name": "Standard", "price": "$12"},
                {"name": "Team", "price": "$20", "featured": True},
            ]},
        }}

        def standalone(options):
            return PageMarkup(render_page("operations dashboard", "dashboard",
                                          content=content, presentation={"presets": options})).presets()

        self.assertEqual(standalone(presets), standalone([dict(preset, variant="standard") for preset in presets]))
        chosen = [dict(presets[0], variant="compact"), dict(presets[1], variant="featured")]
        self.assertEqual(["compact", "featured"], [item["data-preset-variant"] for item in standalone(chosen)])
        with self.assertRaisesRegex(ValueError, "variant for table must be one of standard, compact"):
            standalone([dict(presets[0], variant="featured"), presets[1]])

        with TemporaryDirectory() as directory:
            root = Path(directory)
            data = root / "data"
            data.mkdir()
            config = {"brief": "operations dashboard", "pages": [{
                "template": "dashboard", "presentation": {"presets": chosen},
            }]}
            (data / "config.json").write_text(json.dumps(config), encoding="utf-8")
            (data / "content.json").write_text(json.dumps({"pages": {"dashboard": content}}), encoding="utf-8")
            site = root / "site"
            export_site_data(data, site)
            markup = PageMarkup((site / "pages/dashboard/index.html").read_text(encoding="utf-8"))
            self.assertEqual(standalone(chosen), markup.presets())

    def test_rejects_preset_id_collisions_in_catalog_and_native_layouts(self):
        about = {"title": "About", "name": "Taylor", "bio": "Welcome to my portfolio."}
        with self.assertRaises(ValueError):
            render_page("stationery ecommerce", "shop-catalog", content={"presets": {"section-1": about}},
                        presentation={"presets": [{"preset": "about", "key": "section-1"}]})

        with self.assertRaises(ValueError):
            render_page("operations dashboard", "dashboard",
                        content={"presets": {"about": about, "about-heading": about}},
                        presentation={"presets": [
                            {"preset": "about", "key": "about"},
                            {"preset": "about", "key": "about-heading"},
                        ]})

    def test_rejects_unsafe_booking_and_contact_links(self):
        for preset, payload in (
            ("contact", {"title": "Contact", "website": "https://person:secret@example.com/"}),
            ("appointment", {"title": "Studio visits", "timezone": "UTC", "slots": [
                {"label": "10:00", "booking_url": "javascript:alert(1)"},
            ]}),
        ):
            with self.subTest(preset=preset), self.assertRaises(ValueError):
                render_page("operations dashboard", "dashboard", content={"presets": {preset: payload}},
                            presentation={"presets": definitions(preset)})


if __name__ == "__main__":
    unittest.main()
