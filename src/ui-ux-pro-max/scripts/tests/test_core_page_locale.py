"""Regression tests for localized, independently directed template output."""

import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from render_page import render_page, render_page_data


BRIEF = "operations dashboard"


class CorePageLocaleTests(unittest.TestCase):
    def test_report_navigation_and_runtime_copy_follow_language_not_direction(self):
        cases = (
            ("ar-EG", False, "ltr", "المحتويات", "ابحث في هذا التقرير", "اطبع جميع الصفحات"),
            ("he-IL", None, "rtl", "תוכן העניינים", "חיפוש בדוח", "הדפסת כל העמודים"),
            ("zh-Hans", None, "ltr", "目录", "搜索此报告", "打印所有页面"),
            ("ja", None, "ltr", "目次", "レポート内を検索", "すべてのページを印刷"),
            ("hi", None, "ltr", "विषय-सूची", "इस रिपोर्ट में खोजें", "सभी पृष्ठ प्रिंट करें"),
            ("de-DE", True, "rtl", "Inhalt", "Diesen Bericht durchsuchen", "Alle Seiten drucken"),
        )
        for tag, rtl, direction, contents, search, print_label in cases:
            with self.subTest(tag=tag):
                page = render_page(BRIEF, "product-delivery-catalog", language=tag, rtl=rtl)
                self.assertIn(f'<html lang="{tag}" dir="{direction}">', page)
                self.assertIn(f'aria-label="{contents}"', page)
                self.assertIn(f'data-book-search="{search}"', page)
                self.assertIn(f'data-book-print="{print_label}"', page)
                self.assertIn('class="book-pages" lang="en"', page)
                self.assertIn("print.textContent = bookPrint", page)

    def test_unsupported_language_keeps_authored_tag_and_identifies_fallback_labels(self):
        page = render_page(BRIEF, "landing", language="pt-BR", rtl=True, content={
            "title": "Entrega del proyecto",
            "description": "Resultados del equipo.",
            "action": "Ve a la lista",
            "features": [],
        })
        self.assertIn('<title>Entrega del proyecto</title>', page)
        self.assertIn('<html lang="pt-BR" dir="rtl">', page)
        self.assertIn('<h1 id="landing-title">Entrega del proyecto</h1>', page)
        self.assertIn('<h2 id="landing-features-title" lang="en">Features</h2>', page)
        self.assertIn('<p data-empty-state lang="en">No features yet.</p>', page)

    def test_json_config_and_catalog_form_preserve_built_in_sample_language(self):
        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            config = root / "config.json"
            data = {"brief": BRIEF, "template": "account-sign-in", "language": "DE-at", "rtl": True}
            config.write_text(json.dumps(data), encoding="utf-8")
            (root / "content.json").write_text('{"content": null}', encoding="utf-8")
            page = render_page_data(root)
            self.assertIn('<html lang="de-AT" dir="rtl">', page)
            self.assertIn('lang="en" dir="rtl"', page)
            self.assertIn('lang="de" disabled>Beispielfelder prüfen</button>', page)
            self.assertIn("Geben Sie einen Wert für dieses Feld ein.", page)
            config.write_text(json.dumps({**data, "language": None}), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, r"config\.json\.language"):
                render_page_data(root)


if __name__ == "__main__":
    unittest.main()
