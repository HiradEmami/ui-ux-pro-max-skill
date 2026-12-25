"""Render an editable offline HTML page from a brief or a folder of page inputs."""

import argparse
import json
import math
import re
import sys
from copy import deepcopy
from dataclasses import asdict
from html import escape
from pathlib import Path


def _from_facts():
    """Say whether the command line asks for a page from notes."""
    return any(re.match(r"--facts(?:=|\Z)", word) for word in sys.argv[1:])


if __name__ == "__main__" and _from_facts():       # before the imports below, which take a second and are not needed
    from template_starter_facts import main as _make_from_facts
    _make_from_facts()
    sys.exit()

from design_system import _write_persisted_file, generate_design_system
from palette_specimens import DASHBOARD_STYLE, dashboard_specimen
from preview import format_preview_html
from product_delivery_catalog import (
    EXAMPLE as DELIVERY_CATALOG_EXAMPLE, STYLE as DELIVERY_CATALOG_STYLE,
    TITLE as DELIVERY_CATALOG_TITLE, product_delivery_specimen,
)
from product_delivery_catalog_runtime import SCRIPT as DELIVERY_CATALOG_SCRIPT, STYLE as DELIVERY_RUNTIME_STYLE
from template_catalog import CATALOG, TEMPLATES
from template_library import (
    CATALOG_BASE_JS, CATALOG_STYLE, SECTION_OPTIONAL_FIELDS, catalog_page_style, catalog_specimen,
    catalog_redesign_styles, catalog_workflow_styles, template_example,
)
from template_redesign_editorial import CONTENT_STYLE, LANDING_STYLE, content_specimen, landing_specimen
from template_redesign_workspaces import DASHBOARD_CSS, redesign_dashboard

from template_locale import resolve_locale, use_locale
from template_localized_value import SCRIPT as LOCALIZED_VALUE_SCRIPT
from template_motion import MOTION_STYLES, motion_scripts
from template_presentation import PRESENTATION_CSS, is_section_key, presentation_attributes, presentation_options
from template_preset_collection_controls import prepare_collections
from template_presets import (
    page_navigation_sections, prepare_preset_page, preset_scripts, preset_styles, render_preset_sections,
)
from template_describe import describe_json, describe_text
from template_motion_profiles import (
    list_profiles, page_needs_script, profile_css, profile_script,
)
from template_themes import (
    THEME_SLOTS, apply_theme, check_rendered_look, list_themes, resolve_look, theme_summary, uncertain_pairs,
)


_TITLE_DESCRIPTION = {"title": str, "description": str}
_LANDING_CONTENT = {**_TITLE_DESCRIPTION, "action": str, "features": [_TITLE_DESCRIPTION]}
_DASHBOARD_CONTENT = {
    **_TITLE_DESCRIPTION, "action": str, "metrics": [{"label": str, "value": (str, int, float, dict, type(None))}],
    "reports": [{"name": str, "owner": str, "status": str}],
}
_DASHBOARD_OPTIONAL = {"reports_title": str, "attention": [{"title": str, "status": str, "detail": str, "url": str}]}
_LAYOUTS = {
    "dashboard": (dashboard_specimen, DASHBOARD_STYLE, _DASHBOARD_CONTENT),
    "landing": (landing_specimen, LANDING_STYLE, _LANDING_CONTENT),
    # The catalog validates its own optional fields and stable page keys.
    "product-delivery-catalog": (product_delivery_specimen, DELIVERY_CATALOG_STYLE + DELIVERY_RUNTIME_STYLE, None),
    "content": (
        content_specimen, CONTENT_STYLE,
        {**_TITLE_DESCRIPTION, "featured": _TITLE_DESCRIPTION, "articles": [_TITLE_DESCRIPTION]},
    ),
}

