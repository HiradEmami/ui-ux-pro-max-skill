"""Regression tests for local and synchronized shared text changes."""

from copy import deepcopy
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest


SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))

from render_site import export_site_data
from site_composition import resolve_site_pages
from site_edit_workflow import activate_site, initialize_site, preview_site, rollback_site, site_status
from site_presets import OPERATIONS_DASHBOARD, site_preset_options
from site_shared_overrides import (
    apply_visual_field_changes, page_shared_overrides, referenced_shared_paths, shared_overrides_for_render,
)


DEADLINE = ["data", "delivery", "deadline"]
NAME = ["data", "delivery", "name"]
RELATED = ("weekly-report", "risks", "dependencies", "deliveries")


def operations():
    preset = site_preset_options(OPERATIONS_DASHBOARD, language="fa-IR")
    pages = preset.pop("pages")
    data = preset.pop("data")
    config = {"brief": "Delivery work", "language": "fa-IR", **preset,
              "pages": [{key: val for key, val in page.items() if key != "content"} for page in pages]}
    content = {"pages": {page["slug"]: page["content"] for page in pages}, "data": data}
    return config, content


def change(page, value, scope="page", path=DEADLINE):
    return {"document": "content", "path": path, "page": page, "value": value, "scope": scope}


def write_bundle(root, config, content):
    data = root / "data"
    data.mkdir()
    for name, document in [("config", config), ("content", content)]:
        (data / f"{name}.json").write_text(json.dumps(document, ensure_ascii=False), encoding="utf-8")
    return data


def export(config, content):
    with TemporaryDirectory() as directory:
        root = Path(directory)
        data = write_bundle(root, config, content)
        built = root / "built"
        export_site_data(data, built)
        return {file.parent.name: file.read_text(encoding="utf-8")
                for file in (built / "pages").glob("*/index.html")}


