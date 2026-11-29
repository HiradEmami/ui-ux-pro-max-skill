"""Task-specific compositions for account, education and service templates."""


_GROUPS = {
    "service-account-admin": ("account-settings", "account-team-invite"),
    "service-guided-application": (
        "account-sign-up", "education-assignment", "careers-application",
        "public-permit-application",
    ),
    "service-account-recovery": ("account-recovery",),
    "service-request-form": ("support-ticket", "finance-expense-claim", "wellness-session-request"),
    "service-help-library": ("support-help-center",),
    "service-instructions": ("support-return-guide", "wellness-visit-planning", "public-library-membership"),
    "service-lesson": ("education-course-detail", "education-lesson", "education-research-guide"),
    "service-schedule": (
        "education-cohort-calendar", "careers-interview-prep", "public-town-hall",
        "wellness-class-timetable", "transit-route-timetable",
    ),
    "service-directory": (
        "education-program-finder", "careers-job-board", "careers-internship-program",
        "public-service-finder", "nonprofit-volunteer-match", "nonprofit-resource-directory",
        "nonprofit-partners", "wellness-access-directory", "wellness-center-programs", "transit-station-guide",
    ),
    "service-monitor": (
        "support-system-status", "education-progress-record", "careers-recruiting-pipeline",
        "finance-cash-flow",
    ),
    "service-cost-review": ("finance-budget-review",),
    "service-journal": ("wellness-habit-journal",),
    "service-notice": ("public-transit-status", "public-roadwork-notice", "transit-service-advisory"),
    "service-detail": ("careers-job-detail", "wellness-space-guide"),
    "service-activity-planner": ("public-recreation-registration", "transit-trip-plan"),
    "service-price-options": ("nonprofit-membership", "finance-service-estimates", "transit-fares-pass"),
    "service-financial-record": ("finance-invoice-record", "finance-statement-reconcile", "finance-grant-spend"),
    "service-community-impact": ("nonprofit-campaign", "nonprofit-donation", "nonprofit-impact-report"),
}
WORKFLOWS = {key: profile for profile, keys in _GROUPS.items() for key in keys}


