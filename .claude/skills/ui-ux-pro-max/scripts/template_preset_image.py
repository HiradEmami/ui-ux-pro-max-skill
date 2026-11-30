"""Render a standalone image with an optional caption and credit."""

from template_preset_support import check_fields, photo, text


CSS = """
.template-preset-image .template-image-figure {
  min-inline-size: 0;
  margin: 0;
}
.template-preset-image .template-image-figure > img {
  display: block;
  inline-size: auto;
  max-inline-size: 100%;
  block-size: auto;
  aspect-ratio: auto;
  border-radius: .625rem;
}
.template-preset-image .template-image-figure > figcaption {
  display: grid;
  gap: .25rem;
  margin-block-start: .625rem;
  max-inline-size: 64ch;
  line-height: 1.55;
  overflow-wrap: anywhere;
  white-space: pre-line;
}
.template-preset-image .template-image-credit { font-weight: 600; }
"""


def render(data, section_id, rtl):
    """Return one figure beneath the preset section heading."""
    check_fields(data, ("image",), ("caption", "credit"), field="Image preset")
    markup = photo(data["image"], "Image")
    details = "".join(
        f'<span class="template-image-{field}">{text(data[field], f"Image {field}")}</span>'
        for field in ("caption", "credit") if field in data
    )
    caption = f"<figcaption>{details}</figcaption>" if details else ""
    return f'<figure class="template-image-figure">{markup}{caption}</figure>'
