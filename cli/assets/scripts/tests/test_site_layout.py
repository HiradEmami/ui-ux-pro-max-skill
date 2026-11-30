"""Regression coverage for the shared site shell and per-page layout overrides."""

from collections import Counter
from html.parser import HTMLParser
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from urllib.parse import urlsplit


SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))

from render_page import library_index
from render_site import export_site


class LayoutMarkup(HTMLParser):
    VOID_TAGS = frozenset("area base br col embed hr img input link meta param source track wbr".split())

    def __init__(self, path):
        super().__init__()
        self.path = path
        self.tags = []
        self.ancestors = []
        self.feed(path.read_text(encoding="utf-8"))
        self.close()

    @staticmethod
    def has_class(attrs, name):
        return name in attrs.get("class", "").split()

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        self.tags.append((tag, attrs, tuple(self.ancestors)))
        if tag not in self.VOID_TAGS:
            self.ancestors.append((tag, attrs))

    def handle_startendtag(self, tag, attributes):
        self.handle_starttag(tag, attributes)
        self.handle_endtag(tag)

    def handle_endtag(self, tag):
        for index in range(len(self.ancestors) - 1, -1, -1):
            if self.ancestors[index][0] == tag:
                del self.ancestors[index:]
                return

    def find(self, tag=None, *, name=None, within=None):
        return [
            attrs for node, attrs, ancestors in self.tags
            if (tag is None or node == tag)
            and (name is None or self.has_class(attrs, name))
            and (within is None or any(self.has_class(parent, within) for _, parent in ancestors))
        ]


class SiteLayoutTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.site = self.root / "site"

    def page(self, slug):
        return LayoutMarkup(self.site / "pages" / slug / "index.html")

    def assert_assets(self, markup, *, home=False):
        shared = "assets/" if home else "../../assets/"
        css = "index.css" if home else "page.css"
        scripts = ["index.js"] if home else []
        if not home and markup.find("form", name="catalog-form"):
            scripts.append(shared + "forms.js")
        if any(main.get("data-specimen") == "product-delivery-catalog" for main in markup.find("main")):
            scripts.append(shared + "product-delivery-catalog.js")
        self.assertEqual(
            [shared + "base.css", shared + "theme.css", shared + "interaction.css", css],
            [link["href"] for link in markup.find("link") if link.get("rel") == "stylesheet"],
        )
        self.assertEqual(
            scripts, [script.get("src") for script in markup.find("script")],
        )
        for reference in (shared + "base.css", shared + "theme.css", css, *scripts):
            self.assertTrue((markup.path.parent / reference).is_file(), reference)
        self.assertFalse(markup.find("style"))
        for name, attrs, _ in markup.tags:
            if "style" in attrs or any(key.startswith("on") for key in attrs):
                self.fail(f"Unexpected inline CSS or JavaScript in {markup.path}: {attrs}")
            for key in ("href", "src"):
                reference = attrs.get(key)
                if not reference:
                    continue
                if name == "img" and key == "src" and reference.startswith("data:"):
                    self.assertRegex(reference.partition(",")[0], r"^data:image/(?:png|jpeg|webp);base64$")
                    self.assertTrue(attrs.get("alt"), markup.path)
                    continue
                parsed = urlsplit(reference)
                if reference.startswith(("/", "\\")) or parsed.scheme or parsed.netloc:
                    self.fail(f"Non-local {key} in {markup.path}: {reference}")

    def test_every_template_renders_the_same_shared_shell_and_real_section_links(self):
        templates = {entry["key"] for entry in library_index()}
        self.assertEqual(201, len(templates))
        index = export_site(
            "operations dashboard", self.site,
            layout={"navigation": "top", "left_panel": "collapsible", "right_panel": "fixed"},
        )
        self.assertEqual(templates, {path.name for path in (self.site / "pages").iterdir()})
        home = LayoutMarkup(index)
        self.assert_assets(home, home=True)
        self.assertEqual(
            {f"pages/{key}/index.html" for key in templates},
            {link["href"] for link in home.find("a", within="site-layout-content")
             if link.get("href", "").startswith("pages/")},
        )

        for template in sorted(templates):
            with self.subTest(template=template):
                markup = self.page(template)
                self.assert_assets(markup)
                self.assertEqual(1, len(markup.find("main")))
                self.assertEqual(1, len(markup.find("h1")))
                self.assertEqual(1, len(markup.find(name="site-layout-header")))
                self.assertEqual(1, len(markup.find(name="site-layout-footer")))
                nav = markup.find("nav", name="site-layout-navigation")
                self.assertEqual(["top"], [attrs.get("data-position") for attrs in nav])
                self.assertEqual(
                    [f"../{template}/index.html"],
                    [attrs["href"] for attrs in markup.find("a", within="site-layout-navigation")
                     if attrs.get("aria-current") == "page"],
                )
                self.assertEqual(1, len(markup.find("aside", name="site-layout-left-panel")))
                self.assertEqual(1, len(markup.find("details", within="site-layout-left-panel")))
                self.assertEqual(1, len(markup.find("summary", within="site-layout-left-panel")))
                self.assertEqual(1, len(markup.find("aside", name="site-layout-right-panel")))
                self.assertFalse(markup.find("details", within="site-layout-right-panel"))
                section_hrefs = [
                    attrs["href"] for attrs in markup.find("a", within="site-layout-left-panel")
                    if attrs.get("href", "").startswith("#")
                ]
                self.assertTrue(section_hrefs)
                self.assertEqual(len(set(section_hrefs)), len(section_hrefs))
                id_counts = Counter(attrs["id"] for _, attrs, _ in markup.tags if "id" in attrs)
                for href in section_hrefs:
                    self.assertEqual(1, id_counts[href[1:]], href)

    def test_page_overrides_keep_distinct_site_defaults_and_content(self):
        export_site(
            "operations dashboard", self.site, rtl=True,
            layout={
                "header": True, "footer": True, "navigation": "bottom",
                "left_panel": "fixed", "right_panel": "collapsible",
                "icons": "end", "animation": True,
            },
            pages=[
                {"template": "dashboard", "slug": "inherited"},
                {"template": "dashboard", "slug": "stripped", "rtl": False, "layout": {
                    "header": False, "footer": False, "navigation": "hidden",
                    "left_panel": "hidden", "right_panel": "hidden", "icons": "hidden", "animation": False,
                }},
                {"template": "dashboard", "slug": "left-nav", "layout": {
                    "navigation": "left", "right_panel": "hidden", "icons": "hidden",
                }},
                {"template": "dashboard", "slug": "right-nav", "layout": {
                    "navigation": "right", "icons": "start",
                }},
            ],
        )
        inherited = self.page("inherited")
        self.assertEqual("rtl", inherited.find("html")[0].get("dir"))
        self.assertEqual("rtl", inherited.find("main")[0].get("dir"))
        self.assertEqual(1, len(inherited.find(name="site-layout-header")))
        self.assertEqual(1, len(inherited.find(name="site-layout-footer")))
        self.assertEqual("bottom", inherited.find("nav", name="site-layout-navigation")[0]["data-position"])
        self.assertFalse(inherited.find("details", within="site-layout-left-panel"))
        self.assertEqual(1, len(inherited.find("details", within="site-layout-right-panel")))
        self.assertEqual(
            {"#dashboard-overview", "#dashboard-reports"},
            {link["href"] for link in inherited.find("a", within="site-layout-left-panel")},
        )
        inherited_layout = inherited.find(name="site-layout")[0]
        self.assertEqual("end", inherited_layout.get("data-icons"))
        self.assertEqual("true", inherited_layout.get("data-animation"))
        icons = inherited.find(name="site-layout-icon")
        self.assertTrue(icons)
        self.assertTrue(all(icon.get("aria-hidden") == "true" for icon in icons))

        stripped = self.page("stripped")
        for name in ("header", "footer", "navigation", "left-panel", "right-panel", "icon"):
            self.assertFalse(stripped.find(name=f"site-layout-{name}"))
        self.assertEqual("ltr", stripped.find("html")[0].get("dir"))
        self.assertEqual("ltr", stripped.find("main")[0].get("dir"))
        self.assertEqual({"dashboard-overview", "dashboard-reports"},
                         {attrs.get("id") for attrs in stripped.find() if attrs.get("id", "").startswith("dashboard-")})
        stripped_layout = stripped.find(name="site-layout")[0]
        self.assertEqual("hidden", stripped_layout.get("data-icons"))
        self.assertEqual("false", stripped_layout.get("data-animation"))

        for slug, position, icons, right_panel in (
            ("left-nav", "left", "hidden", False),
            ("right-nav", "right", "start", True),
        ):
            with self.subTest(slug=slug):
                page = self.page(slug)
                self.assertEqual(position, page.find("nav", name="site-layout-navigation")[0]["data-position"])
                self.assertEqual(icons, page.find(name="site-layout")[0].get("data-icons"))
                self.assertEqual(icons != "hidden", bool(page.find(name="site-layout-icon")))
                self.assertEqual(right_panel, bool(page.find(name="site-layout-right-panel")))
                self.assertTrue(page.find(name="site-layout-left-panel"))

        base_css = (self.site / "assets" / "base.css").read_text(encoding="utf-8")
        self.assertIn("prefers-reduced-motion", base_css)

    def test_page_layout_alone_only_opts_the_requested_page_into_the_shell(self):
        index = export_site(
            "operations dashboard", self.site, pages=[
                {"template": "dashboard"},
                {"template": "landing", "layout": {"navigation": "left", "right_panel": "fixed"}},
            ],
        )
        self.assertFalse(LayoutMarkup(index).find(name="site-layout"))
        dashboard = self.page("dashboard")
        self.assertFalse(dashboard.find(name="site-layout"))
        self.assertTrue(dashboard.find(name="dashboard-nav"))
        landing = self.page("landing")
        self.assertEqual("left", landing.find("nav", name="site-layout-navigation")[0]["data-position"])
        self.assertTrue(landing.find(name="site-layout-right-panel"))

    def test_mobile_top_navigation_pins_two_routes_and_has_native_disclosure(self):
        index = export_site(
            "operations dashboard", self.site, rtl=True,
            layout={"navigation": "top", "mobile_navigation": ["store", "home"]},
            pages=[
                {"template": "landing", "slug": "home"},
                {"template": "shop-catalog", "slug": "store"},
                {"template": "dashboard", "slug": "dashboard"},
                {"template": "dashboard", "slug": "wide", "layout": {"mobile_navigation": []}},
                {"template": "dashboard", "slug": "side", "layout": {"navigation": "left"}},
            ],
        )
        dashboard = self.page("dashboard")
        self.assert_assets(dashboard)
        self.assertEqual(
            ["desktop", "mobile"],
            [attrs["data-compact-navigation"] for attrs in dashboard.find("nav", name="site-layout-navigation")],
        )
        self.assertEqual(
            {"../dashboard/index.html", "../wide/index.html", "../side/index.html", "../../index.html"},
            {attrs["href"] for attrs in dashboard.find("a", within="site-layout-mobile-menu")},
        )
        self.assertEqual(
            ["../dashboard/index.html"],
            [attrs["href"] for attrs in dashboard.find("a", within="site-layout-mobile-menu")
             if attrs.get("aria-current") == "page"],
        )
        mobile_pinned = [
            attrs["href"] for tag, attrs, parents in dashboard.tags
            if tag == "a"
            and any(parent.get("data-compact-navigation") == "mobile" for _, parent in parents)
            and not any(dashboard.has_class(parent, "site-layout-mobile-menu") for _, parent in parents)
        ]
        self.assertEqual(["../store/index.html", "../home/index.html"], mobile_pinned)
        self.assertNotIn("open", dashboard.find("details", name="site-layout-mobile-menu")[0])
        self.assertEqual(1, len(dashboard.find("summary", within="site-layout-mobile-menu")))
        self.assertFalse(self.page("wide").find("details", name="site-layout-mobile-menu"))
        self.assertFalse(self.page("side").find("details", name="site-layout-mobile-menu"))
        self.assertEqual(
            ["index.html"],
            [attrs["href"] for attrs in LayoutMarkup(index).find("a", within="site-layout-mobile-menu")
             if attrs.get("aria-current") == "page"],
        )

    def test_mobile_navigation_rejects_invalid_options_before_exporting(self):
        for pinned in (True, ["first", "first"], ["first", "second", "third"], [""], ["missing"]):
            with self.subTest(pinned=pinned), self.assertRaisesRegex(ValueError, "mobile_navigation"):
                export_site(
                    "operations dashboard", self.site, pages=[{"template": "dashboard", "slug": "first"}],
                    layout={"mobile_navigation": pinned},
                )
            self.assertFalse(self.site.exists())

    def test_mobile_drawer_is_declarative_and_respects_page_overrides(self):
        index = export_site(
            "operations dashboard", self.site, rtl=True,
            layout={"mobile_drawer": True, "mobile_navigation": ["store"], "right_panel": "fixed"},
            pages=[
                {"template": "dashboard", "slug": "overview"},
                {"template": "shop-catalog", "slug": "store"},
                {"template": "content", "slug": "report", "layout": {
                    "mobile_drawer": False, "header": False, "right_panel": "hidden",
                }},
                {"template": "landing", "slug": "side", "layout": {"navigation": "right"}},
                {"template": "content", "slug": "hidden", "layout": {"navigation": "hidden"}},
            ],
        )
        overview = self.page("overview")
        self.assert_assets(overview)
        trigger, = overview.find("button", name="site-layout-drawer-toggle")
        drawer, = overview.find("div", name="site-layout-drawer")
        close, = overview.find("button", name="site-layout-drawer-close")
        self.assertEqual(drawer["id"], trigger["popovertarget"])
        self.assertEqual(drawer["id"], close["popovertarget"])
        self.assertEqual("auto", drawer["popover"])
        self.assertEqual("hide", close["popovertargetaction"])
        self.assertIn("autofocus", close)
        fallback, = overview.find("details", name="site-layout-mobile-menu")
        self.assertIn("data-drawer-fallback", fallback)
        self.assertNotIn("open", fallback)
        self.assertEqual(
            overview.find("a", within="site-layout-drawer"),
            overview.find("a", within="site-layout-mobile-menu"),
        )
        self.assertEqual(
            ["../overview/index.html"],
            [link["href"] for link in overview.find("a", within="site-layout-drawer")
             if link.get("aria-current") == "page"],
        )
        self.assertIn("بستن", overview.path.read_text(encoding="utf-8"))
        self.assertTrue(LayoutMarkup(index).find("div", name="site-layout-drawer"))
        self.assertTrue(overview.find("aside", name="site-layout-right-panel"))
        report = self.page("report")
        self.assertFalse(report.find(name="site-layout-drawer"))
        self.assertFalse(report.find(name="site-layout-header"))
        self.assertFalse(report.find(name="site-layout-right-panel"))
        self.assertTrue(report.find("details", name="site-layout-mobile-menu"))
        self.assertTrue(self.page("side").find(name="site-layout-drawer", within="site-layout-rail-right"))
        self.assertFalse(self.page("hidden").find(name="site-layout-drawer"))

    def test_invalid_options_fail_before_creating_a_site(self):
        first = {"template": "dashboard"}
        for options in (
            {"layout": ["header"]},
            {"layout": {"unknown": False}},
            {"layout": {"header": 1}},
            {"layout": {"footer": "false"}},
            {"layout": {"navigation": "sidebar"}},
            {"layout": {"left_panel": "open"}},
            {"layout": {"right_panel": True}},
            {"layout": {"icons": "inline"}},
            {"layout": {"animation": 0}},
            {"layout": {"mobile_drawer": "true"}},
            {"pages": [first, {"template": "landing", "layout": {"right_panel": "invalid"}}]},
        ):
            with self.subTest(options=options):
                with self.assertRaises(ValueError):
                    export_site("operations dashboard", self.site, **{"pages": [first], **options})
                self.assertEqual([], list(self.root.iterdir()))

    def test_cli_accepts_layout_configuration_and_preserves_legacy_options(self):
        pages = [{"template": "dashboard"}, {"template": "landing"}]
        config = self.root / "pages.json"
        for name, payload in (
            ("modular", {"pages": [pages[0], {**pages[1], "layout": {"left_panel": "hidden"}}],
                         "layout": {"navigation": "right", "left_panel": "fixed"}}),
            ("legacy-list", pages),
            ("legacy-object", {"pages": pages, "navigation": {"topbar": True, "sidebar": False}}),
        ):
            with self.subTest(config=name):
                self.site = self.root / name
                config.write_text(json.dumps(payload), encoding="utf-8")
                result = subprocess.run(
                    [sys.executable, str(SCRIPTS / "render_site.py"), "operations dashboard",
                     "--output-dir", str(self.site), "--pages", str(config)],
                    capture_output=True, text=True, check=False,
                )
                self.assertEqual(0, result.returncode, result.stderr)
                dashboard = self.page("dashboard")
                landing = self.page("landing")
                if name == "modular":
                    self.assertEqual(
                        "right", dashboard.find("nav", name="site-layout-navigation")[0]["data-position"],
                    )
                    self.assertTrue(dashboard.find(name="site-layout-left-panel"))
                    self.assertFalse(dashboard.find(name="site-topbar"))
                    self.assertFalse(dashboard.find(name="dashboard-nav"))
                    self.assertFalse(landing.find(name="site-layout-left-panel"))
                else:
                    self.assertFalse(dashboard.find(name="site-layout"))
                    self.assertFalse(landing.find(name="site-layout"))
                    self.assertEqual(name == "legacy-object", bool(dashboard.find(name="site-topbar")))
                    self.assertEqual(name == "legacy-list", bool(dashboard.find(name="dashboard-nav")))


if __name__ == "__main__":
    unittest.main()
