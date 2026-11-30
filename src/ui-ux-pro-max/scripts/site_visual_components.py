"""Apply edits to optional template components before building a local draft."""

from copy import deepcopy
import json

from local_site_fields import MAX_BATCH_SIZE
from template_presentation import is_section_key, presentation_options
from template_presets import PRESET_KINDS, PRESET_WIDTHS


VISUAL_COMPONENT_KINDS = tuple(kind for kind in PRESET_KINDS if kind != "collection-controls")

_SAMPLE_OPTIONS = [
    {"label": "First option", "value": "first"},
    {"label": "Second option", "value": "second"},
]
_SITE_HOME = {"label": "Site home", "url": "../../index.html"}
_STARTERS = {
    "about": {"title": "About", "name": "Our team", "bio": "Introduce the people behind this project."},
    "table": {"title": "Status summary", "rows": [["Item", "Status"], ["First item", "In progress"]]},
    "chart": {"title": "Weekly volume", "kind": "bar", "unit": "requests", "points": [
        {"label": "Monday", "value": {"type": "number", "value": 10}},
        {"label": "Tuesday", "value": {"type": "number", "value": 16}},
    ]},
    "faq": {"title": "Questions", "items": [{"question": "Where do I start?", "answer": "Start with the overview."}]},
    "pricing": {"title": "Plans", "plans": [{"name": "Standard", "price": "$12"}]},
    "commerce-motions": {"title": "Shop preview", "currency": "USD", "items": [
        {"key": "notebook", "label": "Notebook", "price_minor": 1200},
    ]},
    "testimonials": {"title": "Feedback", "items": [{"quote": "Add a quote here.", "name": "Sample author"}]},
    "tabs": {"title": "Details", "items": [
        {"label": "Overview", "body": "Summarize the essentials."},
        {"label": "Details", "body": "Add more information here."},
    ]},
    "cta": {"title": "Next step", "description": "Return to the site overview.", "primary": _SITE_HOME},
    "steps": {"title": "How it works", "items": [
        {"title": "Start here", "description": "Review the information on this page."},
    ]},
    "help": {"title": "Help", "topics": [{"title": "Getting started", "body": "Begin with the overview."}]},
    "handoff": {
        "title": "Delivery handoff", "owner": "Review team", "status": "Review requested",
        "decision_request": "Confirm the next delivery step.",
        "verification": [{"label": "Acceptance walkthrough", "result": "Pending"}],
    },
    "back-to-top": {"title": "Page navigation"},
    "saved-page": {"title": "Bookmark this page"},
    "motion-feedback": {"title": "Update status", "activity_label": "Updating",
                        "messages": {"loading": "Loading", "ready": "Ready", "error": "The update failed."}},
    "timer": {"title": "Timer", "duration_seconds": 300},
    "date-picker": {"title": "Choose a date", "label": "Date"},
    "collapsible": {"title": "More information", "items": [
        {"label": "Details", "body": "Add supporting information here."},
    ]},
    "form-controls": {"title": "Form controls", "fields": [
        {"type": "autocomplete", "label": "Office", "options": ["East office", "West office"]},
        {"type": "multiselect", "label": "Topics", "options": ["Reports", "Planning"]},
        {"type": "conditional", "label": "Add a note", "followup": "Note"},
    ]},
    "dashboard-controls": {"title": "Dashboard controls", "metrics": [
        {"key": "open-items", "label": "Open items", "value": 8, "threshold": {
            "value": 10, "at_or_above": "Above the working limit", "below": "Within the working limit",
        }},
    ], "activity": ["Initial figures recorded."]},
    "empty-state": {"title": "No items", "message": "There are no items to show yet."},
    "error-state": {"title": "Unable to load", "message": "Check your information and try again."},
    "breadcrumb": {"title": "Page path", "items": [_SITE_HOME, {"label": "Current page"}]},
    "pagination": {"title": "Pages", "items": [_SITE_HOME, {"label": "Current page"}]},
    "overlay-confirm": {"title": "Confirmation", "description": "Review the action before continuing."},
    "overlay-typed-confirm": {
        "title": "Confirm an action", "description": "Type CONFIRM to proceed.", "confirmation": "CONFIRM",
    },
    "overlay-select": {"title": "Choose an option", "prompt": "Select one option.", "options": _SAMPLE_OPTIONS},
    "overlay-multi-select": {
        "title": "Choose options", "prompt": "Select the options that apply.", "options": _SAMPLE_OPTIONS,
    },
    "overlay-vote": {"title": "Vote", "prompt": "Vote for one option.", "options": _SAMPLE_OPTIONS},
    "overlay-rating": {"title": "Rating"},
    "overlay-feedback": {"title": "Feedback"},
    "overlay-report-issue": {"title": "Report an issue", "categories": _SAMPLE_OPTIONS},
    "overlay-preferences": {"title": "Preferences", "options": _SAMPLE_OPTIONS},
    "overlay-date": {"title": "Date"},
    "overlay-notice": {"title": "Notice", "message": "Add information visitors should read."},
    "overlay-welcome": {"title": "Welcome", "intro": "Welcome to this site.", "features": ["Review the overview"]},
    "overlay-shortcuts": {"title": "Shortcuts", "shortcuts": [{"label": "Move focus", "keys": ["Tab"]}]},
    "overlay-code": {"title": "Code sample", "code": "print('Hello')", "language": "Python"},
    "overlay-acknowledge": {"title": "Acknowledgement", "message": "Please review this information."},
    "overlay-detail-drawer": {
        "title": "Details", "description": "Add useful information about this item.",
        "details": [{"label": "Status", "value": "In progress"}],
    },
    "timeline": {"title": "Progress by date", "items": [
        {"label": "Initial review", "details": "Record what was decided in the review."},
    ]},
    "toast": {"title": "Status notice", "trigger": "Show notice", "message": "The local preview is ready.",
              "dismiss": "Dismiss notice"},
    "plan-comparison": {"title": "Plan comparison", "label": "Select a plan to highlight",
                        "feature_label": "Feature", "plans": ["Basic", "Plus"],
                        "rows": [{"label": "Storage", "values": ["5 GB", "10 GB"]}]},
}
_OPERATIONS = {
    "add": ({"preset"}, {"key", "content", "width"}),
    "remove": ({"key"}, set()),
    "resize": ({"key", "width"}, set()),
    "move": ({"key", "direction"}, set()),
    "reorder": ({"key", "before"}, set()),
}
_PLACEMENTS = {"breadcrumb": "before", "pagination": "after"}
_PLACEMENT_ORDER = ("before", "content", "after")
_MAX_COMPONENT_BYTES = 6 * 1024 * 1024


