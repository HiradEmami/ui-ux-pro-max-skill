"""Decision-first composition for the weekly product-owner report."""

STYLE = """
.catalog-page.catalog-weekly-report { max-inline-size: 63rem; gap: 1.25rem; }
.catalog-page.catalog-weekly-report > .weekly-report-masthead {
  padding-block-end: .6rem;
  border-block-end: 2px solid var(--color-foreground);
}
.catalog-page.catalog-weekly-report .weekly-report-masthead h1 {
  max-inline-size: none;
  font-size: clamp(1.7rem, 4vw, 2.65rem);
}
.catalog-page.catalog-weekly-report .weekly-report-masthead p {
  max-inline-size: 66ch;
  margin: .45rem 0 .1rem;
}
.catalog-weekly-report :is(.weekly-report-lead, .weekly-report-evidence) :is(p, blockquote) {
  max-inline-size: 66ch;
  line-height: 1.65;
}
.weekly-report-lead {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: var(--ui-space-4);
  min-inline-size: 0;
}
.catalog-page.catalog-weekly-report .weekly-report-primary-evidence > section {
  border-inline-start: 3px solid var(--ui-border);
}
.catalog-weekly-report .weekly-report-action {
  display: inline-flex;
  align-items: center;
  min-block-size: 44px;
  min-inline-size: 44px;
  color: var(--color-foreground);
  font-weight: 600;
  text-underline-offset: .18em;
}
.catalog-page.catalog-weekly-report .weekly-report-decision > section { padding: 0; }
.catalog-weekly-report .weekly-report-decision h2 {
  margin: 0;
  padding: .75rem clamp(.8rem, 2.6vw, 1.4rem);
  border-start-start-radius: .68rem;
  border-start-end-radius: .68rem;
  background: var(--color-primary);
  color: var(--color-on-primary);
  font-size: clamp(1.15rem, 2.6vw, 1.45rem);
}
.catalog-weekly-report .weekly-report-decision .catalog-grid {
  grid-template-columns: repeat(2, minmax(0, 1fr));
  margin: 0;
  padding: clamp(.8rem, 2.6vw, 1.4rem);
}
.catalog-weekly-report .weekly-report-decision .catalog-card:first-child {
  grid-column: 1 / -1;
  padding: 0 0 .2rem;
  border: 0;
}
.catalog-weekly-report .weekly-report-decision .catalog-card h3 { font-size: 1rem; }
.catalog-weekly-report .weekly-report-decision .catalog-card p { white-space: pre-wrap; }
.catalog-page.catalog-weekly-report .weekly-report-metrics > section {
  padding: .15rem 0 .7rem;
  border: 0;
  border-radius: 0;
  border-block-end: 1px solid var(--color-border);
  background: transparent;
  color: var(--color-foreground);
}
.catalog-weekly-report .weekly-report-metrics h2 { font-size: 1.15rem; }
.catalog-weekly-report .weekly-report-metrics .catalog-grid {
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 9.5rem), 1fr));
  gap: .5rem;
  margin-block: .4rem 0;
}
.catalog-weekly-report .weekly-report-metrics .catalog-stat {
  border: 0;
  border-radius: 0;
  border-inline-start: 2px solid var(--color-border);
  padding-block: .25rem;
}
.catalog-weekly-report .weekly-report-metrics .catalog-stat dd {
  font-size: clamp(1.4rem, 3.5vw, 2rem);
  font-variant-numeric: tabular-nums;
}
.catalog-weekly-report > .catalog-nav {
  gap: 0 .5rem;
  border-block-end: 1px solid var(--color-border);
}
.catalog-weekly-report .weekly-report-evidence {
  display: grid;
  gap: 1rem;
  min-inline-size: 0;
}
.catalog-page.catalog-weekly-report .weekly-report-evidence > section {
  padding-inline: 0;
  border: 0;
  border-radius: 0;
  border-block-end: 1px solid var(--color-border);
  background: transparent;
  color: var(--color-foreground);
}
@media (max-width: 34rem) {
  .catalog-weekly-report .weekly-report-decision .catalog-grid { grid-template-columns: minmax(0, 1fr); }
}
"""


def render(*, title, description, action, sections, rtl, navigation):
    """Present the decision and its evidence before summary metrics and follow-up."""
    decision = next((item for item in sections if item[0].kind == "callout"), None)
    evidence = next((item for item in sections if item[0].kind in {"table", "markdown", "facts"}), None)
    metrics = next((item for item in sections if item[0].kind == "stats"), None)
    leading = decision or evidence or metrics or sections[0]
    early = []
    if decision is not None:
        early.append(f'<div class="weekly-report-decision">{decision[2]}</div>')
    if evidence is not None:
        early.append(f'<div class="weekly-report-primary-evidence">{evidence[2]}</div>')
    lead = f'<div class="weekly-report-lead">{"".join(early)}</div>' if early else ""
    summary = f'<div class="weekly-report-metrics">{metrics[2]}</div>' if metrics is not None else ""
    follow_up = "".join(
        item[2] for item in sections if all(item is not featured for featured in (decision, evidence, metrics))
    )
    body = f'<div class="weekly-report-evidence">{follow_up}</div>' if follow_up else ""
    return f"""<header class="weekly-report-masthead">
  <h1>{title}</h1>
  <p>{description}</p>
  <a class="weekly-report-action" href="#{leading[1]}">{action}</a>
</header>
{lead}
{summary}
{navigation}
{body}"""
