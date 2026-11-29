"""Task-specific operation, reporting, and implementation layouts."""

# The mapping is explicit because the same section kinds serve different jobs.
_WORKFLOW_GROUPS = (
    ("operations-metrics", """
        work-project-overview
        environment-energy-inventory
        manufacturing-shift-handover
        team-developer-owner-update
        agent-progress-checkpoint
        dev-dashboard-sprint-health
        dev-dashboard-workstream-health
    """),
    ("operations-queue", """
        work-issue-triage
        manufacturing-material-kit
        logistics-dispatch-board
        logistics-inventory-count
        dev-dashboard-review-flow
        engineering-debt-register
        delivery-risk-register
        delivery-dependency-board
    """),
    ("operations-decision", """
        manufacturing-capacity-brief
        team-product-decision-request
        agent-owner-escalation
        dev-report-scope-change
        engineering-architecture-decision
        quality-post-incident-review
        quality-release-gate
        delivery-dependency-escalation
        delivery-scope-impact
        delivery-release-readiness
        delivery-rollback-decision
    """),
    ("operations-timeline", """
        work-release-plan
        research-field-log
        environment-habitat-observations
        logistics-shipment-trace
        logistics-delivery-exception
        dev-dashboard-release-train
        quality-incident-timeline
        delivery-milestone-contingency
        delivery-change-calendar
    """),
    ("operations-runbook", """
        research-method-protocol
        environment-restoration-plan
        environment-compost-guide
        manufacturing-changeover
        engineering-codebase-onboarding
        engineering-migration-runbook
        engineering-ci-triage
        quality-defect-report
        delivery-mitigation-plan
        delivery-rollout-runbook
    """),
    ("operations-handoff", """
        work-meeting-notes
        team-implementation-handoff
        team-owner-weekly-digest
        team-decision-meeting-followup
        agent-task-brief
        agent-to-developer-handoff
        engineering-implementation-brief
        delivery-receipt
    """),
    ("operations-evidence", """
        research-paper
        research-dataset
        environment-watershed-report
        manufacturing-quality-review
        agent-independent-review-findings
        dev-dashboard-delivery-forecast
        dev-report-evidence-index
        dev-report-effort-budget
        dev-report-backlog-reconciliation
        engineering-code-review
        quality-test-plan
        quality-regression-evidence
        delivery-product-acceptance
    """),
    ("operations-retrospective", """
        dev-report-cycle-retro
    """),
    ("operations-directory", """
        work-team-directory
        research-lab-profile
        dev-dashboard-service-ownership
    """),
    ("operations-review", """
        research-review-intake
        manufacturing-tool-service
        logistics-inbound-appointments
        team-scope-clarification
        team-stakeholder-signoff
        agent-patch-review-request
    """),
)
WORKFLOWS = {
    key: profile
    for profile, keys in _WORKFLOW_GROUPS
    for key in keys.split()
}


