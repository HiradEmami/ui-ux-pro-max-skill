"""Scope edits to an authored shared text source or an individual referring page."""

from copy import deepcopy

from local_site_fields import (
    MAX_BATCH_SIZE, _editable_path, _get, _image_source_paths, _path_parts, _scalar_type, apply_field_changes,
)
from site_composition import shared_source_paths


_FIELD_EDIT = {"document", "path", "value"}
_SHARED_EDIT = _FIELD_EDIT | {"scope", "page"}


def _authored_page(config, content, page):
    if not isinstance(page, str) or not any(
        item.get("slug", item.get("template")) == page for item in config["pages"]
    ):
        raise ValueError(f"Unknown page {page!r} for a shared field.")
    return content["pages"].get(page)


def _shared_leaf(path, image_sources):
    return (
        len(path) >= 2 and path[0] in {"data", "blocks"}
        and not (path[0] == "blocks" and len(path) >= 3 and path[2] in {"kind", "key"})
        and _editable_path("content", path, image_sources)
    )


def referenced_shared_paths(config, content, page):
    """Return exact editable scalar source paths used by this authored page."""
    authored = _authored_page(config, content, page)
    image_sources = _image_source_paths(content)
    result = set()
    for path in shared_source_paths(authored, content.get("blocks", {}), content.get("data", {})):
        try:
            path = _path_parts(path)
        except ValueError:
            continue
        if _shared_leaf(path, image_sources) and _scalar_type(_get(content, path)) is not None:
            result.add(path)
    return result


def page_shared_overrides(content, page):
    """Read a page's saved local values without resolving the referenced source."""
    pages = content.get("shared_overrides", {})
    if not isinstance(pages, dict):
        raise ValueError("Shared overrides must be an object keyed by page slug.")
    entries = pages.get(page, [])
    if not isinstance(entries, list):
        raise ValueError(f"Shared overrides for page {page!r} must be an array.")
    result = {}
    for entry in entries:
        if not isinstance(entry, dict) or entry.keys() != {"path", "value"}:
            raise ValueError("A shared override needs exactly a path and a value.")
        path = _path_parts(entry["path"])
        if path in result:
            raise ValueError(f"Duplicate shared override at {list(path)!r}.")
        result[path] = entry["value"]
    return result


def _check_text_change(content, path, value, image_sources):
    if not _shared_leaf(path, image_sources):
        raise ValueError(f"The shared field at {list(path)!r} is not editable.")
    original = _get(content, path)
    if _scalar_type(original) != "string" or _scalar_type(value) != "string":
        raise ValueError(f"The shared field at {list(path)!r} needs existing, bounded UTF-8 text.")
    return original


def _validated_overrides(config, content):
    pages = content.get("shared_overrides", {})
    if not isinstance(pages, dict):
        raise ValueError("Shared overrides must be an object keyed by page slug.")
    image_sources = _image_source_paths(content)
    result = {}
    for page in pages:
        _authored_page(config, content, page)
        values = page_shared_overrides(content, page)
        for path, value in values.items():
            _check_text_change(content, path, value, image_sources)
        result[page] = values
    return result


def shared_overrides_for_render(config, content):
    """Validate saved overrides and select those still referenced by the corresponding page."""
    result = {}
    for page, values in _validated_overrides(config, content).items():
        if values:
            paths = referenced_shared_paths(config, content, page)
            active = {path: value for path, value in values.items() if path in paths}
            if active:
                result[page] = active
    return result


def _write_overrides(content, pages):
    revised = {
        page: [{"path": list(path), "value": value} for path, value in values.items()]
        for page, values in pages.items() if values
    }
    if revised:
        content["shared_overrides"] = revised
    else:
        content.pop("shared_overrides", None)


def apply_visual_field_changes(config, content, changes):
    """Apply an ordered visual batch without mutating the active site's source documents."""
    if not isinstance(changes, list) or not 1 <= len(changes) <= MAX_BATCH_SIZE:
        raise ValueError(f"Supply between 1 and {MAX_BATCH_SIZE} field changes.")
    ordinary, scoped = [], []
    for edit in changes:
        if isinstance(edit, dict) and edit.keys() == _FIELD_EDIT:
            ordinary.append(edit)
        elif isinstance(edit, dict) and edit.keys() == _SHARED_EDIT:
            scoped.append(edit)
        else:
            raise ValueError("Each visual edit needs a document, path, and value. Shared edits also need a page and scope.")
    if not scoped:
        return apply_field_changes(config, content, ordinary)

    if ordinary:
        proposed_config, proposed_content = apply_field_changes(config, content, ordinary)
    else:
        proposed_config, proposed_content = deepcopy(config), deepcopy(content)
    overrides = _validated_overrides(proposed_config, proposed_content)
    initial_overrides = deepcopy(overrides)
    image_sources = _image_source_paths(proposed_content)
    seen = set()
    references = {}
    for edit in scoped:
        scope = edit["scope"]
        if edit["document"] != "content" or scope not in ("page", "shared"):
            raise ValueError("Shared field scope must be page or shared and edit the content document.")
        page = edit["page"]
        if not isinstance(page, str):
            raise ValueError("A shared field edit needs the slug of a referring page.")
        path = _path_parts(edit["path"])
        value = edit["value"]
        original = _check_text_change(proposed_content, path, value, image_sources)
        if page not in references:
            references[page] = referenced_shared_paths(proposed_config, proposed_content, page)
        if path not in references[page]:
            raise ValueError(f"Page {page!r} does not reference the shared field at {list(path)!r}.")
        target = (scope, page if scope == "page" else None, path)
        if target in seen:
            raise ValueError("A shared field is changed more than once in the same scope.")
        seen.add(target)

        if scope == "page":
            if value == original:
                if page in overrides:
                    overrides[page].pop(path, None)
            else:
                overrides.setdefault(page, {})[path] = value
        else:
            _get(proposed_content, path[:-1])[path[-1]] = value
            for values in overrides.values():
                values.pop(path, None)
    if overrides != initial_overrides:
        _write_overrides(proposed_content, overrides)
    return proposed_config, proposed_content
