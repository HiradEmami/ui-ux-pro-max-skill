"""Plumbing for motion profiles: the render_page and render_site options, layering, assets and CLIs.

These tests pin the contract in docs/superpowers/specs/2026-12-01-motion-profiles-design.md, not the
exact CSS or script of any profile. A profile's own rules are covered by test_template_motion_profiles.py.
"""

import contextlib
import io
import json
from pathlib import Path
import re
import sys
import tempfile
import unittest
from unittest import mock


SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))

import render_page
import render_site
import template_motion_profiles as motion
import template_themes as themes
from preview import MOTION_LAYER, THEME_BASE_LAYER, THEME_LAYER, layer_css, layer_order_css


BRIEF = "B2B analytics SaaS"
SITE_BRIEF = "operations dashboard"
TEMPLATES = [entry["key"] for entry in render_page.library_index()]
PROFILE_IDS = [profile.id for profile in motion.list_profiles()]
AUTHOR_CSS = ".author-marker { color: inherit; }"
SCRIPT_MARKER = "/* motion-runtime-marker */"
MOTION_ORDER = f"@layer {THEME_BASE_LAYER}, {THEME_LAYER}, {MOTION_LAYER};"
NO_MOTION_TRACES = ("data-motion-profile", f"@layer {MOTION_LAYER}", "motion-profile.css", "motion-profile.js")
SITE_PAGES = [{"template": "landing"}, {"template": "dashboard"}, {"template": "content"}]


def run_cli(module, *arguments):
    """Run a CLI main() in process. Returns (exit code, stdout, stderr)."""
    out, err = io.StringIO(), io.StringIO()
    code = 0
    with mock.patch.object(sys, "argv", [module.__name__ + ".py", *map(str, arguments)]):
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                module.main()
            except SystemExit as exit_:
                code = exit_.code
    return code, out.getvalue(), err.getvalue()


class StyleSource:
    """Stands in for a data folder's author style files."""

    def read_styles(self, slug=None):
        return {"site.css": AUTHOR_CSS} if slug is None else {}


def site_files(root):
    root = Path(root)
    return {path.relative_to(root).as_posix(): path.read_bytes() for path in sorted(root.rglob("*")) if path.is_file()}


def style_order(html):
    """The stylesheet hrefs of an exported page, in order."""
    return re.findall(r'<link rel="stylesheet" href="([^"]+)">', html)


class TempDirTestCase(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)

    def text(self, *parts):
        return self.root.joinpath(*parts).read_text(encoding="utf-8")


