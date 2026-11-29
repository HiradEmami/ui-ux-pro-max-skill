"""Render a message and an optional next step when there is no data."""

from template_preset_navigation_support import navigation_href
from template_preset_support import check_fields, text


CSS = """
.template-preset .preset-state {
  display: grid;
  align-items: start;
  justify-items: start;
  gap: var(--ui-space-2, .5rem);
  min-inline-size: 0;
  padding: clamp(.75rem, 2vw, 1.25rem);
  border: 1px dashed var(--ui-border, var(--color-border));
  border-radius: var(--ui-panel-radius, .625rem);
  background: var(--ui-muted, var(--color-muted));
  color: var(--ui-muted-text, var(--color-muted-foreground));
}
.template-preset .preset-state[data-state="error"] {
  border-style: solid;
  border-inline-start: .25rem solid var(--ui-danger, var(--color-destructive));
  background: var(--ui-surface, var(--color-card));
  color: var(--ui-surface-text, var(--color-card-foreground));
}
.template-preset .preset-state-message {
  max-inline-size: 65ch;
  margin: 0;
  white-space: pre-wrap;
  overflow-wrap: anywhere;
}
.template-preset .preset-state-action {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-block-size: 44px;
  min-inline-size: 44px;
  max-inline-size: 100%;
  box-sizing: border-box;
  padding: .5rem .85rem;
  border: 1px solid var(--ui-border, var(--color-border));
  border-radius: var(--ui-control-radius, .5rem);
  background: var(--color-primary);
  color: var(--color-on-primary);
  font-weight: 700;
  text-decoration: underline;
  text-underline-offset: .15em;
  overflow-wrap: anywhere;
}
"""


def render_state(data, field, *, state="empty"):
    """Render authored text and a real link if the author supplies one."""
    check_fields(data, ("message",), ("action",), field=field)
    message = text(data["message"], f"{field}.message")
    action = ""
    if "action" in data:
        choice = data["action"]
        check_fields(choice, ("label", "url"), field=f"{field}.action")
        label = text(choice["label"], f"{field}.action.label")
        href = navigation_href(choice["url"], f"{field}.action.url")
        action = f'<a class="preset-state-action" {href}><bdi>{label}</bdi></a>'
    return (
        f'<div class="preset-state" data-state="{state}">'
        f'<p class="preset-state-message" dir="auto">{message}</p>{action}</div>'
    )


def render(data, section_id, rtl):
    return render_state(data, "Empty state")
