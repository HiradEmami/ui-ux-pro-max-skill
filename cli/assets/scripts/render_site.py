"""Export editable template pages with one set of shared site assets."""

import argparse
from base64 import b64decode
from html import escape
import json
from pathlib import Path
import re

from palette_specimens import DASHBOARD_NO_SIDEBAR_STYLE
from preview import (
    MOTION_LAYER, THEME_BASE_LAYER, THEME_LAYER, _preview_rule_colors, format_preview_html, layer_css, layer_order_css,
    specimen_base_css,
)
from render_page import (
    _bundle_brand, _page_design, _page_scripts, _prepare_page, decorated_slots, library_index,
)
from site_layout import LAYOUT_DEFAULTS, SITE_LAYOUT_CSS, assemble_site_layout, layout_options
from site_layout_sections import site_page_sections
from site_maintenance import MAINTENANCE_CSS, MAINTENANCE_FIELDS, MAINTENANCE_SCRIPT, render_maintenance
from site_navigation import SITE_NAVIGATION_CSS, site_topbar, storefront_site_header, ui_text_language
from site_not_found import NOT_FOUND_COPY_FIELDS, NOT_FOUND_CSS, render_not_found
from site_theme import apply_site_theme, build_dual_theme, build_page_theme, layer_managed_theme, make_site_theme
from site_theme_switch import THEME_SWITCH_CSS, theme_switch_script, theme_switcher_markup
from template_brand import BRAND_STYLE, Brand, brand_details, brand_mark, monogram_svg
from template_catalog import TEMPLATES
from template_decoration_sets import normalize_set_id
from template_describe import describe_json, describe_text
from template_library import (
    CATALOG_BASE_STYLE, CATALOG_INTERACTION_STYLE, CATALOG_STYLE,
    catalog_redesign_styles, catalog_workflow_styles,
)
from template_locale import language_tag, resolve_locale, ui_copy, use_locale
from template_motion import MOTION_STYLES
from template_motion_profiles import normalize_profile_id, page_needs_script, profile_css, profile_script
from template_presentation import PRESENTATION_CSS, presentation_options
from template_preset_support import check_fields
from template_presets import prepare_preset_page, preset_styles, validate_site_preset_links
from template_themes import (
    apply_theme, brand_roles_from_design, check_rendered_look, effective_colors, list_themes, normalize_theme_id,
    resolve_look,
    theme_css as design_theme_css, theme_summary,
)


_SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
_SETS_COLOR_TOKEN = re.compile(r"--color-[\w-]+\s*:")
_RESERVED_SLUGS = {"con", "prn", "aux", "nul"} | {
    f"{prefix}{number}" for prefix in ("com", "lpt") for number in range(1, 10)
}
_PAGE_FIELDS = {"template", "slug", "content", "language", "rtl", "navigation", "layout", "themes", "presentation"}
_NAVIGATION_FIELDS = {"topbar", "sidebar"}
_SITE_LAYOUT_FIELDS = {
    "pages", "navigation", "layout", "themes", "presentation", "not_found", "maintenance", "brand", "design_theme",
    "motion_profile", "decoration_set",
}
_SITE_PLAN_FIELDS = _SITE_LAYOUT_FIELDS | {"blocks", "data", "language", "rtl"}
_BUNDLE_CONTENT_FIELDS = {"pages", "blocks", "data", "not_found", "maintenance", "shared_overrides"}

_INDEX_CSS = """\
.site-library { max-inline-size: 72rem; gap: 1.5rem; }
.site-library > header {
  width: 100%;
  padding: clamp(1rem, 4vw, 2rem);
  border: 0;
  border-radius: .75rem;
  background: var(--color-primary);
  color: var(--color-on-primary);
}
.site-library h1 { font-size: clamp(1.9rem, 5vw, 3rem); }
.site-library h2 { margin-block: 0 .6rem; }
.site-library h3 { margin-block: 0 .4rem; }
.site-library #page-search { min-block-size: 44px; inline-size: min(100%, 25rem); padding: .5rem .7rem;
  border: 1px solid var(--color-foreground); border-radius: .5rem;
  color: var(--color-foreground); background: var(--color-background); font: inherit; }
.site-library .site-filter label { display: block; margin-block-end: .25rem; font-weight: 700; }
.site-library .site-pages { display: grid; gap: .75rem;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 17rem), 1fr)); }
.site-library .site-page { border: 1px solid var(--color-border); border-radius: .6rem; padding: .7rem .9rem; }
.site-library .site-page a { display: inline-flex; min-block-size: 44px; min-inline-size: 44px;
  align-items: center; color: inherit; text-underline-offset: .16em; }
.site-library :focus-visible { outline: 3px solid var(--color-ring, currentColor); outline-offset: 2px; }
.site-library [hidden] { display: none !important; }
"""

_INDEX_JS = """\
(() => {
  const filter = document.querySelector("#page-search");
  const status = document.querySelector("#page-count");
  const families = Array.from(document.querySelectorAll(".site-family"));
  const pages = Array.from(document.querySelectorAll(".site-page")).map(card => ({
    card,
    text: (card.dataset.page + " " + card.textContent + " " +
      card.closest(".site-family").querySelector("h2").textContent).toLowerCase(),
  }));
  filter.closest(".site-filter").hidden = false;
  filter.addEventListener("input", () => {
    const terms = filter.value.trim().toLowerCase().split(/\\s+/).filter(Boolean);
    for (const page of pages) page.card.hidden = !terms.every(term => page.text.includes(term));
    for (const family of families) family.hidden = !family.querySelector(".site-page:not([hidden])");
    const visible = pages.filter(page => !page.card.hidden).length;
    status.textContent = terms.length ? status.dataset.resultLabel + " " + String(visible) : "";
  });
})();
"""