STYLE = """
.catalog-workflow .service-layout, .service-layout :is(.service-stack,.service-split) {
  display: grid;
  gap: 1rem;
  min-inline-size: 0;
  align-items: start;
}
.service-layout .service-heading {
  padding: 0;
  border: 0;
  min-inline-size: 0;
}
.service-heading h1 {
  max-inline-size: 30ch;
  margin-block: 0 .4rem;
  font-size: clamp(1.8rem, 4.8vw, 2.75rem);
}
.service-heading p { max-inline-size: 64ch; margin-block: 0 .65rem; }
.service-layout .service-heading .catalog-button { min-block-size: 44px; }
.service-account-recovery .service-recovery-form > section {
  border-block-start: .2rem solid var(--color-primary);
}
.service-account-recovery .service-recovery-form .catalog-form {
  max-inline-size: none;
}
.service-help-library .service-help-answers > section {
  background: var(--color-muted);
  color: var(--color-muted-foreground);
}
.service-help-library .service-help-answers summary {
  overflow-wrap: anywhere;
  font-weight: 650;
}
.service-layout .service-action-inline .catalog-button {
  background: transparent;
  color: inherit;
  padding-inline: 0;
  text-decoration: underline;
  text-underline-offset: .18em;
}
.service-layout .catalog-nav {
  border-block-start: 1px solid var(--color-border);
  padding-block-start: .4rem;
  gap: 0 .35rem;
}
.service-layout .service-stack > section { min-inline-size: 0; }
.service-layout .service-support > section {
  background: var(--color-muted);
  color: var(--color-muted-foreground);
  white-space: pre-wrap;
}
.service-layout .service-support > section :is(a,small) { color: inherit; }
.service-account-admin > .service-heading {
  padding-block-end: .8rem;
  border-block-end: 1px solid var(--color-border);
}
.service-account-admin .service-split > .service-stack > section {
  border-radius: .4rem;
}
.service-guided-application .service-heading {
  border-inline-start: .25rem solid var(--color-primary);
  padding-inline-start: .85rem;
}
.service-guided-application .service-step-stage > section[data-section-kind="steps"] {
  background: var(--color-muted);
  color: var(--color-muted-foreground);
}
.service-guided-application .service-step-stage :is(ol,li) { padding-inline-start: 1rem; }
.service-guided-application .service-step-stage li + li { margin-block-start: .55rem; }
.service-request-form .service-request-panel {
  padding: clamp(.85rem, 3vw, 1.6rem);
  border: 1px solid var(--color-border);
  border-block-start: .25rem solid var(--color-primary);
  border-radius: .7rem;
  background: var(--color-card);
  color: var(--color-card-foreground);
}
.service-request-form .service-request-panel > section {
  border: 0;
  border-block-start: 1px solid var(--color-border);
  border-radius: 0;
  padding-inline: 0;
}
.service-request-form .service-request-panel .catalog-form { max-inline-size: none; }
.service-help-library > .service-heading {
  padding: clamp(1rem, 4vw, 2rem);
  border-radius: .65rem;
  background: var(--color-muted);
  color: var(--color-muted-foreground);
}
.service-help-library :is(.service-lead,.service-extra) > section {
  border: 0;
  border-block-end: 1px solid var(--color-border);
  border-radius: 0;
  padding-inline: 0;
  background: transparent;
}
.service-help-library .service-lead .catalog-card {
  border: 0;
  border-inline-start: 2px solid var(--color-primary);
  border-radius: 0;
}
.service-instructions .service-step-stage > section {
  background: transparent;
  border-block: 0;
  border-inline-end: 0;
  border-inline-start: .2rem solid var(--color-primary);
  border-radius: 0;
}
.service-instructions .service-step-stage li:not(:last-child) {
  border-block-end: 1px solid var(--color-border);
}
.service-instructions .service-step-stage li { padding-block: .45rem; }
.service-lesson .service-reader {
  padding-inline: clamp(.25rem, 2vw, 1.1rem);
  border-inline-start: 1px solid var(--color-border);
}
.service-lesson .service-reader > section {
  padding-inline: 0;
  border: 0;
  border-block-end: 1px solid var(--color-border);
  border-radius: 0;
  background: transparent;
}
.service-lesson .service-reader :is(p,li) { max-inline-size: 70ch; }
.service-lesson .service-reader .catalog-grid { grid-template-columns: minmax(0,1fr); }
.service-lesson .service-reader .catalog-card { padding-inline: 0; border: 0; }
.service-schedule > .service-heading {
  padding-block-end: .5rem;
  border-block-end: 2px solid var(--color-foreground);
}
.service-schedule .service-lead th { font-variant-numeric: tabular-nums; }
.service-schedule .service-lead thead {
  background: var(--color-muted);
  color: var(--color-muted-foreground);
}
.service-schedule .service-lead .catalog-timeline li { padding-block: 1rem; }
.service-directory .service-lead > section {
  padding-inline: 0;
  border: 0;
  border-block: 1px solid var(--color-border);
  border-radius: 0;
  background: transparent;
}
.service-directory .service-lead .catalog-card { min-block-size: clamp(6rem, 14vw, 9rem); }
.service-directory .service-lead [data-section-kind="navigation"] ul {
  display: grid;
  grid-template-columns: repeat(auto-fit,minmax(min(100%,14rem),1fr));
  gap: .65rem;
  list-style: none;
  padding: 0;
}
.service-directory .service-lead [data-section-kind="navigation"] li {
  padding: .65rem .85rem;
  border-inline-start: 2px solid var(--color-primary);
  background: var(--color-card);
  color: var(--color-card-foreground);
}
.service-monitor .service-metric-strip > section {
  border: 0;
  border-block-start: 2px solid var(--color-primary);
  border-radius: 0;
  background: var(--color-muted);
  color: var(--color-muted-foreground);
}
.service-monitor .service-metric-strip .catalog-stat {
  border: 0;
  border-inline-start: 1px solid var(--color-border);
  border-radius: 0;
  padding-block: .15rem;
  font-variant-numeric: tabular-nums;
}
.service-journal .service-reflections > section {
  border: 0;
  padding-inline: 0;
  background: transparent;
}
.service-journal .service-reflections .catalog-timeline li { padding-block: .9rem; }
.service-journal .service-reflections .catalog-timeline li:nth-child(even) {
  background: var(--color-muted);
  color: var(--color-muted-foreground);
}
.service-notice .service-lead > section { padding: 0; }
.service-notice .service-lead > section > h2 {
  margin: 0;
  padding: .7rem .9rem;
  border-start-start-radius: .68rem;
  border-start-end-radius: .68rem;
  background: var(--color-primary);
  color: var(--color-on-primary);
}
.service-notice .service-lead > section > :not(h2) {
  margin-inline: .9rem;
}
.service-notice .service-lead .catalog-grid { grid-template-columns: minmax(0,1fr); }
.service-notice .service-lead .catalog-card { padding-inline: 0; border: 0; }
.service-detail .service-reference > section {
  border-block-start: .2rem solid var(--color-primary);
  border-radius: .4rem;
}
.service-cost-review .service-metric-strip > section { border-block-start: .2rem solid var(--ui-action); }
.service-cost-review .service-metric-strip .catalog-grid {
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 10rem), 1fr));
}
.service-cost-review .service-extra thead { background: var(--ui-muted); color: var(--ui-muted-text); }
.service-cost-review .service-extra td { text-align: end; }
.service-activity-planner .service-heading {
  padding-block-end: .65rem;
  border-block-end: 1px solid var(--color-border);
}
.service-activity-planner .service-planner > section {
  border-block-start: .25rem solid var(--color-primary);
  border-radius: .45rem;
}
.service-price-options .service-offers > section {
  border: 0;
  padding-inline: 0;
  background: transparent;
}
.service-price-options .service-offers .catalog-card {
  min-block-size: clamp(8rem, 17vw, 12rem);
  border-block-start: .25rem solid var(--color-primary);
  background: var(--color-card);
  color: var(--color-card-foreground);
}
.service-price-options .service-offers .catalog-price { font-size: clamp(1.4rem,4vw,2rem); }
.service-financial-record > .service-heading {
  border-block-end: 2px solid var(--color-foreground);
  padding-block-end: .6rem;
}
.service-financial-record .service-ledger :is(dt,dd,th,td) { font-variant-numeric: tabular-nums; }
.service-financial-record .service-ledger .catalog-order dd { text-align: end; }
.service-financial-record .service-ledger > section[data-section-kind="order"] {
  border-inline-start: .25rem solid var(--color-primary);
  border-radius: .4rem;
}
.service-community-impact > .service-heading {
  padding-block-end: .85rem;
  border-block-end: .25rem solid var(--color-primary);
}
.service-community-impact .service-impact-summary > section {
  border: 0;
  background: var(--color-muted);
  color: var(--color-muted-foreground);
}
.service-community-impact .service-impact-summary > section[data-section-kind="quote"] {
  background: transparent;
  color: inherit;
}
.service-community-impact .service-impact-summary .catalog-grid {
  grid-template-columns: repeat(auto-fit,minmax(min(100%,10rem),1fr));
}
@media (min-width: 48rem) {
  .service-layout .service-split { grid-template-columns: minmax(0,2fr) minmax(0,1fr); }
  .service-account-admin .service-split { grid-template-columns: minmax(0,1.5fr) minmax(0,1fr); }
  .service-activity-planner .service-split { grid-template-columns: minmax(0,1.35fr) minmax(0,1fr); }
  .service-layout .service-split > :only-child { grid-column: 1/-1; }
  .service-schedule .service-extra, .service-notice .service-extra {
    grid-template-columns: repeat(2,minmax(0,1fr));
  }
}
"""


