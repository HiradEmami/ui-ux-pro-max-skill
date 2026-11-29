"""Render a sequence from ordered, authored instructions."""

from template_preset_support import check_fields, text


CSS = """
.template-preset-steps .steps-items {
  max-inline-size: 68ch;
  margin-block: 0;
  padding-inline-start: 1.65rem;
  list-style-type: decimal;
}
.template-preset-steps[lang="fa"] .steps-items {
  list-style-type: persian;
}
.template-preset-steps .steps-item {
  min-inline-size: 0;
  padding-block: .75rem;
  padding-inline-start: .35rem;
  overflow-wrap: anywhere;
}
.template-preset-steps .steps-item + .steps-item {
  border-block-start: 1px solid var(--color-border);
}
.template-preset-steps .steps-item::marker {
  font-weight: 700;
  font-variant-numeric: tabular-nums;
}
.template-preset-steps .steps-title {
  margin-block: 0 .3rem;
}
.template-preset-steps .steps-description {
  margin-block: 0;
  white-space: pre-wrap;
}
.template-preset-steps .steps-item:has(input:checked)::marker { content: "✓ "; color: var(--ui-action); }
.template-preset-steps .steps-completion {
  display: inline-flex;
  align-items: center;
  gap: .45rem;
  min-block-size: 44px;
  margin-block-start: .2rem;
  cursor: pointer;
}
.template-preset-steps .steps-completion input { accent-color: var(--ui-action); }
"""


def render(data, section_id, rtl):
    """Expose a meaningful sequence with native visible list markers."""
    check_fields(data, ("items",), field="Steps")
    items = data["items"]
    if not isinstance(items, list) or not items:
        raise ValueError("Steps.items must be a nonempty array.")

    steps = []
    for index, item in enumerate(items):
        field = f"Steps.items[{index}]"
        check_fields(item, ("title", "description"), ("completion_label",), field)
        title = text(item["title"], f"{field}.title")
        description = text(item["description"], f"{field}.description")
        label = text(item["completion_label"], f"{field}.completion_label") if "completion_label" in item else ""
        completion = f'<label class="steps-completion"><input type="checkbox"> {label}</label>' if label else ""
        steps.append(
            f'<li class="steps-item"><h3 class="steps-title">{title}</h3>'
            f'<p class="steps-description">{description}</p>{completion}</li>'
        )

    return f'<ol class="steps-items">{"".join(steps)}</ol>'