class ByteIdentityTests(TempDirTestCase):
    def test_no_profile_values_are_the_same_for_every_template(self):
        for template in TEMPLATES:
            with self.subTest(template=template):
                plain = render_page.render_page(BRIEF, template)
                for value in ("", "none"):
                    self.assertEqual(plain, render_page.render_page(BRIEF, template, motion_profile=value))
                self.assertEqual(plain, render_page.render_page(BRIEF, template, motion_profile=None))
                for trace in NO_MOTION_TRACES:
                    self.assertNotIn(trace, plain)

    def test_no_profile_leaves_dark_rtl_and_themed_pages_unchanged(self):
        samples = (
            {"palette_mode": "dark"},
            {"language": "fa", "rtl": True},
            {"design_theme": "atelier"},
            {"design_theme": "atelier", "palette_mode": "dark", "author_css": (AUTHOR_CSS,)},
        )
        for template in ("landing", "dashboard", "content"):
            for options in samples:
                with self.subTest(template=template, options=sorted(options)):
                    if "design_theme" in options:
                        # A theme names a default profile (template_themes.resolve_look): with a theme, no
                        # profile is spelled "none", and leaving the option out (or "") means the default.
                        plain = render_page.render_page(BRIEF, template, motion_profile="none", **options)
                        default = themes.THEMES[options["design_theme"]].motion_profile
                        self.assertEqual(
                            render_page.render_page(BRIEF, template, **options),
                            render_page.render_page(BRIEF, template, motion_profile=default or "none", **options),
                        )
                    else:
                        plain = render_page.render_page(BRIEF, template, **options)
                        self.assertEqual(plain, render_page.render_page(BRIEF, template, motion_profile="none", **options))
                        self.assertEqual(plain, render_page.render_page(BRIEF, template, motion_profile="", **options))
                    for trace in NO_MOTION_TRACES:
                        self.assertNotIn(trace, plain)
        self.assertEqual(
            layer_order_css(), f"@layer {THEME_BASE_LAYER}, {THEME_LAYER};\n",
            "the layer order statement without a profile must not change",
        )

    def test_no_profile_leaves_a_site_export_unchanged(self):
        exports = {}
        for name, value in (("plain", None), ("none", "none"), ("blank", "")):
            kwargs = {} if value is None else {"motion_profile": value}
            render_site.export_site(SITE_BRIEF, self.root / name, pages=SITE_PAGES, style_source=StyleSource(), **kwargs)
            exports[name] = site_files(self.root / name)
        self.assertEqual(exports["plain"], exports["none"])
        self.assertEqual(exports["plain"], exports["blank"])
        self.assertNotIn("assets/motion-profile.css", exports["plain"])
        self.assertNotIn("assets/motion-profile.js", exports["plain"])
        for path, data in exports["plain"].items():
            for trace in NO_MOTION_TRACES:
                self.assertNotIn(trace.encode(), data, path)

    def test_no_profile_leaves_a_themed_site_export_unchanged(self):
        # With a theme, "none" turns the theme's default profile off; no option means the default.
        default = themes.THEMES["atelier"].motion_profile
        for name, value in (("plain", None), ("default", default or "none"), ("none", "none")):
            kwargs = {} if value is None else {"motion_profile": value}
            render_site.export_site(SITE_BRIEF, self.root / name, pages=SITE_PAGES, design_theme="atelier", **kwargs)
        self.assertEqual(site_files(self.root / "plain"), site_files(self.root / "default"))
        self.assertNotIn("uipro-motion", self.text("none", "assets", "design-theme.css"))
        self.assertNotIn("assets/motion-profile.css", site_files(self.root / "none"))


class ProfilePageTests(unittest.TestCase):
    def test_every_profile_renders_every_template_and_sets_the_attribute(self):
        for profile_id in PROFILE_IDS:
            for template in TEMPLATES:
                with self.subTest(profile=profile_id, template=template):
                    html = render_page.render_page(BRIEF, template, motion_profile=profile_id)
                    self.assertEqual(len(re.findall(rf'<html [^>]*data-motion-profile="{profile_id}"', html)), 1)
                    self.assertRegex(html, rf'<html [^>]*data-motion-profile="{profile_id}"')

    def test_the_attribute_sits_on_the_html_element_next_to_the_theme_attribute(self):
        html = render_page.render_page(BRIEF, "landing", design_theme="atelier", motion_profile="calm")
        self.assertRegex(html, r'<html [^>]*data-design-theme="atelier"[^>]* data-motion-profile="calm">')

    def test_a_profile_changes_the_page_only_by_its_own_css_attribute_and_script(self):
        plain = render_page.render_page(BRIEF, "landing")
        with mock.patch.object(render_page, "profile_script", return_value=""):
            for profile_id in PROFILE_IDS:
                html = render_page.render_page(BRIEF, "landing", motion_profile=profile_id)
                stripped = html.replace(f' data-motion-profile="{profile_id}"', "", 1)
                stripped = stripped.replace(motion.profile_css(profile_id, decorated_slots=frozenset()), "", 1)
                self.assertEqual(stripped, plain, profile_id)

    def test_unknown_ids_fail_early_and_list_the_known_ids(self):
        for bad in ("nope", "Lively", " calm"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError) as caught:
                    render_page.render_page(BRIEF, "landing", motion_profile=bad)
                for profile_id in PROFILE_IDS:
                    self.assertIn(profile_id, str(caught.exception))
        with self.assertRaises(ValueError):
            render_page.render_page(BRIEF, "landing", motion_profile=["calm"])
        with self.assertRaises(ValueError):
            render_page.render_page(BRIEF, "landing", motion_profile=3)

    def test_an_unknown_id_fails_before_a_brief_problem_is_rendered(self):
        with mock.patch.object(render_page, "_prepare_page", side_effect=AssertionError("rendered")):
            with self.assertRaises(ValueError):
                render_page.render_page(BRIEF, "landing", motion_profile="nope")


