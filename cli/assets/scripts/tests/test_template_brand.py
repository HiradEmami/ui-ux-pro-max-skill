"""Brand validation and monogram behavior for shared native output."""

from base64 import b64decode, b64encode
from pathlib import Path
import re
import sys
import unittest
from urllib.parse import unquote
from xml.etree import ElementTree

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))

from template_brand import Brand, brand_details, brand_head, brand_mark, monogram_svg


class BrandTests(unittest.TestCase):
    def test_brand_mark_is_deterministic_and_accepts_localized_names(self):
        cases = {
            "owner/project": "O",
            '  "Desk"  ': "D",
            "\u0645\u06cc\u0632\u0646\u0648": "\u0645",
            "\u300c\u6771\u4eac\u300d": "\u6771",
            "\u092e\u0940\u091f\u093f\u0902\u0917": "\u092e\u0940",
            "e\u0301quipe": "\xc9",
            "\u00df": "\u00df",
            "24 Watch": "2",
            "...": "?",
        }
        for name, initial in cases.items():
            with self.subTest(name=name):
                brand = Brand.from_mapping({"name": name})
                svg = brand.logo_svg
                self.assertEqual(svg, monogram_svg(name))
                self.assertEqual(ElementTree.fromstring(svg)[1].text, initial)
                encoded = re.search(r'image/svg\+xml;base64,([^"]+)', brand_head(brand))[1]
                self.assertEqual(b64decode(encoded).decode("utf-8"), svg)
                mark = ElementTree.fromstring(brand_mark(brand))
                self.assertEqual("true", mark.attrib["aria-hidden"])
                self.assertEqual("false", mark.attrib["focusable"])
                self.assertEqual("var(--color-primary, #173B30)", mark[0].attrib["fill"])
                self.assertEqual("var(--color-on-primary, #FFFFFF)", mark[1].attrib["fill"])
                self.assertEqual(initial, mark[1].text)

    def test_description_location_and_contact_are_escaped_or_native(self):
        brand = Brand.from_mapping({
            "name": "Example & Co.",
            "description": 'Project <draft> & "notes"',
            "location": "Amsterdam & Paris",
            "contact": {
                "email": "owner@example.com",
                "phone": "+31 (0) 20 123 4567",
                "website": "https://example.com/about?q=brand&x=1",
            },
        })
        head = brand_head(brand, src="assets/brand.svg")
        self.assertIn('href="assets/brand.svg"', head)
        self.assertIn('content="Project &lt;draft&gt; &amp; &quot;notes&quot;"', head)
        details = brand_details(brand)
        self.assertIn('<bdi dir="auto">Amsterdam &amp; Paris</bdi>', details)
        self.assertIn('href="mailto:owner@example.com"', details)
        self.assertIn('href="tel:+310201234567"', details)
        self.assertIn('href="https://example.com/about?q=brand&amp;x=1"', details)
        self.assertIn('class="brand-mark" aria-hidden="true"', brand_mark(brand, src="../assets/brand.svg"))

    def test_favicon_palette_fallback_and_switchable_template(self):
        light = {"primary": "#0F6B56", "on_primary": "#FFFFFF"}
        dark = {"primary": "#38BDF8", "on_primary": "#07131B"}
        svg = ElementTree.fromstring(monogram_svg("Kite", colors=light, dark_colors=dark))
        self.assertIn("prefers-color-scheme: dark", svg[0].text)
        self.assertIn("rect { fill: #38BDF8; } text { fill: #07131B; }", svg[0].text)
        self.assertEqual(light["primary"], svg[1].attrib["fill"])
        self.assertEqual(light["on_primary"], svg[2].attrib["fill"])
        brand = Brand.from_mapping({"name": "Kite"})
        static = brand_head(brand, colors=dark)
        self.assertNotIn("data-uipro-brand-icon", static)
        encoded = re.search(r'image/svg\+xml;base64,([^"]+)', static)[1]
        self.assertEqual(dark["primary"], ElementTree.fromstring(b64decode(encoded))[0].attrib["fill"])
        dynamic = brand_head(brand, src="assets/brand.svg", colors=light, dynamic=True)
        template = ElementTree.fromstring(unquote(re.search(r'data-uipro-brand-icon="([^"]+)"', dynamic)[1]))
        self.assertEqual("K", template[1].text)
        self.assertEqual("var(--color-primary, #173B30)", template[0].attrib["fill"])
        with self.assertRaisesRegex(ValueError, "RGB HEX"):
            monogram_svg("Kite", colors={"primary": "url(example)", "on_primary": "#FFFFFF"})

    def test_authored_logo_uses_existing_local_raster_validation(self):
        photo = (SCRIPTS / "template_media" / "desk-pad.jpg").read_bytes()
        source = "data:image/jpeg;base64," + b64encode(photo).decode("ascii")
        calls = []

        def resolve_image(path, field):
            calls.append((path, field))
            return source

        brand = Brand.from_mapping({
            "name": "Desk",
            "logo": {"src": "images/brand.jpg", "alt": "Desk logo"},
        }, resolve_image=resolve_image)
        self.assertEqual(calls, [("images/brand.jpg", "brand.logo.src")])
        self.assertIsNone(brand.logo_svg)
        self.assertEqual(brand.logo.source, source)
        self.assertEqual(brand.logo.alt, "Desk logo")
        self.assertIn(f'src="{source}" alt=""', brand_mark(brand))
        self.assertNotIn("data-uipro-brand-icon", brand_head(brand, dynamic=True))

    def test_invalid_json_fields_and_active_assets_fail(self):
        invalid = (
            None,
            {},
            {"name": ""},
            {"name": "\ud800"},
            {"name": "A", "slogan": "typo"},
            {"name": "A", "location": 44},
            {"name": "A", "contact": {}},
            {"name": "A", "contact": {"email": "x@example.com?subject=test"}},
            {"name": "A", "contact": {"website": "javascript:alert(0)"}},
            {"name": "A", "logo": {"src": "https://example.com/logo.png", "alt": "A"}},
            {"name": "A", "logo": {"src": "data:image/svg+xml;base64,PHN2Zy8+", "alt": "A"}},
        )
        for value in invalid:
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, "brand"):
                Brand.from_mapping(value)
