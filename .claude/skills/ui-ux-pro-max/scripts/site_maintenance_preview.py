"""Serve an exported maintenance site over loopback for local verification."""

import argparse
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from mimetypes import guess_type
from pathlib import Path
import re
from shutil import copyfileobj
from urllib.parse import quote, urlsplit

from site_not_found import _asset_prefix


_ASSET = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")


def make_server(directory, *, mount="/", maintenance=False, retry_after=None, status_path=None, port=0):
    """Serve GET and HEAD for the example without changing any export files."""
    root = Path(directory).resolve(strict=True)
    if not root.is_dir() or not (root / "index.html").is_file():
        raise ValueError("Choose an exported site directory.")
    prefix = _asset_prefix(mount, "Mount")
    if not prefix:
        raise ValueError("Mount must be an absolute URL path.")
    if retry_after is not None and (type(retry_after) is not int or not 0 <= retry_after <= 999_999_999):
        raise ValueError("Retry interval must be a nonnegative number of seconds.")
    if status_path is not None and not all(_ASSET.fullmatch(part) for part in status_path.split("/")):
        raise ValueError("Use a mount-relative status path such as status.html.")
    if maintenance and not (root / "maintenance.html").is_file():
        raise ValueError("Export maintenance.html before enabling maintenance.")

    class Preview(BaseHTTPRequestHandler):
        def _response(self, file, status):
            with file.open("rb") as content:
                self.send_response(status)
                self.send_header("Content-Type", guess_type(file.name)[0] or "application/octet-stream")
                self.send_header("Content-Length", str(file.stat().st_size))
                if status == HTTPStatus.SERVICE_UNAVAILABLE:
                    self.send_header("Cache-Control", "no-store")
                    if retry_after is not None:
                        self.send_header("Retry-After", str(retry_after))
                self.end_headers()
                if self.command == "GET":
                    copyfileobj(content, self.wfile)

        def _file(self, relative):
            file = (root / relative).resolve()
            return file if file.is_relative_to(root) and file.is_file() else None

        def _directory_redirect(self, path, query):
            location = path + "/"
            if query:
                location += "?" + quote(query, safe="!$&'()*+,;=:@/?%")
            self.send_response(HTTPStatus.MOVED_PERMANENTLY)
            self.send_header("Location", location)
            self.send_header("Content-Length", "0")
            self.send_header("Cache-Control", "no-store")
            self.end_headers()

        def do_GET(self):
            requested = urlsplit(self.path)
            path = requested.path
            if prefix != "/" and path == prefix[:-1]:
                relative = ""
            elif path.startswith(prefix):
                relative = path[len(prefix):]
            else:
                self.send_error(HTTPStatus.NOT_FOUND)
                return
            parts = relative.removesuffix("/").split("/") if relative else []
            if not all(_ASSET.fullmatch(part) for part in parts):
                self.send_error(HTTPStatus.NOT_FOUND)
                return
            passthrough = relative.startswith("assets/") or relative in {
                "maintenance.css", "404.css", status_path,
            }
            if maintenance and not passthrough:
                file = self._file("maintenance.html")
                status = HTTPStatus.SERVICE_UNAVAILABLE
            else:
                resource = root.joinpath(*parts)
                directory = resource.is_dir()
                file = self._file(resource / "index.html" if directory else resource)
                if file is not None and directory and not path.endswith("/"):
                    self._directory_redirect(path, requested.query)
                    return
                status = HTTPStatus.OK
                if file is None:
                    file = self._file("404.html")
                    status = HTTPStatus.NOT_FOUND
            if file is None:
                self.send_error(HTTPStatus.NOT_FOUND)
            else:
                self._response(file, status)

        do_HEAD = do_GET

    return ThreadingHTTPServer(("127.0.0.1", port), Preview)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--mount", default="/")
    parser.add_argument("--maintenance", action="store_true")
    parser.add_argument("--retry-after", type=int)
    parser.add_argument("--status-path")
    parser.add_argument("--port", type=int, default=8766)
    args = parser.parse_args()
    try:
        server = make_server(args.directory, mount=args.mount, maintenance=args.maintenance,
                             retry_after=args.retry_after, status_path=args.status_path, port=args.port)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    with server:
        print(f"Preview at http://127.0.0.1:{server.server_port}{_asset_prefix(args.mount)}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