class PageLayeringTests(unittest.TestCase):
    def render(self, **options):
        return render_page.render_page(BRIEF, "landing", author_css=(AUTHOR_CSS,), **options)

    def test_without_a_design_theme_the_profile_css_is_unlayered_and_before_author_css(self):
        for profile_id in PROFILE_IDS:
            with self.subTest(profile=profile_id):
                html = self.render(motion_profile=profile_id)
                css = motion.profile_css(profile_id, decorated_slots=frozenset())
                self.assertNotIn("@layer", html)
                self.assertEqual(html.count(css), 1)
                self.assertLess(html.index(css), html.index(AUTHOR_CSS))
                self.assertGreater(html.index(css), html.index("prefers-reduced-motion"))
                self.assertEqual(html.count(AUTHOR_CSS), 1)
                style = html[html.index("<style>"):html.index("</style>")]
                self.assertTrue(style.rstrip().endswith(AUTHOR_CSS))

    def test_with_a_design_theme_the_profile_css_is_the_last_layer_and_author_css_stays_last(self):
        for profile_id in PROFILE_IDS:
            with self.subTest(profile=profile_id):
                html = self.render(design_theme="atelier", motion_profile=profile_id)
                css = motion.profile_css(profile_id, decorated_slots=render_page.decorated_slots(themes.resolve_look("atelier")))
                wrapped = layer_css(MOTION_LAYER, css)
                self.assertEqual(html.count(MOTION_ORDER), 1)
                self.assertNotIn(f"@layer {THEME_BASE_LAYER}, {THEME_LAYER};", html)
                self.assertEqual(html.count(f"@layer {THEME_LAYER} {{"), 1)
                self.assertEqual(html.count(f"@layer {MOTION_LAYER} {{"), 1)
                self.assertEqual(html.count(wrapped), 1)
                self.assertLess(html.index(MOTION_ORDER), html.index(f"@layer {THEME_BASE_LAYER} {{"))
                self.assertLess(html.index(f"@layer {THEME_BASE_LAYER} {{"), html.index(f"@layer {THEME_LAYER} {{"))
                self.assertLess(html.index(f"@layer {THEME_LAYER} {{"), html.index(wrapped))
                self.assertLess(html.index(wrapped), html.index(AUTHOR_CSS))
                after_motion = html[html.index(wrapped) + len(wrapped):html.index("</style>")]
                self.assertEqual(after_motion.strip(), AUTHOR_CSS)

    def test_a_theme_without_a_profile_keeps_the_two_layer_order(self):
        html = self.render(design_theme="atelier", motion_profile="none")
        self.assertIn(f"@layer {THEME_BASE_LAYER}, {THEME_LAYER};", html)
        self.assertNotIn(f"@layer {MOTION_LAYER}", html)
        self.assertNotIn(f", {MOTION_LAYER}", html)

    def test_the_default_theme_counts_as_no_theme_for_layering(self):
        html = self.render(design_theme="boring-default", motion_profile="calm")
        self.assertNotIn("@layer", html)
        self.assertNotIn("data-design-theme", html)
        self.assertIn('data-motion-profile="calm"', html)

    def test_decorated_slots_come_from_the_theme_decorations(self):
        self.assertEqual(render_page.decorated_slots(None), frozenset())
        self.assertEqual(render_page.decorated_slots(themes.resolve_look("boring-default")), frozenset())
        atelier = render_page.decorated_slots(themes.resolve_look("atelier"))
        # atelier decorates the page, hero, table and quote slots by name and `main section > h2` by selector.
        self.assertTrue({"page", "hero", "table", "quote", "section", "heading"} <= atelier, atelier)
        self.assertNotIn("card", atelier)
        self.assertIsInstance(atelier, frozenset)

    def test_literal_selectors_count_only_the_section_card_and_heading_slots_they_name(self):
        fake = themes.Theme(
            id="slot-probe", name="Probe", summary="Probe.",
            decorations=(("grow-underline", "nav a"), ("heading-rule", "main article > h3"),
                         ("heading-rule", ".plain-card"), ("grow-underline", "card")),
        )
        with mock.patch.dict(themes.THEMES, {"slot-probe": fake}):
            slots = render_page.decorated_slots(themes.resolve_look("slot-probe"))
        self.assertEqual(slots, frozenset({"card", "heading"}))

    def test_the_page_passes_the_decorated_slots_of_the_active_theme(self):
        calls = []
        real = motion.profile_css

        def spy(profile_id, **kwargs):
            calls.append((profile_id, kwargs))
            return real(profile_id, **kwargs)

        with mock.patch.object(render_page, "profile_css", spy):
            render_page.render_page(BRIEF, "landing", design_theme="atelier", motion_profile="calm")
            render_page.render_page(BRIEF, "landing", motion_profile="calm")
        self.assertEqual(calls[0][0], "calm")
        self.assertEqual(calls[0][1], {"decorated_slots": render_page.decorated_slots(themes.resolve_look("atelier"))})
        self.assertEqual(calls[1][1], {"decorated_slots": frozenset()})
        self.assertNotIn("site", calls[0][1])


