"""Read design settings, page content, and local assets from a data folder."""

from base64 import b64encode
from copy import deepcopy
import csv
from dataclasses import dataclass, field as dataclass_field
from io import StringIO
import json
import os
from pathlib import Path
import stat

from template_preset_support import photo_slots
from template_shop_media import MAX_IMAGE_BYTES, MAX_PAGE_IMAGE_BYTES


_MAX_JSON_BYTES = 8 * 1024 * 1024
_MAX_FILE_VALUE_BYTES = 1024 * 1024
_REPARSE_POINT = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0)
_READ_FLAGS = (
    os.O_RDONLY | getattr(os, "O_BINARY", 0)
    | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
)
_RASTER_TYPES = {".jpg": "jpeg", ".jpeg": "jpeg", ".png": "png", ".webp": "webp"}
_VALUE_TYPES = {".txt", ".md", ".csv"}
SITE_STYLE_FILE = "site-custom.css"
PAGE_STYLE_FILES = ("inherited-overrides.css", "page-custom.css")
_MEDIA_KINDS = {"products", "gallery"}
_WINDOWS_DEVICES = {"AUX", "CON", "NUL", "PRN", "CONIN$", "CONOUT$"}
_WINDOWS_DEVICES.update(f"{prefix}{number}" for prefix in ("COM", "LPT") for number in "123456789¹²³")


def _checked_stat(path, *, directory, field):
    try:
        info = path.lstat()
    except (OSError, ValueError) as error:
        raise ValueError(f"{field} cannot access {path.name or path}") from error
    if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & _REPARSE_POINT:
        raise ValueError(f"{field} cannot use a symbolic link or reparse point: {path.name}")
    expected = stat.S_ISDIR if directory else stat.S_ISREG
    if not expected(info.st_mode):
        kind = "directory" if directory else "regular file"
        raise ValueError(f"{field} must use a {kind}: {path.name}")
    return info


def _read_bounded(path, maximum, field):
    expected = _checked_stat(path, directory=False, field=field)
    if expected.st_size > maximum:
        raise ValueError(f"{field} exceeds the {maximum // 1024} KiB size limit")
    try:
        with os.fdopen(os.open(path, _READ_FLAGS), "rb") as handle:
            if not os.path.samestat(expected, os.fstat(handle.fileno())):
                raise ValueError(f"{field} changed while it was being opened")
            data = handle.read(maximum + 1)
    except OSError as error:
        raise ValueError(f"{field} cannot read {path.name}") from error
    if len(data) > maximum:
        raise ValueError(f"{field} exceeds the {maximum // 1024} KiB size limit")
    return data


def _path_parts(value, field):
    if not isinstance(value, str) or not value:
        raise ValueError(f"{field} must be a relative path within the data folder")
    parts = value.replace("\\", "/").split("/")
    for part in parts:
        if (not part or part in {".", ".."} or part.endswith((" ", "."))
                or any(ord(char) < 32 or char in ':<>|?*"' for char in part)
                or part.split(".", 1)[0].upper() in _WINDOWS_DEVICES):
            raise ValueError(f"{field} must be a relative path within the data folder without traversal")
    return parts


def _json_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate key {key!r}")
        result[key] = value
    return result


def _read_document(root, name):
    data = _read_bounded(root / name, _MAX_JSON_BYTES, name)
    try:
        document = json.loads(data.decode("utf-8-sig"), object_pairs_hook=_json_object)
    except (ValueError, RecursionError) as error:
        raise ValueError(f"{name} must contain valid UTF-8 JSON: {error}") from error
    if not isinstance(document, dict):
        raise ValueError(f"{name} must contain a JSON object")
    return document


def is_style_source(path):
    """Recognize the same editable styles in direct builds and version snapshots."""
    parts = path.parts
    return parts == ("styles", SITE_STYLE_FILE) or (
        len(parts) == 3 and parts[0] == "styles" and parts[-1] in PAGE_STYLE_FILES
    )