_INDEX_COPY = {
    "es": ("Páginas de la plantilla", "Buscar una página", "Páginas que coinciden con la búsqueda"),
    "fr": ("Pages du modèle", "Rechercher une page", "Pages correspondant à votre recherche"),
    "en": ("Template pages", "Find a page", "Pages matching your search"),
    "fa": ("صفحه‌های قالب", "جست‌وجوی صفحه", "تعداد صفحه‌های منطبق"),
    "ar": ("صفحات القالب", "البحث عن صفحة", "عدد الصفحات المطابقة"),
    "he": ("דפי תבנית", "חיפוש דף", "מספר הדפים התואמים"),
    "zh": ("模板页面", "查找页面", "匹配的页面数"),
    "ja": ("テンプレートページ", "ページを検索", "一致するページ数"),
    "hi": ("टेम्पलेट के पृष्ठ", "पृष्ठ खोजें", "मिलते-जुलते पृष्ठों की संख्या"),
    "de": ("Vorlagenseiten", "Seite suchen", "Passende Seiten"),
}


def _navigation_options(value, scope):
    if not isinstance(value, dict) or value.keys() - _NAVIGATION_FIELDS:
        raise ValueError(f"{scope} navigation must be an object with optional topbar and sidebar flags.")
    for name, enabled in value.items():
        if not isinstance(enabled, bool):
            raise ValueError(f"{scope} navigation {name} must be true or false.")
    return value


def _layout_from_navigation(navigation):
    options = {}
    if "topbar" in navigation:
        options["navigation"] = "top" if navigation["topbar"] else "hidden"
    if "sidebar" in navigation:
        options["left_panel"] = "fixed" if navigation["sidebar"] else "hidden"
    return options


def _site_presentation_options(value):
    options = presentation_options(value, "Site")
    if options.keys() - {"density", "width", "media_ratio", "media_fit"}:
        raise ValueError("Site presentation sets density, width, and media choices. Configure composition, sections, and presets per page.")
    return options


def _locale_overrides(options, scope):
    """Read the explicit settings without treating null as an omitted key."""
    if "language" in options and not isinstance(options["language"], str):
        raise ValueError(f"{scope} language must be a language tag.")
    if "rtl" in options and not isinstance(options["rtl"], bool):
        raise ValueError(f"{scope} rtl must be true or false.")
    return {key: options[key] for key in ("language", "rtl") if key in options}


def _page_plan(pages, entries, site_locale, site_navigation, site_layout, site_presentation):
    if pages is None:
        pages = [{"template": key} for key in entries]
    if not isinstance(pages, list) or not pages:
        raise ValueError("Pages must be a nonempty array.")
    result = []
    used_slugs = set()
    for number, page in enumerate(pages, 1):
        if not isinstance(page, dict) or page.keys() - _PAGE_FIELDS:
            raise ValueError(
                f"Page {number} must specify a template and may specify slug, content, language, rtl, "
                "navigation, layout, themes, and presentation."
            )
        template = page.get("template")
        if not isinstance(template, str) or template not in entries:
            raise ValueError(f"Page {number} names an unknown template.")
        slug = page.get("slug", template)
        if not isinstance(slug, str) or not _SLUG.fullmatch(slug) or slug in _RESERVED_SLUGS:
            raise ValueError(f"Page {number} needs a slug with lowercase letters, digits, and hyphens.")
        if slug in used_slugs:
            raise ValueError(f"Duplicate page slug {slug!r}.")
        used_slugs.add(slug)
        scope = f"Page {number}"
        locale_options = _locale_overrides(page, scope)
        page_locale = site_locale
        if locale_options:
            if "language" not in locale_options and site_locale.explicit:
                locale_options["language"] = site_locale.language
            page_locale = resolve_locale(**locale_options)
        navigation_overrides = _navigation_options(page.get("navigation", {}), scope)
        effective_navigation = {**site_navigation, **navigation_overrides}
        page_layout = None
        if site_layout is not None or "layout" in page:
            page_layout = {
                **LAYOUT_DEFAULTS,
                **_layout_from_navigation(site_navigation),
                **(site_layout if site_layout is not None else {}),
                **_layout_from_navigation(navigation_overrides),
                **layout_options(page.get("layout", {}), scope),
            }
        elif template != "dashboard" and navigation_overrides.get("sidebar"):
            raise ValueError(f"{scope} sidebar uses layout on templates other than dashboard.")
        page_themes = page.get("themes")
        if "themes" in page and not isinstance(page_themes, dict):
            raise ValueError(f"{scope} themes must be an object.")
        local_presentation = presentation_options(page["presentation"], scope) if "presentation" in page else {}
        presentation = {**site_presentation, **local_presentation}
        result.append((template, slug, page.get("content"), page_locale, effective_navigation, page_layout,
                       page_themes, presentation))
    return result


