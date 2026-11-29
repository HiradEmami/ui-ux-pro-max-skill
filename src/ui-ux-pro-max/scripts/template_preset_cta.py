"""Render a call to action with explicit and validated link destinations."""

from template_preset_navigation_support import navigation_href
from template_preset_support import check_fields, text


CSS = """
.template-preset-cta .cta-content {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: clamp(.75rem, 3vw, 1.35rem);
  min-inline-size: 0;
}
.template-preset-cta .cta-description {
  flex: 1 1 20rem;
  min-inline-size: 0;
  max-inline-size: 62ch;
  margin-block: 0;
  white-space: pre-wrap;
}
.template-preset-cta .cta-actions {
  display: flex;
  flex-wrap: wrap;
  gap: var(--ui-space-2);
  min-inline-size: 0;
  max-inline-size: 100%;
}
.template-preset-cta .cta-action {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-block-size: 44px;
  min-inline-size: 44px;
  max-inline-size: 100%;
  box-sizing: border-box;
  padding: .55rem .85rem;
  border: 1px solid var(--color-outline-text);
  border-radius: var(--ui-control-radius);
  color: var(--color-outline-text);
  font-weight: 700;
  text-align: center;
  text-decoration: underline;
  text-underline-offset: .16em;
  overflow-wrap: anywhere;
}
.template-preset-cta .cta-primary {
  border-color: var(--ui-action);
  background: var(--ui-action);
  color: var(--ui-action-text);
  text-decoration: none;
}
.template-preset-cta .cta-primary:hover { text-decoration: underline; }
.template-preset-cta .cta-action:focus-visible {
  outline: 3px solid var(--ui-focus, currentColor);
  outline-offset: 2px;
}
"""


def _action(data, field, kind):
    check_fields(data, ("label", "url"), field=field)
    label = text(data["label"], f"{field}.label")
    href = navigation_href(data["url"], f"{field}.url")
    return f'<a class="cta-action cta-{kind}" {href}><bdi>{label}</bdi></a>'


def render(data, section_id, rtl):
    """Keep the primary choice first in the source, including in RTL layouts."""
    check_fields(data, ("description", "primary"), ("secondary",), "Call to action")
    description = text(data["description"], "Call to action.description")
    primary = _action(data["primary"], "Call to action.primary", "primary")
    secondary = _action(data["secondary"], "Call to action.secondary", "secondary") if "secondary" in data else ""
    return (
        f'<div class="cta-content"><p class="cta-description">{description}</p>'
        f'<div class="cta-actions">{primary}{secondary}</div></div>'
    )
