"""Regression coverage for site exports with shared and page-local assets."""

from html import escape
from html.parser import HTMLParser
from pathlib import Path
import sys
import tempfile
import unittest
from urllib.parse import urlsplit


SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))

from render_page import library_index, page_example
from render_site import export_site
from site_theme import apply_site_theme


class PageMarkup(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.tags = []
        self.feed(path.read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))

    def find(self, tag):
        return [attrs for name, attrs in self.tags if name == tag]

    def stylesheets(self):
        return [link["href"] for link in self.find("link") if link.get("rel") == "stylesheet"]

    def scripts(self):
        return [script["src"] for script in self.find("script")]


class SiteBundleTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.site = self.root / "site"

    def local_target(self, document, ref):
        parsed = urlsplit(ref)
        self.assertFalse(parsed.scheme or parsed.netloc, ref)
        self.assertFalse(parsed.path.startswith(("/", "\\")), ref)
        target = (document.parent / parsed.path if parsed.path else document).resolve()
        self.assertIn(self.site.resolve(), target.parents, ref)
        self.assertTrue(target.is_file(), target)
        return target

    def assert_external_markup(self, document):
        markup = PageMarkup(document)
        self.assertFalse(markup.find("style"), document)
        self.assertTrue(all(script.get("src") for script in markup.find("script")), document)
        for name, attrs in markup.tags:
            self.assertNotIn("style", attrs, document)
            self.assertFalse(any(key.startswith("on") for key in attrs), attrs)
            for key in ("href", "src"):
                ref = attrs.get(key)
                if not ref:
                    continue
                if name == "img" and key == "src" and ref.startswith("data:"):
                    self.assertRegex(ref.partition(",")[0], r"^data:image/(?:png|jpeg|webp);base64$")
                    self.assertTrue(attrs.get("alt"), document)
                else:
                    self.local_target(document, ref)
        return markup

    def site_files(self):
        return {file.relative_to(self.site): file.read_bytes()
                for file in self.site.rglob("*") if file.is_file()}

    def test_full_catalog_uses_one_set_of_shared_assets(self):
        entries = library_index()
        self.assertEqual(201, len(entries))
        index = export_site("operations dashboard", self.site)
        self.assertEqual((self.site / "index.html").resolve(), Path(index).resolve())
        home = self.assert_external_markup(index)
        indexed = {self.local_target(index, link["href"]) for link in home.find("a") if link.get("href")}
        base_css = (self.site / "assets" / "base.css").resolve()
        forms_js = (self.site / "assets" / "forms.js").resolve()
        book_js = (self.site / "assets" / "product-delivery-catalog.js").resolve()
        theme_css = (self.site / "assets" / "theme.css").resolve()
        self.assertEqual([theme_css], [path.resolve() for path in self.site.rglob("theme.css")])
        self.assertEqual([base_css], [path.resolve() for path in self.site.rglob("base.css")])
        self.assertFalse((self.site / "assets/base.js").exists())
        self.assertEqual([forms_js], [path.resolve() for path in self.site.rglob("forms.js")])
        self.assertEqual(["index.js"], home.scripts())

        self.assertEqual(
            [base_css, theme_css, (self.site / "assets/interaction.css").resolve(),
             (self.site / "index.css").resolve()],
            [self.local_target(index, href) for href in home.stylesheets()],
        )

        pages = self.site / "pages"
        self.assertEqual({entry["key"] for entry in entries}, {path.name for path in pages.iterdir()})
        self.assertEqual(len(entries), len(indexed))
        for entry in entries:
            with self.subTest(template=entry["key"]):
                directory = pages / entry["key"]
                document = directory / "index.html"
                self.assertIn(document.resolve(), indexed)
                markup = self.assert_external_markup(document)
                self.assertEqual(1, len(markup.find("main")))
                self.assertEqual(1, len(markup.find("h1")))
                self.assertEqual(
                    [base_css, theme_css, (self.site / "assets/interaction.css").resolve(),
                     (directory / "page.css").resolve()],
                    [self.local_target(document, href) for href in markup.stylesheets()],
                )
                has_form = any("catalog-form" in form.get("class", "").split()
                               for form in markup.find("form"))
                expected_scripts = [forms_js] if has_form else []
                if entry["key"] == "product-delivery-catalog":
                    expected_scripts.append(book_js)
                self.assertEqual(expected_scripts, [self.local_target(document, src) for src in markup.scripts()])
                self.assertTrue((directory / "page.js").is_file())

    def test_index_header_uses_the_site_palette(self):
        export_site("operations dashboard", self.site, pages=[{"template": "dashboard"}])
        css = (self.site / "index.css").read_text(encoding="utf-8")
        self.assertRegex(css, r"\.site-library > header\s*\{[^}]*background:\s*var\(--color-primary\)")
        self.assertRegex(css, r"\.site-library > header\s*\{[^}]*color:\s*var\(--color-on-primary\)")

    def test_custom_pages_keep_theme_and_runtime_shared(self):
        title = "\u062b\u0628\u062a <script> & \u06af\u0632\u0627\u0631\u0634"
        checkout = page_example("shop-checkout")
        checkout["title"] = title
        pages = [
            {"template": "dashboard", "slug": "operations", "rtl": False},
            {"template": "shop-checkout", "slug": "checkout-fa", "content": checkout},
            {"template": "shop-checkout", "slug": "checkout-en", "rtl": False},
        ]
        export_site(
            "operations dashboard", self.site, pages=pages, rtl=True,
            brand_colors=["#2563EB"], palette_mode="light", palette_id="generated-deeper",
        )

        base_css = (self.site / "assets" / "base.css").read_text(encoding="utf-8")
        forms_js = (self.site / "assets/forms.js").read_text(encoding="utf-8")
        theme_css = (self.site / "assets" / "theme.css").read_text(encoding="utf-8")
        self.assertIn("--color-primary: #1249C2", theme_css)
        self.assertNotRegex(base_css, r"--color-[\w-]+\s*:")
        self.assertIn("catalog-form", forms_js)
        self.assertNotIn("ResizeObserver", forms_js)
        self.assertNotIn("<script", forms_js)

        dashboards = self.site / "pages" / "operations"
        self.assertIn(".m3-dashboard", (dashboards / "page.css").read_text(encoding="utf-8"))
        self.assertEqual([], self.assert_external_markup(dashboards / "index.html").scripts())
        for slug in ("operations", "checkout-fa", "checkout-en"):
            directory = self.site / "pages" / slug
            self.assertNotIn("--color-primary:", (directory / "page.css").read_text(encoding="utf-8"))
            script = (directory / "page.js").read_text(encoding="utf-8")
            self.assertNotIn('querySelectorAll(".catalog-form")', script)

        persian = self.site / "pages" / "checkout-fa" / "index.html"
        english = self.site / "pages" / "checkout-en" / "index.html"
        self.assertIn(escape(title), persian.read_text(encoding="utf-8"))
        self.assertNotIn(escape(title), english.read_text(encoding="utf-8"))
        persian_markup = self.assert_external_markup(persian)
        english_markup = self.assert_external_markup(english)
        self.assertEqual("rtl", persian_markup.find("main")[0]["dir"])
        self.assertEqual("ltr", english_markup.find("main")[0]["dir"])
        self.assertEqual(1, len(persian_markup.find("form")))
        for markup in (persian_markup, english_markup):
            self.assertEqual(["../../assets/forms.js"], markup.scripts())

    def test_retheme_works_without_shared_page_scripts(self):
        export_site("operations dashboard", self.site, pages=[{"template": "dashboard"}])
        self.assertFalse(any((self.site / "assets").glob("*.js")))
        document = self.site / "pages/dashboard/index.html"
        self.assertEqual([], self.assert_external_markup(document).scripts())
        theme = apply_site_theme(self.site, brand_colors=["#0F6B56"])
        self.assertIn("--color-primary: #0F6B56", theme.read_text(encoding="utf-8"))

    def test_theme_change_preserves_every_other_file(self):
        export_site(
            "operations dashboard", self.site,
            pages=[{"template": "dashboard"}, {"template": "shop-checkout"}],
            brand_colors=["#2563EB"], palette_mode="light",
        )
        assets = self.site / "assets"
        checkout = self.site / "pages" / "shop-checkout"
        edits = {
            assets / "base.css": "\n:root { --custom-site-spacing: 2rem; }\n",
            checkout / "page.css": "\n.catalog-page { border: 2px solid red; }\n",
            checkout / "page.js": '\ndocument.documentElement.dataset.checkout = "custom";\n',
        }
        for file, text in edits.items():
            with file.open("a", encoding="utf-8") as output:
                output.write(text)

        before = self.site_files()
        theme_file = Path("assets/theme.css")
        self.assertIn(b"--color-primary: #2563EB", before[theme_file])
        updates = (
            ({"brand_colors": ["PRIMARY=#22C55E"], "palette_mode": "dark"}, "#22C55E"),
            ({"brand_colors": ["#38BDF8"]}, "#38BDF8"),
        )
        for options, primary in updates:
            with self.subTest(options=options):
                theme = apply_site_theme(self.site, **options)
                self.assertEqual((self.site / theme_file).resolve(), Path(theme).resolve())
                after = self.site_files()
                self.assertEqual(before.keys(), after.keys())
                self.assertEqual(
                    {theme_file},
                    {path for path in before if before[path] != after[path]},
                )
                css = Path(theme).read_text(encoding="utf-8")
                self.assertIn(f"--color-primary: {primary}", css)
                self.assertRegex(css, r"color-scheme:\s*dark\s*;")

    def test_theme_rejects_invalid_inputs_and_unmanaged_files_without_changes(self):
        export_site("operations dashboard", self.site, pages=[{"template": "dashboard"}])
        theme = self.site / "assets" / "theme.css"
        before = self.site_files()
        with self.assertRaises(ValueError):
            apply_site_theme(self.site, brand_colors=["not-a-color"])
        self.assertEqual(before, self.site_files())

        _marker, _separator, css = theme.read_text(encoding="utf-8").partition("\n")
        for replacement in (css, "/* uipro-site-theme: {broken} */\n" + css):
            with self.subTest(managed_marker=replacement.startswith("/* uipro-site-theme:")):
                theme.write_text(replacement, encoding="utf-8")
                before = self.site_files()
                with self.assertRaises(ValueError):
                    apply_site_theme(self.site, brand_colors=["#22C55E"])
                self.assertEqual(before, self.site_files())

    def test_invalid_configuration_leaves_no_site_or_escaped_output(self):
        invalid = (
            [],
            [{"template": "does-not-exist"}],
            [{"template": "dashboard", "slug": "../escaped"}],
            [{"template": "dashboard", "slug": "same"}, {"template": "landing", "slug": "same"}],
            [{"template": "dashboard", "rtl": "yes"}],
            [{"template": "dashboard", "content": {"title": "Missing required fields"}}],
        )
        for pages in invalid:
            with self.subTest(pages=pages):
                with self.assertRaises(ValueError):
                    export_site("operations dashboard", self.site, pages=pages)
                self.assertEqual([], list(self.root.iterdir()))

    def test_existing_output_is_preserved(self):
        self.site.mkdir()
        document = self.site / "index.html"
        document.write_text("Keep this page", encoding="utf-8")
        with self.assertRaises(FileExistsError):
            export_site("operations dashboard", self.site, pages=[{"template": "dashboard"}])
        self.assertEqual([document], list(self.site.iterdir()))
        self.assertEqual("Keep this page", document.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
