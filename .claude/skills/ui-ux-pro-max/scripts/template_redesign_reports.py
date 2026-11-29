"""Layouts for publications, practical guides, and decision records."""

from template_redesign_reports_style import CSS


# Primary content and its companion follow the reader's first task on each page.
# These are preferences by section kind, so an authored page can replace sections.
_PLANS = {
    "nonprofit-impact-report": ("impact", "stats table", "quote articles"),
    "wellness-class-timetable": ("schedule", "table cards", "facts faq"),
    "wellness-visit-planning": ("arrival", "steps navigation", "facts callout"),
    "wellness-access-directory": ("directory", "navigation table", "cards faq"),
    "wellness-center-programs": ("program", "cards table", "facts quote"),
    "wellness-space-guide": ("venue", "gallery facts", "facts steps"),
    "property-listing-browser": ("listings", "gallery products cards table", "navigation callout"),
    "property-listing-detail": ("property", "gallery facts", "facts order"),
    "property-move-in-guide": ("arrival", "steps table", "facts faq"),
    "property-building-overview": ("resident", "stats timeline", "navigation facts"),
    "research-paper": ("publication", "articles markdown", "facts table"),
    "research-dataset": ("dataset", "table facts", "facts articles"),
    "research-method-protocol": ("manual", "steps list", "list facts"),
    "research-lab-profile": ("program", "cards articles", "facts timeline"),
    "research-review-intake": ("review", "steps list", "form facts"),
    "research-field-log": ("fieldnotes", "timeline articles", "facts callout"),
    "library-catalog-record": ("record", "facts table", "table callout"),
    "museum-exhibit-guide": ("exhibition", "gallery timeline", "facts timeline"),
    "archive-finding-aid": ("finding-aid", "table navigation", "navigation facts"),
    "museum-conservation-case": ("conservation", "timeline gallery", "gallery facts"),
    "archive-digitization-guide": ("manual", "steps table", "facts list"),
    "environment-watershed-report": ("readings", "table stats", "stats facts"),
    "environment-restoration-plan": ("field-plan", "timeline steps", "list facts"),
    "environment-energy-inventory": ("readings", "table stats", "stats facts"),
    "environment-habitat-observations": ("fieldnotes", "timeline table", "stats facts"),
    "environment-compost-guide": ("directory", "navigation table", "list facts"),
    "transit-route-timetable": ("transit-board", "table timeline", "facts callout"),
    "transit-service-advisory": ("alert", "callout table", "facts steps"),
    "transit-trip-plan": ("trip", "form timeline", "timeline table"),
    "transit-station-guide": ("station", "table navigation", "navigation facts"),
    "transit-fares-pass": ("fare", "pricing table", "facts steps"),
    "recreation-park-guide": ("routes", "table gallery", "facts gallery"),
    "recreation-pool-sessions": ("schedule", "table cards", "facts navigation"),
    "recreation-sports-facility": ("venue", "gallery table", "navigation facts"),
    "recreation-campground-map": ("campground", "steps facts", "gallery facts"),
    "team-developer-owner-update": ("brief", "stats timeline", "callout facts"),
    "team-product-decision-request": ("compare", "table facts", "callout steps"),
    "team-implementation-handoff": ("handoff", "list table", "facts callout"),
    "team-scope-clarification": ("review", "table cards", "form facts"),
    "team-stakeholder-signoff": ("acceptance", "table stats", "callout form"),
    "team-owner-weekly-digest": ("digest", "cards timeline", "quote facts"),
    "team-decision-meeting-followup": ("handoff", "list table", "facts timeline"),
    "agent-task-brief": ("contract", "facts list", "callout table"),
    "agent-progress-checkpoint": ("brief", "stats table", "callout list"),
    "agent-to-developer-handoff": ("handoff", "table list", "facts steps"),
    "agent-patch-review-request": ("review", "cards table", "form list"),
    "agent-independent-review-findings": ("evidence", "table articles", "facts callout"),
    "agent-owner-escalation": ("decision", "callout table", "facts form"),
    "dev-report-owner-weekly": ("weekly", "callout table", "table markdown facts"),
    "dev-report-scope-change": ("compare", "facts table", "order callout"),
    "dev-report-evidence-index": ("evidence", "table articles", "facts callout"),
    "dev-report-cycle-retro": ("retrospective", "quote stats", "stats timeline"),
    "dev-report-effort-budget": ("budget", "order table", "stats facts"),
    "dev-report-backlog-reconciliation": ("ledger", "table navigation", "stats facts"),
    "quality-regression-evidence": ("evidence", "table stats", "stats facts"),
    "quality-defect-report": ("reproduction", "steps table", "table facts"),
    "quality-incident-timeline": ("incident", "timeline table", "stats facts"),
    "quality-post-incident-review": ("investigation", "callout timeline", "facts list"),
    "delivery-release-readiness": ("acceptance", "table facts", "callout stats"),
    "delivery-rollout-runbook": ("manual", "steps table", "callout facts"),
    "delivery-rollback-decision": ("decision", "callout facts", "facts steps"),
    "delivery-receipt": ("receipt", "facts table", "table callout"),
    "delivery-change-calendar": ("calendar", "timeline table", "facts steps"),
    "delivery-product-acceptance": ("acceptance", "table steps", "callout facts"),
}

