"""Regression coverage for language tags, direction and local UI lookup."""

from pathlib import Path
import sys
import unittest


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from template_locale import language_tag, resolve_locale, ui_copy, ui_language, use_locale


class TemplateLocaleTests(unittest.TestCase):
    def test_default_direction_and_explicit_language_are_independent(self):
        cases = (
            ((None, None), ("en", False, False)),
            ((None, True), ("fa", True, False)),
            (("ar-eg", None), ("ar-EG", True, True)),
            (("he", False), ("he", False, True)),
            (("ja-JP", True), ("ja-JP", True, True)),
            (("ar-latn", None), ("ar-Latn", False, True)),
            (("en-arab", None), ("en-Arab", True, True)),
            (("en-GB-u-nu-latn", None), ("en-GB-u-nu-latn", False, True)),
            (("x-test", None), ("x-test", False, True)),
            (("en-GB-oed", None), ("en-GB-oed", False, True)),
        )
        for args, expected in cases:
            with self.subTest(args=args):
                result = resolve_locale(*args)
                self.assertEqual((result.language, result.rtl, result.explicit), expected)

    def test_context_is_scoped_even_on_exception(self):
        self.assertEqual(language_tag(True), "fa")
        with use_locale(resolve_locale("he-IL", False)):
            self.assertEqual(language_tag(), "he-IL")
            self.assertEqual(ui_copy(False, {False: "English", "he": "Hebrew"}), "Hebrew")
            with self.assertRaises(RuntimeError), use_locale(resolve_locale("ja", True)):
                self.assertEqual(language_tag(False), "ja")
                raise RuntimeError("leave nested context")
            self.assertEqual(language_tag(), "he-IL")
        self.assertEqual(language_tag(), "en")
        self.assertEqual(ui_copy(True, {False: "English", True: "Persian"}), "Persian")

    def test_fallback_keeps_authored_language_metadata(self):
        for tag, expected in (("es-MX", "es"), ("fr-CA", "fr"), ("pt-BR", "en"),
                              ("zh-Hant", "en"), ("zh-Hans", "zh"), ("iw", "he")):
            with self.subTest(tag=tag), use_locale(resolve_locale(tag)):
                self.assertEqual(language_tag(), tag)
                self.assertEqual(ui_language(), expected)

    def test_refuses_malformed_tags_and_direction(self):
        for tag in ("", " en", "fa_IR", "ja--JP", "en-u", "en-u-aa-u-bb", "de-1996-1996", "en-aré", 42):
            with self.subTest(tag=tag), self.assertRaisesRegex(ValueError, "language tag"):
                resolve_locale(tag)
        with self.assertRaisesRegex(ValueError, "RTL"):
            resolve_locale("de", 1)


if __name__ == "__main__":
    unittest.main()
