"""Typography presets, font-stack mapping and the generated CSS."""

import csv
from dataclasses import fields
from pathlib import Path
import re
import sys
import unittest

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))

import template_typography as typography
from template_typography import (
    TYPE_PRESETS,
    TypePreset,
    design_typography_css,
    stack_for_font,
    typography_css,
)

DATA = SCRIPTS.parent / "data" / "typography.csv"
SCOPE = '[data-design-theme="preview"]'

# Independent knowledge of the library's fonts: which are not plain sans-serif.
SERIFS = {
    "Abril Fatface", "Bodoni Moda", "Calistoga", "Cinzel", "Cormorant", "Cormorant Garamond",
    "Cormorant Infant", "Crimson Pro", "Crimson Text", "EB Garamond", "Libre Baskerville",
    "Libre Bodoni", "Lora", "Merriweather", "Newsreader", "Noto Naskh Arabic", "Noto Serif JP",
    "Noto Serif TC", "Playfair Display", "Playfair Display SC", "Source Serif 4",
}
MONOS = {
    "Fira Code", "JetBrains Mono", "Press Start 2P", "Roboto Mono", "Share Tech Mono",
    "Space Mono", "VT323",
}
CURSIVES = {
    "Amatic SC", "Caveat", "Comic Neue", "Great Vibes", "Kalam", "Patrick Hand",
}
SLABS = {"Calistoga"}


def library_fonts():
    with DATA.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    fonts = set()
    for row in rows:
        fonts.add(row["Heading Font"].strip())
        fonts.add(row["Body Font"].strip())
    return sorted(fonts)


def expected_generic(family):
    if family in MONOS:
        return "monospace"
    if family in CURSIVES:
        return "cursive"
    if family in SERIFS:
        return "serif"
    return "sans-serif"


def generic_of(stack):
    return stack.rsplit(",", 1)[1].strip()


class PresetTests(unittest.TestCase):
    def test_there_are_about_ten_distinct_presets(self):
        self.assertGreaterEqual(len(TYPE_PRESETS), 10)
        self.assertEqual(len({preset.heading for preset in TYPE_PRESETS.values()}) >= 8, True)
        self.assertEqual(len({preset.heading_tracking for preset in TYPE_PRESETS.values()}) >= 5, True)

    def test_presets_are_complete_and_valid(self):
        names = [field.name for field in fields(TypePreset)]
        self.assertEqual(names[:3], ["id", "name", "summary"])
        for preset_id, preset in TYPE_PRESETS.items():
            with self.subTest(preset=preset_id):
                self.assertEqual(preset.id, preset_id)
                for name in names:
                    value = getattr(preset, name)
                    self.assertTrue(value not in ("", None), name)
                self.assertRegex(preset.id, r"^[a-z0-9]+(-[a-z0-9]+)*$")
                self.assertRegex(preset.base, r"^\d+(\.\d+)?rem$")
                self.assertTrue(1.05 <= preset.scale <= 1.7)
                self.assertTrue(300 <= preset.body_weight <= 500)
                self.assertTrue(300 <= preset.heading_weight <= 900)
                self.assertTrue(0.95 <= preset.heading_leading <= 1.4)
                self.assertTrue(1.4 <= preset.body_leading <= 1.9)
                self.assertRegex(preset.heading_tracking, r"^-?\d*\.?\d+em$")
                self.assertIn(preset.eyebrow, ("smallcaps", "uppercase", "none"))
                self.assertIn("tabular-nums", preset.numeric)
                for stack in (preset.heading, preset.body, preset.mono, preset.display):
                    self.assertIn(generic_of(stack), ("serif", "sans-serif", "monospace", "cursive"))
                self.assertEqual(generic_of(preset.mono), "monospace")

    def test_preset_dataclass_rejects_bad_values(self):
        base = TYPE_PRESETS["system-neutral"]
        values = {field.name: getattr(base, field.name) for field in fields(TypePreset)}
        for key, bad in (
            ("id", "Not Kebab"), ("base", "16px"), ("scale", 3.0), ("eyebrow", "shouting"),
            ("heading", '"Georgia"'),
        ):
            with self.subTest(field=key):
                with self.assertRaises(ValueError):
                    TypePreset(**{**values, key: bad})

    def test_presets_name_installed_fonts_only_and_no_files(self):
        for preset in TYPE_PRESETS.values():
            for stack in (preset.heading, preset.body, preset.mono, preset.display):
                self.assertNotIn("url(", stack)
                self.assertNotIn("@", stack)


