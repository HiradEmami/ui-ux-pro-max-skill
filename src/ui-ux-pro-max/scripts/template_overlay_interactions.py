"""Render local decision and input overlays using native HTML form controls."""


from template_locale import ui_copy
from template_preset_locale import PRESET_COPY
from template_overlay_support import overlay, overlay_form
from template_preset_support import date_bounds, check_fields, text


CSS = """
.overlay-interaction {
  min-inline-size: 0;
  overflow-wrap: anywhere;
}
.overlay-interaction .overlay-interaction-description {
  margin-block: 0 1rem;
  white-space: pre-wrap;
}
.overlay-interaction .overlay-interaction-warning {
  padding-inline-start: .75rem;
  border-inline-start: .25rem solid var(--color-destructive, currentColor);
}
.overlay-interaction :is(.overlay-interaction-field, .overlay-interaction-group) {
  min-inline-size: 0;
  margin: 0 0 1rem;
}
.overlay-interaction .overlay-interaction-field {
  display: grid;
  gap: .35rem;
}
.overlay-interaction .overlay-interaction-confirmation-token {
  white-space: break-spaces;
}
.overlay-interaction .overlay-interaction-requirement {
  margin-block: 0 .5rem;
}
.overlay-interaction .overlay-interaction-label,
.overlay-interaction legend {
  font-weight: 700;
}
.overlay-interaction .overlay-interaction-group {
  padding: 0;
  border: 0;
}
.overlay-interaction legend {
  max-inline-size: 100%;
  margin-block-end: .5rem;
  padding: 0;
}
.overlay-interaction .overlay-interaction-control {
  box-sizing: border-box;
  inline-size: 100%;
  min-inline-size: 0;
  min-block-size: 44px;
  padding: .55rem .65rem;
  border: 1px solid var(--color-border);
  border-radius: .45rem;
  background: var(--color-card);
  color: var(--color-card-foreground);
  font: inherit;
}
.overlay-interaction textarea {
  resize: vertical;
}
.overlay-interaction .overlay-interaction-options {
  display: grid;
  gap: .4rem;
}
.overlay-interaction .overlay-interaction-rating {
  display: flex;
  flex-wrap: wrap;
  gap: .4rem;
}
.overlay-interaction .overlay-interaction-choice {
  display: flex;
  align-items: center;
  gap: .55rem;
  box-sizing: border-box;
  min-inline-size: 44px;
  min-block-size: 44px;
  padding: .35rem .65rem;
  border: 1px solid var(--color-border);
  border-radius: .45rem;
  background: var(--color-card);
  color: var(--color-card-foreground);
  cursor: pointer;
}
.overlay-interaction .overlay-interaction-choice input {
  flex: none;
  margin: 0;
  accent-color: var(--color-primary);
}
.overlay-interaction .overlay-interaction-choice small {
  display: block;
}
.overlay-interaction .overlay-interaction-choice:has(input:checked) {
  border-color: var(--color-primary);
}
.overlay-interaction-rating .overlay-interaction-choice {
  justify-content: center;
  position: relative;
}
.overlay-interaction-rating input, .overlay-rating-label {
  position: absolute;
  inset-block-start: 50%;
  inset-inline-start: 50%;
  inline-size: 1px;
  block-size: 1px;
  padding: 0;
  margin: 0;
  overflow: hidden;
  clip-path: inset(50%);
  white-space: nowrap;
}
.overlay-interaction-rating .overlay-interaction-choice:has(input:focus-visible) {
  outline: 3px solid var(--color-ring);
  outline-offset: 2px;
}
.overlay-rating-star {
  color: var(--color-foreground);
  font-size: 1.35rem;
  line-height: 1;
}
.overlay-rating-star::before { content: "☆"; }
.overlay-interaction-rating .overlay-interaction-choice:has(input:checked, ~ .overlay-interaction-choice input:checked) {
  border-color: var(--color-primary);
  background: var(--color-muted);
}
.overlay-interaction-rating .overlay-interaction-choice:has(input:checked, ~ .overlay-interaction-choice input:checked)
  .overlay-rating-star::before { content: "★"; }
.overlay-interaction :is(input, select, textarea):focus-visible {
  outline: 2px solid var(--color-ring, currentColor);
  outline-offset: 2px;
}
.overlay-vote-results { margin-block: .75rem 0; }
.overlay-vote-results > div {
  display: flex;
  gap: .6rem;
  justify-content: space-between;
  padding: .45rem .65rem;
  border: 1px solid var(--ui-border);
  border-radius: var(--ui-control-radius);
}
.overlay-vote-results > div + div { margin-block-start: .3rem; }
.overlay-vote-results dd { margin: 0; font-variant-numeric: tabular-nums; }
.overlay-vote-results [data-vote-selected] {
  background: var(--ui-muted);
  color: var(--ui-muted-text);
  border-color: var(--ui-action);
}
"""


