"""Purpose-built layouts for operational work, rendered from catalog sections."""

from collections import defaultdict, deque
from dataclasses import dataclass

from template_catalog import TEMPLATES


@dataclass(frozen=True)
class Layout:
    frame: str
    panels: tuple[tuple[str, int], ...]


_LAYOUTS = {
    # Workspaces
    "work-project-overview": Layout("overview", (("signals", 12), ("roadmap", 8), ("metadata", 4))),
    "work-issue-triage": Layout("queue", (("queue", 8), ("priority", 4), ("checks", 12))),
    "work-team-directory": Layout("directory", (("people", 12), ("metadata", 5), ("directory-links", 7))),
    "work-release-plan": Layout("schedule", (("roadmap", 12), ("checklist", 7), ("handoffs", 5))),
    "work-meeting-notes": Layout("minutes", (("meeting", 4), ("decisions", 8), ("ledger", 12))),
    # Service status, staffing, and internal requests
    "support-system-status": Layout("status", (("status-totals", 12), ("service-table", 7), ("incident-log", 5))),
    "careers-recruiting-pipeline": Layout("pipeline", (("stage-counts", 12), ("pipeline-table", 12), ("journal", 7), ("handoffs", 5))),
    "wellness-habit-journal": Layout("journal", (("journal", 8), ("quiet-totals", 4), ("prompts", 5), ("journal-entry", 7))),
    "property-maintenance-portal": Layout("request", (("intake", 7), ("queue", 5), ("history", 7), ("contact", 5))),
    # Finance
    "finance-budget-review": Layout("ledger", (("ledger", 12), ("totals", 7), ("variance", 5), ("priority", 12))),
    "finance-invoice-record": Layout("invoice", (("receipt", 7), ("history", 5), ("metadata", 5), ("disclosures", 7))),
    "finance-expense-claim": Layout("worksheet", (("worksheet", 8), ("metadata", 4), ("checklist", 7), ("checks", 5))),
    "finance-cash-flow": Layout("snapshot", (("totals", 12), ("ledger", 12), ("period", 5), ("journal", 7))),
    "finance-statement-reconcile": Layout("audit", (("ledger", 12), ("checklist", 8), ("disclosures", 4), ("period", 12))),
    "finance-service-estimates": Layout("comparison", (("offers", 12), ("ledger", 12), ("checks", 7), ("priority", 5))),
    "finance-grant-spend": Layout("dossier", (("period", 12), ("ledger", 12), ("evidence", 7), ("journal", 5), ("priority", 12))),
    # Manufacturing and logistics
    "manufacturing-shift-handover": Layout("handover", (("shift-totals", 12), ("queue", 12), ("shift-log", 8), ("contact", 4), ("priority", 12))),
    "manufacturing-tool-service": Layout("service", (("queue", 8), ("maintenance", 4), ("history", 5), ("worksheet", 7), ("disclosures", 12))),
    "manufacturing-quality-review": Layout("inspection", (("matrix", 8), ("metadata", 4), ("priority", 12), ("checklist", 7), ("evidence", 5))),
    "manufacturing-material-kit": Layout("kit", (("matrix", 8), ("receipt", 4), ("checklist", 7), ("shift-log", 5), ("contact", 12))),
    "manufacturing-changeover": Layout("changeover", (("procedure", 7), ("maintenance", 5), ("matrix", 12), ("checks", 7), ("disclosures", 5))),
    "manufacturing-capacity-brief": Layout("capacity", (("matrix", 12), ("alternatives", 8), ("signals", 4), ("roadmap", 7), ("metadata", 5))),
    "logistics-dispatch-board": Layout("dispatch", (("dispatch-table", 12), ("dispatch-log", 8), ("shift-totals", 4), ("handoffs", 8), ("priority", 4))),
    "logistics-shipment-trace": Layout("trace", (("track", 8), ("tracking-reference", 4), ("ledger", 12), ("directory-links", 7), ("disclosures", 5))),
    "logistics-inventory-count": Layout("inventory", (("inventory-table", 8), ("signals", 4), ("procedure", 5), ("worksheet", 7), ("metadata", 12))),
    "logistics-delivery-exception": Layout("exception", (("incident-log", 8), ("tracking-reference", 4), ("intake", 8), ("priority", 4), ("disclosures", 12))),
    # Delivery dashboards
    "dev-dashboard-sprint-health": Layout("sprint", (("signals", 12), ("queue", 8), ("milestones", 4), ("priority", 12), ("metadata", 5), ("checks", 7))),
    "dev-dashboard-release-train": Layout("train", (("roadmap", 8), ("shift-totals", 4), ("dispatch-table", 12), ("metadata", 4), ("checklist", 8), ("priority", 12))),
    "dev-dashboard-review-flow": Layout("queue", (("queue", 12), ("stage-counts", 8), ("metadata", 4), ("alternatives", 12), ("handoffs", 7), ("disclosures", 5))),
    "dev-dashboard-delivery-forecast": Layout("forecast", (("projection", 5), ("matrix", 7), ("priority", 12), ("milestones", 5), ("evidence", 7), ("handoffs", 12))),
    "dev-dashboard-workstream-health": Layout("observatory", (("service-table", 8), ("priority", 4), ("status-totals", 8), ("metadata", 4), ("roadmap", 7), ("handoffs", 5))),
    "dev-dashboard-service-ownership": Layout("coverage", (("service-table", 12), ("metadata", 4), ("signals", 8), ("priority", 12), ("checks", 7), ("disclosures", 5))),
    # Engineering workflows and release quality
    "engineering-implementation-brief": Layout("brief", (("directive", 12), ("metadata", 5), ("constraints", 7), ("matrix", 12), ("procedure", 8), ("disclosures", 4))),
    "engineering-architecture-decision": Layout("decision", (("verdict", 12), ("matrix", 12), ("metadata", 4), ("alternatives", 8), ("journal", 7), ("constraints", 5))),
    "engineering-code-review": Layout("review", (("metadata", 12), ("matrix", 8), ("prompts", 4), ("priority", 12), ("journal", 7), ("procedure", 5))),
    "engineering-codebase-onboarding": Layout("manual", (("directory-links", 5), ("procedure", 7), ("metadata", 4), ("matrix", 8), ("disclosures", 7), ("directive", 5))),
    "engineering-debt-register": Layout("registry", (("queue", 12), ("stage-counts", 8), ("metadata", 4), ("directive", 5), ("receipt", 7), ("checks", 12))),
    "engineering-migration-runbook": Layout("runbook", (("procedure", 12), ("maintenance", 4), ("matrix", 8), ("priority", 12), ("journal", 7), ("disclosures", 5), ("evidence", 12))),
    "engineering-ci-triage": Layout("terminal", (("priority", 12), ("incident-log", 5), ("matrix", 7), ("metadata", 4), ("procedure", 8), ("handoffs", 12))),
    "quality-test-plan": Layout("evidence", (("metadata", 12), ("matrix", 12), ("procedure", 7), ("constraints", 5), ("verdict", 8), ("disclosures", 4))),
    "quality-release-gate": Layout("gate", (("service-table", 8), ("verdict", 4), ("stage-counts", 12), ("procedure", 8), ("metadata", 4), ("journal", 12))),
    # Risk and dependencies
    "delivery-risk-register": Layout("risk", (("risk-table", 12), ("status-totals", 8), ("metadata", 4), ("incident-log", 7), ("priority", 5), ("disclosures", 12))),
    "delivery-mitigation-plan": Layout("mitigation", (("procedure", 7), ("matrix", 5), ("milestones", 8), ("metadata", 4), ("constraints", 7), ("priority", 5))),
    "delivery-dependency-board": Layout("commitments", (("risk-table", 12), ("stage-counts", 12), ("checklist", 7), ("metadata", 5), ("constraints", 7), ("priority", 5))),
    "delivery-dependency-escalation": Layout("escalation", (("verdict", 12), ("risk-table", 8), ("incident-log", 4), ("alternatives", 8), ("procedure", 4), ("contact", 12))),
    "delivery-scope-impact": Layout("impact", (("metadata", 4), ("alternatives", 8), ("matrix", 12), ("evidence", 5), ("procedure", 7), ("priority", 12))),
    "delivery-milestone-contingency": Layout("contingency", (("milestones", 7), ("procedure", 5), ("matrix", 8), ("metadata", 4), ("priority", 7), ("handoffs", 5))),
}

