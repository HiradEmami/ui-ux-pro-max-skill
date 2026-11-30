"""End-to-end coverage for separate HTML template configuration and source data."""

from base64 import b64encode
from contextlib import redirect_stderr
from io import StringIO
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))

from render_page import library_index, main as render_page_cli, page_example, render_page_data
from render_site import export_site_data


class DataFolderRenderingTests(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.data = self.root / "data"
        self.data.mkdir()

    def write(self, relative, text):
        path = self.data / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def bundle(self, config, content):
        self.write("config.json", json.dumps(config, ensure_ascii=False))
        self.write("content.json", json.dumps(content, ensure_ascii=False))

    def picture(self):
        image = (SCRIPTS / "template_media" / "desk-pad.jpg").read_bytes()
        folder = self.data / "images with spaces"
        folder.mkdir(exist_ok=True)
        (folder / "weekly pad.jpg").write_bytes(image)
        return image

    def product(self):
        return {
            "title": {"$file": "copy/title.txt"},
            "description": "Purpose-built store content supplied independently of its layout.",
            "action": "See stationery",
            "sections": [{
                "kind": "products", "title": "Stationery",
                "rows": [["Weekly pad", "$12", "Plan the next seven days."]],
                "images": [{"src": "images with spaces/weekly pad.jpg", "alt": "Weekly pad on a desk"}],
            }],
        }

    def test_standalone_files_render_products_markdown_and_csv(self):
        raw_image = self.picture()
        self.write("copy/title.txt", "A separate product title")
        self.write("copy/care.md", "# Care tips\n\n- Keep **dry**.\n- Try \x60A4\x60.\n\n<script>alert(1)</script>")
        self.write("tables/specs.csv", 'Feature,Value\nSize,"12, large"\n')
        product = self.product()
        product["sections"].extend((
            {"kind": "markdown", "title": "Care", "rows": {"$file": "copy/care.md"}},
            {"kind": "table", "title": "Details", "rows": {"$file": "tables/specs.csv"}},
        ))
        self.bundle({"brief": "stationery ecommerce", "template": "shop-catalog"}, {"content": product})

        page = render_page_data(self.data)
        self.assertIn('data-template-workflow="discovery-collection"', page)
        self.assertIn("<h1>A separate product title</h1>", page)
        self.assertIn("<h3>Care tips</h3>", page)
        self.assertIn("<strong>dry</strong>", page)
        self.assertIn("<code>A4</code>", page)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", page)
        self.assertNotIn("<script>alert(1)</script>", page)
        self.assertIn("<td>12, large</td>", page)
        self.assertIn('alt="Weekly pad on a desk"', page)
        self.assertTrue("data:image/jpeg;base64," + b64encode(raw_image).decode() in page)

    def test_site_joins_independent_page_content_and_shared_files(self):
        self.picture()
        self.write("copy/title.txt", "North desk shop")
        self.write("copy/report.txt", "Delivery report one")
        self.write("copy/notes.md", "# Handoff\n\nConfirm the shipping evidence.")
        self.write("tables/items.csv", "Change,Evidence\nPreview,Reviewed\n")
        shop = self.product()
        shop["sections"][0]["images"][0]["src"] = {"$data": "image"}
        report = {
            "title": {"$data": "report_title"}, "description": "Reviewed changes.",
            "action": "Read evidence",
            "sections": [{"$block": "evidence"}, {"kind": "markdown", "title": "Handoff",
                                                "rows": {"$file": "copy/notes.md"}}],
        }
        self.bundle({
            "brief": "operations dashboard",
            "themes": {"default": "dark", "dark": {"brand_colors": ["#0F6B56"]}},
            "layout": {"navigation": "hidden", "footer": True, "left_panel": "hidden", "right_panel": "hidden"},
            "pages": [
                {"template": "shop-catalog", "slug": "shop", "layout": {"footer": False}},
                {"template": "dev-report-owner-weekly", "slug": "report",
                 "themes": {"dark": {"brand_colors": ["#0E7490"]}}},
            ],
        }, {
            "pages": {"shop": shop, "report": report},
            "data": {"report_title": {"$file": "copy/report.txt"}, "image": "images with spaces/weekly pad.jpg"},
            "blocks": {"evidence": {"kind": "table", "title": "Evidence",
                                     "rows": {"$file": "tables/items.csv"}}},
        })

        original = {p.relative_to(self.data): p.read_bytes() for p in self.data.rglob("*") if p.is_file()}
        output = self.root / "site"
        export_site_data(self.data, output)
        shop_html = (output / "pages/shop/index.html").read_text(encoding="utf-8")
        report_html = (output / "pages/report/index.html").read_text(encoding="utf-8")
        self.assertIn("North desk shop", shop_html)
        self.assertIn('class="catalog-raster"', shop_html)
        self.assertNotIn("Delivery report one", shop_html)
        self.assertIn("Delivery report one", report_html)
        self.assertIn("catalog-weekly-report", report_html)
        self.assertIn("<td>Reviewed</td>", report_html)
        self.assertIn("<h3>Handoff</h3>", report_html)
        self.assertNotIn("North desk shop", report_html)
        self.assertIn("#0E7490", (output / "pages/report/page.css").read_text(encoding="utf-8"))
        self.assertEqual(original, {p.relative_to(self.data): p.read_bytes()
                                    for p in self.data.rglob("*") if p.is_file()})

        self.write("copy/report.txt", "Delivery report two")
        revised = self.root / "revised-site"
        export_site_data(self.data, revised)
        self.assertIn("Delivery report two", (revised / "pages/report/index.html").read_text(encoding="utf-8"))
        self.assertEqual(shop_html, (revised / "pages/shop/index.html").read_text(encoding="utf-8"))

    def test_page_styles_are_optional_and_a_page_edit_rebuilds_only_its_stylesheet(self):
        self.bundle({
            "brief": "stationery ecommerce and delivery",
            "themes": {},
            "pages": [{"template": "shop-catalog", "slug": "shop"},
                      {"template": "product-delivery-catalog", "slug": "report"}],
        }, {"pages": {}})
        self.write("styles/site-custom.css", ":root { --editorial-ink: #17362c; }")
        self.write("styles/shop/inherited-overrides.css", ".catalog-button { border-radius: 0; }")
        self.write("styles/shop/page-custom.css", ".commerce-storefront { gap: 2rem; }")
        self.write("styles/report/page-custom.css", " \n")
        first = self.root / "first"
        export_site_data(self.data, first)
        shop = (first / "pages/shop/index.html").read_text(encoding="utf-8")
        report = (first / "pages/report/index.html").read_text(encoding="utf-8")
        layers = ("base.css", "theme.css", "interaction.css", "site-custom.css", "page.css",
                  "inherited-overrides.css", "page-custom.css")
        self.assertEqual(sorted(shop.index(name) for name in layers), [shop.index(name) for name in layers])
        self.assertNotIn("inherited-overrides.css", report)
        self.assertNotIn("page-custom.css", report)
        self.assertFalse((first / "pages/report/page-custom.css").exists())
        self.assertIn(".catalog-summary", (first / "assets/interaction.css").read_text(encoding="utf-8"))
        self.assertNotIn(".catalog-summary", (first / "assets/base.css").read_text(encoding="utf-8"))

        self.write("styles/shop/page-custom.css", ".commerce-storefront { gap: 3rem; }")
        second = self.root / "second"
        export_site_data(self.data, second)
        first_files = {p.relative_to(first): p.read_bytes() for p in first.rglob("*") if p.is_file()}
        second_files = {p.relative_to(second): p.read_bytes() for p in second.rglob("*") if p.is_file()}
        self.assertEqual(first_files.keys(), second_files.keys())
        self.assertEqual(
            {Path("pages/shop/page-custom.css")},
            {path for path in first_files if first_files[path] != second_files[path]},
        )

    def test_standalone_uses_the_same_author_files_inside_one_offline_html(self):
        self.bundle({"brief": "stationery shop", "template": "shop-catalog"}, {"content": None})
        self.write("styles/site-custom.css", ":root { --paper: #f7f4eb; }")
        self.write("styles/shop-catalog/inherited-overrides.css", ".catalog-button { --author-button-radius: 0; }")
        self.write("styles/shop-catalog/page-custom.css", '.commerce-storefront::before { content: "</style>"; }')
        page = render_page_data(self.data)
        self.assertLess(page.index("--paper:"), page.index("--author-button-radius:"))
        self.assertIn(r'content: "<\/style>"', page)
        self.assertEqual(1, page.count("</style>"))

    def test_shared_block_overrides_can_reference_local_csv_and_markdown(self):
        self.write("tables/this-week.csv", "Change,Evidence\nExport,Updated preview\n")
        self.write("copy/this-week.md", "# This week's decision\n\nKeep the rollout scope.")
        self.bundle({
            "brief": "delivery reporting", "pages": [{"template": "dev-report-owner-weekly"}],
        }, {
            "blocks": {
                "table": {"kind": "table", "title": "Evidence", "rows": [["Change", "Evidence"], ["Default", "Fallback"]]},
                "notes": {"kind": "markdown", "title": "Review", "rows": [["Default review"]]},
            },
            "pages": {"dev-report-owner-weekly": {
                "title": "Delivery review", "description": "Review this week's change.",
                "action": "Read evidence",
                "sections": [
                    {"$block": "table", "overrides": {"rows": {"$file": "tables/this-week.csv"}}},
                    {"$block": "notes", "overrides": {"rows": {"$file": "copy/this-week.md"}}},
                ],
            }},
        })
        output = self.root / "report"
        export_site_data(self.data, output)
        page = (output / "pages/dev-report-owner-weekly/index.html").read_text(encoding="utf-8")
        self.assertIn("<td>Updated preview</td>", page)
        self.assertIn("<h3>This week&#x27;s decision</h3>", page)
        self.assertNotIn("Default review", page)

    def test_all_templates_keep_native_contents_in_data_folder(self):
        entries = library_index()
        pages = [{"template": entry["key"]} for entry in entries]
        content = {entry["key"]: page_example(entry["key"]) for entry in entries}
        self.bundle({"brief": "operations dashboard", "pages": pages}, {"pages": content})
        output = self.root / "all-templates"
        export_site_data(self.data, output)
        resolved = output / "pages"
        self.assertEqual(201, len(entries))
        self.assertEqual(set(content), {p.name for p in resolved.iterdir()})
        for key in ("shop-catalog", "dev-report-owner-weekly", "dashboard", "content", "landing", "product-delivery-catalog"):
            source = (resolved / key / "index.html").read_text(encoding="utf-8")
            self.assertIn(content[key]["title"], source)

    def test_home_relative_data_folder_remains_protected_with_force(self):
        self.bundle({"brief": "store", "template": "shop-catalog"}, {"content": None})
        source = self.data / "content.json"
        original = source.read_bytes()
        expanduser = Path.expanduser

        def expand(path):
            return self.data if path == Path("~/data") else expanduser(path)

        argv = ["render_page.py", "--data-dir", "~/data", "--output", str(source), "--force"]
        errors = StringIO()
        with patch.object(Path, "expanduser", expand), patch.object(sys, "argv", argv), redirect_stderr(errors):
            with self.assertRaises(SystemExit) as refused:
                render_page_cli()
        self.assertEqual(2, refused.exception.code)
        self.assertIn("outside the data folder", errors.getvalue())
        self.assertEqual(original, source.read_bytes())

    def test_rejects_cross_folder_assets_and_mismatched_slugs_without_output(self):
        self.write("copy/title.txt", "A shop")
        product = self.product()
        product["sections"][0]["images"][0]["src"] = "../weekly pad.jpg"
        self.bundle({"brief": "shop", "pages": [{"template": "shop-catalog"}]},
                    {"pages": {"shop-catalog": product}})
        output = self.root / "should-stay-absent"
        with self.assertRaises(ValueError):
            export_site_data(self.data, output)
        self.assertFalse(output.exists())

        self.bundle({"brief": "shop", "pages": [{"template": "shop-catalog"}]}, {"pages": {"typo": None}})
        with self.assertRaisesRegex(ValueError, "Unknown page slugs"):
            export_site_data(self.data, output)
        self.assertFalse(output.exists())


if __name__ == "__main__":
    unittest.main()
