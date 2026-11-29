"""Validation and raster helpers shared by reusable template sections."""

from datetime import date
from html import escape
import re
from urllib.parse import urlsplit

from template_shop_media import _authored_photo, photo_markup


def check_fields(data, required, optional=(), field="Preset"):
    if not isinstance(data, dict) or any(not isinstance(key, str) for key in data):
        raise ValueError(f"{field} must be an object.")
    missing = set(required) - data.keys()
    if missing:
        raise ValueError(f"{field} needs {', '.join(sorted(missing))}.")
    unexpected = data.keys() - set(required) - set(optional)
    if unexpected:
        raise ValueError(f"{field} has unexpected fields: {', '.join(sorted(unexpected))}.")


def text(value, field):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be nonblank text.")
    try:
        value.encode("utf-8")
    except UnicodeEncodeError as error:
        raise ValueError(f"{field} contains invalid Unicode.") from error
    return escape(value)


def web_link(value, field):
    if not isinstance(value, str) or "\\" in value or any(c.isspace() or ord(c) < 32 for c in value):
        raise ValueError(f"{field} must be a valid HTTPS URL.")
    try:
        url = urlsplit(value)
        if url.scheme != "https" or not url.hostname or url.username is not None or url.password is not None:
            raise ValueError("Invalid URL")
        url.port
    except ValueError as error:
        raise ValueError(f"{field} must be a valid HTTPS URL.") from error
    return text(value, field)


def action_link(value, field):
    """Accept an HTTPS destination or an ID in the current page."""
    if isinstance(value, str) and re.fullmatch(r"#[A-Za-z][A-Za-z0-9_-]*", value):
        return value
    return web_link(value, field)


def iso_date(value, field):
    """Parse a date supplied in the canonical YYYY-MM-DD form."""
    try:
        parsed = date.fromisoformat(value)
    except (TypeError, ValueError):
        parsed = None
    if parsed is None or parsed.isoformat() != value:
        raise ValueError(f"{field} must use a valid YYYY-MM-DD date.")
    return parsed


def date_bounds(data, field="Date picker"):
    """Validate and return the supplied canonical ISO value and bounds."""
    dates = {option: iso_date(data[option], f"{field}.{option}")
             for option in ("min", "max", "value") if option in data}
    minimum = dates.get("min", date.min)
    maximum = dates.get("max", date.max)
    if minimum > maximum:
        raise ValueError(f"{field}.min must be on or before max.")
    if "value" in dates and not minimum <= dates["value"] <= maximum:
        raise ValueError(f"{field}.value must fall within the date range.")
    return {option: value.isoformat() for option, value in dates.items()}


def photo(value, field):
    """Emit one validated offline raster with descriptive alternative text."""
    if not isinstance(value, dict):
        raise ValueError(f"{field} must contain a source and alternative text.")
    return photo_markup(_authored_photo(value, field))


def photo_slots(payload, field):
    """Yield the image objects in the supported single-image and item-list fields."""
    if not isinstance(payload, dict):
        return
    if "image" in payload:
        yield payload["image"], f"{field}.image"
    items = payload.get("items")
    if isinstance(items, list):
        for index, item in enumerate(items):
            if not isinstance(item, dict):
                continue
            if "image" in item:
                yield item["image"], f"{field}.items[{index}].image"
            variants = item.get("variants")
            if isinstance(variants, list):
                for position, variant in enumerate(variants):
                    if isinstance(variant, dict) and "image" in variant:
                        yield variant["image"], f"{field}.items[{index}].variants[{position}].image"
