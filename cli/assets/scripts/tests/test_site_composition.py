"""Regression coverage for reusable sections and typed shared site data."""

from copy import deepcopy
from pathlib import Path
import sys
import unittest


SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))

from site_composition import resolve_site_pages


def page(content):
    return {"template": "delivery-dashboard", "content": content}


class SiteCompositionTests(unittest.TestCase):
    def test_old_page_inputs_keep_their_shape_and_literal_text(self):
        pages = [page({"title": '$data project.name', "description": "{{ project.name }}"})]
        self.assertIsNone(resolve_site_pages(None))
        resolved = resolve_site_pages(pages)
        self.assertEqual(pages, resolved)
        self.assertIsNot(pages[0]["content"], resolved[0]["content"])

    def test_shared_sections_and_overrides_resolve_without_mutating_sources(self):
        data = {
            "project": {
                "name": "Northstar",
                "deadline": "Friday",
                "handoff_title": "Ready for handoff",
                "handoff_rows": [["New owner", "Support"]],
            },
        }
        blocks = {
            "project-facts": {
                "kind": "facts", "title": {"$data": "project.name"},
                "rows": [["Deadline", {"$data": "project.deadline"}]],
            },
        }
        pages = [
            page({"title": {"$data": "project.name"}, "sections": [{"$block": "project-facts"}]}),
            page({"sections": [{"$block": "project-facts", "overrides": {
                "title": {"$data": "project.handoff_title"},
                "rows": {"$data": "project.handoff_rows"},
            }}]}),
            page({"sections": [{"$block": "project-facts"}]}),
        ]
        before = deepcopy((pages, blocks, data))
        resolved = resolve_site_pages(pages, blocks=blocks, data=data)
        first, second, third = [item["content"]["sections"][0] for item in resolved]

        self.assertEqual("Northstar", resolved[0]["content"]["title"])
        self.assertEqual({"kind": "facts", "title": "Northstar", "rows": [["Deadline", "Friday"]]}, first)
        self.assertEqual({
            "kind": "facts", "title": "Ready for handoff", "rows": [["New owner", "Support"]],
        }, second)
        self.assertEqual(first, third)

        first["rows"][0][1] = "Monday"
        second["rows"][0][1] = "Design"
        self.assertEqual("Friday", third["rows"][0][1])
        self.assertEqual(before, (pages, blocks, data))

    def test_typed_shared_values_are_copied_without_interpreting_payload(self):
        data = {"values": [0, False, "", None, {"$block": "literal", "$data": "missing"}], "count": 0}
        pages = [
            page({"metrics": {"$data": "values"}, "reports": [{"total": {"$data": "count"}}]}),
            page({"$data": "values"}),
        ]
        first, second = [item["content"] for item in resolve_site_pages(pages, data=data)]
        self.assertEqual(data["values"], first["metrics"])
        self.assertIs(type(first["reports"][0]["total"]), int)
        self.assertIs(first["metrics"][1], False)
        self.assertIsNone(first["metrics"][3])
        first["metrics"][4]["$data"] = "changed"
        self.assertEqual("missing", second[4]["$data"])
        self.assertEqual("missing", data["values"][4]["$data"])

    def test_invalid_references_report_their_location(self):
        cases = (
            ({"title": {"$data": "project..deadline"}}, r"Page 1 content.title needs a dotted object path"),
            ({"title": {"$data": 1}}, r"Page 1 content.title needs a dotted object path"),
            ({"title": {"$data": "project.deadline", "extra": 1}}, r"Page 1 content.title must contain only"),
            ({"title": {"$data": "project.deadline"}}, r"Page 1 content.title references unknown data path"),
            ({"title": {"$data": "items.0"}}, r"Page 1 content.title references unknown data path"),
            ({"title": {"$data": "project.__class__"}}, r"Page 1 content.title references unknown data path"),
            ({"title": {"$block": "facts"}}, r"Page 1 content.title may use"),
            ({"sections": [{"$block": "missing"}]}, r"Page 1 content.sections\[0\] references unknown block"),
            ({"sections": [{"$block": 3}]}, r"Page 1 content.sections\[0\] needs a block name"),
            ({"sections": [{"$block": "facts", "title": "Wrong level"}]},
             r"Page 1 content.sections\[0\] must contain only"),
            ({"sections": [{"$block": "facts", "overrides": {"kind": "table"}}]},
             r"Page 1 content.sections\[0\].overrides must be an object"),
            ({"sections": [{"$block": "facts", "overrides": {"rows": [["Friday"]]}}]},
             r"Page 1 content.sections\[0\]: Facts needs 2 text values"),
        )
        blocks = {"facts": {"kind": "facts", "title": "Facts", "rows": [["Deadline", "Friday"]]}}
        for content, message in cases:
            with self.subTest(content=content), self.assertRaisesRegex(ValueError, message):
                resolve_site_pages([page(content)], blocks=blocks, data={"project": {}, "items": ["first"]})

    def test_invalid_shared_inputs_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "Site data must be an object"):
            resolve_site_pages(None, data=[])
        with self.assertRaisesRegex(ValueError, "Site blocks must be an object"):
            resolve_site_pages(None, blocks=[])
        with self.assertRaisesRegex(ValueError, "Site blocks must use nonblank names"):
            resolve_site_pages(None, blocks={"": {}})
        with self.assertRaisesRegex(ValueError, "Site block 'bad' must be a section object"):
            resolve_site_pages(None, blocks={"bad": {"kind": "table"}})
        with self.assertRaisesRegex(ValueError, "Site block 'bad'.rows needs a dotted object path"):
            resolve_site_pages(None, blocks={"bad": {"kind": "table", "title": "Bad", "rows": {"$data": ""}}})


if __name__ == "__main__":
    unittest.main()
