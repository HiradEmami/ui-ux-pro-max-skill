"""Verify independent locales and directions in normal static site exports."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))

from render_page import page_example
from render_site import export_site, export_site_data, load_site_plan


class SiteLocaleTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.site = self.root / "site"

    def document(self, relative_path):
        return (self.site / relative_path).read_text(encoding="utf-8")

    def page(self, slug):
        return self.document(f"pages/{slug}/index.html")

    def test_data_export_localizes_chrome_and_keeps_page_locale_overrides(self):
        data = self.root / "data"
        data.mkdir()
        pages = [
            {"template": "landing", "slug": "inherited"},
            {"template": "landing", "slug": "direction", "rtl": True},
            {"template": "landing", "slug": "japanese", "language": "ja"},
            {"template": "landing", "slug": "hebrew", "language": "he"},
            {"template": "landing", "slug": "spanish", "language": "es"},
        ]
        (data / "config.json").write_text(json.dumps({
            "brief": "operations dashboard",
            "language": "ar",
            "rtl": False,
            "pages": pages,
            "layout": {"header": True, "navigation": "top", "footer": True},
            "themes": {"default": "system"},
            "not_found": {"base_path": None},
        }), encoding="utf-8")
        spanish = {**page_example("landing"), "title": "Catálogo local"}
        (data / "content.json").write_text(json.dumps({
            "pages": {"spanish": spanish},
        }), encoding="utf-8")
        export_site_data(data, self.site)

        index = self.document("index.html")
        self.assertIn('<html lang="ar" dir="ltr">', index)
        self.assertIn("<h1>صفحات القالب</h1>", index)
        self.assertIn('data-page="inherited" lang="en" dir="ltr"', index)
        self.assertIn('data-page="spanish" lang="es" dir="ltr"', index)
        missing = self.document("404.html")
        self.assertIn('<html lang="ar" dir="ltr">', missing)
        self.assertIn("<h1>الصفحة غير موجودة</h1>", missing)

        inherited = self.page("inherited")
        self.assertIn('<html lang="ar" dir="ltr">', inherited)
        self.assertIn('aria-label="صفحات الموقع"', inherited)
        self.assertIn("<span>المظهر</span>", inherited)
        self.assertIn('<html lang="ar" dir="rtl">', self.page("direction"))
        self.assertIn('<html lang="ja" dir="ltr">', self.page("japanese"))
        self.assertIn("<span>テーマ</span>", self.page("japanese"))
        self.assertIn('<html lang="he" dir="rtl">', self.page("hebrew"))
        self.assertIn("<span>ערכת נושא</span>", self.page("hebrew"))

        spanish = self.page("spanish")
        self.assertIn('<html lang="es" dir="ltr">', spanish)
        self.assertIn("<span>Tema</span>", spanish)
        self.assertIn("Catálogo local", spanish)

    def test_direction_only_keeps_legacy_language_and_unknown_tag_keeps_document_language(self):
        export_site("operations dashboard", self.site, rtl=True, pages=[
            {"template": "dashboard", "slug": "legacy", "rtl": False},
        ])
        self.assertIn('<html lang="fa" dir="rtl">', self.document("index.html"))
        self.assertIn('<html lang="en" dir="ltr">', self.page("legacy"))

        self.site = self.root / "fallback"
        export_site("operations dashboard", self.site, language="pt-BR", rtl=True,
                    pages=[{"template": "dashboard"}], not_found={})
        fallback = self.document("index.html")
        self.assertIn('<html lang="pt-BR" dir="rtl">', fallback)
        self.assertIn('<main class="site-library" lang="en" dir="rtl">', fallback)
        self.assertIn('<h1 lang="en">Page not found</h1>', self.document("404.html"))

    def test_cli_locale_flags_override_the_site_plan(self):
        plan = self.root / "pages.json"
        plan.write_text(json.dumps({
            "pages": [{"template": "landing"}], "language": "de", "rtl": True,
        }), encoding="utf-8")
        options = load_site_plan(plan)
        self.assertEqual("de", options["language"])
        self.assertIs(options["rtl"], True)
        result = subprocess.run(
            [sys.executable, "-B", str(SCRIPTS / "render_site.py"), "operations dashboard",
             "--output-dir", str(self.site), "--pages", str(plan), "--language", "zh-hans", "--ltr"],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertIn('<html lang="zh-Hans" dir="ltr">', self.document("index.html"))
        self.assertIn("<h1>模板页面</h1>", self.document("index.html"))

    def test_invalid_explicit_page_locale_is_rejected_before_output(self):
        for options in ({"language": None}, {"language": 4}, {"rtl": None}):
            with self.subTest(options=options), self.assertRaisesRegex(ValueError, r"Page 1 (language|rtl)"):
                export_site("operations dashboard", self.site, pages=[{"template": "landing", **options}])
            self.assertFalse(self.site.exists())


if __name__ == "__main__":
    unittest.main()
