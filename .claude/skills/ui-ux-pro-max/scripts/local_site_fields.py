"""Discover and replace existing scalar values in local site data."""

from copy import deepcopy
import math


MAX_PATH_DEPTH = 32
MAX_BATCH_SIZE = 32
MAX_PAGE_SIZE = 100
MAX_TEXT_BYTES = 16 * 1024

_MAX_KEY_BYTES = 512
_MAX_SAFE_INTEGER = (1 << 53) - 1
_EDITABLE_ROOTS = {
    "config": frozenset({
        "brief", "language", "rtl", "brand", "brand_colors", "palette_mode", "palette_id",
        "navigation", "layout", "themes", "presentation", "pages", "maintenance",
    }),
    "content": frozenset({"pages", "blocks", "data", "not_found", "maintenance"}),
}
_REFERENCE_KEYS = frozenset({"$file", "$data", "$block", "src"})


def _utf8_fits(text, maximum):
    if len(text) > maximum:
        return False
    try:
        return len(text.encode("utf-8")) <= maximum
    except UnicodeEncodeError:
        return False


def _valid_key(value):
    return type(value) is str and _utf8_fits(value, _MAX_KEY_BYTES)


def _path_parts(path):
    if not isinstance(path, (list, tuple)) or len(path) > MAX_PATH_DEPTH:
        raise ValueError(f"A field path must be an array of at most {MAX_PATH_DEPTH} segments.")
    if not all(_valid_key(part) or (type(part) is int and part >= 0) for part in path):
        raise ValueError("Field path segments must be UTF-8 object keys or nonnegative integer indices.")
    return tuple(path)


def _documents(config, content):
    documents = {"config": config, "content": content}
    for name, value in documents.items():
        if not isinstance(value, dict):
            raise ValueError(f"The {name} document must be an object.")
    return documents


def _select_document(documents, name):
    if type(name) is not str or name not in documents:
        raise ValueError("Choose the config or content document.")
    return documents[name]


def _get(root, path):
    value = root
    for part in path:
        if isinstance(value, dict) and type(part) is str and part in value:
            value = value[part]
        elif isinstance(value, list) and type(part) is int and part < len(value):
            value = value[part]
        else:
            raise ValueError(f"No existing field at {list(path)!r}.")
    return value


def _image_source_paths(content):
    """Protect shared data when it supplies the source of an image."""
    paths = set()
    pending = [content]
    while pending:
        value = pending.pop()
        if isinstance(value, dict):
            source = value.get("src")
            if isinstance(source, dict) and source.keys() == {"$data"}:
                alias = source["$data"]
                if isinstance(alias, str):
                    paths.add(("data", *alias.split(".")))
            pending.extend(value.values())
        elif isinstance(value, list):
            pending.extend(value)
    return paths


def _editable_path(document, path, image_sources):
    if not path:
        return True
    if path[0] not in _EDITABLE_ROOTS[document] or _REFERENCE_KEYS.intersection(path):
        return False
    if document == "content":
        # Preserve deep links to pages of a chaptered delivery catalog.
        report_page_key = (
            len(path) == 7 and path[0] == "pages" and path[2] == "chapters"
            and path[4] == "pages" and path[6] == "key"
        )
        return path not in image_sources and not report_page_key
    # Changing a config page's identity can redirect output and detach its content.
    return not (len(path) >= 3 and path[0] == "pages" and path[2] in {"slug", "template"})


def _scalar_type(value):
    kind = type(value)
    if kind is str and _utf8_fits(value, MAX_TEXT_BYTES):
        return "string"
    if kind is bool:
        return "boolean"
    if (kind is int and abs(value) <= _MAX_SAFE_INTEGER) or (kind is float and math.isfinite(value)):
        return "number"
    if value is None:
        return "null"
    return None


def _fields(node, document, path, image_sources):
    if not _editable_path(document, path, image_sources):
        return
    if _scalar_type(node) is not None:
        yield {"path": list(path), "value": node}
        return
    if len(path) == MAX_PATH_DEPTH:
        return
    if isinstance(node, dict):
        children = ((key, node[key]) for key in sorted(k for k in node if _valid_key(k)))
    elif isinstance(node, list):
        children = enumerate(node)
    else:
        return
    for part, child in children:
        yield from _fields(child, document, (*path, part), image_sources)


def editable_fields(config, content, document, path=(), offset=0, limit=40):
    """Return a bounded page of editable values with full typed paths."""
    if type(offset) is not int or offset < 0:
        raise ValueError("Field offset must be a nonnegative integer.")
    if type(limit) is not int or not 1 <= limit <= MAX_PAGE_SIZE:
        raise ValueError(f"Field page size must be between 1 and {MAX_PAGE_SIZE}.")
    root = _select_document(_documents(config, content), document)
    path = _path_parts(path)
    node = _get(root, path)
    image_sources = _image_source_paths(content) if document == "content" else set()
    fields = []
    next_offset = None
    for index, field in enumerate(_fields(node, document, path, image_sources)):
        if index < offset:
            continue
        if len(fields) == limit:
            next_offset = index
            break
        fields.append(field)
    return {"document": document, "path": list(path), "fields": fields, "next_offset": next_offset}


def apply_field_changes(config, content, changes):
    """Validate a batch against both originals, then return detached revised documents."""
    if not isinstance(changes, list) or not 1 <= len(changes) <= MAX_BATCH_SIZE:
        raise ValueError(f"Supply between 1 and {MAX_BATCH_SIZE} field changes.")
    documents = _documents(config, content)
    image_sources = _image_source_paths(content)
    replacements = {}
    for change in changes:
        if not isinstance(change, dict) or change.keys() != {"document", "path", "value"}:
            raise ValueError("Every field change needs document, path, and value.")
        document = change["document"]
        root = _select_document(documents, document)
        path = _path_parts(change["path"])
        if not path or not _editable_path(document, path, image_sources):
            raise ValueError(f"The {document} field at {list(path)!r} is not editable.")
        key = (document, path)
        if key in replacements:
            raise ValueError(f"The {document} field at {list(path)!r} is changed more than once.")
        previous_type = _scalar_type(_get(root, path))
        replacement = change["value"]
        if previous_type is None or _scalar_type(replacement) != previous_type:
            raise ValueError(
                f"The {document} field at {list(path)!r} needs an existing scalar "
                f"and a bounded UTF-8 value of the same JSON type."
            )
        replacements[key] = replacement

    proposed = {name: deepcopy(value) for name, value in documents.items()}
    for (document, path), value in replacements.items():
        _get(proposed[document], path[:-1])[path[-1]] = value
    return proposed["config"], proposed["content"]
