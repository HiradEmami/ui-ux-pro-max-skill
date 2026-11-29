"""Render an inline native date picker and publish valid user selections."""

from html import escape

from template_locale import language_tag, ui_copy, ui_language
from template_preset_locale import PRESET_COPY
from template_preset_support import check_fields, date_bounds, text


CSS = """
.template-preset-date-picker .date-picker-description {
  margin-block: 0 .85rem;
  white-space: pre-wrap;
  overflow-wrap: anywhere;
}
.template-preset-date-picker .date-picker-field {
  display: grid;
  gap: .35rem;
  min-inline-size: 0;
}
.template-preset-date-picker .date-picker-field label { font-weight: 700; }
.template-preset-date-picker .date-picker-field input {
  box-sizing: border-box;
  inline-size: min(100%, 20rem);
  min-inline-size: 0;
  min-block-size: 44px;
  padding: .5rem .75rem;
  border: 1px solid var(--color-border);
  border-radius: .55rem;
  background: var(--color-background);
  color: var(--color-foreground);
  font: inherit;
}
.template-preset-date-picker .date-picker-field input:focus-visible {
  outline: 3px solid var(--ui-focus, currentColor);
  outline-offset: 2px;
}
.template-preset-date-picker .date-picker-range,
.template-preset-date-picker .date-picker-status {
  margin-block: 0;
  overflow-wrap: anywhere;
}
.template-preset-date-picker .date-picker-range { color: var(--ui-muted-text); }
.template-preset-date-picker input:invalid { border-color: var(--ui-danger); }
.template-preset-date-picker .date-picker-status.is-invalid {
  border-inline-start: .2rem solid var(--ui-danger);
  padding-inline-start: var(--ui-space-2);
  font-weight: 700;
}
.motion-calendar { max-inline-size: 26rem; margin-block-start: .75rem; overflow: hidden; }
.motion-calendar[hidden] { display: none; }
.motion-calendar nav { display: flex; align-items: center; justify-content: space-between; gap: .3rem; }
.motion-calendar nav output { text-align: center; font-weight: 700; }
.motion-calendar :is(button, [data-day-label]) {
  min-block-size: 2.35rem; padding: .15rem; font: inherit; text-align: center;
}
.motion-calendar button {
  border: 1px solid var(--ui-border); border-radius: var(--ui-control-radius);
  color: inherit; background: var(--ui-canvas); cursor: pointer;
}
.motion-calendar button:disabled { opacity: .55; cursor: default; }
.motion-calendar button[aria-pressed="true"] { color: var(--ui-action-text); background: var(--ui-action); }
.motion-calendar .motion-calendar-days { display: grid; grid-template-columns: repeat(7, minmax(0, 1fr)); gap: .15rem; }
.motion-calendar [data-day-label] { min-block-size: 0; font-size: .85rem; }
[dir="rtl"] .motion-calendar nav button span { display: inline-block; transform: scaleX(-1); }
.motion-calendar [data-direction="next"] { --calendar-travel: .6rem; }
.motion-calendar [data-direction="previous"], [dir="rtl"] .motion-calendar [data-direction="next"] { --calendar-travel: -.6rem; }
[dir="rtl"] .motion-calendar [data-direction="previous"] { --calendar-travel: .6rem; }
@keyframes motion-calendar-month {
  from { transform: translateX(var(--calendar-travel)); opacity: .55; }
  to { transform: translateX(0); opacity: 1; }
}
@media (prefers-reduced-motion: no-preference) {
  .motion-calendar [data-direction] { animation: motion-calendar-month var(--motion-base, 180ms) var(--motion-ease, ease-out); }
}
"""

SCRIPT = r"""
(() => {
  for (const picker of document.querySelectorAll("[data-date-picker]")) {
    const input = picker.querySelector('input[type="date"]');
    const status = picker.querySelector(".date-picker-status");
    const format = new Intl.DateTimeFormat(picker.lang, {
      dateStyle: "long", calendar: "gregory", timeZone: "UTC",
    });
    let previous = input.value;

    function showSelection() {
      const invalid = !input.validity.valid;
      status.classList.toggle("is-invalid", invalid);
      if (invalid) {
        input.setAttribute("aria-invalid", "true");
        status.textContent = picker.dataset.invalid;
        return;
      }
      input.removeAttribute("aria-invalid");
      const date = input.valueAsDate;
      status.textContent = date
        ? picker.dataset.selected.replace("{date}", format.format(date))
        : picker.dataset.empty;
    }

    for (const time of picker.querySelectorAll(".date-picker-range time")) {
      time.firstElementChild.textContent = format.format(new Date(time.dateTime + "T00:00:00Z"));
    }
    if (previous) showSelection();
    input.addEventListener("invalid", showSelection);
    input.addEventListener("change", () => {
      showSelection();
      if (!input.validity.valid || input.value === previous) return;
      previous = input.value;
      picker.dispatchEvent(new CustomEvent("uipro:date-selected", {
        bubbles: true,
        detail: {section: picker.dataset.datePicker, date: input.value || null},
      }));
    });
  }
})();
"""

