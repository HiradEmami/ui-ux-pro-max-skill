"""Link attributes shared by breadcrumb and pagination presets."""

import re

from template_preset_support import action_link


_SITE_PATH = re.compile(r"(?:\.\./\.\./index\.html|\.\./[a-z0-9]+(?:-[a-z0-9]+)*/index\.html)")


def navigation_href(value, field):
    """Accept the exported site's document paths, fragments, and HTTPS links."""
    if isinstance(value, str) and _SITE_PATH.fullmatch(value):
        return f'href="{value}" data-preset-nav-link'
    href = action_link(value, field)
    fragment_marker = " data-preset-action" if href.startswith("#") else ""
    return f'href="{href}"{fragment_marker}'