_BUILTIN_EXAMPLES = {
    "product-delivery-catalog": DELIVERY_CATALOG_EXAMPLE,
    "dashboard": {
        "title": "Operations dashboard", "description": "Track the health of the service.",
        "action": "Review reports",
        "metrics": [
            {"label": "Open reports", "value": 4},
            {"label": "Awaiting sign-off", "value": 2},
            {"label": "Ready to deliver", "value": 5},
        ],
        "reports": [
            {"name": "Weekly activity", "owner": "Operations", "status": "Ready"},
            {"name": "Release readiness", "owner": "Delivery", "status": "In review"},
            {"name": "Dependency review", "owner": "Engineering", "status": "Waiting for owner"},
        ],
        "attention": [
            {"title": "Release sign-off", "status": "Decision due", "detail": "Confirm the test evidence before the next delivery window.",
             "url": "#dashboard-reports"},
            {"title": "Dependency owner", "status": "Waiting for owner", "detail": "Confirm who owns the outstanding integration check.",
             "url": "#dashboard-reports"},
        ],
    },
    "landing": {
        "title": "Plan the team’s work", "description": "Keep decisions and deadlines in view.",
        "action": "Explore features",
        "features": [{"title": "Weekly planning", "description": "Choose the next three priorities."}],
    },
    "content": {
        "title": "Field notes", "description": "Practical guides from the team.",
        "featured": {"title": "Plan a first release", "description": "Start with what readers need."},
        "articles": [{"title": "Review the draft", "description": "Make each heading earn its place."}],
    },
}
_BUILTIN_INDEX = (
    {"key": "product-delivery-catalog", "family": "Release and delivery", "title": DELIVERY_CATALOG_TITLE,
     "description": "Collect a full delivery report in chapters with addressable pages, evidence, and sources."},
    {"key": "dashboard", "family": "Workspaces", "title": "Operations dashboard",
     "description": "Summarize key figures, trends, and recent reports."},
    {"key": "landing", "family": "Product", "title": "Product landing page",
     "description": "Introduce a product and highlight its main capabilities."},
    {"key": "content", "family": "Publishing", "title": "Editorial homepage",
     "description": "Lead with a featured story and show recent articles."},
)
_CATALOG_SECTION = {"kind": str, "title": str, "rows": [[(str, dict, type(None))]]}
_CATALOG_CONTENT = {
    **_TITLE_DESCRIPTION, "action": str,
    "sections": [_CATALOG_SECTION],
}


def library_index():
    return [dict(entry) for entry in _BUILTIN_INDEX] + [
        {"key": item.key, "family": item.family, "title": item.title, "description": item.description}
        for item in CATALOG
    ]


def page_example(key):
    if key in TEMPLATES:
        return template_example(key)
    return deepcopy(_BUILTIN_EXAMPLES[key])


def _validate(value, schema, field):
    if isinstance(schema, dict):
        if not isinstance(value, dict):
            raise ValueError(f"{field} must be an object")
        missing = schema.keys() - value.keys()
        unknown = value.keys() - schema.keys()
        if schema is _CATALOG_SECTION:
            # The catalog renderer validates optional fields against the complete section.
            unknown.difference_update(SECTION_OPTIONAL_FIELDS)
        if schema is _CATALOG_CONTENT or schema is _LANDING_CONTENT:
            unknown.discard("action_url")
        optional = _DASHBOARD_OPTIONAL if schema is _DASHBOARD_CONTENT else {}
        unknown.difference_update(optional)
        if missing or unknown:
            messages = []
            if missing:
                messages.append("missing " + ", ".join(sorted(missing)))
            if unknown:
                messages.append("unexpected " + ", ".join(sorted(unknown)))
            raise ValueError(f"{field}: {'; '.join(messages)}")
        for key, child in schema.items():
            _validate(value[key], child, f"{field}.{key}")
        for key in optional.keys() & value.keys():
            _validate(value[key], optional[key], f"{field}.{key}")
        return
    if isinstance(schema, list):
        if not isinstance(value, list):
            raise ValueError(f"{field} must be an array")
        for index, item in enumerate(value):
            _validate(item, schema[0], f"{field}[{index}]")
        return
    allowed = schema if isinstance(schema, tuple) else (schema,)
    if type(value) not in allowed:
        raise ValueError(f"{field} must be " + " or ".join(
            {str: "text", int: "an integer", float: "a number", dict: "a typed value", type(None): "null"}[kind]
            for kind in allowed
        ))
    if isinstance(value, str):
        if not value.strip():
            raise ValueError(f"{field} cannot be blank")
        try:
            value.encode("utf-8")
        except UnicodeEncodeError as error:
            raise ValueError(f"{field} contains invalid Unicode") from error
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError(f"{field} must be finite")


