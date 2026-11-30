"""Shared identity for site exports and project reports."""

from base64 import b64encode
from dataclasses import dataclass
from html import escape
import re
from typing import Optional
from urllib.parse import quote
import unicodedata

from template_preset_contact import _email_link, _phone_link
from template_preset_support import check_fields, text, web_link
from template_shop_media import Photo, _authored_photo

BRAND_STYLE = """
.brand-identity {
  display: inline-flex;
  align-items: center;
  gap: .625rem;
  min-inline-size: 0;
  max-inline-size: 100%;
  overflow-wrap: anywhere;
}
.brand-mark {
  display: block;
  flex: none;
  inline-size: 2rem;
  block-size: 2rem;
  object-fit: contain;
}
.brand-mark rect {
  stroke: var(--color-on-primary, #FFFFFF);
  stroke-width: 3;
}
.brand-details {
  min-inline-size: 0;
  max-inline-size: 100%;
  overflow-wrap: anywhere;
}
.brand-details p {
  margin-block: .5rem;
}
.brand-contact {
  font-style: normal;
}
.brand-contact ul {
  display: flex;
  flex-wrap: wrap;
  gap: .25rem 1rem;
  margin-block: .5rem 0;
  padding: 0;
  list-style: none;
}
.brand-contact li {
  min-inline-size: 0;
}
.brand-contact .contact-link {
  display: inline-flex;
  align-items: center;
  min-block-size: 2.75rem;
  color: inherit;
  text-decoration: underline;
  text-underline-offset: .2em;
}
.brand-contact .contact-link:focus-visible {
  outline: 2px solid currentColor;
  outline-offset: 2px;
}
"""



_DEFAULT_BRAND_PAINT = ("#173B30", "#FFFFFF")
_TOKEN_BRAND_PAINT = ("var(--color-primary, #173B30)", "var(--color-on-primary, #FFFFFF)")
_RGB_HEX = re.compile(r"#[0-9a-fA-F]{6}")


@dataclass(frozen=True)
class BrandContact:
    email: Optional[str] = None
    phone: Optional[str] = None
    website: Optional[str] = None


@dataclass(frozen=True)
class Brand:
    name: str
    description: Optional[str] = None
    location: Optional[str] = None
    contact: Optional[BrandContact] = None
    logo: Optional[Photo] = None

    @classmethod
    def from_mapping(cls, value, *, resolve_image=None, field="brand"):
        """Validate a JSON brand and optionally resolve a local logo from its data folder."""
        check_fields(value, {"name"}, {"description", "location", "contact", "logo"}, field)
        name = _brand_text(value["name"], f"{field}.name", 160)
        description = _optional_text(value, "description", field, 4000)
        location = _optional_text(value, "location", field, 300)
        contact = _read_contact(value["contact"], f"{field}.contact") if "contact" in value else None
        logo = _read_logo(value["logo"], resolve_image, f"{field}.logo") if "logo" in value else None
        return cls(name, description, location, contact, logo)

    @property
    def logo_svg(self):
        """Return the generated monogram markup when no image was supplied."""
        if self.logo is None:
            return monogram_svg(self.name)


def _brand_text(value, field, limit):
    text(value, field)
    value = value.strip()
    if len(value) > limit or any(ord(char) < 32 and char not in "\n\r\t" for char in value):
        raise ValueError(f"{field} must contain at most {limit} characters of ordinary text.")
    return value


def _optional_text(value, key, field, limit):
    if key in value:
        return _brand_text(value[key], f"{field}.{key}", limit)


def _contact_links(contact, field):
    links = []
    for key, builder in (("email", _email_link), ("phone", _phone_link)):
        value = getattr(contact, key)
        if value is None:
            continue
        try:
            links.append(builder(value))
        except ValueError as error:
            raise ValueError(f"{field}.{key}: {error}") from error
    if contact.website is not None:
        href = web_link(contact.website, f"{field}.website")
        links.append(f'<a class="contact-link" href="{href}"><bdi dir="auto">{href}</bdi></a>')
    return links


def _read_contact(value, field):
    check_fields(value, (), {"email", "phone", "website"}, field)
    if not value:
        raise ValueError(f"{field} needs at least one contact method.")
    contact = BrandContact(**{
        key: _brand_text(channel, f"{field}.{key}", 2000)
        for key, channel in value.items()
    })
    _contact_links(contact, field)
    return contact