KEYS = frozenset(_LAYOUTS)


def _panel_roles(key, sections, ordered):
    """Keep matching panel roles when the author omits or adds sections."""
    by_kind = defaultdict(deque)
    if not ordered:
        for section, panel in zip(TEMPLATES[key].sections, _LAYOUTS[key].panels, strict=True):
            by_kind[section.kind].append(panel)
    for section, _, _ in sections:
        roles = by_kind.get(section.kind)
        yield roles.popleft() if roles else ("content", 12)


def render(key, *, title, description, action, sections, rtl, navigation, action_href=None,
           legacy=None, ordered=False):
    """Arrange rendered sections without replacing configurable values or focus targets."""
    layout = _LAYOUTS[key]
    if not action_href:
        target_id = sections[0][1]
        if key == "finance-budget-review":
            target_id = next(
                (section_id for section, section_id, _ in sections if section.kind == "table"), target_id,
            )
        action_href = f'href="#{target_id}"'
    panels = []
    for (_, _, markup), (role, span) in zip(sections, _panel_roles(key, sections, ordered), strict=True):
        panels.append(
            f'<div class="workspace-panel workspace-span-{span}" data-workspace-role="{role}">'
            f'{markup}</div>'
        )
    return f'''<div class="workspace-shell" data-workspace-frame="{layout.frame}">
  <header class="workspace-heading">
    <div class="workspace-intro"><h1>{title}</h1><p>{description}</p></div>
    <a class="catalog-button workspace-action" {action_href}>{action}</a>
  </header>
  {navigation}
  <div class="workspace-board">{"".join(panels)}</div>
</div>'''


def redesign_dashboard(markup):
    """Give the built-in dashboard a new composition while retaining its public hooks."""
    markup = markup.replace('<main class="m3-dashboard', '<main class="dashboard-redesign m3-dashboard', 1)
    return markup.replace('<div class="dashboard-heading"', '<header class="dashboard-heading"', 1).replace(
        '</div>\n    <dl class="dashboard-kpis"', '</header>\n    <dl class="dashboard-kpis"', 1
    )


