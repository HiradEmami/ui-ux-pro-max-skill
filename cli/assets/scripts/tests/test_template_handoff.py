"""Verify one shared handoff record through the standalone and site renderers."""

import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from render_page import page_example, render_page
from render_site import export_site_data


BRIEF = "delivery review and verification"
WEEKLY = "dev-report-owner-weekly"
HANDOFF = "agent-to-developer-handoff"
PRESET = {"preset": "handoff", "key": "review"}


def _record():
    artifact = {"label": "Retry worksheet", "url": "../evidence/index.html"}
    return {
        "title": "Shared work item", "owner": "Reporting developer", "status": "Ready for review",
        "dependency": "Retry fixture", "objective": "Verify recovery after a failed export.",
        "decision_request": "Approve the Clear filters label.",
        "verification": [{"label": "Clear filters after retry", "result": "Passed", "evidence": artifact}],
        "artifacts": [artifact.copy()],
    }


def documents(language="en-US"):
    templates = (("weekly", WEEKLY), ("handoff", HANDOFF), ("evidence", "agent-progress-checkpoint"))
    pages = [{"template": template, "slug": slug} for slug, template in templates]
    content = {slug: page_example(template) for slug, template in templates}
    for page in pages[:2]:
        page["presentation"] = {"presets": [PRESET]}
        content[page["slug"]]["presets"] = {"review": {"$data": "work_item"}}
    content["evidence"]["title"] = "Verification artifact"
    content["evidence"]["description"] = "Recorded results for the retry fixture."
    config = {"brief": BRIEF, "language": language, "pages": pages}
    return config, {"data": {"work_item": _record()}, "pages": content}


def write_bundle(data, config, content):
    data.mkdir(exist_ok=True, parents=True)
    for name, payload in (("config.json", config), ("content.json", content)):
        (data / name).write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


class TemplateHandoffTests(unittest.TestCase):
    def test_shared_work_item_and_evidence_resolve_on_report_and_handoff(self):
        with TemporaryDirectory() as parent:
            root = Path(parent)
            config, content = documents("fa-IR")
            self.assertTrue(all(content["pages"][slug]["presets"]["review"] == {"$data": "work_item"}
                                for slug in ("weekly", "handoff")))
            write_bundle(root / "data", config, content)
            export_site_data(root / "data", root / "site")
            for slug in ("weekly", "handoff"):
                folder = root / "site" / "pages" / slug
                source = (folder / "index.html").read_text(encoding="utf-8")
                self.assertIn('data-preset="handoff"', source)
                self.assertIn("درخواست تصمیم", source)
                for value in ("Reporting developer", "Ready for review", "Retry fixture",
                              "Approve the Clear filters label.", "Clear filters after retry", "Passed"):
                    self.assertIn(value, source)
                self.assertEqual(2, source.count('href="../evidence/index.html" data-preset-nav-link'))
                self.assertIn("Verification artifact", (folder / "../evidence/index.html").read_text(encoding="utf-8"))
                self.assertFalse((root / "site" / "assets" / "handoff.js").exists())

    def test_standalone_handoff_preserves_literal_text_and_validates_evidence(self):
        handoff = _record()
        handoff["decision_request"] = "Approve <copy> & publish"
        handoff["artifacts"][0]["url"] = "https://example.test/evidence"
        content = page_example(HANDOFF)
        content["presets"] = {"review": handoff}
        options = {"presets": [PRESET]}
        source = render_page(BRIEF, HANDOFF, content=content, presentation=options)
        self.assertIn("Approve &lt;copy&gt; &amp; publish", source)
        self.assertIn('href="https://example.test/evidence"', source)
        handoff["artifacts"][0]["url"] = "http://example.test/evidence"
        with self.assertRaisesRegex(ValueError, r"Handoff\.artifacts\[0\]\.url.*HTTPS"):
            render_page(BRIEF, HANDOFF, content=content, presentation=options)

    def test_missing_evidence_page_fails_before_writing_the_site(self):
        with TemporaryDirectory() as parent:
            root = Path(parent)
            config, content = documents()
            content["data"]["work_item"]["artifacts"][0]["url"] = "../missing/index.html"
            write_bundle(root / "data", config, content)
            with self.assertRaisesRegex(ValueError, "missing site pages: ../missing/index.html"):
                export_site_data(root / "data", root / "site")
            self.assertFalse((root / "site").exists())