_TEXT_ACTION = {
    "service-account-admin", "service-instructions", "service-lesson", "service-schedule",
    "service-monitor", "service-cost-review", "service-journal", "service-notice",
    "service-detail", "service-financial-record",
}


def _take(items, kinds):
    """Take all sections with useful roles in the selected area."""
    return [item for item in items if item[0].kind in kinds], [
        item for item in items if item[0].kind not in kinds
    ]


def _region(class_name, items, *, tag="div"):
    if not items:
        return ""
    body = "".join(item[2] for item in items)
    return f'<{tag} class="service-stack {class_name}">{body}</{tag}>'


def _split(primary, secondary):
    if not secondary:
        return primary
    return f'<div class="service-split">{primary}{secondary}</div>'


def render(profile, *, title, description, action, sections, rtl, navigation, action_href=None):
    """Keep the authored action and group section markup around the task."""
    lead, *extra = sections
    action_class = " service-action-inline" if profile in _TEXT_ACTION else ""
    action_target = lead[1]
    if profile == "service-cost-review":
        action_target = next((identifier for section, identifier, _ in sections if section.kind == "table"), action_target)
    action_href = action_href or f'href="#{action_target}"'
    heading = (
        f'<header class="service-heading{action_class}"><h1>{title}</h1><p>{description}</p>'
        f'<a class="catalog-button" {action_href}>{action}</a></header>'
    )
    primary = _region("service-lead", [lead])
    supporting = _region("service-extra", extra)

    if profile == "service-account-admin":
        body = heading + _split(primary, _region("service-support", extra, tag="aside"))
    elif profile == "service-guided-application":
        workflow, help_sections = _take(extra, ("form", "steps"))
        stage = _region("service-step-stage", [lead, *workflow])
        body = heading + _split(stage, _region("service-support", help_sections, tag="aside"))
    elif profile == "service-account-recovery":
        fields, guidance = _take(sections, ("form",))
        body = heading + (
            _split(_region("service-recovery-form", fields), _region("service-support", guidance))
            if fields else primary + supporting
        )
    elif profile == "service-help-library":
        answers, resources = _take(extra, ("faq", "preset-faq", "preset-help"))
        body = heading + _split(primary, _region("service-help-answers", answers))
        body += _region("service-extra", resources)
    elif profile == "service-request-form":
        panel = f'<div class="service-request-panel service-stack">{heading}{lead[2]}</div>'
        body = _split(panel, _region("service-support", extra, tag="aside"))
    elif profile == "service-instructions":
        steps, terms = _take(extra, ("steps",))
        body = heading + _split(_region("service-step-stage", [lead, *steps]), _region("service-support", terms))
    elif profile == "service-lesson":
        reading, help_sections = _take(extra, ("articles", "steps"))
        body = heading + _split(_region("service-reader", [lead, *reading]),
                                _region("service-support", help_sections, tag="aside"))
    elif profile in {"service-monitor", "service-cost-review"}:
        signals, details = _take(extra, ("stats",))
        if lead[0].kind == "stats":
            signals.insert(0, lead)
        else:
            details.insert(0, lead)
        body = heading + _region("service-metric-strip", signals) + _region("service-extra", details)
    elif profile == "service-journal":
        signals, activities = _take(extra, ("stats", "list"))
        body = heading + _split(_region("service-reflections", [lead]),
                                _region("service-support", signals, tag="aside"))
        body += _region("service-extra", activities)
    elif profile == "service-detail":
        reference, details = _take(extra, ("facts",))
        body = heading + _split(primary, _region("service-reference", reference, tag="aside"))
        body += _region("service-extra", details)
    elif profile == "service-activity-planner":
        adjacent, details = _take(extra, ("form", "timeline"))
        body = heading + _split(primary, _region("service-planner", adjacent))
        body += _region("service-extra", details)
    elif profile == "service-price-options":
        body = heading + _region("service-offers", [lead]) + supporting
    elif profile == "service-financial-record":
        body = heading + _region("service-ledger", [lead]) + supporting
    elif profile == "service-community-impact":
        summary, details = _take(extra, ("stats", "order", "quote", "callout"))
        body = heading + _split(primary, _region("service-impact-summary", summary))
        body += _region("service-extra", details)
    else:
        body = heading + primary + supporting

    return f'<div class="service-layout {profile}">{body}{navigation}</div>'
