"""Utility and information overlays for generated template pages."""

from html import escape

from template_locale import ui_copy
from template_preset_locale import PRESET_COPY, preset_copy, preset_ui_attributes
from template_overlay_support import NATIVE_OVERLAYS, overlay, overlay_form
from template_preset_support import action_link, check_fields, photo, text, web_link


CSS = """
.overlay-utility-copy,
.overlay-utility-actions,
.overlay-utility-shortcuts,
.overlay-utility-details {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: .75rem;
}
.overlay-utility-copy label { font-weight: 700; }
.overlay-utility-copy :is(input, textarea) {
  box-sizing: border-box;
  inline-size: 100%;
  min-inline-size: 0;
  min-block-size: 44px;
  padding: .625rem .75rem;
  border: 1px solid var(--color-border);
  border-radius: .5rem;
  background: var(--color-background);
  color: var(--color-foreground);
  font: inherit;
  text-align: start;
}
.overlay-utility-copy textarea {
  min-block-size: 8rem;
  font-family: ui-monospace, monospace;
  resize: vertical;
  white-space: pre;
  overflow: auto;
}
.overlay-utility-copy button,
.overlay-utility-link {
  box-sizing: border-box;
  justify-self: start;
  display: inline-flex;
  align-items: center;
  min-inline-size: 44px;
  min-block-size: 44px;
  max-inline-size: 100%;
  padding: .5rem .75rem;
  border: 1px solid var(--color-border);
  border-radius: .5rem;
  background: var(--color-card);
  color: var(--color-card-foreground);
  font: inherit;
  font-weight: 650;
  text-align: start;
  overflow-wrap: anywhere;
  cursor: pointer;
}
.overlay-utility-link { text-underline-offset: .18em; }
.overlay-utility-copy button:disabled { display: none; }
.overlay-utility-copy :focus-visible,
.overlay-utility-link:focus-visible,
.overlay-utility-check input:focus-visible {
  outline: 3px solid var(--color-ring, currentColor);
  outline-offset: 2px;
}
.overlay-utility-description {
  margin-block: 0;
  overflow-wrap: anywhere;
  white-space: pre-line;
}
.overlay-utility-welcome-list {
  margin-block: 0;
  padding-inline-start: 1.5rem;
}
.overlay-utility-welcome-list li + li { margin-block-start: .35rem; }
.overlay-utility-welcome-list li,
.overlay-utility-image figcaption,
.overlay-utility-details dd { overflow-wrap: anywhere; }
.overlay-utility-actions { margin: 0; padding: 0; list-style: none; }
.overlay-utility-actions .overlay-utility-link {
  display: grid;
  gap: .2rem;
  inline-size: 100%;
}
.overlay-utility-action-description { font-weight: 400; }
.overlay-utility-shortcuts, .overlay-utility-details { margin: 0; }
.overlay-utility-shortcuts > div,
.overlay-utility-details > div,
.overlay-utility-file {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: baseline;
  gap: .5rem 1rem;
  padding-block-end: .5rem;
  border-block-end: 1px solid var(--color-border);
  overflow-wrap: anywhere;
}
.overlay-utility-shortcuts dt, .overlay-utility-details dt { font-weight: 650; }
.overlay-utility-shortcuts dd, .overlay-utility-details dd { margin: 0; }
.overlay-utility-shortcuts dd {
  display: flex;
  flex-wrap: wrap;
  align-items: baseline;
  gap: .25rem;
}
.overlay-utility-shortcuts kbd {
  padding: .1rem .35rem;
  border: 1px solid var(--color-border);
  border-block-end-width: 2px;
  border-radius: .25rem;
  background: var(--color-muted);
  color: var(--color-muted-foreground);
  font-family: ui-monospace, monospace;
}
.overlay-utility-image { margin: 0; }
.overlay-utility-image img {
  display: block;
  inline-size: auto;
  max-inline-size: 100%;
  block-size: auto;
  max-block-size: 65vh;
  aspect-ratio: auto;
  object-fit: contain;
  border-radius: .55rem;
}
.overlay-utility-image figcaption { margin-block-start: .625rem; }
.overlay-utility-check {
  display: flex;
  align-items: center;
  gap: .5rem;
  min-block-size: 44px;
  font-weight: 650;
}
.overlay-utility-check input { flex: none; inline-size: 1.2rem; block-size: 1.2rem; }
"""


def _description(value, field):
    return f'<p class="overlay-utility-description">{text(value, field)}</p>'


def _action(data, field):
    check_fields(data, ("label", "url"), field=field)
    label = text(data["label"], f"{field} label")
    url = action_link(data["url"], f"{field} URL")
    native_link = " data-native-overlay-link" if url.startswith("#") else ""
    return f'<a class="overlay-utility-link" href="{url}" data-preset-action{native_link}>{label}</a>'


