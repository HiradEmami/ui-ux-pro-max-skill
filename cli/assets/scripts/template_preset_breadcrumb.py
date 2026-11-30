"""Render the path to the current page as an ordered navigation list."""

from template_preset_navigation_support import navigation_href
from template_preset_support import check_fields, text


CSS = """
main .template-preset.template-preset-breadcrumb {
  grid-column: 1 / -1;
  background: transparent;
  border: 0;
  padding: 0;
}
.template-preset-breadcrumb > h2 {
  position: absolute;
  inline-size: 1px;
  block-size: 1px;
  overflow: hidden;
  clip-path: inset(50%);
}
.template-preset-breadcrumb .breadcrumb-items {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: .15rem .4rem;
  margin: 0;
  padding: 0;
  list-style: none;
}
.template-preset-breadcrumb .breadcrumb-items li {
  display: flex;
  align-items: center;
  gap: .4rem;
  min-inline-size: 0;
  max-inline-size: 100%;
}
.template-preset-breadcrumb .breadcrumb-items a,
.template-preset-breadcrumb .breadcrumb-items [aria-current] {
  display: inline-flex;
  align-items: center;
  min-inline-size: 0;
  min-block-size: 44px;
  padding-inline: .4rem;
  border-radius: .25rem;
}
.template-preset-breadcrumb .breadcrumb-items a {
  min-inline-size: 44px;
  box-sizing: border-box;
  color: inherit;
  text-decoration: underline;
  text-underline-offset: .16em;
}
.template-preset-breadcrumb .breadcrumb-items [aria-current] {
  background: var(--ui-muted);
  color: var(--ui-muted-text);
  font-weight: 700;
}
.template-preset-breadcrumb .breadcrumb-items bdi { min-inline-size: 0; overflow-wrap: anywhere; }
.template-preset-breadcrumb .breadcrumb-separator {
  flex: none;
  inline-size: .38rem;
  block-size: .38rem;
  border-block-start: 1px solid currentColor;
  border-inline-end: 1px solid currentColor;
  transform: rotate(45deg);
}
.template-preset-breadcrumb:dir(rtl) .breadcrumb-separator { transform: rotate(-45deg); }
"""


def render(data, section_id, _rtl):
    """Keep the current location distinguishable from its linked ancestors."""
    check_fields(data, ("items",), field="Breadcrumb")
    items = data["items"]
    if not isinstance(items, list) or len(items) < 2:
        raise ValueError("Breadcrumb.items needs at least one ancestor and the current page.")

    trail = []
    for index, item in enumerate(items[:-1]):
        field = f"Breadcrumb.items[{index}]"
        check_fields(item, ("label", "url"), field=field)
        label = text(item["label"], f"{field}.label")
        href = navigation_href(item["url"], f"{field}.url")
        trail.append(f'<a {href}><bdi>{label}</bdi></a>')

    current = items[-1]
    field = f"Breadcrumb.items[{len(items) - 1}]"
    check_fields(current, ("label",), field=field)
    label = text(current["label"], f"{field}.label")
    trail.append(f'<span aria-current="page"><bdi>{label}</bdi></span>')

    separator = '<span class="breadcrumb-separator" aria-hidden="true"></span>'
    entries = [f"<li>{trail[0]}</li>", *(f"<li>{separator}{item}</li>" for item in trail[1:])]
    heading = text(f"{section_id}-heading", "Breadcrumb heading")
    return (
        f'<nav aria-labelledby="{heading}"><ol class="breadcrumb-items" role="list">'
        f'{"".join(entries)}</ol></nav>'
    )