def _index_body(pages, rtl, *, focus_headings=False, brand=None, brand_src=None):
    title, search, count_label = ui_copy(rtl, _INDEX_COPY)
    language = ui_text_language(rtl) or language_tag(rtl)
    direction = "rtl" if rtl else "ltr"
    heading = f"<h1>{title}</h1>"
    if brand is not None:
        brand_language = escape(language_tag(rtl))
        heading = (
            f'<h1 class="brand-identity" lang="{brand_language}">{brand_mark(brand, src=brand_src)}'
            f'<bdi>{escape(brand.name)}</bdi></h1>'
        )
        details = brand_details(brand)
        if details:
            heading += f'<div lang="{brand_language}">{details}</div>'
    groups = {}
    for slug, title_for_page, description, family, page_language, page_direction in pages:
        card = (
            f'<article class="site-page" data-page="{slug}" lang="{page_language}" dir="{page_direction}">'
            f'<h3><a href="pages/{slug}/index.html">{escape(title_for_page)}</a></h3>'
            f'<p>{escape(description)}</p></article>'
        )
        groups.setdefault(family, []).append(card)
    sections = []
    focus_target = ' tabindex="-1"' if focus_headings else ""
    for number, (family, cards) in enumerate(groups.items(), 1):
        sections.append(
            f'<section class="site-family" aria-labelledby="family-{number}">'
            f'<h2 id="family-{number}" lang="en" dir="ltr"{focus_target}>{escape(family)}</h2>'
            f'<div class="site-pages">{"".join(cards)}</div></section>'
        )
    return f'''<main class="site-library" lang="{language}" dir="{direction}">
  <header>
    {heading}
    <div class="site-filter" hidden>
      <label for="page-search">{search}</label>
      <input id="page-search" type="search" autocomplete="off">
      <p id="page-count" role="status" data-result-label="{count_label}"></p>
    </div>
  </header>
  {"".join(sections)}
</main>'''


def _publish_site(destination, directories, files):
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.mkdir()
    created_directories = [destination]
    created_files = []
    try:
        for relative in directories:
            directory = destination / relative
            directory.mkdir()
            created_directories.append(directory)
        for relative, contents in files:
            file = destination / relative
            with file.open("xb") as output:
                created_files.append(file)
                output.write(contents.encode("utf-8") if isinstance(contents, str) else contents)
    except BaseException:
        for file in reversed(created_files):
            try:
                file.unlink()
            except OSError:
                pass
        for directory in reversed(created_directories):
            try:
                directory.rmdir()
            except OSError:
                pass
        raise


def _site_brand_asset(brand, *, colors=None, dark_colors=None):
    """Store the shared favicon or the single original raster for all pages."""
    if brand.logo is None:
        return "assets/brand.svg", monogram_svg(brand.name, colors=colors, dark_colors=dark_colors)
    header, encoded = brand.logo.source.split(",", 1)
    extension = header.removeprefix("data:image/").removesuffix(";base64")
    if extension not in {"png", "jpeg", "webp"}:
        raise ValueError("Site brand logo must be a PNG, JPEG, or WebP image.")
    return f"assets/brand.{extension}", b64decode(encoded, validate=True)


def _dual_design_theme_css(look, brief, design, context):
    """Build the theme layer of a light, dark and system site, and recolor the brand icon from it.

    ``look`` comes from ``resolve_look``. Its ``theme_id`` names the theme.
    """
    theme_id = look.theme_id
    modes = ("light", "dark")
    brand_roles = {}
    for mode in modes:
        seeds = context[mode]["brand_colors"]
        if seeds:
            mode_design = _page_design(
                brief, None, palette_mode=mode, brand_colors=seeds, palette_id=context[mode]["palette_id"],
            )
            brand_roles[mode] = brand_roles_from_design(mode_design, seeds)
    css = design_theme_css(
        theme_id, dual=True, default=context["default"], design=design, brand_roles=brand_roles or None,
        look=look,
    )
    icons = {}
    for mode in modes:
        roles = effective_colors(theme_id, mode, brand_roles)
        if roles is None:
            return css
        icons[mode] = _preview_rule_colors({**(design.get("colors") or {}), **roles})
    context["brand_favicon_colors"] = icons["dark" if context["default"] == "dark" else "light"]
    context["brand_favicon_dark_colors"] = icons["dark"] if context["default"] == "system" else None
    return css


def _themed_stylesheet(css):
    """Put a shared stylesheet of a themed site in the base layer."""
    return layer_order_css() + layer_css(THEME_BASE_LAYER, css)


