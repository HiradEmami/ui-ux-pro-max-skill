"""Render a compact metrics, pinning, and activity workspace with local update hooks."""

from html import escape
import math

from template_locale import ui_copy, ui_language
from template_localized_value import localized_markup
from template_presentation import is_section_key
from template_preset_support import check_fields, text


CSS = """
.template-preset-dashboard-controls :is(.motion-metrics, .motion-activity) {
  display: grid; gap: .7rem; padding: 0; margin: .65rem 0 1rem; list-style: none;
}
.template-preset-dashboard-controls .motion-metrics {
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 12rem), 1fr));
}
.template-preset-dashboard-controls [data-motion-pinned]:not(:has(li)),
.template-preset-dashboard-controls :is([data-motion-pin], [data-motion-refresh])[hidden] { display: none; }
.template-preset-dashboard-controls .motion-metrics > li {
  padding: .8rem; min-inline-size: 0; border: 1px solid var(--ui-border);
  border-radius: var(--ui-control-radius);
}
.template-preset-dashboard-controls :is(h3, h4, .motion-metrics p) { margin: 0 0 .45rem; }
.template-preset-dashboard-controls [data-motion-value] { font-size: 1.4rem; font-weight: 700; font-variant-numeric: tabular-nums; }
.template-preset-dashboard-controls [data-motion-threshold] {
  padding-inline-start: .5rem; border-inline-start: .2rem solid var(--ui-success, currentColor);
}
.template-preset-dashboard-controls [data-motion-threshold][data-alert="true"] {
  border-color: var(--ui-danger, currentColor); font-weight: 700;
}
.template-preset-dashboard-controls button {
  display: inline-flex; align-items: center; gap: .45rem; min-block-size: 44px; padding: .3rem .75rem;
  border: 1px solid var(--ui-border); border-radius: var(--ui-control-radius); background: var(--ui-surface);
  color: inherit; cursor: pointer; font: inherit;
}
.template-preset-dashboard-controls button[aria-pressed="true"] { background: var(--ui-muted); }
.template-preset-dashboard-controls .motion-activity li { padding: .5rem 0; border-block-end: 1px solid var(--ui-border); }
.template-preset-dashboard-controls .motion-refresh-icon { display: inline-block; }
"""