class ScaleTests(unittest.TestCase):
    def test_scale_runs_from_minus_two_to_five_with_clamp(self):
        css = typography_css("editorial-serif", scope=SCOPE)
        for step in ("--step--2", "--step--1", "--step-0", "--step-1", "--step-2", "--step-3",
                     "--step-4", "--step-5"):
            self.assertRegex(css, re.escape(step + ": clamp(") + r"[^;]+;")

    def test_scale_is_monotonic_at_wide_and_narrow_widths(self):
        css = typography_css("geometric-sans", scope=SCOPE)
        values = {}
        for step, low, mid_a, mid_sign, mid_b, high in re.findall(
            r"--step-(-?\d+): clamp\(([\d.]+)rem, (-?[\d.]+)rem ([+-]) ([\d.]+)vw, ([\d.]+)rem\);", css
        ):
            slope = float(mid_b) * (1 if mid_sign == "+" else -1)

            def at(viewport, a=float(mid_a), s=slope, lo=float(low), hi=float(high)):
                size = a * 16 + s * viewport / 100
                return max(lo * 16, min(hi * 16, size))

            values[int(step)] = (at(320), at(1240))
        steps = sorted(values)
        self.assertEqual(steps[0], -2)
        self.assertGreaterEqual(steps[-1], 5)
        for first, second in zip(steps, steps[1:]):
            self.assertLess(values[first][0], values[second][0])
            self.assertLess(values[first][1], values[second][1])
        base = float(TYPE_PRESETS["geometric-sans"].base[:-3]) * 16
        self.assertAlmostEqual(values[0][1], base, places=1)


class CssTests(unittest.TestCase):
    def test_every_preset_sets_the_variables_and_stays_offline(self):
        required = (
            "--font-heading:", "--font-body:", "--font-mono:", "--font-display:",
            "--report-serif:", "--editorial-serif:", "--edition-serif:", "--commerce-serif:",
            "--public-serif:", "--fieldwork-reading-face:", "--book-serif:",
            "--report-mono:", "--workspace-mono:", "--step-0:", "--step-5:", "--measure:",
        )
        for preset_id in TYPE_PRESETS:
            css = typography_css(preset_id, scope=SCOPE)
            with self.subTest(preset=preset_id):
                for token in required:
                    self.assertIn(token, css)
                for forbidden in ("url(", "@import", "@font-face", "http:", "https:", "//"):
                    self.assertNotIn(forbidden, css)
                self.assertIn("text-wrap: balance", css)
                self.assertIn("text-wrap: pretty", css)
                self.assertIn("font-kerning: normal", css)
                self.assertIn("hanging-punctuation", css)
                self.assertIn("font-variant-numeric", css)
                self.assertEqual(css.count("{"), css.count("}"))

    def test_every_rule_descends_from_the_scope(self):
        css = typography_css("humanist-sans", scope=SCOPE)
        depth = 0
        for line in css.splitlines():
            stripped = line.strip()
            if depth == 0 and stripped.endswith("{") and not stripped.startswith(("@", "/*")):
                self.assertIn(SCOPE, stripped, stripped)
            depth += line.count("{") - line.count("}")

    def test_root_scope_is_the_default(self):
        css = typography_css("system-neutral")
        self.assertIn(":root {", css)
        self.assertIn(":root :where(body)", css)

    def test_unknown_preset_names_the_known_ones(self):
        with self.assertRaises(ValueError) as caught:
            typography_css("nope")
        self.assertIn("editorial-serif", str(caught.exception))
        self.assertIn("from-design", str(caught.exception))

    def test_roles_css_is_appended(self):
        from template_typography_roles import role_css

        css = typography_css("editorial-serif", scope=SCOPE)
        roles = role_css(TYPE_PRESETS["editorial-serif"], scope=SCOPE)
        if roles.strip():
            self.assertIn(roles.strip(), css)

    def test_headings_are_not_letter_spaced_in_arabic_script_or_other_uncased_scripts(self):
        css = typography_css("luxury-didone", scope=SCOPE)
        safety = css[css.index("Scripts that are not cased"):]
        for code in ("fa", "ar", "ur", "he", "hi", "ja", "zh", "ko", "th"):
            self.assertIn(":lang(%s)" % code, safety)
        for declaration in ("letter-spacing: 0", "text-transform: none", "font-variant-caps: normal",
                            "font-style: normal"):
            self.assertIn(declaration, safety)
        # The safety block closes the stylesheet so it wins over the role CSS before it.
        self.assertGreater(css.index("Scripts that are not cased"), css.index("--step-0:"))
        self.assertIn(":not(#uipro-script)", safety)

    def test_each_script_gets_fallback_fonts_behind_the_latin_stack(self):
        css = typography_css("editorial-serif", scope=SCOPE)
        arabic = re.search(r":lang\(fa\)[^{]*\{([^}]*)\}", css).group(1)
        self.assertRegex(arabic, r"--font-body: [^;]*\"Sitka Text\"[^;]*\"Geeza Pro\"[^;]*serif;")
        sans = typography_css("geometric-sans", scope=SCOPE)
        arabic_sans = re.search(r":lang\(fa\)[^{]*\{([^}]*)\}", sans).group(1)
        self.assertRegex(arabic_sans, r"--font-heading: [^;]*\"Avenir Next\"[^;]*\"Tahoma\"[^;]*sans-serif;")
        for pattern in (r":lang\(ja\)", r":lang\(zh\)", r":lang\(ko\)", r":lang\(he\)", r":lang\(hi\)",
                        r":lang\(th\)", r":lang\(ru\)", r":lang\(el\)"):
            self.assertRegex(css, pattern)
        self.assertIn('"Yu Gothic UI"', typography_css("grotesk-display", scope=SCOPE))
        self.assertIn('"SimSun"', css)
        self.assertIn('"Apple Myungjo"', css)
        self.assertIn('"PingFang SC"', sans)
        self.assertIn('"Apple SD Gothic Neo"', sans)

    def test_arabic_script_gets_more_leading(self):
        css = typography_css("grotesk-display", scope=SCOPE)
        safety = css[css.index("Scripts that are not cased"):]
        match = re.search(r":lang\(fa\)[^{]*\):is\(p, li, dd, blockquote, figcaption\):not\(#uipro-script\) \{\s*"
                          r"line-height: ([\d.]+);", safety)
        self.assertIsNotNone(match)
        self.assertGreaterEqual(float(match.group(1)), 1.8)

    def test_prose_measure_and_hyphenation_stay_inside_articles(self):
        css = typography_css("classic-book", scope=SCOPE)
        self.assertRegex(css, r"article > p[^{]*\{\s*max-inline-size: var\(--measure\);")
        hyphen = re.search(r"([^{}]*)\{\s*hyphens: auto;", css).group(1)
        self.assertIn("article p", hyphen)
        self.assertIn(":lang(en)", hyphen)
        self.assertNotIn("h1", hyphen)


