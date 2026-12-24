"""Plumbing for theme defaults: a theme's default decoration set and motion profile, ``none``, overrides, and the CLIs.

Expected values come from ``resolve_look`` and the Theme objects, never from a fixed decoration id. Lanes that
add themes or place decoration sets change those values, and these tests follow them.
"""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))

import render_page
import render_site
from page_design_cache import setUpModule, tearDownModule  # called by the test runner
import template_decoration_sets as sets
import template_decorations
import template_describe
import template_motion_profiles as motion
import template_themes as themes


BRIEF = "B2B analytics SaaS"
SITE_BRIEF = "operations dashboard"
BORING = themes.DEFAULT_THEME
TEMPLATES = [entry["key"] for entry in render_page.library_index()]
SITE_PAGES = [{"template": "landing"}, {"template": "dashboard"}, {"template": "content"}]
SET_ID = next(iter(sets.SETS))
AUTHOR_CSS = ".author-marker { color: inherit; }"


class StyleSource:
    """Stands in for a data folder's author style files."""

    def read_styles(self, slug=None):
        return {"site.css": AUTHOR_CSS} if slug is None else {}


def site_files(root):
    root = Path(root)
    return {path.relative_to(root).as_posix(): path.read_bytes() for path in sorted(root.rglob("*")) if path.is_file()}


def run_script(name, *arguments):
    """Run a renderer CLI in a subprocess. Returns (exit code, stdout, stderr)."""
    env = {**os.environ, "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"}
    result = subprocess.run(
        [sys.executable, "-B", str(SCRIPTS / name), *map(str, arguments)],
        capture_output=True, text=True, encoding="utf-8", env=env, cwd=str(SCRIPTS),
    )
    return result.returncode, result.stdout, result.stderr


def decoration_html(decoration_id, target, theme_id):
    """The CSS a decoration writes on a target, exactly as the theme layer writes it."""
    return template_decorations.decoration_css(decoration_id, themes.target_selector(target, theme_id))


class TempDirTestCase(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)

    def text(self, *parts):
        return self.root.joinpath(*parts).read_text(encoding="utf-8")


class BoringDefaultIdentityTests(TempDirTestCase):
    def test_every_template_is_byte_equal_with_boring_default_and_with_none_options(self):
        for template in TEMPLATES:
            with self.subTest(template=template):
                plain = render_page.render_page(BRIEF, template)
                self.assertEqual(plain, render_page.render_page(BRIEF, template, design_theme=BORING))
                self.assertEqual(
                    plain,
                    render_page.render_page(BRIEF, template, design_theme=BORING,
                                            decoration_set="none", motion_profile="none"),
                )

    def test_a_site_export_with_no_options_equals_boring_default_file_for_file(self):
        exports = {}
        for name, options in (
            ("plain", {}),
            ("boring", {"design_theme": BORING}),
            ("off", {"design_theme": BORING, "decoration_set": "none", "motion_profile": "none"}),
        ):
            render_site.export_site(SITE_BRIEF, self.root / name, pages=SITE_PAGES, style_source=StyleSource(), **options)
            exports[name] = site_files(self.root / name)
        self.assertEqual(exports["plain"], exports["boring"])
        self.assertEqual(exports["plain"], exports["off"])


