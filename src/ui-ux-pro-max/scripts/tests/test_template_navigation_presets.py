"""Regressions for native breadcrumb and pagination links."""

from html.parser import HTMLParser
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest


SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))

from render_page import render_page
from render_site import export_site


class Markup(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.tags = []
        self.feed(source)
        self.close()

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))

    def find(self, tag):
        return [attrs for name, attrs in self.tags if name == tag]


def definitions(*names):
    return [{"preset": name, "key": name} for name in names]


def preset(title, *items):
    return {"title": title, "items": list(items)}


class TemplateNavigationPresetTests(unittest.TestCase):
    def test_standalone_navigation_uses_native_links_and_localized_affordances(self):
        presets = {
            "breadcrumb": preset("مسیر صفحه",
                                 {"label": "خانه", "url": "../../index.html"},
                                 {"label": "راهنما", "url": "#template-section-pagination"},
                                 {"label": "کالا <۵>"}),
            "pagination": preset("صفحه‌بندی",
                                 {"label": "۱", "url": "../first/index.html"},
                                 {"label": "۲"},
                                 {"label": "۳", "url": "https://example.com/third?a=1&b=2"}),
        }

        html = render_page("product catalog", "landing", rtl=True, content={"presets": presets},
                           presentation={"presets": definitions(*presets)})
        markup = Markup(html)
        self.assertEqual([], markup.find("script"))
        self.assertLess(html.index('data-preset="breadcrumb"'), html.index("<h1"))
        self.assertLess(html.index("<h1"), html.index('data-preset="pagination"'))
        nav = markup.find("nav")
        self.assertIn({"aria-labelledby": "template-section-breadcrumb-heading"}, nav)
        self.assertIn({"aria-labelledby": "template-section-pagination-heading"}, nav)
        self.assertEqual(2, sum(attrs.get("aria-current") == "page" for attrs in markup.find("span")))
        self.assertFalse(any(attrs.get("aria-current") == "page" for attrs in markup.find("a")))
        hrefs = markup.find("a")
        fragment, = (a for a in hrefs if a.get("href") == "#template-section-pagination")
        self.assertIn("data-preset-action", fragment)
        self.assertNotIn("data-preset-nav-link", fragment)
        previous, = (a for a in hrefs if a.get("rel") == "prev")
        self.assertEqual("../first/index.html", previous["href"])
        self.assertIn("data-preset-nav-link", previous)
        following, = (a for a in hrefs if a.get("rel") == "next")
        self.assertEqual("https://example.com/third?a=1&b=2", following["href"])
        self.assertNotIn("data-preset-nav-link", following)
        self.assertIn("کالا &lt;۵&gt;", html)
        self.assertIn(">قبلی</a>", html)
        self.assertIn(">بعدی</a>", html)

    def test_one_page_has_no_pagination_landmark(self):
        html = render_page("product catalog", "landing",
                           content={"presets": {"pagination": preset("Browse", {"label": "1"})}},
                           presentation={"presets": definitions("pagination")})
        self.assertNotIn('data-preset="pagination"', html)

    def test_malformed_paths_and_page_sequences_are_rejected(self):
        presentation = {"presets": definitions("pagination")}

        cases = (
            ([{"label": "1", "url": target}, {"label": "2"}], "URL") for target in (
                "//example.com", "../../../index.html", "../Sibling/index.html",
                "../first/index.html?query=1", "../first/index.html#title",
                "../%66irst/index.html", r"..\first\index.html",
            )
        )
        sequences = (
            ([{"label": "1"}, {"label": "2"}], "exactly one current"),
            ([{"label": "1", "url": "../first/index.html"}], "exactly one current"),
            ([{"label": "1", "url": "../first/index.html"}, {"label": "2"},
              {"label": "3", "url": "../first/index.html"}], "duplicates"),
        )
        for items, expected in (*cases, *sequences):
            with self.subTest(items=items), self.assertRaisesRegex(ValueError, expected):
                body = {"presets": {"pagination": preset("Browse", *items)}}
                render_page("product catalog", "landing", content=body, presentation=presentation)

    def test_site_writes_real_destinations_and_rejects_missing_pages(self):
        trail = preset("Breadcrumbs", {"label": "Home", "url": "../../index.html"}, {"label": "Products"})
        paging = preset("More products", {"label": "1"}, {"label": "2", "url": "../second/index.html"})
        presets = {"breadcrumb": trail, "pagination": paging}
        pages = [
            {"template": "shop-catalog", "slug": "first", "content": {"presets": presets},
             "presentation": {"presets": definitions(*presets)}},
            {"template": "landing", "slug": "second"},
        ]
        with TemporaryDirectory() as directory:
            root = Path(directory)
            index = export_site("product catalog", root / "site", pages=pages)
            first = index.parent / "pages/first/index.html"
            html = first.read_text(encoding="utf-8")
            markup = Markup(html)
            self.assertEqual([], markup.find("script"))
            self.assertLess(html.index('data-preset="breadcrumb"'), html.index("<h1"))
            self.assertLess(html.index("<h1"), html.index('data-preset="pagination"'))
            hrefs = {a["href"] for a in markup.find("a") if "data-preset-nav-link" in a}
            self.assertEqual({"../../index.html", "../second/index.html"}, hrefs)
            self.assertTrue(all((first.parent / href).is_file() for href in hrefs))
            missing = root / "missing"
            with self.assertRaises(ValueError):
                export_site("product catalog", missing, pages=pages[:1])
            self.assertFalse(missing.exists())


if __name__ == "__main__":
    unittest.main()