CSS = """
.catalog-page.catalog-redesign-workspaces {
  --workspace-gutter: var(--presentation-gap, clamp(1rem, 2.5vw, 1.65rem));
  --workspace-panel-padding: var(--presentation-panel-padding, clamp(1rem, 2.5vw, 1.5rem));
  --workspace-line: color-mix(in srgb, var(--color-border) 82%, var(--color-foreground));
  --workspace-accent: var(--color-primary);
  --workspace-tinted: color-mix(in srgb, var(--color-card) 91%, var(--color-primary));
  --workspace-mono: ui-monospace, "Cascadia Mono", Consolas, monospace;
  inline-size: min(80rem, calc(100% - clamp(1.5rem, 5vw, 5rem)));
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: var(--workspace-gutter);
  padding-block: clamp(1rem, 3.5vw, 2.5rem) clamp(2.5rem, 7vw, 5rem);
}
.catalog-redesign-workspaces .workspace-shell {
  display: grid;
  container: workspace / inline-size;
  min-inline-size: 0;
  gap: var(--workspace-gutter);
}
.catalog-redesign-workspaces .workspace-heading {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: .85rem 2rem;
  align-items: end;
  justify-items: start;
  min-inline-size: 0;
  inline-size: 100%;
  margin: 0;
  padding: clamp(.65rem, 2vw, 1.2rem) 0 clamp(1rem, 2.5vw, 1.6rem);
  border: 0;
  border-block-end: 2px solid var(--workspace-line);
}
.catalog-redesign-workspaces .workspace-intro { min-inline-size: 0; }
.catalog-redesign-workspaces .workspace-heading h1 {
  font-size: clamp(2rem, 4.8cqi, 3.65rem);
  font-weight: 680;
  line-height: 1.02;
  max-inline-size: 26ch;
  margin: 0;
  text-wrap: balance;
}
.catalog-redesign-workspaces .workspace-heading:dir(ltr) h1 { letter-spacing: -.045em; }
.catalog-redesign-workspaces .workspace-heading p {
  max-inline-size: 64ch;
  margin: .7rem 0 0;
  color: var(--color-muted-foreground);
  line-height: 1.55;
  white-space: pre-wrap;
}
.catalog-redesign-workspaces .workspace-action {
  justify-self: start;
  max-inline-size: 100%;
  border-radius: .42rem;
}
.catalog-redesign-workspaces .workspace-shell > .catalog-nav {
  display: flex;
  flex-wrap: wrap;
  min-inline-size: 0;
  align-items: center;
  gap: .13rem .45rem;
  padding-block: .1rem .45rem;
  border-block-end: 1px solid var(--workspace-line);
}
.catalog-redesign-workspaces .workspace-shell > .catalog-nav a {
  color: inherit;
  font-size: .875rem;
  font-weight: 625;
  text-decoration: none;
  border-radius: .3rem;
  padding: .35rem .6rem;
  min-block-size: 44px;
}
.catalog-redesign-workspaces .workspace-shell > .catalog-nav a:hover {
  background: var(--workspace-tinted);
  text-decoration: underline;
  text-underline-offset: .18em;
}
.catalog-redesign-workspaces .workspace-board {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  align-items: start;
  gap: var(--workspace-gutter);
  min-inline-size: 0;
}
.catalog-redesign-workspaces .workspace-panel { min-inline-size: 0; }
.catalog-redesign-workspaces .workspace-panel > section[data-section-kind] {
  min-inline-size: 0;
  padding: var(--workspace-panel-padding);
  border: 1px solid var(--workspace-line);
  border-radius: .65rem;
  overflow-wrap: anywhere;
}
.catalog-redesign-workspaces .workspace-panel > section:target {
  outline: 2px solid var(--ui-focus);
  outline-offset: 2px;
}
.catalog-redesign-workspaces .workspace-panel > section > h2 {
  font-size: clamp(1.18rem, 2.05cqi, 1.6rem);
  font-weight: 670;
  line-height: 1.17;
  margin: 0 0 clamp(.8rem, 2cqi, 1.15rem);
  text-wrap: pretty;
}
.catalog-redesign-workspaces .workspace-board :is(p, dd, blockquote) { white-space: pre-wrap; }
.catalog-redesign-workspaces .workspace-panel h3 { line-height: 1.25; }
.catalog-redesign-workspaces .workspace-panel :is(.catalog-grid, .catalog-facts, .catalog-timeline) {
  margin-block: 0;
}
.catalog-redesign-workspaces .workspace-panel :is(.catalog-grid, .catalog-photo-gallery) {
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 11rem), 1fr));
}
.catalog-redesign-workspaces .workspace-panel :is(.catalog-stat, .catalog-card) {
  min-inline-size: 0;
  border-radius: .5rem;
}
.catalog-redesign-workspaces .workspace-panel .catalog-card h3 { margin: 0; }
.catalog-redesign-workspaces .workspace-panel .catalog-card p { line-height: 1.55; }
.catalog-redesign-workspaces .workspace-panel .catalog-card img { max-inline-size: 100%; }
.catalog-redesign-workspaces .workspace-panel .catalog-stat dd {
  line-height: 1.13;
  font-size: clamp(1.3rem, 3.1cqi, 2.5rem);
  letter-spacing: -.025em;
}
.catalog-redesign-workspaces .workspace-panel .catalog-stat dt { font-weight: 620; }
.catalog-redesign-workspaces .workspace-panel .metric-missing { letter-spacing: normal; }
.catalog-redesign-workspaces .workspace-panel .catalog-stat:dir(rtl) dd { letter-spacing: 0; }
.catalog-redesign-workspaces .workspace-panel .catalog-facts > div {
  grid-template-columns: minmax(0, 1fr) minmax(0, 1.15fr);
  align-items: start;
  gap: .4rem 1rem;
  padding: .67rem 0;
  border-color: var(--workspace-line);
}
.catalog-redesign-workspaces .workspace-panel .catalog-facts dd { text-align: end; }
.catalog-redesign-workspaces .workspace-panel .catalog-facts dt { font-weight: 620; }
.catalog-redesign-workspaces .workspace-panel .catalog-facts > div:first-child {
  border-block-start: 1px solid var(--workspace-line);
}
.catalog-redesign-workspaces .workspace-panel .catalog-facts > div:last-child {
  border-block-end: 1px solid var(--workspace-line);
}
.catalog-redesign-workspaces .workspace-panel .catalog-table-region {
  container: workspace-table / inline-size;
}
.catalog-redesign-workspaces .workspace-panel .catalog-table {
  border: 1px solid var(--workspace-line);
  border-radius: .4rem;
}
.catalog-redesign-workspaces .workspace-panel .catalog-table-hint { display: none; }
.catalog-redesign-workspaces .workspace-panel table {
  min-inline-size: 28rem;
  font-size: .925rem;
}
.catalog-redesign-workspaces .workspace-panel thead {
  background: var(--color-muted);
  color: var(--color-muted-foreground);
}
.catalog-redesign-workspaces .workspace-panel :is(th, td) {
  padding: .69rem .78rem;
  border-color: var(--workspace-line);
  vertical-align: top;
}
.catalog-redesign-workspaces .workspace-panel thead th { font-size: .82rem; }
.catalog-redesign-workspaces .workspace-panel tbody th { font-weight: 655; }
.catalog-redesign-workspaces .workspace-panel tbody tr:last-child > * { border-block-end: 0; }
.catalog-redesign-workspaces .workspace-panel tbody tr:nth-child(even) {
  background: color-mix(in srgb, var(--color-card) 58%, var(--color-background));
}
.catalog-redesign-workspaces .workspace-panel :is([data-section-kind="list"], [data-section-kind="navigation"]) > ul {
  list-style: none;
  margin: 0;
  padding: 0;
}
.catalog-redesign-workspaces .workspace-panel :is([data-section-kind="list"], [data-section-kind="navigation"]) > ul > li {
  padding: .7rem 0;
}
.catalog-redesign-workspaces .workspace-panel [data-section-kind="navigation"] li + li {
  border-block-start: 1px solid var(--workspace-line);
}
.catalog-redesign-workspaces .workspace-panel [data-section-kind="navigation"] li strong {
  font-weight: 690;
}
.catalog-redesign-workspaces .workspace-panel details {
  border-block-end: 1px solid var(--workspace-line);
  margin: 0;
}
.catalog-redesign-workspaces .workspace-panel details + details { margin: 0; }
.catalog-redesign-workspaces .workspace-panel details summary { font-weight: 635; }
.catalog-redesign-workspaces .workspace-panel .catalog-form { max-inline-size: none; }
.catalog-redesign-workspaces .workspace-panel .catalog-field-group {
  border: 0;
  padding: 0;
}
.catalog-redesign-workspaces .workspace-panel .catalog-field:has(textarea) { grid-column: 1 / -1; }
.catalog-redesign-workspaces .workspace-panel .catalog-field :is(input,textarea) { min-block-size: 44px; }
.catalog-redesign-workspaces .workspace-panel [data-section-kind="steps"] > ol {
  display: grid;
  gap: .25rem;
  margin: 0;
  padding-inline-start: 2rem;
}
.catalog-redesign-workspaces .workspace-panel [data-section-kind="steps"] li {
  padding: .68rem .6rem;
  border-block-end: 1px solid var(--workspace-line);
}
.catalog-redesign-workspaces .workspace-panel [data-section-kind="steps"] li:last-child { border-block-end: 0; }
.catalog-redesign-workspaces .workspace-panel [data-section-kind="steps"] li::marker {
  color: var(--color-foreground);
  font-weight: 780;
  font-variant-numeric: tabular-nums;
}
.catalog-redesign-workspaces .workspace-panel [data-section-kind="steps"] li p { margin: .24rem 0 0; }

.catalog-redesign-workspaces .workspace-shell:is([data-workspace-frame="overview"], [data-workspace-frame="sprint"],
  [data-workspace-frame="status"], [data-workspace-frame="dispatch"], [data-workspace-frame="terminal"],
  [data-workspace-frame="handover"], [data-workspace-frame="observatory"]) .workspace-heading {
  padding: clamp(1.25rem, 3.7cqi, 2.7rem);
  border: 0;
  border-radius: .85rem;
  background: var(--color-primary);
  color: var(--color-on-primary);
}
.catalog-redesign-workspaces .workspace-shell:is([data-workspace-frame="overview"], [data-workspace-frame="sprint"],
  [data-workspace-frame="status"], [data-workspace-frame="dispatch"], [data-workspace-frame="terminal"],
  [data-workspace-frame="handover"], [data-workspace-frame="observatory"]) .workspace-heading p { color: inherit; }
.catalog-redesign-workspaces .workspace-shell:is([data-workspace-frame="overview"], [data-workspace-frame="sprint"],
  [data-workspace-frame="status"], [data-workspace-frame="dispatch"], [data-workspace-frame="terminal"],
  [data-workspace-frame="handover"], [data-workspace-frame="observatory"]) .workspace-action {
  border-color: var(--color-on-primary);
  background: var(--color-on-primary);
  color: var(--color-primary);
  --ui-focus: var(--color-on-primary);
}
.catalog-redesign-workspaces .workspace-shell:is([data-workspace-frame="queue"], [data-workspace-frame="registry"],
  [data-workspace-frame="inventory"], [data-workspace-frame="service"], [data-workspace-frame="handover"],
  [data-workspace-frame="dispatch"]) .workspace-heading h1 {
  font-size: clamp(1.85rem, 3.9cqi, 2.9rem);
}
.catalog-redesign-workspaces .workspace-shell:is([data-workspace-frame="directory"], [data-workspace-frame="manual"],
  [data-workspace-frame="request"], [data-workspace-frame="trace"], [data-workspace-frame="journal"],
  [data-workspace-frame="comparison"], [data-workspace-frame="schedule"], [data-workspace-frame="train"])
  .workspace-heading {
  padding: clamp(1.2rem, 4cqi, 3rem);
  border: 1px solid var(--workspace-line);
  border-inline-start: .35rem solid var(--workspace-accent);
  border-radius: .75rem;
  background: var(--workspace-tinted);
  color: var(--color-card-foreground);
}
.catalog-redesign-workspaces .workspace-shell:is([data-workspace-frame="directory"], [data-workspace-frame="manual"],
  [data-workspace-frame="request"], [data-workspace-frame="trace"], [data-workspace-frame="journal"],
  [data-workspace-frame="comparison"], [data-workspace-frame="schedule"], [data-workspace-frame="train"])
  .workspace-heading p { color: inherit; }
.catalog-redesign-workspaces .workspace-shell:is([data-workspace-frame="minutes"], [data-workspace-frame="invoice"],
  [data-workspace-frame="dossier"], [data-workspace-frame="audit"], [data-workspace-frame="ledger"],
  [data-workspace-frame="snapshot"], [data-workspace-frame="decision"], [data-workspace-frame="impact"],
  [data-workspace-frame="evidence"]) .workspace-heading {
  padding-block-start: clamp(1rem, 3.4cqi, 2.45rem);
  border-block-start: .25rem solid var(--workspace-accent);
  border-block-end: 1px solid var(--workspace-line);
}
.catalog-redesign-workspaces .workspace-shell:is([data-workspace-frame="minutes"], [data-workspace-frame="invoice"],
  [data-workspace-frame="dossier"], [data-workspace-frame="audit"], [data-workspace-frame="ledger"],
  [data-workspace-frame="snapshot"], [data-workspace-frame="decision"], [data-workspace-frame="impact"],
  [data-workspace-frame="evidence"]) .workspace-action {
  background: transparent;
  color: var(--color-foreground);
  border-color: var(--workspace-line);
}
.catalog-redesign-workspaces .workspace-shell:is([data-workspace-frame="manual"], [data-workspace-frame="runbook"],
  [data-workspace-frame="changeover"], [data-workspace-frame="mitigation"]) .workspace-heading h1 {
  max-inline-size: 21ch;
}
.catalog-redesign-workspaces .workspace-shell:is([data-workspace-frame="journal"], [data-workspace-frame="minutes"]) {
  inline-size: min(100%, 68rem);
  margin-inline: auto;
}
.catalog-redesign-workspaces .workspace-shell[data-workspace-frame="journal"] .workspace-heading {
  border-inline-start-width: 1px;
  border-radius: 1.2rem;
}
.catalog-redesign-workspaces .workspace-shell:is([data-workspace-frame="escalation"], [data-workspace-frame="exception"],
  [data-workspace-frame="risk"], [data-workspace-frame="gate"], [data-workspace-frame="contingency"])
  .workspace-heading {
  border-block-end: 0;
  border-inline-start: .35rem solid var(--workspace-accent);
  padding-inline-start: clamp(.9rem, 3cqi, 2rem);
}
.catalog-redesign-workspaces .workspace-shell[data-workspace-frame="terminal"] .workspace-heading:lang(en) h1 {
  font-family: var(--workspace-mono);
  font-weight: 700;
}
.catalog-redesign-workspaces [data-workspace-frame="brief"] [data-workspace-role="directive"] > section {
  padding: clamp(1rem, 3.8cqi, 2.3rem);
  border-inline-start: .25rem solid var(--workspace-accent);
  background: var(--workspace-tinted);
}
.catalog-redesign-workspaces [data-workspace-frame="runbook"] [data-workspace-role="procedure"] > section {
  border-inline: 0;
  border-radius: 0;
  background: transparent;
}
.catalog-redesign-workspaces [data-workspace-frame="changeover"] [data-workspace-role="maintenance"] > section {
  padding: clamp(1rem, 2.4cqi, 1.75rem);
  background: var(--color-muted);
  color: var(--color-muted-foreground);
}

.catalog-redesign-workspaces .workspace-panel:is([data-workspace-role="signals"], [data-workspace-role="stage-counts"],
  [data-workspace-role="totals"], [data-workspace-role="status-totals"], [data-workspace-role="shift-totals"],
  [data-workspace-role="quiet-totals"]) > section {
  border: 0;
  padding-inline: 0;
  background: transparent;
  color: var(--color-foreground);
}
.catalog-redesign-workspaces .workspace-panel:is([data-workspace-role="signals"], [data-workspace-role="stage-counts"],
  [data-workspace-role="totals"], [data-workspace-role="status-totals"], [data-workspace-role="shift-totals"],
  [data-workspace-role="quiet-totals"]) .catalog-grid {
  border: 1px solid var(--workspace-line);
  gap: 1px;
  border-radius: .65rem;
  overflow: hidden;
}
.catalog-redesign-workspaces .workspace-panel:is([data-workspace-role="signals"], [data-workspace-role="stage-counts"],
  [data-workspace-role="totals"], [data-workspace-role="status-totals"], [data-workspace-role="shift-totals"],
  [data-workspace-role="quiet-totals"]) .catalog-stat {
  border: 0;
  border-radius: 0;
  padding: clamp(.85rem, 2.3cqi, 1.45rem);
  background: var(--color-card);
  color: var(--color-card-foreground);
  box-shadow: 0 0 0 1px var(--workspace-line);
}
@container workspace (inline-size < 33rem) {
  .catalog-redesign-workspaces .workspace-panel [data-section-kind="stats"] .catalog-stat:last-child:nth-child(odd) {
    grid-column: 1 / -1;
  }
}
.catalog-redesign-workspaces .workspace-panel[data-workspace-role="signals"] .catalog-stat:first-child {
  background: var(--workspace-tinted);
}
.catalog-redesign-workspaces .workspace-panel[data-workspace-role="signals"] .catalog-stat {
  border-block-start: .2rem solid var(--workspace-accent);
}
.catalog-redesign-workspaces .workspace-panel[data-workspace-role="stage-counts"] .catalog-stat {
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  min-block-size: 6.2rem;
}
.catalog-redesign-workspaces .workspace-panel[data-workspace-role="status-totals"] .catalog-stat {
  display: grid;
  align-content: start;
  grid-template-rows: auto 1fr;
}
.catalog-redesign-workspaces .workspace-panel[data-workspace-role="status-totals"] .catalog-stat dd {
  font-size: clamp(1.12rem, 2.6cqi, 1.8rem);
}
.catalog-redesign-workspaces .workspace-panel[data-workspace-role="quiet-totals"] .catalog-grid {
  grid-template-columns: 1fr;
}
.catalog-redesign-workspaces .workspace-panel[data-workspace-role="quiet-totals"] .catalog-stat {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  align-items: baseline;
  gap: .75rem;
}
.catalog-redesign-workspaces .workspace-panel[data-workspace-role="quiet-totals"] .catalog-stat dd {
  margin: 0;
  font-size: 1.35rem;
}
.catalog-redesign-workspaces .workspace-panel[data-workspace-role="shift-totals"] .catalog-stat {
  background: var(--color-muted);
  color: var(--color-muted-foreground);
}

.catalog-redesign-workspaces .workspace-panel:is([data-workspace-role="ledger"], [data-workspace-role="queue"],
  [data-workspace-role="dispatch-table"], [data-workspace-role="pipeline-table"], [data-workspace-role="risk-table"],
  [data-workspace-role="inventory-table"]) > section {
  padding-inline: 0;
  background: transparent;
  color: var(--color-foreground);
  border: 0;
  border-radius: 0;
}
.catalog-redesign-workspaces .workspace-panel:is([data-workspace-role="ledger"], [data-workspace-role="queue"],
  [data-workspace-role="dispatch-table"], [data-workspace-role="pipeline-table"], [data-workspace-role="risk-table"],
  [data-workspace-role="inventory-table"]) .catalog-table {
  background: var(--color-card);
  color: var(--color-card-foreground);
}
.catalog-redesign-workspaces .workspace-panel:is([data-workspace-role="queue"], [data-workspace-role="dispatch-table"],
  [data-workspace-role="pipeline-table"], [data-workspace-role="risk-table"], [data-workspace-role="inventory-table"])
  table { min-inline-size: 32rem; }
.catalog-redesign-workspaces .workspace-panel:is([data-workspace-role="dispatch-table"], [data-workspace-role="risk-table"])
  thead {
  background: var(--color-primary);
  color: var(--color-on-primary);
}
.catalog-redesign-workspaces .workspace-panel[data-workspace-role="ledger"] .catalog-table {
  border: 0;
  border-block: 2px solid var(--workspace-line);
  border-radius: 0;
}
.catalog-redesign-workspaces .workspace-panel[data-workspace-role="ledger"] :is(th, td) {
  padding-inline: clamp(.6rem, 1.85cqi, 1.4rem);
}
.catalog-redesign-workspaces .workspace-panel[data-workspace-role="ledger"] :is(th, td):last-child {
  text-align: end;
}
.catalog-redesign-workspaces .workspace-panel[data-workspace-role="risk-table"] tbody th {
  border-inline-start: .2rem solid var(--workspace-accent);
}
.catalog-redesign-workspaces .workspace-panel[data-workspace-role="service-table"] tbody tr > :last-child {
  font-weight: 680;
}

.catalog-redesign-workspaces .workspace-panel:is([data-workspace-role="people"], [data-workspace-role="offers"],
  [data-workspace-role="evidence"], [data-workspace-role="alternatives"]) .catalog-card {
  padding: clamp(.85rem, 2.5cqi, 1.4rem);
  border: 1px solid var(--workspace-line);
}
.catalog-redesign-workspaces .workspace-panel:is([data-workspace-role="people"], [data-workspace-role="offers"],
  [data-workspace-role="evidence"]) > section {
  padding-inline: 0;
  border: 0;
  border-radius: 0;
  background: transparent;
  color: var(--color-foreground);
}
.catalog-redesign-workspaces .workspace-panel[data-workspace-role="people"] .catalog-grid {
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 14rem), 1fr));
}
.catalog-redesign-workspaces .workspace-panel[data-workspace-role="people"] .catalog-card {
  min-block-size: 8.2rem;
  background: var(--workspace-tinted);
}
.catalog-redesign-workspaces .workspace-panel[data-workspace-role="people"] .catalog-card h3 {
  font-size: clamp(1.1rem, 2.2cqi, 1.55rem);
}
.catalog-redesign-workspaces .workspace-panel[data-workspace-role="offers"] .catalog-grid {
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 13rem), 1fr));
}
.catalog-redesign-workspaces .workspace-panel[data-workspace-role="offers"] .catalog-card {
  display: grid;
  gap: .6rem;
  align-content: start;
  border-block-start: .25rem solid var(--workspace-accent);
}
.catalog-redesign-workspaces .workspace-panel[data-workspace-role="offers"] .catalog-price {
  margin: 0;
  font-size: clamp(1.55rem, 4cqi, 2.8rem);
}
.catalog-redesign-workspaces .workspace-panel[data-workspace-role="evidence"] .catalog-grid {
  grid-template-columns: minmax(0, 1fr);
  gap: 0;
  border-block-start: 1px solid var(--workspace-line);
}
.catalog-redesign-workspaces .workspace-panel[data-workspace-role="evidence"] .catalog-card {
  padding-inline: 0;
  border: 0;
  border-block-end: 1px solid var(--workspace-line);
  border-radius: 0;
  background: transparent;
  color: inherit;
}
.catalog-redesign-workspaces .workspace-panel[data-workspace-role="alternatives"] .catalog-card {
  background: var(--workspace-tinted);
}

.catalog-redesign-workspaces .workspace-panel:is([data-workspace-role="priority"], [data-workspace-role="verdict"],
  [data-workspace-role="directive"], [data-workspace-role="contact"]) .catalog-card {
  padding: .1rem 0 .75rem;
  border: 0;
  border-radius: 0;
  background: transparent;
  color: inherit;
}
.catalog-redesign-workspaces .workspace-panel:is([data-workspace-role="priority"], [data-workspace-role="directive"])
  > section { border-inline-start: .3rem solid var(--workspace-accent); }
.catalog-redesign-workspaces .workspace-panel:is([data-workspace-role="priority"], [data-workspace-role="contact"])
  > section {
  background: var(--workspace-tinted);
  color: var(--color-card-foreground);
}
.catalog-redesign-workspaces .workspace-panel[data-workspace-role="verdict"] > section {
  background: var(--color-primary);
  color: var(--color-on-primary);
  border-color: transparent;
  --ui-focus: var(--color-on-primary);
}
.catalog-redesign-workspaces .workspace-panel[data-workspace-role="verdict"] h2 {
  font-size: clamp(1.35rem, 3.2cqi, 2rem);
}
.catalog-redesign-workspaces .workspace-panel[data-workspace-role="contact"] .catalog-card {
  padding-block-end: 0;
}
.catalog-redesign-workspaces .workspace-panel:is([data-workspace-role="metadata"], [data-workspace-role="period"],
  [data-workspace-role="tracking-reference"], [data-workspace-role="maintenance"], [data-workspace-role="meeting"])
  > section {
  background: var(--color-muted);
  color: var(--color-muted-foreground);
}
.catalog-redesign-workspaces .workspace-panel:is([data-workspace-role="meeting"], [data-workspace-role="metadata"],
  [data-workspace-role="period"], [data-workspace-role="tracking-reference"], [data-workspace-role="maintenance"])
  .catalog-facts > div { border-color: color-mix(in srgb, var(--color-muted) 74%, var(--color-muted-foreground)); }
.catalog-redesign-workspaces .workspace-panel[data-workspace-role="tracking-reference"] .catalog-facts,
.catalog-redesign-workspaces .workspace-shell[data-workspace-frame="terminal"] :is(.catalog-timeline > li > p:first-child,
  .catalog-table tbody th) {
  font-family: var(--workspace-mono);
  font-size: .875rem;
}
.catalog-redesign-workspaces .workspace-panel[data-workspace-role="projection"] > section {
  border-block-start: .3rem solid var(--workspace-accent);
  background: var(--workspace-tinted);
}
.catalog-redesign-workspaces .workspace-panel[data-workspace-role="receipt"] > section {
  border-block-start: .3rem solid var(--workspace-accent);
  padding: clamp(1.1rem, 4cqi, 2.1rem);
}
.catalog-redesign-workspaces .workspace-panel[data-workspace-role="receipt"] .catalog-order > div:last-child {
  margin-block-start: .65rem;
  padding: .9rem .55rem;
  border: 0;
  background: var(--workspace-tinted);
  color: var(--color-card-foreground);
}
.catalog-redesign-workspaces .workspace-panel[data-workspace-role="receipt"] .catalog-order dd {
  font-variant-numeric: tabular-nums;
  font-weight: 640;
}
.catalog-redesign-workspaces .workspace-panel[data-workspace-role="decisions"] > section {
  border-block-start: .3rem solid var(--workspace-accent);
}
.catalog-redesign-workspaces .workspace-panel:is([data-workspace-role="disclosures"], [data-workspace-role="handoffs"],
  [data-workspace-role="checks"], [data-workspace-role="constraints"], [data-workspace-role="variance"],
  [data-workspace-role="directory-links"]) > section {
  border: 0;
  border-block-start: 1px solid var(--workspace-line);
  border-radius: 0;
  padding-inline: 0;
  background: transparent;
  color: var(--color-foreground);
}
.catalog-redesign-workspaces .workspace-panel[data-workspace-role="procedure"] > section {
  border-block-start: .3rem solid var(--workspace-accent);
}
.catalog-redesign-workspaces .workspace-panel[data-workspace-role="procedure"] [data-section-kind="steps"] li {
  padding-block: .92rem;
}
.catalog-redesign-workspaces .workspace-panel[data-workspace-role="checklist"] li::marker {
  font-size: 1.05em;
}
.catalog-redesign-workspaces .workspace-panel:is([data-workspace-role="intake"], [data-workspace-role="worksheet"])
  > section { border-block-start: .3rem solid var(--workspace-accent); }
.catalog-redesign-workspaces .workspace-panel:is([data-workspace-role="intake"], [data-workspace-role="worksheet"])
  .catalog-field-group { column-gap: 1rem; }
.catalog-redesign-workspaces .workspace-panel[data-workspace-role="prompts"] > section {
  background: var(--workspace-tinted);
}

.catalog-redesign-workspaces .workspace-panel .catalog-timeline li {
  position: relative;
  border-color: var(--workspace-line);
  margin-inline-start: .35rem;
  padding: .2rem 0 .95rem 0;
  padding-inline-start: 1.05rem;
}
.catalog-redesign-workspaces .workspace-panel .catalog-timeline li:last-child { padding-block-end: 0; }
.catalog-redesign-workspaces .workspace-panel .catalog-timeline li::before {
  content: "";
  position: absolute;
  inline-size: .6rem;
  block-size: .6rem;
  inset-inline-start: -.365rem;
  inset-block-start: .65rem;
  border-radius: 50%;
  background: var(--workspace-accent);
  box-shadow: 0 0 0 .18rem var(--color-card);
}
.catalog-redesign-workspaces .workspace-panel .catalog-timeline li > p:first-child {
  font-size: .84rem;
  font-variant-numeric: tabular-nums;
  font-weight: 670;
  margin-block: 0 .24rem;
}
.catalog-redesign-workspaces .workspace-panel .catalog-timeline h3 { margin: 0; }
.catalog-redesign-workspaces .workspace-panel .catalog-timeline li > p:last-child { margin-block: .28rem 0; }
.catalog-redesign-workspaces .workspace-panel:is([data-workspace-role="incident-log"], [data-workspace-role="dispatch-log"])
  > section {
  background: var(--workspace-tinted);
  color: var(--color-card-foreground);
}
.catalog-redesign-workspaces .workspace-panel:is([data-workspace-role="history"], [data-workspace-role="journal"],
  [data-workspace-role="shift-log"], [data-workspace-role="track"]) > section {
  border: 0;
  padding-inline: 0;
  background: transparent;
  color: var(--color-foreground);
}
.catalog-redesign-workspaces .workspace-panel[data-workspace-role="track"] .catalog-timeline li {
  padding-block-end: 1.35rem;
  border-color: var(--workspace-accent);
}
.catalog-redesign-workspaces .workspace-panel[data-workspace-role="journal"] .catalog-timeline li h3 {
  font-size: clamp(1.05rem, 2.1cqi, 1.35rem);
}
.catalog-redesign-workspaces .workspace-panel[data-workspace-role="journal-entry"] > section {
  background: var(--workspace-tinted);
}

@container workspace-table (inline-size < 34rem) {
  .catalog-redesign-workspaces .workspace-panel .catalog-table-hint { display: block; }
}
@container workspace (inline-size >= 44rem) {
  .catalog-redesign-workspaces .workspace-heading {
    grid-template-columns: minmax(0, 1fr) fit-content(16rem);
  }
  .catalog-redesign-workspaces .workspace-action { justify-self: end; }
  .catalog-redesign-workspaces .workspace-board {
    grid-template-columns: repeat(12, minmax(0, 1fr));
    column-gap: clamp(.65rem, 1.55cqi, 1.2rem);
  }
  .catalog-redesign-workspaces .workspace-span-4 { grid-column: span 4; }
  .catalog-redesign-workspaces .workspace-span-5 { grid-column: span 5; }
  .catalog-redesign-workspaces .workspace-span-7 { grid-column: span 7; }
  .catalog-redesign-workspaces .workspace-span-8 { grid-column: span 8; }
  .catalog-redesign-workspaces .workspace-span-12 { grid-column: 1 / -1; }
  .catalog-redesign-workspaces .workspace-panel .catalog-field-group {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
  .catalog-redesign-workspaces .workspace-span-12:is([data-workspace-role="roadmap"], [data-workspace-role="milestones"])
    .catalog-timeline {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(min(100%, 12rem), 1fr));
    gap: .9rem;
  }
  .catalog-redesign-workspaces .workspace-span-12:is([data-workspace-role="roadmap"], [data-workspace-role="milestones"])
    .catalog-timeline li {
    margin: 0;
    padding: 1rem 0 0;
    border: 0;
    border-block-start: 2px solid var(--workspace-line);
  }
  .catalog-redesign-workspaces .workspace-span-12:is([data-workspace-role="roadmap"], [data-workspace-role="milestones"])
    .catalog-timeline li::before {
    inset-inline-start: .1rem;
    inset-block-start: -.375rem;
  }
  .catalog-redesign-workspaces .workspace-span-12:is([data-workspace-role="period"], [data-workspace-role="metadata"])
    .catalog-facts {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(min(100%, 12rem), 1fr));
    gap: .8rem 1.4rem;
  }
  .catalog-redesign-workspaces .workspace-span-12:is([data-workspace-role="period"], [data-workspace-role="metadata"])
    .catalog-facts > div {
    display: block;
    border: 0;
    border-inline-start: 1px solid var(--workspace-line);
    padding: .35rem 0;
    padding-inline-start: .85rem;
  }
  .catalog-redesign-workspaces .workspace-span-12:is([data-workspace-role="period"], [data-workspace-role="metadata"])
    .catalog-facts dd {
    margin-block-start: .2rem;
    text-align: start;
  }
}
@media print {
  .catalog-redesign-workspaces .workspace-action,
  .catalog-redesign-workspaces .workspace-shell > .catalog-nav,
  .catalog-redesign-workspaces .catalog-table-hint { display: none; }
  .catalog-redesign-workspaces .workspace-panel { break-inside: avoid; }
}
"""


