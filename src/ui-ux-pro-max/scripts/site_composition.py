"""Resolve explicit shared data and section references in site page inputs."""

from copy import deepcopy

from render_page import _CATALOG_CONTENT, _validate
from template_library import SECTION_OPTIONAL_FIELDS, _validate_section, _validate_section_key, product_links
from template_model import Section


_SECTION_SCHEMA = _CATALOG_CONTENT["sections"][0]
_OVERRIDE_FIELDS = {"title", "rows", *SECTION_OPTIONAL_FIELDS}


def _data_source(path, data, field):
    if not isinstance(path, str) or any(
        not part or part.strip() != part for part in path.split(".")
    ):
        raise ValueError(f"{field} needs a dotted object path for $data.")

    parts = tuple(path.split("."))
    value = data
    for part in parts:
        if not isinstance(value, dict) or part not in value:
            raise ValueError(f"{field} references unknown data path {path!r}.")
        value = value[part]

    return parts, value


def _data_value(path, data, field):
    # Values taken from data are literal, even when they contain reserved keys.
    return deepcopy(_data_source(path, data, field)[1])


def _resolve_value(value, data, field):
    if isinstance(value, list):
        return [_resolve_value(item, data, f"{field}[{index}]") for index, item in enumerate(value)]
    if not isinstance(value, dict):
        return value
    if "$block" in value:
        raise ValueError(f"{field} may use $block only as an item in page content.sections.")
    if "$data" in value:
        if value.keys() != {"$data"}:
            raise ValueError(f"{field} must contain only $data in a data reference.")
        return _data_value(value["$data"], data, field)
    return {key: _resolve_value(item, data, f"{field}.{key}") for key, item in value.items()}


def _validate_block(block, field):
    if not isinstance(block, dict):
        raise ValueError(f"{field} must be a section object with kind, title, and rows.")
    mandatory = _SECTION_SCHEMA.keys()
    if mandatory - block.keys() or block.keys() - mandatory - SECTION_OPTIONAL_FIELDS:
        raise ValueError(f"{field} must be a section object with kind, title, rows, and optional images, key, and links.")
    if block["kind"] == "markdown" and isinstance(block["rows"], str):
        block["rows"] = [[block["rows"]]]
    _validate(block, _SECTION_SCHEMA, field)
    if "key" in block:
        _validate_section_key(block["key"], f"{field}.key")
    section = Section(block["kind"], block["title"], block["rows"])
    try:
        _validate_section(section)
    except ValueError as error:
        raise ValueError(f"{field}: {error}") from error
    product_links(section, block, field)


def _block_reference(section, blocks, field):
    if section.keys() - {"$block", "overrides"}:
        raise ValueError(f"{field} must contain only $block and optional overrides.")
    key = section["$block"]
    if not isinstance(key, str) or not key.strip():
        raise ValueError(f"{field} needs a block name for $block.")
    if key not in blocks:
        raise ValueError(f"{field} references unknown block {key!r}.")

    overrides = section.get("overrides", {})
    if not isinstance(overrides, dict) or overrides.keys() - _OVERRIDE_FIELDS:
        raise ValueError(f"{field}.overrides must be an object with optional title, rows, images, key, and links.")
    return key, overrides


def _section_value(section, blocks, data, field):
    if not isinstance(section, dict) or "$block" not in section:
        return _resolve_value(section, data, field)
    key, overrides = _block_reference(section, blocks, field)
    block = deepcopy(blocks[key])
    block.update(_resolve_value(overrides, data, f"{field}.overrides"))
    _validate_block(block, field)
    return block


def _resolve_content(content, blocks, data, field):
    if not isinstance(content, dict) or "$data" in content or "$block" in content:
        return _resolve_value(content, data, field)

    resolved = {}
    for key, value in content.items():
        location = f"{field}.{key}"
        if key == "sections" and isinstance(value, list):
            resolved[key] = [
                _section_value(section, blocks, data, f"{location}[{index}]")
                for index, section in enumerate(value)
            ]
        else:
            resolved[key] = _resolve_value(value, data, location)
    return resolved