_COPY = {
    **PRESET_COPY['date_picker'],
    False: {
        "label": "Date", "selected": "Selected date: {date}.",
        "empty": "No date selected.", "invalid": "Choose a valid date in the allowed range.",
        "range": "Choose a date from {min} through {max}.",
        "min": "Earliest allowed date: {min}.", "max": "Latest allowed date: {max}.",
    },
    True: {
        "label": "تاریخ", "selected": "تاریخ انتخاب‌شده: {date}.",
        "empty": "تاریخی انتخاب نشده است.", "invalid": "تاریخی معتبر در محدودهٔ مجاز انتخاب کنید.",
        "range": "تاریخی از {min} تا {max} انتخاب کنید.",
        "min": "زودترین تاریخ مجاز: {min}.", "max": "دیرترین تاریخ مجاز: {max}.",
    },
}


def render(data, section_id, rtl):
    """Keep date entry available without scripts and enhance committed changes."""
    check_fields(data, (), ("min", "max", "value", "label", "description", "calendar"), "Date picker")
    dates = date_bounds(data, "Date picker")
    attributes = "".join(f' {name}="{value}"' for name, value in dates.items())
    copy = ui_copy(rtl, _COPY)
    language = ui_language(rtl)
    author_language = language_tag(rtl)
    author_attributes = f' lang="{author_language}"' if author_language != language else ""
    label_attributes = author_attributes if "label" in data else ""
    label = text(data.get("label", copy["label"]), "Date picker label")
    input_id = escape(f"preset-date-picker-{section_id}-date")
    hint_id = f"{input_id}-range"
    status_id = f"{input_id}-status"
    range_hint = ""
    descriptions = []
    dates_in_hint = {name: f'<time datetime="{dates[name]}"><bdi>{dates[name]}</bdi></time>'
                     for name in ("min", "max") if name in dates}
    if dates_in_hint:
        hint = "range" if len(dates_in_hint) == 2 else next(iter(dates_in_hint))
        range_hint = (
            f'<p class="date-picker-range" id="{hint_id}">{copy[hint].format(**dates_in_hint)}</p>'
        )
        descriptions.append(hint_id)
    description = ""
    if "description" in data:
        description_id = f"{input_id}-description"
        value = text(data["description"], "Date picker description")
        description = f'<p class="date-picker-description" id="{description_id}"{author_attributes}>{value}</p>'
        descriptions.insert(0, description_id)
    descriptions.append(status_id)
    calendar = ""
    if "calendar" in data:
        choice = data["calendar"]
        check_fields(choice, ("previous_label", "next_label"), field="Date picker.calendar")
        previous = text(choice["previous_label"], "Date picker.calendar.previous_label")
        following = text(choice["next_label"], "Date picker.calendar.next_label")
        calendar = (
            '<div class="motion-calendar" data-motion-calendar hidden><nav>'
            f'<button type="button" data-calendar-prev aria-label="{previous}"><span aria-hidden="true">←</span></button>'
            '<output aria-live="polite"></output>'
            f'<button type="button" data-calendar-next aria-label="{following}"><span aria-hidden="true">→</span></button>'
            '</nav><div class="motion-calendar-grid"></div></div>'
        )

    return (
        f'<div data-date-picker="{escape(section_id)}" lang="{language}" '
        f'data-selected="{escape(copy["selected"])}" data-empty="{escape(copy["empty"])}" '
        f'data-invalid="{escape(copy["invalid"])}">{description}'
        f'<div class="date-picker-field"><label for="{input_id}"{label_attributes}>{label}</label>'
        f'<input id="{input_id}" name="date" type="date"{attributes} aria-describedby="{" ".join(descriptions)}">'
        f'{range_hint}<p class="date-picker-status" id="{status_id}" role="status"></p></div>{calendar}</div>'
    )
