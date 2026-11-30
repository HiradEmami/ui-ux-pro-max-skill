import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from site_dashboard_projects import DashboardProjects
from render_site import export_site
from site_presets import site_preset_options


class DashboardProjectTests(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.store = DashboardProjects(self.root / "dashboard")

    def _read(self, project, slug=None):
        asset = "index.html" if slug is None else f"pages/{slug}/index.html"
        return self.store.asset(project["id"], project["version"], asset).read_text(encoding="utf-8")

    def test_operations_preset_uses_shared_data_and_immutable_local_versions(self):
        project = self.store.create({"name": "میزنو", "language": "fa-IR", "preset": "operations-dashboard"})
        slugs = [page["slug"] for page in project["pages"]]
        self.assertEqual(slugs, ["overview", "weekly-report", "risks", "dependencies", "deliveries", "costs"])
        self.assertIn('lang="fa-IR" dir="rtl"', self._read(project, "overview"))
        self.assertIn('data-presentation-width="reading"', self._read(project, "weekly-report"))
        self.assertIn("ریسک‌های باز", self._read(project, "risks"))
        self.assertIn("ورودی‌های موردنیاز", self._read(project, "dependencies"))
        self.assertIn("هزینه به تفکیک حوزه", self._read(project, "costs"))
        self.assertIn("۱۲٬۴۰۰ دلار", self._read(project, "costs"))
        scoped = self.store.fields(project["id"], "content", path=["data", "costs"])
        self.assertIn(["data", "costs", "actual"], [field["path"] for field in scoped["fields"]])

        deadline = ["data", "delivery", "deadline"]
        fields = self.store.fields(project["id"], "content", limit=100)["fields"]
        self.assertIn(deadline, [field["path"] for field in fields])
        changes = [{"document": "content", "path": deadline, "value": "دوشنبه ساعت ۹"}]
        request = {"revision": project["revision"], "changes": changes}
        review = self.store.preview(project["id"], request)
        self.assertEqual(review["changed_pages"], ["deliveries", "dependencies", "risks", "weekly-report"])
        self.assertEqual(self.store.get(project["id"])["revision"], project["revision"])
        self.assertIn("پنج‌شنبه ساعت ۱۴", self._read(project, "deliveries"))

        candidate = {"id": project["id"], "version": review["candidate_revision"]}
        self.assertIn("دوشنبه ساعت ۹", self._read(candidate, "deliveries"))
        activated = self.store.activate(project["id"], {"review_id": review["review_id"]})
        self.assertEqual(activated["previous_revision"], project["version"])
        self.assertEqual(activated["preview_url"], review["preview_url"])
        with self.assertRaisesRegex(ValueError, "revision has changed"):
            self.store.preview(project["id"], request)
        restored = self.store.rollback(project["id"], {"revision": activated["revision"]})
        self.assertEqual(restored["version"], project["version"])
        self.assertNotEqual(restored["revision"], project["revision"])
        costs = self.store.preview(project["id"], {"revision": restored["revision"], "changes": [
            {"document": "content", "path": ["data", "costs", "actual"], "value": "۱۳٬۰۰۰ دلار"},
        ]})
        self.assertEqual(costs["changed_pages"], ["costs"])

    def test_customize_page_selection_layout_and_theme_before_activation(self):
        project = self.store.create({"name": "Crew", "language": "en", "preset": "operations-dashboard",
                                     "templates": ["delivery-receipt", "dashboard", "landing"]})
        self.assertEqual([page["slug"] for page in project["pages"]], ["deliveries", "overview", "landing"])
        request = {"revision": project["revision"], "changes": [
            {"document": "config", "path": ["layout", "navigation"], "value": "right"},
            {"document": "config", "path": ["layout", "left_panel"], "value": "hidden"},
            {"document": "config", "path": ["presentation", "density"], "value": "compact"},
            {"document": "config", "path": ["brand_colors", 0], "value": "#006A45"},
            {"document": "config", "path": ["themes", "default"], "value": "dark"},
        ]}
        draft = self.store.preview(project["id"], request)
        candidate = {"id": project["id"], "version": draft["candidate_revision"]}
        self.assertIn('data-position="right"', self._read(candidate, "overview"))
        self.assertIn('data-presentation-density="compact"', self._read(candidate, "overview"))
        self.assertIn('data-position="top"', self._read(project, "overview"))
        with self.assertRaises(ValueError):
            self.store.create({"name": "Invalid", "language": "en", "templates": ["landing", "landing"]})

    def test_operation_costs_distinguish_missing_zero_and_negative_money(self):
        options = site_preset_options("operations-dashboard")
        options["data"]["costs"] = {
            "budget": None,
            "actual": {"type": "money", "currency": "USD", "value": "0"},
            "forecast": {"type": "money", "currency": "USD", "value": "-25"},
        }
        site = self.root / "comparison"
        export_site("operations dashboard", site, **options)
        overview = (site / "pages/overview/index.html").read_text(encoding="utf-8")
        costs = (site / "pages/costs/index.html").read_text(encoding="utf-8")
        self.assertLess(overview.index('id="dashboard-attention"'), overview.index('id="dashboard-reports"'))
        self.assertIn('href="../risks/index.html" data-preset-nav-link>Slow export', overview)
        self.assertIn('data-metric-missing>Not reported</span>', costs)
        self.assertIn('data-raw-value="0" data-currency="USD">0 USD', costs)
        self.assertIn('data-raw-value="-25" data-currency="USD">-25 USD', costs)
        self.assertIn('href="#template-section-2">Review cost lines', costs)

    def test_local_import_preserves_sources_and_separates_project_assets(self):
        data = self.root / "existing-data"
        data.mkdir()
        config = {"brief": "Product home page", "brand": {"name": "Existing brand"},
                  "pages": [{"template": "landing", "slug": "homepage"}]}
        documents = {"config.json": config, "content.json": {"pages": {}}}
        for filename, value in documents.items():
            (data / filename).write_text(json.dumps(value), encoding="utf-8")
        imported = self.store.import_data(data)
        self.assertEqual(imported["name"], "Existing brand")
        second = self.store.create({"name": "Another project", "language": "en", "templates": ["landing"]})
        self.assertEqual(len(self.store.list_projects()), 2)
        self.assertNotEqual(imported["id"], second["id"])
        with self.assertRaises((OSError, ValueError)):
            self.store.asset(second["id"], imported["version"], "index.html")
        with self.assertRaises(FileNotFoundError):
            self.store.asset(imported["id"], imported["version"], "../data/config.json")
        for filename, expected in documents.items():
            self.assertEqual(json.loads((data / filename).read_text(encoding="utf-8")), expected)

    def test_preset_renders_from_normal_site_cli(self):
        script = Path(__file__).resolve().parents[1] / "render_site.py"
        destination = self.root / "standalone"
        result = subprocess.run(
            [sys.executable, "-B", str(script), "--preset", "operations-dashboard", "--language", "fa",
             "--output-dir", str(destination)],
            capture_output=True, text=True, encoding="utf-8",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        for slug in ("overview", "weekly-report", "risks", "dependencies", "deliveries", "costs"):
            self.assertTrue((destination / "pages" / slug / "index.html").is_file())


if __name__ == "__main__":
    unittest.main()
