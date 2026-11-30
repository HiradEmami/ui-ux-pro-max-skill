"""Local project catalog and versioned editing for the browser dashboard."""

import os
import re
import unicodedata
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4

import site_edit_workflow as editing
import site_workflow as workflow
from local_site_fields import (
    MAX_PATH_DEPTH, _documents, _fields, _get, _image_source_paths, _path_parts, _scalar_type,
)
from render_page import library_index, page_example
from site_layout import LAYOUT_DEFAULTS
from site_presets import site_preset_catalog, site_preset_options
from template_data_bundle import load_data_bundle
from template_locale import resolve_locale


_PROJECT_ID = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
_ASSET_PART = re.compile(r"[a-zA-Z0-9_-]+(?:\.[a-zA-Z0-9_-]+)*")
_COLOR = re.compile(r"#[0-9a-fA-F]{6}")
_PROJECT_METADATA = "dashboard-project.json"
_MAX_VISUAL_FIELDS = 500


def _text(value, label, limit):
    if not isinstance(value, str) or not value.strip() or len(value.strip()) > limit:
        raise ValueError(f"{label} must contain 1 to {limit} characters.")
    value = value.strip()
    if any(ord(char) < 32 or 0xD800 <= ord(char) <= 0xDFFF for char in value):
        raise ValueError(f"{label} must be a single line of Unicode text.")
    return value


def _request(data, required, optional=()):
    if not isinstance(data, dict) or not set(required) <= data.keys() or data.keys() - {*required, *optional}:
        raise ValueError("The request contains missing or unexpected fields.")


def _preview_path(project_id, version, file="index.html"):
    return f"/preview/{project_id}/{version}/{file}"


def _visual_sources(content, page):
    value = content["pages"].get(page)
    if value is None:
        return []
    sections = content.get("blocks", {})
    scope = ("pages", page)
    seen = {scope}
    sources = [scope]
    pending = [value]
    while pending:
        item = pending.pop()
        if isinstance(item, list):
            pending.extend(item)
        elif isinstance(item, dict):
            alias = item.get("$data")
            reference = item.get("$block")
            if item.keys() == {"$data"} and isinstance(alias, str):
                path = ("data", *alias.split("."))
                if len(path) <= MAX_PATH_DEPTH and path not in seen:
                    sources.append(path)
                    seen.add(path)
                # Aliased data values are literal and do not resolve other references.
                continue
            if isinstance(reference, str) and reference in sections:
                path = ("blocks", reference)
                if path not in seen:
                    sources.append(path)
                    seen.add(path)
                    pending.append(sections[reference])
            pending.extend(item.values())
    return sources


def _visual_fields(config, content, page):
    from site_shared_overrides import page_shared_overrides, referenced_shared_paths

    scopes = _visual_sources(content, page)
    shared_paths = referenced_shared_paths(config, content, page)
    current = page_shared_overrides(content, page)
    overrides = {
        path for other in content.get("shared_overrides", {})
        for path in page_shared_overrides(content, other)
    }
    if not scopes:
        return []

    root = _documents(config, content)["content"]
    image_sources = None
    output = []
    seen = set()
    for path in scopes:
        path = _path_parts(path)
        node = _get(root, path)
        if image_sources is None:
            image_sources = _image_source_paths(content)
        for field in _fields(node, "content", path, image_sources):
            field_path = tuple(field["path"])
            value_type = _scalar_type(field["value"])
            shared = field_path[0] in {"data", "blocks"}
            if (field_path not in seen and value_type in {"string", "number"}
                    and (not shared or field_path in shared_paths)):
                result = {"document": "content", "type": value_type, **field}
                if shared and value_type == "string":
                    result.update(
                        shared=True,
                        shared_value=field["value"],
                        value=current.get(field_path, field["value"]),
                        has_override=field_path in current,
                        has_overrides=field_path in overrides,
                    )
                output.append(result)
                seen.add(field_path)
                if len(output) == _MAX_VISUAL_FIELDS:
                    return output
    return output


