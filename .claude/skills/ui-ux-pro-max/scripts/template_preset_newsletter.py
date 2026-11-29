"""Render a newsletter subscription form for the supplied provider."""

from html import escape
import re

from template_locale import language_tag, ui_copy, ui_language
from template_preset_locale import PRESET_COPY
from template_preset_support import check_fields, text, web_link


CSS = """
.template-preset-newsletter .newsletter-description {
  margin-block: 0 1rem;
  white-space: pre-wrap;
  overflow-wrap: anywhere;
}
.template-preset-newsletter .newsletter-form {
  display: flex;
  flex-wrap: wrap;
  align-items: end;
  gap: .75rem;
}
.template-preset-newsletter .newsletter-field {
  display: grid;
  flex: 1 1 15rem;
  gap: .35rem;
  min-inline-size: 0;
}
.template-preset-newsletter .newsletter-field label {
  font-weight: 700;
}
.template-preset-newsletter .newsletter-field input {
  box-sizing: border-box;
  min-inline-size: 0;
  min-block-size: 44px;
  inline-size: 100%;
  padding: .5rem .75rem;
  border: 1px solid var(--color-border);
  border-radius: .55rem;
  background: var(--color-background);
  color: var(--color-foreground);
  font: inherit;
}
.template-preset-newsletter .newsletter-submit {
  min-block-size: 44px;
  min-inline-size: 44px;
  max-inline-size: 100%;
  padding: .5rem 1rem;
  border: 1px solid transparent;
  border-radius: .55rem;
  background: var(--color-primary);
  color: var(--color-on-primary);
  font: inherit;
  font-weight: 700;
  overflow-wrap: anywhere;
  cursor: pointer;
}
.template-preset-newsletter .newsletter-privacy {
  display: inline-flex;
  align-items: center;
  min-block-size: 44px;
  min-inline-size: 44px;
  max-inline-size: 100%;
  margin-block-start: .35rem;
  color: inherit;
  overflow-wrap: anywhere;
  text-underline-offset: .2em;
}
.newsletter-preferences { flex: 1 0 100%; min-inline-size: 0; }
.newsletter-preferences summary, .newsletter-preferences label {
  min-block-size: 44px;
  align-content: center;
  cursor: pointer;
}
.newsletter-preferences label { display: block; }
.newsletter-preferences fieldset { min-inline-size: 0; margin-block-start: .45rem; }
.template-preset-newsletter :is(input, button, a):focus-visible {
  outline: 3px solid var(--color-ring, currentColor);
  outline-offset: 2px;
}
"""

_EMAIL_FIELD = re.compile(r"[A-Za-z][A-Za-z0-9_.-]{0,63}")
_COPY = {
    **PRESET_COPY['newsletter'],
    False: ("Email address", "Subscribe"),
    True: ("نشانی ایمیل", "عضویت"),
}


def render(data, section_id, rtl):
    """Render a native email form that posts only to the configured provider."""
    check_fields(data, ("action",), ("description", "submit_label", "email_field", "privacy", "preferences"), "Newsletter")
    action = web_link(data["action"], "Newsletter action")
    field_name = data.get("email_field", "email")
    if not isinstance(field_name, str) or not _EMAIL_FIELD.fullmatch(field_name):
        raise ValueError("Newsletter email_field must be a valid field name.")

    label, default_submit = ui_copy(rtl, _COPY)
    language = ui_language(rtl)
    submit_language = language_tag(rtl) if "submit_label" in data else language
    submit = default_submit if "submit_label" not in data else text(data["submit_label"], "Newsletter submit label")
    email_id = escape(f"preset-newsletter-{section_id}-email")
    description = ""
    if "description" in data:
        description = f'<p class="newsletter-description">{text(data["description"], "Newsletter description")}</p>'

    privacy_link = ""
    if "privacy" in data:
        privacy = data["privacy"]
        check_fields(privacy, ("label", "url"), field="Newsletter privacy")
        privacy_url = web_link(privacy["url"], "Newsletter privacy URL")
        privacy_label = text(privacy["label"], "Newsletter privacy label")
        privacy_link = f'<a class="newsletter-privacy" href="{privacy_url}">{privacy_label}</a>'

    preferences = ""
    if "preferences" in data:
        form = data["preferences"]
        check_fields(form, ("label", "options"), field="Newsletter preferences")
        group = text(form["label"], "Newsletter preferences label")
        options = form["options"]
        if not isinstance(options, list) or not 1 <= len(options) <= 12:
            raise ValueError("Newsletter preferences require between 1 and 12 options.")
        names = {field_name}
        controls = []
        for option in options:
            check_fields(option, ("label", "name", "value"), field="Newsletter preference")
            name = option["name"]
            if not isinstance(name, str) or not _EMAIL_FIELD.fullmatch(name) or name in names:
                raise ValueError("Newsletter preference names must be valid and unique.")
            names.add(name)
            caption = text(option["label"], "Newsletter preference label")
            value = text(option["value"], "Newsletter preference value")
            controls.append(f'<label><input type="checkbox" name="{name}" value="{value}"> {caption}</label>')
        preferences = (f'<details class="newsletter-preferences"><summary>{group}</summary>'
                       f'<fieldset><legend>{group}</legend>{"".join(controls)}</fieldset></details>')

    return (
        f'{description}<form class="newsletter-form" method="post" action="{action}" rel="noreferrer">'
        f'<div class="newsletter-field"><label for="{email_id}" lang="{language}">{label}</label>'
        f'<input id="{email_id}" name="{field_name}" type="email" inputmode="email" autocomplete="email" '
        'autocapitalize="off" spellcheck="false" dir="ltr" required></div>'
        f'<button class="newsletter-submit" type="submit" lang="{submit_language}">{submit}</button>'
        f'{preferences}</form>{privacy_link}'
    )
