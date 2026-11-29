"""Default compositions for operational decisions, records, and data entry."""


# Group by the reader's first task. Section order, interactions, and author data
# stay in the existing renderers. The page key scopes these default styles.
_PROFILES = {
    "overview": (
        "dashboard", "work-project-overview", "support-system-status",
        "education-progress-record", "careers-recruiting-pipeline",
        "manufacturing-shift-handover", "dev-dashboard-sprint-health",
        "dev-dashboard-workstream-health", "dev-dashboard-service-ownership",
        "quality-regression-evidence", "team-developer-owner-update",
        "agent-progress-checkpoint",
    ),
    "queue": (
        "work-issue-triage", "manufacturing-tool-service", "manufacturing-quality-review",
        "manufacturing-material-kit", "logistics-dispatch-board", "logistics-inventory-count",
        "dev-dashboard-review-flow", "engineering-debt-register", "quality-release-gate",
        "delivery-risk-register", "delivery-dependency-board", "delivery-release-readiness",
        "dev-dashboard-delivery-forecast", "agent-independent-review-findings",
    ),
    "schedule": (
        "work-release-plan", "logistics-shipment-trace", "logistics-delivery-exception",
        "dev-dashboard-release-train", "delivery-milestone-contingency",
        "delivery-change-calendar", "quality-incident-timeline", "wellness-habit-journal",
    ),
    "finance": (
        "finance-budget-review", "finance-invoice-record", "finance-cash-flow",
        "finance-statement-reconcile", "finance-service-estimates", "finance-grant-spend",
        "manufacturing-capacity-brief",
    ),
    "form": (
        "account-settings", "account-team-invite", "public-permit-application",
        "finance-expense-claim", "property-maintenance-portal", "logistics-inbound-appointments",
        "research-review-intake", "education-assignment",
    ),
    "runbook": (
        "manufacturing-changeover", "engineering-codebase-onboarding",
        "engineering-migration-runbook", "quality-test-plan", "quality-defect-report",
        "delivery-mitigation-plan", "delivery-rollout-runbook",
    ),
    "decision": (
        "team-product-decision-request", "team-scope-clarification",
        "team-stakeholder-signoff", "agent-owner-escalation", "engineering-architecture-decision",
        "engineering-ci-triage", "quality-post-incident-review", "delivery-dependency-escalation",
        "delivery-scope-impact", "delivery-rollback-decision",
    ),
    "coordination": (
        "work-team-directory", "work-meeting-notes", "team-implementation-handoff",
        "team-owner-weekly-digest", "team-decision-meeting-followup", "agent-task-brief",
        "agent-to-developer-handoff", "agent-patch-review-request",
        "engineering-implementation-brief", "engineering-code-review",
    ),
}

KEYS = frozenset(key for keys in _PROFILES.values() for key in keys)


def _selector(keys):
    return "main:is(" + ", ".join(f'[data-fieldwork-page="{key}"]' for key in sorted(keys)) + ")"