def _items(value, field):
    if not isinstance(value, list) or not value:
        raise ValueError(f"{field} must be a nonempty list.")
    return value


def _notice(data, _section_id, _rtl):
    check_fields(data, ("message",), ("action",), "Notice")
    body = _description(data["message"], "Notice message")
    if "action" in data:
        body += _action(data["action"], "Notice action")
    return body


def _welcome(data, _section_id, _rtl):
    check_fields(data, ("intro", "features"), ("action",), "Welcome")
    intro = _description(data["intro"], "Welcome introduction")
    features = "".join(
        f'<li>{text(feature, f"Welcome features[{index}]")}</li>'
        for index, feature in enumerate(_items(data["features"], "Welcome features"))
    )
    action = _action(data["action"], "Welcome action") if "action" in data else ""
    return f'{intro}<ul class="overlay-utility-welcome-list">{features}</ul>{action}'


def _shortcuts(data, _section_id, _rtl):
    check_fields(data, ("shortcuts",), field="Shortcuts")
    entries = []
    for index, shortcut in enumerate(_items(data["shortcuts"], "Shortcuts")):
        field = f"Shortcuts[{index}]"
        check_fields(shortcut, ("label", "keys"), field=field)
        label = text(shortcut["label"], f"{field} label")
        keys = "<span>+</span>".join(
            f'<kbd>{text(key, f"{field} key {key_index}")}</kbd>'
            for key_index, key in enumerate(_items(shortcut["keys"], f"{field} keys"))
        )
        entries.append(f'<div><dt>{label}</dt><dd dir="ltr">{keys}</dd></div>')
    return '<dl class="overlay-utility-shortcuts">' + "".join(entries) + '</dl>'


def _image_preview(data, _section_id, _rtl):
    check_fields(data, ("image",), ("caption",), "Image preview")
    image = photo(data["image"], "Image preview image")
    caption = ""
    if "caption" in data:
        caption = f'<figcaption>{text(data["caption"], "Image preview caption")}</figcaption>'
    return f'<figure class="overlay-utility-image">{image}{caption}</figure>'


def _copy_block(control, source_id, label, copy_label, label_attributes):
    return (
        '<div class="overlay-utility-copy">'
        f'<label for="{source_id}"{label_attributes}>{label}</label>{control}'
        f'<button type="button" data-overlay-copy data-overlay-enable disabled{label_attributes}>{copy_label}</button>'
        f'<span data-overlay-copy-status role="status"{label_attributes}></span></div>'
    )


def _share(data, section_id, rtl):
    check_fields(data, ("url",), ("description",), "Share")
    url = web_link(data["url"], "Share URL")
    body = _description(data["description"], "Share description") if "description" in data else ""
    label, copy_label = preset_copy(rtl, "overlay_share", ("Link URL", "Copy link"), ("نشانی پیوند", "کپی پیوند"))
    source_id = escape(f"overlay-copy-{section_id}")
    control = f'<input id="{source_id}" type="url" dir="ltr" readonly data-overlay-copy-source value="{url}">'
    return body + _copy_block(control, source_id, label, copy_label, preset_ui_attributes(rtl))


def _code(data, section_id, rtl):
    check_fields(data, ("code",), ("language",), "Code")
    snippet = text(data["code"], "Code snippet")
    if "\x00" in snippet:
        raise ValueError("Code snippet must not contain null characters.")
    label, copy_label = preset_copy(rtl, "overlay_code", ("Code snippet", "Copy code"), ("قطعه کد", "کپی کد"))
    if "language" in data:
        label += f' <bdi>({text(data["language"], "Code language")})</bdi>'
    source_id = escape(f"overlay-copy-{section_id}")
    # The HTML parser removes the first newline after the textarea opening tag.
    control = (
        f'<textarea id="{source_id}" dir="ltr" spellcheck="false" readonly data-overlay-copy-source>'
        f'\n{snippet}</textarea>'
    )
    return _copy_block(control, source_id, label, copy_label, preset_ui_attributes(rtl))


def _acknowledge(data, _section_id, rtl):
    check_fields(data, ("message",), ("checkbox_label", "submit_label"), "Acknowledgement")
    message = _description(data["message"], "Acknowledgement message")
    label, submit, result = (
        preset_copy(rtl, "overlay_acknowledge", ("I have read the message", "Acknowledge", "Acknowledged on this page."),
                    ("متن بالا را خواندم", "تأیید", "در همین صفحه تأیید شد."))
    )
    label = text(data.get("checkbox_label", label), "Acknowledgement checkbox label")
    submit = data.get("submit_label", submit)
    text(submit, "Acknowledgement submit label")
    label_attributes = "" if "checkbox_label" in data else preset_ui_attributes(rtl)
    fields = (
        f'<label class="overlay-utility-check"{label_attributes}><input type="checkbox" name="acknowledged" '
        f'value="yes" required>{label}</label>'
    )
    return message + overlay_form(fields=fields, submit=submit, result=result, event="acknowledge", rtl=rtl,
                                  submit_is_generated="submit_label" not in data)


