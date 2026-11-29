"""Validation for portable, read-only brand profiles."""

from base64 import b64decode
import json
from pathlib import Path
from struct import pack
import sys
from tempfile import TemporaryDirectory
import unittest
from zlib import compress, crc32

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from template_brand_profile import load_brand_profile


def _test_png():
    """Make a valid one-pixel RGBA raster for local-file tests."""
    def chunk(kind, data):
        return pack(">I", len(data)) + kind + data + pack(">I", crc32(kind + data))

    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", pack(">IIBBBBB", 1, 1, 8, 6, 0, 0, 0))
        + chunk(b"IDAT", compress(b"\x00\x17\x3b\x30\xff"))
        + chunk(b"IEND", b"")
    )


class BrandProfileTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()
        self.profile = self.root / "shared-brand.json"

    def write_profile(self, value):
        self.profile.write_text(json.dumps(value, ensure_ascii=False), encoding="utf-8")

    def test_utf8_name_contact_and_identity_update(self):
        self.write_profile({
            "name": "میزنو",
            "location": "تهران",
            "contact": {"website": "https://example.com/"},
        })
        brand = load_brand_profile(self.profile)
        self.assertEqual(brand.name, "میزنو")
        self.assertEqual(brand.location, "تهران")
        self.assertEqual(brand.contact.website, "https://example.com/")
        self.assertIn(">م</text>", brand.logo_svg)

        self.write_profile({"name": "Mizeno"})
        self.assertEqual(load_brand_profile(str(self.profile)).name, "Mizeno")
        self.assertEqual(brand.name, "میزنو")

    def test_logo_is_relative_to_the_profile_and_byte_preserving(self):
        image_folder = self.root / "images"
        image_folder.mkdir()
        logo = image_folder / "mark.png"
        png = _test_png()
        logo.write_bytes(png)
        self.write_profile({"name": "Mizeno", "logo": {"src": "images/mark.png", "alt": "Mizeno"}})

        brand = load_brand_profile(self.profile)
        self.assertEqual(brand.logo.alt, "Mizeno")
        self.assertEqual((brand.logo.width, brand.logo.height), (1, 1))
        self.assertEqual(b64decode(brand.logo.source.split(",", 1)[1]), png)
        self.assertEqual(logo.read_bytes(), png)

    def test_rejects_external_logo_paths(self):
        for source in ("../mark.png", "https://example.com/logo.png", "/mark.png", "C:/mark.png"):
            with self.subTest(source=source):
                self.write_profile({"name": "Mizeno", "logo": {"src": source, "alt": "Mizeno"}})
                with self.assertRaisesRegex(ValueError, "relative path"):
                    load_brand_profile(self.profile)

    def test_rejects_duplicate_invalid_and_oversized_profiles(self):
        for raw, error in (
            (b'{"name":"A","contact":{"email":"a@example.com","email":"b@example.com"}}', "duplicate key"),
            (b'{"name":"\xff"}', "valid UTF-8 JSON"),
            (b'["Mizeno"]', "JSON object"),
        ):
            with self.subTest(raw=raw):
                self.profile.write_bytes(raw)
                with self.assertRaisesRegex(ValueError, error):
                    load_brand_profile(self.profile)
        with self.profile.open("wb") as stream:
            stream.truncate(9 * 1024 * 1024)
        with self.assertRaisesRegex(ValueError, "size limit"):
            load_brand_profile(self.profile)

    def test_rejects_network_profile_path_before_access(self):
        for path in ("//example.invalid/share/brand.json", r"\\example.invalid\share\brand.json"):
            with self.subTest(path=path), self.assertRaisesRegex(ValueError, "local brand profile"):
                load_brand_profile(path)

    def test_rejects_linked_profile_and_logo(self):
        actual = self.root / "actual.json"
        actual.write_text('{"name":"Mizeno"}', encoding="utf-8")
        try:
            self.profile.symlink_to(actual)
        except OSError as error:
            self.skipTest(f"Symbolic links unavailable: {error}")
        with self.assertRaisesRegex(ValueError, "symbolic link or reparse point"):
            load_brand_profile(self.profile)

        self.profile.unlink()
        target = self.root / "private.png"
        target.write_bytes(_test_png())
        (self.root / "mark.png").symlink_to(target)
        self.write_profile({"name": "Mizeno", "logo": {"src": "mark.png", "alt": "Mizeno"}})
        with self.assertRaisesRegex(ValueError, "symbolic link or reparse point"):
            load_brand_profile(self.profile)