_FOUNDATION = r""" {
  --desk-line: color-mix(in srgb, var(--color-border) 88%, var(--color-foreground));
  --desk-surface: var(--color-card);
  --desk-muted: color-mix(in srgb, var(--color-card) 56%, var(--color-muted));
  --desk-text: var(--color-card-foreground);
  --desk-space: clamp(.9rem, 2vw, 1.65rem);
  --desk-inset: clamp(.9rem, 2.1vw, 1.55rem);
  --desk-radius: .4rem;

  &.catalog-page, &.m3-dashboard {
    inline-size: min(76rem, calc(100% - clamp(1.5rem, 5vw, 4.75rem)));
    padding-block: clamp(1.35rem, 3.7vw, 2.7rem) clamp(2.5rem, 6vw, 4.5rem);
  }

  & :is(.workspace-shell, .workspace-board) { gap: var(--desk-space); }

  & :is(.workspace-heading, .report-masthead, .editorial-header, .commerce-heading, .dashboard-heading) {
    padding: .3rem 0 1.05rem;
    border: 0;
    border-block-end: 1px solid var(--desk-line);
    border-radius: 0;
    background: transparent;
    color: var(--color-foreground);
    box-shadow: none;
  }

  & :is(.workspace-heading, .report-masthead, .editorial-header, .commerce-heading, .dashboard-heading) h1 {
    max-inline-size: 27ch;
    margin-block-start: 0;
    color: inherit;
    font-family: inherit;
    font-size: clamp(2rem, 4.6vw, var(--desk-title-size, 3.45rem));
    font-weight: 705;
    line-height: 1.06;
    overflow-wrap: anywhere;
    text-wrap: balance;
  }

  &:dir(ltr) :is(.workspace-heading, .report-masthead, .editorial-header, .commerce-heading, .dashboard-heading) h1 {
    letter-spacing: -.055em;
  }

  &:dir(rtl) :is(.workspace-heading, .report-masthead, .editorial-header, .commerce-heading, .dashboard-heading) h1 {
    letter-spacing: normal;
    line-height: 1.25;
  }

  & :is(.workspace-heading, .report-masthead, .editorial-header, .commerce-heading, .dashboard-heading) p {
    max-inline-size: 61ch;
    color: var(--color-muted-foreground);
    line-height: 1.56;
    text-wrap: pretty;
  }

  & :is(.workspace-action, .report-action, .editorial-header .catalog-button,
    .commerce-heading .catalog-button, .dashboard-heading .btn-primary) {
    justify-self: start;
    max-inline-size: 100%;
    min-block-size: 44px;
    padding-inline: .9rem;
    border: 1px solid var(--desk-line);
    border-radius: var(--desk-radius);
    --color-ring: var(--ui-focus, var(--color-primary));
    background: var(--desk-surface);
    color: var(--desk-text);
    font-size: .9rem;
    font-weight: 680;
    line-height: 1.33;
    white-space: normal;
    overflow-wrap: anywhere;
  }

  & :is(.workspace-action, .report-action, .editorial-header .catalog-button,
    .commerce-heading .catalog-button, .dashboard-heading .btn-primary):hover {
    background: var(--desk-muted);
    color: var(--desk-text);
    text-decoration: underline;
    text-underline-offset: .16em;
  }

  & .catalog-nav {
    min-inline-size: 0;
    padding: .18rem 0 .25rem;
    border: 0;
    border-block-end: 1px solid var(--desk-line);
    border-radius: 0;
    background: transparent;
  }

  & .catalog-nav a {
    display: inline-flex;
    align-items: center;
    min-block-size: 44px;
    border: 0;
    border-radius: .22rem;
    background: transparent;
    color: var(--color-muted-foreground);
    font-size: .87rem;
    text-decoration: underline transparent;
    text-underline-offset: .16em;
  }

  & .catalog-nav a:hover { color: var(--color-foreground); text-decoration-color: currentColor; }

  & :is(.workspace-board, .report-design, .commerce-design, .editorial-layout) :is(h2, h3):dir(ltr) {
    letter-spacing: -.027em;
  }

  & :is(.workspace-board, .report-design, .commerce-design, .editorial-layout) section[data-section-kind] > h2 {
    margin-block-end: .76rem;
    font-family: inherit;
    font-size: clamp(1.18rem, 2.35vw, 1.55rem);
    font-weight: 710;
    line-height: 1.19;
    text-wrap: pretty;
  }

  & .workspace-panel > section[data-section-kind] {
    padding: var(--desk-inset);
    border-color: var(--desk-line);
    border-radius: var(--desk-radius);
    background: var(--desk-section-surface, var(--desk-surface));
    color: var(--desk-text);
    box-shadow: none;
  }

  & .workspace-panel > section:is([data-section-kind="table"], [data-section-kind="timeline"],
    [data-section-kind="navigation"], [data-section-kind="faq"], [data-section-kind="steps"]) {
    padding-inline: 0;
    border: 0;
    border-block-start: 1px solid var(--desk-line);
    border-radius: 0;
    background: transparent;
    color: var(--color-foreground);
  }

  & .workspace-panel > section:target, & section[data-section-kind]:focus-visible {
    outline: 2px solid var(--ui-focus, var(--color-ring));
    outline-offset: 3px;
  }

  & :is(.catalog-table, .dashboard-table-region) {
    border: 0;
    border-block: 1px solid var(--desk-line);
    border-radius: 0;
    background: var(--desk-surface);
    color: var(--desk-text);
  }

  & :is(.catalog-table, .dashboard-table) :is(th, td) {
    padding: .7rem clamp(.58rem, 1.35vw, .93rem);
    border-block-end: 1px solid var(--desk-line);
    font-size: .89rem;
    line-height: 1.45;
    vertical-align: top;
  }

  & :is(.catalog-table, .dashboard-table) thead th {
    background: var(--desk-muted);
    color: var(--desk-text);
    font-size: .81rem;
    font-weight: 700;
  }

  & :is(.catalog-table, .dashboard-table) tbody tr { background: var(--desk-surface); }
  & :is(.catalog-table, .dashboard-table) tbody tr:nth-child(even) {
    background: color-mix(in srgb, var(--desk-surface) 76%, var(--desk-muted));
  }
  & :is(.catalog-table, .dashboard-table) tbody th { font-weight: 680; }
  & :is(.catalog-table, .dashboard-table) tbody tr:last-child > * { border-block-end: 0; }
  & [data-uipro-value] { font-variant-numeric: tabular-nums; }

  & :is(.catalog-form, .discovery-form) :is(input, select, textarea, button) {
    min-block-size: 44px;
    max-inline-size: 100%;
    border-radius: .32rem;
  }

  & :is(.catalog-table, .dashboard-table-region, .catalog-nav a, a[class*="action"],
    form :is(input, select, textarea, button), summary):focus-visible {
    outline: 2px solid var(--ui-focus, var(--color-ring));
    outline-offset: 2px;
  }

  & :is(.catalog-card, .catalog-stat, .catalog-order, .catalog-facts) { min-inline-size: 0; }

  @media (max-width: 40rem) {
    & .catalog-nav {
      display: flex;
      flex-wrap: nowrap;
      gap: .35rem;
      overflow-inline: auto;
      scrollbar-width: thin;
    }
    & .catalog-nav a { flex: 0 0 auto; max-inline-size: 78vw; }
    & .catalog-nav a:focus-visible { outline-offset: -3px; }
  }
}
"""



