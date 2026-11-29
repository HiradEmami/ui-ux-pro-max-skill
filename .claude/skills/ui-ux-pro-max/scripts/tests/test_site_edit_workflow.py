"""Regression tests for local-only data-folder versions."""

import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))

from render_page import page_example
from site_workflow import publish_review, review_changes, rollback_workflow
from site_edit_workflow import (
    activate_site,
    initialize_site,
    preview_site,
    rollback_site,
    site_fields,
    site_status,
)


class LocalSiteEditWorkflowTests(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        self.source = root / "input"
        self.source.mkdir()
        self.workspace = root / "local versions"
        config = {
            "brief": "operations dashboard",
            "layout": {"navigation": "top"},
            "pages": [
                {"template": "landing", "slug": "first"},
                {"template": "content", "slug": "second"},
            ],
        }
        first = page_example("landing")
        first["description"] = {"$data": "headline"}
        first["features"][0]["description"] = {"$file": "notes/hero.txt"}
        second = page_example("content")
        second["description"] = {"$data": "headline"}
        self.seed = {
            "config.json": config,
            "content.json": {"data": {"headline": "Initial local label"}, "pages": {"first": first, "second": second}},
        }
        for name, document in self.seed.items():
            (self.source / name).write_text(json.dumps(document), encoding="utf-8")
        (self.source / "notes").mkdir()
        (self.source / "notes/hero.txt").write_text("Text from a local file.", encoding="utf-8")

    def _edit(self, revision, value):
        changes = [{"document": "content", "path": ["data", "headline"], "value": value}]
        return preview_site(self.workspace, revision, changes)

    def _output(self, state, page):
        return (Path(state["index_path"]).parent / "pages" / page / "index.html").read_text(encoding="utf-8")

    def test_content_preview_preserves_page_style_sources(self):
        css = b".landing-hero { gap: 2rem; }\n"
        relative = Path("styles/first/page-custom.css")
        source = self.source / relative
        source.parent.mkdir(parents=True)
        source.write_bytes(css)
        first = initialize_site(self.source, self.workspace)
        draft = self._edit(first["revision"], "Updated title")
        for version in (first, draft):
            site = Path(version["index_path"]).parent
            self.assertEqual(css, (site / "pages/first/page-custom.css").read_bytes())
            self.assertIn('href="page-custom.css"', self._output(version, "first"))
            self.assertNotIn("page-custom.css", self._output(version, "second"))
        self.assertNotIn("pages/first/page-custom.css", draft["changed_files"])

    def test_preview_explicit_activation_edit_from_active_and_rollback(self):
        first = initialize_site(self.source, self.workspace)
        self.assertEqual(first, site_status(self.workspace))
        self.assertEqual(0, first["previous_versions"])
        initial_seed = (self.source / "content.json").read_bytes()
        self.assertIn("Text from a local file.", self._output(first, "first"))
        self.assertIn("Initial local label", self._output(first, "second"))

        fields = site_fields(self.workspace, "content", ["data"], limit=1)
        self.assertEqual(first["revision"], fields["revision"])
        self.assertEqual([{"path": ["data", "headline"], "value": "Initial local label"}], fields["fields"])
        draft = self._edit(first["revision"], "گزارش تازه")
        self.assertEqual(["first", "second"], draft["changed_pages"])
        self.assertEqual(first["revision"], draft["base_revision"])
        self.assertIn("pages/first/index.html", draft["changed_files"])
        self.assertIn("Before", Path(draft["review_path"]).read_text(encoding="utf-8"))
        self.assertIn("گزارش تازه", self._output(draft, "first"))
        self.assertEqual(first, site_status(self.workspace))
        self.assertIn("Initial local label", self._output(first, "first"))

        activated = activate_site(self.workspace, draft["review_id"])
        self.assertNotEqual(first["revision"], activated["revision"])
        self.assertEqual(1, activated["previous_versions"])
        self.assertIn("گزارش تازه", self._output(activated, "second"))

        second_draft = self._edit(activated["revision"], "One more local edit")
        self.assertIn("One more local edit", self._output(second_draft, "first"))
        restored = rollback_site(self.workspace, activated["revision"])
        self.assertEqual(first["version"], restored["version"])
        self.assertNotEqual(first["revision"], restored["revision"])
        self.assertIn("Initial local label", self._output(restored, "first"))
        fields = site_fields(self.workspace, "content", ["data"])
        self.assertEqual("Initial local label", fields["fields"][0]["value"])
        self.assertEqual(initial_seed, (self.source / "content.json").read_bytes())
        with self.assertRaisesRegex(ValueError, "stale"):
            activate_site(self.workspace, second_draft["review_id"])

    def test_rejects_stale_conflicting_preview_and_rollback_requests(self):
        first = initialize_site(self.source, self.workspace)
        earlier = self._edit(first["revision"], "Earlier proposal")
        later = self._edit(first["revision"], "Later proposal")
        selected = activate_site(self.workspace, earlier["review_id"])
        with self.assertRaisesRegex(ValueError, "stale"):
            activate_site(self.workspace, later["review_id"])
        with self.assertRaisesRegex(ValueError, "revision has changed"):
            self._edit(first["revision"], "Invalid stale edit")
        with self.assertRaisesRegex(ValueError, "revision has changed"):
            rollback_site(self.workspace, first["revision"])
        self.assertEqual(selected, site_status(self.workspace))

    def test_shared_layout_change_reports_all_pages(self):
        first = initialize_site(self.source, self.workspace)
        draft = preview_site(self.workspace, first["revision"], [
            {"document": "config", "path": ["layout", "navigation"], "value": "bottom"},
        ])
        self.assertEqual(["first", "second"], draft["changed_pages"])
        self.assertIn('data-navigation="bottom"', self._output(draft, "first"))
        self.assertEqual(first, site_status(self.workspace))

    def test_modified_draft_data_or_report_cannot_be_activated(self):
        first = initialize_site(self.source, self.workspace)
        draft = self._edit(first["revision"], "New headline")
        data = Path(draft["index_path"]).parent.parent / "data" / "notes" / "hero.txt"
        data.write_text("Unexpected data edit.", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "snapshot was edited"):
            activate_site(self.workspace, draft["review_id"])
        self.assertEqual(first, site_status(self.workspace))

        another = self._edit(first["revision"], "Other headline")
        Path(another["review_path"]).write_text("Unexpected review edit.", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "modified review"):
            activate_site(self.workspace, another["review_id"])
        self.assertEqual(first, site_status(self.workspace))

    def test_no_candidate_on_render_error_and_seed_remains_separate(self):
        first = initialize_site(self.source, self.workspace)
        versions = set((self.workspace / "versions").iterdir())
        changes = [{"document": "config", "path": ["layout", "navigation"], "value": "not a position"}]
        with self.assertRaises(ValueError):
            preview_site(self.workspace, first["revision"], changes)
        self.assertEqual(versions, set((self.workspace / "versions").iterdir()))
        self.assertEqual(first, site_status(self.workspace))
        with self.assertRaisesRegex(ValueError, "separate"):
            initialize_site(self.source, self.source / "output")
        self.assertFalse((self.source / "output").exists())

    def test_review_write_failure_preserves_active_and_can_be_retried(self):
        first = initialize_site(self.source, self.workspace)
        versions = set((self.workspace / "versions").iterdir())
        with patch("site_edit_workflow.workflow._save_review", side_effect=OSError("review write interrupted")):
            with self.assertRaisesRegex(OSError, "review write interrupted"):
                self._edit(first["revision"], "New headline")
        self.assertEqual(versions, set((self.workspace / "versions").iterdir()))
        self.assertEqual(first, site_status(self.workspace))
        self.assertIn("New headline", self._output(self._edit(first["revision"], "New headline"), "first"))

    def test_legacy_render_only_commands_cannot_change_data_workspaces(self):
        first = initialize_site(self.source, self.workspace)
        draft = self._edit(first["revision"], "New headline")
        with self.assertRaisesRegex(ValueError, "data-backed"):
            review_changes("operations dashboard", self.workspace)
        with self.assertRaisesRegex(ValueError, "data-backed"):
            publish_review(self.workspace, draft["review_path"])
        with self.assertRaisesRegex(ValueError, "data-backed"):
            rollback_workflow(self.workspace)
        self.assertEqual(first, site_status(self.workspace))

    def test_first_pointer_failure_can_be_retried(self):
        with patch("site_edit_workflow.workflow._set_active", side_effect=OSError("write interrupted")):
            with self.assertRaisesRegex(OSError, "write interrupted"):
                initialize_site(self.source, self.workspace)
        self.assertFalse(list(self.workspace.iterdir()))
        result = initialize_site(self.source, self.workspace)
        self.assertEqual(result, site_status(self.workspace))


if __name__ == "__main__":
    unittest.main()
