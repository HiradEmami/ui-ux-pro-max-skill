"""Verify optional static error documents and recovery routes."""

import json
from pathlib import Path
import sys
import tempfile
import unittest
from urllib.parse import urljoin


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from render_site import export_site, export_site_data, load_site_plan


class SiteNotFoundTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.site = self.root / "site"
        self.pages = [{"template": "dashboard"}]

    def test_default_export_does_not_emit_error_document(self):
        export_site("operations dashboard", self.site, pages=self.pages)
        self.assertFalse((self.site / "404.html").exists())
        self.assertFalse((self.site / "404.css").exists())

    def test_hosted_error_document_targets_assets_at_any_route_depth(self):
        plan = self.root / "plan.json"
        plan.write_text(json.dumps({
            "pages": self.pages,
            "not_found": {
                "title": "We cannot find <this page>",
                "message": "Follow the route below.",
                "home_label": "Return to pages",
                "base_path": "/guide",
            },
        }), encoding="utf-8")
        export_site("operations dashboard", self.site, **load_site_plan(plan))
        document = (self.site / "404.html").read_text(encoding="utf-8")
        self.assertIn("<h1>We cannot find &lt;this page&gt;</h1>", document)
        self.assertIn("<title>404 — We cannot find &lt;this page&gt;</title>", document)
        self.assertNotIn("<script", document)
        self.assertIn('href="/guide/index.html">Return to pages', document)
        missing = "https://example.com/guide/pages/unknown/missing.html"
        for path in ("index.html", "assets/base.css", "assets/theme.css", "404.css"):
            prefix = "/guide/"
            self.assertIn(f'href="{prefix}{path}"', document)
            self.assertEqual("https://example.com" + prefix + path, urljoin(missing, prefix + path))
            self.assertTrue((self.site / path).is_file())

    def test_data_folder_can_export_localized_offline_document(self):
        data = self.root / "data"
        data.mkdir()
        (data / "config.json").write_text(json.dumps({
            "brief": "operations dashboard",
            "pages": self.pages,
            "rtl": True,
            "not_found": {"base_path": None},
        }), encoding="utf-8")
        (data / "recovery.txt").write_text("نشانی واردشده را بررسی کنید.", encoding="utf-8")
        (data / "content.json").write_text(json.dumps({
            "pages": {},
            "not_found": {"message": {"$file": "recovery.txt"}},
        }), encoding="utf-8")
        export_site_data(data, self.site)
        document = (self.site / "404.html").read_text(encoding="utf-8")
        self.assertIn('<html lang="fa" dir="rtl">', document)
        self.assertIn("<h1>صفحه پیدا نشد</h1>", document)
        self.assertIn("<p>نشانی واردشده را بررسی کنید.</p>", document)
        self.assertIn('href="index.html">بازگشت به صفحهٔ اصلی', document)
        self.assertIn('href="assets/theme.css"', document)

    def test_data_folder_validates_presentation_and_content_separately(self):
        data = self.root / "data"
        data.mkdir()
        config = {"brief": "operations dashboard", "pages": self.pages}
        cases = (
            ({}, {"not_found": {}}, "Enable not_found in config.json"),
            ({"not_found": {"title": "Wrong document"}}, {}, "config.json.not_found"),
            ({"not_found": {}}, {"not_found": {"base_path": "/wrong/"}}, "content.json.not_found"),
        )
        for config_options, content_options, expected in cases:
            with self.subTest(config=config_options, content=content_options):
                (data / "config.json").write_text(json.dumps({**config, **config_options}), encoding="utf-8")
                (data / "content.json").write_text(json.dumps({"pages": {}, **content_options}), encoding="utf-8")
                with self.assertRaisesRegex(ValueError, expected):
                    export_site_data(data, self.site)
                self.assertFalse(self.site.exists())

    def test_root_configuration_provides_default_hosted_links(self):
        export_site("operations dashboard", self.site, pages=self.pages, not_found={})
        document = (self.site / "404.html").read_text(encoding="utf-8")
        self.assertIn('href="/index.html">Back to home', document)
        self.assertIn('href="/assets/theme.css"', document)

    def test_invalid_error_document_configuration_leaves_no_partial_output(self):
        invalid = (
            False, {"title": " "}, {"unexpected": True}, {"base_path": "docs/"},
            {"base_path": "//example.com/"}, {"base_path": "/docs/../"},
            {"base_path": "/docs/%2e%2e/"}, {"base_path": "/docs/?q=v"},
            {"base_path": "/docs\\wrong"},
        )
        for options in invalid:
            with self.subTest(options=options):
                with self.assertRaisesRegex(ValueError, "Site not_found"):
                    export_site("operations dashboard", self.site, pages=self.pages, not_found=options)
                self.assertFalse(self.site.exists())


if __name__ == "__main__":
    unittest.main()
