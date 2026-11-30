"""Serve the template management dashboard on the local loopback address."""

import argparse
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import re
from secrets import compare_digest, token_urlsafe
from time import monotonic
from urllib.parse import parse_qs, unquote, urlsplit

from local_site_fields import _path_parts
from template_data_bundle import _READ_FLAGS, _checked_stat, _json_object


_BIND_ADDRESS = "127.0.0.1"
_MAX_BODY = 1024 * 1024
_REJECT_BODY_TIMEOUT = 0.25
_MAX_FIELD_PATH_BYTES = 20 * 1024
_ASSETS = Path(__file__).resolve().with_name("site_dashboard_assets")
_STATIC = {
    "/": "index.html", "/dashboard.css": "dashboard.css", "/dashboard.js": "dashboard.js",
    "/editor": "editor.html", "/editor/": "editor.html", "/editor.css": "editor.css", "/editor.js": "editor.js",
    "/command-picker.css": "command-picker.css", "/command-picker.js": "command-picker.js",
}
_FRAME_ASSETS = {"/inspect-frame.js": "inspect-frame.js", "/inspect-frame.css": "inspect-frame.css"}
_FRAME_INJECTION = (
    b'<link rel="stylesheet" href="/inspect-frame.css">\n'
    b'<script src="/inspect-frame.js" defer></script>\n'
)
_MAX_INSPECT_HTML = 24 * 1024 * 1024
_MIME = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "text/javascript; charset=utf-8",
    ".svg": "image/svg+xml",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
}
_PROJECT_PATH = re.compile(
    r"/api/projects/([a-z0-9]+(?:-[a-z0-9]+)*)(?:/(fields|preview|activate|rollback|visual|visual-preview))?"
)
_PREVIEW_PATH = re.compile(r"/(preview|inspect)/([a-z0-9]+(?:-[a-z0-9]+)*)/([a-f0-9]{32})/(.+)")
_FILE_PART = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")
_DASHBOARD_POLICY = (
    "default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self' data:; "
    "connect-src 'self'; frame-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'"
)
_PREVIEW_POLICY = (
    "sandbox allow-scripts; default-src 'none'; script-src 'self' 'unsafe-inline'; "
    "style-src 'self' 'unsafe-inline'; img-src 'self' data:; media-src data:; font-src 'self'; "
    "base-uri 'none'; form-action 'none'; frame-ancestors 'self'"
)


class RequestError(ValueError):
    def __init__(self, status, message):
        super().__init__(message)
        self.status = status


class _DashboardServer(ThreadingHTTPServer):
    def __init__(self, projects, port):
        super().__init__((_BIND_ADDRESS, port), _Handler)
        self.projects = projects
        self.token = token_urlsafe(32)
        actual_port = self.server_address[1]
        self.authority = f"{_BIND_ADDRESS}:{actual_port}" if actual_port != 80 else _BIND_ADDRESS
        self.origin = f"http://{self.authority}"


def _field_options(query):
    raw = parse_qs(query, keep_blank_values=True, strict_parsing=True, errors="strict", max_num_fields=4)
    if set(raw) - {"document", "offset", "limit", "path"} or any(len(values) != 1 for values in raw.values()):
        raise ValueError("Use each field list option at most once.")
    document = raw.get("document", ["content"])[0]
    if document not in {"config", "content"}:
        raise ValueError("Choose config or content.")
    offset = raw.get("offset", ["0"])[0]
    limit = raw.get("limit", ["40"])[0]
    if any(not re.fullmatch(r"[0-9]{1,8}", value) for value in (offset, limit)) or not 1 <= int(limit) <= 100:
        raise ValueError("Choose a nonnegative offset and a limit from 1 to 100.")
    path = ()
    if "path" in raw:
        encoded_path = raw["path"][0]
        if len(encoded_path.encode("utf-8")) > _MAX_FIELD_PATH_BYTES:
            raise ValueError("The field path is too large.")
        try:
            path = json.loads(encoded_path, parse_constant=_reject_constant)
        except (ValueError, RecursionError) as error:
            raise ValueError("Send the field path as a JSON array.") from error
        _path_parts(path)
    return document, int(offset), int(limit), path


def _reject_constant(value):
    raise ValueError(f"{value} is not valid JSON.")