@dataclass
class DataBundle:
    """A read-only folder snapshot with separate config and content documents."""

    root: Path
    config: dict
    content: dict
    _images: dict = dataclass_field(default_factory=dict, init=False, repr=False)

    def _asset_path(self, parts, field):
        current = self.root
        _checked_stat(current, directory=True, field=field)
        for part in parts[:-1]:
            current = current / part
            _checked_stat(current, directory=True, field=field)
        return current / parts[-1]

    def read_styles(self, slug=None):
        """Read optional author styles in cascade order from their conventional paths."""
        if slug is None:
            parts = ("styles",)
            filenames = (SITE_STYLE_FILE,)
        else:
            slug_parts = _path_parts(slug, "Page style slug")
            if len(slug_parts) != 1:
                raise ValueError("Page style slug must be a single path segment")
            parts = ("styles", slug_parts[0])
            filenames = PAGE_STYLE_FILES
        directory = self.root
        for part in parts:
            directory /= part
            if not os.path.lexists(directory):
                return {}
            _checked_stat(directory, directory=True, field="Styles folder")
        result = {}
        for name in filenames:
            path = directory / name
            if not os.path.lexists(path):
                continue
            field = f"Style {'/'.join((*parts, name))}"
            data = _read_bounded(path, _MAX_FILE_VALUE_BYTES, field)
            try:
                css = data.decode("utf-8-sig").strip()
            except UnicodeDecodeError as error:
                raise ValueError(f"{field} must contain UTF-8 CSS") from error
            if css:
                result[name] = css + "\n"
        return result

    def _file_value(self, value, field):
        parts = _path_parts(value, field)
        extension = Path(parts[-1]).suffix.lower()
        if extension not in _VALUE_TYPES:
            raise ValueError(f"{field} must reference a .txt, .md, or .csv file")
        path = self._asset_path(parts, field)
        data = _read_bounded(path, _MAX_FILE_VALUE_BYTES, field)
        try:
            text = data.decode("utf-8-sig")
        except UnicodeDecodeError as error:
            raise ValueError(f"{field} must reference UTF-8 text") from error
        if extension == ".csv":
            try:
                return list(csv.reader(StringIO(text, newline=""), strict=True))
            except csv.Error as error:
                raise ValueError(f"{field} must reference a valid CSV file: {error}") from error
        return text.replace("\r\n", "\n").replace("\r", "\n")

    def resolve_values(self, value, field="content"):
        """Expand explicit file references and return detached JSON values."""
        try:
            return self._resolve_values(value, field)
        except RecursionError as error:
            raise ValueError(f"{field} contains too many nested values") from error

    def _resolve_values(self, value, field):
        if isinstance(value, list):
            return [self._resolve_values(item, f"{field}[{index}]") for index, item in enumerate(value)]
        if not isinstance(value, dict):
            return deepcopy(value)
        if "$file" in value:
            if value.keys() != {"$file"}:
                raise ValueError(f"{field} must contain only $file when referencing a file")
            return self._file_value(value["$file"], f"{field}.$file")
        return {key: self._resolve_values(item, f"{field}.{key}") for key, item in value.items()}

    def _image_value(self, value, field):
        parts = _path_parts(value, field)
        mime = _RASTER_TYPES.get(Path(parts[-1]).suffix.lower())
        if mime is None:
            raise ValueError(f"{field} must reference a local PNG, JPEG, or WebP file")
        key = tuple(parts)
        if key not in self._images:
            path = self._asset_path(parts, field)
            data = _read_bounded(path, MAX_IMAGE_BYTES, field)
            encoded = b64encode(data).decode("ascii")
            if len(self._images) >= 8:
                self._images.pop(next(iter(self._images)))
            self._images[key] = f"data:image/{mime};base64,{encoded}", len(data)
        return self._images[key]

    def resolve_image(self, value, field):
        """Inline one bounded local raster using the bundle's asset checks."""
        return self._image_value(value, field)[0]

    def _resolve_audio(self, value, field):
        from template_preset_motion_content import MAX_WAV_BYTES, WAV_PREFIX

        if not isinstance(value, dict) or value.keys() != {"src"} or not isinstance(value["src"], str):
            raise ValueError(f"{field} must contain a local WAV src")
        source = value["src"]
        if source.startswith(WAV_PREFIX):
            return
        parts = _path_parts(source, f"{field}.src")
        if Path(parts[-1]).suffix.lower() != ".wav":
            raise ValueError(f"{field}.src must reference a local WAV file")
        path = self._asset_path(parts, f"{field}.src")
        data = _read_bounded(path, MAX_WAV_BYTES, f"{field}.src")
        value["src"] = WAV_PREFIX + b64encode(data).decode("ascii")

    def _resolve_video(self, value, field):
        from template_preset_commerce_motions import MAX_VIDEO_BYTES, VIDEO_TYPES, validate_video, video_source

        source = value["video_url"]
        if isinstance(source, str) and source.startswith(("data:", "https://")):
            return video_source(source, field)[1]
        parts = _path_parts(source, field)
        mime = VIDEO_TYPES.get(Path(parts[-1]).suffix.lower())
        if mime is None:
            raise ValueError(f"{field} must reference a local MP4 or WebM video")
        asset = self._asset_path(parts, field)
        data = _read_bounded(asset, MAX_VIDEO_BYTES, field)
        size = validate_video(mime, data, field)
        value["video_url"] = f"data:video/{mime};base64," + b64encode(data).decode("ascii")
        return size

    def resolve_profile_path(self, value, field):
        """Resolve a relative brand profile within the data folder."""
        parts = _path_parts(value, field)
        if Path(parts[-1]).suffix.lower() != ".json":
            raise ValueError(f"{field} must reference a local .json file")
        return self._asset_path(parts, field)

    def resolve_content(self, content, field="content"):
        """Resolve a page's file references and inline its local media."""
        result = self.resolve_values(content, field)
        if not isinstance(result, dict):
            return result
        pending = []

        def add_image(image, slot):
            if image is None:
                return
            if (not isinstance(image, dict) or image.keys() != {"src", "alt"}
                    or not isinstance(image["src"], str)
                    or not isinstance(image["alt"], str) or not image["alt"].strip()):
                raise ValueError(f"{slot} must contain src and alt text, or be null")
            if not image["src"].startswith("data:image/"):
                pending.append((image, f"{slot}.src"))

        if "cover_image" in result:
            add_image(result["cover_image"], f"{field}.cover_image")
        sections = result.get("sections")
        for index, section in enumerate(sections if isinstance(sections, list) else ()):
            if not isinstance(section, dict):
                continue
            kind = section.get("kind")
            rows = section.get("rows")
            if kind == "markdown" and isinstance(rows, str):
                section["rows"] = [[rows]]
            for name, kinds in (("images", _MEDIA_KINDS), ("alternate_images", {"products"})):
                if name not in section:
                    continue
                location = f"{field}.sections[{index}].{name}"
                if not isinstance(kind, str) or kind not in kinds:
                    supported = "products and gallery sections" if name == "images" else "products sections"
                    raise ValueError(f"{location} is available only for {supported}")
                slots = section[name]
                if not isinstance(rows, list) or not isinstance(slots, list) or len(rows) != len(slots):
                    raise ValueError(f"{location} must be an array with one entry per row")
                for row, image in enumerate(slots):
                    add_image(image, f"{location}[{row}]")
        presets = result.get("presets")
        if isinstance(presets, dict):
            from template_preset_commerce_motions import MAX_PAGE_VIDEO_BYTES

            video_bytes = 0
            for key, payload in presets.items():
                slot_prefix = f"{field}.presets.{key}"
                for image, slot in photo_slots(payload, slot_prefix):
                    add_image(image, slot)
                if isinstance(payload, dict) and "audio" in payload:
                    self._resolve_audio(payload["audio"], f"{slot_prefix}.audio")
                items = payload.get("items") if isinstance(payload, dict) else None
                for position, item in enumerate(items if isinstance(items, list) else ()):
                    if isinstance(item, dict) and "video_url" in item:
                        video_bytes += self._resolve_video(item, f"{slot_prefix}.items[{position}].video_url")
                        if video_bytes > MAX_PAGE_VIDEO_BYTES:
                            raise ValueError(f"{field} may contain at most {MAX_PAGE_VIDEO_BYTES // 1024} KiB of video")
        image_bytes = 0
        for image, location in pending:
            image["src"], size = self._image_value(image["src"], location)
            image_bytes += size
            if image_bytes > MAX_PAGE_IMAGE_BYTES:
                raise ValueError(f"{field} may contain at most 4 MiB of images per page")
        return result


def load_data_bundle(data_dir):
    """Load the two fixed UTF-8 JSON documents without modifying the folder."""
    path = Path(data_dir).expanduser()
    if str(path).startswith(("//", "\\\\")):
        raise ValueError("Choose a local data folder")
    root = Path(os.path.abspath(path))
    for parent in reversed(root.parents):
        _checked_stat(parent, directory=True, field="Data folder")
    _checked_stat(root, directory=True, field="Data folder")
    return DataBundle(root, _read_document(root, "config.json"), _read_document(root, "content.json"))
