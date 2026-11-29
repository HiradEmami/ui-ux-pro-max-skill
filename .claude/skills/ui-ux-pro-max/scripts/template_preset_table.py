"""Reusable table with the catalog's keyboard-scroll behavior."""

from math import isfinite

from template_locale import ui_language
from template_localized_value import localized_markup
from template_preset_locale import preset_copy
from template_preset_empty_state import CSS as STATE_CSS, render_state
from template_preset_support import check_fields, text


CSS = STATE_CSS + """
.template-preset-table .catalog-table-region {
  min-inline-size: 0;
}
.template-preset-table :is(.catalog-table-hint, .preset-table-empty) {
  margin-block: .5rem;
  font-size: .9rem;
}
.template-preset-table .catalog-table {
  max-inline-size: 100%;
  overflow-x: auto;
}
.template-preset-table .catalog-table:focus-visible {
  outline-offset: -3px;
}
.template-preset-table table {
  inline-size: 100%;
  min-inline-size: 24rem;
  border-collapse: collapse;
}
.template-preset-table thead {
  background: var(--color-muted);
  color: var(--color-muted-foreground);
}
.template-preset-table :is(th, td) {
  padding: .65rem;
  border-block-end: 1px solid var(--color-border);
  text-align: start;
  overflow-wrap: anywhere;
  white-space: pre-wrap;
}
.template-preset-table[data-preset-variant="compact"] :is(th, td) {
  padding-block: var(--ui-space-1);
}
.template-preset-table [data-motion-row-details][hidden],
.template-preset-table [data-motion-show-row][hidden] { display: none; }
.template-preset-table [data-motion-show-row] {
  display: inline-flex; gap: .3rem; align-items: center; min-block-size: 44px;
  color: inherit; background: var(--ui-surface); border: 1px solid var(--ui-border);
  border-radius: var(--ui-control-radius); font: inherit; cursor: pointer;
}
.template-preset-table [data-motion-show-row] span { display: inline-block; }
[dir="rtl"] .template-preset-table [data-motion-show-row]:not([aria-expanded="true"]) span { transform: scaleX(-1); }
.template-preset-table [data-motion-show-row][aria-expanded="true"] span { transform: rotate(90deg); }
.template-preset-table [data-motion-row-details] td { background: var(--ui-muted); }
@media (prefers-reduced-motion: no-preference) {
  .template-preset-table [data-motion-show-row] span { transition: transform var(--motion-fast, 120ms) var(--motion-ease, ease-out); }
  .template-preset-table [data-motion-row-details]:not([hidden]) td { animation: motion-field-reveal var(--motion-base, 180ms) var(--motion-ease, ease-out); }
}
"""


def _value(value, field):
    if isinstance(value, dict):
        return localized_markup(value, field)
    if isinstance(value, str):
        return text(value, field) if value.strip() else value
    if type(value) is int or (type(value) is float and isfinite(value)):
        return str(value)
    raise ValueError(f"{field} must be text or a finite number.")


def render(data, section_id, rtl, *, record_attributes=None):
    """Render preescaped column headings and data using the existing table."""
    from template_library import _table

    check_fields(data, ("rows",), ("description", "empty", "row_details"), "Table preset")
    rows = data["rows"]
    if not isinstance(rows, list) or not rows:
        raise ValueError("Table rows must start with a row of column headings.")
    header = rows[0]
    if not isinstance(header, list) or len(header) < 2:
        raise ValueError("Table rows must start with at least two column headings.")
    if len(rows) * len(header) > 32_000:
        raise ValueError("A table may contain at most 32,000 cells.")

    escaped = [[text(label, f"rows[0][{index}]") for index, label in enumerate(header)]]
    for index, row in enumerate(rows[1:], 1):
        if not isinstance(row, list) or len(row) != len(header):
            raise ValueError(f"Table rows[{index}] must have {len(header)} cells.")
        escaped.append([_value(value, f"rows[{index}][{column}]") for column, value in enumerate(row)])

    description = ""
    if "description" in data:
        description = f'<p>{text(data["description"], "description")}</p>'
    authored_empty = render_state(data["empty"], "Table empty state") if "empty" in data else ""
    empty = ""
    if len(escaped) == 1:
        if authored_empty:
            return description + authored_empty
        if record_attributes is None:
            language = ui_language(rtl)
            message = preset_copy(rtl, "table_empty", "No rows to display.", "هنوز داده‌ای برای نمایش وجود ندارد.")
            empty = f'<p class="preset-table-empty" lang="{language}">{message}</p>'
    heading = f'{text(section_id, "Table section ID")}-heading'
    details = data.get("row_details")
    if details is not None:
        if not isinstance(details, list) or len(details) != len(rows) - 1:
            raise ValueError("Table row_details must have one entry for each data row.")
        expanded = []
        for index, detail in enumerate(details, 1):
            if detail is None:
                expanded.append("")
                continue
            location = f"row_details[{index}]"
            check_fields(detail, ("label", "text"), field=location)
            label = text(detail["label"], f"{location}.label")
            note = text(detail["text"], f"{location}.text")
            identifier = f"{section_id}-details-{index}"
            escaped[index][-1] += (
                f' <button type="button" data-motion-show-row aria-controls="{identifier}" '
                f'aria-expanded="false" hidden>{label} <span aria-hidden="true">›</span></button>'
            )
            expanded.append(f'<tr id="{identifier}" data-motion-row-details><td colspan="{len(header)}">{note}</td></tr>')
        details = expanded
    return description + _table(escaped, heading, rtl, record_attributes=record_attributes, row_details=details) + empty