def _read_logo(value, resolve_image, field):
    check_fields(value, {"src", "alt"}, (), field)
    source = value["src"]
    if resolve_image is not None and isinstance(source, str) and not source.startswith("data:image/"):
        source = resolve_image(source, f"{field}.src")
    return _authored_photo({"src": source, "alt": value["alt"]}, field)


def _initial(name):
    name = unicodedata.normalize("NFC", name)
    for index, char in enumerate(name):
        if char.isalnum():
            initial = char.upper()
            if len(initial) != 1:
                initial = char
            for following in name[index + 1:]:
                if not unicodedata.category(following).startswith("M"):
                    break
                initial += following
            return initial
    return "?"


def _brand_paint(colors):
    if colors is None:
        return _DEFAULT_BRAND_PAINT
    paint = colors.get("primary"), colors.get("on_primary")
    if any(not isinstance(value, str) or _RGB_HEX.fullmatch(value) is None for value in paint):
        raise ValueError("Brand monogram colors must be six-digit RGB HEX color tokens.")
    return paint


def _monogram(name, paint, *, attributes="", styles=""):
    initial = escape(_initial(_brand_text(name, "brand.name", 160)))
    primary, on_primary = paint
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64"{attributes}>'
        f'{styles}<rect width="64" height="64" rx="14" fill="{primary}"/>'
        '<text x="32" y="32" dy=".35em" text-anchor="middle" '
        'font-family="system-ui, sans-serif" font-size="32" font-weight="700" '
        f'fill="{on_primary}">{initial}</text></svg>'
    )


def monogram_svg(name, *, colors=None, dark_colors=None):
    """Draw a standalone SVG in the selected palette or a native light/dark pair."""
    styles = ""
    if dark_colors is not None:
        primary, on_primary = _brand_paint(dark_colors)
        styles = (
            '<style>@media (prefers-color-scheme: dark) {'
            f'rect {{ fill: {primary}; }} text {{ fill: {on_primary}; }}'
            '}</style>'
        )
    return _monogram(name, _brand_paint(colors), styles=styles)


def _logo_source(brand, colors=None):
    if brand.logo is not None:
        return brand.logo.source
    encoded = b64encode(monogram_svg(brand.name, colors=colors).encode("utf-8")).decode("ascii")
    return f"data:image/svg+xml;base64,{encoded}"


def brand_head(brand, *, src=None, colors=None, dynamic=False):
    """Export favicon and optional description metadata."""
    if brand is None:
        return ""
    href = escape(src if src is not None else _logo_source(brand, colors))
    template = ""
    if dynamic and brand.logo is None:
        # The theme script can color the favicon even when the visible mark is disabled.
        source = quote(_monogram(brand.name, _TOKEN_BRAND_PAINT), safe="")
        template = f' data-uipro-brand-icon="{source}"'
    icon = f'<link rel="icon" href="{href}"{template}>'
    if brand.description is None:
        return icon
    return f'{icon}<meta name="description" content="{escape(brand.description)}">'


def brand_mark(brand, *, src=None):
    """Export a decorative mark for placement beside visible brand name text."""
    if brand is None:
        return ""
    if brand.logo is None:
        return _monogram(
            brand.name, _TOKEN_BRAND_PAINT, attributes=' class="brand-mark" aria-hidden="true" focusable="false"',
        )
    href = escape(src if src is not None else _logo_source(brand))
    return f'<img class="brand-mark" src="{href}" alt="" width="32" height="32">'


def brand_details(brand):
    """Export optional identity details and native contact links."""
    if brand is None:
        return ""
    details = []
    if brand.description is not None:
        details.append(f'<p class="brand-description"><bdi dir="auto">{escape(brand.description)}</bdi></p>')
    if brand.location is not None:
        details.append(f'<p class="brand-location"><bdi dir="auto">{escape(brand.location)}</bdi></p>')
    if brand.contact is not None:
        links = "".join(f"<li>{link}</li>" for link in _contact_links(brand.contact, "brand.contact"))
        details.append(f'<address class="brand-contact"><ul>{links}</ul></address>')
    if details:
        return f'<div class="brand-details">{"".join(details)}</div>'
    return ""
