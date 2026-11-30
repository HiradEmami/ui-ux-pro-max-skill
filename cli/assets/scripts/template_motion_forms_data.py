"""Motion cues for real form, scheduling, and data states."""

from template_motion_chart import CSS as CHART_MOTION_CSS, SCRIPT as CHART_MOTION_SCRIPT
from template_preset_form_controls import ENHANCEMENT as FORM_MOTION_SCRIPT


MOTION_CSS = CHART_MOTION_CSS + """
.catalog-password-control {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  gap: var(--ui-space-2, .5rem);
}
.catalog-password-control:not(:has(button:not([hidden]))) { grid-template-columns: minmax(0, 1fr); }
.catalog-password-control input { min-inline-size: 0; }
.catalog-password-control button {
  display: inline-grid;
  place-items: center;
  min-inline-size: 44px;
  min-block-size: 44px;
  padding: .5rem;
  color: inherit;
  background: var(--ui-surface, Canvas);
  border: 1px solid var(--ui-border, currentColor);
  border-radius: var(--ui-control-radius, .5rem);
  cursor: pointer;
}
.catalog-password-control button[hidden] { display: none; }
.catalog-password-control button[aria-pressed="true"] .password-slash { opacity: 0; }
.appointment-summary {
  display: block;
  padding: .65rem .8rem;
  margin-block-end: 1rem;
  border-inline-start: .2rem solid var(--ui-action, currentColor);
  background: var(--ui-muted);
}
.appointment-summary:not(:has(bdi:not(:empty))) { display: none; }
.collection-sort-arrow {
  display: inline-block;
  margin-inline-start: .35em;
  opacity: 0;
  transform: rotate(0deg);
}
[aria-sort] .collection-sort-arrow { opacity: 1; }
[aria-sort="descending"] .collection-sort-arrow { transform: rotate(180deg); }
:is(.catalog-field, .template-preset, .overlay-interaction) :is(input, textarea, select):focus-visible:not([aria-invalid="true"]) {
  border-color: var(--ui-focus, currentColor);
}
@keyframes motion-data-emphasis {
  from { background-color: color-mix(in srgb, var(--ui-focus, currentColor) 20%, transparent); }
  to { background-color: transparent; }
}
@keyframes motion-field-reveal {
  from { opacity: .55; translate: 0 -.2rem; }
  to { opacity: 1; translate: 0 0; }
}
@keyframes motion-data-refresh { to { rotate: 1turn; } }
@media (prefers-reduced-motion: no-preference) {
  :is(.catalog-field, .template-preset, .overlay-interaction) :is(input, textarea, select) {
    transition: border-color var(--motion-fast, 120ms) var(--motion-ease, ease-out),
                box-shadow var(--motion-fast, 120ms) var(--motion-ease, ease-out);
  }
  .catalog-password-control .password-slash,
  .collection-sort-arrow {
    transition: opacity var(--motion-fast, 120ms) var(--motion-ease, ease-out),
                transform var(--motion-fast, 120ms) var(--motion-ease, ease-out);
  }
  :is(.catalog-error:not(:empty), .date-picker-status.is-invalid, .appointment-summary:has(bdi:not(:empty)),
      .motion-dependent, .motion-choice-chip) { animation: motion-field-reveal var(--motion-base, 180ms) var(--motion-ease, ease-out); }
  [data-motion-touched] { animation: motion-data-emphasis var(--motion-slow, 240ms) var(--motion-ease, ease-out); }
  button[aria-busy="true"] .motion-refresh-icon { animation: motion-data-refresh .9s linear infinite; }
}
"""


_APPOINTMENT = r"""
(() => {
  for (const summary of document.querySelectorAll('[data-appointment-summary]')) {
    const picker = summary.closest('fieldset');
    const value = summary.querySelector('bdi');
    const language = summary.lang || document.documentElement.lang;
    const format = new Intl.DateTimeFormat(language, {dateStyle: 'medium', calendar: 'gregory', timeZone: 'UTC'});
    function update() {
      const choice = picker.querySelector('input[type="radio"]:checked');
      if (!choice) { value.textContent = ''; return; }
      const day = choice.closest('.appointment-day')?.querySelector('time')?.dateTime;
      value.textContent = day ? `${format.format(new Date(day + 'T00:00:00Z'))} · ${choice.value}` : choice.value;
    }
    picker.addEventListener('change', update);
    update();
  }
})();
"""


