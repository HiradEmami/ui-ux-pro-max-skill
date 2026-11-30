"""Focused sign-in composition using catalog content and form behavior."""

STYLE = """
.catalog-sign-in {
  inline-size: min(100% - 2rem, 32rem);
  gap: 1.25rem;
  padding-block: clamp(1.25rem, 5vw, 3.5rem) 3rem;
}
.catalog-sign-in .catalog-body {
  grid-template-columns: minmax(0, 1fr);
}
.catalog-sign-in .sign-in-panel {
  gap: 1.25rem;
  padding: clamp(1rem, 4vw, 2rem);
  border: 1px solid var(--color-border);
  border-block-start: 3px solid var(--color-primary);
  border-radius: .85rem;
  background: var(--color-card);
  color: var(--color-card-foreground);
}
.catalog-sign-in .sign-in-heading {
  inline-size: 100%;
  margin: 0;
  padding: 0;
  border: 0;
}
.catalog-sign-in .sign-in-heading h1 {
  font-size: clamp(1.85rem, 5vw, 2.5rem);
}
.catalog-sign-in .sign-in-heading p { margin: 0; }
.catalog-sign-in .sign-in-jump {
  display: inline-flex;
  min-block-size: 44px;
  align-items: center;
  margin-block-start: .65rem;
  padding-inline: .7rem;
  border: 1px solid var(--color-border);
  border-radius: var(--ui-control-radius);
  color: inherit;
  font-weight: 600;
  text-underline-offset: .18em;
}
.catalog-sign-in .sign-in-panel > [data-section-kind] {
  padding: 1rem 0 0;
  border: 0;
  border-block-start: 1px solid var(--color-border);
  border-radius: 0;
}
.catalog-sign-in .sign-in-panel h2 { font-size: 1.125rem; }
.catalog-sign-in .sign-in-panel .catalog-form { max-inline-size: none; }
.catalog-sign-in .sign-in-panel .catalog-form button {
  inline-size: 100%;
  justify-content: center;
}
.catalog-sign-in .sign-in-secondary > [data-section-kind="callout"] {
  padding: .75rem .25rem 0;
  border: 0;
  border-radius: 0;
  background: transparent;
  color: inherit;
}
.catalog-sign-in .sign-in-secondary [data-section-kind="callout"] h2 {
  font-size: 1.125rem;
}
.catalog-sign-in .sign-in-secondary [data-section-kind="callout"] .catalog-grid {
  grid-template-columns: minmax(0, 1fr);
  gap: 0;
}
.catalog-sign-in .sign-in-secondary [data-section-kind="callout"] .catalog-card {
  padding: .65rem 0 .8rem;
  border: 0;
  border-block-end: 1px solid var(--color-border);
  border-radius: 0;
}
.catalog-sign-in .sign-in-secondary [data-section-kind="callout"] h3 {
  font-size: 1rem;
}
"""


def render(*, title, description, action, sections, rtl, navigation, action_href=None):
    """Put the first form in the sign-in panel and keep any remaining sections."""
    primary_index = next(
        (index for index, (section, _, _) in enumerate(sections) if section.kind == "form"),
        0,
    )
    _, primary_id, primary = sections[primary_index]
    action_href = action_href or f'href="#{primary_id}"'
    secondary = "".join(
        markup for index, (_, _, markup) in enumerate(sections) if index != primary_index
    )
    supporting = (
        f'<div class="sign-in-secondary catalog-body">{secondary}</div>' if secondary else ""
    )
    return f'''<div class="sign-in-panel catalog-body">
  <header class="sign-in-heading">
    <h1>{title}</h1>
    <p>{description}</p>
    <a class="sign-in-jump" {action_href}>{action}</a>
  </header>
  {primary}
</div>
{supporting}
{navigation}'''