_BASE_FIELDS = ("description", "trigger", "submit")
_SCHEMAS = {
    "overlay-confirm": (("description",), ()),
    "overlay-typed-confirm": (("description", "confirmation"), ()),
    "overlay-select": (("prompt", "options"), ()),
    "overlay-multi-select": (("prompt", "options"), ()),
    "overlay-vote": (("prompt", "options"), ()),
    "overlay-rating": ((), ("prompt",)),
    "overlay-feedback": ((), ("prompt",)),
    "overlay-report-issue": (("categories",), ()),
    "overlay-preferences": (("options",), ("prompt",)),
    "overlay-date": ((), ("prompt", "min", "max", "value")),
}

_COPY = {
    **PRESET_COPY['overlay_interactions'],
    False: {
        "confirm": ("Review action", "Confirm", "Action confirmed in this preview."),
        "typed-confirm": ("Review sensitive action", "Confirm action", "Action confirmed in this preview."),
        "select": ("Choose an option", "Use option", "Option selected in this preview."),
        "multi-select": ("Choose options", "Use options", "Options selected in this preview."),
        "vote": ("View poll", "Confirm choice", "Vote choice selected in this preview."),
        "rating": ("Give a rating", "Confirm rating", "Rating selected in this preview."),
        "feedback": ("Give feedback", "Confirm feedback", "Feedback entered in this preview."),
        "report-issue": ("Report an issue", "Confirm issue details", "Issue details entered in this preview."),
        "preferences": ("Edit preferences", "Apply preferences", "Preferences selected in this preview."),
        "date": ("Pick a date", "Use date", "Date selected in this preview."),
        "confirmation": "Type this text exactly",
        "choose": "Choose an option",
        "multi_hint": "Select at least one option.",
        "rate": "Rate your experience",
        "score": "{value} out of 5",
        "digits": "12345",
        "feedback_prompt": "What could we improve?",
        "category": "Issue category",
        "summary": "Short summary",
        "details": "What happened?",
        "preferences_prompt": "Choose your preferences",
        "date_prompt": "Date",
    },
    True: {
        "confirm": ("بررسی اقدام", "تأیید", "اقدام در این پیش‌نمایش تأیید شد."),
        "typed-confirm": ("بررسی اقدام حساس", "تأیید اقدام", "اقدام در این پیش‌نمایش تأیید شد."),
        "select": ("انتخاب گزینه", "تأیید گزینه", "گزینه در این پیش‌نمایش انتخاب شد."),
        "multi-select": ("انتخاب گزینه‌ها", "تأیید گزینه‌ها", "گزینه‌ها در این پیش‌نمایش انتخاب شدند."),
        "vote": ("نمایش نظرسنجی", "تأیید انتخاب", "گزینهٔ رأی در این پیش‌نمایش انتخاب شد."),
        "rating": ("امتیاز دادن", "تأیید امتیاز", "امتیاز در این پیش‌نمایش انتخاب شد."),
        "feedback": ("نوشتن بازخورد", "تأیید بازخورد", "بازخورد در این پیش‌نمایش وارد شد."),
        "report-issue": ("گزارش مشکل", "تأیید جزئیات مشکل", "جزئیات مشکل در این پیش‌نمایش وارد شد."),
        "preferences": ("ویرایش ترجیحات", "اعمال ترجیحات", "ترجیحات در این پیش‌نمایش انتخاب شدند."),
        "date": ("انتخاب تاریخ", "تأیید تاریخ", "تاریخ در این پیش‌نمایش انتخاب شد."),
        "confirmation": "این عبارت را دقیق وارد کنید",
        "choose": "یک گزینه انتخاب کنید",
        "multi_hint": "دست‌کم یک گزینه انتخاب کنید.",
        "rate": "به تجربهٔ خود امتیاز دهید",
        "score": "{value} از ۵",
        "digits": "۱۲۳۴۵",
        "feedback_prompt": "چه چیزی را می‌توانیم بهتر کنیم؟",
        "category": "دستهٔ مشکل",
        "summary": "خلاصهٔ کوتاه",
        "details": "چه اتفاقی افتاد؟",
        "preferences_prompt": "ترجیحات خود را انتخاب کنید",
        "date_prompt": "تاریخ",
    },
}