def _prepare_page(layout, content, rtl, *, dashboard_sidebar=True,
                  section_navigation=True, shared_catalog_styles=False, presentation=None,
                  brand=None, brand_src=None, refine_default=True):
    options = {} if presentation is None else presentation_options(presentation, "Page")
    definitions = options.get("presets", ())
    preset_content = {}
    if isinstance(content, dict) and "presets" in content:
        preset_content = content["presets"]
        content = {key: value for key, value in content.items() if key != "presets"} or None
    if layout in TEMPLATES and content is not None:
        _validate(content, _CATALOG_CONTENT, "content")
    if any(definition["preset"] == "collection-controls" for definition in definitions):
        if not isinstance(preset_content, dict):
            raise ValueError("content.presets must be an object keyed by preset key.")
        sections = content["sections"] if layout in TEMPLATES and content is not None else ()
        controls, records = prepare_collections(definitions, preset_content, sections, is_section_key)
    else:
        controls, records = {}, {}
    presets, preset_image_bytes = render_preset_sections(
        definitions, preset_content, rtl, collection_controls=controls, collection_records=records,
    )
    if layout in TEMPLATES:
        body = catalog_specimen(
            layout, rtl=rtl, content=content, include_scripts=False,
            include_navigation=section_navigation, presentation=options,
            preset_sections=presets, preset_image_bytes=preset_image_bytes, collection_records=records,
        )
        stylesheet = CATALOG_STYLE + catalog_page_style(layout)
        if not shared_catalog_styles:
            stylesheet += catalog_workflow_styles((layout,)) + catalog_redesign_styles((layout,))
        default_title = TEMPLATES[layout].title
    else:
        if options.get("composition", "purpose") != "purpose" or options.get("sections"):
            raise ValueError(f"Template {layout!r} uses its native content layout. Choose only density and width.")
        specimen, stylesheet, schema = _LAYOUTS[layout]
        if content is not None and schema is not None:
            _validate(content, schema, "content")
        if layout == "dashboard" and not dashboard_sidebar:
            body = specimen(rtl=rtl, content=content, sidebar=False)
        elif layout == "product-delivery-catalog":
            body = specimen(rtl=rtl, content=content, brand=brand, brand_src=brand_src)
        else:
            body = specimen(rtl=rtl, content=content)
        if layout == "dashboard":
            body = redesign_dashboard(body).replace('<main ', '<main data-redesign-track="workspaces" ', 1)
            stylesheet += DASHBOARD_CSS
        elif layout in ("landing", "content"):
            body = body.replace('<main ', '<main data-redesign-track="editorial" ', 1)
        if options:
            body = body.replace("<main ", "<main" + presentation_attributes(options) + " ", 1)
        breadcrumbs, preset_content_sections, pagination = page_navigation_sections(presets)
        if breadcrumbs:
            main_start = body.index(">") + 1
            body = body[:main_start] + breadcrumbs + body[main_start:]
        if preset_content_sections:
            markup = "".join(item[3] for item in preset_content_sections)
            body = body.replace("</main>", f'<div class="template-presets">{markup}</div></main>', 1)
        if pagination:
            body = body.replace("</main>", f"{pagination}</main>", 1)
        default_title = DELIVERY_CATALOG_TITLE if layout == "product-delivery-catalog" else None
    if not shared_catalog_styles:
        if options:
            stylesheet += PRESENTATION_CSS
        stylesheet += preset_styles(definition["preset"] for definition in definitions)
    if refine_default and options.get("composition", "purpose") == "purpose":
        from template_fieldwork import fieldwork_styles

        refined = fieldwork_styles(layout)
        if refined:
            body = body.replace("<main ", f'<main data-fieldwork-page="{layout}" ', 1)
            stylesheet += "\n" + refined
    return body, stylesheet, default_title