SCRIPT = r"""
(() => {
  for (const dashboard of document.querySelectorAll('[data-motion-dashboard]')) {
    const metrics = dashboard.querySelector('[data-motion-metrics]');
    const pinned = dashboard.querySelector('[data-motion-pins]');
    const feed = dashboard.querySelector('[data-motion-activity]');
    const refresh = dashboard.querySelector('[data-motion-refresh]');
    const number = new Intl.NumberFormat(dashboard.lang, {maximumSignificantDigits: 21});
    const cards = new Map(Array.from(dashboard.querySelectorAll('[data-motion-metric]'), card => [card.dataset.motionMetric, card]));
    const feedKeys = new Set(Array.from(feed.children, item => item.dataset.motionActivityKey));
    let loadLatest;

    function emphasize(element) {
      element.removeAttribute('data-motion-touched');
      if (!matchMedia('(prefers-reduced-motion: no-preference)').matches) return;
      void element.offsetWidth;
      element.setAttribute('data-motion-touched', '');
    }
    dashboard.addEventListener('animationend', event => {
      if (event.animationName === 'motion-data-emphasis') event.target.removeAttribute('data-motion-touched');
    });

    for (const card of cards.values()) {
      const toggle = card.querySelector('[data-motion-pin]');
      toggle.hidden = false;
      toggle.addEventListener('click', () => {
        const selected = toggle.getAttribute('aria-pressed') === 'false';
        toggle.setAttribute('aria-pressed', String(selected));
        (selected ? pinned : metrics).append(card);
        toggle.focus();
        emphasize(card);
      });
    }

    function apply(payload) {
      for (const entry of Array.isArray(payload?.metrics) ? payload.metrics : []) {
        const card = cards.get(entry?.key);
        if (!card || !Number.isFinite(entry.value)) continue;
        const display = card.querySelector('[data-motion-value]');
        if (Number(display.dataset.rawValue) === entry.value) continue;
        display.dataset.rawValue = String(entry.value);
        display.textContent = number.format(entry.value);
        emphasize(display);
        const threshold = card.querySelector('[data-motion-threshold]');
        if (!threshold) continue;
        const alert = String(entry.value >= Number(threshold.dataset.motionThreshold));
        if (alert === threshold.dataset.alert) continue;
        threshold.dataset.alert = alert;
        threshold.textContent = threshold.dataset[alert === 'true' ? 'atOrAbove' : 'below'];
        emphasize(threshold);
      }
      for (const entry of Array.isArray(payload?.activity) ? payload.activity : []) {
        if (typeof entry?.key !== 'string' || !entry.key || feedKeys.has(entry.key) ||
            typeof entry.text !== 'string' || !entry.text.trim()) continue;
        const item = document.createElement('li');
        item.textContent = entry.text;
        feedKeys.add(entry.key);
        feed.prepend(item);
        emphasize(item);
      }
    }

    dashboard.addEventListener('uipro:dashboard-updated', event => apply(event.detail));
    if (!refresh) continue;
    const refreshStatus = dashboard.querySelector('[data-motion-refresh-status]');
    function registerRefresh(callback) {
      if (typeof callback !== 'function') return;
      loadLatest = callback;
      refresh.hidden = false;
    }
    dashboard.addEventListener('uipro:dashboard-connect', event => registerRefresh(event.detail?.refresh));
    dashboard.dispatchEvent(new CustomEvent('uipro:dashboard-ready', {bubbles: true, detail: {registerRefresh}}));
    refresh.addEventListener('click', async () => {
      if (refresh.getAttribute('aria-busy') === 'true') return;
      refresh.setAttribute('aria-busy', 'true');
      refresh.setAttribute('aria-disabled', 'true');
      refreshStatus.textContent = refresh.dataset.waiting;
      try {
        apply(await loadLatest());
        refreshStatus.textContent = refresh.dataset.complete;
      } catch {
        refreshStatus.textContent = refresh.dataset.error;
      } finally {
        refresh.removeAttribute('aria-busy');
        refresh.removeAttribute('aria-disabled');
      }
    });
  }
})();
"""


_COPY = {
    "en": ("Metrics", "Pinned metrics", "Pin", "Activity"),
    "fa": ("شاخص‌ها", "شاخص‌های سنجاق‌شده", "سنجاق", "فعالیت‌ها"),
    "ar": ("المؤشرات", "المؤشرات المثبّتة", "تثبيت", "النشاط"),
    "he": ("מדדים", "מדדים מוצמדים", "הצמדה", "פעילות"),
    "zh": ("指标", "已固定指标", "固定", "活动"),
    "ja": ("指標", "固定した指標", "固定", "アクティビティ"),
    "hi": ("मेट्रिक", "पिन किए गए मेट्रिक", "पिन करें", "गतिविधि"),
    "de": ("Kennzahlen", "Angeheftete Kennzahlen", "Anheften", "Aktivität"),
    "es": ("Métricas", "Métricas fijadas", "Fijar", "Actividad"),
    "fr": ("Indicateurs", "Indicateurs épinglés", "Épingler", "Activité"),
}


def _numeric(value, field):
    safe_integer = type(value) is int and abs(value) <= 2**53 - 1
    finite_float = type(value) is float and math.isfinite(value)
    if not (safe_integer or finite_float):
        raise ValueError(f"{field} must be a finite number.")
    return value