STYLE = """
.catalog-workflow[data-template-workflow^="operations-"] {
  container-type: inline-size;
  container-name: operations;
  grid-template-columns: minmax(0, 1fr);
  min-inline-size: 0;
  gap: clamp(1rem, 2.5vw, 1.65rem);
}
.catalog-workflow > .operations-heading {
  display: flex;
  align-items: end;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: .5rem 1.5rem;
  margin: 0;
  padding-block-end: .75rem;
  border-block-end: 1px solid var(--color-border);
}
.catalog-workflow > .operations-heading > div { min-inline-size: 0; max-inline-size: 100%; }
.catalog-workflow > .operations-heading h1 {
  overflow-wrap: anywhere;
  max-inline-size: 33ch;
  font-size: clamp(1.6rem, 3vw, 2.65rem);
}
.operations-heading p { margin-block: .4rem 0; }
.operations-jump {
  display: inline-flex;
  align-items: center;
  min-inline-size: 44px;
  max-inline-size: 100%;
  min-block-size: 44px;
  overflow-wrap: anywhere;
  color: var(--color-foreground);
  font-weight: 600;
  text-underline-offset: .18em;
}
.operations-columns,
.operations-flow,
.operations-rail,
.operations-evidence-body,
.operations-log-entries {
  display: grid;
  align-content: start;
  min-inline-size: 0;
  gap: 1rem;
}
.catalog-workflow :is(.operations-columns, .operations-flow) > *,
.catalog-workflow :is(.operations-evidence-body, .operations-log-entries) > * {
  min-inline-size: 0;
}
.catalog-workflow > .catalog-nav { gap: 0 .65rem; }
.catalog-workflow > .catalog-nav a {
  padding-inline: .25rem;
  text-underline-offset: .15em;
}
.catalog-workflow [class^="operations-"] :is(p, dd, blockquote) { white-space: pre-wrap; }

.catalog-workflow .operations-metrics-band {
  padding: clamp(.8rem, 2.5vw, 1.35rem);
  border: 1px solid var(--color-border);
  border-radius: .8rem;
  background: var(--color-muted);
  color: var(--color-muted-foreground);
}
.catalog-workflow .operations-metrics-band > section {
  padding: 0;
  border: 0;
  background: transparent;
  color: inherit;
}
.catalog-workflow .operations-metrics-band .catalog-stat {
  border-block-start: 3px solid var(--color-primary);
  background: var(--color-card);
  color: var(--color-card-foreground);
}
.operations-metrics-band .catalog-stat dd { font-variant-numeric: tabular-nums; }

.catalog-workflow .operations-queue-surface > section {
  padding-inline: .8rem;
}
.catalog-workflow .operations-queue-surface thead {
  background: var(--color-muted);
  color: var(--color-muted-foreground);
}
.catalog-workflow .operations-queue-surface th[scope="col"] { white-space: nowrap; }
.catalog-workflow .operations-queue-columns .operations-rail > section {
  border-inline-start: 3px solid var(--color-border);
}

.catalog-workflow[data-template-workflow="operations-decision"] > .operations-heading {
  border-block-end: 2px solid var(--color-foreground);
}
.catalog-workflow .operations-decision-main > [data-section-kind="callout"] {
  padding: 0;
}
.catalog-workflow .operations-decision-main > [data-section-kind="callout"] h2 {
  padding: .8rem clamp(.85rem, 3vw, 1.5rem);
  border-start-start-radius: .55rem;
  border-start-end-radius: .55rem;
  background: var(--color-primary);
  color: var(--color-on-primary);
}
.catalog-workflow .operations-decision-main > [data-section-kind="callout"] .catalog-grid {
  padding: clamp(.85rem, 3vw, 1.5rem);
  margin: 0;
}
.catalog-workflow .operations-decision-columns .operations-rail > section {
  border-inline-start: 3px solid var(--color-primary);
}

.catalog-workflow .operations-log-entries > [data-section-kind="timeline"] {
  padding-inline-start: 0;
  border: 0;
  background: transparent;
  color: var(--color-foreground);
}
.catalog-workflow .operations-log-entries .catalog-timeline { margin-block-end: 0; }
.catalog-workflow .operations-log-entries .catalog-timeline li {
  position: relative;
  margin-inline-start: .55rem;
  padding-inline-start: 1.25rem;
}
.catalog-workflow .operations-log-entries .catalog-timeline li::before {
  content: "";
  position: absolute;
  inset-inline-start: -.33rem;
  inset-block-start: .85rem;
  inline-size: .55rem;
  block-size: .55rem;
  border-radius: 50%;
  background: var(--color-primary);
}
.operations-log-entries .catalog-timeline li > p:first-child {
  font-weight: 600;
  font-variant-numeric: tabular-nums;
}

.catalog-workflow .operations-sequence > [data-section-kind="steps"] {
  border-block-start: 3px solid var(--color-primary);
}
.catalog-workflow .operations-sequence ol {
  display: grid;
  gap: .7rem;
  padding-inline-start: 1.5rem;
}
.catalog-workflow .operations-sequence ol > li {
  padding-block: .55rem;
  border-block-end: 1px solid var(--color-border);
}
.catalog-workflow .operations-sequence ol > li::marker { font-weight: 700; }
.catalog-workflow .operations-sequence ol > li > p { margin-block: .25rem 0; }
.catalog-workflow .operations-runbook-columns .operations-rail > [data-section-kind="callout"] {
  border-inline-start: 3px solid var(--color-primary);
}

.catalog-workflow[data-template-workflow="operations-handoff"] {
  max-inline-size: 60rem;
}
.catalog-workflow[data-template-workflow="operations-handoff"] > .operations-heading {
  padding: 1rem clamp(.8rem, 3vw, 1.5rem);
  border: 0;
  border-inline-start: .3rem solid var(--color-primary);
  background: var(--color-muted);
  color: var(--color-muted-foreground);
}
.catalog-workflow[data-template-workflow="operations-handoff"] .operations-jump { color: inherit; }
.catalog-workflow .operations-handoff-packet > section {
  padding-inline: 0;
  border: 0;
  border-block-end: 1px solid var(--color-border);
  border-radius: 0;
  background: transparent;
  color: var(--color-foreground);
}
.catalog-workflow .operations-handoff-packet > [data-section-kind="facts"] .catalog-facts {
  max-inline-size: 42rem;
}

.catalog-workflow .operations-evidence-body > section {
  padding-inline: 0;
  border: 0;
  border-block-end: 1px solid var(--color-border);
  border-radius: 0;
  background: transparent;
  color: var(--color-foreground);
}
.catalog-workflow .operations-evidence-body :is(th, td) { font-variant-numeric: tabular-nums; }
.catalog-workflow .operations-evidence-appendix {
  padding-block-start: .35rem;
  border-block-start: 2px solid var(--color-border);
}

.catalog-workflow[data-template-workflow="operations-retrospective"] {
  max-inline-size: 55rem;
}
.catalog-workflow[data-template-workflow="operations-retrospective"] > .operations-heading {
  display: grid;
  border-block-end: 2px solid var(--color-foreground);
}
.catalog-workflow[data-template-workflow="operations-retrospective"] .operations-jump {
  justify-self: start;
}
.catalog-workflow .operations-retrospective-reading > section {
  padding-inline: 0;
  border: 0;
  border-block-end: 1px solid var(--color-border);
  border-radius: 0;
  background: transparent;
  color: var(--color-foreground);
}
.catalog-workflow .operations-retrospective-reading .catalog-stat {
  padding-block: .25rem;
  border: 0;
  border-inline-start: 2px solid var(--color-border);
  border-radius: 0;
}
.catalog-workflow .operations-retrospective-reading blockquote {
  border-inline-start-color: var(--color-primary);
}

.catalog-workflow[data-template-workflow="operations-directory"] > .operations-heading {
  padding-block: clamp(1rem, 5vw, 2.5rem);
}
.catalog-workflow .operations-directory-list > section {
  padding-inline: 0;
  border: 0;
  background: transparent;
  color: var(--color-foreground);
}
.catalog-workflow .operations-directory-list .catalog-grid {
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 15rem), 1fr));
}
.catalog-workflow .operations-directory-list .catalog-card {
  border-block-start: 3px solid var(--color-primary);
  background: var(--color-card);
  color: var(--color-card-foreground);
}

.catalog-workflow .operations-review-form > section {
  border-block-start: 3px solid var(--color-primary);
  background: var(--color-card);
  color: var(--color-card-foreground);
}
@container operations (min-width: 45rem) {
  .operations-columns--paired {
    grid-template-columns: minmax(0, 2fr) minmax(0, 1fr);
    align-items: start;
  }
  .operations-review-columns.operations-columns--paired,
  .operations-decision-columns.operations-columns--paired {
    grid-template-columns: minmax(0, 1.4fr) minmax(0, 1fr);
  }
  .operations-evidence-appendix,
  .operations-directory-details {
    grid-template-columns: repeat(2, minmax(0, 1fr));
    align-items: start;
  }
}
"""


