"""Regression coverage for scoped edits to separate site data documents."""

from copy import deepcopy
from pathlib import Path
import sys
import unittest


SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))

from local_site_fields import (
    MAX_BATCH_SIZE, MAX_PAGE_SIZE, MAX_PATH_DEPTH, MAX_TEXT_BYTES,
    apply_field_changes, editable_fields,
)


class LocalSiteFieldsTests(unittest.TestCase):
    def setUp(self):
        self.config = {
            "brief": "Mizeno",
            "themes": {"dark": {"brand_colors": ["#123456"]}},
            "layout": {"header": False, "navigation": "top"},
            "pages": [{"slug": "shop", "template": "shop-catalog", "layout": {"footer": True}}],
            "not_found": {"base_path": "/"},
        }
        self.content = {
            "pages": {
                "shop": {
                    "title": {"$data": "catalog.title"},
                    "sections": [
                        {"$block": "hours", "overrides": {"title": "Hours"}},
                        {
                            "kind": "products",
                            "rows": [["Desk pad", "420", "160 gsm paper"]],
                            "images": [{"src": {"$data": "catalog.image"}, "alt": "Desk pad"}],
                        },
                    ],
                },
            },
            "data": {"catalog": {"title": "Shop", "image": "media/desk-pad.jpg", "orders": 24}},
            "blocks": {"hours": {"rows": {"$file": "hours.csv"}}},
            "not_found": {"title": "Missing page"},
        }

    def test_pages_are_sorted_and_paths_retain_index_types(self):
        first = editable_fields(self.config, self.content, "config", limit=3)
        self.assertEqual(first, {
            "document": "config",
            "path": [],
            "fields": [
                {"path": ["brief"], "value": "Mizeno"},
                {"path": ["layout", "header"], "value": False},
                {"path": ["layout", "navigation"], "value": "top"},
            ],
            "next_offset": 3,
        })
        second = editable_fields(self.config, self.content, "config", offset=first["next_offset"], limit=3)
        self.assertEqual(second["fields"], [
            {"path": ["pages", 0, "layout", "footer"], "value": True},
            {"path": ["themes", "dark", "brand_colors", 0], "value": "#123456"},
        ])
        self.assertIsNone(second["next_offset"])
        prefix = ("pages", "shop", "sections", 1, "rows", 0)
        scoped = editable_fields(self.config, self.content, "content", prefix, offset=1, limit=1)
        self.assertEqual(scoped["fields"], [{"path": [*prefix, 1], "value": "420"}])
        self.assertEqual(scoped["next_offset"], 2)

    def test_protect_references_image_paths_and_page_identity(self):
        self.content["pages"]["delivery"] = {
            "chapters": [{"pages": [{"key": "intake", "summary": "Clarify the handoff."}]}],
        }
        body = editable_fields(self.config, self.content, "content")["fields"]
        found = {tuple(field["path"]) for field in body}
        self.assertIn(("pages", "delivery", "chapters", 0, "pages", 0, "summary"), found)
        self.assertIn(("data", "catalog", "title"), found)
        self.assertIn(("pages", "shop", "sections", 0, "overrides", "title"), found)
        self.assertIn(("pages", "shop", "sections", 1, "images", 0, "alt"), found)
        protected = (
            ("content", ["pages", "delivery", "chapters", 0, "pages", 0, "key"]),
            ("content", ["data", "catalog", "image"]),
            ("content", ["pages", "shop", "title", "$data"]),
            ("content", ["pages", "shop", "sections", 0, "$block"]),
            ("content", ["pages", "shop", "sections", 1, "images", 0, "src", "$data"]),
            ("content", ["blocks", "hours", "rows", "$file"]),
            ("config", ["pages", 0, "slug"]),
            ("config", ["pages", 0, "template"]),
            ("config", ["not_found", "base_path"]),
        )
        for document, path in protected:
            with self.subTest(path=path):
                self.assertEqual(editable_fields(self.config, self.content, document, path)["fields"], [])
                with self.assertRaisesRegex(ValueError, "not editable"):
                    apply_field_changes(self.config, self.content, [
                        {"document": document, "path": path, "value": "other"},
                    ])

    def test_replace_existing_values_in_both_documents_without_aliasing(self):
        proposed_config, proposed_content = apply_field_changes(self.config, self.content, [
            {"document": "config", "path": ["layout", "header"], "value": True},
            {"document": "config", "path": ["themes", "dark", "brand_colors", 0], "value": "#aabbcc"},
            {"document": "content", "path": ["data", "catalog", "title"], "value": "\u0641\u0631\u0648\u0634\u06af\u0627\u0647"},
            {"document": "content", "path": ["data", "catalog", "orders"], "value": 31},
        ])
        self.assertTrue(proposed_config["layout"]["header"])
        self.assertEqual(proposed_config["themes"]["dark"]["brand_colors"], ["#aabbcc"])
        self.assertEqual(proposed_content["data"]["catalog"]["orders"], 31)
        self.assertNotEqual(proposed_content["data"]["catalog"]["title"], "Shop")
        self.assertFalse(self.config["layout"]["header"])
        self.assertEqual(self.content["data"]["catalog"]["orders"], 24)
        proposed_content["pages"]["shop"]["sections"].clear()
        self.assertEqual(len(self.content["pages"]["shop"]["sections"]), 2)

    def test_rejects_invalid_batch_without_mutating_originals(self):
        text_path = ["data", "catalog", "title"]
        number_path = ["data", "catalog", "orders"]
        valid = {"document": "config", "path": ["layout", "header"], "value": True}
        invalid = [
            {"document": "unrelated", "path": text_path, "value": "New"},
            {"document": "content", "path": [], "value": "New"},
            {"document": "content", "path": ["data", "unknown"], "value": "New"},
            {"document": "config", "path": ["pages", True, "layout", "footer"], "value": True},
            {"document": "config", "path": ["pages", -1, "layout", "footer"], "value": True},
            {"document": "content", "path": number_path, "value": True},
            {"document": "content", "path": number_path, "value": float("nan")},
            {"document": "content", "path": number_path, "value": 1 << 100},
            {"document": "content", "path": text_path, "value": {"$file": "hours.csv"}},
            {"document": "content", "path": text_path, "value": "\ud800"},
            {"document": "content", "path": text_path, "value": "\u0645" * (MAX_TEXT_BYTES // 2 + 1)},
            {"document": "content", "path": text_path, "value": "New", "extra": False},
            valid,
        ]
        before = deepcopy((self.config, self.content))
        for change in invalid:
            with self.subTest(change=repr(change)[:120]):
                with self.assertRaises(ValueError):
                    apply_field_changes(self.config, self.content, [valid, change])
                self.assertEqual(before, (self.config, self.content))
        for changes in ([], [valid] * (MAX_BATCH_SIZE + 1)):
            with self.assertRaises(ValueError):
                apply_field_changes(self.config, self.content, changes)

    def test_rejects_invalid_listing_paths_or_paging(self):
        invalid = (
            {"document": ["config"]},
            {"path": "layout.header"},
            {"path": ["\ud800"]},
            {"path": ["data"] * (MAX_PATH_DEPTH + 1)},
            {"path": ["pages", "0"]},
            {"offset": True},
            {"offset": -1},
            {"limit": 0},
            {"limit": MAX_PAGE_SIZE + 1},
        )
        for options in invalid:
            with self.subTest(options=options), self.assertRaises(ValueError):
                editable_fields(self.config, self.content, **{"document": "config", **options})


if __name__ == "__main__":
    unittest.main()
