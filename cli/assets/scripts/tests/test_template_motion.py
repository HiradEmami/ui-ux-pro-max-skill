"""Regression coverage for shared output and data-driven template motion."""

from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from render_page import render_page
from render_site import export_site


class TemplateMotionTests(unittest.TestCase):
    def test_optional_behaviors_load_only_on_the_page_that_needs_them(self):
        feedback = {
            "title": "Delivery status",
            "activity_label": "Delivery in progress",
            "messages": {"saving": "Saving", "saved": "Saved"},
        }
        presets = {
            "save": {"title": "Bookmark this page"},
            "return": {"title": "Page navigation", "floating": True},
            "delivery": feedback,
        }
        definitions = [{"key": key, "preset": kind} for key, kind in (
            ("save", "saved-page"), ("return", "back-to-top"), ("delivery", "motion-feedback"),
        )]
        with TemporaryDirectory() as directory:
            root = export_site("Project workspace", Path(directory) / "site", pages=[
                {"template": "landing", "slug": "work", "content": {"presets": presets},
                 "presentation": {"presets": definitions}},
                {"template": "landing", "slug": "other"},
            ], layout={"left_panel": "collapsible", "compact_panels": True, "animation": True}).parent
            styles = (root / "assets/interaction.css").read_text(encoding="utf-8")
            work = (root / "pages/work/index.html").read_text(encoding="utf-8")
            other = (root / "pages/other/index.html").read_text(encoding="utf-8")
            self.assertIn("prefers-reduced-motion: no-preference", styles)
            for asset in ("motion-saved-page.js", "motion-back-to-top.js", "motion-feedback.js"):
                self.assertTrue((root / "assets" / asset).is_file(), asset)
                self.assertIn(f"../../assets/{asset}", work)
                self.assertNotIn(asset, other)
            self.assertIn('href="#template-page-top"', work)
            self.assertIn('aria-pressed="false"', work)
            self.assertIn('<aside class="site-layout-left-panel" aria-label="On this page"><details>', work)

    def test_standalone_keeps_basic_navigation_script_free(self):
        source = render_page(
            "Project site", "landing", presentation={"presets": [{"key": "up", "preset": "back-to-top"}]},
            content={"presets": {"up": {"title": "Page navigation"}}},
        )
        self.assertIn('href="#template-page-top"', source)
        self.assertNotIn("<script>", source)
        self.assertIn("uipro-motion-emphasis", source)

    def test_mounted_and_offline_maintenance_have_effective_countdown_paths(self):
        options = {"base_path": "/site", "recovery_estimate": "Late afternoon",
                   "recovery_deadline": "2080-05-02T16:30:20+02:00"}
        with TemporaryDirectory() as directory:
            pages = [{"template": "landing"}]
            root = export_site("Company", Path(directory) / "output", pages=pages, maintenance=options).parent
            mounted = (root / "maintenance.html").read_text(encoding="utf-8")
            offline = (root / "maintenance-preview.html").read_text(encoding="utf-8")
            self.assertIn('src="/site/assets/maintenance-countdown.js"', mounted)
            self.assertIn('src="assets/maintenance-countdown.js"', offline)
            self.assertIn('<time datetime="2080-05-02T16:30:20+02:00">', offline)
            self.assertTrue((root / "assets/maintenance-countdown.js").is_file())
            with self.assertRaisesRegex(ValueError, "ISO timestamp with a timezone"):
                export_site("Company", Path(directory) / "invalid", pages=pages,
                            maintenance={"recovery_deadline": "2080-05-02T16:30:20"})


if __name__ == "__main__":
    unittest.main()