def _scaffold(data, templates):
    _request(data, ("name", "language"), ("templates", "brief", "brand_color", "preset"))
    name = _text(data["name"], "Project name", 120)
    preset = data.get("preset")
    starter = next((item for item in site_preset_catalog() if item["key"] == preset), None)
    if "preset" in data and starter is None:
        raise ValueError("Choose a site preset from the catalog.")
    selected = data.get("templates", starter["templates"] if starter else None)
    if not isinstance(selected, list) or not selected:
        raise ValueError("Choose at least one template.")
    if not all(isinstance(key, str) and key in templates for key in selected):
        raise ValueError("Choose templates from the catalog.")
    if len(selected) != len(set(selected)):
        raise ValueError("Choose each starter template once.")
    language = resolve_locale(_text(data["language"], "Language", 255)).language
    brief = _text(data.get("brief", f"{templates[selected[0]]['title']} for {name}"), "Project brief", 400)
    color = data.get("brand_color", "#2563EB")
    if not isinstance(color, str) or not _COLOR.fullmatch(color):
        raise ValueError("Brand color must use six-digit hex, such as #2563EB.")

    config = {
        "brief": brief,
        "language": language,
        "brand": {"name": name},
        "brand_colors": [color.upper()],
        "layout": dict(LAYOUT_DEFAULTS),
        "presentation": {"width": "standard", "density": "comfortable"},
        "themes": {"default": "system"},
    }
    if starter:
        plan = site_preset_options(preset, language=language, templates=selected)
        config.update({key: plan[key] for key in ("layout", "presentation", "themes")})
        pages = plan["pages"]
        content = {"data": plan["data"], "pages": {page["slug"]: page["content"] for page in pages}}
        config["pages"] = [{key: value for key, value in page.items() if key != "content"} for page in pages]
    else:
        pages = []
        for template in selected:
            page = {"slug": template, "template": template}
            if template == "dashboard":
                page["layout"] = {"left_panel": "collapsible"}
            pages.append(page)
        config["pages"] = pages
        content = {"pages": {template: page_example(template) for template in selected}}
    return name, config, content