class PageScriptTests(unittest.TestCase):
    def render(self, needs, runtime=SCRIPT_MARKER, **options):
        with mock.patch.object(render_page, "profile_script", return_value=runtime), \
                mock.patch.object(render_page, "page_needs_script", return_value=needs) as check:
            html = render_page.render_page(BRIEF, "landing", motion_profile="lively", **options)
        return html, check

    def test_the_script_is_inlined_when_the_page_needs_it(self):
        html, check = self.render(True)
        self.assertEqual(html.count(SCRIPT_MARKER), 1)
        self.assertLess(html.index("<body>"), html.index(SCRIPT_MARKER))
        self.assertEqual(check.call_args.args[0], "lively")
        self.assertIn("<main", check.call_args.args[1])
        self.assertNotIn('src="', html[html.index(SCRIPT_MARKER) - 40:html.index(SCRIPT_MARKER)])

    def test_the_script_is_left_out_when_the_page_does_not_need_it(self):
        html, _ = self.render(False)
        self.assertNotIn(SCRIPT_MARKER, html)

    def test_the_script_is_left_out_when_the_profile_has_none(self):
        html, check = self.render(True, runtime="")
        self.assertNotIn("<script>\n\n</script>", html)
        self.assertFalse(re.search(r"<script>\s*</script>", html))

    def test_the_script_cannot_close_its_own_element(self):
        html, _ = self.render(True, runtime="var s = '</script>';")
        self.assertEqual(html.count("</script>"), html.count("<script>"))
        self.assertNotIn("var s = '</script>'", html)

    def test_the_script_follows_a_theme_and_stays_in_the_body(self):
        html, _ = self.render(True, design_theme="atelier")
        self.assertGreater(html.index(SCRIPT_MARKER), html.index("<body>"))
        self.assertEqual(html.count(SCRIPT_MARKER), 1)

    def test_no_profile_never_asks_for_a_script(self):
        with mock.patch.object(render_page, "profile_script", side_effect=AssertionError("called")), \
                mock.patch.object(render_page, "page_needs_script", side_effect=AssertionError("called")):
            html = render_page.render_page(BRIEF, "landing")
        self.assertNotIn("data-motion-profile", html)


