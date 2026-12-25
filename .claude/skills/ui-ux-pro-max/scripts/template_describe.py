"""Describe the template system compactly, for agents and people.

``render_page.py --describe [--json]`` and ``render_site.py --describe
[--json]`` print this: the templates (key and title), design themes, motion
profiles, decoration sets and materials, each with one line, and the main
flags of the tool. It is small enough for an agent to read cheaply; a test
holds it to a size budget.

- ``describe(*, site=False) -> dict``: the data.
- ``describe_text(*, site=False) -> str``: the data as compact text.
- ``describe_json(*, site=False) -> str``: the same data as compact JSON.
- ``TEXT_BUDGET`` and ``JSON_BUDGET``: maximum sizes in characters, for the
  page and the site tool.

This module is layer L3. It imports ``render_page`` and the registries inside
functions only, because ``render_page`` imports this module.
"""

from __future__ import annotations

import json


TEXT_BUDGET = 14_700   # the largest text measured 12,729 characters (site variant); about 15% above
JSON_BUDGET = 19_000   # the largest JSON measured 16,490 characters (site variant); about 15% above

_PURPOSE = {
    False: "render_page.py: render one template as an editable offline HTML page.",
    True: "render_site.py: export a site of template pages that share one set of assets.",
}
_USAGE = {
    False: 'python render_page.py "BRIEF" --layout KEY --output FILE [--design-theme ID] '
           '[--decoration-set ID|none] [--motion-profile ID|none]',
    True: 'python render_site.py "BRIEF" --output-dir DIR [--layout KEY ... | --pages FILE | --data-dir DIR | '
          '--preset ID] [--design-theme ID] [--decoration-set ID|none] [--motion-profile ID|none]',
}
_FLAGS = {
    False: (
        "\"BRIEF\" alone: a finished starter page and a JSON file with its words; --starters lists its 18 kinds, sections and looks",
        "--layout KEY --output FILE: render one template; --data-dir DIR --output FILE renders a data folder",
        "--content FILE, --language TAG, --rtl or --ltr, --brand-color HEX or ROLE=HEX, --brand-profile FILE",
        "--palette-mode light|dark, --palette-id ID, --force (replace an existing output)",
        "--design-theme ID, --decoration-set ID|none, --motion-profile ID|none: the look (see above)",
        "--list, --list-themes, --list-motion-profiles, --describe: add --json for JSON; --example KEY prints JSON content",
    ),
    True: (
        "--output-dir DIR: the new site folder; with --layout KEY (repeatable), --pages FILE, --data-dir DIR or --preset ID",
        "--design-theme ID, --decoration-set ID|none, --motion-profile ID|none: the look; a CLI flag wins over --pages",
        "--theme-switcher, --language TAG, --rtl or --ltr, --brand-color HEX or ROLE=HEX, --brand-profile FILE",
        "--palette-mode light|dark, --palette-id ID, --apply-theme (recolour an exported folder)",
        "--list-themes and --describe; add --json for JSON",
    ),
}


def describe(*, site=False):
    """Return the description as plain data: lists, strings, and None for an unset default."""
    import render_page
    import template_decoration_sets
    import template_materials
    import template_motion_profiles
    import template_themes

    return {
        "tool": "render_site.py" if site else "render_page.py",
        "purpose": _PURPOSE[bool(site)],
        "usage": _USAGE[bool(site)],
        "templates": {
            "flag": "--layout KEY",
            "items": [{"key": entry["key"], "title": entry["title"]} for entry in render_page.library_index()],
        },
        "themes": {
            "flag": "--design-theme ID",
            "items": [
                {
                    "id": theme.id,
                    "summary": theme.summary,
                    "material": theme.material,
                    "decoration_set": theme.decoration_set,
                    "motion_profile": theme.motion_profile,
                }
                for theme in template_themes.list_themes()
            ],
        },
        "motion_profiles": {
            "flag": "--motion-profile ID|none",
            "items": [{"id": profile.id, "summary": profile.summary} for profile in template_motion_profiles.list_profiles()],
        },
        "decoration_sets": {
            "flag": "--decoration-set ID|none",
            "items": [{"id": item.id, "summary": item.summary} for item in template_decoration_sets.list_sets()],
        },
        "materials": {
            "flag": "chosen by a theme's material field",
            "items": [{"id": item.id, "summary": item.summary} for item in template_materials.list_materials()],
        },
        "flags": list(_FLAGS[bool(site)]),
    }


def _section(title, rows):
    return [title] + [f"  {row}" for row in rows]


def describe_text(*, site=False):
    """Return the description as compact text, one line per item, with no trailing newline."""
    data = describe(site=site)
    lines = [data["purpose"], f"Usage: {data['usage']}"]
    templates = data["templates"]
    lines += _section(f"Templates ({templates['flag']}):", [f"{item['key']}: {item['title']}" for item in templates["items"]])
    themes = data["themes"]
    lines += _section(
        f"Design themes ({themes['flag']}; boring-default keeps the original look):",
        [
            f"{item['id']}: {item['summary']} Material {item['material']}, default set "
            f"{item['decoration_set'] or 'none'}, default motion {item['motion_profile'] or 'none'}."
            for item in themes["items"]
        ],
    )
    profiles = data["motion_profiles"]
    lines += _section(f"Motion profiles ({profiles['flag']}):", [f"{item['id']}: {item['summary']}" for item in profiles["items"]])
    sets = data["decoration_sets"]
    lines += _section(f"Decoration sets ({sets['flag']}):", [f"{item['id']}: {item['summary']}" for item in sets["items"]])
    materials = data["materials"]
    lines += _section(f"Materials ({materials['flag']}):", [f"{item['id']}: {item['summary']}" for item in materials["items"]])
    lines += _section("Main flags:", data["flags"])
    return "\n".join(lines)


def describe_json(*, site=False):
    """Return the same data as compact JSON."""
    return json.dumps(describe(site=site), ensure_ascii=True, separators=(",", ":"))
