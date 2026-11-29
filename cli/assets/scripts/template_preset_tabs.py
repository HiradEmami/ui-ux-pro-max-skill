"""A tabbed section with a readable source-order fallback."""

from template_preset_support import check_fields, photo, text


CSS = """
.template-preset-tabs .preset-tabs-controls {
  display: flex;
  flex-wrap: wrap;
  gap: var(--ui-space-2);
  margin-block-end: var(--ui-space-4);
}
.template-preset-tabs .preset-tabs-controls[hidden],
.template-preset-tabs .preset-tabs-panel[hidden],
.template-preset-tabs [data-tabs-redundant-heading][hidden] {
  display: none;
}
.template-preset-tabs .preset-tabs-controls button {
  min-inline-size: 44px;
  min-block-size: 44px;
  max-inline-size: 100%;
  padding: .5rem .85rem;
  border: 1px solid var(--color-border);
  border-block-end-width: 3px;
  border-radius: var(--ui-control-radius);
  background: var(--color-card);
  color: var(--color-card-foreground);
  font: inherit;
  text-align: start;
  overflow-wrap: anywhere;
  cursor: pointer;
}
.template-preset-tabs .preset-tabs-controls button:hover,
.template-preset-tabs .preset-tabs-controls [aria-selected="true"] {
  background: var(--color-muted);
  color: var(--color-muted-foreground);
}
.template-preset-tabs .preset-tabs-controls [aria-selected="true"] {
  border-color: var(--ui-focus);
  border-block-end-color: var(--ui-action);
  font-weight: 700;
}
@media (max-width: 30rem) {
  .template-preset-tabs .preset-tabs-controls button { flex: 1 1 min(100%, 8rem); }
}
.template-preset-tabs .preset-tabs-panels {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: var(--presentation-gap, 1rem);
}
.template-preset-tabs .preset-tabs-panel {
  min-inline-size: 0;
  overflow-wrap: anywhere;
}
.template-preset-tabs .preset-tabs-controls[hidden] + .preset-tabs-panels .preset-tabs-panel + .preset-tabs-panel {
  padding-block-start: 1rem;
  border-block-start: 1px solid var(--color-border);
}
.template-preset-tabs .preset-tabs-panel h3 {
  margin-block: 0 .5rem;
}
.template-preset-tabs .preset-tabs-panel p {
  margin: 0;
  white-space: pre-wrap;
}
.template-preset-tabs .preset-tabs-panel figure {
  max-inline-size: 36rem;
  margin-block-start: .875rem;
}
.template-preset-tabs .preset-tabs-panel .catalog-raster {
  display: block;
  max-inline-size: 100%;
  block-size: auto;
  border-radius: .55rem;
}
"""

SCRIPT = r"""
(() => {
  for (const widget of document.querySelectorAll("[data-preset-tabs]")) {
    const controls = widget.querySelector(".preset-tabs-controls");
    if (!controls) continue;

    const tabs = Array.from(controls.querySelectorAll("button"));
    const panels = Array.from(widget.querySelectorAll(".preset-tabs-panel"));
    if (tabs.length < 2 || panels.length !== tabs.length) continue;

    let active = -1;
    const indicator = document.createElement("span");
    indicator.className = "preset-tabs-indicator";
    indicator.setAttribute("aria-hidden", "true");
    controls.append(indicator);

    function positionIndicator() {
      const tab = tabs[active];
      if (!tab || controls.hidden) return;
      indicator.style.setProperty("--tab-x", tab.offsetLeft + "px");
      indicator.style.setProperty("--tab-y", (tab.offsetTop + tab.offsetHeight - 3) + "px");
      indicator.style.setProperty("--tab-width", tab.offsetWidth + "px");
    }
    function activate(index) {
      if (active === index) return;
      active = index;
      tabs.forEach((tab, position) => {
        const selected = position === index;
        tab.setAttribute("aria-selected", String(selected));
        tab.tabIndex = selected ? 0 : -1;
        panels[position].hidden = !selected;
      });
      positionIndicator();
    }

    controls.setAttribute("role", "tablist");
    tabs.forEach((tab, index) => {
      const panel = panels[index];
      tab.setAttribute("role", "tab");
      tab.setAttribute("aria-controls", panel.id);
      panel.setAttribute("role", "tabpanel");
      panel.setAttribute("aria-labelledby", tab.id);
      panel.tabIndex = 0;

      const redundantHeading = panel.querySelector("[data-tabs-redundant-heading]");
      if (redundantHeading) redundantHeading.hidden = true;

      tab.addEventListener("click", () => activate(index));
      tab.addEventListener("focus", () => activate(index));
      tab.addEventListener("keydown", event => {
        if (event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
        const direction = getComputedStyle(controls).direction === "rtl" ? -1 : 1;
        let next;
        if (event.key === "Home") next = 0;
        else if (event.key === "End") next = tabs.length - 1;
        else if (event.key === "ArrowRight") next = index + direction;
        else if (event.key === "ArrowLeft") next = index - direction;
        else return;

        event.preventDefault();
        next = (next + tabs.length) % tabs.length;
        tabs[next].focus();
      });
    });
    activate(0);
    controls.hidden = false;
    positionIndicator();
    if ("ResizeObserver" in window) {
      const observer = new ResizeObserver(positionIndicator);
      observer.observe(controls);
      for (const tab of tabs) observer.observe(tab);
    }
  }
})();
"""


def render(data, section_id, rtl):
    """Render meaningful panels before enhancing them with optional tabs."""
    check_fields(data, ("items",), field="Tabs")
    items = data["items"]
    if not isinstance(items, list) or not items:
        raise ValueError("Tabs.items must be a nonempty array.")

    prefix = f"preset-tabs-{section_id}"
    tabs = []
    panels = []
    for index, item in enumerate(items, 1):
        field = f"Tabs.items[{index - 1}]"
        check_fields(item, ("label", "body"), ("heading", "image"), field)
        label = text(item["label"], f"{field}.label")
        body = text(item["body"], f"{field}.body")
        heading = text(item["heading"], f"{field}.heading") if "heading" in item else label
        redundant = " data-tabs-redundant-heading" if heading == label else ""
        image = f'<figure>{photo(item["image"], f"{field}.image")}</figure>' if "image" in item else ""
        tabs.append(f'<button type="button" id="{prefix}-tab-{index}">{label}</button>')
        panels.append(
            f'<div class="preset-tabs-panel" id="{prefix}-panel-{index}">'
            f'<h3{redundant}>{heading}</h3><p>{body}</p>{image}</div>'
        )

    controls = ""
    if len(tabs) > 1:
        controls = (
            f'<div class="preset-tabs-controls" aria-labelledby="{section_id}-heading" hidden>'
            f'{"".join(tabs)}</div>'
        )
    return (
        f'<div data-preset-tabs>{controls}'
        f'<div class="preset-tabs-panels">{"".join(panels)}</div></div>'
    )
