"""Opt-in palette analysis and generation for the design-system color roles."""

import colorsys
import math
import re
from functools import lru_cache

SEED_ROLES = ("primary", "secondary", "accent")
ROLE_TEXT_PAIRS = (
    ("foreground", "background"),
    ("card_foreground", "card"),
    ("muted_foreground", "muted"),
    ("on_primary", "primary"),
    ("on_secondary", "secondary"),
    ("on_accent", "accent"),
    ("on_destructive", "destructive"),
)
TEXT_PAIRS = (*ROLE_TEXT_PAIRS, ("muted_foreground", "background"), ("muted_foreground", "card"))
COLOR_ROLES = tuple(dict.fromkeys(role for pair in TEXT_PAIRS for role in pair)) + ("border", "ring")
_HEX = re.compile(r"#[0-9a-fA-F]{6}\Z")
_MIN_CONTRAST = 4.5  # Palette specimens use normal text on each checked pair.
_NEAR_DUPLICATE_DISTANCE = 0.02
_DARK_TEXT = "#14161D"
_LIGHT_TEXT = "#F8FAFC"
_SURFACES = {
    "light": {
        "background": "#F8FAFC", "foreground": _DARK_TEXT,
        "card": "#FFFFFF", "card_foreground": _DARK_TEXT,
        "muted": "#E9EFF8", "muted_foreground": "#475569", "border": "#E2E8F0",
    },
    "dark": {
        "background": "#0F172A", "foreground": _LIGHT_TEXT,
        "card": "#111827", "card_foreground": _LIGHT_TEXT,
        "muted": "#1E293B", "muted_foreground": "#CBD5E1", "border": "#334155",
    },
}


def _assignment(spec, *, default_role=None):
    if not isinstance(spec, str):
        raise ValueError("Expected a palette color as ROLE=#RRGGBB.")
    role, separator, value = spec.strip().partition("=")
    if not separator:
        if default_role is None:
            raise ValueError(f"Explicit role required for {spec!r}; use ROLE=#RRGGBB.")
        return default_role, role
    return role.strip().lower().replace("-", "_"), value.strip()


def _normalize(value, role):
    if not isinstance(value, str) or not _HEX.fullmatch(value):
        raise ValueError(f"Invalid {role} color {value!r}; expected six-digit sRGB HEX (#RRGGBB).")
    return value.upper()


def parse_seeds(specs):
    """Read HEX, ROLE=HEX or image:ROLE=HEX and retain the supplied HEX spelling."""
    if isinstance(specs, str):
        specs = (specs,)
    specs = tuple(specs or ())
    by_role = {}
    for spec in specs:
        if not isinstance(spec, str):
            raise ValueError("Expected a palette seed as #RRGGBB or ROLE=#RRGGBB.")
        origin, separator, payload = spec.strip().partition(":")
        if not separator:
            origin, payload = "manual", origin
        else:
            origin = origin.lower()
            if origin not in {"manual", "image"}:
                raise ValueError(f"Unsupported palette seed origin {origin!r}; use manual or image.")
        role, original = _assignment(payload, default_role="primary" if len(specs) == 1 else None)
        if role not in SEED_ROLES:
            raise ValueError(f"Unsupported seed role {role!r}; use primary, secondary, or accent.")
        if role in by_role:
            raise ValueError(f"Duplicate palette seed for {role}.")
        by_role[role] = {
            "role": role, "original": original, "normalized": _normalize(original, role),
            "origin": origin,
        }
    return [by_role[role] for role in SEED_ROLES if role in by_role]


def parse_locks(specs):
    """Resolve explicit colors which generation must keep unchanged."""
    if isinstance(specs, str):
        specs = (specs,)
    locks = {}
    for spec in specs or ():
        role, value = _assignment(spec)
        if role not in COLOR_ROLES:
            raise ValueError(f"Unsupported locked palette role {role!r}.")
        if role in locks:
            raise ValueError(f"Duplicate locked palette color for {role}.")
        locks[role] = _normalize(value, role)
    return locks


def _rgb(value):
    return tuple(int(value[index:index + 2], 16) / 255 for index in (1, 3, 5))


def _oklab(value):
    """Convert an sRGB hex to OKLab using the standard D65 transform."""
    r, g, b = (c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in _rgb(value))
    l = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3)
    m = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3)
    s = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3)
    return (
        0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s,
        1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
        0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s,
    )


_cached_oklab = lru_cache(maxsize=256)(_oklab)


def _distance(first, second):
    first_lab = _cached_oklab(first) if type(first) is str else _oklab(first)
    second_lab = _cached_oklab(second) if type(second) is str else _oklab(second)
    return math.dist(first_lab, second_lab)