def component_defaults(kind):
    """Return independent starter data, or None for components needing authored input."""
    return deepcopy(_STARTERS.get(kind)) if isinstance(kind, str) else None


def _page(config, content, slug):
    if not isinstance(slug, str) or not slug:
        raise ValueError("Choose a page slug for the component edit.")
    page = next((item for item in config["pages"] if item.get("slug", item["template"]) == slug), None)
    if page is None:
        raise ValueError(f"Unknown page {slug!r}.")
    authored = content["pages"].get(slug)
    if authored is not None and not isinstance(authored, dict):
        raise ValueError(f"Page {slug!r} has invalid authored content.")
    return page, authored


def _placement(definition):
    return _PLACEMENTS.get(definition["preset"], "content")


def _ordered(definitions, sections):
    by_key = {item["key"]: item for item in definitions}
    requested = sections.get("order", [])
    prioritized = [by_key[key] for key in requested if key in by_key]
    prioritized.extend(item for item in definitions if item["key"] not in requested)
    return sorted(prioritized, key=lambda item: _PLACEMENT_ORDER.index(_placement(item)))


def list_elements(config, content, page):
    """Read configured elements in visual order, retaining their stable keys."""
    definition, authored = _page(config, content, page)
    presentation = definition.get("presentation", {})
    payloads = authored.get("presets", {}) if authored else {}
    result = []
    for item in _ordered(presentation.get("presets", []), presentation.get("sections", {})):
        key, kind = item["key"], item["preset"]
        title = payloads.get(key, {}).get("title")
        result.append({
            "key": key, "preset": kind, "width": item.get("width", "full"),
            "title": title if isinstance(title, str) else kind, "placement": _placement(item),
        })
    return result


def _validate_operation(operation):
    if not isinstance(operation, dict):
        raise ValueError("Each component edit must be an object.")
    name = operation.get("op")
    if not isinstance(name, str) or name not in _OPERATIONS:
        raise ValueError("Unknown component edit.")
    required, optional = _OPERATIONS[name]
    required = required | {"op", "page"}
    if not required <= operation.keys() or operation.keys() - required - optional:
        raise ValueError(f"Invalid fields for component edit {name!r}.")
    if "key" in operation and not is_section_key(operation["key"]):
        raise ValueError("A component key must be lowercase and hyphenated.")
    if "width" in operation and operation["width"] not in PRESET_WIDTHS:
        raise ValueError(f"Width must be one of {', '.join(PRESET_WIDTHS)}.")
    return name