KEYS = frozenset(_PLANS)

# Where the action names a particular supporting section, link to that section.
_ACTION_KINDS = {
    "research-paper": "facts",
    "research-dataset": "facts",
    "research-method-protocol": "list",
    "archive-finding-aid": "navigation",
    "environment-restoration-plan": "list",
    "environment-energy-inventory": "stats",
    "transit-station-guide": "navigation",
    "recreation-campground-map": "table",
    "agent-progress-checkpoint": "table",
    "dev-report-cycle-retro": "stats",
    "quality-regression-evidence": "stats",
    "delivery-rollback-decision": "facts",
    "delivery-receipt": "table",
}

_PAIRED = {
    "acceptance", "alert", "budget", "calendar", "campground", "compare", "conservation", "contract",
    "dataset", "field-plan", "fieldnotes", "handoff", "incident", "investigation", "manual",
    "publication", "readings", "record", "receipt", "reproduction", "review",
    "routes", "station", "trip", "venue",
}
_LED = {"arrival", "decision", "digest", "directory", "evidence", "fare", "ledger",
        "listings", "program", "resident", "retrospective", "schedule", "transit-board"}


def _select(parts, priorities):
    for kind in priorities.split():
        selected = next((part for part in parts if part[0].kind == kind), None)
        if selected is not None:
            return selected
    return None


def _region(name, parts):
    content = "".join(part[2] for part in parts if part is not None)
    return f'<div class="report-{name}">{content}</div>' if content else ""


def _masthead(title, description, action, target, *, action_href, weekly):
    link_class = "weekly-report-action" if weekly else "report-action"
    href = action_href if action_href is not None else f"#{target[1]}"
    return (
        '<header class="report-masthead">'
        f'<h1>{title}</h1><p>{description}</p>'
        f'<a class="{link_class}" href="{href}">{action}</a></header>'
    )


def _weekly(head, lead, companion, tail, navigation):
    metrics = _select(tail, "stats")
    follow_up = [part for part in tail if part is not metrics]
    return (
        f'{head}<div class="report-opening">{_region("primary", (lead,))}'
        f'{_region("companion", (companion,))}</div>'
        f'{_region("metrics", (metrics,))}{navigation}{_region("continuation", follow_up)}'
    )


def render(key, *, title, description, action, sections, rtl, navigation,
           action_href=None, legacy=None, ordered=False):
    """Compose validated source sections without changing their native controls."""
    layout, priority, context = _PLANS[key]
    if ordered:
        head = _masthead(title, description, action, sections[0], action_href=action_href, weekly=False)
        return f'<div class="report-design" data-redesign-layout="ordered">{head}{navigation}{_region("continuation", sections)}</div>'

    lead = _select(sections, priority) or sections[0]
    remaining = [part for part in sections if part is not lead]
    companion = _select(remaining, context)
    tail = [part for part in remaining if part is not companion]
    target = _select(sections, _ACTION_KINDS.get(key, "")) or lead
    head = _masthead(title, description, action, target, action_href=action_href, weekly=layout == "weekly")
    primary = _region("primary", (lead,))
    supporting = _region("companion", (companion,))
    continuation = _region("continuation", tail)

    if layout == "weekly":
        body = _weekly(head, lead, companion, tail, navigation)
    elif layout == "finding-aid":
        body = f'{head}{navigation}<div class="report-reference">{supporting}{primary}</div>{continuation}'
    elif layout == "property":
        body = f'<div class="report-property-stage">{head}{primary}{supporting}</div>{navigation}{continuation}'
    elif layout in {"exhibition", "impact"}:
        body = f'{head}{primary}<div class="report-reading">{supporting}{continuation}</div>{navigation}'
    elif layout in _PAIRED:
        body = f'{head}<div class="report-opening">{primary}{supporting}</div>{navigation}{continuation}'
    elif layout in _LED:
        body = f'{head}{primary}{navigation}<div class="report-reading">{supporting}{continuation}</div>'
    else:  # compact briefing, with the exception beside the current snapshot
        body = f'<div class="report-briefing">{head}{primary}</div>{supporting}{navigation}{continuation}'
    return f'<div class="report-design" data-redesign-layout="{layout}">{body}</div>'
