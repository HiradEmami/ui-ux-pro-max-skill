"""Validate and embed offline raster images for the catalog's visual rows."""

from base64 import b64decode, b64encode
from binascii import Error as Base64Error
from functools import lru_cache
from html import escape
from pathlib import Path
import re
from typing import NamedTuple


MAX_IMAGE_BYTES = 512 * 1024
MAX_PAGE_IMAGE_BYTES = 4 * 1024 * 1024
_MAX_ENCODED_BYTES = 4 * ((MAX_IMAGE_BYTES + 2) // 3)
_MAX_IMAGE_SIDE = 4096
_RASTER_URL = re.compile(r"data:image/(png|jpeg|webp);base64,([A-Za-z0-9+/]+={0,2})\Z")
_JPEG_SIZE_MARKERS = {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}
_MEDIA_DIR = Path(__file__).with_name("template_media")
_MEDIA_SECTION_KINDS = {"products", "gallery"}
_BUILTIN_PHOTOS = {
    ("shop-catalog", "products", "Desk essentials"): {
        ("Weekly desk pad", "$14", "A wide sheet for priorities and follow-ups."):
            ("desk-pad.jpg", "An undated weekly desk pad with a column for each day"),
        ("Cable clips", "$9", "Six low-profile clips for a tidy desktop."):
            ("cable-clips.jpg", "A set of six low-profile cable clips"),
        ("Task notebook", "$18", "A compact book with a page for each workday."):
            ("task-notebook.jpg", "A compact task notebook on a desk"),
    },
    ("shop-product", "gallery", "Product views"): {
        ("Weekly spread", "Seven columns and a priority strip."):
            ("desk-pad.jpg", "The full desk pad with seven daily columns and a priorities area"),
        ("Paper edge", "A top binding keeps loose sheets aligned."):
            ("desk-pad-binding.jpg", "A close view of the desk pad binding and stacked sheets"),
    },
    ("shop-collections", "products", "Collection highlights"): {
        ("Planning set", "$28", "A pad and a matching notebook."):
            ("planning-set.jpg", "A weekly desk pad beside its matching task notebook"),
        ("Shared desk set", "$22", "Cable clips and two reusable trays."):
            ("shared-desk-set.jpg", "A set of cable clips beside two desk trays"),
    },
    ("property-listing-detail", "gallery", "Inside Birch Court"): {
        ("Living room", "Two west-facing windows overlook the shared courtyard."):
            ("birch-court-living-room.jpg", "Two tall windows overlook a leafy courtyard from the living room"),
        ("Kitchen", "An open galley has a movable dining table."):
            ("birch-court-kitchen.jpg", "An open galley kitchen with a wood dining table on small casters"),
        ("Entry", "The lift opens onto a level corridor."):
            ("birch-court-entry.jpg", "The open lift adjoins a level apartment corridor"),
    },
    ("museum-exhibit-guide", "gallery", "Objects in the exhibition"): {
        ("Berth marker", "A painted marker used to identify a loading position."):
            ("port-exhibit-berth-marker.jpg", "A weathered blue-grey metal marker with a painted white stripe"),
        ("Ledger leaf", "One page of a ledger recording incoming cargo."):
            ("port-exhibit-cargo-ledger.jpg", "An aged cargo ledger leaf with handwritten entries across ruled columns"),
        ("Workshop gauge", "A gauge used to check the width of fitted parts."):
            ("port-exhibit-workshop-gauge.jpg", "An adjustable brass and wood marking gauge on an ivory plinth"),
    },
}


class Photo(NamedTuple):
    source: str
    alt: str
    width: int
    height: int
    byte_count: int


def _jpeg_dimensions(data):
    if not data.startswith(b"\xff\xd8") or not data.endswith(b"\xff\xd9"):
        return None
    offset = 2
    while offset < len(data) - 8 and data[offset] == 0xFF:
        while offset < len(data) and data[offset] == 0xFF:
            offset += 1
        if offset + 2 >= len(data):
            break
        marker = data[offset]
        if marker in (0xD9, 0xDA):
            break
        if marker == 0x01 or 0xD0 <= marker <= 0xD7:
            offset += 1
            continue
        length = int.from_bytes(data[offset + 1:offset + 3], "big")
        if length < 2 or offset + 1 + length > len(data):
            break
        if marker in _JPEG_SIZE_MARKERS and length >= 8:
            height = int.from_bytes(data[offset + 4:offset + 6], "big")
            width = int.from_bytes(data[offset + 6:offset + 8], "big")
            return width, height
        offset += 1 + length
    return None


def _webp_dimensions(data):
    if len(data) < 25 or data[:4] != b"RIFF" or data[8:12] != b"WEBP":
        return None
    if int.from_bytes(data[4:8], "little") != len(data) - 8:
        return None
    chunk = data[12:16]
    size = int.from_bytes(data[16:20], "little")
    if size > len(data) - 20:
        return None
    if chunk == b"VP8X" and size == 10 and len(data) > 38:
        return tuple(1 + int.from_bytes(data[i:i + 3], "little") for i in (24, 27))
    if chunk == b"VP8 " and size >= 10 and data[23:26] == b"\x9d\x01\x2a":
        return tuple(int.from_bytes(data[i:i + 2], "little") & 0x3FFF for i in (26, 28))
    if chunk == b"VP8L" and size >= 5 and data[20] == 0x2F:
        bits = int.from_bytes(data[21:25], "little")
        return 1 + (bits & 0x3FFF), 1 + ((bits >> 14) & 0x3FFF)
    return None


def _dimensions(mime, data):
    if mime == "png":
        if (len(data) >= 45 and data.startswith(b"\x89PNG\r\n\x1a\n\x00\x00\x00\x0dIHDR")
                and data.endswith(b"\x00\x00\x00\x00IEND\xaeB\x60\x82")):
            return tuple(int.from_bytes(data[i:i + 4], "big") for i in (16, 20))
        return None
    if mime == "jpeg":
        return _jpeg_dimensions(data)
    return _webp_dimensions(data)


def _photo(mime, data, alt, field):
    size = _dimensions(mime, data)
    if size is None:
        raise ValueError(f"{field} does not identify a {mime.upper()} raster image")
    if not all(0 < side <= _MAX_IMAGE_SIDE for side in size):
        raise ValueError(f"{field} must be at most {_MAX_IMAGE_SIDE} pixels on each side")
    source = f"data:image/{mime};base64,{b64encode(data).decode('ascii')}"
    return Photo(source, alt, *size, len(data))


def _authored_photo(value, field):
    if value is None:
        return None
    if not isinstance(value, dict) or value.keys() != {"src", "alt"}:
        raise ValueError(f"{field} must contain src and alt, or be null")
    alt = value["alt"]
    if not isinstance(alt, str) or not alt.strip() or len(alt) > 512:
        raise ValueError(f"{field}.alt must contain 1 to 512 characters of alternative text")
    try:
        alt.encode("utf-8")
    except UnicodeEncodeError as error:
        raise ValueError(f"{field}.alt contains invalid Unicode") from error

    source = value["src"]
    if not isinstance(source, str) or len(source) > _MAX_ENCODED_BYTES + 32:
        raise ValueError(f"{field}.src must contain an image of at most 512 KiB")
    match = _RASTER_URL.fullmatch(source)
    if not match:
        raise ValueError(f"{field}.src must be a PNG, JPEG, or WebP base64 data URL")
    mime, encoded = match.groups()
    try:
        data = b64decode(encoded, validate=True)
    except Base64Error as error:
        raise ValueError(f"{field}.src contains invalid base64") from error
    if len(data) > MAX_IMAGE_BYTES:
        raise ValueError(f"{field}.src must contain an image of at most 512 KiB")
    return _photo(mime, data, alt, f"{field}.src")


@lru_cache(maxsize=None)
def _builtin_photo(filename, alt):
    try:
        with (_MEDIA_DIR / filename).open("rb") as image:
            data = image.read(MAX_IMAGE_BYTES + 1)
    except FileNotFoundError:
        return None
    if len(data) > MAX_IMAGE_BYTES:
        raise ValueError(f"Template photo {filename} exceeds its 512 KiB size limit")
    return _photo("jpeg", data, alt, filename)


def section_photos(key, section, fields, location):
    """Resolve explicit row photos or exact matches in the shipped example."""
    if "images" in fields:
        images = fields["images"]
        if section.kind not in _MEDIA_SECTION_KINDS:
            raise ValueError(f"{location}.images is available only for products and gallery sections")
        if not isinstance(images, list) or len(images) != len(section.rows):
            raise ValueError(f"{location}.images must be an array with one entry per row")
        for index, value in enumerate(images):
            yield _authored_photo(value, f"{location}.images[{index}]")
        return

    references = _BUILTIN_PHOTOS.get((key, section.kind, section.title))
    if references is None:
        return
    for row in section.rows:
        match = references.get(tuple(row)) if all(isinstance(value, str) for value in row) else None
        yield _builtin_photo(*match) if match else None


def product_alternate_photos(section, fields, location):
    """Resolve optional second images without changing the primary photo slots."""
    if "alternate_images" not in fields:
        return ()
    images = fields["alternate_images"]
    if section.kind != "products":
        raise ValueError(f"{location}.alternate_images is available only for products sections")
    if not isinstance(images, list) or len(images) != len(section.rows):
        raise ValueError(f"{location}.alternate_images must be an array with one entry per row")
    return tuple(_authored_photo(image, f"{location}.alternate_images[{index}]") for index, image in enumerate(images))


def photo_markup(photo):
    if photo is None:
        return ""
    return (
        f'<img class="catalog-raster" src="{photo.source}" alt="{escape(photo.alt)}" '
        f'width="{photo.width}" height="{photo.height}" decoding="async">'
    )