def _page_scripts(body):
    """Return named scripts for interactions that need JavaScript on this page."""
    scripts = {}
    if '<form class="catalog-form"' in body:
        scripts["forms"] = CATALOG_BASE_JS.strip()
    if 'data-specimen="product-delivery-catalog"' in body:
        scripts["product-delivery-catalog"] = DELIVERY_CATALOG_SCRIPT.strip()
    if ' data-uipro-value="' in body:
        scripts["localized-values"] = LOCALIZED_VALUE_SCRIPT.strip()
    scripts.update(preset_scripts(body))
    scripts.update(motion_scripts(body))
    return scripts


def _page_design(brief, project_name, *, brand_colors=None, palette_mode=None, palette_id=None):
    result = generate_design_system(
        brief,
        project_name=project_name,
        brand_colors=brand_colors,
        generate_palettes=bool(brand_colors or palette_mode or palette_id),
        palette_mode=palette_mode,
        palette_id=palette_id,
    )
    design = result["design_system"]
    if not design:
        raise ValueError("No palette qualifies for the requested page. Try a different brand color or mode.")
    typography = {**(design.get("typography") or {}), "google_fonts_url": ""}
    return {**design, "typography": typography}


_SLOT_WORDS = {
    "section": re.compile(r"\bsection\b"),
    "card": re.compile(r"card|\barticle\b"),
    "heading": re.compile(r"\bh[1-4]\b"),
}


def decorated_slots(look):
    """Return the slot names a look decorates, for a motion profile's content-visibility rule.

    ``look`` is a ``Look`` from ``resolve_look``, or None. Its decorations are the theme's own and the ones
    its decoration set placed. A decoration on a named slot counts that slot. A decoration on a literal
    selector counts the section, card and heading slots that the selector text mentions (``main section > h2``
    is section and heading).
    """
    if look is None:
        return frozenset()
    slots = set()
    for _, target in look.decorations:
        if target in THEME_SLOTS:
            slots.add(target)
            continue
        slots.update(name for name, pattern in _SLOT_WORDS.items() if pattern.search(target))
    return frozenset(slots)


