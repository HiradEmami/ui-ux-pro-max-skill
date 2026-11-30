"""Display a responsive gallery of authored images with optional captions."""

import template_preset_slideshow as slideshow
from template_preset_support import check_fields, photo, text


CSS = """
.template-preset-gallery {
  container: preset-gallery / inline-size;
}
.template-preset-gallery .preset-gallery-grid {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  align-items: start;
  gap: var(--presentation-gap, 1rem);
  margin: 0;
  padding: 0;
  list-style: none;
}
.template-preset-gallery .preset-gallery-item {
  min-inline-size: 0;
}
.template-preset-gallery .preset-gallery-item:only-child {
  grid-column: 1 / -1;
  inline-size: min(100%, 40rem);
}
.template-preset-gallery .preset-gallery-item figure {
  margin: 0;
  border: 1px solid var(--color-border);
  border-radius: .65rem;
  overflow: hidden;
}
.template-preset-gallery figure > .catalog-raster {
  display: block;
  inline-size: 100%;
  block-size: auto;
  aspect-ratio: auto;
}
.template-preset-gallery figcaption {
  padding: clamp(.6rem, 3vw, .85rem) clamp(.65rem, 3vw, 1rem);
  border-block-start: 1px solid var(--color-border);
  line-height: 1.55;
  overflow-wrap: anywhere;
  white-space: pre-wrap;
}
@container preset-gallery (min-width: 28rem) {
  .template-preset-gallery .preset-gallery-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}
@container preset-gallery (min-width: 46rem) {
  .template-preset-gallery .preset-gallery-grid:is([data-columns="3"], [data-columns="4"]) {
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }
}
@container preset-gallery (min-width: 62rem) {
  .template-preset-gallery .preset-gallery-grid[data-columns="4"] {
    grid-template-columns: repeat(4, minmax(0, 1fr));
  }
}
"""


def render(data, section_id, rtl):
    """Render a list of figures in the same reading order as the source items."""
    check_fields(data, ("items",), ("columns", "viewer"), "Gallery")
    viewer = data.get("viewer", False)
    if type(viewer) is not bool:
        raise ValueError("Gallery.viewer must be a boolean.")
    items = data["items"]
    if not isinstance(items, list) or not items:
        raise ValueError("Gallery.items must be a nonempty array.")
    columns = data.get("columns", 3)
    if type(columns) is not int or columns not in (2, 3, 4):
        raise ValueError("Gallery.columns must be 2, 3, or 4.")
    if viewer:
        return slideshow.render({"items": items}, section_id, rtl, gallery=True)

    figures = []
    for index, item in enumerate(items):
        field = f"Gallery.items[{index}]"
        check_fields(item, ("image",), ("caption",), field)
        image = photo(item["image"], f"{field}.image")
        caption = ""
        if "caption" in item:
            caption = f'<figcaption>{text(item["caption"], f"{field}.caption")}</figcaption>'
        figures.append(f'<li class="preset-gallery-item"><figure>{image}{caption}</figure></li>')
    return f'<ul class="preset-gallery-grid" role="list" data-columns="{columns}">{"".join(figures)}</ul>'