class StackTests(unittest.TestCase):
    def test_every_library_font_maps_to_a_stack_of_its_class(self):
        fonts = library_fonts()
        self.assertGreaterEqual(len(fonts), 80)
        for family in fonts:
            stack = stack_for_font(family)
            with self.subTest(font=family):
                self.assertTrue(stack.startswith('"%s", ' % family), stack)
                self.assertEqual(generic_of(stack), expected_generic(family), stack)
                self.assertGreaterEqual(stack.count(","), 3)
                self.assertNotIn("url(", stack)
                self.assertEqual(len(re.findall(r'"([^"]+)"', stack)),
                                 len({name.lower() for name in re.findall(r'"([^"]+)"', stack)}))

    def test_classes_separate_the_pairings_the_library_relies_on(self):
        self.assertEqual(typography.font_class("Playfair Display"), "didone")
        self.assertEqual(typography.font_class("Inter"), "neutral")
        self.assertEqual(typography.font_class("Montserrat"), "geometric")
        self.assertEqual(typography.font_class("Fira Code"), "mono")
        self.assertEqual(typography.font_class("Bebas Neue"), "condensed_display")
        self.assertEqual(typography.font_class("Lora"), "book")
        self.assertEqual(typography.font_class("Great Vibes"), "script")
        self.assertIn('"Bodoni 72"', stack_for_font("Playfair Display"))
        self.assertIn('"Segoe UI"', stack_for_font("Inter"))

    def test_unknown_and_empty_families_get_a_sensible_default(self):
        self.assertTrue(stack_for_font("Totally Made Up Sans").endswith("sans-serif"))
        self.assertTrue(stack_for_font("Totally Made Up Serif").endswith("serif"))
        self.assertTrue(stack_for_font("Made Up Mono").endswith("monospace"))
        self.assertTrue(stack_for_font("Made Up Condensed").startswith('"Made Up Condensed", "Bahnschrift'))
        self.assertTrue(stack_for_font("").endswith("sans-serif"))
        self.assertTrue(stack_for_font(None).endswith("sans-serif"))

    def test_a_hostile_family_name_cannot_break_out_of_the_stack(self):
        stack = stack_for_font('Evil"; } body { display: none; /*')
        for char in ("{", "}", ";", "/", "*", chr(92)):
            self.assertNotIn(char, stack)
        self.assertEqual(stack.count('"') % 2, 0)

    def test_non_latin_families_keep_their_script_fonts(self):
        self.assertIn('"Yu Gothic UI"', stack_for_font("Noto Sans JP"))
        self.assertIn('"PingFang SC"', stack_for_font("Noto Sans SC"))
        self.assertIn('"Malgun Gothic"', stack_for_font("Noto Sans KR"))
        self.assertTrue(stack_for_font("Noto Serif JP").endswith("serif"))
        self.assertTrue(stack_for_font("Noto Serif TC").endswith("serif"))
        self.assertIn('"Geeza Pro"', stack_for_font("Noto Sans Arabic"))
        self.assertIn('"Arial Hebrew"', stack_for_font("Noto Sans Hebrew"))