class SiteTests(TempDirTestCase):
    def export(self, name="site", **options):
        options.setdefault("pages", SITE_PAGES)
        render_site.export_site(SITE_BRIEF, self.root / name, **options)
        return self.root / name

    def test_a_site_carries_the_attribute_on_every_page_and_the_index(self):
        site = self.export(motion_profile="lively")
        pages = [site / "index.html", *(site / "pages" / slug / "index.html" for slug in ("landing", "dashboard", "content"))]
        for page in pages:
            with self.subTest(page=page.name):
                html = page.read_text(encoding="utf-8")
                self.assertRegex(html, r'<html [^>]*data-motion-profile="lively"')
        for name in ("404.html", "maintenance.html"):
            self.assertFalse((site / name).exists())

    def test_the_profile_css_is_one_shared_file_linked_before_the_author_files(self):
        site = self.export(motion_profile="calm", style_source=StyleSource())
        css = (site / "assets" / "motion-profile.css").read_text(encoding="utf-8")
        self.assertEqual(css, motion.profile_css("calm", site=True, decorated_slots=frozenset()))
        for page, prefix in (("index.html", ""), ("pages/landing/index.html", "../../")):
            order = style_order((site / page).read_text(encoding="utf-8"))
            with self.subTest(page=page):
                self.assertEqual(order.count(prefix + "assets/motion-profile.css"), 1)
                self.assertLess(order.index(prefix + "assets/interaction.css"), order.index(prefix + "assets/motion-profile.css"))
                self.assertLess(order.index(prefix + "assets/motion-profile.css"), order.index(prefix + "assets/site.css"))

    def test_a_themed_site_puts_the_profile_in_the_motion_layer_after_the_theme_layer(self):
        site = self.export(design_theme="atelier", motion_profile="calm", style_source=StyleSource())
        css = (site / "assets" / "motion-profile.css").read_text(encoding="utf-8")
        expected = motion.profile_css("calm", site=True, decorated_slots=render_page.decorated_slots(themes.resolve_look("atelier")))
        self.assertEqual(css, layer_order_css(True) + layer_css(MOTION_LAYER, expected))
        self.assertIn(MOTION_ORDER, css)
        for page, prefix in (("index.html", ""), ("pages/content/index.html", "../../")):
            order = style_order((site / page).read_text(encoding="utf-8"))
            with self.subTest(page=page):
                self.assertLess(order.index(prefix + "assets/design-theme.css"), order.index(prefix + "assets/motion-profile.css"))
                self.assertLess(order.index(prefix + "assets/motion-profile.css"), order.index(prefix + "assets/site.css"))
        # The theme file and the other layers are the same as without a profile.
        self.export("bare", design_theme="atelier", style_source=StyleSource())
        for name in ("assets/design-theme.css", "assets/base.css", "assets/interaction.css", "assets/theme.css"):
            self.assertEqual((site / name).read_bytes(), (self.root / "bare" / name).read_bytes(), name)

    def test_site_css_uses_the_site_flag(self):
        calls = []
        real = motion.profile_css

        def spy(profile_id, **kwargs):
            calls.append(kwargs)
            return real(profile_id, **kwargs)

        with mock.patch.object(render_site, "profile_css", spy):
            self.export(motion_profile="lively")
        self.assertEqual(calls, [{"site": True, "decorated_slots": frozenset()}])

    def test_the_script_is_a_shared_file_linked_only_where_it_is_needed(self):
        with mock.patch.object(render_site, "profile_script", return_value=SCRIPT_MARKER), \
                mock.patch.object(render_site, "page_needs_script", side_effect=lambda pid, body: "data-redesign-track=\"editorial\"" in body):
            site = self.export(motion_profile="lively")
        self.assertEqual((site / "assets" / "motion-profile.js").read_text(encoding="utf-8"), SCRIPT_MARKER + "\n")
        linked = {
            slug: 'src="../../assets/motion-profile.js"' in (site / "pages" / slug / "index.html").read_text(encoding="utf-8")
            for slug in ("landing", "dashboard", "content")
        }
        self.assertEqual(linked, {"landing": True, "dashboard": False, "content": True})
        self.assertNotIn(SCRIPT_MARKER, (site / "pages" / "landing" / "index.html").read_text(encoding="utf-8"))

    def test_no_script_file_when_no_page_needs_it(self):
        with mock.patch.object(render_site, "profile_script", return_value=SCRIPT_MARKER), \
                mock.patch.object(render_site, "page_needs_script", return_value=False):
            site = self.export(motion_profile="lively")
        self.assertFalse((site / "assets" / "motion-profile.js").exists())
        for html in site.rglob("*.html"):
            self.assertNotIn("motion-profile.js", html.read_text(encoding="utf-8"))

    def test_the_index_links_the_script_when_it_needs_it(self):
        with mock.patch.object(render_site, "profile_script", return_value=SCRIPT_MARKER), \
                mock.patch.object(render_site, "page_needs_script", return_value=True):
            site = self.export(motion_profile="lively")
        index = (site / "index.html").read_text(encoding="utf-8")
        self.assertIn('<script src="assets/motion-profile.js" defer></script>', index)
        self.assertIn('<script src="index.js" defer></script>', index)
        self.assertLess(index.index("index.js"), index.index("assets/motion-profile.js"))
        for slug in ("landing", "dashboard", "content"):
            page = (site / "pages" / slug / "index.html").read_text(encoding="utf-8")
            self.assertIn('<script src="../../assets/motion-profile.js" defer></script>', page)

    def test_the_site_never_touches_a_script_for_a_profile_without_one(self):
        with mock.patch.object(render_site, "profile_script", return_value=""):
            site = self.export(motion_profile="lively")
        self.assertFalse((site / "assets" / "motion-profile.js").exists())

    def test_a_switchable_site_and_a_layout_site_accept_a_profile(self):
        site = self.export("switch", themes={}, design_theme="atelier", motion_profile="playful")
        self.assertIn('data-motion-profile="playful"', self.text("switch", "index.html"))
        layout = self.export("layout", layout={}, motion_profile="calm")
        self.assertIn('data-motion-profile="calm"', (layout / "pages" / "landing" / "index.html").read_text(encoding="utf-8"))
        self.assertTrue((site / "assets" / "motion-profile.css").is_file())

    def test_every_profile_exports_a_site(self):
        for profile_id in PROFILE_IDS:
            with self.subTest(profile=profile_id):
                site = self.export(f"site-{profile_id}", motion_profile=profile_id)
                self.assertIn(f'data-motion-profile="{profile_id}"', (site / "index.html").read_text(encoding="utf-8"))

    def test_unknown_ids_fail_before_anything_is_written(self):
        with self.assertRaises(ValueError) as caught:
            render_site.export_site(SITE_BRIEF, self.root / "bad", pages=SITE_PAGES, motion_profile="nope")
        for profile_id in PROFILE_IDS:
            self.assertIn(profile_id, str(caught.exception))
        self.assertFalse((self.root / "bad").exists())