class SharedOverrideTests(unittest.TestCase):
    def test_local_change_updates_only_one_rendered_page(self):
        config, content = operations()
        prior = deepcopy((config, content))
        revised, local = apply_visual_field_changes(config, content, [
            change("weekly-report", "دوشنبه ساعت ۹"),
        ])
        built = export(revised, local)
        for slug in RELATED:
            with self.subTest(page=slug):
                self.assertEqual("دوشنبه ساعت ۹" in built[slug], slug == "weekly-report")
                self.assertEqual("پنج‌شنبه ساعت ۱۴" in built[slug], slug != "weekly-report")
        self.assertEqual(page_shared_overrides(local, "weekly-report"), {tuple(DEADLINE): "دوشنبه ساعت ۹"})
        self.assertEqual(local["data"], content["data"])
        self.assertEqual((config, content), prior)

    def test_synchronize_updates_four_pages_and_clears_only_matching_overrides(self):
        config, content = operations()
        revised, local = apply_visual_field_changes(config, content, [
            change("weekly-report", "دوشنبه برای گزارش"),
            change("risks", "سه‌شنبه برای ریسک"),
            change("weekly-report", "نام محلی تحویل", path=NAME),
        ])
        # Keep a valid dormant local variant on an unrelated page until this exact field synchronizes.
        local["shared_overrides"]["costs"] = [{"path": DEADLINE, "value": "موعد ذخیره‌شده"}]
        updated, synced = apply_visual_field_changes(revised, local, [
            change("deliveries", "شنبه ساعت ۱۰", "shared"),
        ])
        built = export(updated, synced)
        for slug in RELATED:
            self.assertIn("شنبه ساعت ۱۰", built[slug])
        self.assertNotIn("شنبه ساعت ۱۰", built["costs"])
        self.assertIn("نام محلی تحویل", built["weekly-report"])
        self.assertEqual(synced["shared_overrides"], {
            "weekly-report": [{"path": NAME, "value": "نام محلی تحویل"}],
        })
        self.assertEqual(local["data"]["delivery"]["deadline"], "پنج‌شنبه ساعت ۱۴")

    def test_mixed_scopes_are_ordered_and_exact_duplicates_fail(self):
        config, content = operations()
        _, shared_then_local = apply_visual_field_changes(config, content, [
            change("weekly-report", "New common", "shared"),
            change("weekly-report", "Report only"),
        ])
        self.assertEqual(page_shared_overrides(shared_then_local, "weekly-report"),
                         {tuple(DEADLINE): "Report only"})
        _, local_then_shared = apply_visual_field_changes(config, content, [
            change("weekly-report", "Report only"),
            change("weekly-report", "New common", "shared"),
        ])
        self.assertNotIn("shared_overrides", local_then_shared)
        with self.assertRaisesRegex(ValueError, "more than once"):
            apply_visual_field_changes(config, content, [
                change("weekly-report", "New common", "shared"), change("risks", "Another common", "shared"),
            ])

    def test_block_override_hides_project_source_and_alias_descendants_remain_editable(self):
        config = {"pages": [{"template": "delivery-dashboard", "slug": slug} for slug in ("one", "two")]}
        data = {"blocks": {"schedule": {"kind": "facts", "title": "Common block title",
                                        "rows": {"$data": "schedule.rows"}}},
                "data": {"schedule": {"rows": [["Deadline", "Friday"]]}, "count": 4},
                "pages": {"one": {"sections": [{"$block": "schedule"}]},
                          "two": {"sections": [{"$block": "schedule", "overrides": {"title": "Local title"}}],
                                  "metrics": {"$data": "count"}}}}
        title = ("blocks", "schedule", "title")
        date = ("data", "schedule", "rows", 0, 1)
        self.assertIn(title, referenced_shared_paths(config, data, "one"))
        self.assertNotIn(title, referenced_shared_paths(config, data, "two"))
        self.assertIn(date, referenced_shared_paths(config, data, "two"))
        self.assertIn(("data", "count"), referenced_shared_paths(config, data, "two"))
        _, content = apply_visual_field_changes(config, data, [
            change("one", "Only first title", path=list(title)), change("two", "Monday", path=list(date)),
        ])
        pages = [{**page, "content": content["pages"][page["slug"]]} for page in config["pages"]]
        built = resolve_site_pages(
            pages, data=content["data"], blocks=content["blocks"],
            shared_overrides=shared_overrides_for_render(config, content),
        )
        first, second = (page["content"]["sections"][0] for page in built)
        self.assertEqual((first["title"], first["rows"]), ("Only first title", [["Deadline", "Friday"]]))
        self.assertEqual((second["title"], second["rows"]), ("Local title", [["Deadline", "Monday"]]))

    def test_dormant_override_preserves_data_and_current_authored_references_are_required(self):
        config, content = operations()
        _, local = apply_visual_field_changes(config, content, [change("weekly-report", "Dormant")])
        local["pages"]["weekly-report"]["sections"] = []
        self.assertEqual(page_shared_overrides(local, "weekly-report"), {tuple(DEADLINE): "Dormant"})
        self.assertEqual(shared_overrides_for_render(config, local), {})
        with self.assertRaisesRegex(ValueError, "does not reference"):
            apply_visual_field_changes(config, local, [change("weekly-report", "Another")])
        with self.assertRaisesRegex(ValueError, "does not reference"):
            apply_visual_field_changes(config, content, [change("costs", "Another", "shared")])
        with self.assertRaisesRegex(ValueError, "bounded UTF-8 text"):
            apply_visual_field_changes(config, content, [change("weekly-report", 5)])

    def test_ordinary_edit_keeps_its_legacy_shape_and_page_rejoining_common_clears_override(self):
        config, content = operations()
        _, local = apply_visual_field_changes(config, content, [change("weekly-report", "Local rename")])
        _, ordinary = apply_visual_field_changes(config, local, [
            {"document": "content", "path": DEADLINE, "value": "Friday"},
        ])
        self.assertEqual(page_shared_overrides(ordinary, "weekly-report"), {tuple(DEADLINE): "Local rename"})
        _, rejoined = apply_visual_field_changes(config, ordinary, [change("weekly-report", "Friday")])
        self.assertNotIn("shared_overrides", rejoined)

    def test_separate_reviews_and_activation_for_local_and_shared_updates(self):
        config, content = operations()
        with TemporaryDirectory() as directory:
            root = Path(directory)
            source = write_bundle(root, config, content)
            workspace = root / "workspace"
            initial = initialize_site(source, workspace)
            local = preview_site(workspace, initial["revision"], [
                change("weekly-report", "Local deadline"),
            ], element_changes=[])
            self.assertEqual(local["changed_pages"], ["weekly-report"])
            self.assertEqual(initial["version"], site_status(workspace)["version"])
            local_state = activate_site(workspace, local["review_id"])

            shared = preview_site(workspace, local_state["revision"], [
                change("weekly-report", "Synchronized deadline", "shared"),
            ], element_changes=[])
            self.assertEqual(set(shared["changed_pages"]), set(RELATED))
            self.assertEqual(local_state["version"], site_status(workspace)["version"])
            synced = activate_site(workspace, shared["review_id"])
            output = Path(synced["index_path"]).parent / "pages"
            for slug in RELATED:
                self.assertIn("Synchronized deadline", (output / slug / "index.html").read_text(encoding="utf-8"))

            restored = rollback_site(workspace, synced["revision"])
            self.assertEqual(restored["version"], local_state["version"])
            page = Path(restored["index_path"]).parent / "pages" / "weekly-report" / "index.html"
            self.assertIn("Local deadline", page.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
