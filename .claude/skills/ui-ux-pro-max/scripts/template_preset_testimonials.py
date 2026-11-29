"""Render customer quotes with written attribution and optional portraits."""

from template_preset_support import check_fields, photo, text


CSS = """
.template-preset-testimonials .testimonial-items {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 16rem), 1fr));
  gap: 1rem;
  margin-block: 0;
  padding: 0;
  list-style: none;
}
.template-preset-testimonials .testimonial-item {
  display: grid;
  min-inline-size: 0;
}
.template-preset-testimonials .testimonial-card {
  display: grid;
  grid-template-rows: 1fr auto;
  gap: 1rem;
  min-inline-size: 0;
  margin: 0;
  padding: clamp(.85rem, 3vw, 1.35rem);
  border: 1px solid var(--ui-border);
  border-radius: var(--ui-panel-radius);
  background: var(--ui-surface);
  color: var(--ui-surface-text);
  overflow-wrap: anywhere;
}
.template-preset-testimonials .testimonial-quote {
  margin: 0;
  padding-inline-start: .75rem;
  border-inline-start: 3px solid var(--color-primary);
}
.template-preset-testimonials .testimonial-quote > p {
  margin: 0;
  white-space: pre-wrap;
}
.template-preset-testimonials .testimonial-attribution {
  display: flex;
  align-items: center;
  gap: .65rem;
  min-inline-size: 0;
  padding-block-start: .875rem;
  border-block-start: 1px solid var(--ui-border);
}
.template-preset-testimonials .testimonial-attribution > img {
  display: block;
  flex: 0 0 auto;
  inline-size: 2.75rem;
  block-size: 2.75rem;
  border: 1px solid var(--ui-border);
  border-radius: 50%;
  background: var(--ui-muted);
  object-fit: cover;
}
.template-preset-testimonials .testimonial-name,
.template-preset-testimonials .testimonial-role {
  display: block;
}
.template-preset-testimonials .testimonial-role {
  font-size: .9em;
}
"""


def render(data, section_id, rtl):
    """Keep each portrait and attribution with its associated quotation."""
    check_fields(data, ("items",), field="Testimonials")
    items = data["items"]
    if not isinstance(items, list) or not items:
        raise ValueError("Testimonials.items must be a nonempty array.")

    cards = []
    for index, item in enumerate(items):
        field = f"Testimonials.items[{index}]"
        check_fields(item, ("quote", "name"), ("role", "image"), field)
        quote = text(item["quote"], f"{field}.quote")
        name = text(item["name"], f"{field}.name")
        role = ""
        if "role" in item:
            role_text = text(item["role"], f"{field}.role")
            role = f'<span class="testimonial-role"><bdi>{role_text}</bdi></span>'
        portrait = photo(item["image"], f"{field}.image") if "image" in item else ""
        cards.append(
            '<li class="testimonial-item"><figure class="testimonial-card">'
            f'<blockquote class="testimonial-quote"><p>{quote}</p></blockquote>'
            f'<figcaption class="testimonial-attribution">{portrait}<span>'
            f'<strong class="testimonial-name"><bdi>{name}</bdi></strong>{role}'
            '</span></figcaption></figure></li>'
        )

    return f'<ul class="testimonial-items" role="list">{"".join(cards)}</ul>'
