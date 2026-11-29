"""Interactive chart variants with stable axes, marks, and accessible values."""

from template_locale import ui_copy, ui_language
from template_localized_value import missing_value_markup
from template_preset_support import check_fields, text


CSS = """
[data-motion-chart] .motion-chart-controls {
  display: flex; flex-wrap: wrap; align-items: end; gap: .75rem 1rem; margin-block-end: .8rem;
}
[data-motion-chart] [hidden] { display: none; }
[data-motion-chart] :is(label, fieldset) { min-inline-size: 0; }
[data-motion-chart] fieldset { display: flex; flex-wrap: wrap; padding: 0; border: 0; gap: .5rem 1rem; }
[data-motion-chart] select {
  max-inline-size: 100%; min-block-size: 44px; color: inherit; background: var(--ui-surface);
  border: 1px solid var(--ui-border); border-radius: var(--ui-control-radius); font: inherit;
}
[data-motion-chart] .motion-chart-inspector { display: flex; flex-wrap: wrap; align-items: baseline; gap: .5rem; margin-block: .5rem; }
[data-motion-chart] .motion-chart-inspector output { font-weight: 700; }
[data-motion-chart] .chart-point[data-chart-current] { stroke-width: 9px; }
[data-motion-chart] .chart-bar[data-chart-current] { stroke: var(--ui-action); stroke-width: 3px; vector-effect: non-scaling-stroke; }
[data-motion-chart] .chart-zero-bar[data-chart-current] { stroke-width: 4px; }
[data-motion-chart] [data-chart-series="1"] .chart-line { stroke-dasharray: 5 4; }
[data-motion-chart] [data-chart-series="2"] .chart-line { stroke-dasharray: 9 3 2 3; }
[data-motion-chart] [data-chart-series="3"] .chart-line { stroke-dasharray: 2 3; }
[data-motion-chart] [data-chart-series] { opacity: 1; }
[data-motion-chart] [data-chart-series][data-muted] { opacity: 0; pointer-events: none; }
[data-motion-chart] [data-chart-series]:not([data-chart-series="0"]) .chart-bar {
  fill: none; stroke: var(--ui-surface-text); stroke-width: 1.25px; vector-effect: non-scaling-stroke;
}
[data-motion-chart] [data-chart-series="2"] .chart-bar { stroke-dasharray: 2 2; }
[data-motion-chart] [data-chart-series="3"] .chart-bar { stroke-dasharray: 5 2; }
[data-motion-chart] .motion-legend-sample { margin-inline-end: .25rem; font-family: monospace; font-weight: 700; }
@media (prefers-reduced-motion: no-preference) {
  [data-motion-chart] [data-chart-series] { transition: opacity var(--motion-base, 180ms) var(--motion-ease, ease-out); }
  [data-motion-chart] [data-chart-point] { transition: stroke-width var(--motion-fast, 120ms) var(--motion-ease, ease-out); }
}
"""


