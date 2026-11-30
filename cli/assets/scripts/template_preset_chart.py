"""Render offline line and bar charts from typed values shared with a data table."""

from decimal import Decimal
from itertools import groupby

from template_locale import ui_copy, ui_language
from template_localized_value import localized_markup, missing_value_markup
from template_preset_support import check_fields, text


CSS = """
.template-preset-chart .chart-header {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: .4rem .75rem;
  margin-block-end: .6rem;
}
.template-preset-chart .chart-summary { margin: 0; color: var(--ui-muted-text); }
.template-preset-chart .chart-unit {
  padding: .18rem .5rem;
  border-radius: var(--ui-control-radius);
  background: var(--ui-muted);
  color: var(--ui-muted-text);
  font-size: .8rem;
  font-weight: 600;
}
.template-preset-chart .chart-viewport {
  max-inline-size: 100%;
  overflow-x: auto;
  scrollbar-color: var(--ui-muted-text) transparent;
  scrollbar-width: thin;
  margin-block-end: 1rem;
  padding-block: .25rem .5rem;
}
.template-preset-chart .chart-plot {
  display: grid;
  grid-template-columns: max-content 1fr;
  grid-template-rows: 9.375rem auto;
  gap: .4rem .6rem;
}
.template-preset-chart .chart-scale {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  justify-content: space-between;
  padding-block: .25rem;
  min-inline-size: 2rem;
  color: var(--ui-muted-text);
  font-size: .8rem;
  font-variant-numeric: tabular-nums;
}
.template-preset-chart .chart-scale > span {
  white-space: nowrap;
}
.template-preset-chart .chart-svg { display: block; min-inline-size: 0; inline-size: 100%; block-size: 100%; }
.template-preset-chart .chart-grid {
  stroke: var(--ui-border);
  vector-effect: non-scaling-stroke;
}
.template-preset-chart .chart-zero {
  stroke: var(--ui-muted-text);
  vector-effect: non-scaling-stroke;
}
.template-preset-chart .chart-bar { fill: var(--ui-surface-text); }
.template-preset-chart .chart-line,
.template-preset-chart .chart-point,
.template-preset-chart .chart-zero-bar {
  fill: none;
  stroke: var(--ui-surface-text);
  stroke-width: 2px;
  vector-effect: non-scaling-stroke;
}
.template-preset-chart .chart-point { stroke-width: 6px; stroke-linecap: round; }
.template-preset-chart .chart-labels {
  grid-column: 2;
  display: grid;
  grid-auto-flow: column;
  grid-auto-columns: minmax(4.5rem, 1fr);
  min-inline-size: max-content;
  align-items: start;
  list-style: none;
  margin: 0;
  padding: 0;
  color: var(--ui-muted-text);
  font-size: .8rem;
  text-align: center;
}
.template-preset-chart .chart-labels li { padding-inline: .25rem; white-space: nowrap; }
.template-preset-chart .catalog-table { max-inline-size: 100%; overflow-x: auto; }
.template-preset-chart .catalog-table-hint {
  margin-block: 0 .5rem;
  color: var(--ui-muted-text);
  font-size: .9rem;
}
.template-preset-chart .catalog-table table {
  inline-size: 100%;
  min-inline-size: 15rem;
  border-collapse: collapse;
  text-align: start;
}
.template-preset-chart .catalog-table thead { background: var(--ui-muted); color: var(--ui-muted-text); }
.template-preset-chart .catalog-table :is(th, td) {
  padding: .5rem .65rem;
  border-block-end: 1px solid var(--ui-border);
  text-align: start;
}
"""