class DashboardProjects:
    """Own one dedicated collection of local site editing workspaces."""

    def __init__(self, workspace):
        self.root = workflow._workspace(editing._local_path(workspace), create=True)
        self.projects = workflow._workspace(self.root / "projects", create=True)
        self.templates = {entry["key"]: entry for entry in library_index()}

    def catalog(self):
        return [entry.copy() for entry in self.templates.values()]

    def presets(self):
        return site_preset_catalog()

    def _project(self, project_id):
        if not isinstance(project_id, str) or not _PROJECT_ID.fullmatch(project_id):
            raise FileNotFoundError("Project not found.")
        root = self.projects / project_id
        workflow._require(self.projects, "directory")
        workflow._require(root, "directory")
        record = workflow._read_json(root / _PROJECT_METADATA)
        if not isinstance(record, dict) or record.keys() != {"name"}:
            raise ValueError("Invalid dashboard project metadata.")
        return root, _text(record["name"], "Project name", 120)

    def _record(self, root, name, state, source=None):
        version = state["active"]
        result = {
            "id": root.name,
            "name": name,
            "revision": state["revision"],
            "version": version,
            "previous_revision": state["history"][-1] if state["history"] else None,
            "preview_url": _preview_path(root.name, version),
        }
        if source is None:
            return result
        bundle = load_data_bundle(source)
        if "maintenance" in bundle.config:
            file = ("maintenance-preview.html" if bundle.config["maintenance"].get("base_path") is not None
                    else "maintenance.html")
            result["maintenance_preview_url"] = _preview_path(root.name, version, file)
        pages = []
        for page in bundle.config["pages"]:
            template = page["template"]
            slug = page.get("slug", template)
            content = bundle.content["pages"].get(slug)
            default_title = self.templates[template]["title"]
            title = content.get("title", default_title) if isinstance(content, dict) else default_title
            if not isinstance(title, str):
                title = default_title
            pages.append({
                "slug": slug,
                "template": template,
                "title": title,
                "has_content": isinstance(content, dict) and bool(content),
                "preview_url": _preview_path(root.name, version, f"pages/{slug}/index.html"),
            })
        return {**result, "pages": pages, "has_shared_data": bool(bundle.content.get("data"))}

    def list_projects(self):
        result = []
        workflow._require(self.projects, "directory")
        for path in self.projects.iterdir():
            try:
                root, name = self._project(path.name)
                result.append(self._record(root, name, workflow._state(root)))
            except (OSError, ValueError):
                continue
        return sorted(result, key=lambda record: (record["name"].casefold(), record["id"]))

    def _install(self, name, source, stage):
        ascii_name = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode("ascii")
        slug = re.sub(r"[^a-z0-9]+", "-", ascii_name.lower()).strip("-")[:48].rstrip("-") or "project"
        project_id = f"{slug}-{uuid4().hex[:12]}"
        local = stage / "project"
        editing.initialize_site(source, local)
        workflow._write_json(local / _PROJECT_METADATA, {"name": name})
        workflow._require(self.projects, "directory")
        destination = self.projects / project_id
        if os.path.lexists(destination):
            raise FileExistsError("This project ID is already in use.")
        local.rename(destination)
        return self.get(project_id)

    def create(self, data):
        name, config, content = _scaffold(data, self.templates)
        with TemporaryDirectory(prefix=".dashboard-", dir=self.root) as temporary:
            stage = Path(temporary)
            source = stage / "data"
            source.mkdir()
            editing._write_document(source / "config.json", config)
            editing._write_document(source / "content.json", content)
            return self._install(name, source, stage)

    def import_data(self, data_dir, name=None):
        source = workflow._workspace(editing._local_path(data_dir))
        if source == self.root or source.is_relative_to(self.root) or self.root.is_relative_to(source):
            raise ValueError("Choose a source data folder separate from the dashboard workspace.")
        if name is None:
            bundle = load_data_bundle(source)
            brand = bundle.config.get("brand")
            name = brand.get("name") if isinstance(brand, dict) else None
            if name is None:
                name = source.name
        name = _text(name, "Project name", 120)
        with TemporaryDirectory(prefix=".dashboard-", dir=self.root) as temporary:
            return self._install(name, source, Path(temporary))

    def get(self, project_id):
        root, name = self._project(project_id)
        with workflow._lock(root):
            state = workflow._state(root)
            source, _ = editing._verified_version(root, state["active"])
            return self._record(root, name, state, source)

    def fields(self, project_id, document, offset=0, limit=40, *, path=()):
        root, _ = self._project(project_id)
        return editing.site_fields(root, document, path=path, offset=offset, limit=limit)

    def preview(self, project_id, data):
        _request(data, ("revision", "changes"))
        root, _ = self._project(project_id)
        result = editing.preview_site(root, data["revision"], data["changes"])
        return self._candidate(project_id, result, data["changes"])

    def visual(self, project_id, version, page):
        from site_visual_components import VISUAL_COMPONENT_KINDS, component_defaults, list_elements

        if not workflow._is_id(version) or not isinstance(page, str) or not _PROJECT_ID.fullmatch(page):
            raise ValueError("Choose a valid version and page.")
        root, _ = self._project(project_id)
        workflow._require(root / "versions", "directory")
        bundle = load_data_bundle(editing._source_version(root, version))
        if not any(item.get("slug", item["template"]) == page for item in bundle.config["pages"]):
            raise FileNotFoundError("Page not found.")
        return {
            "elements": list_elements(bundle.config, bundle.content, page),
            "fields": _visual_fields(bundle.config, bundle.content, page),
            "component_kinds": VISUAL_COMPONENT_KINDS,
            "component_defaults": {
                kind: starter for kind in VISUAL_COMPONENT_KINDS if (starter := component_defaults(kind)) is not None
            },
        }

    def visual_preview(self, project_id, data):
        _request(data, ("revision", "changes", "elements"))
        root, _ = self._project(project_id)
        result = editing.preview_site(root, data["revision"], data["changes"], element_changes=data["elements"])
        return self._candidate(project_id, result, data["changes"])

    def _candidate(self, project_id, result, changes):
        candidate = result["review_id"]
        response = {
            "review_id": candidate,
            "base_revision": result["base_revision"],
            "candidate_revision": candidate,
            "preview_url": _preview_path(project_id, candidate),
            "changed_pages": result["changed_pages"],
            "changed_files": result["changed_files"],
            "changes": changes,
        }
        site = Path(result["index_path"]).parent
        for file in ("maintenance-preview.html", "maintenance.html"):
            if (site / file).is_file():
                response["maintenance_preview_url"] = _preview_path(project_id, candidate, file)
                break
        return response

    def activate(self, project_id, data):
        _request(data, ("review_id",))
        root, _ = self._project(project_id)
        editing.activate_site(root, data["review_id"])
        return self.get(project_id)

    def rollback(self, project_id, data):
        _request(data, ("revision",))
        root, _ = self._project(project_id)
        editing.rollback_site(root, data["revision"])
        return self.get(project_id)

    def asset(self, project_id, version, relative_path):
        if not workflow._is_id(version) or not isinstance(relative_path, str):
            raise FileNotFoundError("Preview not found.")
        parts = relative_path.split("/")
        if not all(_ASSET_PART.fullmatch(part) for part in parts):
            raise FileNotFoundError("Preview file not found.")
        root, _ = self._project(project_id)
        workflow._require(root / "versions", "directory")
        site = workflow._site(root, version)
        workflow._require(site, "directory")
        manifest = workflow._read_json(site.parent / "files.json")
        if not isinstance(manifest, dict) or relative_path not in manifest:
            raise FileNotFoundError("Preview file not found.")
        directory = site
        for part in parts[:-1]:
            directory /= part
            workflow._require(directory, "directory")
        file = directory / parts[-1]
        workflow._require(file, "file")
        if workflow._digest(file) != manifest[relative_path]:
            raise ValueError("The preview file has changed outside the dashboard.")
        return file