SCRIPT = r"""
(() => {
  for (const chart of document.querySelectorAll('[data-motion-chart]')) {
    const panels = Array.from(chart.querySelectorAll('[data-chart-panel]'));
    const period = chart.querySelector('[data-chart-period]');
    const legend = Array.from(chart.querySelectorAll('[data-chart-legend] input'));
    const controls = chart.querySelector('.motion-chart-controls');
    const pointer = matchMedia('(hover: hover)');
    let active = 0;

    function inspect(panel) {
      const select = panel.querySelector('[data-chart-inspector]');
      if (!select) return;
      const output = panel.querySelector('.motion-chart-inspector output');
      const points = new Map(Array.from(panel.querySelectorAll('[data-chart-point]'), point => [point.dataset.chartPoint, point]));
      const rows = panel.querySelector('tbody').rows;
      function show(index) {
        for (const [key, mark] of points) mark.toggleAttribute('data-chart-current', key === index && !mark.closest('[data-muted]'));
        const cell = rows[Number(index)]?.cells[1];
        output.textContent = index !== '' && cell && !cell.hidden ? cell.textContent : '';
      }
      select.closest('label').hidden = false;
      select.addEventListener('change', () => show(select.value));
      panel.addEventListener('uipro:chart-legend', () => show(select.value));
      panel.querySelector('svg')?.addEventListener('pointerover', event => {
        const mark = event.target.closest('[data-chart-point]');
        if (!pointer.matches || !mark) return;
        select.value = mark.dataset.chartPoint;
        show(select.value);
      });
    }

    function displayLegend() {
      const panel = panels[active];
      for (const [index, input] of legend.entries()) {
        panel.querySelector(`[data-chart-series="${index}"]`)?.toggleAttribute('data-muted', !input.checked);
        for (const row of panel.querySelectorAll('table tr')) row.cells[index + 1].hidden = !input.checked;
      }
      panel.dispatchEvent(new Event('uipro:chart-legend'));
    }

    function switchPanel(index) {
      const before = panels[active];
      const after = panels[index];
      const oldBars = new Map(Array.from(before.querySelectorAll('rect[data-chart-point]'), rect => [rect.dataset.chartPoint, rect]));
      const original = before.querySelector('.chart-zero')?.getAttribute('y1') || '0';
      if (after === before) return;
      before.hidden = true;
      after.hidden = false;
      active = index;
      const oldSelection = before.querySelector('[data-chart-inspector]');
      const newSelection = after.querySelector('[data-chart-inspector]');
      if (oldSelection && newSelection) newSelection.value = oldSelection.value;
      displayLegend();
      if (!matchMedia('(prefers-reduced-motion: no-preference)').matches) return;
      const y = mark => `${mark.getAttribute('y')}px`;
      const height = mark => `${mark.getAttribute('height')}px`;
      for (const bar of after.querySelectorAll('rect[data-chart-point]')) {
        const prior = oldBars.get(bar.dataset.chartPoint);
        const starting = prior ? {y: y(prior), height: height(prior)} : {y: `${original}px`, height: '0px'};
        bar.animate([starting, {y: y(bar), height: height(bar)}], {duration: 180, easing: 'ease-out'});
      }
    }

    for (const panel of panels) inspect(panel);
    if (controls) controls.hidden = false;
    period?.addEventListener('change', () => switchPanel(Number(period.value)));
    for (const input of legend) input.addEventListener('change', displayLegend);
  }
})();
"""


def _groups(groups, name, labels):
    from template_preset_chart import _points

    field = f"Chart.controls.{name}"
    if not isinstance(groups, list) or not 1 <= len(groups) <= 3:
        raise ValueError(f"{field} must contain 1–3 series.")
    entries = []
    for index, group in enumerate(groups):
        location = f"{field}[{index}]"
        check_fields(group, ("label", "points"), field=location)
        points = _points(group["points"])
        if tuple(point[0] for point in points) != labels:
            raise ValueError(f"{location}.points must use the main chart labels in the same order.")
        entries.append((text(group["label"], f"{location}.label"), points))
    return entries


def _measurements(raw):
    return {(point["value"]["type"], point["value"].get("currency")) for point in raw if point["value"] is not None}


def _period_menu(label, periods):
    options = "".join(f'<option value="{index}">{name}</option>' for index, (name, _) in enumerate(periods))
    return f'<label>{label} <select data-chart-period>{options}</select></label>'


def _legend(label, entries):
    marks = ("━", "╌", "┄", "┈")
    labels = "".join(
        f'<label><input type="checkbox" checked><span class="motion-legend-sample" aria-hidden="true">{mark}</span>{entry[0]}</label>'
        for entry, mark in zip(entries, marks)
    )
    return f'<fieldset data-chart-legend><legend>{label}</legend>{labels}</fieldset>'


