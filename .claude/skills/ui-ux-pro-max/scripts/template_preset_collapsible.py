"""Render configurable disclosure panels with native HTML behavior."""

from template_preset_support import check_fields, photo, text


CSS = """
.template-preset-collapsible .preset-collapse-item {
  min-inline-size: 0;
  border: 1px solid var(--ui-border);
  border-radius: var(--ui-control-radius);
  overflow-wrap: anywhere;
}
.template-preset-collapsible .preset-collapse-item + .preset-collapse-item {
  margin-block-start: .625rem;
}
.template-preset-collapsible .preset-collapse-item[open] {
  border-color: var(--ui-action);
}
.template-preset-collapsible .preset-collapse-label {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: .75rem;
  box-sizing: border-box;
  min-block-size: 44px;
  padding: .65rem 1rem;
  border-radius: inherit;
  color: var(--color-card-foreground);
  font-weight: 700;
  cursor: pointer;
  list-style: none;
}
.template-preset-collapsible .preset-collapse-label::-webkit-details-marker {
  display: none;
}
.template-preset-collapsible .preset-collapse-item[open] > .preset-collapse-label {
  border-end-start-radius: 0;
  border-end-end-radius: 0;
  background: var(--ui-muted);
  color: var(--ui-muted-text);
}
.template-preset-collapsible .preset-collapse-label:focus-visible {
  outline: 3px solid var(--ui-focus, currentColor);
  outline-offset: -3px;
}
.template-preset-collapsible .preset-collapse-icon {
  display: grid;
  place-items: center;
  flex: 0 0 1rem;
}
.template-preset-collapsible .preset-collapse-icon::before,
.template-preset-collapsible .preset-collapse-icon::after {
  grid-area: 1 / 1;
  inline-size: .75rem;
  border-block-start: 2px solid currentColor;
  content: "";
}
.template-preset-collapsible .preset-collapse-icon::after {
  transform: rotate(90deg);
}
.template-preset-collapsible .preset-collapse-item[open] .preset-collapse-icon::after {
  display: none;
}
.template-preset-collapsible .preset-collapse-body {
  min-inline-size: 0;
  padding: .75rem 1rem 1rem;
  border-block-start: 1px solid var(--color-border);
}
.template-preset-collapsible .preset-collapse-body p {
  margin: 0;
  white-space: pre-wrap;
}
.template-preset-collapsible .preset-collapse-body img {
  display: block;
  max-inline-size: 100%;
  block-size: auto;
  margin-block-start: .75rem;
  border-radius: .5rem;
}
"""


def render(data, section_id, rtl):
    """Render independently toggleable panels with optional exclusive opening."""
    check_fields(data, ("items",), ("exclusive",), "Collapsible")
    items = data["items"]
    if not isinstance(items, list) or not items:
        raise ValueError("Collapsible.items must be a nonempty array.")
    exclusive = data.get("exclusive", False)
    if type(exclusive) is not bool:
        raise ValueError("Collapsible.exclusive must be a boolean.")

    group = f' name="preset-collapse-{text(section_id, "Collapsible section ID")}"' if exclusive else ""
    panels = []
    has_open_panel = False
    for index, item in enumerate(items):
        field = f"Collapsible.items[{index}]"
        check_fields(item, ("label", "body"), ("open", "image"), field)
        label = text(item["label"], f"{field}.label")
        body = text(item["body"], f"{field}.body")
        opened = item.get("open", False)
        if type(opened) is not bool:
            raise ValueError(f"{field}.open must be a boolean.")
        if exclusive and opened and has_open_panel:
            raise ValueError("An exclusive collapsible section can have only one initially open item.")
        has_open_panel = has_open_panel or opened

        open_attribute = " open" if opened else ""
        image = photo(item["image"], f"{field}.image") if "image" in item else ""
        panels.append(
            f'<details class="preset-collapse-item"{group}{open_attribute}>'
            f'<summary class="preset-collapse-label"><span>{label}</span>'
            '<span class="preset-collapse-icon" aria-hidden="true"></span></summary>'
            f'<div class="preset-collapse-body"><p>{body}</p>{image}</div></details>'
        )
    return "".join(panels)