def _validate_payload(payload):
    if not isinstance(payload, dict):
        raise ValueError("Component content must be an object.")
    title = payload.get("title")
    if not (isinstance(title, str) and title.strip() or isinstance(title, dict) and title.keys() == {"$data"}):
        raise ValueError("Component content needs a title.")
    try:
        encoded = json.dumps(payload, ensure_ascii=False, allow_nan=False).encode("utf-8")
    except (ValueError, TypeError, RecursionError) as error:
        raise ValueError("Component content must be valid, bounded JSON.") from error
    if len(encoded) > _MAX_COMPONENT_BYTES:
        raise ValueError("Component content exceeds the size limit.")


def _new_key(kind, definitions, authored):
    taken = {item["key"] for item in definitions}
    taken.update(item.get("key", f"section-{index}") for index, item in enumerate(authored.get("sections", []), 1)
                 if isinstance(item, dict))
    name = f"component-{kind}"
    number = 1
    while name in taken or name + "-heading" in taken:
        number += 1
        name = f"component-{kind}-{number}"
    return name


def _change_size(definition, width):
    if width == "full":
        definition.pop("width", None)
    else:
        definition["width"] = width


def _place(definitions, sections, item, operation):
    placement = _placement(item)
    ordered = _ordered(definitions, sections)
    siblings = [entry for entry in ordered if _placement(entry) == placement]
    index = siblings.index(item)
    if operation["op"] == "move":
        direction = operation["direction"]
        if direction not in ("up", "down"):
            raise ValueError("Move direction must be up or down.")
        next_index = index + (-1 if direction == "up" else 1)
        if not 0 <= next_index < len(siblings):
            raise ValueError("There is no component to move past in this area.")
        siblings.insert(next_index, siblings.pop(index))
    else:
        before = operation["before"]
        if before == item["key"]:
            return
        siblings.pop(index)
        if before is None:
            siblings.append(item)
        else:
            target = next((entry for entry in siblings if entry["key"] == before), None)
            if target is None:
                raise ValueError("Reorder target must be a component in the same area.")
            siblings.insert(siblings.index(target), item)

    positions = iter(siblings)
    definitions[:] = [next(positions) if _placement(entry) == placement else entry for entry in ordered]
    if "order" in sections:
        keys = {entry["key"] for entry in siblings}
        prioritized = iter(entry["key"] for entry in siblings)
        sections["order"] = [next(prioritized) if key in keys else key for key in sections["order"]]


def _apply(config, content, operation):
    name = _validate_operation(operation)
    slug = operation["page"]
    page, authored = _page(config, content, slug)
    if authored is None:
        authored = {}
        content["pages"][slug] = authored
    presentation = page.setdefault("presentation", {})
    definitions = presentation.setdefault("presets", [])
    payloads = authored.setdefault("presets", {})
    sections = presentation.get("sections", {})
    key = operation.get("key")
    item = next((entry for entry in definitions if entry["key"] == key), None)

    if name == "add":
        kind = operation["preset"]
        if kind == "collection-controls":
            raise ValueError("Configure collection controls with a target in the page's data bundle.")
        if not isinstance(kind, str) or kind not in VISUAL_COMPONENT_KINDS:
            raise ValueError("Choose a component from the preset registry.")
        if key is None:
            key = _new_key(kind, definitions, authored)
        if key in payloads or item is not None:
            raise ValueError(f"Component key {key!r} already exists.")
        payload = operation["content"] if "content" in operation else component_defaults(kind)
        if payload is None:
            raise ValueError(f"Supply authored content for {kind!r}.")
        _validate_payload(payload)
        item = {"preset": kind, "key": key}
        _change_size(item, operation.get("width", "full"))
        definitions.append(item)
        payloads[key] = deepcopy(payload)
    elif item is None:
        raise ValueError(f"Component {key!r} was not found on page {slug!r}.")
    elif name == "remove":
        definitions.remove(item)
        payloads.pop(key, None)
        for group in ("order", "hide"):
            if group in sections:
                sections[group] = [entry for entry in sections[group] if entry != key]
    elif name == "resize":
        _change_size(item, operation["width"])
    else:
        _place(definitions, sections, item, operation)

    if not definitions:
        presentation.pop("presets")
        authored.pop("presets")
    if not presentation:
        page.pop("presentation")
    if not authored:
        content["pages"].pop(slug)
    presentation_options(presentation, f"Page {slug!r}")


def apply_element_changes(config, content, operations):
    """Apply an ordered batch to independent documents and leave the active inputs intact."""
    if not isinstance(operations, list) or not 1 <= len(operations) <= MAX_BATCH_SIZE:
        raise ValueError(f"Supply between 1 and {MAX_BATCH_SIZE} component edits.")
    proposed_config = deepcopy(config)
    proposed_content = deepcopy(content)
    for operation in operations:
        _apply(proposed_config, proposed_content, operation)
    return proposed_config, proposed_content