class _Handler(BaseHTTPRequestHandler):
    server_version = "UIProDashboard"
    sys_version = ""

    def setup(self):
        self.request.settimeout(15)
        super().setup()

    def log_message(self, _format, *_args):
        # Keep the terminal for startup, validation errors, and explicit shutdown.
        pass

    def _headers(self, status, kind, size, *, preview=False):
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(size))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Permissions-Policy", "camera=(), microphone=(), geolocation=(), payment=()")
        self.send_header("Content-Security-Policy", _PREVIEW_POLICY if preview else _DASHBOARD_POLICY)
        if not preview:
            self.send_header("Cross-Origin-Resource-Policy", "same-origin")
        self.end_headers()

    def _json(self, status, payload):
        content = json.dumps(payload, ensure_ascii=False, allow_nan=False).encode("utf-8")
        self._headers(status, "application/json; charset=utf-8", len(content))
        if self.command != "HEAD":
            self.wfile.write(content)

    def send_error(self, code, message=None, explain=None):
        # BaseHTTPServer uses this for rejected protocol lines and unknown HTTP verbs.
        self.close_connection = True
        self._json(code, {"error": self.responses.get(code, ("Request failed", ""))[0]})

    def _file(self, path, *, preview=False, inspect=False):
        kind = _MIME.get(path.suffix.lower())
        if kind is None:
            raise RequestError(HTTPStatus.NOT_FOUND, "No such preview asset.")
        try:
            expected = _checked_stat(path, directory=False, field="Dashboard asset")
            source = os.fdopen(os.open(path, _READ_FLAGS), "rb")
        except (OSError, ValueError) as error:
            raise RequestError(HTTPStatus.NOT_FOUND, "No such dashboard asset.") from error
        with source:
            if not os.path.samestat(expected, os.fstat(source.fileno())):
                raise RequestError(HTTPStatus.NOT_FOUND, "The dashboard asset changed while it was opened.")
            if inspect and path.suffix.lower() == ".html":
                if expected.st_size > _MAX_INSPECT_HTML:
                    raise RequestError(HTTPStatus.REQUEST_ENTITY_TOO_LARGE, "This page is too large to inspect.")
                markup = source.read(_MAX_INSPECT_HTML + 1)
                if len(markup) != expected.st_size or b"</head>" not in markup:
                    raise RequestError(HTTPStatus.BAD_REQUEST, "This page could not be prepared for selection.")
                markup = markup.replace(b"</head>", _FRAME_INJECTION + b"</head>", 1)
                self._headers(HTTPStatus.OK, kind, len(markup), preview=True)
                if self.command != "HEAD":
                    self.wfile.write(markup)
                return
            self._headers(HTTPStatus.OK, kind, expected.st_size, preview=preview)
            if self.command == "HEAD":
                return
            remaining = expected.st_size
            try:
                while remaining:
                    chunk = source.read(min(remaining, 64 * 1024))
                    if not chunk:
                        break
                    self.wfile.write(chunk)
                    remaining -= len(chunk)
            except OSError:
                self.close_connection = True

    def _require_host(self):
        host = self.headers.get_all("Host", [])
        if host != [self.server.authority]:
            raise RequestError(HTTPStatus.FORBIDDEN, "Use the local dashboard address printed in the terminal.")

    def _require_write_access(self):
        origin = self.headers.get_all("Origin", [])
        token = self.headers.get_all("X-Uipro-Token", [])
        if (origin != [self.server.origin] or len(token) != 1 or not token[0].isascii()
                or not compare_digest(token[0], self.server.token)):
            raise RequestError(HTTPStatus.FORBIDDEN, "Open the local dashboard before making changes.")

    def _body_length(self):
        lengths = self.headers.get_all("Content-Length", [])
        if len(lengths) == 1 and re.fullmatch(r"[0-9]{1,10}", lengths[0]):
            return int(lengths[0])
        return None

    def _reject(self, status, message):
        self.close_connection = True
        self._json(status, {"error": message})
        if (self.command != "POST" or self._body_read or self.headers.get_all("Transfer-Encoding")
                or self.headers.get_all("Expect")):
            return
        remaining = self._body_length()
        if remaining is None or not 0 < remaining <= _MAX_BODY:
            return

        # An immediate close with unread bytes can reset the response on Windows.
        # Discard a well-framed rejected body only after sending the error.
        deadline = monotonic() + _REJECT_BODY_TIMEOUT
        try:
            while remaining:
                timeout = deadline - monotonic()
                if timeout <= 0:
                    break
                self.connection.settimeout(timeout)
                chunk = self.rfile.read1(min(remaining, 64 * 1024))
                if not chunk:
                    break
                remaining -= len(chunk)
        except OSError:
            pass  # Stop waiting if the peer times out or disconnects.

    def _body(self):
        if self.headers.get_all("Transfer-Encoding"):
            raise RequestError(HTTPStatus.BAD_REQUEST, "Send a JSON body with a fixed length.")
        kind = self.headers.get_all("Content-Type", [])
        if len(kind) != 1 or kind[0].split(";", 1)[0].strip().lower() != "application/json":
            raise RequestError(HTTPStatus.UNSUPPORTED_MEDIA_TYPE, "Send an application/json body.")
        length = self._body_length()
        if length is None:
            raise RequestError(HTTPStatus.BAD_REQUEST, "Send a valid content length.")
        if length > _MAX_BODY:
            raise RequestError(HTTPStatus.REQUEST_ENTITY_TOO_LARGE, "The edit request is too large.")
        try:
            raw = self.rfile.read(length)
            self._body_read = True
            if len(raw) != length:
                raise ValueError("The JSON request body is incomplete.")
            payload = json.loads(raw.decode("utf-8"), object_pairs_hook=_json_object, parse_constant=_reject_constant)
        except (ValueError, RecursionError) as error:
            raise RequestError(HTTPStatus.BAD_REQUEST, "Send a valid UTF-8 JSON object without duplicate fields.") from error
        if not isinstance(payload, dict):
            raise RequestError(HTTPStatus.BAD_REQUEST, "Send a JSON object.")
        return payload

    def _get(self, path, query):
        projects = self.server.projects
        if path in _STATIC:
            return self._file(_ASSETS / _STATIC[path])
        if path in _FRAME_ASSETS:
            return self._file(_ASSETS / _FRAME_ASSETS[path], preview=True)
        preview = _PREVIEW_PATH.fullmatch(path)
        if preview:
            mode, project_id, version, relative = preview.groups()
            if not all(_FILE_PART.fullmatch(part) for part in relative.split("/")):
                raise RequestError(HTTPStatus.NOT_FOUND, "No such preview asset.")
            return self._file(projects.asset(project_id, version, relative), preview=True, inspect=mode == "inspect")
        if path == "/api/session":
            return self._json(HTTPStatus.OK, {"token": self.server.token})
        if path == "/api/catalog":
            return self._json(HTTPStatus.OK, {"templates": projects.catalog(), "presets": projects.presets()})
        if path == "/api/projects":
            return self._json(HTTPStatus.OK, {"projects": projects.list_projects()})
        project = _PROJECT_PATH.fullmatch(path)
        if project:
            project_id, action = project.groups()
            if action is None:
                return self._json(HTTPStatus.OK, projects.get(project_id))
            if action == "fields":
                document, offset, limit, field_path = _field_options(query)
                result = projects.fields(project_id, document, offset=offset, limit=limit, path=field_path)
                return self._json(HTTPStatus.OK, result)
            if action == "visual":
                options = parse_qs(query, keep_blank_values=True, strict_parsing=True, errors="strict", max_num_fields=2)
                if options.keys() != {"version", "page"} or any(len(value) != 1 for value in options.values()):
                    raise ValueError("Choose a page and its version.")
                return self._json(HTTPStatus.OK, projects.visual(project_id, options["version"][0], options["page"][0]))
        raise RequestError(HTTPStatus.NOT_FOUND, "No such dashboard page.")

    def _post(self, path):
        self._require_write_access()
        projects = self.server.projects
        if path == "/api/projects":
            return self._json(HTTPStatus.CREATED, projects.create(self._body()))
        project = _PROJECT_PATH.fullmatch(path)
        if project:
            project_id, action = project.groups()
            if action in {"preview", "activate", "rollback"}:
                handler = getattr(projects, action)
                return self._json(HTTPStatus.OK, handler(project_id, self._body()))
            if action == "visual-preview":
                return self._json(HTTPStatus.OK, projects.visual_preview(project_id, self._body()))
        raise RequestError(HTTPStatus.NOT_FOUND, "No such dashboard action.")

    def _request(self, write=False):
        self._body_read = False
        try:
            self._require_host()
            url = urlsplit(self.path)
            if url.scheme or url.netloc or url.fragment or not url.path.startswith("/"):
                raise RequestError(HTTPStatus.BAD_REQUEST, "Use a local dashboard path.")
            path = unquote(url.path, errors="strict")
            if write:
                if url.query:
                    raise RequestError(HTTPStatus.BAD_REQUEST, "Send action settings in the JSON body.")
                self._post(path)
            else:
                self._get(path, url.query)
        except RequestError as error:
            self._reject(error.status, str(error))
        except FileNotFoundError:
            self._reject(HTTPStatus.NOT_FOUND, "No such dashboard project or preview asset.")
        except FileExistsError:
            self._reject(HTTPStatus.CONFLICT, "That local project already exists.")
        except (ConnectionError, TimeoutError):
            self.close_connection = True
        except (ValueError, RecursionError) as error:
            self._reject(HTTPStatus.BAD_REQUEST, str(error))
        except OSError:
            self._reject(HTTPStatus.INTERNAL_SERVER_ERROR, "The dashboard could not access its local workspace.")

    def do_GET(self):
        self._request()

    def do_HEAD(self):
        self._request()

    def do_POST(self):
        self._request(write=True)


def make_server(projects, port=0):
    """Bind a dashboard instance to the IPv4 loopback interface."""
    if type(port) is not int or not 0 <= port <= 65535:
        raise ValueError("Choose a port from 0 to 65535.")
    return _DashboardServer(projects, port)


def serve(workspace, port=8765, *, import_data=None, project_name=None):
    """Run the dashboard and optionally initialize one project from a local data folder."""
    from site_dashboard_projects import DashboardProjects

    if project_name is not None and import_data is None:
        raise ValueError("--project-name requires --import-data.")
    with make_server(DashboardProjects(workspace), port) as server:
        if import_data is not None:
            server.projects.import_data(import_data, name=project_name)
        print(server.origin + "/", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", required=True, type=Path, help="Local folder for dashboard projects.")
    parser.add_argument("--port", type=int, default=8765, help="Loopback port, or 0 for an available port.")
    parser.add_argument("--import-data", type=Path, help="Initialize a project from an existing local data folder.")
    parser.add_argument("--project-name", help="Name for the imported project.")
    args = parser.parse_args()
    try:
        serve(args.workspace, args.port, import_data=args.import_data, project_name=args.project_name)
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
