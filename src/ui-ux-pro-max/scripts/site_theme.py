"""Write and update the shared color theme of an exported site."""

import json
from pathlib import Path

from design_system import _write_persisted_file
from palette import parse_seeds
from preview import (
    _PREVIEW_COLOR_VARS, THEME_BASE_LAYER, _preview_rule_colors, layer_css, layer_order_css, specimen_color_css,
)
from render_page import _page_design
from template_themes import brand_roles_from_design, effective_colors


_THEME_VERSION = 1
_DUAL_THEME_VERSION = 2
_THEME_PREFIX = "/* uipro-site-theme: "
_THEME_SUFFIX = " */"
_SETTINGS_KEYS = {"version", "category", "brand_colors", "palette_mode", "palette_id"}
_MODES = ("light", "dark")
_DUAL_SETTINGS_KEYS = {"version", "category", "default", *_MODES}
_PALETTE_KEYS = {"brand_colors", "palette_id"}


def _seed_specs(brand_colors):
    try:
        seeds = parse_seeds(brand_colors)
    except TypeError as error:
        raise ValueError("Brand colors must be HEX or ROLE=HEX values.") from error
    values = []
    for seed in seeds:
        prefix = "image:" if seed["origin"] == "image" else ""
        values.append(f'{prefix}{seed["role"]}={seed["normalized"]}')
    return values


def _validate_category(category):
    if not isinstance(category, str) or not category.strip():
        raise ValueError("The managed site theme has an invalid catalog category.")
    try:
        category.encode("utf-8")
    except UnicodeEncodeError as error:
        raise ValueError("The catalog category contains invalid Unicode.") from error


def _validate_palette_id(palette_id):
    if palette_id is not None and (not isinstance(palette_id, str) or not palette_id.strip()):
        raise ValueError("The managed site theme has an invalid palette ID.")


def _theme_settings(category, brand_colors, palette_mode, palette_id):
    _validate_category(category)
    if palette_mode not in _MODES:
        raise ValueError("The managed site theme must use light or dark palette mode.")
    _validate_palette_id(palette_id)
    return {
        "version": _THEME_VERSION,
        "category": category,
        "brand_colors": _seed_specs(brand_colors),
        "palette_mode": palette_mode,
        "palette_id": palette_id,
    }


def _settings_header(settings):
    header = json.dumps(settings, ensure_ascii=True, separators=(",", ":"))
    header = header.replace("*/", "*\\u002f")
    return f"{_THEME_PREFIX}{header}{_THEME_SUFFIX}\n"


def _theme_css(design, settings):
    return _settings_header(settings) + specimen_color_css(design).rstrip() + "\n"


def layer_managed_theme(css):
    """Put a managed theme.css in the uipro-base layer, keeping the marker line first."""
    header, _, rest = css.partition("\n")
    return f"{header}\n{layer_order_css()}{layer_css(THEME_BASE_LAYER, rest)}"


def make_site_theme(design, *, brand_colors=None, palette_mode=None, palette_id=None):
    """Emit color CSS with catalog context and palette inputs."""
    mode = design.get("color_mode", "light") if palette_mode is None else palette_mode
    settings = _theme_settings(design.get("category") or "General", brand_colors, mode, palette_id)
    return _theme_css(design, settings)


def _theme_options(themes, *, scope, site=False):
    keys = {"default", *_MODES} if site else set(_MODES)
    if not isinstance(themes, dict) or themes.keys() - keys:
        allowed = ", ".join(sorted(keys))
        raise ValueError(f"{scope} themes must be an object with only these keys: {allowed}.")
    if site:
        _validate_default(themes.get("default", "system"))
    for mode in _MODES:
        if mode in themes:
            _validate_mode_options(themes[mode], f"{scope} {mode}")
    return themes


def _validate_default(default):
    if default not in ("system", *_MODES):
        raise ValueError("The default site theme must be system, light, or dark.")


def _validate_mode_options(options, scope):
    if not isinstance(options, dict) or options.keys() - _PALETTE_KEYS:
        raise ValueError(f"{scope} theme must be an object with only brand_colors and palette_id.")
    if "brand_colors" in options and not isinstance(options["brand_colors"], list):
        raise ValueError(f"{scope} theme brand_colors must be a list of HEX or ROLE=HEX values.")
    if "palette_id" in options:
        _validate_palette_id(options["palette_id"])


def _resolved_options(options, inherited):
    brand_colors = inherited["brand_colors"]
    palette_id = inherited["palette_id"]
    if "brand_colors" in options:
        brand_colors = _seed_specs(options["brand_colors"])
        palette_id = None
    return {
        "brand_colors": brand_colors,
        "palette_id": options.get("palette_id", palette_id),
    }


def _mode_design(brief, mode, options, scope):
    try:
        return _page_design(brief, None, palette_mode=mode, **options)
    except ValueError as error:
        raise ValueError(f"Could not build the {scope} {mode} palette. {error}") from error


