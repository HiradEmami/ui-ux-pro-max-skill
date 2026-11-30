"""Regression tests for the editable HTML template catalog."""

from collections import Counter
from html import escape
from html.parser import HTMLParser
import json
from pathlib import Path
import subprocess
import sys
import unittest


SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))

from render_page import library_index, page_example, render_page
from palette_specimens import landing_specimen
from template_catalog import CATALOG
from template_library import _REDESIGN_MODULES, catalog_page_style, catalog_specimen, catalog_workflow_styles
from template_workflow_discovery import WORKFLOWS as DISCOVERY
from template_workflow_operations import WORKFLOWS as OPERATIONS
from template_workflow_services import WORKFLOWS as SERVICES


class PageMarkup(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = []

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))


class HtmlTemplateLibraryTests(unittest.TestCase):
    def test_catalog_contains_distinct_compositions_across_families(self):
        entries = library_index()
        self.assertEqual(201, len(entries))
        self.assertEqual(201, len({entry["key"] for entry in entries}))
        self.assertEqual(
            {
                "Commerce": 7, "Accounts": 5, "Product": 8, "Workspaces": 6,
                "Publishing": 6, "Support": 4, "Community": 4,
                "Education": 7, "Careers": 6, "Public services": 7,
                "Events": 7, "Hospitality": 6, "Nonprofits": 7,
                "Finance": 7, "Health and wellness": 7, "Property": 6,
                "Research": 6, "Libraries and museums": 6, "Environment": 5,
                "Media and entertainment": 6, "Creative services": 6, "Transportation": 5,
                "Manufacturing": 6, "Logistics": 5, "Recreation": 5,
                "Agent collaboration": 6, "Delivery dashboards": 6, "Engineering workflows": 7,
                "Project reporting": 6, "Quality and incidents": 6, "Release and delivery": 7,
                "Risk and dependencies": 6, "Team communication": 7,
            },
            Counter(entry["family"] for entry in entries),
        )
        signatures = {(entry.layout, tuple(section.kind for section in entry.sections)) for entry in CATALOG}
        self.assertEqual(197, len(signatures))

    def test_every_catalog_key_has_one_redesigned_composition(self):
        declared = [key for _, module in _REDESIGN_MODULES for key in module.KEYS]
        self.assertCountEqual((entry.key for entry in CATALOG), declared)

    def test_workspace_design_retains_roles_when_a_section_is_hidden(self):
        html = catalog_specimen("work-project-overview", presentation={"sections": {"hide": ["section-1"]}})
        self.assertIn('data-workspace-role="roadmap"><section id="template-section-2"', html)
        self.assertIn('data-workspace-role="metadata"><section id="template-section-3"', html)
        self.assertNotIn('id="template-section-1"', html)

    def test_all_examples_render_with_local_targets(self):
        for entry in library_index():
            key = entry["key"]
            with self.subTest(template=key):
                page = render_page("operations dashboard", key, content=page_example(key))
                self.assertIn("--color-primary:", page)
                markup = PageMarkup()
                markup.feed(page)
                self.assertEqual(1, sum(tag == "h1" for tag, _ in markup.tags))
                self.assertEqual(1, sum(tag == "main" for tag, _ in markup.tags))
                main = next(attrs for tag, attrs in markup.tags if tag == "main")
                self.assertIn(main.get("data-redesign-track"), ("commerce", "workspaces", "editorial", "reports"))
                self.assertEqual(key, main.get("data-fieldwork-page"))
                ids = Counter(attrs["id"] for _, attrs in markup.tags if "id" in attrs)
                self.assertTrue(all(count == 1 for count in ids.values()))
                for tag, attrs in markup.tags:
                    for attr in ("aria-labelledby", "aria-describedby", "for"):
                        if attr in attrs:
                            self.assertTrue(all(target in ids for target in attrs[attr].split()))
                    if tag == "a" and "href" in attrs:
                        self.assertTrue(attrs["href"].startswith("#"), attrs["href"])
                        self.assertIn(attrs["href"][1:], ids)
                    self.assertFalse(any(
                        attrs.get(attr, "").startswith(("https:", "http:", "//")) for attr in ("src", "href")
                    ))


    def test_three_workflows_use_dedicated_styles_and_compositions(self):
        variants = {
            "account-sign-in": "catalog-sign-in",
            "shop-checkout": "catalog-checkout",
            "dev-report-owner-weekly": "catalog-weekly-report",
        }
        for key, class_name in variants.items():
            with self.subTest(key=key):
                markup = PageMarkup()
                markup.feed(catalog_specimen(key, include_navigation=False))
                main = next(attrs for tag, attrs in markup.tags if tag == "main")
                self.assertIn(class_name, main["class"].split())
                self.assertIn("." + class_name, catalog_page_style(key))
                self.assertFalse(any(
                    "catalog-structure" in attrs.get("class", "").split()
                    for _, attrs in markup.tags
                ))
                self.assertFalse(any(tag == "nav" for tag, _ in markup.tags))
        self.assertEqual("", catalog_page_style("account-sign-up"))
        self.assertIn("data-template-workflow", catalog_specimen("account-sign-up"))

    def test_purpose_profiles_cover_the_catalog_without_overlap(self):
        declared = [key for group in (DISCOVERY, OPERATIONS, SERVICES) for key in group]
        purpose_built = {"account-sign-in", "shop-checkout", "dev-report-owner-weekly"}
        self.assertCountEqual([entry.key for entry in CATALOG if entry.key not in purpose_built], declared)
        profiles = {**DISCOVERY, **OPERATIONS, **SERVICES}
        self.assertGreaterEqual(len(set(profiles.values())), 20)
        for key, expected in profiles.items():
            with self.subTest(key=key):
                markup = PageMarkup()
                markup.feed(catalog_specimen(key, include_navigation=False))
                main = next(attrs for tag, attrs in markup.tags if tag == "main")
                self.assertEqual(expected, main["data-template-workflow"])
                html_sections = [attrs["id"] for tag, attrs in markup.tags if tag == "section" and "id" in attrs]
                count = len(page_example(key)["sections"])
                self.assertCountEqual([f"template-section-{i + 1}" for i in range(count)], html_sections)
                self.assertFalse(any(tag == "nav" for tag, _ in markup.tags))
        sheets = [catalog_workflow_styles((next(iter(group)),)) for group in (DISCOVERY, OPERATIONS, SERVICES)]
        self.assertTrue(all(sheets))
        self.assertEqual(catalog_workflow_styles(declared), "".join(sheets))

    def test_dedicated_compositions_accept_arbitrary_valid_sections(self):
        for key in ("account-sign-in", "shop-checkout", "dev-report-owner-weekly"):
            with self.subTest(key=key):
                content = page_example(key)
                content["sections"] = [
                    {"kind": "list", "title": "One <section>", "rows": [["First", "Details"]]},
                    {"kind": "list", "title": "Two <section>", "rows": [["Second", "Details"]]},
                ]
                html = catalog_specimen(key, content=content, rtl=True)
                markup = PageMarkup()
                markup.feed(html)
                sections = [attrs["id"] for tag, attrs in markup.tags if tag == "section" and "id" in attrs]
                self.assertCountEqual(["template-section-1", "template-section-2"], sections)
                for tag, attrs in markup.tags:
                    if tag == "a":
                        self.assertIn(attrs["href"][1:], sections)
                self.assertIn("One &lt;section&gt;", html)
                self.assertIn("Two &lt;section&gt;", html)

    def test_selected_palette_remains_available_on_expanded_templates(self):
        template = next(entry for entry in library_index() if entry["family"] == "Public services")
        page = render_page(
            "operations dashboard", template["key"], content=page_example(template["key"]),
            brand_colors=["#2563EB"], palette_mode="light", palette_id="generated-deeper",
        )
        self.assertIn("--color-primary: #1249C2", page)

    def test_statistics_render_labels_as_terms(self):
        content = page_example("environment-energy-inventory")
        stats = next(section for section in content["sections"] if section["kind"] == "stats")
        table = next(section for section in content["sections"] if section["kind"] == "table")
        value, label = stats["rows"][0]
        self.assertEqual(len(table["rows"]) - 1, int(value))
        page = render_page("energy inventory dashboard", "environment-energy-inventory", content=content)
        self.assertIn(f"<dt>{escape(label)}</dt><dd>{escape(value)}</dd>", page)

    def test_support_help_action_opens_real_topic_browsing(self):
        page = render_page("support help center", "support-help-center")
        markup = PageMarkup()
        markup.feed(page)
        action = next(attrs for tag, attrs in markup.tags if tag == "a" and attrs.get("class") == "catalog-button")
        section = next(attrs for tag, attrs in markup.tags if tag == "section" and attrs["id"] == action["href"][1:])
        self.assertEqual("cards", section["data-section-kind"])
        self.assertIn("Search field preview", page)

    def test_public_actions_keep_native_destinations_and_native_defaults(self):
        for key in ("account-sign-in", "account-recovery", "product-pricing", "creative-project-inquiry",
                    "support-help-center", "support-ticket", "support-return-guide"):
            with self.subTest(template=key):
                sample = page_example(key)
                page = render_page("public template preview", key, content=sample)
                self.assertIn(f'href="#template-section-1">{escape(sample["action"])}</a>', page)
                configured = dict(sample, action_url="../destination/index.html")
                page = render_page("public template preview", key, content=configured)
                self.assertIn(f'href="../destination/index.html" data-preset-nav-link>{escape(sample["action"])}</a>', page)
                with self.assertRaises(ValueError):
                    render_page("public template preview", key, content=dict(sample, action_url="javascript:alert(1)"))
        page = render_page("public template preview", "account-recovery")
        self.assertLess(page.index(">Recovery email</h2>"), page.index(">Account recovery</h2>"))
        page = render_page("public template preview", "support-help-center")
        self.assertLess(page.index(">Popular questions</h2>"), page.index(">Search field preview</h2>"))

    def test_catalog_marks_rtl_controls_and_keeps_content_language(self):
        page = render_page("checkout shipping ecommerce", "shop-checkout", rtl=True)
        markup = PageMarkup()
        markup.feed(page)
        main = next(attrs for tag, attrs in markup.tags if tag == "main")
        nav = next(attrs for tag, attrs in markup.tags if tag == "nav")
        form = next(attrs for tag, attrs in markup.tags if tag == "form")
        button = next(attrs for tag, attrs in markup.tags if tag == "button")
        self.assertEqual(("en", "rtl"), (main["lang"], main["dir"]))
        self.assertEqual("fa", nav["lang"])
        self.assertEqual("fa", button["lang"])
        self.assertIn("disabled", button)
        self.assertEqual("dialog", form["method"])
        self.assertNotIn("novalidate", form)

    def test_sample_forms_group_fields_and_link_their_help(self):
        for key in ("shop-checkout", "account-sign-in", "creative-project-inquiry", "wellness-session-request"):
            with self.subTest(template=key):
                markup = PageMarkup()
                markup.feed(render_page("local form preview", key))
                group = next(attrs for tag, attrs in markup.tags if tag == "fieldset")
                heading_ids = {attrs["id"] for tag, attrs in markup.tags if tag == "h2"}
                self.assertIn(group["aria-labelledby"], heading_ids)
                labels = {attrs["for"] for tag, attrs in markup.tags if tag == "label"}
                hints = {attrs["id"] for tag, attrs in markup.tags if tag == "small" and "id" in attrs}
                errors = {attrs["id"] for tag, attrs in markup.tags if attrs.get("class") == "catalog-error"}
                for tag, attrs in markup.tags:
                    if tag in {"input", "textarea"}:
                        self.assertIn(attrs["id"], labels)
                        self.assertEqual(f'{attrs["id"]}-hint', attrs["aria-describedby"])
                        self.assertIn(attrs["aria-describedby"], hints)
                        self.assertIn(f'{attrs["id"]}-error', errors)
                        self.assertNotIn("aria-invalid", attrs)

    def test_builtin_example_is_independent(self):
        first = page_example("dashboard")
        first["metrics"][0]["value"] = "edited"
        self.assertNotEqual("edited", page_example("dashboard")["metrics"][0]["value"])
        self.assertIsNot(page_example("landing"), page_example("landing"))
        self.assertIsNot(page_example("content"), page_example("content"))

    def test_owner_decisions_and_agent_handoffs_keep_needed_context(self):
        decision_rows = []
        for key in ("dev-report-owner-weekly", "dev-dashboard-sprint-health"):
            example = page_example(key)
            rows = [row for section in example["sections"] if section["kind"] == "callout"
                    for row in section["rows"] if row[0].startswith("Option ")]
            self.assertEqual([row[0] for row in rows], ["Option A (recommended)", "Option B"])
            decision_rows.append(rows)
        self.assertEqual(decision_rows[0], decision_rows[1])
        for key in ("agent-task-brief", "agent-progress-checkpoint", "agent-to-developer-handoff"):
            with self.subTest(key=key):
                text = json.dumps(page_example(key))
                for required in ("REP-214", "DEC-214", "report-empty-214", "report-populated-214", "Clear filters"):
                    self.assertIn(required, text)

    def test_empty_landing_and_fractional_form_fields(self):
        fixture = page_example("landing")
        fixture["features"] = []
        self.assertIn('<p data-empty-state>No features yet.</p>', landing_specimen(content=fixture))
        self.assertIn('type="number" step="any"', catalog_specimen("finance-expense-claim"))
        self.assertNotIn('step="any"', catalog_specimen("product-demo"))

    def test_invalid_unicode_reports_the_content_field(self):
        content = page_example("dev-report-owner-weekly")
        content["description"] += chr(0xD800)
        with self.assertRaisesRegex(ValueError, "content.description contains invalid Unicode"):
            render_page("software delivery report", "dev-report-owner-weekly", content=content)

    def test_cli_list_example_and_render(self):
        argv = [sys.executable, str(SCRIPTS / "render_page.py")]
        listed = subprocess.run(
            [*argv, "--list", "--json"], check=True, capture_output=True, encoding="utf-8"
        )
        self.assertEqual(library_index(), json.loads(listed.stdout)["templates"])
        example = subprocess.run(
            [*argv, "--example", "shop-checkout"], check=True, capture_output=True, encoding="utf-8"
        )
        self.assertEqual(page_example("shop-checkout"), json.loads(example.stdout))
        for options in (
            ("--example", "shop-checkout", "--output", "example.html"),
            ("--list", "--rtl"),
        ):
            with self.subTest(options=options):
                rejected = subprocess.run([*argv, *options], capture_output=True)
                self.assertEqual(2, rejected.returncode)
                self.assertIn(b"does not accept rendering options", rejected.stderr)
        invalid = subprocess.run([*argv, "brief", "--layout", "shop-checkout"], capture_output=True)
        self.assertNotEqual(0, invalid.returncode)
        self.assertIn(b"--output", invalid.stderr)

    def test_custom_content_is_escaped_and_bad_sections_are_rejected(self):
        content = page_example("shop-checkout")
        content["title"] = "ثبت <script> & سفارش"
        page = render_page("checkout shipping ecommerce", "shop-checkout", content=content, rtl=True)
        self.assertIn("ثبت &lt;script&gt; &amp; سفارش", page)
        self.assertIn('lang="fa" dir="rtl"', page)
        with self.assertRaisesRegex(ValueError, "needs 3 text values"):
            content["sections"][0]["rows"][0] = ["Name", "text"]
            render_page("checkout shipping ecommerce", "shop-checkout", content=content)


if __name__ == "__main__":
    unittest.main()
