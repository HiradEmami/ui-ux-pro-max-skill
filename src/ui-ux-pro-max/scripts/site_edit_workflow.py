"""Versioned local data-folder editing for the site renderer."""

from hashlib import sha256
import json
import os
from pathlib import Path, PurePosixPath
import shutil
from tempfile import TemporaryDirectory
from uuid import uuid4

from local_site_fields import apply_field_changes, editable_fields
from render_site import export_site_data
import site_workflow as workflow
from template_data_bundle import (
    _MAX_FILE_VALUE_BYTES,
    _MAX_JSON_BYTES,
    _RASTER_TYPES,
    _VALUE_TYPES,
    _path_parts,
    _read_bounded,
    _read_document,
    is_style_source,
    load_data_bundle,
)
from template_preset_commerce_motions import MAX_VIDEO_BYTES, VIDEO_TYPES
from template_preset_motion_content import MAX_WAV_BYTES
from template_shop_media import MAX_IMAGE_BYTES


_DOCUMENTS = frozenset({"config.json", "content.json"})
_MAX_SOURCE_BYTES = 512 * 1024 * 1024
_MAX_SOURCE_ENTRIES = 8192


def _local_path(path):
    root = Path(os.path.abspath(Path(path).expanduser()))
    if os.name == "nt" and root.anchor.startswith("\\\\"):
        raise ValueError("Choose a local drive path for site editing.")
    return root


def _source_limit(path, brand_profile):
    if path.as_posix() in _DOCUMENTS or path == brand_profile:
        return _MAX_JSON_BYTES
    suffix = path.suffix.lower()
    if suffix in _RASTER_TYPES:
        return MAX_IMAGE_BYTES
    if suffix in VIDEO_TYPES:
        return MAX_VIDEO_BYTES
    if suffix == ".wav":
        return MAX_WAV_BYTES
    if suffix in _VALUE_TYPES or is_style_source(path):
        return _MAX_FILE_VALUE_BYTES
    return None


def _source_files(source, *, destination=None, initial=False):
    """Copy and fingerprint the bounded files supported by a data bundle."""
    workflow._require(source, "directory")
    config = _read_document(source, "config.json")
    brand_profile = None
    if "brand_profile" in config:
        parts = _path_parts(config["brand_profile"], "config.json.brand_profile")
        brand_profile = Path(*parts)
        if brand_profile.suffix.lower() != ".json":
            raise ValueError("config.json.brand_profile must reference a local .json file")
    if destination is not None:
        destination.mkdir()
    files = {}
    pending = [source]
    visited = 0
    total = 0
    while pending:
        for path in pending.pop().iterdir():
            visited += 1
            if visited > _MAX_SOURCE_ENTRIES:
                raise ValueError("The site data folder has too many entries.")
            kind = workflow._kind(path)
            if kind == "directory":
                pending.append(path)
                continue
            relative = path.relative_to(source)
            maximum = _source_limit(relative, brand_profile)
            if maximum is None:
                if initial:
                    continue
                raise ValueError(f"Unexpected file in the site data snapshot: {relative}")
            name = relative.as_posix()
            _path_parts(name, "Site data file")
            data = _read_bounded(path, maximum, f"Site data file {name}")
            total += len(data)
            if total > _MAX_SOURCE_BYTES:
                raise ValueError("The site data snapshot exceeds 512 MiB.")
            files[name] = sha256(data).hexdigest()
            if destination is not None:
                copy = destination / relative
                copy.parent.mkdir(parents=True, exist_ok=True)
                copy.write_bytes(data)
    if not _DOCUMENTS <= files.keys():
        raise ValueError("Site editing needs config.json and content.json in the data folder.")
    return files


def _write_document(path, value):
    encoded = json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    if len(encoded.encode("utf-8")) > _MAX_JSON_BYTES:
        raise ValueError(f"{path.name} is larger than the data folder limit after editing.")
    path.write_text(encoded, encoding="utf-8", newline="\n")


def _source_version(root, version):
    container = workflow._site(root, version).parent
    source = container / "data"
    manifest = container / "data-files.json"
    if not os.path.lexists(manifest):
        raise ValueError("Choose a workspace initialized for local site editing.")
    recorded = workflow._read_json(manifest)
    if _source_files(source) != recorded:
        raise ValueError("Site data snapshot was edited. Its files and the active selection were preserved.")
    return source


def _verified_version(root, version):
    source = _source_version(root, version)
    return source, workflow._verified_files(root, version)


def _new_version(root, source, *, documents=None, initial=False):
    version = uuid4().hex
    versions = root / "versions"
    workflow._require(versions, "directory")
    with TemporaryDirectory(prefix=".site-edit-", dir=versions) as temporary:
        pending = Path(temporary) / "version"
        pending.mkdir()
        data = pending / "data"
        source_manifest = _source_files(source, destination=data, initial=initial)
        if documents is not None:
            for name, value in zip(("config.json", "content.json"), documents, strict=True):
                _write_document(data / name, value)
            source_manifest = _source_files(data)
        export_site_data(data, pending / "site")
        output_manifest = workflow._files(pending / "site")
        workflow._write_json(pending / "data-files.json", source_manifest)
        workflow._write_json(pending / "files.json", output_manifest)
        pending.rename(versions / version)
    return version, output_manifest


