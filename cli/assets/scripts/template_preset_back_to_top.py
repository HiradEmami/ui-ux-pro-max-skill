"""A keyboard-friendly link to the start of an exported page."""

from template_preset_locale import preset_copy, preset_ui_attributes
from template_preset_support import check_fields, text


CSS = """
main .template-preset-back-to-top {
  display: flex;
  justify-content: flex-end;
  padding: .25rem 0;
  border: 0;
  background: transparent;
}
.template-page-top, .template-preset-back-to-top > h2 {
  position: absolute;
  inline-size: 1px;
  block-size: 1px;
  padding: 0;
  margin: 0;
  overflow: hidden;
  clip-path: inset(50%);
  white-space: nowrap;
}
.template-page-top { inset-block-start: 0; }
.template-page-top:focus {
  z-index: 2;
  inset-inline-start: .5rem;
  inline-size: auto;
  block-size: auto;
  padding: .5rem;
  clip-path: none;
  color: var(--color-card-foreground);
  background: var(--color-card);
  outline: 3px solid var(--color-ring);
}
.preset-back-to-top-link {
  display: inline-flex;
  align-items: center;
  gap: .5rem;
  min-inline-size: 44px;
  min-block-size: 44px;
  padding-inline: .75rem;
  border: 1px solid var(--color-border);
  border-radius: .55rem;
  color: var(--color-foreground);
  background: var(--color-card);
  text-underline-offset: .16em;
}
"""


def render(data, section_id, rtl):
    check_fields(data, (), ("label", "floating"), "Back to top")
    floating = data.get("floating", False)
    if type(floating) is not bool:
        raise ValueError("Back to top.floating must be a boolean.")
    label = data.get("label", preset_copy(rtl, "back_to_top", "Back to top", "بالای صفحه"))
    label_attributes = "" if "label" in data else preset_ui_attributes(rtl)
    motion = " data-motion-back-top" if floating else ""
    return (
        f'<a class="preset-back-to-top-link" href="#template-page-top" data-preset-action{motion}{label_attributes}>'
        f'<span aria-hidden="true">↑</span>{text(label, "Back to top label")}</a>'
    )
