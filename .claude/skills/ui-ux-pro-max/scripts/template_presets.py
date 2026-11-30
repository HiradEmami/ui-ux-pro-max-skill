"""Registry of optional sections rendered alongside the native page content."""

from html import escape
from html.parser import HTMLParser
from importlib import import_module
import re

from template_locale import language_tag, ui_language
from template_preset_locale import preset_copy
from template_model import Section
from template_overlay_support import INTERACTION_OVERLAYS, OVERLAY_CSS, OVERLAY_SCRIPT, UTILITY_OVERLAYS
from template_preset_motion_content import KINDS as CONTENT_MOTION_PRESETS
from template_preset_support import photo_slots, text
from template_shop_media import MAX_PAGE_IMAGE_BYTES, _authored_photo


PRESET_KINDS = (
    "about", "contact", "appointment", "table", "chart", "image", "slideshow", "gallery",
    "faq", "pricing", "testimonials", "tabs", "cta", "newsletter", "steps", "help", "handoff", "back-to-top",
    "timer", "date-picker", "collapsible", "form-controls", "dashboard-controls",
    "empty-state", "error-state", "breadcrumb", "pagination", "collection-controls",
    *CONTENT_MOTION_PRESETS,
    "commerce-motions", "saved-page", "motion-feedback",
    *INTERACTION_OVERLAYS, *UTILITY_OVERLAYS,
)
PRESET_WIDTHS = ("full", "half", "third")
PRESET_VARIANTS = {"table": ("standard", "compact"), "pricing": ("standard", "featured")}

_PRESET_CSS = """
.template-presets {
  display: grid;
  grid-column: 1 / -1;
  grid-template-columns: minmax(0, 1fr);
  min-inline-size: 0;
  gap: var(--presentation-gap, 1.25rem);
}
main .template-preset {
  min-inline-size: 0;
  overflow-wrap: anywhere;
  padding: var(--presentation-panel-padding, clamp(.875rem, 2vw, 1.5rem));
  border: 1px solid var(--ui-border);
  border-radius: var(--ui-panel-radius);
  background: var(--ui-surface);
  color: var(--ui-surface-text);
}
.template-preset > h2 { margin-block: 0 1rem; }
.template-preset figure { margin: 0; }
.template-preset :is(img, video) { max-inline-size: 100%; }
.template-preset :focus-visible { outline: 3px solid var(--color-ring); outline-offset: 2px; }
@media (min-width: 48rem) {
  main .template-preset[data-preset-width="half"] {
    inline-size: min(100%, max(50%, 22rem));
    justify-self: start;
  }
  main .template-preset[data-preset-width="third"] {
    inline-size: min(100%, max(33.3333%, 16rem));
    justify-self: start;
  }
}
.template-presets:has(> .template-preset[data-preset-width]) {
  container: template-presets / inline-size;
  grid-template-columns: repeat(6, minmax(0, 1fr));
}
main .template-presets:where(:has(> .template-preset[data-preset-width])) > .template-preset {
  grid-column: 1 / -1;
}
main .template-presets > .template-preset[data-preset-width] {
  inline-size: auto;
  justify-self: stretch;
}
@container template-presets (min-width: 50rem) {
  main .template-presets > .template-preset[data-preset-width="half"] { grid-column: span 3; }
  main .template-presets > .template-preset[data-preset-width="third"] { grid-column: span 2; }
}
"""


