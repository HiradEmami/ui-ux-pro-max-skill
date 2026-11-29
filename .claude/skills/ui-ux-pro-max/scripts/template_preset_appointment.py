"""Display appointment times and links to a booking service."""

from template_locale import ui_copy
from template_preset_locale import PRESET_COPY, preset_ui_attributes
from template_preset_support import check_fields, iso_date, text, web_link


CSS = """
.template-preset-appointment :is(.appointment-description, .appointment-timezone, .appointment-empty) {
  margin-block: .75rem;
}
.template-preset-appointment .appointment-picker {
  min-inline-size: 0;
  margin: 0;
  padding: 0;
  border: 0;
}
.template-preset-appointment .appointment-picker legend { font-weight: 700; }
.template-preset-appointment .appointment-dates {
  display: flex;
  flex-wrap: wrap;
  gap: var(--ui-space-2);
  margin-block: .75rem 1rem;
}
.template-preset-appointment .appointment-dates a {
  display: inline-flex;
  align-items: center;
  min-block-size: 44px;
  padding-inline: .75rem;
  border: 1px solid var(--ui-border);
  border-radius: var(--ui-control-radius);
  color: inherit;
}
.template-preset-appointment .appointment-day { margin-block: 1rem; }
.template-preset-appointment .appointment-day h3 { scroll-margin-block-start: 1rem; }
.template-preset-appointment .appointment-slots {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 15rem), 1fr));
  gap: .75rem;
  margin-block: 1rem;
  padding: 0;
  list-style: none;
}
.template-preset-appointment .appointment-slot {
  display: flex;
  flex-direction: column;
  align-items: start;
  gap: .55rem;
  min-inline-size: 0;
  padding: .85rem;
  border: 1px solid var(--color-border);
  border-radius: .65rem;
  background: var(--color-card);
  color: var(--color-card-foreground);
  overflow-wrap: anywhere;
}
.template-preset-appointment .appointment-slot p {
  margin: 0;
}
.template-preset-appointment .appointment-status {
  font-size: .9em;
}
.template-preset-appointment .appointment-slot[data-availability="unavailable"] {
  background: var(--ui-muted);
  color: var(--ui-muted-text);
}
.template-preset-appointment .appointment-option {
  display: inline-flex;
  align-items: center;
  gap: var(--ui-space-2);
  min-block-size: 44px;
  font-weight: 700;
  cursor: pointer;
}
.template-preset-appointment .appointment-option input {
  flex: none;
  inline-size: 1.1rem;
  block-size: 1.1rem;
  margin: 0;
  accent-color: var(--ui-action);
}
.template-preset-appointment .appointment-slot:has(input:checked) {
  border-color: var(--ui-action);
  box-shadow: inset 0 0 0 1px var(--ui-action);
}
.template-preset-appointment .appointment-slot:has(input:not(:checked)) > .appointment-booking {
  display: none;
}
.template-preset-appointment :is(.appointment-details, .appointment-description) {
  white-space: pre-wrap;
}
.template-preset-appointment .appointment-booking {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  box-sizing: border-box;
  min-block-size: 44px;
  min-inline-size: 44px;
  max-inline-size: 100%;
  padding: .55rem .9rem;
  border: 1px solid transparent;
  border-radius: var(--ui-control-radius);
  background: var(--ui-action);
  color: var(--ui-action-text);
  font: inherit;
  font-weight: 700;
  overflow-wrap: anywhere;
  text-decoration: underline;
  text-underline-offset: .15em;
}
.template-preset-appointment .appointment-booking:focus-visible {
  outline: 3px solid var(--ui-focus, currentColor);
  outline-offset: 2px;
}
"""


_LABELS = {
    **PRESET_COPY['appointment'],
    False: {
        "timezone": "Time zone",
        "slot": "Book this time",
        "global": "Open booking service",
        "unavailable": "Unavailable",
        "no_link": "Booking link unavailable",
        "empty": "No appointment times are listed.",
    },
    True: {
        "timezone": "منطقهٔ زمانی",
        "slot": "رزرو این زمان",
        "global": "باز کردن سرویس نوبت‌دهی",
        "unavailable": "در دسترس نیست",
        "no_link": "پیوند رزرو در دسترس نیست",
        "empty": "زمانی برای نوبت‌دهی فهرست نشده است.",
    },
}


_CHOICE_LABELS = {
    False: ("Choose a time", "Appointment dates"),
    True: ("زمانی را انتخاب کنید", "تاریخ‌های نوبت"),
    "ar": ("اختر وقتًا", "تواريخ المواعيد"),
    "he": ("בחרו שעה", "תאריכי תורים"),
    "zh": ("选择时段", "预约日期"),
    "ja": ("時間を選択", "予約日"),
    "hi": ("समय चुनें", "मुलाक़ात की तारीखें"),
    "de": ("Uhrzeit auswählen", "Termindaten"),
    "es": ("Elige una hora", "Fechas de las citas"),
    "fr": ("Choisir une heure", "Dates des rendez-vous"),
}


_SELECTION_SUMMARIES = {
    "en": "Selected time", "fa": "زمان انتخاب‌شده", "ar": "الوقت المختار", "he": "השעה שנבחרה",
    "zh": "已选时间", "ja": "選択した時間", "hi": "चुना गया समय", "de": "Gewählte Uhrzeit",
    "es": "Hora seleccionada", "fr": "Horaire sélectionné",
}