def _evidence(colors, contrast_ratio):
    # The existing preview chooses the outline label based on the page
    # background and renders it on a card.
    outline = "primary"
    if (contrast_ratio(colors.get("primary"), colors.get("background")) or 0) < _MIN_CONTRAST:
        outline = "foreground"
    pairs = dict.fromkeys((*TEXT_PAIRS, (outline, "card")))
    evidence = []
    for fg_role, bg_role in pairs:
        fg, bg = colors.get(fg_role), colors.get(bg_role)
        ratio = contrast_ratio(fg, bg)
        evidence.append({
            "foreground_role": fg_role, "background_role": bg_role,
            "foreground": fg, "background": bg, "ratio": ratio,
            "threshold": _MIN_CONTRAST,
            "passed": ratio is not None and ratio >= _MIN_CONTRAST,
        })
    return evidence


def _canonical_colors(colors):
    return {
        role: value.upper()
        for role, value in colors.items()
        if role in COLOR_ROLES and isinstance(value, str) and _HEX.fullmatch(value)
    }


def _candidate(row, seeds, contrast_ratio, *, kind="catalog", changes=()):
    colors = _canonical_colors(row["colors"])
    matches = []
    for seed in seeds:
        value = colors.get(seed["role"])
        distance = _distance(seed["normalized"], value) if value is not None else None
        matches.append({**seed, "value": value, "distance": distance})
    distances = [match["distance"] for match in matches]
    distance = None
    if distances and all(value is not None for value in distances):
        distance = math.fsum(distances) / len(distances)
    contrast = _evidence(colors, contrast_ratio)
    failed = [check for check in contrast if not check["passed"]]
    if failed:
        pairs = ", ".join(f'{check["foreground_role"]} on {check["background_role"]}' for check in failed)
        reason = f"Missing, invalid or insufficient text contrast for {pairs}."
    elif kind == "generated":
        reason = f"{row['source']['strategy']}. All checked text-role pairs pass."
    elif distance == 0:
        reason = "Exact match on every requested brand role with passing text-role pairs."
    else:
        reason = "Ranked by mean OKLab distance on matching roles, after text-contrast checks."
    return {
        "id": row["id"], "category": row.get("category"), "kind": kind,
        "colors": colors, "distance": distance, "contrast": contrast, "matches": matches,
        "source": row.get("source") or {}, "changes": list(changes), "reason": reason,
        "eligible": not failed,
    }


def _transform(value, *, hue_shift=0, lightness_factor=1.0):
    if not hue_shift and lightness_factor == 1.0:
        return value
    hue, lightness, saturation = colorsys.rgb_to_hls(*_rgb(value))
    lightness = min(1.0, max(0.0, lightness * lightness_factor))
    channels = colorsys.hls_to_rgb((hue + hue_shift) % 1.0, lightness, saturation)
    return "#" + "".join(f"{round(channel * 255):02X}" for channel in channels)


def _choose_text(previous, backgrounds, mode, contrast_ratio):
    """Keep readable text where possible, otherwise try preferred neutral tones."""
    neutral = (_LIGHT_TEXT, _DARK_TEXT) if mode == "dark" else (_DARK_TEXT, _LIGHT_TEXT)
    for candidate in (previous, *neutral, "#000000", "#FFFFFF"):
        if candidate and all(
            (contrast_ratio(candidate, color) or 0) >= _MIN_CONTRAST for color in backgrounds
        ):
            return candidate
    return previous


