"""Tests for template_describe: the size budgets, and that the text and JSON list the whole template system."""

import io
import json
import re
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock


SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))

import render_page
import template_decoration_sets
import template_describe as describe
import template_materials
import template_motion_profiles as motion
import template_themes as themes


TOOLS = ((False, "render_page.py"), (True, "render_site.py"))


def item_line(identifier):
    """The start of a text line that lists one item: two spaces, the id, then a colon."""
    return rf"(?m)^  {re.escape(identifier)}: "


class DescribeBudgetTests(unittest.TestCase):
    def test_text_and_json_fit_their_budgets_for_both_tools(self):
        for site, tool in TOOLS:
            with self.subTest(tool=tool):
                text = describe.describe_text(site=site)
                payload = describe.describe_json(site=site)
                self.assertLessEqual(len(text), describe.TEXT_BUDGET)
                self.assertLessEqual(len(payload), describe.JSON_BUDGET)


class DescribeContentTests(unittest.TestCase):
    def test_every_template_key_is_listed_in_the_text_and_the_json(self):
        keys = [entry["key"] for entry in render_page.library_index()]
        for site, tool in TOOLS:
            with self.subTest(tool=tool):
                text = describe.describe_text(site=site)
                data = json.loads(describe.describe_json(site=site))
                self.assertEqual([item["key"] for item in data["templates"]["items"]], keys)
                for key in keys:
                    self.assertRegex(text, item_line(key))

    def test_every_theme_profile_set_and_material_is_listed(self):
        for site, tool in TOOLS:
            with self.subTest(tool=tool):
                text = describe.describe_text(site=site)
                data = json.loads(describe.describe_json(site=site))
                groups = (
                    ("themes", themes.list_themes()),
                    ("motion_profiles", motion.list_profiles()),
                    ("decoration_sets", template_decoration_sets.list_sets()),
                    ("materials", template_materials.list_materials()),
                )
                for section, registry in groups:
                    ids = [item["id"] for item in data[section]["items"]]
                    self.assertEqual(ids, [entry.id for entry in registry], section)
                    for entry in registry:
                        self.assertRegex(text, item_line(entry.id), section)

    def test_each_theme_line_states_its_material_and_defaults(self):
        text = describe.describe_text(site=False)
        for theme in themes.list_themes():
            with self.subTest(theme=theme.id):
                expected = (
                    f"Material {theme.material}, default set {theme.decoration_set or 'none'}, "
                    f"default motion {theme.motion_profile or 'none'}."
                )
                self.assertRegex(text, item_line(theme.id) + r".*" + re.escape(expected))

    def test_the_text_names_the_flags_of_themes_profiles_and_sets(self):
        for site, _ in TOOLS:
            text = describe.describe_text(site=site)
            self.assertIn("--design-theme ID", text)
            self.assertIn("--motion-profile ID|none", text)
            self.assertIn("--decoration-set ID|none", text)
        self.assertIn("material field", describe.describe_text(site=False))

    def test_the_flags_that_promise_json_accept_it(self):
        line = next(flag for flag in describe.describe(site=False)["flags"] if "add --json" in flag)
        promised, _, rest = line.partition(": add --json for JSON")
        self.assertEqual(rest, "; --example KEY prints JSON content")
        self.assertEqual(promised.split(", "), ["--list", "--list-themes", "--list-motion-profiles", "--describe"])
        for arguments in (*([flag, "--json"] for flag in promised.split(", ")), ["--example", "dashboard"]):
            with self.subTest(arguments=arguments), io.StringIO() as output:
                with mock.patch.object(sys, "argv", ["render_page.py", *arguments]), redirect_stdout(output):
                    render_page.main()
                self.assertTrue(json.loads(output.getvalue()))

    def test_each_tool_names_itself_and_its_own_main_flags(self):
        page = describe.describe_text(site=False)
        site = describe.describe_text(site=True)
        self.assertTrue(page.startswith("render_page.py"))
        self.assertTrue(site.startswith("render_site.py"))
        self.assertIn("--layout KEY --output FILE", page)
        self.assertNotIn("--pages FILE", page)
        self.assertIn("--output-dir DIR", site)
        self.assertIn("--pages FILE", site)
        self.assertIn("--preset ID", site)

    def test_the_json_is_compact_and_holds_the_same_data_as_describe(self):
        for site, tool in TOOLS:
            with self.subTest(tool=tool):
                payload = describe.describe_json(site=site)
                self.assertEqual(json.dumps(json.loads(payload), ensure_ascii=True, separators=(",", ":")), payload)
                self.assertEqual(json.loads(payload), describe.describe(site=site))
                self.assertEqual(describe.describe(site=site)["tool"], tool)

    def test_the_text_has_no_trailing_newline(self):
        for site, _ in TOOLS:
            self.assertFalse(describe.describe_text(site=site).endswith("\n"))


class StarterPointerTests(unittest.TestCase):
    def test_the_page_description_names_the_starter_pages_first(self):
        from template_starter import KINDS

        flags = describe.describe(site=False)["flags"]
        self.assertIn("--starters", flags[0])
        self.assertIn(f"{len(KINDS)} kinds", flags[0])
        self.assertNotIn("--starters", describe.describe_text(site=True))


if __name__ == "__main__":
    unittest.main()