def _single_line(value, field):
    escaped = text(value, field)
    if any(ord(character) < 32 or ord(character) == 127 for character in value):
        raise ValueError(f"{field} must be a single line without control characters.")
    return escaped


def _options(data, field, optional=(), minimum=1):
    if not isinstance(data, list) or len(data) < minimum:
        raise ValueError(f"{field} must be an array with at least {minimum} option(s).")

    options = []
    seen = set()
    for index, item in enumerate(data):
        name = f"{field}[{index}]"
        check_fields(item, ("label", "value"), optional, name)
        label = text(item["label"], f"{name}.label")
        value = _single_line(item["value"], f"{name}.value")
        if item["value"] in seen:
            raise ValueError(f"{field} must have unique values.")
        seen.add(item["value"])
        description = text(item["description"], f"{name}.description") if "description" in item else ""
        checked = item.get("checked", False)
        if type(checked) is not bool:
            raise ValueError(f"{name}.checked must be a boolean.")
        options.append((label, value, description, checked))
    return options


def _field(label, control):
    return (
        '<label class="overlay-interaction-field">'
        f'<span class="overlay-interaction-label">{label}</span>{control}</label>'
    )


def _select(label, name, placeholder, options):
    option_markup = "".join(f'<option value="{value}">{label}</option>' for label, value, _, _ in options)
    control = (
        f'<select name="{name}" class="overlay-interaction-control" required>'
        f'<option value="" selected disabled>{placeholder}</option>{option_markup}</select>'
    )
    return _field(label, control)


def _choice_group(prompt, name, control_type, options, *, required=False, requirement=None, rating=False):
    choices = []
    for label, value, description, checked in options:
        flags = " required" if required else ""
        if checked:
            flags += " checked"
        detail = f'<small>{description}</small>' if description else ""
        option_label = f' data-option-label="{label}"' if name == "choice" else ""
        contents = (
            f'<span class="overlay-rating-star" aria-hidden="true"></span><span class="overlay-rating-label">{label}</span>'
            if rating else f'<span>{label}{detail}</span>'
        )
        choices.append(
            '<label class="overlay-interaction-choice">'
            f'<input type="{control_type}" name="{name}" value="{value}"{flags}{option_label}>'
            f'{contents}</label>'
        )
    group_attributes = ""
    hint = ""
    if requirement:
        hint_id, message = requirement
        group_attributes = f' data-uipro-required-options="{message}" aria-describedby="{hint_id}"'
        hint = f'<p id="{hint_id}" class="overlay-interaction-requirement">{message}</p>'
    layout = "overlay-interaction-rating" if rating else "overlay-interaction-options"
    return (
        f'<fieldset class="overlay-interaction-group"{group_attributes}><legend>{prompt}</legend>{hint}'
        f'<div class="{layout}">{"".join(choices)}</div></fieldset>'
    )


def _typed_confirmation(data, kind, section_id, labels):
    token = _single_line(data["confirmation"], f"{kind}.confirmation")
    if data["confirmation"].strip() != data["confirmation"]:
        raise ValueError(f"{kind}.confirmation cannot begin or end with whitespace.")
    hint_id = f"{section_id}-confirmation-hint"
    input_id = f"{section_id}-confirmation-input"
    return (
        '<div class="overlay-interaction-field">'
        f'<label for="{input_id}" class="overlay-interaction-label">{labels["confirmation"]}</label>'
        f'<code id="{hint_id}" class="overlay-interaction-confirmation-token"><bdi>{token}</bdi></code>'
        f'<input id="{input_id}" type="text" name="confirmation" class="overlay-interaction-control" '
        f'aria-describedby="{hint_id}" dir="auto" autocomplete="off" autocapitalize="off" spellcheck="false" required>'
        '</div>'
    )