_TREATMENTS = {
    "overview": r""" {
      & .dashboard-content { gap: var(--desk-space); }
      & .dashboard-kpis {
        gap: 1px;
        border: 0;
        border-block: 1px solid var(--desk-line);
        border-radius: 0;
        background: var(--desk-line);
      }
      & .dashboard-kpi, & .dashboard-kpi:first-child {
        background: var(--desk-surface);
        color: var(--desk-text);
      }
      & .dashboard-kpi dd {
        order: -1;
        margin-block: 0;
        font-size: clamp(1.65rem, 5.35vw, 3.4rem);
        font-variant-numeric: tabular-nums;
      }
      & .dashboard-kpi dd:has(.metric-missing) { font-size: clamp(1.05rem, 2.35vw, 1.45rem); }
      & .dashboard-attention {
        border: 1px solid var(--desk-line);
        border-radius: var(--desk-radius);
        background: var(--desk-muted);
        color: var(--desk-text);
      }
      & .dashboard-reports {
        padding-inline: 0;
        border: 0;
        background: transparent;
      }
      & .workspace-panel > section[data-section-kind="stats"] {
        padding-inline: 0;
        border: 0;
        border-radius: 0;
        background: transparent;
        color: var(--color-foreground);
      }
      & section[data-section-kind="stats"] dl.catalog-grid {
        display: flex;
        flex-wrap: wrap;
        gap: 1px;
        border-block: 1px solid var(--desk-line);
        background: var(--desk-line);
      }
      & section[data-section-kind="stats"] .catalog-stat {
        flex: 1 1 min(100%, 10rem);
        display: flex;
        flex-direction: column;
        gap: .35rem;
        padding: var(--desk-inset);
        border: 0;
        border-radius: 0;
        background: var(--desk-surface);
        color: var(--desk-text);
      }
      & section[data-section-kind="stats"] .catalog-stat dd {
        order: -1;
        margin: 0;
        font-size: clamp(1.65rem, 4.3vw, 2.95rem);
        font-variant-numeric: tabular-nums;
      }
    }""",
    "queue": r""" {
      --desk-title-size: 3.12rem;
      & .workspace-board { align-items: start; }
      & section[data-section-kind="table"] :is(thead, thead th) {
        background: var(--color-muted);
        color: var(--color-muted-foreground);
      }
      & section[data-section-kind="table"] tbody th { min-inline-size: 8rem; }
      & .workspace-panel > section[data-section-kind="callout"] {
        --desk-section-surface: var(--desk-muted);
        border-inline-start: .22rem solid var(--color-primary);
      }
      & .workspace-panel > section[data-section-kind="stats"] .catalog-stat {
        background: var(--desk-muted);
        border: 0;
        border-radius: .25rem;
      }
    }""",
    "schedule": r""" {
      & .workspace-panel > section[data-section-kind="timeline"] {
        padding: var(--desk-inset);
        border: 1px solid var(--desk-line);
        border-radius: var(--desk-radius);
        background: var(--desk-surface);
        color: var(--desk-text);
      }
      & section[data-section-kind="timeline"] .catalog-timeline > li {
        padding-block: .7rem;
        border-color: var(--desk-line);
      }
      & section[data-section-kind="timeline"] .catalog-timeline > li > :first-child {
        color: var(--color-muted-foreground);
        font-size: .84rem;
        font-weight: 670;
        font-variant-numeric: tabular-nums;
      }
      & section[data-section-kind="timeline"] h3 { text-wrap: pretty; }
    }""",
    "finance": r""" {
      --desk-title-size: 3.08rem;
      & .workspace-heading { border-block-end-width: 2px; }
      & .workspace-panel > section[data-section-kind="order"] {
        padding: clamp(1rem, 4vw, 2rem);
        border: 1px solid var(--desk-line);
        border-block-start: 3px solid var(--color-foreground);
      }
      & .catalog-order > div:last-child { border-block-start: 2px solid var(--desk-line); }
      & .catalog-order dd { font-variant-numeric: tabular-nums; }
      & td:has([data-uipro-value="money"]) { text-align: end; }
      & section[data-section-kind="pricing"] .catalog-card {
        border-radius: var(--desk-radius);
        box-shadow: none;
      }
    }""",
    "form": r""" {
      --desk-title-size: 3.18rem;
      & section[data-section-kind="form"] {
        padding: var(--desk-inset);
        border: 1px solid var(--desk-line);
        border-radius: var(--desk-radius);
        background: var(--desk-surface);
        color: var(--desk-text);
        box-shadow: none;
      }
      & section[data-section-kind="form"] form {
        padding: 0;
        border: 0;
        background: transparent;
        color: inherit;
      }
      & section[data-section-kind="form"] :is(input, select, textarea) {
        min-block-size: 44px;
        border-color: var(--desk-line);
      }
      & section[data-section-kind="form"] textarea { min-block-size: 7rem; }
      & section[data-section-kind="form"] button { min-block-size: 44px; }
      & section[data-section-kind="steps"] li, & section[data-section-kind="faq"] summary {
        padding-block: .55rem;
      }
    }""",
    "runbook": r""" {
      & .workspace-panel > section[data-section-kind="steps"] {
        padding: var(--desk-inset);
        border: 1px solid var(--desk-line);
        border-radius: var(--desk-radius);
        background: var(--desk-surface);
        color: var(--desk-text);
      }
      & section[data-section-kind="steps"] li {
        padding-block: .7rem;
        line-height: 1.55;
      }
      & section[data-section-kind="steps"] li + li { border-block-start: 1px solid var(--desk-line); }
      & section[data-section-kind="steps"] li::marker { font-weight: 725; }
    }""",
    "decision": r""" {
      --desk-title-size: 3.34rem;
      & section[data-section-kind="callout"] {
        --desk-section-surface: var(--desk-muted);
        padding: var(--desk-inset);
        border: 1px solid var(--desk-line);
        border-inline-start: .24rem solid var(--color-primary);
        background: var(--desk-muted);
        color: var(--desk-text);
      }
      & section[data-section-kind="callout"] .catalog-card {
        padding: 0;
        border: 0;
        background: transparent;
        color: inherit;
      }
      & section[data-section-kind="facts"] .catalog-facts > div { border-color: var(--desk-line); }
    }""",
    "coordination": r""" {
      --desk-title-size: 3.15rem;
      & section:is([data-section-kind="list"], [data-section-kind="navigation"]) li {
        min-inline-size: 0;
        line-height: 1.55;
      }
      & section[data-section-kind="facts"] .catalog-facts > div {
        padding-block: .55rem;
        border-color: var(--desk-line);
      }
      & section[data-section-kind="cards"] .catalog-card {
        border-color: var(--desk-line);
        border-radius: var(--desk-radius);
        box-shadow: none;
      }
    }""",
}


