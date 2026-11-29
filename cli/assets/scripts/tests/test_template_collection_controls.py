"""Verify collection presets through the data bundle and local review workflow."""

from copy import deepcopy
import json
from pathlib import Path
import re
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from render_site import export_site_data
from site_edit_workflow import activate_site, initialize_site, preview_site, rollback_site, site_status


def collection_bundle(directory):
    """Write the English and Persian acceptance fixture."""
    records = [
        {"id": "pad", "facets": {"category": "work"}},
        {"id": "notebook", "facets": {"category": "work"}},
        {"id": "cable-clips", "facets": {"category": "accessories"}},
    ]
    definitions = [
        {"key": "product-search", "preset": "collection-controls", "target": "products",
         "search_fields": ["title"], "facets": ["category"]},
        {"key": "list-search", "preset": "collection-controls", "target": "services",
         "search_fields": ["title", "description"]},
        {"key": "table-search", "preset": "collection-controls", "target": "orders",
         "search_fields": ["column-1"]},
        {"key": "orders", "preset": "table"}, {"key": "more", "preset": "pagination"},
    ]
    english = {
        "title": "Demo shop", "description": "Browse workplace accessories.", "action": "See the catalog",
        "sections": [
            {"key": "products", "kind": "products", "title": "Workplace accessories",
             "rows": [["Desk Pad", "$20", "Cork"], ["Notebook", "$8", "Dot grid"],
                      ["Cable Clips", "$5", "Set of six"]]},
            {"key": "services", "kind": "list", "title": "Services",
             "rows": [["Assembly", "On site"], ["Delivery", "Choose a date"]]},
        ],
        "presets": {
            "product-search": {"title": "Find a product", "records": records,
                               "facet_labels": {"category": {"label": "Category",
                                                             "options": {"work": "Work", "accessories": "Accessories"}}}},
            "list-search": {"title": "Find a service", "records": [{"id": "assembly"}, {"id": "delivery"}]},
            "table-search": {"title": "Find an order", "records": [{"id": "first"}, {"id": "second"}]},
            "orders": {"title": "Orders", "rows": [["Name", "Total"], ["First", 20], ["Second", 25]]},
            "more": {"title": "More pages", "items": [{"label": "English"},
                                                    {"label": "فارسی", "url": "../persian/index.html"}]},
        },
    }
    persian = deepcopy(english)
    persian["title"] = "فروشگاه نمونه"
    persian["presets"]["product-search"]["title"] = "پیدا کردن کالا"
    persian["presets"]["product-search"]["facet_labels"]["category"].update(
        label="دسته", options={"work": "کار", "accessories": "لوازم"},
    )
    persian["presets"]["more"]["items"] = [{"label": "English", "url": "../english/index.html"}, {"label": "فارسی"}]
    config = {"brief": "office accessories e-commerce store", "language": "en", "pages": [
        {"template": "shop-catalog", "slug": "english", "presentation": {"presets": definitions}},
        {"template": "shop-catalog", "slug": "persian", "language": "fa",
         "presentation": {"presets": deepcopy(definitions)}},
        {"template": "landing", "slug": "plain"},
    ]}
    content = {"pages": {"english": english, "persian": persian}}
    directory.mkdir()
    write_bundle(directory, config, content)
    return config, content


def write_bundle(directory, config, content):
    for name, document in (("config", config), ("content", content)):
        (directory / f"{name}.json").write_text(json.dumps(document, ensure_ascii=False), encoding="utf-8")


class CollectionControlsTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.source = self.root / "data"
        self.config, self.content = collection_bundle(self.source)

    def test_bindings_and_localized_progressive_markup(self):
        index = export_site_data(self.source, self.root / "site")
        markup = (index.parent / "pages/english/index.html").read_text(encoding="utf-8")
        rtl = (index.parent / "pages/persian/index.html").read_text(encoding="utf-8")
        self.assertIn('aria-controls="template-section-products" hidden', markup)
        self.assertIn('<tr data-collection-record="first"', markup)
        self.assertIn('<li data-collection-record="assembly"', markup)
        self.assertLess(markup.index('data-collection-record="pad"'), markup.index('data-collection-record="notebook"'))
        self.assertIn('data-collection-facets="[&quot;work&quot;]"', markup)
        self.assertIn("No records match your search.", markup)
        self.assertIn('<div class="collection-feedback"><button type="button" lang="en">Clear filters</button>'
                      '<p data-collection-status', markup)
        self.assertIn('href="../persian/index.html"', markup)
        self.assertIn('lang="fa" dir="rtl"', rtl)
        self.assertIn("جست‌وجو در این صفحه", rtl)
        plain = (index.parent / "pages/plain/index.html").read_text(encoding="utf-8")
        self.assertNotIn('src="../../assets/collection-controls.js"', plain)
        self.assertIn('src="../../assets/collection-controls.js"', markup)

    def test_empty_collection_has_a_separate_message(self):
        content = self.content["pages"]["english"]
        content["sections"][0]["rows"] = []
        content["presets"]["product-search"]["records"] = []
        write_bundle(self.source, self.config, self.content)
        index = export_site_data(self.source, self.root / "site")
        html = (index.parent / "pages/english/index.html").read_text(encoding="utf-8")
        self.assertIn("This collection is empty.", html)
        self.assertIn('data-collection-empty data-state="empty"', html)
        self.assertNotIn('aria-controls="template-section-products"', html)

    def test_localized_search_indexes_only_the_configured_typed_columns(self):
        page = self.config["pages"][0]
        page["language"] = "fr-FR"
        product_search, _, table_search = page["presentation"]["presets"][:3]
        product_search["search_fields"] = ["title", "price"]
        table_search["search_fields"] = ["column-2"]
        content = self.content["pages"]["english"]
        price = {"type": "money", "value": "1234.50", "currency": "EUR"}
        content["sections"][0]["rows"][0][:2] = ["Café Desk Pad", price]
        content["presets"]["orders"]["rows"][1][1] = price

        def export(name):
            write_bundle(self.source, self.config, self.content)
            index = export_site_data(self.source, self.root / name)
            return (index.parent / "pages/english/index.html").read_text(encoding="utf-8")

        def record(source, identifier):
            return re.search(rf' data-collection-record="{identifier}"[^>]*', source)[0]

        markup = export("search-all")
        self.assertIn('data-collection-search="[&quot;Café Desk Pad&quot;, &quot;1234.50 EUR&quot;]"',
                      record(markup, "pad"))
        for identifier in ("pad", "first"):
            self.assertIn('data-collection-localized-search="[1]"', record(markup, identifier))
        for identifier in ("notebook", "second"):
            self.assertNotIn("data-collection-localized-search", record(markup, identifier))
        self.assertLess(markup.index("/assets/localized-values.js"), markup.index("/assets/collection-controls.js"))
        self.assertIn('data-currency="EUR">1234.50 EUR</bdi>', markup)

        product_search["search_fields"] = ["title"]
        scoped = export("search-title")
        self.assertIn('data-collection-search="[&quot;Café Desk Pad&quot;]"', record(scoped, "pad"))
        self.assertNotIn("data-collection-localized-search", record(scoped, "pad"))
        self.assertIn('data-currency="EUR">1234.50 EUR</bdi>', scoped)

    def test_sorting_uses_named_table_columns_and_preserves_plain_rows(self):
        page = self.config["pages"][0]
        definition = page["presentation"]["presets"][2]
        definition["sort_fields"] = ["column-2"]
        write_bundle(self.source, self.config, self.content)
        index = export_site_data(self.source, self.root / "site")
        markup = (index.parent / "pages/english/index.html").read_text(encoding="utf-8")
        self.assertIn('<select data-collection-sort>', markup)
        self.assertIn('<option value="1:ascending">Total (Ascending)</option>', markup)
        self.assertIn('>Reset table</button>', markup)
        self.assertIn('src="../../assets/collection-sort.js"', markup)
        persian = (index.parent / "pages/persian/index.html").read_text(encoding="utf-8")
        self.assertNotIn('src="../../assets/collection-sort.js"', persian)
        self.assertLess(markup.index('data-collection-record="first"'), markup.index('data-collection-record="second"'))

        definition["sort_fields"] = ["column-3"]
        write_bundle(self.source, self.config, self.content)
        with self.assertRaisesRegex(ValueError, "sort_fields must name columns in the target table"):
            export_site_data(self.source, self.root / "invalid-column")

        definition.pop("sort_fields")
        page["presentation"]["presets"][0]["sort_fields"] = ["title"]
        write_bundle(self.source, self.config, self.content)
        with self.assertRaisesRegex(ValueError, "sort_fields must name columns in the target table"):
            export_site_data(self.source, self.root / "invalid-target")

    def test_invalid_target_field_facet_and_record_are_rejected(self):
        for index, (field, value, message) in enumerate((
            ("target", "missing", "unknown table, list or product"),
            ("search_fields", ["made-up"], "unknown searchable field"),
            ("facets", ["missing"], "facet_labels"),
        )):
            config = deepcopy(self.config)
            config["pages"][0]["presentation"]["presets"][0][field] = value
            write_bundle(self.source, config, self.content)
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, message):
                export_site_data(self.source, self.root / f"invalid-{index}")
        self.content["pages"]["english"]["presets"]["product-search"]["records"][1]["id"] = "pad"
        write_bundle(self.source, self.config, self.content)
        with self.assertRaisesRegex(ValueError, "unique lowercase"):
            export_site_data(self.source, self.root / "duplicate")

    def test_preview_rejects_invalid_facet_and_preserves_record_bindings_on_rollback(self):
        workspace = self.root / "workspace"
        state = initialize_site(self.source, workspace)
        revision = state["revision"]
        path = ["pages", "english", "presets", "product-search", "records", 0, "facets", "category"]
        change = {"document": "content", "path": path, "value": "unknown"}
        with self.assertRaisesRegex(ValueError, "unknown facet value"):
            preview_site(workspace, revision, [change])
        self.assertEqual(site_status(workspace)["revision"], revision)
        draft = preview_site(workspace, revision, [{**change, "value": "accessories"}])
        active = activate_site(workspace, draft["review_id"])
        self.assertNotEqual(active["revision"], revision)
        self.assertEqual(rollback_site(workspace, active["revision"])["version"], state["version"])


if __name__ == "__main__":
    unittest.main()
