"""Exercise site review, publication, and rollback using a small local export."""

from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from urllib.parse import unquote


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from site_workflow import active_site, publish_review, review_changes, rollback_workflow, start_workflow
from site_workflow import _set_active


def export_fixture(brief, site, **options):
    files = {
        "index.html": brief,
        "index.js": options.get("index_script", "index"),
        "assets/theme.css": options.get("theme", "default"),
    }
    for name, content in options.get("pages", {"overview": "Overview"}).items():
        files[f"pages/{name}/index.html"] = content
        files[f"pages/{name}/page.css"] = "page style"
    files.update(options.get("extra", {}))
    site.mkdir()
    for name, content in files.items():
        path = site / name
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_text(content, encoding="utf-8")
    return site / "index.html"


class ReviewLinks(HTMLParser):
    def __init__(self, index):
        super().__init__()
        self.links = {}
        self.feed(index.read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "a":
            self.links[attrs["aria-label"]] = attrs["href"]


class SiteWorkflowTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.workspace = Path(temporary.name) / "work space"
        mocked = patch("site_workflow.export_site", side_effect=export_fixture)
        mocked.start()
        self.addCleanup(mocked.stop)

    @property
    def current(self):
        return self.workspace / "current.json"

    def test_review_lists_evidence_and_preserves_active_version(self):
        before = start_workflow("Base", self.workspace, pages={
            "overview": "Old HTML", "unchanged": "Shared styles", "retired": "Retired",
            "local-assets": "Styles only",
        })
        review = review_changes("Draft", self.workspace, pages={
            "overview": "New HTML", "unchanged": "Shared styles", "new page": "New",
            "local-assets": "Styles only",
        }, theme="next", index_script="next index", extra={"pages/local-assets/img/cover.svg": "asset"})

        self.assertEqual(before, active_site(self.workspace))
        self.assertEqual("Old HTML", (before / "pages" / "overview" / "index.html").read_text())
        document = review.read_text(encoding="utf-8")
        for phrase in (
            "Changed <code>assets/theme.css</code>",
            "Changed <code>index.js</code>",
            "Changed <code>pages/overview/index.html</code>",
            "Removed <code>pages/retired/index.html</code>",
            "Added <code>pages/new page/index.html</code>",
            "Added <code>pages/local-assets/img/cover.svg</code>",
            '<th scope="row">unchanged</th><td>Shared assets changed</td>',
        ):
            self.assertIn(phrase, document)

        links = ReviewLinks(review).links
        self.assertEqual(10, len(links))
        self.assertIn("new%20page", links["After pages/new page/index.html"])
        self.assertNotIn("Before pages/new page/index.html", links)
        self.assertNotIn("After pages/retired/index.html", links)
        for href in links.values():
            target = (review.parent / unquote(href)).resolve()
            self.assertIn((self.workspace / "versions").resolve(), target.parents)
            self.assertTrue(target.is_file(), target)

        after = publish_review(self.workspace, review)
        self.assertEqual(after, active_site(self.workspace))
        self.assertNotEqual(before, after)
        self.assertEqual("New HTML", (after / "pages" / "overview" / "index.html").read_text())
        self.assertEqual("Old HTML", (before / "pages" / "overview" / "index.html").read_text())
        self.assertEqual(before, rollback_workflow(self.workspace))
        self.assertEqual(before, active_site(self.workspace))
        self.assertTrue(after.is_dir())

    def test_stale_review_remains_stale_after_rollback_to_its_base(self):
        original = start_workflow("Base", self.workspace)
        stale = review_changes("Stale", self.workspace)
        fresh = review_changes("Fresh", self.workspace)
        published = publish_review(self.workspace, fresh.parent)
        marker = self.current.read_bytes()
        with self.assertRaisesRegex(ValueError, "stale"):
            publish_review(self.workspace, stale)
        self.assertEqual(marker, self.current.read_bytes())
        self.assertEqual(published, active_site(self.workspace))

        self.assertEqual(original, rollback_workflow(self.workspace))
        marker = self.current.read_bytes()
        with self.assertRaisesRegex(ValueError, "stale"):
            publish_review(self.workspace, stale)
        self.assertEqual(marker, self.current.read_bytes())
        with self.assertRaisesRegex(ValueError, "no previous"):
            rollback_workflow(self.workspace)

    def test_edited_inputs_are_preserved_and_block_activation(self):
        original = start_workflow("Base", self.workspace)
        review = review_changes("Draft", self.workspace)
        marker = self.current.read_bytes()
        active_css = original / "pages" / "overview" / "page.css"
        active_css.write_text("author CSS")
        with self.assertRaisesRegex(ValueError, "was edited"):
            review_changes("Another", self.workspace)
        with self.assertRaisesRegex(ValueError, "was edited"):
            publish_review(self.workspace, review)
        self.assertEqual(marker, self.current.read_bytes())
        self.assertEqual("author CSS", active_css.read_text())

        active_css.write_text("page style")
        candidate = self.workspace / "versions" / review.parent.name / "site"
        draft_js = candidate / "index.js"
        draft_js.write_text("author JS")
        with self.assertRaisesRegex(ValueError, "was edited"):
            publish_review(self.workspace, review)
        self.assertEqual(marker, self.current.read_bytes())
        self.assertEqual("author JS", draft_js.read_text())

        draft_js.write_text("index")
        self.assertEqual(candidate, publish_review(self.workspace, review))
        marker = self.current.read_bytes()
        active_css.write_text("author CSS while inactive")
        with self.assertRaisesRegex(ValueError, "was edited"):
            rollback_workflow(self.workspace)
        self.assertEqual(marker, self.current.read_bytes())

    def test_active_command_refuses_edited_nested_assets(self):
        original = start_workflow("Base", self.workspace, extra={"pages/overview/img/cover.svg": "asset"})
        marker = self.current.read_bytes()
        asset = original / "pages" / "overview" / "img" / "cover.svg"
        asset.write_text("authored asset")
        with self.assertRaisesRegex(ValueError, "was edited"):
            active_site(self.workspace)
        self.assertEqual(marker, self.current.read_bytes())
        self.assertEqual("authored asset", asset.read_text())

    def test_concurrent_publishes_cannot_drop_an_update(self):
        start_workflow("Base", self.workspace)
        reviews = [review_changes(f"Draft {index}", self.workspace) for index in (1, 2)]

        def attempt(review):
            try:
                return publish_review(self.workspace, review)
            except ValueError as error:
                self.assertRegex(str(error), "stale|locked")
                return None

        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(attempt, reviews))
        winners = [site for site in results if site is not None]
        self.assertEqual([active_site(self.workspace)], winners)

    def test_rejects_traversal_and_review_from_another_workspace(self):
        start_workflow("Base", self.workspace)
        review = review_changes("Draft", self.workspace)
        marker = self.current.read_bytes()
        with self.assertRaisesRegex(ValueError, "from this workflow"):
            publish_review(self.workspace, review.parent.parent / ".." / "index.html")
        self.assertEqual(marker, self.current.read_bytes())

        other_workspace = self.workspace.parent / "other"
        start_workflow("Another base", other_workspace)
        foreign_review = review_changes("Another draft", other_workspace)
        with self.assertRaisesRegex(ValueError, "from this workflow"):
            publish_review(self.workspace, foreign_review)
        self.assertEqual(marker, self.current.read_bytes())

        altered = json.loads(marker)
        for path in ("../other", "..\\other", "C:\\outside"):
            with self.subTest(path=path):
                self.current.write_text(json.dumps({**altered, "active": path}))
                with self.assertRaisesRegex(ValueError, "Invalid current"):
                    active_site(self.workspace)

    def test_rejects_linked_version_directory(self):
        start_workflow("Base", self.workspace)
        review = review_changes("Draft", self.workspace)
        marker = self.current.read_bytes()
        candidate = self.workspace / "versions" / review.parent.name
        moved = self.workspace.parent / "linked target"
        candidate.rename(moved)
        try:
            candidate.symlink_to(moved, target_is_directory=True)
        except OSError as error:
            if os.name != "nt":
                self.skipTest(f"Directory symlinks are unavailable: {error}")
            junction = subprocess.run(
                ["cmd.exe", "/c", "mklink", "/J", str(candidate), str(moved)],
                capture_output=True,
            )
            if junction.returncode:
                self.skipTest("Directory symlinks and junctions are unavailable")
        with self.assertRaisesRegex(ValueError, "links or reparse points"):
            publish_review(self.workspace, review)
        self.assertEqual(marker, self.current.read_bytes())

    def test_build_never_adopts_an_existing_site_directory(self):
        self.workspace.mkdir()
        existing = self.workspace / "index.html"
        existing.write_text("independent site")
        with self.assertRaisesRegex(ValueError, "already contains index.html"):
            start_workflow("New", self.workspace)
        self.assertEqual([existing], list(self.workspace.iterdir()))
        self.assertEqual("independent site", existing.read_text())

    def test_modified_review_cannot_activate(self):
        start_workflow("Base", self.workspace)
        review = review_changes("Draft", self.workspace)
        marker = self.current.read_bytes()
        review.write_text("changed review")
        with self.assertRaisesRegex(ValueError, "modified review"):
            publish_review(self.workspace, review)
        self.assertEqual(marker, self.current.read_bytes())

    def test_invalid_render_leaves_no_empty_version_and_can_be_retried(self):
        with patch("site_workflow.export_site", side_effect=ValueError("invalid page plan")):
            with self.assertRaisesRegex(ValueError, "invalid page plan"):
                start_workflow("Base", self.workspace)
            self.assertEqual([], list(self.workspace.iterdir()))

        original = start_workflow("Base", self.workspace)
        marker = self.current.read_bytes()
        with patch("site_workflow.export_site", side_effect=ValueError("invalid draft plan")):
            with self.assertRaisesRegex(ValueError, "invalid draft plan"):
                review_changes("Draft", self.workspace)
        self.assertEqual([original.parent], list((self.workspace / "versions").iterdir()))
        self.assertEqual([], list((self.workspace / "reviews").iterdir()))
        self.assertEqual(marker, self.current.read_bytes())

    def test_interrupted_activation_preserves_pointer_and_review(self):
        original = start_workflow("Base", self.workspace)
        review = review_changes("Draft", self.workspace)
        marker = self.current.read_bytes()
        with patch("site_workflow._write_persisted_file", side_effect=OSError("write interrupted")):
            with self.assertRaisesRegex(OSError, "write interrupted"):
                publish_review(self.workspace, review)
        self.assertEqual(marker, self.current.read_bytes())
        self.assertEqual(original, active_site(self.workspace))
        self.assertEqual("Draft", (publish_review(self.workspace, review) / "index.html").read_text())

    def test_interrupted_first_activation_can_be_retried(self):
        with patch("site_workflow._set_active", side_effect=OSError("write interrupted")):
            with self.assertRaisesRegex(OSError, "write interrupted"):
                start_workflow("Initial attempt", self.workspace)
        self.assertEqual([], list(self.workspace.iterdir()))
        site = start_workflow("Retry", self.workspace)
        self.assertEqual("Retry", (site / "index.html").read_text())
        self.assertEqual(site, active_site(self.workspace))

    def test_first_activation_preserves_version_when_pointer_already_exists(self):
        def commit_then_fail(root, version, history):
            _set_active(root, version, history)
            raise OSError("reported after commit")

        with patch("site_workflow._set_active", side_effect=commit_then_fail):
            with self.assertRaisesRegex(OSError, "reported after commit"):
                start_workflow("Committed", self.workspace)
        self.assertEqual("Committed", (active_site(self.workspace) / "index.html").read_text())

    def test_first_activation_preserves_authored_changes_in_generated_directory(self):
        def edit_then_fail(root, version, history):
            site = root / "versions" / version / "site"
            (site / "authored.txt").write_text("authored content")
            raise OSError("reported after editing")

        with patch("site_workflow._set_active", side_effect=edit_then_fail):
            with self.assertRaisesRegex(OSError, "reported after editing"):
                start_workflow("Initial attempt", self.workspace)
        self.assertFalse(self.current.exists())
        authored = list((self.workspace / "versions").glob("*/site/authored.txt"))
        self.assertEqual(1, len(authored))
        self.assertEqual("authored content", authored[0].read_text())

if __name__ == "__main__":
    unittest.main()