def _region(class_name, markup):
    if not markup:
        return ""
    return f'<div class="{class_name}">{markup}</div>'


def _columns(class_name, primary, supporting):
    paired = " operations-columns--paired" if supporting else ""
    return _region(f"operations-columns {class_name}{paired}", primary + supporting)


def _remaining_markup(sections):
    return "".join(markup for _, _, markup in sections)


def _take(sections, *kinds):
    for i, (section, _, markup) in enumerate(sections):
        if section.kind in kinds:
            sections.pop(i)
            return markup
    return ""


def render(profile, *, title, description, action, sections, rtl, navigation):
    """Emphasize the next action without changing authored data or stable anchors."""
    (primary, target, markup), *remaining = sections
    header = f"""<header class="operations-heading">
    <div><h1>{title}</h1><p>{description}</p></div>
    <a class="operations-jump" href="#{target}">{action}</a>
  </header>"""
    if profile == "operations-metrics":
        stats = markup if primary.kind == "stats" else _take(remaining, "stats")
        surface = "" if primary.kind == "stats" else markup
        body = _region("operations-metrics-band", stats) + _region(
            "operations-flow operations-metrics-details", surface + _remaining_markup(remaining)
        )
    elif profile == "operations-queue":
        rail = _region("operations-rail", _take(remaining, "callout", "stats", "facts"))
        body = _columns("operations-queue-columns", _region("operations-queue-surface", markup), rail)
        body += _region("operations-flow", _remaining_markup(remaining))
    elif profile == "operations-decision":
        context = _take(remaining, "callout") or _take(remaining, "facts", "cards")
        rail = _region("operations-rail", context)
        decision = _region("operations-decision-main", markup)
        if primary.kind == "callout":
            comparison = _region("operations-queue-surface", _take(remaining, "table", "cards"))
            support = _columns("operations-decision-columns", comparison, rail) if comparison else rail
            body = decision + support
        else:
            body = _columns("operations-decision-columns", decision, rail)
        body += _region("operations-flow", _remaining_markup(remaining))
    elif profile == "operations-timeline":
        context = _region("operations-rail", _take(remaining, "facts", "callout"))
        log = _region("operations-log-entries", markup + _take(remaining, "table"))
        body = _columns("operations-timeline-columns", log, context)
        body += _region("operations-flow", _remaining_markup(remaining))
    elif profile == "operations-runbook":
        sequence = markup if primary.kind == "steps" else markup + _take(remaining, "steps")
        checks = _region("operations-rail", _take(remaining, "callout", "facts"))
        body = _columns("operations-runbook-columns", _region("operations-flow operations-sequence", sequence), checks)
        body += _region("operations-flow", _remaining_markup(remaining))
    elif profile == "operations-handoff":
        follow_up = _take(remaining, "list", "steps")
        body = _region("operations-flow operations-handoff-packet", markup + follow_up + _remaining_markup(remaining))
    elif profile == "operations-evidence":
        work = _take(remaining, "table", "articles", "stats")
        body = _region("operations-evidence-body", markup + work)
        body += _region("operations-flow operations-evidence-appendix", _remaining_markup(remaining))
    elif profile == "operations-retrospective":
        events = "" if primary.kind == "timeline" else _take(remaining, "timeline")
        observation = "" if primary.kind == "quote" else _take(remaining, "quote")
        body = _region("operations-log-entries operations-retrospective-reading", markup + events + observation)
        body += _region("operations-flow", _remaining_markup(remaining))
    elif profile == "operations-directory":
        body = _region("operations-directory-list", markup)
        body += _region("operations-flow operations-directory-details", _remaining_markup(remaining))
    elif profile == "operations-review":
        evidence = "" if primary.kind == "form" else markup
        form = markup if primary.kind == "form" else _take(remaining, "form")
        if evidence:
            body = _columns(
                "operations-review-columns",
                _region("operations-flow", evidence),
                _region("operations-review-form", form),
            )
        else:
            body = _region("operations-review-form", form)
        body += _region("operations-flow", _remaining_markup(remaining))
    else:
        raise ValueError(f"Unknown operations layout: {profile}")

    return f"{header}\n{body}\n{navigation}"