class _PresetActions(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.targets = set()
        self.action_overlays = set()
        self.timer_sources = set()
        self.native_overlays = set()
        self.site_links = set()
        self.collections = set()

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if attrs.get("id"):
            self.ids.add(attrs["id"])
        if tag == "section" and attrs.get("data-preset") in (*INTERACTION_OVERLAYS, "overlay-acknowledge"):
            self.action_overlays.add(attrs.get("id"))
        if attrs.get("data-native-overlay"):
            self.native_overlays.add(attrs["data-native-overlay"])
        if "data-preset-timer" in attrs and attrs.get("data-timer-overlay"):
            self.timer_sources.add(attrs["data-timer-overlay"])
        if "data-collection-controls" in attrs:
            self.collections.add(attrs["aria-controls"])
        if tag == "a":
            href = attrs.get("href", "")
            if "data-preset-action" in attrs and href.startswith("#"):
                self.targets.add(href[1:])
            if "data-preset-nav-link" in attrs:
                self.site_links.add(href)


def validate_preset_actions(body):
    """Reject a local preset action whose target is absent from the assembled page."""
    if not any(marker in body for marker in ("data-preset-action", "data-timer-overlay", "data-collection-controls")):
        return
    links = _PresetActions()
    links.feed(body)
    links.close()
    missing = links.targets - links.ids
    if missing:
        raise ValueError("Preset links refer to missing page targets: " + ", ".join(sorted(missing)) + ".")
    invalid_sources = links.timer_sources - links.action_overlays
    if invalid_sources:
        raise ValueError("Timer start requires a visible action overlay: " + ", ".join(sorted(invalid_sources)) + ".")
    missing_collections = links.collections - links.ids
    if missing_collections:
        raise ValueError("Collection controls require a visible target: " + ", ".join(sorted(missing_collections)) + ".")


def validate_site_preset_links(body, pages):
    """Validate generated-site destinations before writing any output."""
    if " data-preset-nav-link" not in body:
        return
    links = _PresetActions()
    links.feed(body)
    links.close()
    available = {"../../index.html", *(f"../{slug}/index.html" for slug, _ in pages)}
    missing = links.site_links - available
    if missing:
        raise ValueError("Preset navigation refers to missing site pages: " + ", ".join(sorted(missing)) + ".")


def prepare_preset_page(body, rtl):
    if 'data-preset="back-to-top"' in body:
        label = preset_copy(rtl, "page_top", "Start of page", "ابتدای صفحه")
        language = ui_language(rtl)
        direction = "rtl" if rtl else "ltr"
        body = (
            f'<div class="template-page-top" id="template-page-top" tabindex="-1" '
            f'lang="{language}" dir="{direction}">{label}</div>' + body
        )
    validate_preset_actions(body)
    return body


def _module(kind):
    if kind in INTERACTION_OVERLAYS:
        return import_module("template_overlay_interactions")
    if kind in UTILITY_OVERLAYS:
        return import_module("template_overlay_utilities")
    if kind in CONTENT_MOTION_PRESETS:
        return import_module("template_preset_motion_content")
    return import_module("template_preset_" + kind.replace("-", "_"))


def preset_styles(kinds):
    """Return shared styles for the chosen presets."""
    selected = set(kinds)
    if not selected:
        return ""
    modules = tuple(dict.fromkeys(_module(kind) for kind in PRESET_KINDS if kind in selected))
    css = _PRESET_CSS + "\n".join(module.CSS for module in modules)
    if "gallery" in selected and "slideshow" not in selected:
        css += _module("slideshow").CSS
    if selected.intersection((*INTERACTION_OVERLAYS, *UTILITY_OVERLAYS)):
        css += OVERLAY_CSS
    return css


def preset_scripts(body):
    """Find behavior required by the rendered page, after hidden sections are removed."""
    visible = set(re.findall(r'\sdata-preset="([a-z-]+)"', body))
    if " data-collection-controls " not in body:
        visible.discard("collection-controls")
    if 'class="preset-tabs-controls"' not in body:
        visible.discard("tabs")
    if 'class="preset-slideshow-controls"' in body:
        visible.add("slideshow")
    else:
        visible.discard("slideshow")
    scripts = {}
    for kind in PRESET_KINDS:
        if kind in visible:
            script = getattr(_module(kind), "SCRIPT", "").strip()
            if script:
                scripts[kind] = script
    if " data-collection-sort>" in body:
        scripts["collection-sort"] = _module("collection-controls").SORT_SCRIPT.strip()
    needs_overlay_script = any(marker in body for marker in (
        " data-template-overlay ", " data-native-overlay-link",
    ))
    if not needs_overlay_script and " data-native-overlay=" in body and " data-preset-action" in body:
        # Links keep their native fragment fallback. An explicit preset action
        # also opens its target popover when the enhancement is available.
        links = _PresetActions()
        links.feed(body)
        links.close()
        needs_overlay_script = bool(links.targets & links.native_overlays)
    if needs_overlay_script:
        scripts["overlays"] = OVERLAY_SCRIPT.strip()
    return scripts


def page_navigation_sections(sections):
    """Separate page breadcrumbs and pagination from the arranged content."""
    breadcrumbs, content, pagination = [], [], []
    for item in sections:
        _, section, _, markup = item
        if not markup:
            continue
        if section.kind == "preset-breadcrumb":
            breadcrumbs.append(markup)
        elif section.kind == "preset-pagination":
            pagination.append(markup)
        else:
            content.append(item)
    return "".join(breadcrumbs), content, "".join(pagination)


def render_preset_sections(definitions, content, rtl, *, collection_controls=None, collection_records=None):
    """Build compatible, stable sections from selected presets and their content."""
    if not isinstance(content, dict) or any(not isinstance(key, str) for key in content):
        raise ValueError("content.presets must be an object keyed by preset key.")
    selected = {definition["key"] for definition in definitions}
    missing = selected - content.keys()
    if missing:
        raise ValueError(f"content.presets is missing: {', '.join(sorted(missing))}.")
    unknown = content.keys() - selected
    if unknown:
        raise ValueError(f"content.presets has unconfigured keys: {', '.join(sorted(unknown))}.")

    sections = []
    identifiers = set()
    collection_controls = collection_controls or {}
    collection_records = collection_records or {}
    language = language_tag(rtl)
    image_bytes = 0
    for definition in definitions:
        key = definition["key"]
        kind = definition["preset"]
        payload = content[key]
        field = f"content.presets.{key}"
        if not isinstance(payload, dict):
            raise ValueError(f"{field} must be an object.")
        title = payload.get("title")
        label = text(title, f"{field}.title")
        for value, location in photo_slots(payload, field):
            image = _authored_photo(value, location)
            if image is None:
                raise ValueError(f"{location} must contain a source and alternative text.")
            image_bytes += image.byte_count
            if image_bytes > MAX_PAGE_IMAGE_BYTES:
                raise ValueError("A page may contain at most 4 MiB of images.")
        section_id = f"template-section-{key}"
        section_ids = {section_id, f"{section_id}-heading"}
        if identifiers & section_ids:
            raise ValueError(f"Preset key {key!r} conflicts with another preset heading or section ID.")
        identifiers.update(section_ids)
        try:
            renderer = _module(kind).render
            fields = {name: value for name, value in payload.items() if name != "title"}
            if kind.startswith("overlay-"):
                body = renderer(kind, fields, section_id, rtl, title=title)
            elif kind in CONTENT_MOTION_PRESETS:
                body = renderer(kind, fields, section_id)
            elif kind == "collection-controls":
                body = renderer(collection_controls[key], rtl)
            elif kind == "table" and key in collection_records:
                body = renderer(fields, section_id, rtl, record_attributes=collection_records[key])
            else:
                body = renderer(fields, section_id, rtl)
        except ValueError as error:
            raise ValueError(f"{field}: {error}") from error
        section_kind = "table" if kind == "table" else f"preset-{kind}"
        markup = ""
        if body:
            # Page navigation has its own landmark and is separate from the
            # content sections listed in the site's on-page navigation.
            tag = "div" if kind in {"breadcrumb", "pagination"} else "section"
            width = definition.get("width", "full")
            sizing = f' data-preset-width="{width}"' if width in PRESET_WIDTHS[1:] else ""
            variant = definition.get("variant", "standard")
            treatment = f' data-preset-variant="{escape(variant)}"' if variant != "standard" else ""
            markup = (
                f'<{tag} id="{section_id}" class="template-preset template-preset-{kind}" tabindex="-1" '
                f'aria-labelledby="{section_id}-heading" lang="{language}" data-section-kind="{section_kind}" '
                f'data-preset="{kind}"{sizing}{treatment}><h2 id="{section_id}-heading">{label}</h2>{body}</{tag}>'
            )
        sections.append((key, Section(section_kind, title, ()), section_id, markup))
    return sections, image_bytes