_CALENDAR = r"""
(() => {
  function startOfMonth(value) {
    const date = new Date(value);
    date.setUTCDate(1);
    return date;
  }
  function shiftMonth(value, step) {
    const date = startOfMonth(value);
    date.setUTCMonth(date.getUTCMonth() + step);
    return date;
  }

  for (const panel of document.querySelectorAll('[data-motion-calendar]')) {
    const picker = panel.closest('[data-date-picker]');
    const input = picker.querySelector('input');
    const previous = panel.querySelector('[data-calendar-prev]');
    const next = panel.querySelector('[data-calendar-next]');
    const grid = panel.querySelector('.motion-calendar-grid');
    const heading = panel.querySelector('output');
    const rtl = getComputedStyle(panel).direction === 'rtl';
    const language = picker.lang;
    const start = Date.parse(input.min || '0001-01-01');
    const end = Date.parse(input.max || '9999-12-31');
    const bounded = date => Math.max(start, Math.min(end, date));
    const calendarOptions = {calendar: 'gregory', timeZone: 'UTC'};
    const monthFormat = new Intl.DateTimeFormat(language, {...calendarOptions, month: 'long', year: 'numeric'});
    const dayFormat = new Intl.DateTimeFormat(language, {...calendarOptions, dateStyle: 'full'});
    const weekday = new Intl.DateTimeFormat(language, {...calendarOptions, weekday: 'short'});
    const number = new Intl.NumberFormat(language, {useGrouping: false});
    const locale = new Intl.Locale(language);
    const firstDay = (locale.getWeekInfo?.().firstDay || 1) % 7;
    const today = new Date();
    today.setUTCHours(0, 0, 0, 0);
    let active = bounded(input.valueAsDate || today);
    let month = startOfMonth(active);

    function view(direction = '', focus = false) {
      heading.textContent = monthFormat.format(month);
      previous.disabled = month.getTime() <= startOfMonth(start).getTime();
      next.disabled = month.getTime() >= startOfMonth(end).getTime();
      const row = document.createElement('div');
      row.className = 'motion-calendar-days';
      if (direction) row.dataset.direction = direction;
      for (let offset = 0; offset < 7; offset++) {
        const label = document.createElement('span');
        label.dataset.dayLabel = '';
        label.textContent = weekday.format(Date.UTC(2024, 0, 7 + (firstDay + offset) % 7));
        row.append(label);
      }
      const leading = (month.getUTCDay() - firstDay + 7) % 7;
      let selected;
      for (let index = 0; index < 42; index++) {
        const date = new Date(month);
        date.setUTCDate(index - leading + 1);
        if (date.getUTCMonth() !== month.getUTCMonth()) {
          row.append(document.createElement('span'));
          continue;
        }
        const button = document.createElement('button');
        button.type = 'button';
        button.textContent = number.format(date.getUTCDate());
        button.dataset.day = String(date.getTime());
        button.disabled = date < start || date > end;
        button.tabIndex = date.getTime() === active ? 0 : -1;
        button.setAttribute('aria-label', dayFormat.format(date));
        button.setAttribute('aria-pressed', String(date.getTime() === input.valueAsNumber));
        if (button.tabIndex === 0) selected = button;
        row.append(button);
      }
      grid.replaceChildren(row);
      if (focus) selected?.focus();
    }

    function go(date, focus) {
      active = bounded(date);
      const nextMonth = startOfMonth(active);
      const direction = nextMonth > month ? 'next' : nextMonth < month ? 'previous' : '';
      month = nextMonth;
      view(direction, focus);
    }

    previous.addEventListener('click', () => {
      go(shiftMonth(month, -1), false);
      if (previous.disabled) next.focus();
    });
    next.addEventListener('click', () => {
      go(shiftMonth(month, 1), false);
      if (next.disabled) previous.focus();
    });
    grid.addEventListener('click', event => {
      const button = event.target.closest('button[data-day]');
      if (!button) return;
      input.valueAsDate = new Date(Number(button.dataset.day));
      input.dispatchEvent(new Event('change', {bubbles: true}));
    });
    grid.addEventListener('keydown', event => {
      if (!event.target.matches('button[data-day]')) return;
      const steps = {ArrowLeft: rtl ? 1 : -1, ArrowRight: rtl ? -1 : 1, ArrowUp: -7, ArrowDown: 7};
      if (event.key in steps) go(active + steps[event.key] * 86400000, true);
      else if (event.key === 'PageUp') go(shiftMonth(month, -1), true);
      else if (event.key === 'PageDown') go(shiftMonth(month, 1), true);
      else return;
      event.preventDefault();
    });
    input.addEventListener('change', () => {
      if (input.valueAsDate && input.validity.valid) go(input.valueAsDate, grid.contains(document.activeElement));
    });
    view();
    panel.hidden = false;
  }
})();
"""


_ROWS = r"""
(() => {
  for (const control of document.querySelectorAll('[data-motion-show-row]')) {
    const details = document.getElementById(control.getAttribute('aria-controls'));
    details.hidden = true;
    control.hidden = false;
    control.addEventListener('click', () => {
      const open = control.getAttribute('aria-expanded') === 'false';
      control.setAttribute('aria-expanded', String(open));
      details.hidden = !open;
    });
  }
})();
"""


def motion_scripts(body):
    """Add state behavior only when matching controls are in the rendered page."""
    scripts = {}
    for marker, key, source in (
        (" data-appointment-summary ", "motion-appointment", _APPOINTMENT),
        (" data-motion-calendar ", "motion-calendar", _CALENDAR),
        (" data-motion-show-row ", "motion-row-details", _ROWS),
        (" data-motion-chart>", "motion-chart", CHART_MOTION_SCRIPT),
    ):
        if marker in body:
            scripts[key] = source.strip()
    if any(f" {marker}>" in body for marker in ("data-motion-choices", "data-motion-date-range", "data-motion-transfer")):
        scripts["motion-form-controls"] = FORM_MOTION_SCRIPT.strip()
    return scripts