def _slot(item, field, labels, has_global_booking, label_attributes, section_id, timezone_id):
    check_fields(item, ("label",), ("details", "available", "booking_url", "date"), field=field)
    label = text(item["label"], f"{field}.label")
    day = iso_date(item["date"], f"{field}.date").isoformat() if "date" in item else ""
    available = item.get("available", True)
    if type(available) is not bool:
        raise ValueError(f"{field}.available must be a boolean")
    details = ""
    if "details" in item:
        details = f'<p class="appointment-details">{text(item["details"], f"{field}.details")}</p>'
    url = web_link(item["booking_url"], f"{field}.booking_url") if "booking_url" in item else ""

    if not available:
        action = f'<p class="appointment-status"{label_attributes}>{labels["unavailable"]}</p>'
    elif url:
        action = (
            f'<a class="appointment-booking" href="{url}" '
            f'aria-label="{labels["slot"]} ({label})"{label_attributes}>{labels["slot"]}</a>'
        )
    elif not has_global_booking:
        action = f'<p class="appointment-status"{label_attributes}>{labels["no_link"]}</p>'
    else:
        action = ""
    bookable = available and bool(url or has_global_booking)
    slot_label = f'<strong><bdi>{label}</bdi></strong>'
    if bookable:
        described_by = timezone_id + (f" {section_id}-day-{day}" if day else "")
        slot_label = (
            f'<label class="appointment-option"><input type="radio" name="{section_id}-time" '
            f'value="{label}" aria-describedby="{described_by}"><bdi>{label}</bdi></label>'
        )
    state = "available" if available else "unavailable"
    return day, bookable, f'<li class="appointment-slot" data-availability="{state}">{slot_label}{details}{action}</li>'


def _slot_list(slots):
    return f'<ul class="appointment-slots" role="list">{"".join(slots)}</ul>'


def render(data, section_id, rtl):
    """Render availability as supplied, with booking handled by the linked service."""
    field = "Appointment"
    check_fields(data, ("timezone", "slots"), ("description", "booking_url", "selection_summary"), field=field)
    timezone = text(data["timezone"], f"{field}.timezone")
    slots = data["slots"]
    if not isinstance(slots, list):
        raise ValueError(f"{field}.slots must be a list")
    selection_summary = data.get("selection_summary", False)
    if type(selection_summary) is not bool:
        raise ValueError(f"{field}.selection_summary must be a boolean")

    labels = ui_copy(rtl, _LABELS)
    choose_time, date_navigation = ui_copy(rtl, _CHOICE_LABELS)
    label_attributes = preset_ui_attributes(rtl)
    timezone_id = f"{section_id}-timezone"
    global_url = web_link(data["booking_url"], f"{field}.booking_url") if "booking_url" in data else ""
    description = ""
    if "description" in data:
        value = text(data["description"], f"{field}.description")
        description = f'<p class="appointment-description">{value}</p>'
    schedule = {}
    bookable_days = set()
    for index, item in enumerate(slots, 1):
        day, bookable, markup = _slot(item, f"{field}.slots[{index}]", labels,
                                     bool(global_url), label_attributes, section_id, timezone_id)
        schedule.setdefault(day, []).append(markup)
        if bookable:
            bookable_days.add(day)
    days = sorted(day for day in schedule if day)
    dated_choices = [day for day in days if day in bookable_days]
    date_links = ""
    if len(dated_choices) > 1:
        links = "".join(
            f'<a href="#{section_id}-day-{day}"><time datetime="{day}"><bdi>{day}</bdi></time></a>'
            for day in dated_choices
        )
        date_links = f'<nav class="appointment-dates" aria-label="{date_navigation}"{label_attributes}>{links}</nav>'
    times = "".join(
        f'<div class="appointment-day"><h3 id="{section_id}-day-{day}" tabindex="-1">'
        f'<time datetime="{day}"><bdi>{day}</bdi></time></h3>{_slot_list(schedule[day])}</div>'
        for day in days
    )
    if "" in schedule:
        times += _slot_list(schedule[""])
    if bookable_days:
        summary = ""
        if selection_summary:
            summary_label = ui_copy(rtl, _SELECTION_SUMMARIES)
            summary = (f'<output class="appointment-summary" data-appointment-summary role="status"{label_attributes}>'
                       f'<strong>{summary_label}</strong> <bdi></bdi></output>')
        times = (
            f'<fieldset class="appointment-picker" aria-describedby="{timezone_id}">'
            f'<legend{label_attributes}>{choose_time}</legend>{date_links}{times}{summary}</fieldset>'
        )
    if not times:
        times = f'<p class="appointment-empty"{label_attributes}>{labels["empty"]}</p>'

    booking = f'<a class="appointment-booking" href="{global_url}"{label_attributes}>{labels["global"]}</a>' if global_url else ""
    return (
        f'{description}<p class="appointment-timezone" id="{timezone_id}"><strong{label_attributes}>{labels["timezone"]}</strong> '
        f'<bdi>{timezone}</bdi></p>{times}{booking}'
    )