def _download(data, _section_id, _rtl):
    check_fields(data, ("file",), ("description", "size"), "Download")
    file = data["file"]
    check_fields(file, ("label", "url"), field="Download file")
    label = text(file["label"], "Download file label")
    url = web_link(file["url"], "Download file URL")
    description = _description(data["description"], "Download description") if "description" in data else ""
    size = f'<bdi>{text(data["size"], "Download size")}</bdi>' if "size" in data else ""
    return (
        f'{description}<div class="overlay-utility-file">'
        f'<a class="overlay-utility-link" href="{url}" data-preset-action download>{label}</a>'
        f'{size}</div>'
    )


def _quick_actions(data, _section_id, _rtl):
    check_fields(data, ("actions",), field="Quick actions")
    entries = []
    for index, action in enumerate(_items(data["actions"], "Quick actions")):
        field = f"Quick actions[{index}]"
        check_fields(action, ("label", "url"), ("description",), field)
        label = text(action["label"], f"{field} label")
        url = action_link(action["url"], f"{field} URL")
        native_link = " data-native-overlay-link" if url.startswith("#") else ""
        description = ""
        if "description" in action:
            summary = text(action["description"], f"{field} description")
            description = f'<span class="overlay-utility-action-description">{summary}</span>'
        entries.append(
            f'<li><a class="overlay-utility-link" href="{url}" data-preset-action{native_link}>'
            f'<span>{label}</span>{description}</a></li>'
        )
    return '<ul class="overlay-utility-actions" role="list">' + "".join(entries) + '</ul>'


def _detail_drawer(data, _section_id, _rtl):
    check_fields(data, ("description", "details"), ("action",), "Detail drawer")
    description = _description(data["description"], "Detail drawer description")
    entries = []
    for index, detail in enumerate(_items(data["details"], "Detail drawer details")):
        field = f"Detail drawer details[{index}]"
        check_fields(detail, ("label", "value"), field=field)
        label = text(detail["label"], f"{field} label")
        value = text(detail["value"], f"{field} value")
        entries.append(f'<div><dt>{label}</dt><dd><bdi>{value}</bdi></dd></div>')
    action = _action(data["action"], "Detail drawer action") if "action" in data else ""
    return f'{description}<dl class="overlay-utility-details">' + "".join(entries) + f'</dl>{action}'


_UTILITIES = {
    "overlay-notice": (_notice, "Read notice", "مشاهده اطلاعیه"),
    "overlay-welcome": (_welcome, "View introduction", "مشاهده معرفی"),
    "overlay-shortcuts": (_shortcuts, "Show keyboard shortcuts", "نمایش میان‌برهای صفحه‌کلید"),
    "overlay-image-preview": (_image_preview, "Preview image", "پیش‌نمایش تصویر"),
    "overlay-share": (_share, "Share link", "اشتراک‌گذاری پیوند"),
    "overlay-code": (_code, "View code", "مشاهده کد"),
    "overlay-acknowledge": (_acknowledge, "Review message", "مرور پیام"),
    "overlay-download": (_download, "View download", "مشاهده فایل برای دریافت"),
    "overlay-quick-actions": (_quick_actions, "Show quick actions", "نمایش اقدام‌های سریع"),
    "overlay-detail-drawer": (_detail_drawer, "View details", "مشاهده جزئیات"),
}


def render(kind, data, section_id, rtl, *, title):
    """Wrap the utility content in the shared accessible overlay."""
    if not isinstance(data, dict):
        raise ValueError("Overlay must be an object.")
    renderer, english_trigger, persian_trigger = _UTILITIES[kind]
    trigger = data.get("trigger")
    if "trigger" not in data:
        triggers = {locale: values[kind] for locale, values in PRESET_COPY["overlay_triggers"].items()}
        trigger = ui_copy(rtl, {False: english_trigger, True: persian_trigger, **triggers})
    placement_override = data.get("placement")
    if "placement" in data and (placement_override != "popover" or kind not in NATIVE_OVERLAYS
                                or kind == "overlay-detail-drawer"):
        raise ValueError("Only passive overlays accept popover placement.")
    body = renderer({key: value for key, value in data.items() if key not in ("trigger", "placement")}, section_id, rtl)
    placement = "drawer" if kind == "overlay-detail-drawer" else "dialog"
    placement = placement_override or placement
    return overlay(section_id=section_id, rtl=rtl, title=title, trigger=trigger, body=body, placement=placement,
                   native=kind in NATIVE_OVERLAYS, trigger_is_generated="trigger" not in data)