def export_site(brief, output_dir, *, pages=None, navigation=None, layout=None, blocks=None, data=None,
                rtl=None, language=None, brand=None, brand_profile=None, brand_colors=None,
                palette_mode=None, palette_id=None, themes=None, presentation=None, not_found=None, maintenance=None,
                style_source=None, design_theme=None, motion_profile=None, decoration_set=None):
    """Export a shared site theme and independently editable pages to a new folder.

    ``design_theme`` names a design theme (see template_themes). The shared stylesheets then go in the
    ``uipro-base`` layer and ``assets/design-theme.css`` adds the ``uipro-theme`` layer. The light and dark
    ``themes`` option still means the color modes of the site.

    ``motion_profile`` names a motion profile (see template_motion_profiles). Every page and the index then
    carry ``data-motion-profile`` and link ``assets/motion-profile.css``, after the theme and before the
    author's style files. With a design theme that file is the ``uipro-motion`` layer. The runtime is
    ``assets/motion-profile.js``, linked only on pages that need it.

    ``decoration_set`` names a decoration set (see template_decoration_sets). ``design_theme``,
    ``decoration_set`` and ``motion_profile`` are resolved together by ``resolve_look``: a theme's default
    set and motion profile apply when these are omitted, and ``none`` turns a part off.
    """
    look = resolve_look(design_theme, decoration_set, motion_profile, prefix="Site ")
    design_theme, motion_id = look.theme_id, look.motion_profile
    # The runtime is written and linked only when it has content, whatever page_needs_script says.
    motion_runtime = profile_script(motion_id).strip() if motion_id is not None else ""
    if not isinstance(brief, str) or not brief.strip():
        raise ValueError("The site needs a nonblank design brief.")
    if rtl is not None and not isinstance(rtl, bool):
        raise ValueError("Site rtl must be true or false.")
    site_locale = resolve_locale(language, rtl)
    rtl = site_locale.rtl
    if brand_profile is not None:
        from template_brand_profile import load_brand_profile

        if brand is not None:
            raise ValueError("Choose either a brand object or a brand profile.")
        brand = load_brand_profile(brand_profile)
    if brand is not None and not isinstance(brand, Brand):
        brand = Brand.from_mapping(brand, field="Site brand")
    destination = Path(output_dir).expanduser()
    if destination.exists() or destination.is_symlink():
        raise FileExistsError(destination)
    destination = destination.resolve()
    with use_locale(site_locale):
        project_name = brand.name if brand is not None else ui_copy(rtl, _INDEX_COPY)[0]

    if blocks is not None or data is not None:
        from site_composition import resolve_site_pages

        pages = resolve_site_pages(pages, blocks=blocks, data=data)
    entries = {entry["key"]: entry for entry in library_index()}
    site_navigation = {} if navigation is None else _navigation_options(navigation, "Site")
    site_layout = None if layout is None else layout_options(layout, "Site")
    index_layout = (
        None if site_layout is None else {**LAYOUT_DEFAULTS, **_layout_from_navigation(site_navigation), **site_layout}
    )
    site_presentation = {} if presentation is None else _site_presentation_options(presentation)
    plan = _page_plan(pages, entries, site_locale, site_navigation, site_layout, site_presentation)
    site_styles = style_source.read_styles() if style_source is not None else {}
    authored_page_styles = {
        slug: style_source.read_styles(slug) for _, slug, *_ in plan
    } if style_source is not None else {}
    shared_stylesheets = ("assets/base.css", "assets/theme.css", "assets/interaction.css")
    shared_stylesheets += tuple(f"assets/{name}" for name in site_styles)
    # The pages link the design theme too. It sits before the author's style files. The 404 and
    # maintenance pages do not carry the theme attribute, so they keep the default look.
    linked_stylesheets = shared_stylesheets if design_theme is None else (
        *shared_stylesheets[:3], "assets/design-theme.css", *shared_stylesheets[3:]
    )
    if motion_id is not None:
        at = 3 if design_theme is None else 4
        linked_stylesheets = (*linked_stylesheets[:at], "assets/motion-profile.css", *linked_stylesheets[at:])
    theme_context = None
    if themes is not None or any(page_themes is not None for *_, page_themes, _ in plan):
        if themes is not None and not isinstance(themes, dict):
            raise ValueError("Site themes must be an object.")
        theme_options = dict(themes) if themes is not None else {}
        if palette_mode is not None:
            theme_options.setdefault("default", palette_mode)
        theme_css, theme_context = build_dual_theme(
            brief, themes=theme_options, brand_colors=brand_colors, palette_id=palette_id,
        )
        design = _page_design(brief, project_name)
    else:
        design = _page_design(
            brief, project_name, brand_colors=brand_colors, palette_mode=palette_mode, palette_id=palette_id,
        )
        theme_css = make_site_theme(
            design, brand_colors=brand_colors, palette_mode=palette_mode, palette_id=palette_id,
        )
    design_theme_stylesheet = ""
    if design_theme is not None:
        if theme_context is None:
            design, design_theme_stylesheet = apply_theme(design_theme, design, brand_colors=brand_colors, look=look)
        else:
            design_theme_stylesheet = _dual_design_theme_css(look, brief, design, theme_context)
        # When the theme layer sets colors, theme.css goes in the base layer below it. A look that sets none,
        # such as a decoration set alone, keeps theme.css as on a plain site, so --apply-theme still works.
        if _SETS_COLOR_TOKEN.search(design_theme_stylesheet):
            theme_css = layer_managed_theme(theme_css)
    brand_src = brand_contents = nested_brand_src = None
    if brand is not None:
        if theme_context is None:
            icon_colors = _preview_rule_colors(design.get("colors") or {})
            icon_dark_colors = None
        else:
            icon_colors = theme_context["brand_favicon_colors"]
            icon_dark_colors = theme_context["brand_favicon_dark_colors"]
        brand_src, brand_contents = _site_brand_asset(brand, colors=icon_colors, dark_colors=icon_dark_colors)
        nested_brand_src = "../../" + brand_src
    special_files = []
    with use_locale(site_locale):
        if not_found is not None:
            error_page = render_not_found(
                not_found, rtl, brand=brand, brand_src=brand_src, stylesheets=shared_stylesheets,
            )
            special_files.extend(((Path("404.html"), error_page), (Path("404.css"), NOT_FOUND_CSS)))
        if maintenance is not None:
            maintenance_html = render_maintenance(
                maintenance, rtl, brand=brand, brand_src=brand_src, stylesheets=shared_stylesheets,
            )
            special_files.extend(((Path("maintenance.html"), maintenance_html), (Path("maintenance.css"), MAINTENANCE_CSS)))
            if "recovery_deadline" in maintenance:
                special_files.append((Path("assets/maintenance-countdown.js"), MAINTENANCE_SCRIPT.strip() + "\n"))
            if maintenance.get("base_path") is not None:
                offline = render_maintenance(
                    maintenance, rtl, brand=brand, brand_src=brand_src, offline=True,
                    stylesheets=shared_stylesheets,
                )
                special_files.append((Path("maintenance-preview.html"), offline))
    prepared = []
    storefront_pages = {
        slug for template, slug, _, _, options, layout, _, _ in plan
        if template == "shop-catalog" and layout is None and options.get("topbar")
    }
    landing_slug = next((slug for template, slug, *_ in plan if template == "landing"), None)
    for template, slug, content, page_locale, options, page_layout, _, page_presentation in plan:
        has_site_brand_slot = page_layout["header"] if page_layout is not None else options.get("topbar")
        with use_locale(page_locale):
            prepared.append(_prepare_page(
                template, content, page_locale.rtl,
                dashboard_sidebar=page_layout is None and options.get("sidebar", True),
                section_navigation=page_layout is None and slug not in storefront_pages,
                shared_catalog_styles=True, presentation=page_presentation,
                brand=brand if template == "product-delivery-catalog" and not has_site_brand_slot else None,
                brand_src=nested_brand_src,
                refine_default="page-custom.css" not in authored_page_styles.get(slug, {}),
            ))
    nav_pages = tuple(
        (slug, content.get("title", entries[template]["title"]) if content is not None else entries[template]["title"])
        for template, slug, content, _, _, _, _, _ in plan
    )
    nav_languages = None
    if site_locale.explicit or any(entry[3].explicit for entry in plan):
        nav_languages = {slug: locale.language if content is not None else "en"
                         for _, slug, content, locale, *_ in plan}
    base_styles = [specimen_base_css(design, include_colors=False).rstrip(), CATALOG_BASE_STYLE.strip()]
    interaction_styles = [CATALOG_INTERACTION_STYLE.strip()]
    if brand is not None:
        base_styles.append(BRAND_STYLE.strip())
    templates = {template for template, *_ in plan}
    for styles in (catalog_workflow_styles(templates), catalog_redesign_styles(templates)):
        if styles:
            base_styles.append(styles.strip())
    if (index_layout is None and site_navigation.get("topbar")) or any(
        options.get("topbar") and page_layout is None for _, _, _, _, options, page_layout, _, _ in plan
    ):
        base_styles.append(SITE_NAVIGATION_CSS.strip())
    if index_layout is not None or any(page_layout is not None for *_, page_layout, _, _ in plan):
        base_styles.append(SITE_LAYOUT_CSS.strip())
    if theme_context is not None:
        interaction_styles.append(THEME_SWITCH_CSS.strip())
    interaction_styles.append(MOTION_STYLES)
    if any(options for *_, options in plan):
        base_styles.append(PRESENTATION_CSS.strip())
    preset_css = preset_styles(
        item["preset"] for *_, options in plan for item in options.get("presets", ())
    )
    if preset_css:
        base_styles.append(preset_css.strip())
    directories = [Path("assets"), Path("pages")]
    base_css, interaction_css, index_css = "\n\n".join(base_styles) + "\n", "\n\n".join(interaction_styles) + "\n", _INDEX_CSS
    if design_theme is not None:
        base_css, interaction_css, index_css = (
            _themed_stylesheet(css) for css in (base_css, interaction_css, index_css)
        )
    files = [
        (Path("assets/base.css"), base_css),
        (Path("assets/theme.css"), theme_css),
        (Path("assets/interaction.css"), interaction_css),
        (Path("index.css"), index_css),
        (Path("index.js"), _INDEX_JS),
    ]
    if design_theme is not None:
        files.append((Path("assets/design-theme.css"), layer_order_css() + layer_css(THEME_LAYER, design_theme_stylesheet)))
    if motion_id is not None:
        motion_css = profile_css(motion_id, site=True, decorated_slots=decorated_slots(look))
        if design_theme is not None:
            motion_css = layer_order_css(True) + layer_css(MOTION_LAYER, motion_css)
        files.append((Path("assets/motion-profile.css"), motion_css))
    files.extend((Path("assets") / name, css) for name, css in site_styles.items())
    if brand_src is not None:
        files.append((Path(brand_src), brand_contents))
    head_scripts = ()
    if theme_context is not None:
        head_scripts = ("assets/theme-switch.js",)
        files.append((Path(head_scripts[0]), theme_switch_script(theme_context["default"])))
    index_pages = []
    shared_scripts = {}
    motion_script_used = False
    for page, (body, stylesheet, _) in zip(plan, prepared):
        template, slug, content, page_locale, options, page_layout, page_themes, _ = page
        page_rtl = page_locale.rtl
        entry = entries[template]
        title = content.get("title", entry["title"]) if content is not None else entry["title"]
        description = content.get("description", entry["description"]) if content is not None else entry["description"]
        page_dir = Path("pages") / slug
        directories.append(page_dir)
        language = page_locale.language
        direction = "rtl" if page_rtl else "ltr"
        page_css = stylesheet.removeprefix(CATALOG_STYLE).strip()
        if page_css:
            page_css += "\n\n"
        if template == "dashboard" and (page_layout is not None or not options.get("sidebar", True)):
            page_css += DASHBOARD_NO_SIDEBAR_STYLE.strip() + "\n\n"
        page_css += "/* Generated page styles. Author changes belong in the data folder's style files. */\n"
        with use_locale(page_locale):
            theme = theme_switcher_markup(page_rtl, compact=slug in storefront_pages) if theme_context is not None else ""
            if page_layout is not None:
                body = assemble_site_layout(
                    body, layout=page_layout, pages=nav_pages, sections=site_page_sections(body),
                    current=slug, rtl=page_rtl, page_languages=nav_languages,
                    section_language="en" if template in TEMPLATES and content is None else language,
                    brand=brand, brand_src=nested_brand_src, brand_language=site_locale.language,
                )
            elif slug in storefront_pages:
                body = storefront_site_header(
                    nav_pages, site_page_sections(body), current=slug, home=landing_slug, rtl=page_rtl,
                    theme=theme, section_language="en" if content is None else language,
                    page_languages=nav_languages, brand=brand, brand_src=nested_brand_src,
                    brand_language=site_locale.language,
                ) + body
            elif options.get("topbar"):
                body = site_topbar(
                    nav_pages, current=slug, rtl=page_rtl, page_languages=nav_languages,
                    brand=brand, brand_src=nested_brand_src, brand_language=site_locale.language,
                ) + body
            page_theme_css = ""
            if theme_context is not None:
                try:
                    page_theme_css = build_page_theme(brief, page_themes, theme_context, design_theme)
                except ValueError as error:
                    raise ValueError(f"Page {slug!r} themes: {error}") from error
                if design_theme is None:
                    page_css = page_theme_css + page_css
                    page_theme_css = ""
                if slug not in storefront_pages:
                    body = theme + body
            try:
                body = prepare_preset_page(body, page_rtl)
                validate_site_preset_links(body, nav_pages)
            except ValueError as error:
                raise ValueError(f"Page {slug!r}: {error}") from error
        scripts = _page_scripts(body)
        shared_scripts.update(scripts)
        page_js = '// Link this file with a deferred script tag in index.html if this page needs custom JavaScript.\n'
        page_styles = authored_page_styles.get(slug, {})
        page_scripts = [f"../../assets/{name}.js" for name in scripts]
        if motion_runtime and page_needs_script(motion_id, body):
            page_scripts.append("../../assets/motion-profile.js")
            motion_script_used = True
        html = format_preview_html(
            {**design, "project_name": title}, specimen_html=body, specimen_language=language,
            specimen_direction=direction, specimen_in_frame=False, specimen_dynamic_colors=True,
            specimen_stylesheets=(
                *("../../" + path for path in linked_stylesheets), "page.css", *page_styles,
            ),
            specimen_scripts=tuple(page_scripts),
            specimen_head_scripts=tuple("../../" + path for path in head_scripts),
            specimen_title_only=page_locale.explicit or brand is not None,
            specimen_brand=brand, specimen_brand_src=nested_brand_src,
            specimen_brand_dynamic=theme_context is not None,
            specimen_design_theme=design_theme,
            specimen_motion_profile=motion_id,
        )
        check_rendered_look(look, html, f"page {slug!r} (template {template!r})")
        if design_theme is not None:
            # A page's own light and dark colors are authored choices: they stay outside the layers.
            page_css = _themed_stylesheet(page_css) + page_theme_css
        files.extend(((page_dir / "page.css", page_css), (page_dir / "page.js", page_js), (page_dir / "index.html", html)))
        files.extend((page_dir / name, css) for name, css in page_styles.items())
        index_language = language if content is not None else "en"
        index_direction = direction if content is not None else "ltr"
        index_pages.append((slug, title, description, entry["family"], index_language, index_direction))

    files.extend((Path("assets") / f"{name}.js", script + "\n")
                 for name, script in sorted(shared_scripts.items()))
    with use_locale(site_locale):
        index_body = _index_body(
            index_pages, rtl, focus_headings=index_layout is not None, brand=brand, brand_src=brand_src,
        )
        if index_layout is not None:
            index_body = assemble_site_layout(
                index_body, layout=index_layout, pages=nav_pages, sections=site_page_sections(index_body),
                rtl=rtl, from_index=True, section_language="en", page_languages=nav_languages,
                brand=brand, brand_src=brand_src, brand_language=site_locale.language,
            )
        elif site_navigation.get("topbar"):
            index_body = site_topbar(
                nav_pages, rtl=rtl, from_index=True, page_languages=nav_languages,
                brand=brand, brand_src=brand_src, brand_language=site_locale.language,
            ) + index_body
        if theme_context is not None:
            index_body = theme_switcher_markup(rtl) + index_body
    index_scripts = ("index.js",)
    if motion_runtime and page_needs_script(motion_id, index_body):
        index_scripts += ("assets/motion-profile.js",)
        motion_script_used = True
    if motion_script_used:
        files.append((Path("assets/motion-profile.js"), motion_runtime + "\n"))
    index = format_preview_html(
        design, specimen_html=index_body, specimen_language=site_locale.language,
        specimen_direction="rtl" if rtl else "ltr", specimen_in_frame=False, specimen_dynamic_colors=True,
        specimen_stylesheets=(*linked_stylesheets, "index.css"),
        specimen_scripts=index_scripts, specimen_head_scripts=head_scripts,
        specimen_title_only=site_locale.explicit or brand is not None,
        specimen_brand=brand, specimen_brand_src=brand_src,
        specimen_brand_dynamic=theme_context is not None,
        specimen_design_theme=design_theme,
        specimen_motion_profile=motion_id,
    )
    check_rendered_look(look, index, "the site index")
    files.append((Path("index.html"), index))
    files.extend(special_files)
    _publish_site(destination, directories, files)
    return destination / "index.html"


