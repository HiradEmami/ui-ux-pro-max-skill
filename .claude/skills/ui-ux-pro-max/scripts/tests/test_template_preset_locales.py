"""Verify that template preset copy follows language independently of direction."""

import unittest

from test_template_presets import definitions, render_page


class LocalizedPresetTests(unittest.TestCase):
    def render(self, language, rtl):
        return render_page(
            "operations dashboard", "content", language=language, rtl=rtl,
            presentation={"presets": definitions("timer", "date-picker", "overlay-confirm", "overlay-notice")},
            content={"presets": {
                "timer": {"title": "Author timer", "duration_seconds": 60},
                "date-picker": {"title": "Author date", "min": "2028-01-01"},
                "overlay-confirm": {"title": "Author confirmation", "description": "Author action description."},
                "overlay-notice": {"title": "Author notice", "message": "Author overlay message."},
            }},
        )

    def test_Arabic_controls_with_explicit_left_to_right_layout(self):
        source = self.render("ar-EG", False)
        self.assertIn('lang="ar-EG" dir="ltr"', source)
        self.assertIn('data-preset-timer lang="ar"', source)
        self.assertIn("انتهى الوقت.", source)
        self.assertIn("تاريخًا صالحًا", source)
        self.assertIn('data-overlay-close="إغلاق"', source)
        self.assertIn('<summary lang="ar">مراجعة الإجراء</summary>', source)
        self.assertIn("Author action description.", source)

    def test_Japanese_controls_with_explicit_right_to_left_layout(self):
        source = self.render("ja", True)
        self.assertIn('lang="ja" dir="rtl"', source)
        self.assertIn('data-preset-timer lang="ja"', source)
        self.assertIn('data-overlay-close="閉じる"', source)
        self.assertIn("Author overlay message.", source)

    def test_other_bundled_languages_translate_native_overlay_controls(self):
        for language, expected_close in (
            ("de", "Schließen"), ("he", "סגירה"), ("hi", "बंद करें"), ("zh-Hans", "关闭"),
            ("es", "Cerrar"), ("fr", "Fermer"),
        ):
            with self.subTest(language=language):
                source = self.render(language, None)
                self.assertIn(f'data-overlay-close="{expected_close}"', source)
                self.assertIn(f'autofocus' + (' lang="zh"' if language == "zh-Hans" else "") + f'>{expected_close}</button>', source)

    def test_unbundled_language_retains_authored_tag_with_English_controls(self):
        source = self.render("pt-BR", True)
        self.assertIn('lang="pt-BR" dir="rtl"', source)
        self.assertIn('data-preset-timer lang="en"', source)
        self.assertIn('<summary lang="en">Review action</summary>', source)
        self.assertIn('autofocus lang="en">Close</button>', source)
        self.assertIn("Author action description.", source)
