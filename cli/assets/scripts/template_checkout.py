"""Transaction layout for the checkout template."""

from html import escape

STYLE = """
.catalog-checkout { gap: 1rem; }
.catalog-checkout > .checkout-heading {
  display: flex;
  flex-wrap: wrap;
  gap: .75rem 1.5rem;
  align-items: end;
  justify-content: space-between;
  padding-block-end: 1rem;
  border-block-end: 1px solid var(--color-border);
}
.catalog-checkout > .checkout-heading h1 {
  margin: 0;
  max-inline-size: 28ch;
  font-size: clamp(1.75rem, 4vw, 2.6rem);
}
.catalog-checkout .checkout-heading p { max-inline-size: 58ch; margin: .3rem 0 0; }
.catalog-checkout .checkout-actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: .3rem .9rem;
}
.catalog-checkout .checkout-summary-link {
  display: inline-flex;
  min-block-size: 44px;
  align-items: center;
  color: inherit;
  font-weight: 650;
  text-underline-offset: .2em;
}
.catalog-checkout .checkout-columns > section > h2 { font-size: clamp(1.2rem, 1rem + 1vw, 1.5rem); }
.catalog-checkout .checkout-columns :is(label, dt) { line-height: 1.35; }
.catalog-checkout .checkout-progress > section {
  padding: .85rem;
  border: 0;
  background: var(--color-muted);
  color: var(--color-muted-foreground);
}
.catalog-checkout .checkout-progress h2 { font-size: 1rem; }
.catalog-checkout .checkout-progress ol {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 11rem), 1fr));
  gap: .5rem;
  margin: .6rem 0 0;
  padding: 0;
  list-style-position: inside;
}
.catalog-checkout .checkout-progress li {
  min-inline-size: 0;
  min-block-size: 2.75rem;
  padding: .45rem .65rem;
  border-inline-start: 2px solid var(--color-primary);
  border-radius: .3rem;
  background: var(--color-card);
  color: var(--color-card-foreground);
}
.catalog-checkout .checkout-progress li::marker { font-weight: 700; }
.catalog-checkout .checkout-progress li p { margin: .2rem 0 0; }
.catalog-checkout .catalog-nav { gap: 0 .4rem; }
.catalog-checkout .catalog-nav a { padding-inline: .5rem; text-underline-offset: .2em; }
.catalog-checkout :is(.checkout-columns, .checkout-details) {
  display: grid;
  min-inline-size: 0;
  gap: 1rem;
}
.catalog-checkout .checkout-columns > [data-section-kind="order"] {
  border-block-start: .25rem solid var(--color-primary);
  background: var(--color-muted);
  color: var(--color-muted-foreground);
}
.catalog-checkout .checkout-columns .catalog-order { margin-block-end: 0; }
.catalog-checkout .checkout-columns .catalog-order dd {
  text-align: end;
  font-variant-numeric: tabular-nums;
}
.catalog-checkout .checkout-columns .catalog-order > div:last-child {
  border-block-end: 0;
  padding-block-start: .8rem;
  font-size: 1.08rem;
}
.catalog-checkout .checkout-columns .catalog-form { max-inline-size: none; }
@media (min-width: 50rem) {
  .catalog-checkout .checkout-columns--paired {
    grid-template-columns: minmax(0, 1.8fr) minmax(0, 1fr);
    align-items: start;
  }
}
@media (min-width: 62rem) {
  .catalog-checkout .checkout-columns .catalog-field-group {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}
"""


def render(*, title, description, action, sections, rtl, navigation):
    """Place the transaction sequence first, with order totals beside the form."""
    progress = next((entry for entry in sections if entry[0].kind == "steps"), None)
    form = next((entry for entry in sections if entry[0].kind == "form"), None)
    order = next((entry for entry in sections if entry[0].kind == "order"), None)
    action_id = (form or sections[0])[1]
    primary = (form, order)
    columns = "".join(entry[2] for entry in primary if entry is not None)
    columns_class = "checkout-columns checkout-columns--paired" if form and order else "checkout-columns"
    columns_html = f'<div class="{columns_class}">{columns}</div>' if columns else ""
    progress_html = f'<div class="checkout-progress">{progress[2]}</div>' if progress else ""
    remaining = "".join(entry[2] for entry in sections if entry not in (progress, *primary))
    details_html = f'<div class="checkout-details">{remaining}</div>' if remaining else ""
    links = f'<a class="catalog-button" data-action-kind="secondary" href="#{action_id}">{action}</a>'
    if form and order:
        links += f'<a class="checkout-summary-link" href="#{order[1]}">{escape(order[0].title)}</a>'
    return f"""<header class="checkout-heading">
    <div><h1>{title}</h1><p>{description}</p></div>
    <div class="checkout-actions">{links}</div>
  </header>
  {progress_html}
  {navigation}
  {columns_html}
  {details_html}"""