def _site_plan_options(config):
    if isinstance(config, dict):
        if config.keys() - _SITE_PLAN_FIELDS:
            raise ValueError("The site configuration accepts pages, navigation, layout, blocks, data, themes, "
                             "presentation, not_found, maintenance, language, rtl, brand, design_theme, "
                             "motion_profile, and decoration_set.")
        pages = config.get("pages")
        options = {"pages": pages, "navigation": _navigation_options(config.get("navigation", {}), "Site")}
        options.update(_locale_overrides(config, "Site"))
        if "layout" in config:
            options["layout"] = layout_options(config["layout"], "Site")
        if "presentation" in config:
            options["presentation"] = _site_presentation_options(config["presentation"])
        if "design_theme" in config:
            options["design_theme"] = normalize_theme_id(config["design_theme"], field="Site design_theme")
        # The raw ids go on: "none" must reach export_site, where it turns a theme's default off.
        if "motion_profile" in config:
            normalize_profile_id(config["motion_profile"], field="Site motion_profile")
            options["motion_profile"] = config["motion_profile"]
        if "decoration_set" in config:
            normalize_set_id(config["decoration_set"], field="Site decoration_set")
            options["decoration_set"] = config["decoration_set"]
        for key in ("blocks", "data", "themes", "not_found", "maintenance", "brand"):
            if key in config:
                if not isinstance(config[key], dict):
                    raise ValueError(f"Site {key} must be an object.")
                options[key] = config[key]
    else:
        pages = config
        options = {"pages": pages}
    if not isinstance(pages, list) or not pages:
        raise ValueError("The page configuration file must provide a nonempty page list.")
    return options