def _discard_unselected_version(root, version, contents):
    try:
        if os.path.lexists(root / "current.json"):
            state = workflow._state(root)
            if version in [state["active"], *state["history"]]:
                return
        container = workflow._site(root, version).parent
        versions = (root / "versions").resolve(strict=True)
        if versions.parent != root.resolve(strict=True):
            return
        expected = versions / version
        if container.resolve(strict=True) != expected or set(p.name for p in container.iterdir()) != {
            "data", "site", "data-files.json", "files.json",
        }:
            return
        _, actual = _verified_version(root, version)
        if actual == contents:
            shutil.rmtree(expected)
    except (OSError, ValueError):
        # A candidate that no longer matches the generated version is retained.
        return


def _status(root, state):
    version = state["active"]
    return {
        "version": version,
        "revision": state["revision"],
        "index_path": str(workflow._site(root, version) / "index.html"),
        "previous_versions": len(state["history"]),
    }


def _checked_revision(state, revision):
    if revision != state["revision"]:
        raise ValueError("The site revision has changed. Read the current version and try again.")


def initialize_site(data_dir, workspace):
    """Snapshot an existing data folder into a dedicated local edit workspace."""
    source = workflow._workspace(_local_path(data_dir))
    destination = _local_path(workspace)
    source_location = source.resolve(strict=True)
    destination_location = destination.resolve()
    if destination_location.is_relative_to(source_location) or source_location.is_relative_to(destination_location):
        raise ValueError("Choose a site editing workspace separate from the source data folder.")
    root = workflow._workspace(destination, create=True)
    with workflow._lock(root), workflow._empty_workspace(root):
        version, files = _new_version(root, source, initial=True)
        try:
            workflow._set_active(root, version, [])
        except OSError:
            if not os.path.lexists(root / "current.json"):
                _discard_unselected_version(root, version, files)
            raise
        return _status(root, workflow._state(root))


def site_status(workspace):
    """Return the current local version and entry point."""
    root = workflow._workspace(_local_path(workspace))
    with workflow._lock(root):
        state = workflow._state(root)
        _verified_version(root, state["active"])
        return _status(root, state)


def site_fields(workspace, document, path=(), offset=0, limit=40):
    """Read a page of editable fields from the current source revision."""
    root = workflow._workspace(_local_path(workspace))
    with workflow._lock(root):
        state = workflow._state(root)
        source = _source_version(root, state["active"])
        bundle = load_data_bundle(source)
        fields = editable_fields(bundle.config, bundle.content, document, path, offset, limit)
        return {**fields, "revision": state["revision"], "version": state["active"]}


def _changed_pages(changes, before, after):
    if any(name.startswith("assets/") for name in changes):
        candidates = before.keys() | after.keys()
    else:
        candidates = changes.keys()
    slugs = set()
    for name in candidates:
        parts = PurePosixPath(name).parts
        if len(parts) >= 3 and parts[0] == "pages":
            slugs.add(parts[1])
    return sorted(slugs)


def preview_site(workspace, revision, changes, *, element_changes=None):
    """Build and review a local candidate without selecting it."""
    root = workflow._workspace(_local_path(workspace))
    with workflow._lock(root):
        state = workflow._state(root)
        _checked_revision(state, revision)
        workflow._require(root / "reviews", "directory")
        source, before = _verified_version(root, state["active"])
        bundle = load_data_bundle(source)
        if element_changes is not None and (not isinstance(changes, list) or not isinstance(element_changes, list)):
            raise ValueError("Field and component changes must be arrays.")
        documents = bundle.config, bundle.content
        if element_changes:
            from site_visual_components import apply_element_changes

            documents = apply_element_changes(*documents, element_changes)
        if changes and element_changes is not None:
            from site_shared_overrides import apply_visual_field_changes

            documents = apply_visual_field_changes(*documents, changes)
        elif element_changes is None:
            documents = apply_field_changes(*documents, changes)
        if documents == (bundle.config, bundle.content):
            raise ValueError("These edits do not change the current site data.")
        candidate, after = _new_version(root, source, documents=documents)
        try:
            review = workflow._save_review(root, state, candidate, before, after)
        except Exception:
            if not os.path.lexists(root / "reviews" / candidate):
                _discard_unselected_version(root, candidate, after)
            raise
        differences = workflow._file_changes(before, after)
        return {
            "review_id": candidate,
            "review_path": str(review),
            "index_path": str(workflow._site(root, candidate) / "index.html"),
            "base_revision": state["revision"],
            "changed_pages": _changed_pages(differences, before, after),
            "changed_files": differences,
        }


def activate_site(workspace, review_id):
    """Select a validated draft locally if it still matches the active base."""
    if not workflow._is_id(review_id):
        raise ValueError("Choose a valid review ID from this local site workspace.")
    root = workflow._workspace(_local_path(workspace))
    with workflow._lock(root):
        state = workflow._state(root)
        review = workflow._review(root, root / "reviews" / review_id)
        workflow._require_fresh_review(state, review)
        _verified_version(root, state["active"])
        _verified_version(root, review_id)
        workflow._set_active(root, review_id, [*state["history"], state["active"]])
        return _status(root, workflow._state(root))


def rollback_site(workspace, revision):
    """Restore the previously selected local inputs and output together."""
    root = workflow._workspace(_local_path(workspace))
    with workflow._lock(root):
        state = workflow._state(root)
        _checked_revision(state, revision)
        if not state["history"]:
            raise ValueError("There is no previous site version to restore.")
        previous = state["history"][-1]
        _verified_version(root, state["active"])
        _verified_version(root, previous)
        workflow._set_active(root, previous, state["history"][:-1])
        return _status(root, workflow._state(root))
