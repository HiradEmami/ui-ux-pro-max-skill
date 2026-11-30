"""Exercise shared branding through the renderers and local edit workflow."""

import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))

from render_page import page_example
from site_edit_workflow import activate_site, initialize_site, preview_site, site_status


class BrandProfileIntegrationTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()
        self.profile = self.root / "branding" / "shared.json"
        self.profile.parent.mkdir()
        self.profile.write_bytes(b'{"name":"Mizeno & Co.","contact":{"email":"delivery@example.test"}}')

    def bundle(self, project, *, report=False, **brand_settings):
        data = self.root / project / "data"
        data.mkdir(parents=True)
        config = {"brief": "product delivery review", **brand_settings}
        if report:
            config["template"] = "product-delivery-catalog"
            content = {"content": dict(page_example(config["template"]), title="Delivery summary")}
        else:
            config["pages"] = [{"template": "landing", "slug": "overview"}]
            content = {"pages": {"overview": page_example("landing")}}
        for filename, document in (("config.json", config), ("content.json", content)):
            (data / filename).write_text(json.dumps(document), encoding="utf-8")
        return data

    def cli(self, data, target, *options, report=False):
        script = "render_page.py" if report else "render_site.py"
        output = "--output" if report else "--output-dir"
        return subprocess.run(
            [sys.executable, "-B", str(SCRIPTS / script), "--data-dir", str(data), output, str(target), *map(str, options)],
            cwd=data.parent, capture_output=True, encoding="utf-8", errors="replace", check=False,
        )

    def test_one_cli_profile_renders_two_sites_and_standalone_report(self):
        original = self.profile.read_bytes()
        for project in ("atlas", "movement"):
            with self.subTest(project=project):
                data = self.bundle(project)
                target = data.parent / "site"
                result = self.cli(data, target, "--brand-profile", self.profile)
                self.assertEqual(result.returncode, 0, result.stderr)
                index = (target / "index.html").read_text(encoding="utf-8")
                self.assertIn("Mizeno &amp; Co.", index)
                self.assertIn('href="mailto:delivery@example.test"', index)
                self.assertIn('rel="icon"', index)

        data = self.bundle("report", report=True)
        target = data.parent / "delivery.html"
        result = self.cli(data, target, "--brand-profile", self.profile, report=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        report = target.read_text(encoding="utf-8")
        self.assertIn("Mizeno &amp; Co.", report)
        self.assertIn('id="book-title" dir="auto">Delivery summary</h1>', report)
        self.assertIn('href="mailto:delivery@example.test"', report)
        self.assertEqual(self.profile.read_bytes(), original)

    def test_relative_profile_is_snapshotted_with_the_versioned_site(self):
        relative_profile = Path("branding") / "shared.json"
        data = self.bundle("versioned", brand_profile=relative_profile.as_posix())
        original = self.profile.read_bytes()
        embedded_profile = data / relative_profile
        embedded_profile.parent.mkdir()
        embedded_profile.write_bytes(original)

        output = data.parent / "site"
        result = self.cli(data, output)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Mizeno &amp; Co.", (output / "index.html").read_text(encoding="utf-8"))

        workspace = data.parent / "edit workspace"
        initial = initialize_site(data, workspace)
        index = Path(initial["index_path"])
        self.assertIn("Mizeno &amp; Co.", index.read_text(encoding="utf-8"))
        self.assertEqual((index.parent.parent / "data" / relative_profile).read_bytes(), original)

        edited_source = b'{"name":"New source brand"}'
        embedded_profile.write_bytes(edited_source)
        draft = preview_site(workspace, initial["revision"], [{
            "document": "content", "path": ["pages", "overview", "description"], "value": "Reviewed plan",
        }])
        draft_index = Path(draft["index_path"])
        self.assertIn("Mizeno &amp; Co.", draft_index.read_text(encoding="utf-8"))
        self.assertEqual((draft_index.parent.parent / "data" / relative_profile).read_bytes(), original)
        page = draft_index.parent / "pages" / "overview" / "index.html"
        self.assertIn("Reviewed plan", page.read_text(encoding="utf-8"))
        self.assertEqual(site_status(workspace), initial)
        self.assertEqual(activate_site(workspace, draft["review_id"])["index_path"], str(draft_index))
        self.assertEqual(embedded_profile.read_bytes(), edited_source)

    def test_conflicting_brand_choices_and_traversal_leave_no_output(self):
        for report, renderer in ((False, "site"), (True, "page")):
            for request, settings, flag, error in (
                ("inline_and_relative", {"brand": {"name": "Inline"}, "brand_profile": "relative.json"}, (), "one brand source"),
                ("inline_and_flag", {"brand": {"name": "Inline"}}, ("--brand-profile", self.profile), "one brand source"),
                ("relative_and_flag", {"brand_profile": "relative.json"}, ("--brand-profile", self.profile), "one brand source"),
                ("traversal", {"brand_profile": "../shared.json"}, (), "without traversal"),
            ):
                with self.subTest(renderer=renderer, request=request):
                    data = self.bundle(f"{renderer}-{request}", report=report, **settings)
                    target = data.parent / ("report.html" if report else "site")
                    result = self.cli(data, target, *flag, report=report)
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn(error, result.stderr)
                    self.assertFalse(target.exists())

    def test_profile_and_existing_output_are_not_overwritten(self):
        original = self.profile.read_bytes()
        data = self.bundle("standalone", report=True)
        result = self.cli(data, self.profile, "--brand-profile", self.profile, "--force", report=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("separate from the brand profile", result.stderr)
        self.assertEqual(self.profile.read_bytes(), original)

        report = data.parent / "existing.html"
        report.write_bytes(b"existing report")
        result = self.cli(data, report, "--brand-profile", self.profile, report=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("already exists", result.stderr)
        self.assertEqual(report.read_bytes(), b"existing report")

        data = self.bundle("site")
        site = data.parent / "existing"
        site.mkdir()
        index = site / "index.html"
        index.write_bytes(b"existing site")
        result = self.cli(data, site, "--brand-profile", self.profile)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("already exists", result.stderr)
        self.assertEqual(index.read_bytes(), b"existing site")