def _generated_rows(base, seeds, locks, mode, contrast_ratio):
    inputs = {seed["role"]: seed["normalized"] for seed in seeds}
    anchor = inputs.get("primary") or next(iter(inputs.values()))
    original = _canonical_colors(base["colors"])
    reference = {**original, **inputs}
    variants = (
        ("brand", 1.0, -0.08, 0.10, "Keeps the seed colors and uses closely related supporting hues"),
        ("deeper", 0.78, 0.10, 0.46, "Uses deeper brand tones with a distinct supporting accent"),
        ("lighter", 1.22, -0.18, 0.33, "Uses lighter brand tones with a shifted supporting accent"),
    )
    for name, factor, secondary_shift, accent_shift, strategy in variants:
        colors = {**_SURFACES[mode], **original}
        assigned = {
            "primary": _transform(inputs.get("primary", anchor), lightness_factor=factor),
            "secondary": _transform(
                inputs.get("secondary", anchor),
                hue_shift=0 if "secondary" in inputs else secondary_shift,
                lightness_factor=factor,
            ),
            "accent": _transform(
                inputs.get("accent", anchor),
                hue_shift=0 if "accent" in inputs else accent_shift,
                lightness_factor=factor,
            ),
        }
        colors.update(assigned)
        colors.setdefault("destructive", "#B91C1C")
        colors.setdefault("ring", colors["primary"])
        colors.update(locks)
        for fg, bg in ROLE_TEXT_PAIRS:
            if fg in locks:
                continue
            backgrounds = [colors[bg]]
            if fg == "muted_foreground":
                backgrounds.extend((colors["background"], colors["card"]))
            if fg == "foreground" and (contrast_ratio(colors["primary"], colors["background"]) or 0) < _MIN_CONTRAST:
                backgrounds.append(colors["card"])
            colors[fg] = _choose_text(colors.get(fg), backgrounds, mode, contrast_ratio)

        changes = []
        for role in COLOR_ROLES:
            before, after = reference.get(role), colors.get(role)
            if before == after:
                continue
            if role in locks:
                explanation = "Used the explicit locked value."
            elif role in SEED_ROLES:
                explanation = f"{strategy}."
            elif any(role == fg for fg, _ in TEXT_PAIRS):
                explanation = "Selected text for the resolved surface contrast."
            else:
                explanation = "Filled the semantic role for this color mode."
            changes.append({"role": role, "from": before, "to": after, "reason": explanation})
        source = {
            **(base.get("source") or {}),
            "kind": "generated", "base_id": base["id"], "strategy": strategy,
        }
        yield {
            "id": f"generated-{name}", "category": base.get("category"),
            "colors": colors, "source": source,
        }, changes


def _close_palettes(first, second):
    colors, other = first["colors"], second["colors"]
    return all(
        colors.get(role) == other.get(role)
        or (
            colors.get(role) and other.get(role)
            and _distance(colors[role], other[role]) < _NEAR_DUPLICATE_DISTANCE
        )
        for role in COLOR_ROLES
    )


def _rank(candidates, *, near_duplicates=False):
    ordered = sorted(candidates, key=lambda item: (
        item["distance"] if item["distance"] is not None else math.inf, item["id"],
    ))
    ranked = []
    signatures = set()
    for candidate in ordered:
        signature = tuple(candidate["colors"].get(role) for role in COLOR_ROLES)
        if signature in signatures:
            continue
        if near_duplicates and any(_close_palettes(candidate, prior) for prior in ranked):
            continue
        signatures.add(signature)
        ranked.append(candidate)
    return ranked


def analyze_palettes(rows, seeds, *, category, mode, contrast_ratio, generate=False, locked=None):
    """Check final role pairs before ranking by mean role-aligned OKLab distance."""
    rows = list(rows)
    seeds = list(seeds)
    locks = locked or {}
    if mode not in _SURFACES:
        raise ValueError("Palette analysis mode must be light or dark.")
    if locks and not generate:
        raise ValueError("Locked palette roles require explicit palette generation.")
    if not seeds and generate:
        base = next(
            (row for row in rows if _HEX.fullmatch(row["colors"].get("primary") or "")), None,
        )
        if base is not None:
            primary = base["colors"]["primary"]
            seeds = [{
                "role": "primary", "original": primary, "normalized": primary.upper(),
                "origin": "catalog",
            }]
    if not seeds:
        raise ValueError("Provide at least one palette seed or a relevant catalog palette for generation.")

    catalog = [_candidate(row, seeds, contrast_ratio) for row in rows]
    rejected = [candidate for candidate in catalog if not candidate["eligible"]]
    if generate:
        base = rows[0] if rows else {"id": None, "category": category, "colors": {}}
        generated = [
            _candidate(row, seeds, contrast_ratio, kind="generated", changes=changes)
            for row, changes in _generated_rows(base, seeds, locks, mode, contrast_ratio)
        ]
        rejected.extend(candidate for candidate in generated if not candidate["eligible"])
        pool = generated
    else:
        pool = catalog
    candidates = _rank(
        (candidate for candidate in pool if candidate["eligible"]), near_duplicates=generate,
    )
    if len(candidates) > 1:
        message = f"{len(candidates)} palettes pass the text-role contrast checks."
    elif candidates:
        message = "One palette passes; there is no second distinct palette to compare."
    elif generate:
        message = "No generated palette passes. Review the failed role pairs or relax a locked color."
    else:
        message = "No catalog palette passes. Try different brand colors or opt into generation."
    return {
        "category": category, "mode": mode, "seeds": seeds, "locked": locks,
        "candidates": candidates, "rejected": sorted(rejected, key=lambda item: item["id"]),
        "message": message,
    }