def _inspector(label, points):
    options = "".join(f'<option value="{index}">{name}</option>' for index, (name, _, _) in enumerate(points))
    return (f'<div class="motion-chart-inspector"><label hidden>{label} '
            f'<select data-chart-inspector><option value=""></option>{options}</select></label><output role="status"></output></div>')


def interactive_chart(data, kind, unit, points, heading, rtl):
    from template_library import _table
    from template_preset_chart import _COPY, _axis_number, _plot

    controls = data["controls"]
    check_fields(controls, (), ("inspect_label", "base_label", "period_label", "periods", "legend_label", "series"), "Chart.controls")
    labels = tuple(point[0] for point in points)
    if len(labels) > 120:
        raise ValueError("Interactive charts may use at most 120 points.")
    inspect_label = text(controls["inspect_label"], "Chart.controls.inspect_label") if "inspect_label" in controls else ""
    periods = _groups(controls["periods"], "periods", labels) if "periods" in controls else []
    series = _groups(controls["series"], "series", labels) if "series" in controls else []
    if not (inspect_label or periods or series):
        raise ValueError("Chart.controls needs inspection, periods, or comparison series.")
    measurements = _measurements(data["points"])
    for group in [*controls.get("periods", []), *controls.get("series", [])]:
        measurements.update(_measurements(group["points"]))
    if len(measurements) > 1:
        raise ValueError("Interactive chart variants must share one value type and one currency.")
    if periods or series:
        base = text(controls.get("base_label"), "Chart.controls.base_label")
    else:
        base = ""
    frames = [(base, points), *periods]
    if len({name for name, _ in frames}) != len(frames) or len({name for name, _ in [frames[0], *series]}) != len(series) + 1:
        raise ValueError("Chart.controls labels must be unique within their control.")
    recorded = [(value, markup) for _, shape in [*frames, *series] for _, value, markup in shape if value is not None]
    limits = (min(recorded, key=lambda value: value[0]), max(recorded, key=lambda value: value[0])) if recorded else None
    category, value_name, blank, range_copy = ui_copy(rtl, _COPY)
    language = ui_language(rtl)
    menu = ""
    if periods:
        menu += _period_menu(text(controls.get("period_label"), "Chart.controls.period_label"), frames)
    if series:
        menu += _legend(text(controls.get("legend_label"), "Chart.controls.legend_label"), [frames[0], *series])
    if menu:
        menu = f'<div class="motion-chart-controls" hidden>{menu}</div>'
    missing = missing_value_markup(rtl)
    panels = []
    for index, (name, values) in enumerate(frames):
        observed = [(value, markup) for _, value, markup in values if value is not None]
        summary = blank
        if observed:
            low = min(observed, key=lambda value: value[0])[1]
            high = max(observed, key=lambda value: value[0])[1]
            summary = range_copy.format(minimum=low, maximum=high, missing=_axis_number(len(values) - len(observed)))
        plot = _plot(values, *limits, kind, heading, rtl, indexed=bool(inspect_label or periods), comparison=series) if limits else ""
        inspector = _inspector(inspect_label, values) if inspect_label else ""
        headings = [f'<span lang="{language}">{category}</span>']
        if series:
            base_label = base if periods else name
            headings.extend(f'<bdi>{label}</bdi> (<bdi>{unit}</bdi>)' for label in [base_label, *(label for label, _ in series)])
        else:
            headings.append(f'<span lang="{language}">{value_name}</span> (<bdi>{unit}</bdi>)')
        rows = [[f'<bdi>{label}</bdi>', *(point[2] or missing for point in (values[row], *(shape[row] for _, shape in series)))]
                for row, label in enumerate(labels)]
        hidden = " hidden" if index else ""
        panels.append(f'<div data-chart-panel{hidden}><div class="chart-header">'
                      f'<p class="chart-summary" lang="{language}">{summary}</p><bdi class="chart-unit">{unit}</bdi></div>'
                      f'{plot}{inspector}{_table([headings, *rows], heading, rtl)}</div>')
    return '<div data-motion-chart>' + menu + "".join(panels) + '</div>'
