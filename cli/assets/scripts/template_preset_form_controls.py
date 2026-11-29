"""Render optional native scheduling and data-entry controls from supplied options."""

from template_preset_support import check_fields, date_bounds, text


CSS = """
.template-preset-form-controls .motion-fields { display: grid; gap: 1.25rem; }
.template-preset-form-controls :is(.motion-field, .motion-dependent) { display: grid; gap: .4rem; }
.template-preset-form-controls :is(.motion-choice-options, .motion-choice-chips, .motion-range-values) {
  display: flex; gap: .5rem .8rem; flex-wrap: wrap; align-items: start;
}
.template-preset-form-controls .motion-choice-options { padding: 0; border: 0; margin: 0; min-inline-size: 0; }
.template-preset-form-controls .motion-choice-options legend { margin-block-end: .4rem; font-weight: 700; }
.template-preset-form-controls :is(.motion-choice-options label, .motion-conditional > label) {
  display: inline-flex; gap: .45rem; align-items: center; min-block-size: 44px; padding: .3rem .55rem;
}
.template-preset-form-controls .motion-choice-options label { border: 1px solid var(--ui-border); border-radius: var(--ui-control-radius); }
.template-preset-form-controls :is(input[type="text"], input[type="date"], input[type="file"]) {
  inline-size: min(100%, 24rem); min-inline-size: 0; min-block-size: 44px; padding: .4rem .6rem;
  border: 1px solid var(--ui-border); border-radius: var(--ui-control-radius);
  background: var(--ui-canvas); color: var(--ui-text); font: inherit;
}
.template-preset-form-controls input[type="file"]::file-selector-button { font: inherit; margin-inline-end: .5rem; }
.template-preset-form-controls :is(.motion-choice-options label:has(:checked), .motion-choice-chip) { background: var(--ui-muted); }
.template-preset-form-controls .motion-choice-chips { list-style: none; padding: 0; margin: 0; }
.template-preset-form-controls .motion-choice-chips:empty,
.template-preset-form-controls .motion-conditional:not(:has(> label > input:checked)) .motion-dependent,
.template-preset-form-controls progress[hidden] { display: none; }
.template-preset-form-controls .motion-choice-chip { padding: .25rem .55rem; border-radius: 1rem; }
.template-preset-form-controls .motion-range-fill {
  display: block; min-block-size: .25rem; background: var(--ui-border); border-radius: .2rem;
}
.template-preset-form-controls .motion-range-fill::before {
  display: block; content: ""; inline-size: var(--range-size, 0%); margin-inline-start: var(--range-start, 0%);
  min-block-size: .25rem; background: var(--ui-action, currentColor); border-radius: inherit;
}
.template-preset-form-controls progress { inline-size: min(100%, 24rem); accent-color: var(--ui-action); }
@media (prefers-reduced-motion: no-preference) {
  .template-preset-form-controls .motion-range-fill::before {
    transition: inline-size var(--motion-base, 180ms) var(--motion-ease, ease-out),
                margin-inline-start var(--motion-base, 180ms) var(--motion-ease, ease-out);
  }
}
"""


ENHANCEMENT = r"""
(() => {
  for (const field of document.querySelectorAll('[data-motion-choices]')) {
    const chips = field.querySelector('.motion-choice-chips');
    const choices = Array.from(field.querySelectorAll('input'));
    const entries = new Map();
    function updateChoices() {
      for (const choice of choices) {
        if (choice.checked && !entries.has(choice)) {
          const item = document.createElement('li');
          item.className = 'motion-choice-chip';
          item.textContent = choice.value;
          entries.set(choice, item);
          chips.append(item);
        } else if (!choice.checked && entries.has(choice)) {
          entries.get(choice).remove();
          entries.delete(choice);
        }
      }
    }
    field.addEventListener('change', updateChoices);
    updateChoices();
  }

  for (const field of document.querySelectorAll('[data-motion-date-range]')) {
    const [start, end] = field.querySelectorAll('input');
    const fill = field.querySelector('.motion-range-fill');
    const output = field.querySelector('output');
    const format = new Intl.DateTimeFormat(document.documentElement.lang, {dateStyle: 'medium', calendar: 'gregory', timeZone: 'UTC'});
    const lower = Date.parse(start.min);
    const upper = Date.parse(end.max);
    function constrainRange() {
      if (start.value) end.min = start.value;
      else end.min = start.min;
      if (end.value) start.max = end.value;
      else start.max = end.max;
      const first = start.valueAsNumber;
      const last = end.valueAsNumber;
      const valid = Number.isFinite(first) && Number.isFinite(last) && start.validity.valid && end.validity.valid;
      const bound = upper - lower;
      const size = valid ? (bound ? Math.max((last - first) / bound * 100, .75) : 100) : 0;
      const startAt = valid && bound ? Math.min((first - lower) / bound * 100, 100 - size) : 0;
      fill.style.setProperty('--range-start', `${startAt}%`);
      fill.style.setProperty('--range-size', `${size}%`);
      output.textContent = valid ? format.formatRange(new Date(first), new Date(last)) : '';
    }
    field.addEventListener('change', constrainRange);
    constrainRange();
  }

  for (const field of document.querySelectorAll('[data-motion-transfer]')) {
    const input = field.querySelector('input');
    const progress = field.querySelector('progress');
    input.addEventListener('change', () => {
      progress.hidden = true;
      progress.removeAttribute('value');
    });
    input.addEventListener('uipro:transfer', ({detail}) => {
      const {state, loaded, total} = detail || {};
      if (!['waiting', 'progress', 'complete', 'error', 'cancelled'].includes(state)) return;
      progress.hidden = ['complete', 'error', 'cancelled'].includes(state);
      if (state === 'progress' && Number.isFinite(total) && total > 0 && Number.isFinite(loaded)) {
        progress.value = Math.max(0, Math.min(1, loaded / total));
      } else progress.removeAttribute('value');
    });
  }
})();
"""