class FromDesignTests(unittest.TestCase):
    def test_design_typography_css_on_a_generated_design(self):
        from design_system import generate_design_system

        design = generate_design_system("luxury skincare brand", "Test")["design_system"]
        heading = design["typography"]["heading"]
        body = design["typography"]["body"]
        css = design_typography_css(design, scope=SCOPE)
        self.assertIn('--font-heading: %s;' % stack_for_font(heading), css)
        self.assertIn('--font-body: %s;' % stack_for_font(body), css)
        self.assertIn("--font-mono:", css)
        self.assertIn("--step-5:", css)
        self.assertIn("text-wrap: balance", css)
        for forbidden in ("url(", "@import", "@font-face", "googleapis"):
            self.assertNotIn(forbidden, css)
        self.assertEqual(css, typography_css("from-design", scope=SCOPE, design=design))

    def test_design_typography_follows_the_heading_class(self):
        didone = design_typography_css({"typography": {"heading": "Playfair Display", "body": "Inter"}},
                                       scope=SCOPE)
        grotesk = design_typography_css({"typography": {"heading": "Space Grotesk", "body": "Inter"}},
                                        scope=SCOPE)
        self.assertIn("--type-weight-heading: 400;", didone)
        self.assertIn("--type-weight-heading: 700;", grotesk)
        self.assertNotEqual(didone, grotesk)

    def test_mono_pick_becomes_the_mono_stack(self):
        css = design_typography_css({"typography": {"heading": "Space Grotesk", "body": "JetBrains Mono"}},
                                    scope=SCOPE)
        self.assertIn('--font-mono: "JetBrains Mono", ', css)

    def test_a_hostile_family_name_cannot_leave_the_comment_or_the_style_element(self):
        for name in ("Evil */ body{display:none} /*", "A</style><script>alert(1)</script>"):
            for fonts in ({"heading": name, "body": "Inter"}, {"heading": "Inter", "body": name}):
                with self.subTest(fonts=fonts):
                    css = design_typography_css({"typography": fonts})
                    self.assertNotIn("<", css)
                    self.assertNotIn("display:none", css)
                    self.assertEqual(css.count("/*"), css.count("*/"))
                    self.assertTrue(css.startswith("/* Typography preset: From design: "), css[:80])

    def test_from_design_needs_a_design(self):
        with self.assertRaises(ValueError):
            typography_css("from-design")
        with self.assertRaises(ValueError):
            design_typography_css({})

    def test_every_library_pairing_generates_css(self):
        with DATA.open(encoding="utf-8", newline="") as handle:
            rows = list(csv.DictReader(handle))
        self.assertGreaterEqual(len(rows), 70)
        for row in rows:
            design = {"typography": {"heading": row["Heading Font"], "body": row["Body Font"]}}
            css = design_typography_css(design, scope=SCOPE)
            with self.subTest(pairing=row["Font Pairing Name"]):
                self.assertIn("--font-heading:", css)
                self.assertEqual(css.count("{"), css.count("}"))


if __name__ == "__main__":
    unittest.main()