def render_page(brief, layout, *, content=None, rtl=None, language=None, brand_colors=None,
                palette_mode=None, palette_id=None, presentation=None, brand=None, brand_profile=None,
                author_css=(), authored_composition=False, design_theme=None, motion_profile=None,
                decoration_set=None):
    look = resolve_look(design_theme, decoration_set, motion_profile)
    theme_id, motion_id = look.theme_id, look.motion_profile
    if brand_profile is not None:
        from template_brand_profile import load_brand_profile

        if brand is not None:
            raise ValueError("Choose either a brand object or a brand profile.")
        brand = load_brand_profile(brand_profile)
    if brand is not None:
        from template_brand import Brand

        if not isinstance(brand, Brand):
            brand = Brand.from_mapping(brand)
    locale = resolve_locale(language, rtl)
    with use_locale(locale):
        body, stylesheet, default_title = _prepare_page(
            layout, content, locale.rtl, presentation=presentation, brand=brand,
            refine_default=not authored_composition,
        )
        body = prepare_preset_page(body, locale.rtl)
        scripts = _page_scripts(body)
    if brand is not None:
        from template_brand import BRAND_STYLE, brand_details, brand_mark

        stylesheet += BRAND_STYLE
        if layout != "product-delivery-catalog":
            body = (
                '<header class="standalone-brand">'
                f'<div class="brand-identity">{brand_mark(brand)}<bdi>{escape(brand.name)}</bdi></div>'
                f'{brand_details(brand)}</header>{body}'
            )
            stylesheet += """
.standalone-brand {
  max-inline-size: 80rem;
  margin-inline: auto;
  padding: .85rem clamp(1rem, 4vw, 2rem);
  border-block-end: 1px solid var(--color-border);
}
"""
    if scripts:
        body += "\n<script>\n" + "\n\n".join(scripts.values()) + "\n</script>\n"
    if motion_id is not None:
        runtime = profile_script(motion_id)
        if runtime and page_needs_script(motion_id, body):
            body += "\n<script>\n" + runtime.strip().replace("</script", "<\\/script") + "\n</script>\n"
    # Standalone exports embed CSS. Prevent authored strings from ending the style element.
    stylesheet += "\n" + MOTION_STYLES + "\n"
    motion_stylesheet = ""
    if motion_id is not None:
        motion_stylesheet = re.sub(
            r"</style", r"<\\/style", profile_css(motion_id, decorated_slots=decorated_slots(look)),
            flags=re.IGNORECASE,
        )
        if theme_id is None:
            stylesheet += motion_stylesheet
            motion_stylesheet = ""
    author_stylesheet = "".join(re.sub(r"</style", r"<\\/style", css, flags=re.IGNORECASE) for css in author_css)
    if theme_id is None:
        stylesheet += author_stylesheet
        author_stylesheet = ""
    title = content.get("title") if content is not None else None
    design = _page_design(
        brief, title if title is not None else brand.name if brand is not None else default_title,
        brand_colors=brand_colors, palette_mode=palette_mode, palette_id=palette_id,
    )
    theme_stylesheet = ""
    if theme_id is not None:
        design, theme_stylesheet = apply_theme(theme_id, design, brand_colors=brand_colors, look=look)
        theme_stylesheet = re.sub(r"</style", r"<\\/style", theme_stylesheet, flags=re.IGNORECASE)
    html = format_preview_html(
        design,
        specimen_html=body,
        specimen_css=stylesheet,
        specimen_language=locale.language,
        specimen_direction="rtl" if locale.rtl else "ltr",
        specimen_title_only=locale.explicit or brand is not None,
        specimen_brand=brand,
        specimen_in_frame=False,
        specimen_design_theme=theme_id,
        specimen_theme_css=theme_stylesheet,
        specimen_author_css=author_stylesheet,
        specimen_motion_profile=motion_id,
        specimen_motion_css=motion_stylesheet,
    )
    # Targets that may overlap but are not proven to are settled here, on the real page. A look with none
    # (no theme, boring-default, the shipped themes, every decoration set) parses nothing.
    check_rendered_look(look, html, f"template {layout!r}")
    return html



def check_theme_on_templates(design_theme, keys=None, *, brief="B2B analytics SaaS", decoration_set=None,
                             motion_profile=None):
    """Render templates with a theme and return the clashes its decorations have on them: ``{template: message}``.

    ``check_theme`` rejects only decorations that certainly share an element. Decorations on targets that
    may overlap are settled on a rendered page, which ``render_page`` and ``export_site`` do for you. This helper
    asks the same question of many templates at once, for example to test a new theme. ``keys`` defaults to
    every template. The result is empty when the theme is clean; and when the look has no uncertain pair
    nothing is rendered at all.
    """
    look = resolve_look(design_theme, decoration_set, motion_profile)
    if look.theme_id is None or not uncertain_pairs(tuple(look.decorations)):
        return {}
    clashes = {}
    for key in ([entry["key"] for entry in library_index()] if keys is None else keys):
        try:
            render_page(brief, key, design_theme=design_theme, decoration_set=decoration_set,
                        motion_profile=motion_profile)
        except ValueError as error:
            if not str(error).startswith("Design theme "):
                raise
            clashes[key] = str(error)
    return clashes

_BUNDLE_RENDER_FIELDS = {"brief", "language", "rtl", "brand_colors", "palette_mode", "palette_id"}


def _bundle_render_settings(config):
    """Validate settings shared by single-page and site data folders."""
    settings = {key: config[key] for key in _BUNDLE_RENDER_FIELDS if key in config}
    if "brief" not in settings:
        raise ValueError("config.json must contain brief")
    for key in ("brief", "palette_id"):
        if key in settings:
            _validate(settings[key], str, f"config.json.{key}")
    if "rtl" in settings and type(settings["rtl"]) is not bool:
        raise ValueError("config.json.rtl must be true or false")
    if "language" in settings:
        _validate(settings["language"], str, "config.json.language")
        settings["language"] = resolve_locale(settings["language"], settings.get("rtl")).language
    if "brand_colors" in settings:
        colors = settings["brand_colors"]
        _validate(colors, [str], "config.json.brand_colors")
        if not colors:
            raise ValueError("config.json.brand_colors must contain at least one color")
    if "palette_mode" in settings and settings["palette_mode"] not in ("light", "dark"):
        raise ValueError("config.json.palette_mode must be light or dark")
    return settings


