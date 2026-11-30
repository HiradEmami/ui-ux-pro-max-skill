"""CLI regression tests for the three editable HTML templates."""

from html import escape
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "render_page.py"
BRIEF = "operations dashboard"
PALETTE_B = ("--brand-color", "#2563EB", "--palette-mode", "light", "--palette-id", "generated-deeper")
UNSAFE_TEXT = "<script>alert(1)</script> & sample"


class RenderPageTests(unittest.TestCase):
    def render(self, layout, path, *options):
        return subprocess.run(
            [sys.executable, "-B", str(SCRIPT), BRIEF, "--layout", layout,
             "--output", str(path), *map(str, options)],
            capture_output=True, encoding="utf-8", check=False,
        )

    def assert_rendered(self, result, path):
        self.assertEqual(result.returncode, 0, result.stderr)
        return path.read_text(encoding="utf-8")

    def test_all_layouts_accept_content_and_the_same_selected_palette(self):
        base = {"title": UNSAFE_TEXT, "description": "A preview for the team."}
        content_by_layout = {
            "dashboard": {
                **base, "action": "Open reports", "metrics": [{"label": "Published weekly", "value": 17}],
                "reports": [{"name": "Retention results", "owner": "Reporting", "status": "Ready"}],
            },
            "landing": {
                **base, "action": "See the workflow",
                "features": [{"title": "Faster reviews", "description": "Bring the status into one view."}],
            },
            "content": {
                **base, "featured": {"title": "Monthly research", "description": "The featured summary."},
                "articles": [{"title": "Roadmap notes", "description": "The first article."}],
            },
        }
        expected = {
            "dashboard": ("Open reports", "Published weekly", "Retention results"),
            "landing": ("See the workflow", "Faster reviews"),
            "content": ("Monthly research", "Roadmap notes"),
        }
        with TemporaryDirectory() as directory:
            root = Path(directory)
            for layout, payload in content_by_layout.items():
                with self.subTest(layout=layout):
                    source = root / (layout + ".json")
                    target = root / (layout + ".html")
                    source.write_text(json.dumps(payload), encoding="utf-8")
                    html = self.assert_rendered(self.render(layout, target, "--content", source, *PALETTE_B), target)
                    self.assertRegex(html, r"--color-primary:\s*#1249C2\b")
                    self.assertIn(escape(UNSAFE_TEXT), html)
                    self.assertNotIn("<script>alert(1)</script>", html)
                    self.assertNotIn('<base href="about:srcdoc">', html)
                    for text in expected[layout]:
                        self.assertIn(text, html)

    def test_each_bundled_example_renders_and_rtl_sets_direction(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            for layout in ("dashboard", "landing", "content"):
                with self.subTest(layout=layout):
                    target = root / (layout + ".html")
                    html = self.assert_rendered(self.render(layout, target, "--rtl"), target)
                    self.assertRegex(html, r'<html\b[^>]*\bdir="rtl"')
                    self.assertRegex(html, r"[\u0600-\u06ff]")
                    if layout == "content":
                        self.assertIn('href="#content-group-2"', html)
                        self.assertIn('id="content-group-2"', html)

    def test_invalid_content_is_rejected_before_output(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "invalid.json"
            output = root / "landing.html"
            for text in ("{", '{"title":42}', "null"):
                with self.subTest(text=text):
                    source.write_text(text, encoding="utf-8")
                    result = self.render("landing", output, "--content", source)
                    self.assertNotEqual(result.returncode, 0)
                    self.assertTrue(result.stderr.strip())
                    self.assertFalse(output.exists())

    def test_existing_output_requires_force(self):
        with TemporaryDirectory() as directory:
            output = Path(directory) / "landing.html"
            original = b"keep this content"
            output.write_bytes(original)
            result = self.render("landing", output)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(output.read_bytes(), original)
            html = self.assert_rendered(self.render("landing", output, "--force"), output)
            self.assertIn("<main", html)


if __name__ == "__main__":
    unittest.main()