def _choices(field, location):
    options = field["options"]
    if not isinstance(options, list) or not 1 <= len(options) <= 100:
        raise ValueError(f"{location}.options must contain 1–100 choices.")
    values = [text(value, f"{location}.options") for value in options]
    if len(set(values)) != len(values):
        raise ValueError(f"{location}.options must be distinct.")
    return values


def _autocomplete(field, identifier, location):
    check_fields(field, ("type", "label", "options"), field=location)
    label = text(field["label"], f"{location}.label")
    choices = "".join(f'<option value="{option}"></option>' for option in _choices(field, location))
    return (f'<div class="motion-field"><label for="{identifier}">{label}</label>'
            f'<input type="text" id="{identifier}" list="{identifier}-options" autocomplete="off">'
            f'<datalist id="{identifier}-options">{choices}</datalist></div>')


def _multiselect(field, identifier, location):
    check_fields(field, ("type", "label", "options"), field=location)
    label = text(field["label"], f"{location}.label")
    choices = "".join(f'<label><input type="checkbox" name="{identifier}" value="{option}">'
                      f'<bdi>{option}</bdi></label>' for option in _choices(field, location))
    return (f'<div class="motion-field" data-motion-choices><fieldset class="motion-choice-options">'
            f'<legend>{label}</legend>{choices}</fieldset><ul class="motion-choice-chips" aria-live="polite"></ul></div>')


def _conditional(field, identifier, location):
    check_fields(field, ("type", "label", "followup"), field=location)
    label = text(field["label"], f"{location}.label")
    followup = text(field["followup"], f"{location}.followup")
    return (f'<div class="motion-field motion-conditional"><label>'
            f'<input type="checkbox" aria-controls="{identifier}-dependent">{label}</label>'
            f'<div class="motion-dependent" id="{identifier}-dependent"><label for="{identifier}">{followup}</label>'
            f'<input type="text" id="{identifier}"></div></div>')


def _range(field, identifier, location):
    check_fields(field, ("type", "start_label", "end_label", "min", "max"), field=location)
    dates = date_bounds(field, location)
    bounds = f' min="{dates["min"]}" max="{dates["max"]}"'
    inputs = []
    for key in ("start", "end"):
        label = text(field[key + "_label"], f"{location}.{key}_label")
        inputs.append(f'<div class="motion-field"><label for="{identifier}-{key}">{label}</label>'
                      f'<input type="date" id="{identifier}-{key}"{bounds}></div>')
    return ('<div class="motion-field" data-motion-date-range><div class="motion-range-values">'
            + "".join(inputs) + '</div><span class="motion-range-fill" aria-hidden="true"></span>'
            '<output role="status"></output></div>')


def _attachment(field, identifier, location):
    check_fields(field, ("type", "label", "progress_label"), ("accept",), field=location)
    label = text(field["label"], f"{location}.label")
    progress = text(field["progress_label"], f"{location}.progress_label")
    accept = f' accept="{text(field["accept"], f"{location}.accept")}"' if "accept" in field else ""
    return (f'<div class="motion-field" data-motion-transfer><label for="{identifier}">{label}</label>'
            f'<input type="file" id="{identifier}"{accept}>'
            f'<progress aria-label="{progress}" hidden></progress></div>')


_FIELDS = {
    "autocomplete": _autocomplete, "multiselect": _multiselect, "conditional": _conditional,
    "date-range": _range, "file": _attachment,
}


def render(data, section_id, rtl):
    """Use native controls with optional enhancement for selection and transfer state."""
    check_fields(data, ("fields",), field="Form controls")
    fields = data["fields"]
    if not isinstance(fields, list) or not 1 <= len(fields) <= 20:
        raise ValueError("Form controls.fields must contain 1–20 items.")
    output = []
    for index, field in enumerate(fields, 1):
        location = f"Form controls.fields[{index}]"
        kind = field.get("type") if isinstance(field, dict) else None
        if not isinstance(kind, str) or kind not in _FIELDS:
            raise ValueError(f"{location}.type must be one of: {', '.join(_FIELDS)}.")
        output.append(_FIELDS[kind](field, f"{section_id}-field-{index}", location))
    return '<div class="motion-fields">' + "".join(output) + '</div>'