_COMPOSITIONS = r"""
main[data-fieldwork-page="dashboard"] :is(.dashboard-attention, .dashboard-reports) h2 {
  margin-block-end: .8rem;
}
main[data-fieldwork-page="dashboard"] .dashboard-heading h1 {
  font-size: clamp(2.2rem, 5.8vw, 3.75rem);
}
main[data-fieldwork-page="dashboard"] { container: fieldwork-dashboard / inline-size; }
main[data-fieldwork-page="dashboard"] .dashboard-heading { border: 0; }
main[data-fieldwork-page="quality-incident-timeline"] .report-design[data-redesign-layout="incident"] .report-masthead p {
  color: inherit;
}
main[data-fieldwork-page="dashboard"] .dashboard-kpis:has(> .dashboard-kpi:only-child) {
  align-self: start;
}
@container fieldwork-dashboard (inline-size >= 63rem) {
  main[data-fieldwork-page="dashboard"] .dashboard-content:has(.dashboard-attention) {
    grid-template-columns: minmax(0, 1fr) minmax(0, 2.25fr);
  }
  main[data-fieldwork-page="dashboard"] .dashboard-content:has(.dashboard-attention)
    > :is(.dashboard-heading, .dashboard-kpis, .template-presets) { grid-column: 1 / -1; }
  main[data-fieldwork-page="dashboard"] .dashboard-content:has(> .dashboard-kpis > .dashboard-kpi:only-child):not(:has(.dashboard-attention)) {
    grid-template-columns: minmax(10rem, 1fr) minmax(0, 3.2fr);
  }
  main[data-fieldwork-page="dashboard"] .dashboard-content:has(> .dashboard-kpis > .dashboard-kpi:only-child):not(:has(.dashboard-attention))
    > :is(.dashboard-heading, .template-presets) { grid-column: 1 / -1; }
}
main[data-fieldwork-page="engineering-migration-runbook"] [data-workspace-role="procedure"] ol,
main[data-fieldwork-page="manufacturing-changeover"] [data-workspace-role="procedure"] ol {
  max-inline-size: 70ch;
}
main[data-fieldwork-page="engineering-migration-runbook"] [data-workspace-role="priority"] section {
  border-inline-start: .24rem solid var(--color-primary);
}
main[data-fieldwork-page="finance-budget-review"] [data-workspace-role="ledger"] > section,
main[data-fieldwork-page="finance-statement-reconcile"] [data-workspace-role="ledger"] > section {
  border-block-start-width: 2px;
}
main[data-fieldwork-page="finance-invoice-record"] [data-workspace-role="receipt"] .catalog-order {
  max-inline-size: none;
  font-variant-numeric: tabular-nums;
}
main[data-fieldwork-page="delivery-risk-register"] [data-workspace-role="risk-table"] tbody tr > :nth-child(2),
main[data-fieldwork-page="delivery-dependency-board"] [data-workspace-role="risk-table"] tbody tr > :last-child {
  font-weight: 700;
}
main[data-fieldwork-page="manufacturing-material-kit"] [data-workspace-role="receipt"] > section,
main[data-fieldwork-page="manufacturing-quality-review"] [data-workspace-role="metadata"] > section {
  background: var(--desk-muted);
}
main[data-fieldwork-page="logistics-dispatch-board"] [data-workspace-role="dispatch-log"] .catalog-timeline,
main[data-fieldwork-page="work-release-plan"] [data-workspace-role="roadmap"] .catalog-timeline {
  margin-block-end: 0;
}
main[data-fieldwork-page="logistics-shipment-trace"] [data-workspace-role="tracking-reference"] > section {
  border-block-start: .23rem solid var(--color-primary);
}
main[data-fieldwork-page="quality-test-plan"] [data-workspace-role="metadata"] > section {
  border: 0;
  border-block: 1px solid var(--desk-line);
  border-radius: 0;
  background: transparent;
}
main[data-fieldwork-page="team-implementation-handoff"] .report-primary section,
main[data-fieldwork-page="agent-task-brief"] .report-primary section {
  border-inline-start: .23rem solid var(--color-primary);
}
main[data-fieldwork-page="team-product-decision-request"] .report-companion section,
main[data-fieldwork-page="delivery-release-readiness"] .report-companion section {
  border-inline-start-color: var(--color-primary);
}
main[data-fieldwork-page="agent-independent-review-findings"] .report-primary tbody th,
main[data-fieldwork-page="team-stakeholder-signoff"] .report-primary tbody th {
  min-inline-size: 9rem;
}
main[data-fieldwork-page="team-scope-clarification"] section[data-section-kind="form"],
main[data-fieldwork-page="agent-patch-review-request"] section[data-section-kind="form"] {
  background: var(--desk-surface);
}
main[data-fieldwork-page="work-issue-triage"] .workspace-panel[data-workspace-role="checks"] > section {
  background: transparent;
  border: 0;
  border-block-start: 1px solid var(--desk-line);
  border-radius: 0;
  padding-inline: 0;
}
main[data-fieldwork-page="account-team-invite"] .commerce-invitation-desk > section[data-section-kind="form"],
main[data-fieldwork-page="logistics-inbound-appointments"] .commerce-visit-desk > section[data-section-kind="form"] {
  border: 1px solid var(--desk-line);
  border-radius: var(--desk-radius);
  background: var(--desk-surface);
  color: var(--desk-text);
}

main[data-fieldwork-page="support-system-status"] [data-workspace-role="service-table"] section,
main[data-fieldwork-page="dev-dashboard-release-train"] [data-workspace-role="shift-totals"] section {
  border-block-start: .24rem solid var(--color-primary);
}
main[data-fieldwork-page="dev-dashboard-delivery-forecast"] [data-workspace-role="projection"] section {
  padding: clamp(1rem, 3vw, 1.9rem);
  background: var(--desk-muted);
}
main[data-fieldwork-page="finance-service-estimates"] .catalog-pricing,
main[data-fieldwork-page="manufacturing-capacity-brief"] .catalog-grid { align-items: stretch; }
main[data-fieldwork-page="work-team-directory"] [data-workspace-role="people"] .catalog-card {
  border-block-start: .21rem solid var(--color-primary);
}
main[data-fieldwork-page="work-meeting-notes"] [data-workspace-role="decisions"] section {
  border: 0;
  border-inline-start: .22rem solid var(--color-primary);
  background: var(--desk-muted);
}
main[data-fieldwork-page="engineering-ci-triage"] [data-workspace-role="priority"] section {
  border-inline-start: .24rem solid var(--color-primary);
  background: var(--desk-muted);
}
main[data-fieldwork-page="wellness-habit-journal"] .workspace-heading { border-block-end-style: dashed; }
main[data-fieldwork-page="wellness-habit-journal"] .workspace-panel > section[data-section-kind="timeline"] {
  border: 0;
  border-block: 1px solid var(--desk-line);
  border-radius: 0;
  background: transparent;
}
main[data-fieldwork-page="public-permit-application"] section[data-section-kind="steps"],
main[data-fieldwork-page="education-assignment"] section[data-section-kind="steps"],
main[data-fieldwork-page="research-review-intake"] section[data-section-kind="steps"] {
  border-inline-start: .2rem solid var(--color-primary);
}
main[data-fieldwork-page="account-settings"] section[data-section-kind="navigation"] .catalog-card,
main[data-fieldwork-page="logistics-inbound-appointments"] section[data-section-kind="facts"] .catalog-card {
  border: 0;
  border-block-end: 1px solid var(--desk-line);
  border-radius: 0;
  background: transparent;
}
"""


CSS = "\n".join((
    "@media screen {",
    _selector(KEYS) + _FOUNDATION,
    *(_selector(keys) + _TREATMENTS[profile] for profile, keys in _PROFILES.items()),
    _COMPOSITIONS,
    "}",
))