_COPY = {
    "en": ("Period", "Value", "No values were recorded.",
           "Recorded range: {minimum} to {maximum}. Missing values: {missing}."),
    "fa": ("بازه", "مقدار", "هیچ مقداری ثبت نشده است.",
           "دامنهٔ ثبت‌شده: {minimum} تا {maximum}. مقادیر ثبت‌نشده: {missing}."),
    "ar": ("الفترة", "القيمة", "لم تُسجَّل أي قيم.",
           "النطاق المسجَّل: من {minimum} إلى {maximum}. القيم المفقودة: {missing}."),
    "he": ("תקופה", "ערך", "לא נרשמו ערכים.",
           "הטווח שנרשם: {minimum} עד {maximum}. ערכים חסרים: {missing}."),
    "zh": ("时段", "数值", "没有记录数值。",
           "记录范围：{minimum} 至 {maximum}。缺失值：{missing}。"),
    "ja": ("期間", "値", "記録された値はありません。",
           "記録範囲：{minimum} ～ {maximum}。欠損値：{missing}。"),
    "hi": ("अवधि", "मान", "कोई मान दर्ज नहीं हुआ।",
           "दर्ज सीमा: {minimum} से {maximum}। अनुपलब्ध मान: {missing}।"),
    "de": ("Zeitraum", "Wert", "Es wurden keine Werte erfasst.",
           "Erfasster Bereich: {minimum} bis {maximum}. Fehlende Werte: {missing}."),
    "es": ("Periodo", "Valor", "No se registraron valores.",
           "Intervalo registrado: de {minimum} a {maximum}. Valores faltantes: {missing}."),
    "fr": ("Période", "Valeur", "Aucune valeur enregistrée.",
           "Plage enregistrée : de {minimum} à {maximum}. Valeurs manquantes : {missing}."),
}


def _points(values):
    if not isinstance(values, list) or not values:
        raise ValueError("Chart.points must be a nonempty list.")
    points = []
    measurement = None
    for index, point in enumerate(values):
        field = f"Chart.points[{index}]"
        check_fields(point, ("label", "value"), field=field)
        label = text(point["label"], f"{field}.label")
        value = point["value"]
        if value is None:
            points.append((label, None, None))
            continue
        if not isinstance(value, dict):
            raise ValueError(f"{field}.value must be a typed number, money amount, or null.")
        markup = localized_markup(value, f"{field}.value", ("number", "money"))
        value_kind = (value["type"], value.get("currency"))
        if measurement is not None and measurement != value_kind:
            raise ValueError("Chart.points must use one value type and one currency.")
        measurement = value_kind
        points.append((label, Decimal(str(value["value"])), markup))
    return points


def _axis_number(number):
    return localized_markup({"type": "number", "value": number}, "Chart scale")


def _baseline(width, position, style):
    return f'<line class="{style}" x1="0" x2="{width}" y1="{position}" y2="{position}"/>'


def _bar_marks(positions, zero, *, indexed=False, width=30, offset=0):
    output = []
    for index, position in enumerate(positions):
        if position is None:
            continue
        x, y = position
        x += offset
        marker = f' data-chart-point="{index}"' if indexed else ""
        if y == zero:
            output.append(
                f'<line class="chart-zero-bar" x1="{x - width / 2:g}" x2="{x + width / 2:g}" y1="{y}" y2="{y}"{marker}/>'
            )
        else:
            output.append(
                f'<rect class="chart-bar" x="{x - width / 2:g}" y="{min(y, zero)}" width="{width}" '
                f'height="{abs(y - zero):.2f}"{marker}/>'
            )
    return "".join(output)


def _line_marks(positions, *, indexed=False):
    lines = []
    for present, segment in groupby(enumerate(positions), key=lambda point: point[1] is not None):
        if not present:
            continue
        points = list(segment)
        if len(points) > 1:
            coordinates = " ".join(f"{x},{y}" for _, (x, y) in points)
            lines.append(f'<polyline class="chart-line" points="{coordinates}"/>')
        for index, (x, y) in points:
            marker = f' data-chart-point="{index}"' if indexed else ""
            lines.append(f'<path class="chart-point" d="M{x} {y}h0"{marker}/>')
    return "".join(lines)