class ThemeDefaultTests(unittest.TestCase):
    def test_atelier_alone_carries_its_default_set_and_its_default_motion_profile(self):
        theme = themes.THEMES["atelier"]
        look = themes.resolve_look("atelier")
        self.assertEqual(look.theme_id, "atelier")
        self.assertEqual(look.decorations[:len(theme.decorations)], tuple(theme.decorations))
        self.assertEqual(
            look.decorations[len(theme.decorations):],
            tuple(sets.place_set(look.decoration_set, theme)) if look.decoration_set else (),
        )
        self.assertEqual(look.motion_profile, theme.motion_profile)
        html = render_page.render_page(BRIEF, "landing", design_theme="atelier")
        if look.motion_profile is None:
            self.assertNotIn("data-motion-profile", html)
        else:
            self.assertRegex(html, rf'<html [^>]*data-motion-profile="{look.motion_profile}"')
        for decoration_id, target in look.decorations:
            self.assertIn(decoration_html(decoration_id, target, "atelier"), html)

    def test_no_theme_means_no_default_set_or_motion_profile(self):
        look = themes.resolve_look()
        self.assertEqual((look.theme_id, look.decoration_set, look.motion_profile, look.decorations), (None, None, None, ()))
        self.assertNotIn("data-motion-profile", render_page.render_page(BRIEF, "landing"))

    def test_none_turns_off_the_set_and_the_profile_and_keeps_the_theme(self):
        theme = themes.THEMES["atelier"]
        off = themes.resolve_look("atelier", "none", "none")
        self.assertEqual((off.theme_id, off.decoration_set, off.motion_profile), ("atelier", None, None))
        self.assertEqual(off.decorations, tuple(theme.decorations))
        html = render_page.render_page(BRIEF, "landing", design_theme="atelier", decoration_set="none", motion_profile="none")
        self.assertIn('data-design-theme="atelier"', html)
        self.assertNotIn("data-motion-profile", html)
        for decoration_id, target in theme.decorations:
            self.assertIn(decoration_html(decoration_id, target, "atelier"), html)
        default = themes.resolve_look("atelier")
        for pair in default.decorations:
            if pair not in theme.decorations:
                self.assertNotIn(decoration_html(pair[0], pair[1], "atelier"), html)

    def test_explicit_ids_override_the_theme_defaults(self):
        theme = themes.THEMES["atelier"]
        for set_id in sets.SETS:
            with self.subTest(set=set_id):
                look = themes.resolve_look("atelier", set_id)
                self.assertEqual(look.decoration_set, set_id)
                self.assertEqual(look.decorations[:len(theme.decorations)], tuple(theme.decorations))
                placed = tuple(sets.place_set(set_id, theme))
                self.assertEqual(look.decorations[len(theme.decorations):], placed)
                html = render_page.render_page(BRIEF, "landing", design_theme="atelier", decoration_set=set_id)
                for decoration_id, target in placed:
                    self.assertIn(decoration_html(decoration_id, target, "atelier"), html)
        for profile in motion.list_profiles():
            with self.subTest(profile=profile.id):
                self.assertEqual(themes.resolve_look("atelier", None, profile.id).motion_profile, profile.id)
                html = render_page.render_page(BRIEF, "landing", design_theme="atelier", motion_profile=profile.id)
                self.assertRegex(html, rf'<html [^>]*data-motion-profile="{profile.id}"')

    def test_a_set_without_a_theme_renders_on_boring_default(self):
        boring = themes.THEMES[BORING]
        for set_id in sets.SETS:
            with self.subTest(set=set_id):
                look = themes.resolve_look(None, set_id)
                placed = tuple(sets.place_set(set_id, boring))
                self.assertEqual((look.theme_id, look.decoration_set), (BORING, set_id))
                self.assertEqual(look.decorations, placed)
                html = render_page.render_page(BRIEF, "landing", decoration_set=set_id)
                self.assertRegex(html, rf'<html [^>]*data-design-theme="{BORING}"')
                # Only once place_set places decorations is there a layer to check; until then this loop is empty.
                for decoration_id, target in placed:
                    self.assertIn(decoration_html(decoration_id, target, BORING), html)