def _mode_css(design, mode, default, *, only=None):
    mode_selector = f':root[data-uipro-theme="{mode}"]'
    system_selector = ':root[data-uipro-theme="system"]'
    fallback_selector = ":root:not([data-uipro-theme])"
    if default == mode:
        mode_selector += f", {fallback_selector}"
    if default == "system":
        system_selector += f", {fallback_selector}"
    palette = specimen_color_css(design).rstrip()
    if only is not None:
        palette = "\n".join(line for line in palette.splitlines()
                            if not line.startswith("  ") or line.strip().partition(":")[0] in only)
    explicit = palette.replace(":root", mode_selector, 1)
    system = palette.replace(":root", system_selector, 1)
    system = "\n".join("  " + line for line in system.splitlines())
    return f"{explicit}\n@media (prefers-color-scheme: {mode}) {{\n{system}\n}}\n"


def _mode_marker(mode):
    return f"/* uipro-site-mode: {mode} */\n"


def _dual_css(settings, rules):
    return _settings_header(settings) + "".join(_mode_marker(mode) + rules[mode] for mode in _MODES)


def build_dual_theme(brief, *, themes, brand_colors=None, palette_id=None):
    """Build managed light and dark palettes, with a reusable site configuration."""
    themes = _theme_options(themes, scope="Site", site=True)
    default = themes.get("default", "system")
    _validate_palette_id(palette_id)
    base = {"brand_colors": _seed_specs(brand_colors), "palette_id": palette_id}
    settings = {"version": _DUAL_THEME_VERSION, "default": default}
    rules = {}
    favicon_colors = {}
    for mode in _MODES:
        settings[mode] = _resolved_options(themes.get(mode, {}), base)
        design = _mode_design(brief, mode, settings[mode], "site")
        settings["category"] = design.get("category") or "General"
        rules[mode] = _mode_css(design, mode, default)
        favicon_colors[mode] = _preview_rule_colors(design.get("colors") or {})
    _validate_category(settings["category"])
    context = {
        **settings,
        "brand_favicon_colors": favicon_colors["dark" if default == "dark" else "light"],
        "brand_favicon_dark_colors": favicon_colors["dark"] if default == "system" else None,
    }
    return _dual_css(settings, rules), context


def _page_seed_css(design, mode, options, context, design_theme):
    """Emit only the roles a page's brand seeds change on the palette of a design theme.

    The seeds pass the same contrast checks as site seeds. They replace the site's seeds for their roles, so
    a seed that does not read puts the theme's color back. An empty list does that for every site seed.
    """
    seeds, inherited = options["brand_colors"], context[mode]["brand_colors"]
    roles = brand_roles_from_design(design, seeds or inherited)
    theme_colors = effective_colors(design_theme, mode)
    colors = effective_colors(design_theme, mode, {mode: roles} if seeds else None)
    changed = [role for role in roles if inherited or colors[role] != theme_colors[role]]
    if not changed:
        return ""
    only = {_PREVIEW_COLOR_VARS[role] for role in changed}
    if "primary" in changed:
        only.add("--color-outline-text")
    return _mode_css({"colors": colors, "color_mode": mode}, mode, context["default"], only=only)


def build_page_theme(brief, themes, context, design_theme=None):
    """Emit only the overridden modes, leaving inherited modes on the shared stylesheet.

    On a design theme with a palette, brand seeds change only the roles they set. A palette ID asks for that
    whole palette, so it replaces the theme's on screen; print stays with the theme, which prints ink on paper.
    """
    if themes is None:
        return ""
    themes = _theme_options(themes, scope="Page")
    rules = []
    for mode in _MODES:
        if themes.get(mode):
            options = _resolved_options(themes[mode], context[mode])
            design = _mode_design(brief, mode, options, "page")
            themed = design_theme and effective_colors(design_theme, mode) is not None
            if themed and options["palette_id"] is None:
                rules.append(_page_seed_css(design, mode, options, context, design_theme))
                continue
            css = _mode_css(design, mode, context["default"])
            # The rules stand outside the layers, so without the media query they would beat the theme's print reset.
            rules.append(f"@media not print {{\n{css}}}\n" if themed else css)
    return "".join(rules)


def _managed_theme_path(output_dir):
    root = Path(output_dir).expanduser()
    if root.is_symlink() or not root.is_dir():
        raise ValueError("Choose an exported site directory.")
    root = root.resolve()
    assets = root / "assets"
    if assets.is_symlink() or not assets.is_dir() or assets.resolve() != assets:
        raise ValueError("The exported site's assets directory must be contained directly in the site.")
    theme = assets / "theme.css"
    for path in (root / "index.html", assets / "base.css", theme):
        if path.is_symlink() or not path.is_file() or path.resolve() != path:
            raise ValueError("The directory does not contain an exported site with a managed theme.")
    return theme