def _bundle_brand(bundle, brand_profile=None):
    """Read one identity from the data bundle or from an explicitly supplied profile."""
    config = bundle.config
    if "brand_profile" in config or brand_profile is not None:
        from template_brand_profile import load_brand_profile

        if "brand" in config or ("brand_profile" in config and brand_profile is not None):
            raise ValueError("Choose one brand source: config.json.brand, config.json.brand_profile, or --brand-profile.")
        if "brand_profile" in config:
            brand_profile = bundle.resolve_profile_path(config["brand_profile"], "config.json.brand_profile")
        return load_brand_profile(brand_profile)
    if "brand" in config:
        from template_brand import Brand

        return Brand.from_mapping(config["brand"], field="config.json.brand", resolve_image=bundle.resolve_image)


def render_page_data(data_dir, *, brand_profile=None):
    """Render a standalone page from separate presentation and content JSON."""
    from template_data_bundle import PAGE_STYLE_FILES, load_data_bundle

    bundle = load_data_bundle(data_dir)
    config = bundle.config
    unknown = config.keys() - _BUNDLE_RENDER_FIELDS - {
        "template", "presentation", "brand", "brand_profile", "design_theme", "motion_profile", "decoration_set",
    }
    if unknown:
        raise ValueError("config.json has unexpected fields: " + ", ".join(sorted(unknown)))
    settings = _bundle_render_settings(config)
    # resolve_look checks the three look fields, so the errors name config.json. The raw values go on:
    # render_page resolves them again, and "none" must not reach it as None, which means the theme default.
    resolve_look(config.get("design_theme"), config.get("decoration_set"), config.get("motion_profile"),
                 prefix="config.json.")
    for key in ("design_theme", "decoration_set", "motion_profile"):
        if key in config:
            settings[key] = config[key]
    settings["brand"] = _bundle_brand(bundle, brand_profile)
    template = config.get("template")
    if not isinstance(template, str) or template not in (*_LAYOUTS, *TEMPLATES):
        raise ValueError("config.json.template must name a known template")

    if bundle.content.keys() - {"content"}:
        raise ValueError("content.json accepts only the content field")
    content = bundle.content.get("content")
    if content is not None:
        if not isinstance(content, dict):
            raise ValueError("content.json.content must be an object or null")
        content = bundle.resolve_content(content, "content.json.content")
    presentation = presentation_options(config["presentation"], "config.json") if "presentation" in config else None
    page_styles = bundle.read_styles(template)
    author_css = (*bundle.read_styles().values(), *page_styles.values())
    return render_page(layout=template, content=content, presentation=presentation, author_css=author_css,
                       authored_composition=PAGE_STYLE_FILES[1] in page_styles, **settings)