DASHBOARD_CSS = """
.m3-dashboard.dashboard-redesign {
  --dashboard-line: color-mix(in srgb, var(--color-border) 80%, var(--color-foreground));
  --dashboard-tint: color-mix(in srgb, var(--color-card) 91%, var(--color-primary));
  --dashboard-gap: var(--presentation-gap, clamp(1rem, 2.5vw, 1.55rem));
  inline-size: min(80rem, calc(100% - clamp(1.5rem, 5vw, 5rem)));
  grid-template-columns: minmax(0, 1fr);
  gap: var(--dashboard-gap);
  padding-block: clamp(1rem, 3.5vw, 2.5rem) 3.25rem;
}
.dashboard-redesign .dashboard-nav {
  flex-flow: row wrap;
  gap: .35rem;
  padding: .4rem;
  border-color: var(--dashboard-line);
  border-radius: .7rem;
  min-inline-size: 0;
}
.dashboard-redesign .dashboard-nav a {
  padding: .55rem .85rem;
  border-radius: .35rem;
  text-decoration: none;
  font-weight: 650;
  overflow-wrap: anywhere;
}
.dashboard-redesign .dashboard-nav a:hover {
  background: var(--dashboard-tint);
  text-decoration: underline;
  text-underline-offset: .18em;
}
.dashboard-redesign .dashboard-nav a:first-child {
  background: var(--dashboard-tint);
}
.dashboard-redesign .dashboard-content {
  display: grid;
  container: dashboard-content / inline-size;
  grid-template-columns: minmax(0, 1fr);
  align-items: start;
  gap: var(--dashboard-gap);
}
.dashboard-redesign .dashboard-heading {
  display: grid;
  gap: .75rem;
  justify-items: start;
  inline-size: 100%;
  margin: 0;
  padding: clamp(1.25rem, 4cqi, 2.9rem);
  border: 0;
  border-radius: .85rem;
  background: var(--color-primary);
  color: var(--color-on-primary);
}
.dashboard-redesign .dashboard-heading h1 {
  max-inline-size: 24ch;
  margin: 0;
  font-size: clamp(2rem, 5.2cqi, 3.6rem);
  font-weight: 700;
  line-height: 1.02;
  text-wrap: balance;
}
.dashboard-redesign .dashboard-heading:dir(ltr) h1 { letter-spacing: -.045em; }
.dashboard-redesign .dashboard-heading p {
  max-inline-size: 62ch;
  margin: 0;
  white-space: pre-wrap;
}
.dashboard-redesign .dashboard-heading .btn-primary {
  display: inline-flex;
  align-items: center;
  min-block-size: 44px;
  padding: .6rem 1rem;
  margin-block-start: .35rem;
  border: 1px solid var(--color-on-primary);
  border-radius: .45rem;
  background: var(--color-on-primary);
  color: var(--color-primary);
  font-weight: 680;
  --color-ring: var(--color-on-primary);
}
.dashboard-redesign .dashboard-heading .btn-primary:hover {
  text-decoration: underline;
  text-underline-offset: .18em;
}
.dashboard-redesign .dashboard-kpis {
  display: flex;
  flex-wrap: wrap;
  gap: 1px;
  margin: 0;
  border: 1px solid var(--dashboard-line);
  border-block-start: .22rem solid var(--color-primary);
  border-radius: .75rem;
  background: var(--dashboard-line);
  overflow: hidden;
}
.dashboard-redesign .dashboard-kpis:empty { display: none; }
.dashboard-redesign .dashboard-kpi {
  flex: 1 1 min(100%, 10rem);
  min-inline-size: 0;
  gap: .5rem;
  padding: clamp(.95rem, 3cqi, 1.65rem);
  border: 0;
  border-radius: 0;
}
.dashboard-redesign .dashboard-kpi:first-child { background: var(--dashboard-tint); }
.dashboard-redesign .dashboard-kpi dt {
  font-weight: 650;
  line-height: 1.3;
}
.dashboard-redesign .dashboard-kpi dd {
  font-size: clamp(1.65rem, 4.5cqi, 3.05rem);
  line-height: 1.05;
}
.dashboard-redesign .dashboard-kpi:dir(ltr) dd { letter-spacing: -.03em; }
.dashboard-redesign .dashboard-kpi .metric-missing { letter-spacing: normal; }
.dashboard-redesign .dashboard-attention,
.dashboard-redesign .dashboard-reports {
  min-inline-size: 0;
  margin: 0;
  padding: var(--presentation-panel-padding, clamp(1rem, 2.6cqi, 1.45rem));
  border-color: var(--dashboard-line);
  border-radius: .75rem;
}
.dashboard-redesign .dashboard-attention {
  border-inline-start: .22rem solid var(--color-primary);
  background: var(--dashboard-tint);
}
.dashboard-redesign :is(.dashboard-attention, .dashboard-reports) h2 {
  margin-block-end: .45rem;
  font-size: clamp(1.2rem, 2.65cqi, 1.65rem);
}
.dashboard-redesign .dashboard-attention ul { gap: .65rem; }
.dashboard-redesign .dashboard-attention li {
  padding-block: .35rem .65rem;
  border-block-start: 1px solid var(--dashboard-line);
}
.dashboard-redesign .dashboard-attention li > p { white-space: pre-wrap; }
.dashboard-redesign .dashboard-attention li > a { margin-block: 0; }
.dashboard-redesign .dashboard-table-region {
  border: 1px solid var(--dashboard-line);
  border-radius: .4rem;
}
.dashboard-redesign .dashboard-table {
  line-height: 1.4;
  font-size: .95rem;
}
.dashboard-redesign .dashboard-table thead {
  background: var(--color-muted);
  color: var(--color-muted-foreground);
}
.dashboard-redesign .dashboard-table :is(th, td) {
  padding: .75rem .85rem;
  border-color: var(--dashboard-line);
  vertical-align: top;
}
.dashboard-redesign .dashboard-table tbody tr:nth-child(even) {
  background: color-mix(in srgb, var(--color-card) 58%, var(--color-background));
}
.dashboard-redesign .dashboard-table tbody tr:last-child > * { border-block-end: 0; }
.dashboard-redesign .dashboard-table td[data-empty-state] {
  padding-block: 1.25rem;
  text-align: center;
}
@media (min-width: 55rem) {
  .m3-dashboard.dashboard-redesign:not(.m3-dashboard--no-sidebar) {
    grid-template-columns: minmax(8rem, 1fr) minmax(0, 5.25fr);
  }
  .dashboard-redesign .dashboard-nav {
    flex-direction: column;
    gap: .25rem;
  }
}
@container dashboard-content (inline-size >= 51rem) {
  .dashboard-redesign .dashboard-content:has(.dashboard-attention) {
    grid-template-columns: minmax(0, 1fr) minmax(0, 2.25fr);
  }
  .dashboard-redesign .dashboard-content:has(.dashboard-attention) > :is(.dashboard-heading, .dashboard-kpis, .template-presets) {
    grid-column: 1 / -1;
  }
}
@media print {
  .dashboard-redesign .dashboard-nav,
  .dashboard-redesign .dashboard-heading .btn-primary,
  .dashboard-redesign .dashboard-table-hint { display: none; }
  .m3-dashboard.dashboard-redesign { display: block; }
}
"""