def load_site_plan(path):
    """Load the legacy page list or the site configuration shared by both CLIs."""
    return _site_plan_options(json.loads(Path(path).read_text(encoding="utf-8-sig")))


def _join_site_content(pages, content_by_slug):
    if not isinstance(content_by_slug, dict):
        raise ValueError("The pages field in content.json must be an object keyed by page slug.")

    joined = []
    slugs = set()
    for index, page in enumerate(pages, 1):
        if not isinstance(page, dict) or page.keys() - (_PAGE_FIELDS - {"content"}):
            raise ValueError(f"Page {index} in config.json must contain only page settings.")
        template = page.get("template")
        slug = page.get("slug", template)
        if not isinstance(template, str) or not isinstance(slug, str):
            raise ValueError(f"Page {index} in config.json must specify a template and a valid slug.")
        if slug in slugs:
            raise ValueError(f"Duplicate page slug {slug!r}.")
        slugs.add(slug)
        joined.append({**page, "content": content_by_slug.get(slug)})

    unknown = content_by_slug.keys() - slugs
    if unknown:
        raise ValueError(f"Unknown page slugs in content.json: {', '.join(sorted(unknown))}.")
    return joined


def export_site_data(data_dir, output_dir, *, brand_profile=None):
    """Build a site from separate config.json and content.json documents and local assets."""
    from render_page import _BUNDLE_RENDER_FIELDS, _bundle_render_settings
    from site_composition import resolve_site_pages
    from site_shared_overrides import shared_overrides_for_render
    from template_data_bundle import load_data_bundle

    bundle = load_data_bundle(data_dir)
    if Path(output_dir).expanduser().resolve().is_relative_to(bundle.root.resolve()):
        raise ValueError("Choose an output directory outside the source data folder.")
    config, content = bundle.config, bundle.content
    unknown_config = config.keys() - _SITE_LAYOUT_FIELDS - _BUNDLE_RENDER_FIELDS - {"brand_profile"}
    if unknown_config:
        raise ValueError(f"Unexpected site config.json fields: {', '.join(sorted(unknown_config))}.")
    unknown_content = content.keys() - _BUNDLE_CONTENT_FIELDS
    if unknown_content:
        raise ValueError(f"Unexpected site content.json fields: {', '.join(sorted(unknown_content))}.")

    settings = _bundle_render_settings(config)
    options = _site_plan_options({key: config[key] for key in _SITE_LAYOUT_FIELDS if key in config})
    options["brand"] = _bundle_brand(bundle, brand_profile)
    for key, fields in (("not_found", NOT_FOUND_COPY_FIELDS), ("maintenance", MAINTENANCE_FIELDS)):
        if key in content and key not in options:
            raise ValueError(f"Enable {key} in config.json before supplying content.json.{key}.")
        if key in options:
            scope = f"Site content.json.{key}"
            check_fields(options[key], (), ("base_path",), f"Site config.json.{key}")
            page_content = content.get(key, {})
            check_fields(page_content, (), fields, scope)
            options[key] = {**options[key], **bundle.resolve_values(page_content, scope)}
    pages = _join_site_content(options["pages"], content.get("pages"))
    for page in pages:
        slug = page.get("slug", page["template"])
        page["content"] = bundle.resolve_values(page["content"], f"Page {slug!r} content")
    shared = {}
    for key in ("blocks", "data"):
        if key in content:
            if not isinstance(content[key], dict):
                raise ValueError(f"Site {key} in content.json must be an object.")
            shared[key] = bundle.resolve_values(content[key], f"Site {key}")
    if "shared_overrides" in content:
        shared["shared_overrides"] = shared_overrides_for_render(config, content)
    pages = resolve_site_pages(pages, **shared)
    for index, page in enumerate(pages, 1):
        if page["content"] is not None:
            slug = page.get("slug", page["template"])
            page["content"] = bundle.resolve_content(page["content"], field=f"Page {index} ({slug}) content")
    options["pages"] = pages
    return export_site(output_dir=output_dir, style_source=bundle, **options, **settings)