class ConfigAndSiteFileTests(TempDirTestCase):
    def page_data(self, **config):
        source = self.root / "page-data"
        source.mkdir(exist_ok=True)
        (source / "config.json").write_text(json.dumps({"brief": BRIEF, "template": "landing", **config}), encoding="utf-8")
        (source / "content.json").write_text(json.dumps({"content": None}), encoding="utf-8")
        return source

    def site_data(self, **config):
        source = self.root / "site-data"
        source.mkdir(exist_ok=True)
        (source / "config.json").write_text(
            json.dumps({"brief": SITE_BRIEF, "pages": [{"template": "landing"}], **config}), encoding="utf-8")
        (source / "content.json").write_text(json.dumps({"pages": {}}), encoding="utf-8")
        return source

    def test_page_config_json_carries_decoration_set(self):
        html = render_page.render_page_data(self.page_data(decoration_set=SET_ID))
        self.assertEqual(html, render_page.render_page(BRIEF, "landing", decoration_set=SET_ID))
        self.assertRegex(html, rf'<html [^>]*data-design-theme="{BORING}"')
        off = render_page.render_page_data(self.page_data(design_theme="atelier", decoration_set="none"))
        self.assertEqual(off, render_page.render_page(BRIEF, "landing", design_theme="atelier", decoration_set="none"))
        with self.assertRaisesRegex(ValueError, "config.json.decoration_set"):
            render_page.render_page_data(self.page_data(decoration_set="nope"))
        with self.assertRaisesRegex(ValueError, "config.json.decoration_set"):
            render_page.render_page_data(self.page_data(decoration_set=3))
        with self.assertRaisesRegex(ValueError, "config.json.design_theme"):
            render_page.render_page_data(self.page_data(design_theme="nope"))

    def test_a_site_plan_file_carries_decoration_set_and_the_cli_flag_wins(self):
        plan = self.root / "plan.json"
        plan.write_text(json.dumps({"pages": [{"template": "landing"}], "decoration_set": SET_ID}), encoding="utf-8")
        self.assertEqual(render_site.load_site_plan(plan)["decoration_set"], SET_ID)
        code, _, err = run_script("render_site.py", SITE_BRIEF, "--pages", plan, "--output-dir", self.root / "plan-site")
        self.assertEqual((code, err), (0, ""))
        self.assertIn(f'data-design-theme="{BORING}"', self.text("plan-site", "index.html"))
        plan.write_text(json.dumps({"pages": [{"template": "landing"}], "design_theme": "atelier",
                                    "decoration_set": "none"}), encoding="utf-8")
        code, _, err = run_script("render_site.py", SITE_BRIEF, "--pages", plan, "--decoration-set", SET_ID,
                                  "--output-dir", self.root / "plan-flag")
        self.assertEqual((code, err), (0, ""))
        render_site.export_site(SITE_BRIEF, self.root / "api", pages=[{"template": "landing"}],
                                design_theme="atelier", decoration_set=SET_ID)
        self.assertEqual(site_files(self.root / "plan-flag"), site_files(self.root / "api"))
        plan.write_text(json.dumps({"pages": [{"template": "landing"}], "decoration_set": "nope"}), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "decoration_set"):
            render_site.load_site_plan(plan)

    def test_a_site_data_folder_carries_decoration_set(self):
        render_site.export_site_data(self.site_data(decoration_set=SET_ID), self.root / "from-data")
        self.assertIn(f'data-design-theme="{BORING}"', self.text("from-data", "index.html"))
        self.assertTrue((self.root / "from-data" / "assets" / "design-theme.css").is_file())
        with self.assertRaisesRegex(ValueError, "decoration_set"):
            render_site.export_site_data(self.site_data(decoration_set="nope"), self.root / "bad-data")
        self.assertFalse((self.root / "bad-data").exists())


