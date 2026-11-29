"""Regression coverage for the site's opt-in navigation pilot."""

from html.parser import HTMLParser
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))

from render_site import export_site
from render_page import page_example


class NavigationMarkup(HTMLParser):
    def __init__(self, document):
        super().__init__()
        self.tags = []
        self.navs = []
        self.links = None
        self.feed(document.read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        self.tags.append((tag, attrs))
        if tag == "nav":
            self.links = []
            self.navs.append((attrs, self.links))
        elif tag == "a" and self.links is not None:
            self.links.append(attrs)

    def handle_endtag(self, tag):
        if tag == "nav":
            self.links = None

    def with_class(self, name):
        return [attrs for _, attrs in self.tags if name in attrs.get("class", "").split()]


class SiteNavigationTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.site = self.root / "site"

    def page(self, slug):
        return NavigationMarkup(self.site / "pages" / slug / "index.html")

    def test_dashboard_combines_site_links_and_section_links(self):
        index = export_site(
            "operations dashboard", self.site,
            pages=[{"template": "dashboard", "slug": "operations"}, {"template": "landing"}],
            navigation={"topbar": True, "sidebar": True},
        )

        page = self.page("operations")
        self.assertEqual(1, len(page.with_class("site-topbar")))
        self.assertEqual(1, len(page.with_class("dashboard-nav")))
        self.assertEqual(2, len(page.navs))
        topbar, sidebar = page.navs
        self.assertNotEqual(topbar[0].get("aria-label"), sidebar[0].get("aria-label"))
        self.assertEqual(
            {"../../index.html", "../operations/index.html", "../landing/index.html"},
            {link["href"] for link in topbar[1]},
        )
        self.assertEqual(
            ["../operations/index.html"],
            [link["href"] for link in topbar[1] if link.get("aria-current") == "page"],
        )
        self.assertEqual({"#dashboard-overview", "#dashboard-reports"}, {link["href"] for link in sidebar[1]})
        self.assertTrue({"dashboard-overview", "dashboard-reports"} <= {attrs.get("id") for _, attrs in page.tags})
        self.assertEqual(
            ["../../assets/base.css", "../../assets/theme.css", "../../assets/interaction.css", "page.css"],
            [attrs["href"] for tag, attrs in page.tags if tag == "link" and attrs.get("rel") == "stylesheet"],
        )
        self.assertFalse(any(tag == "style" or "style" in attrs for tag, attrs in page.tags))

        home = NavigationMarkup(index)
        self.assertEqual(1, len(home.with_class("site-topbar")))
        self.assertEqual(1, len(home.navs))
        self.assertTrue(
            {"pages/operations/index.html", "pages/landing/index.html"}
            <= {link["href"] for link in home.navs[0][1]}
        )

    def test_page_overrides_are_independent_of_each_other_and_site_defaults(self):
        export_site(
            "operations dashboard", self.site,
            pages=[
                {"template": "dashboard", "slug": "inherited"},
                {"template": "dashboard", "slug": "sidebar-only", "navigation": {"topbar": False, "sidebar": True}},
                {"template": "dashboard", "slug": "both", "navigation": {"sidebar": True}},
                {"template": "landing", "slug": "neither", "navigation": {"topbar": False, "sidebar": False}},
            ],
            navigation={"topbar": True, "sidebar": False},
        )
        for slug, topbar, sidebar in (("inherited", True, False), ("sidebar-only", False, True),
                                      ("both", True, True), ("neither", False, False)):
            with self.subTest(slug=slug):
                page = self.page(slug)
                self.assertEqual(topbar, bool(page.with_class("site-topbar")))
                self.assertEqual(sidebar, bool(page.with_class("dashboard-nav")))
        inherited = self.page("inherited")
        self.assertIn("dashboard-reports", {attrs.get("id") for _, attrs in inherited.tags})

    def test_storefront_unifies_site_sections_and_theme_in_native_header(self):
        name = "Fieldwork Supply"
        export_site(
            "stationery store", self.site, brand={"name": name}, themes={}, navigation={"topbar": True},
            pages=[
                {"template": "landing", "slug": "welcome", "content": dict(page_example("landing"), title=name)},
                {"template": "shop-catalog", "slug": "store"}, {"template": "shop-checkout", "slug": "checkout"},
            ],
        )
        page = self.page("store")
        self.assertEqual(1, len(page.with_class("storefront-site-header")))
        self.assertEqual(1, len(page.with_class("brand-identity")))
        self.assertEqual(1, len(page.with_class("storefront-site-menu")))
        self.assertEqual(1, len(page.with_class("storefront-site-theme")))
        self.assertFalse(page.with_class("catalog-nav"))
        page_links = [links for _, links in page.navs if any(link.get("aria-current") == "page" for link in links)]
        self.assertEqual(2, len(page_links))
        for links in page_links:
            self.assertEqual({"../welcome/index.html", "../store/index.html", "../checkout/index.html"},
                             {link["href"] for link in links})
            self.assertEqual(["../store/index.html"],
                             [link["href"] for link in links if link.get("aria-current") == "page"])
        section_links = {link["href"] for _, links in page.navs for link in links if link["href"].startswith("#")}
        self.assertEqual({"#template-section-1", "#template-section-2", "#template-section-3"}, section_links)
        html = (self.site / "pages/store/index.html").read_text(encoding="utf-8")
        self.assertEqual(1, html.count(f">{name}</bdi>"))
        self.assertIn('href="../welcome/index.html"><bdi>Home</bdi>', html)
        self.assertEqual(1, len(self.page("checkout").with_class("site-topbar")))

    def test_export_rejects_invalid_navigation_before_creating_output(self):
        dashboard = {"template": "dashboard"}
        for options in (
            {"pages": [dashboard], "navigation": ["topbar"]},
            {"pages": [dashboard], "navigation": {"topbar": "true"}},
            {"pages": [dashboard], "navigation": {"side_bar": False}},
            {"pages": [{**dashboard, "navigation": {"sidebar": 0}}]},
            {"pages": [{"template": "landing", "navigation": {"sidebar": True}}]},
        ):
            with self.subTest(options=options):
                with self.assertRaises(ValueError):
                    export_site("operations dashboard", self.site, **options)
                self.assertEqual([], list(self.root.iterdir()))

    def test_cli_accepts_site_config_and_preserves_legacy_array_defaults(self):
        pages = [{"template": "dashboard"}, {"template": "landing"}]
        config = self.root / "pages.json"
        for name, payload, topbar in (("new", {"navigation": {"topbar": True}, "pages": pages}, True),
                                       ("legacy", pages, False)):
            with self.subTest(config=name):
                config.write_text(json.dumps(payload), encoding="utf-8")
                self.site = self.root / name
                result = subprocess.run(
                    [sys.executable, str(SCRIPTS / "render_site.py"), "operations dashboard",
                     "--output-dir", str(self.site), "--pages", str(config)],
                    capture_output=True, text=True, check=False,
                )
                self.assertEqual(0, result.returncode, result.stderr)
                dashboard = self.page("dashboard")
                self.assertEqual(topbar, bool(dashboard.with_class("site-topbar")))
                self.assertEqual(topbar, bool(self.page("landing").with_class("site-topbar")))
                self.assertEqual(1, len(dashboard.with_class("dashboard-nav")))


if __name__ == "__main__":
    unittest.main()
