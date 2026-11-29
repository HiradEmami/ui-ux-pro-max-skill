"""Render contact details as native, offline-friendly HTML."""

import re
from unicodedata import decimal
from urllib.parse import quote

from template_locale import ui_copy
from template_preset_locale import PRESET_COPY, preset_ui_attributes
from template_preset_support import check_fields, text, web_link


CSS = """
.template-preset-contact address {
  font-style: normal;
}
.template-preset-contact .contact-channels {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 13rem), 1fr));
  gap: .75rem;
  margin: 0;
}
.template-preset-contact .contact-item {
  display: grid;
  align-content: start;
  min-inline-size: 0;
  padding: .75rem 1rem;
  border: 1px solid var(--color-border);
  border-radius: .55rem;
  background: var(--color-card);
  color: var(--color-card-foreground);
}
.template-preset-contact .contact-item dt {
  font-weight: 700;
}
.template-preset-contact .contact-item dd {
  inline-size: 100%;
  margin: 0;
  overflow-wrap: anywhere;
}
.template-preset-contact .contact-link {
  display: inline-flex;
  align-items: center;
  min-block-size: 44px;
  min-inline-size: 44px;
  max-inline-size: 100%;
  color: inherit;
  text-decoration: underline;
  text-underline-offset: .2em;
}
.template-preset-contact .contact-link:focus-visible {
  outline: 2px solid currentColor;
  outline-offset: 2px;
}
.template-preset-contact .contact-address,
.template-preset-contact .contact-hours span {
  white-space: pre-line;
  overflow-wrap: anywhere;
}
.template-preset-contact .contact-hours {
  margin-block: .75rem 0;
}
"""

_EMAIL_ATOM = r"[A-Za-z0-9!#$%&'*+/=?^_`{|}~-]+"
_LOCAL_EMAIL = re.compile(rf"{_EMAIL_ATOM}(?:\.{_EMAIL_ATOM})*")
_DOMAIN_EMAIL = re.compile(
    r"(?:[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?\.)+"
    r"(?:[A-Za-z]{2,63}|xn--[A-Za-z0-9-]{1,58}[A-Za-z0-9])"
)
_PHONE = re.compile(r"\+?[\d .()\-]+")
_CHANNELS = ("email", "phone", "address", "website")
_COPY = {
    **PRESET_COPY['contact'],
    False: ("Email", "Phone", "Address", "Website", "Contact hours", "Visit website"),
    True: ("ایمیل", "تلفن", "نشانی", "وب‌سایت", "ساعات پاسخ‌گویی", "رفتن به وب‌سایت"),
}


def _email_link(value):
    label = text(value, "Contact email")
    email = value.strip()
    local, separator, domain = email.partition("@")
    try:
        domain = domain.encode("idna").decode("ascii")
    except UnicodeError as error:
        raise ValueError("Contact email must be a valid email address.") from error
    if (not separator or len(local) + len(domain) + 1 > 254 or len(local) > 64
            or not _LOCAL_EMAIL.fullmatch(local) or not _DOMAIN_EMAIL.fullmatch(domain)):
        raise ValueError("Contact email must be a valid email address.")
    target = quote(f"{local}@{domain}", safe="@._+-")
    return f'<a class="contact-link" href="mailto:{target}"><bdi dir="ltr">{label}</bdi></a>'


def _phone_link(value):
    label = text(value, "Contact phone")
    number = value.strip()
    if not _PHONE.fullmatch(number):
        raise ValueError("Contact phone must be a phone number with optional separators.")
    digits = "".join(str(decimal(character)) for character in number if character.isdecimal())
    if not 3 <= len(digits) <= 15:
        raise ValueError("Contact phone must contain 3 to 15 digits.")
    target = ("+" if number.startswith("+") else "") + digits
    return f'<a class="contact-link" href="tel:{target}"><bdi dir="ltr">{label}</bdi></a>'


def render(data, section_id, rtl):
    """Render independent contact channels and optional availability."""
    check_fields(data, (), (*_CHANNELS, "hours"), field="Contact")
    if not any(channel in data for channel in _CHANNELS):
        raise ValueError("Contact requires an email, phone, address, or website.")

    email_label, phone_label, address_label, website_label, hours_label, visit_label = ui_copy(rtl, _COPY)
    label_attributes = preset_ui_attributes(rtl)
    channels = []
    if "email" in data:
        channels.append((email_label, _email_link(data["email"])))
    if "phone" in data:
        channels.append((phone_label, _phone_link(data["phone"])))
    if "address" in data:
        address = text(data["address"], "Contact address")
        channels.append((address_label, f'<span class="contact-address">{address}</span>'))
    if "website" in data:
        target = web_link(data["website"], "Contact website")
        channels.append((website_label, f'<a class="contact-link" href="{target}"{label_attributes}>{visit_label}</a>'))

    entries = "".join(
        f'<div class="contact-item"><dt{label_attributes}>{label}</dt><dd>{description}</dd></div>'
        for label, description in channels
    )
    hours = ""
    if "hours" in data:
        times = text(data["hours"], "Contact hours")
        hours = f'<p class="contact-hours"><strong{label_attributes}>{hours_label}</strong> <span>{times}</span></p>'
    return f'<address><dl class="contact-channels">{entries}</dl></address>{hours}'