def _plot(points, low, high, kind, heading, rtl, *, indexed=False, comparison=()):
    lower = min(low[0], Decimal(0))
    upper = max(high[0], Decimal(0))
    if lower == upper:
        upper = Decimal(1)
    zero_label = _axis_number(0)
    lower_label = zero_label if lower == 0 else low[1]
    upper_label = high[1] if high[0] > 0 else (_axis_number(1) if lower == 0 else zero_label)

    def height(value):
        return round(138 - float((value - lower) / (upper - lower)) * 126, 2)

    count = len(points)
    width = count * 60
    zero = height(0)
    def positions(values):
        return [None if value is None else (60 * (count - 1 - index if rtl else index) + 30, height(value))
                for index, (_, value, _) in enumerate(values)]

    grid = _baseline(width, height(lower), "chart-grid") + _baseline(width, height(upper), "chart-grid")
    def mark(values, *, indices=False, series=0):
        points_at = positions(values)
        if kind == "line":
            return _line_marks(points_at, indexed=indices)
        if not comparison:
            return _bar_marks(points_at, zero, indexed=indices)
        offset = (series - len(comparison) / 2) * (-10 if rtl else 10)
        return _bar_marks(points_at, zero, indexed=indices, width=8, offset=offset)

    marks = mark(points, indices=indexed)
    if comparison:
        marks = '<g data-chart-series="0">' + marks + '</g>' + "".join(
            f'<g data-chart-series="{index}">{mark(values, series=index)}</g>'
            for index, (_, values) in enumerate(comparison, 1)
        )
    labels = "".join(f"<li><bdi>{label}</bdi></li>" for label, _, _ in points)
    return (
        f'<div class="chart-viewport" role="region" aria-labelledby="{heading}" tabindex="0">'
        '<div class="chart-plot" aria-hidden="true">'
        f'<div class="chart-scale"><span>{upper_label}</span><span>{lower_label}</span></div>'
        f'<svg class="chart-svg" viewBox="0 0 {width} 150" preserveAspectRatio="none" focusable="false">'
        f'{grid}{_baseline(width, zero, "chart-zero")}{marks}</svg>'
        f'<ol class="chart-labels">{labels}</ol></div></div>'
    )


def render(data, section_id, rtl):
    """Draw and describe the same points used by the native data table."""
    from template_library import _table

    check_fields(data, ("kind", "unit", "points"), ("controls",), field="Chart")
    kind = data["kind"]
    if kind not in ("line", "bar"):
        raise ValueError("Chart.kind must be line or bar.")
    unit = text(data["unit"], "Chart.unit")
    points = _points(data["points"])
    category, value_name, empty, range_copy = ui_copy(rtl, _COPY)
    language = ui_language(rtl)
    heading = f"{section_id}-heading"
    if "controls" in data:
        from template_motion_chart import interactive_chart

        return interactive_chart(data, kind, unit, points, heading, rtl)
    observed = [(value, markup) for _, value, markup in points if value is not None]
    plot = ""
    summary = empty
    if observed:
        low = min(observed, key=lambda item: item[0])
        high = max(observed, key=lambda item: item[0])
        summary = range_copy.format(minimum=low[1], maximum=high[1],
                                    missing=_axis_number(len(points) - len(observed)))
        plot = _plot(points, low, high, kind, heading, rtl)
    rows = [[f'<span lang="{language}">{category}</span>',
             f'<span lang="{language}">{value_name}</span> (<bdi>{unit}</bdi>)']]
    rows.extend([f"<bdi>{label}</bdi>", markup if markup is not None else missing_value_markup(rtl)]
                for label, _, markup in points)
    return (
        f'<div class="chart-header"><p class="chart-summary" lang="{language}">{summary}</p>'
        f'<bdi class="chart-unit">{unit}</bdi></div>{plot}' + _table(rows, heading, rtl)
    )