def _date_control(data, kind, labels):
    attributes = "".join(f' {attribute}="{value}"' for attribute, value in date_bounds(data, kind).items())
    prompt = text(data.get("prompt", labels["date_prompt"]), f"{kind}.prompt")
    return _field(prompt, f'<input type="date" name="date" class="overlay-interaction-control"{attributes} required>')


def _fields(kind, data, section_id, labels):
    if kind in ("overlay-confirm", "overlay-typed-confirm"):
        decision = '<input type="hidden" name="decision" value="confirm">'
        if kind == "overlay-typed-confirm":
            return decision + _typed_confirmation(data, kind, section_id, labels)
        return decision
    if kind in ("overlay-select", "overlay-multi-select", "overlay-vote"):
        prompt = text(data["prompt"], f"{kind}.prompt")
        optional = ("description", "votes") if kind == "overlay-vote" else ("description",) if kind == "overlay-multi-select" else ()
        options = _options(data["options"], f"{kind}.options", optional, minimum=2)
        if kind == "overlay-select":
            return _select(prompt, "selection", labels["choose"], options)
        if kind == "overlay-multi-select":
            requirement = (f"{section_id}-selection-requirement", labels["multi_hint"])
            return _choice_group(prompt, "selection", "checkbox", options, requirement=requirement)
        return _choice_group(prompt, "choice", "radio", options, required=True)
    if kind == "overlay-rating":
        prompt = text(data.get("prompt", labels["rate"]), f"{kind}.prompt")
        options = [
            (labels["score"].format(value=digit), str(value), "", False)
            for value, digit in enumerate(labels["digits"], 1)
        ]
        return _choice_group(prompt, "rating", "radio", options, required=True, rating=True)
    if kind == "overlay-feedback":
        prompt = text(data.get("prompt", labels["feedback_prompt"]), f"{kind}.prompt")
        return _field(prompt, '<textarea name="feedback" class="overlay-interaction-control" rows="4" required></textarea>')
    if kind == "overlay-report-issue":
        options = _options(data["categories"], f"{kind}.categories")
        return (
            _select(labels["category"], "category", labels["choose"], options)
            + _field(labels["summary"], '<input type="text" name="summary" class="overlay-interaction-control" required>')
            + _field(labels["details"], '<textarea name="details" class="overlay-interaction-control" rows="4" required></textarea>')
        )
    if kind == "overlay-preferences":
        prompt = text(data.get("prompt", labels["preferences_prompt"]), f"{kind}.prompt")
        options = _options(data["options"], f"{kind}.options", ("description", "checked"))
        return _choice_group(prompt, "preferences", "checkbox", options)
    return _date_control(data, kind, labels)


def _vote_results(options):
    if not any("votes" in option for option in options):
        return ""
    entries = []
    for option in options:
        votes = option.get("votes")
        if type(votes) is not int or votes < 0:
            raise ValueError("Poll results require a nonnegative vote count for every option.")
        value = text(option["value"], "Poll value")
        label = text(option["label"], "Poll label")
        entries.append(f'<div data-vote-value="{value}"><dt>{label}</dt><dd><bdi>{votes}</bdi></dd></div>')
    return f'<dl class="overlay-vote-results" data-overlay-vote-results hidden>{"".join(entries)}</dl>'


def render(kind, data, section_id, rtl, *, title):
    """Validate a preset payload and render its decision or input form."""
    required, optional = _SCHEMAS[kind]
    check_fields(data, required, (*_BASE_FIELDS, *optional), field=kind)
    labels = ui_copy(rtl, _COPY)
    default_trigger, default_submit, result = labels[kind.removeprefix("overlay-")]
    description = ""
    if "description" in data:
        copy = text(data["description"], f"{kind}.description")
        warning = " overlay-interaction-warning" if kind == "overlay-typed-confirm" else ""
        description = f'<p class="overlay-interaction-description{warning}">{copy}</p>'
    form = overlay_form(
        fields=_fields(kind, data, section_id, labels),
        submit=data.get("submit", default_submit),
        result=result,
        event=kind,
        rtl=rtl,
        confirmation=data.get("confirmation"),
        submit_is_generated="submit" not in data,
    )
    panel = overlay(
        section_id=section_id,
        rtl=rtl,
        title=title,
        trigger=data.get("trigger", default_trigger),
        trigger_is_generated="trigger" not in data,
        body=f'<div class="overlay-interaction">{description}{form}</div>',
    )
    return panel + (_vote_results(data["options"]) if kind == "overlay-vote" else "")
