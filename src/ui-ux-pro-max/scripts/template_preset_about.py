"""Render a profile introduction for the About section preset."""

from template_preset_support import check_fields, photo, text


CSS = """
.template-preset-about {
  container: template-about / inline-size;
}
.template-preset-about .template-about-layout {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: clamp(1rem, 3vw, 1.75rem);
  align-items: start;
}
.template-preset-about .template-about-copy {
  min-inline-size: 0;
  max-inline-size: 62ch;
  overflow-wrap: anywhere;
}
.template-preset-about h3 {
  margin-block: 0 .375rem;
}
.template-preset-about .template-about-role {
  margin-block: 0 .75rem;
  font-weight: 600;
}
.template-preset-about .template-about-bio {
  margin-block: 0;
  white-space: pre-line;
}
.template-preset-about .template-about-portrait {
  inline-size: min(100%, 15rem);
}
.template-preset-about .template-about-portrait > img {
  display: block;
  inline-size: 100%;
  block-size: auto;
  border: 1px solid var(--color-border);
  border-radius: .625rem;
}
@container template-about (min-width: 36rem) {
  .template-preset-about .template-about-layout-with-image {
    grid-template-columns: minmax(0, 1fr) minmax(0, 15rem);
  }
}
"""


def render(data, section_id, rtl):
    """Return profile content below the preset's heading."""
    check_fields(data, ("name", "bio"), ("role", "image"), field="About preset")
    name = text(data["name"], "About name")
    bio = text(data["bio"], "About bio")

    role_html = ""
    if "role" in data:
        role = text(data["role"], "About role")
        role_html = f'<p class="template-about-role">{role}</p>'

    layout_class = "template-about-layout"
    portrait_html = ""
    if "image" in data:
        portrait = photo(data["image"], "About image")
        layout_class += " template-about-layout-with-image"
        portrait_html = f'<div class="template-about-portrait">{portrait}</div>'

    return (
        f'<div class="{layout_class}"><div class="template-about-copy">'
        f'<h3>{name}</h3>{role_html}<p class="template-about-bio">{bio}</p>'
        f"</div>{portrait_html}</div>"
    )