class ConfigAndCliTests(TempDirTestCase):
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

    def test_page_config_json_motion_profile(self):
        html = render_page.render_page_data(self.page_data(motion_profile="calm"))
        self.assertIn('data-motion-profile="calm"', html)
        self.assertEqual(
            html, render_page.render_page(BRIEF, "landing", motion_profile="calm"),
        )
        plain = render_page.render_page_data(self.page_data())
        for value in ("none", ""):
            self.assertEqual(plain, render_page.render_page_data(self.page_data(motion_profile=value)))
        with self.assertRaisesRegex(ValueError, "motion_profile"):
            render_page.render_page_data(self.page_data(motion_profile="nope"))
        with self.assertRaisesRegex(ValueError, "motion_profile"):
            render_page.render_page_data(self.page_data(motion_profile=3))

    def test_page_config_json_motion_profile_works_with_a_theme(self):
        html = render_page.render_page_data(self.page_data(motion_profile="lively", design_theme="atelier"))
        self.assertIn(MOTION_ORDER, html)

    def test_site_data_folder_motion_profile(self):
        render_site.export_site_data(self.site_data(motion_profile="calm"), self.root / "from-data")
        self.assertTrue((self.root / "from-data" / "assets" / "motion-profile.css").is_file())
        self.assertIn('data-motion-profile="calm"', self.text("from-data", "index.html"))
        with self.assertRaisesRegex(ValueError, "motion_profile"):
            render_site.export_site_data(self.site_data(motion_profile="nope"), self.root / "bad-data")
        self.assertFalse((self.root / "bad-data").exists())

    def test_site_plan_file_motion_profile_and_the_cli_flag_wins(self):
        plan = self.root / "plan.json"
        plan.write_text(json.dumps({"pages": [{"template": "landing"}], "motion_profile": "calm"}), encoding="utf-8")
        self.assertEqual(render_site.load_site_plan(plan)["motion_profile"], "calm")
        code, _, err = run_cli(render_site, SITE_BRIEF, "--pages", plan, "--output-dir", self.root / "plan-site")
        self.assertEqual((code, err), (0, ""))
        self.assertIn('data-motion-profile="calm"', self.text("plan-site", "index.html"))
        code, _, err = run_cli(render_site, SITE_BRIEF, "--pages", plan, "--motion-profile", "lively",
                               "--output-dir", self.root / "plan-flag")
        self.assertEqual((code, err), (0, ""))
        self.assertIn('data-motion-profile="lively"', self.text("plan-flag", "index.html"))
        plan.write_text(json.dumps({"pages": [{"template": "landing"}], "motion_profile": "nope"}), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "motion_profile"):
            render_site.load_site_plan(plan)

    def test_page_cli_lists_profiles_as_text_and_json(self):
        code, out, err = run_cli(render_page, "--list-motion-profiles")
        self.assertEqual((code, err), (0, ""))
        for profile_id in PROFILE_IDS:
            self.assertIn(profile_id, out)
        code, out, _ = run_cli(render_page, "--list-motion-profiles", "--json")
        self.assertEqual(code, 0)
        listed = json.loads(out)["profiles"]
        self.assertEqual([profile["id"] for profile in listed], PROFILE_IDS)

    def test_page_cli_renders_with_a_profile_and_none_matches_no_profile(self):
        with_profile, plain, none = (self.root / name for name in ("profile.html", "plain.html", "none.html"))
        code, _, err = run_cli(render_page, BRIEF, "--layout", "landing", "--motion-profile", "lively",
                               "--design-theme", "atelier", "--output", with_profile)
        self.assertEqual((code, err), (0, ""))
        default = self.root / "default.html"
        run_cli(render_page, BRIEF, "--layout", "landing", "--design-theme", "atelier", "--output", plain)
        run_cli(render_page, BRIEF, "--layout", "landing", "--design-theme", "atelier", "--motion-profile",
                themes.THEMES["atelier"].motion_profile or "none", "--output", default)
        run_cli(render_page, BRIEF, "--layout", "landing", "--design-theme", "atelier", "--motion-profile", "none",
                "--output", none)
        self.assertIn('data-motion-profile="lively"', with_profile.read_text(encoding="utf-8"))
        # No option means the theme's default profile; "none" turns it off, leaving no motion at all.
        self.assertEqual(plain.read_bytes(), default.read_bytes())
        self.assertNotIn("data-motion-profile", none.read_text(encoding="utf-8"))

    def test_page_cli_errors_are_specific(self):
        code, _, err = run_cli(render_page, BRIEF, "--layout", "landing", "--motion-profile", "nope",
                               "--output", self.root / "x.html")
        self.assertEqual(code, 2)
        for profile_id in PROFILE_IDS:
            self.assertIn(profile_id, err)
        self.assertFalse((self.root / "x.html").exists())
        code, _, err = run_cli(render_page, "--list-motion-profiles", "--motion-profile", "calm")
        self.assertEqual(code, 2)
        self.assertIn("--list-motion-profiles does not accept rendering options", err)
        code, _, err = run_cli(render_page, "--list-motion-profiles", "--list")
        self.assertEqual(code, 2)
        code, _, err = run_cli(render_page, "--data-dir", self.page_data(), "--motion-profile", "calm",
                               "--output", self.root / "y.html")
        self.assertEqual(code, 2)
        self.assertIn("--data-dir supplies page settings", err)
        code, _, err = run_cli(render_page, "--example", "landing", "--json")
        self.assertEqual((code, err.strip().splitlines()[-1]), (2, "render_page.py: error: --json requires --list"))

    def test_site_cli_flag_and_errors(self):
        code, _, err = run_cli(render_site, SITE_BRIEF, "--layout", "landing", "--motion-profile", "calm",
                               "--design-theme", "atelier", "--output-dir", self.root / "cli")
        self.assertEqual((code, err), (0, ""))
        self.assertIn(MOTION_ORDER, self.text("cli", "assets", "motion-profile.css"))
        code, _, err = run_cli(render_site, SITE_BRIEF, "--layout", "landing", "--motion-profile", "nope",
                               "--output-dir", self.root / "cli-bad")
        self.assertEqual(code, 2)
        for profile_id in PROFILE_IDS:
            self.assertIn(profile_id, err)
        self.assertFalse((self.root / "cli-bad").exists())
        code, _, err = run_cli(render_site, "--data-dir", self.site_data(), "--motion-profile", "calm",
                               "--output-dir", self.root / "cli-data")
        self.assertEqual(code, 2)
        self.assertIn("--data-dir accepts", err)
        code, _, err = run_cli(render_site, "--apply-theme", "--output-dir", self.root / "cli", "--motion-profile", "calm")
        self.assertEqual(code, 2)
        self.assertIn("--apply-theme accepts", err)
        code, _, err = run_cli(render_site, "--list-themes", "--motion-profile", "calm")
        self.assertEqual(code, 2)
        self.assertIn("--list-themes does not accept site options", err)

    def test_site_cli_none_matches_no_profile(self):
        run_cli(render_site, SITE_BRIEF, "--layout", "landing", "--output-dir", self.root / "a")
        run_cli(render_site, SITE_BRIEF, "--layout", "landing", "--motion-profile", "none", "--output-dir", self.root / "b")
        self.assertEqual(site_files(self.root / "a"), site_files(self.root / "b"))


if __name__ == "__main__":
    unittest.main()
