"""Regression coverage for opt-in light and dark site palettes."""

import json
from pathlib import Path
import re
import sys
import tempfile
import unittest


SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))

from render_page import library_index
from render_site import export_site, load_site_plan
from site_theme import apply_site_theme


BRIEF = "operations dashboard"


def palette_rules(css, mode):
    return {
        block for block in re.findall(r"\{([^{}]*)\}", css)
        if f"color-scheme: {mode};" in block
    }


class SiteDualThemeTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.site = self.root / "site"

    def text(self, relative):
        return (self.site / relative).read_text(encoding="utf-8")

    def files(self):
        return {
            file.relative_to(self.site): file.read_bytes()
            for file in self.site.rglob("*") if file.is_file()
        }

    def assert_palette(self, css, mode, primary, background):
        rules = palette_rules(css, mode)
        self.assertTrue(rules, f"Expected {mode} palette")
        for rule in rules:
            self.assertIn(f"--color-primary: {primary};", rule)
            self.assertIn(f"--color-background: {background};", rule)

    def test_json_plan_resolves_separate_page_palettes(self):
        pages = [
            {"template": "dashboard"},
            {"template": "landing", "themes": {
                "light": {"brand_colors": ["#7C3AED"]},
                "dark": {"brand_colors": ["#0E7490"]},
            }},
            {"template": "content", "themes": {"dark": {"brand_colors": ["#38BDF8"]}}},
        ]
        plan = self.root / "plan.json"
        plan.write_text(json.dumps({
            "pages": pages,
            "themes": {"default": "system", "light": {"brand_colors": ["#0F6B56"]}},
        }), encoding="utf-8")
        export_site(BRIEF, self.site, brand_colors=["#2563EB"], **load_site_plan(plan))

        shared = self.text("assets/theme.css")
        self.assert_palette(shared, "light", "#0F6B56", "#F8FAFC")
        self.assert_palette(shared, "dark", "#2563EB", "#020617")
        self.assertIn("prefers-color-scheme", shared)
        self.assertNotIn("--color-primary:", self.text("assets/base.css"))
        self.assertNotIn("--color-primary:", self.text("pages/dashboard/page.css"))
        landing = self.text("pages/landing/page.css")
        self.assert_palette(landing, "light", "#7C3AED", "#F8FAFC")
        self.assert_palette(landing, "dark", "#0E7490", "#020617")
        content = self.text("pages/content/page.css")
        self.assertFalse(palette_rules(content, "light"))
        self.assert_palette(content, "dark", "#38BDF8", "#020617")

    def test_all_templates_share_one_prepaint_switch_and_one_theme(self):
        entries = library_index()
        export_site(BRIEF, self.site, themes={"default": "dark"}, brand_colors=["#0F6B56"])

        self.assertEqual([self.site / "assets/theme-switch.js"], list(self.site.rglob("theme-switch.js")))
        self.assertEqual([self.site / "assets/theme.css"], list(self.site.rglob("theme.css")))
        for document, prefix in [
            ("index.html", ""),
            *((f"pages/{entry['key']}/index.html", "../../") for entry in entries),
        ]:
            with self.subTest(document=document):
                html = self.text(document)
                script = f'<script src="{prefix}assets/theme-switch.js">'
                stylesheet = f'href="{prefix}assets/theme.css"'
                self.assertLess(html.index(script), html.index(stylesheet))
                self.assertIn("data-theme-choice", html)

    def test_page_only_overrides_enable_switch_on_the_site(self):
        export_site(BRIEF, self.site, pages=[
            {"template": "dashboard", "themes": {"dark": {"brand_colors": ["#0E7490"]}}},
            {"template": "landing"},
        ])
        for document in ("index.html", "pages/dashboard/index.html", "pages/landing/index.html"):
            self.assertIn("data-theme-choice", self.text(document))
        self.assert_palette(self.text("pages/dashboard/page.css"), "dark", "#0E7490", "#020617")
        self.assertNotIn("--color-primary:", self.text("pages/landing/page.css"))

    def test_legacy_palette_has_no_switch_or_dark_palette(self):
        export_site(BRIEF, self.site, pages=[{"template": "dashboard"}], brand_colors=["#0F6B56"])
        self.assertFalse((self.site / "assets/theme-switch.js").exists())
        self.assertNotIn("data-theme-choice", self.text("index.html"))
        self.assertNotIn("data-theme-choice", self.text("pages/dashboard/index.html"))
        shared = self.text("assets/theme.css")
        self.assert_palette(shared, "light", "#0F6B56", "#F8FAFC")
        self.assertFalse(palette_rules(shared, "dark"))

    def test_retheme_only_updates_the_selected_shared_mode(self):
        export_site(BRIEF, self.site, brand_colors=["#0F6B56"], themes={}, pages=[
            {"template": "dashboard"},
            {"template": "landing", "themes": {"dark": {"brand_colors": ["#0E7490"]}}},
        ])
        before = self.files()
        apply_site_theme(self.site, palette_mode="dark", brand_colors=["#0f6b56"])
        self.assertEqual(before, self.files())
        previous_light = palette_rules(self.text("assets/theme.css"), "light")
        apply_site_theme(self.site, palette_mode="dark", brand_colors=["#38BDF8"])
        after = self.files()
        self.assertEqual(before.keys(), after.keys())
        self.assertEqual({Path("assets/theme.css")}, {path for path in before if before[path] != after[path]})
        shared = self.text("assets/theme.css")
        self.assertEqual(previous_light, palette_rules(shared, "light"))
        dark_rules = palette_rules(shared, "dark")
        self.assertTrue(dark_rules)
        for rule in dark_rules:
            self.assertIn("--color-primary: #38BDF8;", rule)
        self.assert_palette(self.text("pages/landing/page.css"), "dark", "#0E7490", "#020617")

        with self.assertRaises(ValueError):
            apply_site_theme(self.site, palette_mode="light", brand_colors=["invalid"])
        self.assertEqual(after, self.files())

    def test_invalid_themes_leave_no_site(self):
        for configuration in (
            {"themes": {"default": "auto"}},
            {"themes": {"light": {"brand_colors": "#2563EB"}}},
            {"themes": {"dark": {"brand_colors": ["#xyz"]}}},
            {"themes": {"dark": {"palette_id": "missing-palette"}}},
            {"themes": {"spring": {}}},
            {"pages": [{"template": "dashboard", "themes": {"default": "dark"}}]},
        ):
            with self.subTest(configuration=configuration):
                options = {"pages": [{"template": "dashboard"}], **configuration}
                with self.assertRaises(ValueError):
                    export_site(BRIEF, self.site, **options)
                self.assertFalse(self.site.exists())


if __name__ == "__main__":
    unittest.main()