def _metric(entry, index, pin):
    field = f"Dashboard controls.metrics[{index}]"
    check_fields(entry, ("key", "label", "value"), ("threshold",), field=field)
    key = entry["key"]
    if not is_section_key(key):
        raise ValueError(f"{field}.key must be a valid section key.")
    label = text(entry["label"], f"{field}.label")
    value = _numeric(entry["value"], f"{field}.value")
    markup = localized_markup({"type": "number", "value": value}, f"{field}.value")
    indicator = ""
    if "threshold" in entry:
        threshold = entry["threshold"]
        check_fields(threshold, ("value", "at_or_above", "below"), field=f"{field}.threshold")
        boundary = _numeric(threshold["value"], f"{field}.threshold.value")
        above = text(threshold["at_or_above"], f"{field}.threshold.at_or_above")
        below = text(threshold["below"], f"{field}.threshold.below")
        alert = value >= boundary
        indicator = (
            f'<p data-motion-threshold="{boundary}" data-at-or-above="{above}" data-below="{below}" '
            f'data-alert="{str(alert).lower()}" role="status">{above if alert else below}</p>'
        )
    return key, (
        f'<li data-motion-metric="{key}"><h4><bdi>{label}</bdi></h4>'
        f'<p data-motion-value data-raw-value="{value}" role="status">{markup}</p>{indicator}'
        f'<button type="button" data-motion-pin aria-pressed="false" aria-label="{pin}: {label}" hidden>{pin}</button></li>'
    )


def _refresh(settings):
    fields = ("label", "waiting", "complete", "error")
    check_fields(settings, fields, field="Dashboard controls.refresh")
    labels = {field: text(settings[field], f"Dashboard controls.refresh.{field}") for field in fields}
    return (
        f'<button type="button" data-motion-refresh data-waiting="{labels["waiting"]}" '
        f'data-complete="{labels["complete"]}" data-error="{labels["error"]}" hidden>'
        f'<span class="motion-refresh-icon" aria-hidden="true">↻</span>{labels["label"]}</button>'
        '<span data-motion-refresh-status role="status"></span>'
    )


def render(data, section_id, rtl):
    check_fields(data, ("metrics",), ("activity", "refresh"), field="Dashboard controls")
    metrics = data["metrics"]
    if not isinstance(metrics, list) or not 1 <= len(metrics) <= 40:
        raise ValueError("Dashboard controls.metrics must contain 1–40 items.")
    metrics_title, pinned_title, pin, feed_title = [escape(value) for value in ui_copy(rtl, _COPY)]
    entries = dict(_metric(entry, index, pin) for index, entry in enumerate(metrics, 1))
    if len(entries) != len(metrics):
        raise ValueError("Dashboard controls.metrics must have unique keys.")
    activity = data.get("activity", [])
    if not isinstance(activity, list) or len(activity) > 100:
        raise ValueError("Dashboard controls.activity must contain up to 100 items.")
    feed = []
    for index, name in enumerate(activity, 1):
        item = text(name, f"Dashboard controls.activity[{index}]")
        feed.append(f'<li data-motion-activity-key="initial-{index}"><bdi>{item}</bdi></li>')
    refresh = _refresh(data["refresh"]) if "refresh" in data else ""
    language = ui_language(rtl)
    return (
        f'<div data-motion-dashboard lang="{language}">{refresh}'
        f'<section data-motion-pinned aria-labelledby="{section_id}-pinned"><h3 id="{section_id}-pinned">{pinned_title}</h3>'
        '<ul class="motion-metrics" data-motion-pins></ul></section>'
        f'<section aria-labelledby="{section_id}-metrics"><h3 id="{section_id}-metrics">{metrics_title}</h3>'
        f'<ul class="motion-metrics" data-motion-metrics>{"".join(entries.values())}</ul></section>'
        f'<section aria-labelledby="{section_id}-activity"><h3 id="{section_id}-activity">{feed_title}</h3>'
        f'<ul class="motion-activity" data-motion-activity aria-live="polite">{"".join(feed)}</ul></section></div>'
    )
