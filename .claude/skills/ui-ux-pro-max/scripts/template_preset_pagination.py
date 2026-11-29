"""Render a group of linked pages and its current position."""

from template_preset_locale import preset_copy, preset_ui_attributes
from template_preset_navigation_support import navigation_href
from template_preset_support import check_fields, text


CSS = """
main .template-preset.template-preset-pagination {
  grid-column: 1 / -1;
  background: transparent;
  border: 0;
  padding: 0;
}
.template-preset-pagination > h2 {
  position: absolute;
  inline-size: 1px;
  block-size: 1px;
  overflow: hidden;
  clip-path: inset(50%);
}
.template-preset-pagination .pagination-items {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: .35rem;
  margin: 0;
  padding: 0;
  list-style: none;
}
.template-preset-pagination .pagination-items li {
  min-inline-size: 0;
  max-inline-size: 100%;
}
.template-preset-pagination .pagination-items a,
.template-preset-pagination .pagination-items [aria-current] {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  box-sizing: border-box;
  min-inline-size: 44px;
  min-block-size: 44px;
  max-inline-size: 100%;
  padding: .4rem .7rem;
  border: 1px solid var(--color-border);
  border-radius: .4rem;
  text-align: center;
}
.template-preset-pagination .pagination-items a {
  color: inherit;
  text-decoration: underline;
  text-underline-offset: .16em;
}
.template-preset-pagination .pagination-items [aria-current] {
  border-color: var(--color-primary);
  background: var(--color-primary);
  color: var(--color-on-primary);
  font-weight: 700;
}
"""


def render(data, section_id, rtl):
    """Link only to the supplied pages and omit navigation for one page."""
    check_fields(data, ("items",), field="Pagination")
    items = data["items"]
    if not isinstance(items, list) or not items:
        raise ValueError("Pagination.items must be a nonempty array.")

    pages = []
    current = []
    seen_urls = set()
    for index, item in enumerate(items):
        field = f"Pagination.items[{index}]"
        check_fields(item, ("label",), ("url",), field)
        label = text(item["label"], f"{field}.label")
        if "url" in item:
            href = navigation_href(item["url"], f"{field}.url")
            if href in seen_urls:
                raise ValueError(f"{field}.url duplicates another page destination.")
            seen_urls.add(href)
        else:
            href = None
            current.append(index)
        pages.append((label, href))

    if len(current) != 1:
        raise ValueError("Pagination.items must have exactly one current page without a url.")
    if len(pages) == 1:
        return ""

    current_index, = current
    previous_label, next_label = preset_copy(rtl, "pagination", ("Previous", "Next"), ("قبلی", "بعدی"))
    label_attributes = preset_ui_attributes(rtl)
    entries = []
    if current_index:
        previous = pages[current_index - 1][1]
        entries.append(f'<li><a {previous} rel="prev"{label_attributes}>{previous_label}</a></li>')
    for label, href in pages:
        if href is None:
            entries.append(f'<li><span aria-current="page"><bdi>{label}</bdi></span></li>')
        else:
            entries.append(f'<li><a {href}><bdi>{label}</bdi></a></li>')
    if current_index + 1 < len(pages):
        following = pages[current_index + 1][1]
        entries.append(f'<li><a {following} rel="next"{label_attributes}>{next_label}</a></li>')

    heading = text(f"{section_id}-heading", "Pagination heading")
    return (
        f'<nav aria-labelledby="{heading}"><ul class="pagination-items" role="list">'
        f'{"".join(entries)}</ul></nav>'
    )