class CliTests(TempDirTestCase):
    def test_the_decoration_set_flag_renders_a_page_and_none_matches_no_flag(self):
        with_set, plain, none = (self.root / name for name in ("set.html", "plain.html", "none.html"))
        code, _, err = run_script("render_page.py", BRIEF, "--layout", "landing", "--decoration-set", SET_ID,
                                  "--output", with_set)
        self.assertEqual((code, err), (0, ""))
        self.assertIn(f'data-design-theme="{BORING}"', with_set.read_text(encoding="utf-8"))
        run_script("render_page.py", BRIEF, "--layout", "landing", "--output", plain)
        run_script("render_page.py", BRIEF, "--layout", "landing", "--decoration-set", "none", "--output", none)
        self.assertEqual(plain.read_bytes(), none.read_bytes())

    def test_describe_prints_the_same_data_as_describe_text_and_json(self):
        for site, name in ((False, "render_page.py"), (True, "render_site.py")):
            with self.subTest(tool=name):
                code, out, err = run_script(name, "--describe")
                self.assertEqual((code, err), (0, ""))
                self.assertEqual(out.rstrip("\n"), template_describe.describe_text(site=site))
                code, out, err = run_script(name, "--describe", "--json")
                self.assertEqual((code, err), (0, ""))
                self.assertEqual(out.strip(), template_describe.describe_json(site=site))
                self.assertEqual(json.loads(out), template_describe.describe(site=site))

    def test_unknown_ids_fail_and_list_the_known_ids(self):
        output = self.root / "bad.html"
        code, _, err = run_script("render_page.py", BRIEF, "--layout", "landing", "--decoration-set", "nope",
                                  "--output", output)
        self.assertEqual(code, 2)
        for set_id in sets.SETS:
            self.assertIn(set_id, err)
        self.assertFalse(output.exists())
        code, _, err = run_script("render_page.py", BRIEF, "--layout", "landing", "--motion-profile", "nope",
                                  "--output", output)
        self.assertEqual(code, 2)
        for profile in motion.list_profiles():
            self.assertIn(profile.id, err)
        code, _, err = run_script("render_site.py", SITE_BRIEF, "--layout", "landing", "--decoration-set", "nope",
                                  "--output-dir", self.root / "site-bad")
        self.assertEqual(code, 2)
        for set_id in sets.SETS:
            self.assertIn(set_id, err)
        self.assertFalse((self.root / "site-bad").exists())

    def test_read_modes_and_data_folders_reject_the_set_flag(self):
        code, _, err = run_script("render_page.py", "--list", "--decoration-set", SET_ID)
        self.assertEqual(code, 2)
        self.assertIn("--list does not accept rendering options", err)
        code, _, err = run_script("render_page.py", "--describe", "--decoration-set", SET_ID)
        self.assertEqual(code, 2)
        self.assertIn("--describe does not accept rendering options", err)
        source = self.page_data_folder()
        code, _, err = run_script("render_page.py", "--data-dir", source, "--decoration-set", SET_ID,
                                  "--output", self.root / "y.html")
        self.assertEqual(code, 2)
        self.assertIn("--data-dir supplies page settings", err)
        code, _, err = run_script("render_site.py", "--data-dir", self.site_data_folder(), "--decoration-set", SET_ID,
                                  "--output-dir", self.root / "site-data-cli")
        self.assertEqual(code, 2)
        self.assertIn("--data-dir accepts", err)
        code, _, err = run_script("render_site.py", "--list-themes", "--decoration-set", SET_ID)
        self.assertEqual(code, 2)
        self.assertIn("--list-themes does not accept site options", err)
        code, _, err = run_script("render_site.py", "--describe", "--decoration-set", SET_ID)
        self.assertEqual(code, 2)
        self.assertIn("--describe does not accept site options", err)
        code, _, err = run_script("render_site.py", "--json", "--output-dir", self.root / "j")
        self.assertEqual(code, 2)
        self.assertIn("--json requires --list-themes or --describe", err)

    def page_data_folder(self):
        source = self.root / "cli-page"
        source.mkdir(exist_ok=True)
        (source / "config.json").write_text(json.dumps({"brief": BRIEF, "template": "landing"}), encoding="utf-8")
        (source / "content.json").write_text(json.dumps({"content": None}), encoding="utf-8")
        return source

    def site_data_folder(self):
        source = self.root / "cli-site"
        source.mkdir(exist_ok=True)
        (source / "config.json").write_text(
            json.dumps({"brief": SITE_BRIEF, "pages": [{"template": "landing"}]}), encoding="utf-8")
        (source / "content.json").write_text(json.dumps({"pages": {}}), encoding="utf-8")
        return source


if __name__ == "__main__":
    unittest.main()
