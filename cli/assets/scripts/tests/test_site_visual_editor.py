"""Verify visual edits through the real local source, render and version workflow."""

from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from site_dashboard_projects import DashboardProjects


class VisualEditorTests(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.store = DashboardProjects(Path(temporary.name) / "work")
        self.project = self.store.create(
            {"name": "میزنو", "language": "fa-IR", "preset": "operations-dashboard"},
        )
        self.project_id = self.project["id"]

    def overview_html(self, version):
        return self.store.asset(self.project_id, version, "pages/overview/index.html").read_text(encoding="utf-8")

    def test_stage_text_width_and_order_then_activate_remove_and_restore(self):
        base = self.project
        original = self.overview_html(base["version"])
        settings = self.store.visual(self.project_id, base["version"], "overview")
        fields = {tuple(field["path"]): field for field in settings["fields"]}
        self.assertEqual(fields["pages", "overview", "title"]["value"], "نمای کلی")
        self.assertEqual(fields["pages", "overview", "title"]["type"], "string")
        self.assertGreater(len(settings["component_kinds"]), 40)

        items = [
            {"op": "add", "page": "overview", "key": "profile", "preset": "about",
             "content": {"title": "معرفی", "name": "تیم میزنو", "bio": "کار روی پروژهٔ آزمایشی"}},
            {"op": "add", "page": "overview", "key": "questions", "preset": "faq",
             "content": {"title": "سؤال‌ها", "items": [{"question": "کجا؟", "answer": "در همین پروژه"}]}},
            {"op": "resize", "page": "overview", "key": "profile", "width": "half"},
            {"op": "reorder", "page": "overview", "key": "questions", "before": "profile"},
        ]
        changes = [
            {"document": "content", "path": ["pages", "overview", "title"], "value": "نمای کلی جدید"},
            {"document": "content", "path": ["pages", "overview", "presets", "profile", "title"], "value": "تیم ما"},
        ]
        draft = self.store.visual_preview(self.project_id, {"revision": base["revision"], "changes": changes,
                                                           "elements": items})
        content_version = draft["candidate_revision"]
        self.assertIn("overview", draft["changed_pages"])
        self.assertEqual(self.overview_html(base["version"]), original)
        self.assertEqual(self.store.get(self.project_id)["revision"], base["revision"])
        generated = self.overview_html(content_version)
        self.assertIn("نمای کلی جدید", generated)
        self.assertIn("تیم ما", generated)
        self.assertIn('data-preset-width="half"', generated)
        self.assertLess(generated.index('id="template-section-questions"'), generated.index('id="template-section-profile"'))
        elements = self.store.visual(self.project_id, content_version, "overview")["elements"]
        self.assertEqual([(item["key"], item["width"]) for item in elements],
                         [("questions", "full"), ("profile", "half")])

        active = self.store.activate(self.project_id, {"review_id": draft["review_id"]})
        removal = self.store.visual_preview(self.project_id, {"revision": active["revision"], "changes": [],
            "elements": [{"op": "remove", "page": "overview", "key": "questions"}]})
        self.assertNotIn('id="template-section-questions"', self.overview_html(removal["candidate_revision"]))
        with self.assertRaisesRegex(ValueError, "revision has changed"):
            self.store.visual_preview(self.project_id, {"revision": base["revision"], "changes": changes,
                                                       "elements": []})
        restored = self.store.rollback(self.project_id, {"revision": active["revision"]})
        self.assertEqual(restored["version"], base["version"])
        self.assertEqual(self.overview_html(restored["version"]), original)

    def test_shared_values_are_bound_to_related_pages_and_invalid_operations_leave_active(self):
        base = self.project
        report = self.store.visual(self.project_id, base["version"], "weekly-report")
        self.assertTrue(any(field["path"] == ["data", "delivery", "deadline"] for field in report["fields"]))
        costs = self.store.visual(self.project_id, base["version"], "costs")
        self.assertFalse(any(field["path"] == ["data", "delivery", "deadline"] for field in costs["fields"]))

        with self.assertRaises(ValueError):
            self.store.visual_preview(self.project_id, {"revision": base["revision"], "changes": [
                {"document": "content", "path": ["pages", "overview", "title"], "value": "نباید فعال شود"},
            ], "elements": [{"op": "remove", "page": "overview", "key": "missing"}]})
        self.assertEqual(self.store.get(self.project_id)["version"], base["version"])

        draft = self.store.visual_preview(self.project_id, {"revision": base["revision"], "changes": [
            {"document": "content", "path": ["data", "delivery", "deadline"], "value": "دوشنبه ساعت ۹"},
        ], "elements": []})
        self.assertEqual(draft["changed_pages"], ["deliveries", "dependencies", "risks", "weekly-report"])
        self.assertEqual(self.store.get(self.project_id)["version"], base["version"])

    def test_scope_toggle_rejoins_page_override_only_after_activation(self):
        page, other = "weekly-report", "deliveries"
        path = ["data", "delivery", "deadline"]
        new_text = "دوشنبه ساعت ۹"

        def field(version, slug):
            fields = self.store.visual(self.project_id, version, slug)["fields"]
            return next(item for item in fields if item["path"] == path)

        def request(revision, scope):
            return {"revision": revision, "elements": [], "changes": [
                {"document": "content", "path": path, "value": new_text, "scope": scope, "page": page},
            ]}

        original = field(self.project["version"], page)
        self.assertTrue(original["shared"])
        self.assertFalse(original["has_override"])
        self.assertEqual(original["value"], "پنج‌شنبه ساعت ۱۴")
        local = self.store.visual_preview(self.project_id, request(self.project["revision"], "page"))
        self.assertEqual(local["changed_pages"], [page])
        self.assertEqual(self.store.get(self.project_id)["version"], self.project["version"])
        self.assertEqual(field(local["candidate_revision"], other)["value"], original["value"])
        active = self.store.activate(self.project_id, {"review_id": local["review_id"]})
        private = field(active["version"], page)
        self.assertTrue(private["has_override"])
        self.assertEqual(private["value"], new_text)
        self.assertEqual(private["shared_value"], original["value"])

        linked = self.store.visual_preview(self.project_id, request(active["revision"], "shared"))
        self.assertEqual(linked["changed_pages"], ["deliveries", "dependencies", "risks"])
        self.assertEqual(field(active["version"], other)["value"], original["value"])
        for slug in (page, other, "risks", "dependencies"):
            synchronized = field(linked["candidate_revision"], slug)
            self.assertEqual(synchronized["value"], new_text)
            self.assertFalse(synchronized["has_overrides"])
        selected = self.store.activate(self.project_id, {"review_id": linked["review_id"]})
        restored = self.store.rollback(self.project_id, {"revision": selected["revision"]})
        self.assertEqual(field(restored["version"], page), private)
        self.assertEqual(field(restored["version"], other)["value"], original["value"])


if __name__ == "__main__":
    unittest.main()
