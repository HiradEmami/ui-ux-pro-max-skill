"""Check that the optional brand is shared by real site export entry points."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from xml.etree import ElementTree


SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))

from render_site import export_site, export_site_data


class SiteBrandTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.site = self.root / "site"

    def document(self, relative):
        return (self.site / relative).read_text(encoding="utf-8")

    def write_data(self, brand):
        data = self.root / "data"
        data.mkdir()
        (data / "config.json").write_text(json.dumps({
            "brief": "operations dashboard",
            "brand": brand,
            "pages": [{"template": "dashboard"}],
        }), encoding="utf-8")
        (data / "content.json").write_text('{"pages": {}}', encoding="utf-8")
        return data

    def test_site_plan_shares_generated_mark_across_languages_and_hosted_404(self):
        plan = self.root / "pages.json"
        plan.write_text(json.dumps({
            "language": "fa",
            "brand": {
                "name": "پلاژیون & Needle",
                "description": "Local delivery <catalog>",
                "location": "Amsterdam",
                "contact": {"email": "delivery@example.test"},
            },
            "pages": [
                {"template": "dashboard", "language": "ja"},
                {"template": "landing", "language": "ar", "layout": {"header": False}},
            ],
            "layout": {"header": True, "navigation": "top"},
            "not_found": {"base_path": "/delivery/"},
        }), encoding="utf-8")
        run = subprocess.run(
            [sys.executable, "-B", str(SCRIPTS / "render_site.py"), "operations dashboard",
             "--output-dir", str(self.site), "--pages", str(plan)],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(0, run.returncode, run.stderr)
        logo = ElementTree.fromstring(self.document("assets/brand.svg"))
        self.assertIn("پ", list(logo.itertext()))
        self.assertEqual(["brand.svg"], [entry.name for entry in (self.site / "assets").glob("brand.*")])
        index = self.document("index.html")
        self.assertIn("<title>پلاژیون &amp; Needle</title>", index)
        self.assertIn('<h1 class="brand-identity" lang="fa">', index)
        self.assertIn('class="brand-mark" aria-hidden="true"', index)
        self.assertIn('href="assets/brand.svg"', index)
        self.assertNotIn("data-uipro-brand-icon", index)
        self.assertIn('href="mailto:delivery@example.test"', index)
        self.assertIn("Local delivery &lt;catalog&gt;", index)
        self.assertIn("Amsterdam", index)
        dashboard = self.document("pages/dashboard/index.html")
        self.assertIn('<html lang="ja" dir="ltr">', dashboard)
        self.assertIn('class="brand-mark" aria-hidden="true"', dashboard)
        self.assertIn('href="../../assets/brand.svg"', dashboard)
        self.assertIn('lang="fa">پلاژیون &amp; Needle</bdi>', dashboard)
        landing = self.document("pages/landing/index.html")
        self.assertIn('href="../../assets/brand.svg"', landing)
        self.assertNotIn('<header class="site-layout-header"', landing)
        self.assertIn('href="/delivery/assets/brand.svg"', self.document("404.html"))

    def test_data_export_copies_the_configured_local_raster_only_once(self):
        bundle = self.write_data({
            "name": "Kite",
            "logo": {"src": "images/logo.jpg", "alt": "Kite logo"},
        })
        original = (SCRIPTS / "template_media" / "desk-pad.jpg").read_bytes()
        (bundle / "images").mkdir()
        (bundle / "images" / "logo.jpg").write_bytes(original)
        export_site_data(bundle, self.site)
        self.assertEqual(original, (self.site / "assets" / "brand.jpeg").read_bytes())
        self.assertFalse((self.site / "assets" / "brand.svg").exists())
        self.assertIn('src="assets/brand.jpeg" alt=""', self.document("index.html"))
        self.assertIn('href="../../assets/brand.jpeg"', self.document("pages/dashboard/index.html"))
        self.assertNotIn("data:image/jpeg;base64,", self.document("pages/dashboard/index.html"))

    def test_invalid_logo_path_fails_before_creating_site(self):
        bundle = self.write_data({
            "name": "Kite",
            "logo": {"src": "../logo.png", "alt": "Kite logo"},
        })
        with self.assertRaisesRegex(ValueError, "config.json.brand.logo.src"):
            export_site_data(bundle, self.site)
        self.assertFalse(self.site.exists())

    def test_optional_brand_replaces_gallery_link_in_enabled_topbar(self):
        export_site("operations dashboard", self.site, brand={"name": "Kite"},
                    pages=[{"template": "dashboard"}], navigation={"topbar": True})
        page = self.document("pages/dashboard/index.html")
        self.assertIn('<nav class="site-topbar"', page)
        self.assertIn('<a class="brand-identity" href="../../index.html">', page)
        self.assertIn('<bdi lang="en">Kite</bdi>', page)
        self.assertNotIn("<bdi>All pages</bdi>", page)

    def test_system_theme_preserves_native_favicon_and_updates_even_without_visible_mark(self):
        export_site("operations dashboard", self.site, brand={"name": "Kite"}, themes={
            "default": "system",
            "light": {"brand_colors": ["#0F6B56"]},
            "dark": {"brand_colors": ["#38BDF8"]},
        }, pages=[{"template": "dashboard"}], layout={"header": False})
        svg = ElementTree.fromstring(self.document("assets/brand.svg"))
        self.assertIn("prefers-color-scheme: dark", svg[0].text)
        self.assertIn("rect { fill: #38BDF8; }", svg[0].text)
        self.assertEqual("#0F6B56", svg[1].attrib["fill"])
        html = self.document("pages/dashboard/index.html")
        self.assertIn('href="../../assets/brand.svg" data-uipro-brand-icon="', html)
        self.assertNotIn('class="brand-mark"', html)
        self.assertIn('assets/theme-switch.js', html)


if __name__ == "__main__":
    unittest.main()