def main():
    if _from_facts():
        from template_starter_facts import main as make_from_facts
        return make_from_facts()
    from template_starter import KINDS as STARTERS, help_text as starters_text, run as make_starter

    parser = argparse.ArgumentParser(description=__doc__, epilog=(
        "Quick start: render_page.py --facts notes.md makes a finished page from notes in simple Markdown (- reads them from the standard input). "
        'render_page.py "what the page is about" picks a starter page and writes it with example words in a JSON file. '
        "--starters lists the starter pages and everything they can hold."))
    layouts = (*_LAYOUTS, *TEMPLATES)
    parser.add_argument("brief", nargs="?", help="Product or page brief used by the design-system generator")
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--layout", choices=(*STARTERS, *layouts), metavar="TEMPLATE",
                        help="Render one starter page or template; omit it to let the brief choose a starter page")
    action.add_argument("--data-dir", type=Path, help="Read config.json, content.json and local assets from this folder")
    action.add_argument("--list", dest="list_templates", action="store_true", help="List available templates")
    action.add_argument("--example", choices=layouts, metavar="TEMPLATE", help="Print editable example JSON")
    action.add_argument("--list-themes", dest="list_design_themes", action="store_true",
                        help="List the design themes for --design-theme")
    action.add_argument("--list-motion-profiles", dest="list_motion_profiles", action="store_true",
                        help="List the motion profiles for --motion-profile")
    action.add_argument("--describe", action="store_true",
                        help="Describe the templates, themes, motion profiles, decoration sets and materials")
    action.add_argument("--starters", action="store_true",
                        help="List the starter pages with their section types, colours and drawings")
    parser.add_argument("--json", action="store_true",
                        help="Print a JSON list with --list, --list-themes or --list-motion-profiles, or JSON with --describe")
    parser.add_argument("--content", help="Path of a UTF-8 JSON file with the page's words; omit it for the built-in example")
    parser.add_argument("--facts", metavar="FILE", help="Make a finished starter page from a text file with notes, or - for the standard input")
    parser.add_argument("--output", type=Path, help="Destination HTML file")
    parser.add_argument("--language", help="Page language tag, such as ar, de-DE, or ja")
    direction = parser.add_mutually_exclusive_group()
    direction.add_argument("--rtl", dest="rtl", action="store_true", default=None, help="Use right-to-left layout")
    direction.add_argument("--ltr", dest="rtl", action="store_false", default=None, help="Use left-to-right layout")
    parser.add_argument("--brand-color", action="append", help="HEX seed or ROLE=HEX, repeatable")
    parser.add_argument("--brand-profile", type=Path, help="Read a shared brand from a local JSON file")
    parser.add_argument("--palette-mode", choices=("light", "dark"))
    parser.add_argument("--palette-id", help="Select an eligible palette from the same brief and seeds")
    parser.add_argument("--design-theme", metavar="THEME",
                        help="Render with a design theme (see --list-themes); boring-default keeps the original look")
    parser.add_argument("--decoration-set", metavar="SET",
                        help="Add a decoration set (see --describe); none turns off the theme's default set")
    parser.add_argument("--motion-profile", metavar="PROFILE",
                        help="Add a motion profile (see --list-motion-profiles); none also turns off a theme's default")
    parser.add_argument("--force", action="store_true", help="Replace an existing HTML output")
    args, extra = parser.parse_known_args()
    if extra:
        if args.brief and args.layout not in layouts and args.data_dir is None and not any(word.startswith("-") for word in extra):
            parser.exit(2, f'Not written: put the whole sentence in quotes, such as "{" ".join([args.brief, *extra])}".\n')
        parser.error(f"unrecognized arguments: {' '.join(extra)}")
    if args.json and not (args.list_templates or args.list_design_themes or args.list_motion_profiles or args.describe):
        parser.error("--json requires --list")
    if (args.list_templates or args.example or args.list_design_themes or args.list_motion_profiles or args.describe
            or args.starters):
        read_mode = (
            "--starters" if args.starters else "--describe" if args.describe else "--list" if args.list_templates else "--list-themes" if args.list_design_themes
            else "--list-motion-profiles" if args.list_motion_profiles else "--example"
        )
        if any((args.brief is not None, args.content, args.output, args.rtl is not None,
                args.language is not None, args.brand_color, args.brand_profile,
                args.palette_mode, args.palette_id, args.design_theme, args.motion_profile,
                args.decoration_set is not None, args.force)):
            parser.error(f"{read_mode} does not accept rendering options. Use --layout to render HTML.")
    if args.starters:
        print(starters_text(sys.argv[0]))
        return
    if args.describe:
        print(describe_json(site=False) if args.json else describe_text(site=False))
        return
    if args.list_motion_profiles:
        profiles = list_profiles()
        if args.json:
            print(json.dumps({"profiles": [asdict(profile) for profile in profiles]}, ensure_ascii=True, indent=2))
        else:
            for profile in profiles:
                print(f"{profile.id:20} {profile.name}: {profile.summary}")
        return
    if args.list_design_themes:
        themes = list_themes()
        if args.json:
            print(json.dumps({"themes": [theme_summary(theme) for theme in themes]}, ensure_ascii=True, indent=2))
        else:
            for theme in themes:
                print(f"{theme.id:20} {theme.name}: {theme.summary}")
        return
    if args.list_templates:
        entries = library_index()
        if args.json:
            print(json.dumps({"templates": entries}, ensure_ascii=True, indent=2))
        else:
            for entry in entries:
                print(f'{entry["key"]:25} {entry["family"]:12} {entry["title"]}')
        return
    if args.example:
        print(json.dumps(page_example(args.example), ensure_ascii=True, indent=2))
        return
    if args.data_dir is not None:
        if args.output is None:
            parser.error("--data-dir requires --output.")
        if any((args.brief is not None, args.content is not None, args.rtl is not None,
                args.language is not None, args.brand_color, args.palette_mode, args.palette_id,
                args.design_theme is not None, args.motion_profile is not None, args.decoration_set is not None)):
            parser.error("--data-dir supplies page settings. It accepts --output, --brand-profile, and --force.")
    elif args.layout in STARTERS or (args.layout is None and (args.brief or args.content)):
        try:
            if not args.brief and not args.content:
                raise ValueError("Say what the page is about, or give its --content file.")
            if args.content is None and args.brief.strip().lower().endswith(".json"):
                raise ValueError(f'"{args.brief}" is a file of words, not a sentence. To make the page from it, put --content in front of it.')
            print("\n".join(make_starter(args, sys.argv[0])))
        except FileExistsError as error:
            parser.exit(2, f"Not written: {error.filename2 or error.filename} already exists and may hold your changes. "
                           "Use --force to replace it, or --output for another file.\n")
        except PermissionError as error:
            parser.exit(2, f"Not written: this computer does not allow writing to {error.filename2 or error.filename}. "
                           "Close the file if a program has it open, or use --output for another place.\n")
        except (OSError, ValueError, RecursionError) as error:
            parser.exit(2, f"Not written: {error}\n")
        return
    elif args.layout is None and not args.brief:
        parser.exit(2, 'Say in one sentence what the page is about, in quotes: render_page.py "a page for my bakery". '
                       "--starters shows what a page can hold, and --list the library templates.\n")
    elif not all((args.brief, args.layout, args.output)):
        parser.error("Rendering requires a brief, --layout and --output. Use --list to find templates.")
    try:
        if args.brand_profile is not None and args.brand_profile.expanduser().resolve() == args.output.resolve():
            raise ValueError("The HTML output must be separate from the brand profile.")
        if args.data_dir is not None:
            data_dir = args.data_dir.expanduser()
            if args.output.resolve().is_relative_to(data_dir.resolve()):
                raise ValueError("The HTML output must be outside the data folder.")
            page = render_page_data(data_dir, brand_profile=args.brand_profile)
        else:
            content = None
            if args.content is not None:
                source = Path(args.content)
                if source.resolve() == args.output.resolve():
                    raise ValueError("The HTML output must be separate from the JSON input.")
                content = json.loads(source.read_text(encoding="utf-8-sig"))
                if not isinstance(content, dict):
                    raise ValueError("content must be an object")
            page = render_page(
                args.brief, args.layout, content=content, rtl=args.rtl, language=args.language,
                brand_colors=args.brand_color, palette_mode=args.palette_mode, palette_id=args.palette_id,
                brand_profile=args.brand_profile, design_theme=args.design_theme,
                motion_profile=args.motion_profile, decoration_set=args.decoration_set,
            )
        args.output.parent.mkdir(parents=True, exist_ok=True)
        _write_persisted_file(args.output, page, args.force)
    except FileExistsError:
        parser.error(f"{args.output} already exists. Use --force to replace it.")
    except (OSError, ValueError, RecursionError) as error:
        parser.error(str(error))
    print(args.output.resolve())


if __name__ == "__main__":
    main()