def _literal_source_paths(value, path):
    if isinstance(value, dict):
        for key, item in value.items():
            yield from _literal_source_paths(item, (*path, key))
    elif isinstance(value, list):
        for index, item in enumerate(value):
            yield from _literal_source_paths(item, (*path, index))
    else:
        yield path


def _value_source_paths(value, data, path=None):
    if isinstance(value, dict):
        if value.keys() == {"$data"}:
            parts, target = _data_source(value["$data"], data, "Page content")
            yield from _literal_source_paths(target, ("data", *parts))
        elif "$file" not in value:
            for key, item in value.items():
                yield from _value_source_paths(item, data, (*path, key) if path is not None else None)
    elif isinstance(value, list):
        for index, item in enumerate(value):
            yield from _value_source_paths(item, data, (*path, index) if path is not None else None)
    elif path is not None:
        yield path


def shared_source_paths(content, blocks, data):
    """Find authored shared leaves that contribute to a raw page's resolved content."""
    if not isinstance(content, dict) or "$data" in content or "$block" in content:
        yield from _value_source_paths(content, data)
        return

    for key, value in content.items():
        if key != "sections" or not isinstance(value, list):
            yield from _value_source_paths(value, data)
            continue
        for section in value:
            if not isinstance(section, dict) or "$block" not in section:
                yield from _value_source_paths(section, data)
                continue
            reference, overrides = _block_reference(section, blocks, "Page content section")
            for name, item in blocks[reference].items():
                if name not in overrides and name not in {"kind", "key"}:
                    yield from _value_source_paths(item, data, ("blocks", reference, name))
            yield from _value_source_paths(overrides, data)


def _resolved_blocks(blocks, data):
    resolved_blocks = {}
    for key, section in blocks.items():
        if not isinstance(key, str) or not key.strip():
            raise ValueError("Site blocks must use nonblank names.")
        field = f"Site block {key!r}"
        block = _resolve_value(section, data, field)
        _validate_block(block, field)
        resolved_blocks[key] = block
    return resolved_blocks


def _page_sources(content, blocks, data, resolved_blocks, overrides):
    if not overrides:
        return resolved_blocks, data
    sections = content.get("sections", []) if isinstance(content, dict) else []
    local_blocks = {}
    if isinstance(sections, list):
        for section in sections:
            if isinstance(section, dict) and "$block" in section:
                key, _ = _block_reference(section, blocks, "Page content section")
                if key not in local_blocks:
                    local_blocks[key] = deepcopy(blocks[key])
    local_data = deepcopy(data) if any(path[0] == "data" for path in overrides) else data
    for (kind, *path), value in overrides.items():
        target = local_data if kind == "data" else local_blocks
        for part in path[:-1]:
            target = target[part]
        target[path[-1]] = value
    return {**resolved_blocks, **_resolved_blocks(local_blocks, local_data)}, local_data


def resolve_site_pages(pages, *, blocks=None, data=None, shared_overrides=None):
    """Return detached page inputs for standard rendering, or None for the default catalog."""
    if data is not None and not isinstance(data, dict):
        raise ValueError("Site data must be an object.")
    if blocks is not None and not isinstance(blocks, dict):
        raise ValueError("Site blocks must be an object.")
    data = {} if data is None else data
    blocks = {} if blocks is None else blocks
    resolved_blocks = _resolved_blocks(blocks, data)

    if pages is None:
        return None
    if not isinstance(pages, list) or not pages:
        raise ValueError("Pages must be a nonempty array.")

    resolved = []
    for number, page in enumerate(pages, 1):
        if not isinstance(page, dict):
            raise ValueError(f"Page {number} must be an object.")
        item = deepcopy(page)
        if "content" in page:
            slug = page.get("slug", page.get("template"))
            overrides = shared_overrides.get(slug) if shared_overrides else None
            page_blocks, page_data = _page_sources(page["content"], blocks, data, resolved_blocks, overrides)
            item["content"] = _resolve_content(page["content"], page_blocks, page_data, f"Page {number} content")
        resolved.append(item)
    return resolved
