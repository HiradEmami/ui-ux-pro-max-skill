"""Validate and render opt-in presentation settings for template pages."""

from html import escape
import re

from template_presets import PRESET_KINDS, PRESET_VARIANTS, PRESET_WIDTHS


_CHOICES = {
    "composition": ("purpose", "stack", "split"),
    "density": ("compact", "comfortable", "spacious"),
    "width": ("reading", "standard", "wide"),
    "media_ratio": ("natural", "square", "landscape", "portrait"),
    "media_fit": ("contain", "cover"),
}
_SECTION_OPTIONS = ("order", "hide")
_SECTION_KEY = re.compile(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*")


PRESENTATION_CSS = """
main:is(.catalog-page, [data-specimen], [data-preview-layout])[data-presentation-width] {
  inline-size: min(var(--presentation-width), calc(100% - 2rem));
  max-inline-size: none;
}
main[data-presentation-width="reading"] { --presentation-width: 46rem; }
main[data-presentation-width="standard"] { --presentation-width: 68.75rem; }
main[data-presentation-width="wide"] { --presentation-width: 88rem; }
main.catalog-sign-in[data-presentation-width] :is(.sign-in-panel, .sign-in-secondary) {
  inline-size: min(100%, 32rem);
  justify-self: center;
}

main[data-presentation-density="compact"] {
  --presentation-gap: .875rem;
  --presentation-page-padding: 1rem 1.5rem;
  --presentation-panel-padding: .875rem;
}
main[data-presentation-density="comfortable"] {
  --presentation-gap: 1.375rem;
  --presentation-page-padding: 1.5rem 2rem;
  --presentation-panel-padding: 1.25rem;
}
main[data-presentation-density="spacious"] {
  --presentation-gap: 2rem;
  --presentation-page-padding: 2rem 3rem;
  --presentation-panel-padding: 1.75rem;
}
main:is(.catalog-page, [data-specimen], [data-preview-layout])[data-presentation-density] {
  gap: var(--presentation-gap);
  padding-block: var(--presentation-page-padding);
}
main:is(.catalog-page, [data-specimen], [data-preview-layout])[data-presentation-density]
:is([data-section-kind], .dashboard-reports, .content-featured, .landing-hero) {
  padding-block: var(--presentation-panel-padding);
}
main[data-presentation-density] .dashboard-content { gap: var(--presentation-gap); }

main[data-presentation-media-ratio="natural"] { --presentation-media-ratio: auto; }
main[data-presentation-media-ratio="square"] { --presentation-media-ratio: 1 / 1; }
main[data-presentation-media-ratio="landscape"] { --presentation-media-ratio: 4 / 3; }
main[data-presentation-media-ratio="portrait"] { --presentation-media-ratio: 3 / 4; }
main[data-presentation-media-fit="contain"] { --presentation-media-fit: contain; }
main[data-presentation-media-fit="cover"] { --presentation-media-fit: cover; }
main[data-presentation-media-ratio]
:is(.template-preset-image, .template-preset-gallery, .template-preset-slideshow,
    [data-section-kind="products"], [data-section-kind="gallery"]) img.catalog-raster {
  inline-size: 100%;
  block-size: auto;
  aspect-ratio: var(--presentation-media-ratio);
}
main[data-presentation-media-fit]
:is(.template-preset-image, .template-preset-gallery, .template-preset-slideshow,
    [data-section-kind="products"], [data-section-kind="gallery"]) img.catalog-raster {
  object-fit: var(--presentation-media-fit);
}

.catalog-page .presentation-heading {
  max-inline-size: 100%;
  padding-block-end: clamp(.75rem, 2vw, 1.25rem);
  border-block-end: 1px solid var(--color-border);
}
.catalog-page .presentation-content {
  min-inline-size: 0;
  container: template-presentation / inline-size;
}
.catalog-page :is(.presentation-areas, .presentation-secondary) {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: var(--presentation-gap, 1.25rem);
  min-inline-size: 0;
}
.catalog-page .presentation-areas :is(p, dd, blockquote) { white-space: pre-wrap; }
.catalog-page .presentation-primary { min-inline-size: 0; }
@container template-presentation (min-width: 48rem) {
  main[data-presentation-composition="split"] .presentation-areas--paired {
    grid-template-columns: minmax(0, 2fr) minmax(0, 1fr);
    align-items: start;
  }
}
"""


def presentation_options(value, scope):
    """Validate settings at one scope while leaving unset keys available for inheritance."""
    if not isinstance(value, dict):
        raise ValueError(f"{scope} presentation must be an object.")
    normalized = {}
    for option, setting in value.items():
        if option == "sections":
            normalized[option] = _section_options(setting, f"{scope} presentation sections")
            continue
        if option == "presets":
            normalized[option] = _preset_options(setting, f"{scope} presentation presets")
            continue
        choices = _CHOICES.get(option)
        if choices is None:
            raise ValueError(f"{scope} presentation has an unknown option {option!r}.")
        if setting not in choices:
            raise ValueError(f"{scope} presentation {option} must be one of {', '.join(choices)}.")
        normalized[option] = setting
    return normalized


def is_section_key(value):
    """Return whether a string can identify one section across edits."""
    return isinstance(value, str) and _SECTION_KEY.fullmatch(value) is not None


def _section_options(value, scope):
    if not isinstance(value, dict):
        raise ValueError(f"{scope} must be an object.")
    normalized = {}
    for option, keys in value.items():
        if option not in _SECTION_OPTIONS:
            raise ValueError(f"{scope} has an unknown option {option!r}.")
        if not isinstance(keys, list) or any(not is_section_key(key) for key in keys):
            raise ValueError(f"{scope} {option} must be a list of section keys.")
        if len(set(keys)) != len(keys):
            raise ValueError(f"{scope} {option} contains a duplicate section key.")
        normalized[option] = list(keys)
    return normalized


def _preset_options(value, scope):
    if not isinstance(value, list):
        raise ValueError(f"{scope} must be an array.")
    presets = []
    keys = set()
    for index, entry in enumerate(value, 1):
        if not isinstance(entry, dict) or not {"preset", "key"} <= entry.keys():
            raise ValueError(f"{scope} entry {index} must contain preset and key.")
        key, kind = entry["key"], entry["preset"]
        if not is_section_key(key):
            raise ValueError(f"{scope} entry {index} needs a lowercase hyphenated key.")
        if key in keys:
            raise ValueError(f"{scope} contains duplicate preset key {key!r}.")
        if not isinstance(kind, str) or kind not in PRESET_KINDS:
            raise ValueError(f"{scope} entry {index} names an unsupported preset.")
        allowed = {"preset", "key", "width"}
        if kind in PRESET_VARIANTS:
            allowed.add("variant")
            variants = PRESET_VARIANTS[kind]
            if "variant" in entry and entry["variant"] not in variants:
                raise ValueError(f"{scope} entry {index} variant for {kind} must be one of {', '.join(variants)}.")
        if kind == "collection-controls":
            from template_preset_collection_controls import validate_definition

            allowed.update(("target", "search_fields", "facets", "sort_fields"))
            validate_definition(entry, f"{scope} entry {index}", is_section_key)
        if entry.keys() - allowed:
            raise ValueError(f"{scope} entry {index} has unknown options.")
        if "width" in entry and entry["width"] not in PRESET_WIDTHS:
            raise ValueError(f"{scope} entry {index} width must be one of {', '.join(PRESET_WIDTHS)}.")
        keys.add(key)
        presets.append(dict(entry))
    return presets


def presentation_attributes(options):
    """Return the attributes recognized by the shared stylesheet."""
    return "".join(
        f' data-presentation-{name.replace("_", "-")}="{escape(options[name], quote=True)}"'
        for name in _CHOICES if name in options
    )


def arrange_sections(items, options):
    """Apply visibility and reading order while preserving section anchors."""
    by_key = {}
    for item in items:
        key = item[0]
        if key in by_key:
            raise ValueError(f"Duplicate section key {key!r}.")
        by_key[key] = item

    section_options = options.get("sections", {})
    order = section_options.get("order", [])
    hidden = set(section_options.get("hide", []))
    if order and options.get("composition", "purpose") == "purpose":
        raise ValueError("Presentation section order requires stack or split composition.")
    unknown = (set(order) | hidden) - by_key.keys()
    if unknown:
        raise ValueError(f"Presentation refers to unknown section keys: {', '.join(sorted(unknown))}.")

    named = set(order) | hidden
    arranged = [by_key[key] for key in order if key not in hidden]
    arranged.extend(item for key, item in by_key.items() if key not in named)
    if not arranged:
        raise ValueError("Presentation must leave at least one section visible.")
    return arranged


def compose_sections(*, title, description, action, sections, navigation, action_href=None):
    """Render preescaped content in a layout that follows the authored reading order."""
    _, _, primary_id, primary_markup = sections[0]
    action_href = action_href or f'href="#{escape(primary_id, quote=True)}"'
    supporting = "".join(item[3] for item in sections[1:])
    secondary = f'<div class="presentation-secondary">{supporting}</div>' if supporting else ""
    columns = " presentation-areas--paired" if supporting else ""
    return f'''  <header class="presentation-heading">
    <h1>{title}</h1>
    <p>{description}</p>
    <a class="catalog-button" {action_href}>{action}</a>
  </header>
  {navigation}
  <div class="presentation-content">
    <div class="presentation-areas{columns}">
      <div class="presentation-primary">{primary_markup}</div>
      {secondary}
    </div>
  </div>'''