def _read_theme_text(theme):
    try:
        return theme.read_text(encoding="utf-8")
    except UnicodeDecodeError as error:
        raise ValueError("Invalid managed site theme metadata.") from error


def _read_theme_settings(css):
    header = css.partition("\n")[0]
    if not header.startswith(_THEME_PREFIX) or not header.endswith(_THEME_SUFFIX):
        raise ValueError("The site's theme.css is missing its managed theme marker.")
    try:
        data = json.loads(header[len(_THEME_PREFIX):-len(_THEME_SUFFIX)])
    except json.JSONDecodeError as error:
        raise ValueError("Invalid managed site theme metadata.") from error
    if not isinstance(data, dict):
        raise ValueError("Invalid managed site theme metadata.")
    version = data.get("version")
    if type(version) is not int or version not in (_THEME_VERSION, _DUAL_THEME_VERSION):
        raise ValueError("Unsupported managed site theme version.")
    if version == _DUAL_THEME_VERSION:
        if data.keys() != _DUAL_SETTINGS_KEYS:
            raise ValueError("Invalid managed site theme metadata.")
        _validate_category(data["category"])
        _validate_default(data["default"])
        for mode in _MODES:
            options = data[mode]
            if not isinstance(options, dict) or options.keys() != _PALETTE_KEYS:
                raise ValueError("Invalid managed site theme metadata.")
            _validate_mode_options(options, f"Managed {mode}")
            data[mode] = _resolved_options(options, options)
        return data
    if data.keys() != _SETTINGS_KEYS or not isinstance(data["brand_colors"], list):
        raise ValueError("Invalid managed site theme metadata.")
    return _theme_settings(data["category"], data["brand_colors"], data["palette_mode"], data["palette_id"])


def _update_dual_theme(css, previous, *, seeds, palette_mode, palette_id):
    if palette_mode is not None and palette_mode not in _MODES:
        raise ValueError("The managed site theme must use light or dark palette mode.")
    if seeds is None and palette_id is None:
        raise ValueError("Supply a brand color or palette ID to update a switchable site theme.")
    _validate_palette_id(palette_id)
    _, _, body = css.partition("\n")
    light_marker = _mode_marker("light")
    if not body.startswith(light_marker):
        raise ValueError("Invalid managed site theme mode sections.")
    light, marker, dark = body[len(light_marker):].partition(_mode_marker("dark"))
    if not marker or not light.strip() or not dark.strip():
        raise ValueError("Invalid managed site theme mode sections.")
    rules = {"light": light, "dark": dark}
    settings = previous.copy()
    query = _catalog_query(previous["category"])
    for mode in _MODES if palette_mode is None else (palette_mode,):
        inherited = previous[mode]
        settings[mode] = {
            "brand_colors": inherited["brand_colors"] if seeds is None else seeds,
            "palette_id": palette_id,
        }
        if settings[mode] != inherited:
            design = _mode_design(query, mode, settings[mode], "site")
            rules[mode] = _mode_css(design, mode, previous["default"])
    return _dual_css(settings, rules)


def _catalog_query(category):
    # An empty query keeps the engine's General fallback. The word General
    # itself matches a more specific catalog category.
    return "" if category == "General" else category


def _update_single_theme(previous, *, seeds, palette_mode, palette_id):
    options = {
        "brand_colors": previous["brand_colors"] if seeds is None else seeds,
        "palette_mode": previous["palette_mode"] if palette_mode is None else palette_mode,
        "palette_id": palette_id,
    }
    category = previous["category"]
    design = _page_design(_catalog_query(category), None, **options)
    return _theme_css(design, _theme_settings(category, **options))


def apply_site_theme(output_dir, *, brand_colors=None, palette_mode=None, palette_id=None):
    """Replace only theme.css using the site's palette context and supplied choices."""
    seeds = None if brand_colors is None else _seed_specs(brand_colors)
    if not seeds and palette_mode is None and palette_id is None:
        raise ValueError("Supply a brand color, palette mode, or palette ID to update the site's theme.")
    theme = _managed_theme_path(output_dir)
    previous_css = _read_theme_text(theme)
    previous = _read_theme_settings(previous_css)
    if previous_css.partition("\n")[2].startswith("@layer "):
        raise ValueError(
            "This site was exported with a design theme. Its colors come from the theme layer, so "
            "--apply-theme cannot recolor it. Export the site again with the brand colors you want."
        )
    options = {"seeds": seeds, "palette_mode": palette_mode, "palette_id": palette_id}
    if previous["version"] == _DUAL_THEME_VERSION:
        css = _update_dual_theme(previous_css, previous, **options)
    else:
        css = _update_single_theme(previous, **options)
    if _managed_theme_path(output_dir) != theme or _read_theme_text(theme) != previous_css:
        raise ValueError("The managed site theme changed during the update. Try again.")
    if previous["version"] == _THEME_VERSION or css != previous_css:
        _write_persisted_file(theme, css, force=True)
    return theme