def main():
    from site_presets import site_preset_catalog, site_preset_options

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("brief", nargs="?", help="Product brief used when creating a site")
    parser.add_argument("--output-dir", type=Path, help="Site folder (required unless --list-themes or --describe)")
    parser.add_argument("--apply-theme", action="store_true", help="Update the shared colors of an exported site")
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("--layout", action="append", choices=[entry["key"] for entry in library_index()],
                           metavar="TEMPLATE", help="Select a layout, repeat for multiple pages")
    selection.add_argument("--pages", type=Path, help="UTF-8 JSON page list or site configuration")
    selection.add_argument("--data-dir", type=Path, help="Folder containing config.json, content.json, and local assets")
    presets = {item["key"]: item for item in site_preset_catalog()}
    selection.add_argument("--preset", choices=presets, help="Start from a built-in multi-page site preset")
    parser.add_argument("--language", help="Set the site language (e.g. ar, de, or zh-Hans)")
    direction = parser.add_mutually_exclusive_group()
    direction.add_argument("--rtl", dest="rtl", action="store_const", const=True, help="Use right-to-left layout")
    direction.add_argument("--ltr", dest="rtl", action="store_const", const=False, help="Use left-to-right layout")
    parser.add_argument("--brand-color", action="append", help="HEX seed or ROLE=HEX, repeatable")
    parser.add_argument("--brand-profile", type=Path, help="Read a shared brand from a local JSON file")
    parser.add_argument("--theme-switcher", action="store_true", help="Offer light, dark, and device theme modes")
    parser.add_argument("--palette-mode", choices=("light", "dark"),
                        help="Export mode, or the mode to recolor on an existing switchable site")
    parser.add_argument("--palette-id", help="Select an eligible palette for the site")
    parser.add_argument("--design-theme", metavar="THEME",
                        help="Apply a design theme (see --list-themes); boring-default keeps the original look")
    parser.add_argument("--decoration-set", metavar="SET",
                        help="Add a decoration set to every page (see render_page.py --describe); "
                             "none turns off the theme's default set")
    parser.add_argument("--motion-profile", metavar="PROFILE",
                        help="Add a motion profile to every page (see render_page.py --list-motion-profiles); "
                             "none also turns off a theme's default")
    parser.add_argument("--list-themes", action="store_true", help="List the design themes and exit")
    parser.add_argument("--describe", action="store_true",
                        help="Describe the templates, themes, motion profiles, decoration sets and materials, and exit")
    parser.add_argument("--json", action="store_true", help="Print JSON with --list-themes or --describe")
    args = parser.parse_args()
    if args.json and not (args.list_themes or args.describe):
        parser.error("--json requires --list-themes or --describe")
    site_flags = (
        args.output_dir is not None, args.brief is not None, args.apply_theme, args.layout, args.pages,
        args.data_dir, args.preset, args.language is not None, args.rtl is not None, args.brand_color,
        args.brand_profile, args.theme_switcher, args.palette_mode, args.palette_id, args.design_theme,
        args.motion_profile, args.decoration_set is not None,
    )
    if args.describe:
        if args.list_themes or any(site_flags):
            parser.error("--describe does not accept site options or --list-themes.")
        print(describe_json(site=True) if args.json else describe_text(site=True))
        return
    if args.list_themes:
        if any(site_flags):
            parser.error("--list-themes does not accept site options.")
        themes = list_themes()
        if args.json:
            print(json.dumps({"themes": [theme_summary(theme) for theme in themes]}, ensure_ascii=True, indent=2))
        else:
            for theme in themes:
                print(f"{theme.id:20} {theme.name}: {theme.summary}")
        return
    if args.output_dir is None:
        parser.error("the following arguments are required: --output-dir")
    locale_flags = args.rtl is not None or args.language is not None
    if args.apply_theme and (args.brief is not None or args.layout or args.pages is not None or args.preset is not None
                             or locale_flags or args.theme_switcher or args.brand_profile is not None
                             or args.design_theme is not None or args.motion_profile is not None
                             or args.decoration_set is not None):
        parser.error("--apply-theme accepts the site folder and palette options.")
    if args.data_dir is not None and (
        args.brief is not None or args.apply_theme or locale_flags or args.brand_color
        or args.theme_switcher or args.palette_mode is not None or args.palette_id is not None
        or args.design_theme is not None or args.motion_profile is not None or args.decoration_set is not None
    ):
        parser.error("--data-dir accepts the output folder and --brand-profile. Put other settings in config.json.")
    if not args.apply_theme and args.brief is None and args.data_dir is None and args.preset is None:
        parser.error("Creating a site requires a product brief, --data-dir, or --preset.")
    try:
        if args.apply_theme:
            theme = apply_site_theme(
                args.output_dir, brand_colors=args.brand_color, palette_mode=args.palette_mode,
                palette_id=args.palette_id,
            )
            print(theme)
            return
        if args.data_dir is not None:
            index = export_site_data(args.data_dir, args.output_dir, brand_profile=args.brand_profile)
        else:
            site_options = {}
            brief = args.brief
            if args.pages is not None:
                site_options = load_site_plan(args.pages)
            elif args.preset is not None:
                locale = resolve_locale(args.language, args.rtl)
                site_options = site_preset_options(args.preset, language=locale.language)
                starter = presets[args.preset]
                if args.brand_profile is None:
                    name = starter["title_fa"] if locale.language.split("-", 1)[0] == "fa" else starter["title"]
                    site_options["brand"] = {"name": name}
                if brief is None:
                    brief = starter["title"]
            elif args.layout:
                site_options["pages"] = [{"template": name} for name in args.layout]
            if args.theme_switcher:
                site_options.setdefault("themes", {})
            if args.language is not None:
                site_options["language"] = args.language
            if args.rtl is not None:
                site_options["rtl"] = args.rtl
            if args.design_theme is not None:
                site_options["design_theme"] = args.design_theme
            if args.motion_profile is not None:
                site_options["motion_profile"] = args.motion_profile
            if args.decoration_set is not None:
                site_options["decoration_set"] = args.decoration_set
            index = export_site(
                brief, args.output_dir, brand_colors=args.brand_color,
                palette_mode=args.palette_mode, palette_id=args.palette_id, brand_profile=args.brand_profile,
                **site_options,
            )
    except FileExistsError:
        parser.error(f"{args.output_dir} already exists. Choose a new folder to preserve existing edits.")
    except (OSError, ValueError, RecursionError) as error:
        parser.error(str(error))
    print(index)


if __name__ == "__main__":
    main()
