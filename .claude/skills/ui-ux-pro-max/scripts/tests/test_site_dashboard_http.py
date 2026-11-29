"""Exercise the management dashboard through its actual loopback boundary."""

from contextlib import closing
from http.client import HTTPConnection
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from threading import Thread
import unittest
from unittest.mock import patch
from urllib.parse import urlencode


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import site_dashboard


_VERSION = "a" * 32


class _Projects:
    def __init__(self, preview):
        self.output = preview
        self.writes = []
        self.reads = []

    def catalog(self):
        return [{"key": "landing"}]

    def presets(self):
        return [{"key": "delivery", "templates": ["landing"]}]

    def list_projects(self):
        return [{"id": "store"}]

    def create(self, payload):
        self.writes.append(("create", payload))
        return {"id": "store"}

    def get(self, project_id):
        if project_id != "store":
            raise FileNotFoundError(project_id)
        return {"id": project_id}

    def fields(self, project_id, document, *, offset, limit, path=()):
        self.reads.append(("fields", project_id, document, offset, limit, path))
        return {"fields": [{"value": "عنوان"}]}

    def preview(self, project_id, payload):
        self.writes.append(("preview", project_id, payload))
        return {"review_id": _VERSION}

    def visual(self, project_id, version, page):
        self.reads.append(("visual", project_id, version, page))
        return {"elements": [], "fields": []}

    def visual_preview(self, project_id, payload):
        self.writes.append(("visual-preview", project_id, payload))
        return {"review_id": _VERSION}

    def activate(self, project_id, payload):
        self.writes.append(("activate", project_id, payload))
        return {"version": _VERSION}

    def rollback(self, project_id, payload):
        self.writes.append(("rollback", project_id, payload))
        return {"version": _VERSION}

    def asset(self, project_id, version, relative):
        self.reads.append(("asset", project_id, version, relative))
        if (project_id, version) != ("store", _VERSION) or relative not in {"index.html", "assets/site.css"}:
            raise FileNotFoundError(relative)
        return self.output / relative


class DashboardHttpTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        scratch = Path(directory.name)
        (scratch / "index.html").write_text(
            '<!DOCTYPE html><html><head><link rel="stylesheet" href="assets/site.css"></head>'
            '<body><h1>Local preview</h1></body></html>',
            encoding="utf-8",
        )
        (scratch / "editor.html").write_text("<p>Annotate the preview</p>", encoding="utf-8")
        (scratch / "inspect-frame.js").write_text("/* frame selection bridge */", encoding="utf-8")
        (scratch / "dashboard.css").write_text("main { display: block; }", encoding="utf-8")
        (scratch / "assets").mkdir()
        (scratch / "assets/site.css").write_text("main { display: grid; }", encoding="utf-8")
        assets = patch.object(site_dashboard, "_ASSETS", scratch)
        assets.start()
        self.addCleanup(assets.stop)
        self.projects = _Projects(scratch)
        self.server = site_dashboard.make_server(self.projects)
        self.addCleanup(self.server.server_close)
        self.loop = Thread(target=self.server.serve_forever, kwargs={"poll_interval": 0.01}, daemon=True)
        self.loop.start()
        self.addCleanup(self.loop.join, 2)
        self.addCleanup(self.server.shutdown)

    def request(self, method, path, *, body=None, headers=None):
        with closing(HTTPConnection(*self.server.server_address, timeout=4)) as client:
            client.request(method, path, body=body, headers=headers or {})
            response = client.getresponse()
            return response.status, response.headers, response.read()

    def write_headers(self):
        status, _, body = self.request("GET", "/api/session")
        self.assertEqual(status, 200)
        return {
            "Origin": self.server.origin,
            "X-Uipro-Token": json.loads(body)["token"],
            "Content-Type": "application/json",
        }

    def test_reads_catalog_projects_and_paged_fields(self):
        for path, response in (
            ("/api/catalog", {"templates": [{"key": "landing"}],
                              "presets": [{"key": "delivery", "templates": ["landing"]}]}),
            ("/api/projects", {"projects": [{"id": "store"}]}),
            ("/api/projects/store", {"id": "store"}),
            ("/api/projects/store/fields?document=config&offset=2&limit=8", {"fields": [{"value": "عنوان"}]}),
        ):
            with self.subTest(path=path):
                status, headers, body = self.request("GET", path)
                self.assertEqual(status, 200)
                self.assertEqual(headers["Content-Type"], "application/json; charset=utf-8")
                self.assertEqual(headers["Cache-Control"], "no-store")
                self.assertEqual(json.loads(body), response)
        self.assertEqual(self.projects.reads, [("fields", "store", "config", 2, 8, ())])
        self.assertEqual(self.request("GET", "/api/projects/unknown")[0], 404)
        for query in ("limit=101", "offset=-1", "document=config&document=content", "source=data", "document="):
            with self.subTest(query=query):
                self.assertEqual(self.request("GET", f"/api/projects/store/fields?{query}")[0], 400)
        self.assertEqual(len(self.projects.reads), 1)

    def test_reads_nested_fields_only_for_a_bounded_typed_json_path(self):
        base = "/api/projects/store/fields?"
        valid = ["pages", "عنوان", 2]
        query = urlencode({"document": "content", "offset": 1, "limit": 20,
                           "path": json.dumps(valid, ensure_ascii=False)})
        status, _, _ = self.request("GET", base + query)
        self.assertEqual(status, 200)
        self.assertEqual(self.projects.reads, [("fields", "store", "content", 1, 20, valid)])

        for invalid in ("false", "[false]", "[-1]", "[{}]", "[1.0]", '["x"', '"a"'):
            with self.subTest(invalid=invalid):
                self.assertEqual(self.request("GET", base + urlencode({"path": invalid}))[0], 400)
        for invalid in (["x"] * 33, ["x" * (site_dashboard._MAX_FIELD_PATH_BYTES + 1)]):
            with self.subTest(length=len(invalid)):
                query = urlencode({"path": json.dumps(invalid)})
                self.assertEqual(self.request("GET", base + query)[0], 400)
        self.assertEqual(self.request("GET", base + "path=%ff")[0], 400)
        self.assertEqual(len(self.projects.reads), 1)

    def test_validates_host_origin_and_token_before_mutating(self):
        self.assertEqual(self.server.server_address[0], "127.0.0.1")
        status, headers, _ = self.request("GET", "/api/session", headers={"Host": "other.example"})
        self.assertEqual(status, 403)
        self.assertIsNone(headers["Access-Control-Allow-Origin"])
        auth = self.write_headers()
        for forbidden in (
            {},
            {"Origin": "https://other.example"},
            {"X-Uipro-Token": "another-token"},
            {"Host": "other.example"},
        ):
            with self.subTest(forbidden=forbidden):
                headers = {**auth, **forbidden} if forbidden else {"Content-Type": "application/json"}
                self.assertEqual(self.request("POST", "/api/projects", body=b"{}", headers=headers)[0], 403)
        self.assertEqual(self.projects.writes, [])

    def test_routes_writes_only_for_the_matching_method(self):
        auth = self.write_headers()
        self.assertEqual(self.request("GET", "/api/projects/store/activate")[0], 404)
        self.assertEqual(self.request("POST", "/api/projects?apply=1", body=b"{}", headers=auth)[0], 400)
        for action, payload, result_code in (
            ("", {"name": "فروشگاه"}, 201),
            ("/store/preview", {"revision": _VERSION, "changes": []}, 200),
            ("/store/activate", {"review_id": _VERSION}, 200),
            ("/store/rollback", {"revision": _VERSION}, 200),
        ):
            with self.subTest(action=action):
                body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
                self.assertEqual(self.request("POST", "/api/projects" + action, body=body, headers=auth)[0], result_code)
        self.assertEqual([call[0] for call in self.projects.writes], ["create", "preview", "activate", "rollback"])
        self.assertEqual(self.projects.writes[0][1]["name"], "فروشگاه")

    def test_rejects_invalid_or_oversized_json_before_dispatch(self):
        auth = self.write_headers()
        for body in (b"{", b"null", b'{"name":"x","name":"y"}', b'{"value": NaN}', b'{"value":"\xff"}'):
            with self.subTest(body=body):
                self.assertEqual(self.request("POST", "/api/projects", body=body, headers=auth)[0], 400)
        status, _, _ = self.request("POST", "/api/projects", body=b"", headers={
            **auth, "Content-Length": str(site_dashboard._MAX_BODY + 1),
        })
        self.assertEqual(status, 413)
        self.assertEqual(self.request("POST", "/api/projects", body=b"{}", headers={
            **auth, "Content-Type": "text/plain",
        })[0], 415)
        self.assertEqual(self.projects.writes, [])

    def test_inspection_selectors_are_injected_only_into_inspected_html(self):
        suffix = f"/store/{_VERSION}"
        status, headers, inspected = self.request("GET", "/inspect" + suffix + "/index.html")
        self.assertEqual(status, 200)
        self.assertIn("sandbox allow-scripts;", headers["Content-Security-Policy"])
        self.assertEqual(inspected.count(b'/inspect-frame.js'), 1)
        self.assertIn(b'<h1>Local preview</h1>', inspected)
        self.assertEqual(inspected.count(b'</head>'), 1)
        status, headers, empty = self.request("HEAD", "/inspect" + suffix + "/index.html")
        self.assertEqual(status, 200)
        self.assertEqual(int(headers["Content-Length"]), len(inspected))
        self.assertEqual(empty, b"")
        plain = self.request("GET", "/preview" + suffix + "/index.html")[2]
        self.assertEqual(plain, (self.projects.output / "index.html").read_bytes())
        self.assertNotIn(b"/inspect-frame.js", plain)
        self.assertNotIn(b"/inspect-frame.js", self.request("GET", "/inspect" + suffix + "/assets/site.css")[2])
        self.assertEqual(self.request("GET", "/editor/?project=store")[0], 200)
        bridge = self.request("GET", "/inspect-frame.js")
        self.assertEqual(bridge[0], 200)
        self.assertIsNone(bridge[1]["Cross-Origin-Resource-Policy"])
        with patch.object(site_dashboard, "_MAX_INSPECT_HTML", 1):
            self.assertEqual(self.request("GET", "/inspect" + suffix + "/index.html")[0], 413)
        self.assertEqual(self.projects.writes, [])

    def test_visual_requests_separate_reading_and_authenticated_draft_building(self):
        path = "/api/projects/store/visual"
        self.assertEqual(self.request("GET", path + f"?version={_VERSION}&page=overview")[0], 200)
        self.assertEqual(self.projects.reads, [("visual", "store", _VERSION, "overview")])
        for query in (f"version={_VERSION}", f"version={_VERSION}&page=first&page=second"):
            self.assertEqual(self.request("GET", path + "?" + query)[0], 400)
        draft = "/api/projects/store/visual-preview"
        self.assertEqual(self.request("GET", draft)[0], 404)
        body = b'{"revision":"base","changes":[],"elements":[]}'
        self.assertEqual(self.request("POST", draft, body=body, headers={"Content-Type": "application/json"})[0], 403)
        self.assertEqual(self.request("POST", draft, body=body, headers=self.write_headers())[0], 200)
        self.assertEqual(self.projects.writes, [("visual-preview", "store", json.loads(body))])

    def test_preview_is_read_only_and_uses_sandbox_and_asset_allowlist(self):
        prefix = f"/preview/store/{_VERSION}"
        status, headers, body = self.request("GET", prefix + "/index.html?uipro-theme=dark")
        self.assertEqual(status, 200)
        self.assertIn("sandbox allow-scripts;", headers["Content-Security-Policy"])
        self.assertIn("form-action 'none'", headers["Content-Security-Policy"])
        self.assertEqual(headers["X-Content-Type-Options"], "nosniff")
        self.assertIn(b"assets/site.css", body)
        status, headers, body = self.request("HEAD", prefix + "/assets/site.css")
        self.assertEqual(status, 200)
        self.assertEqual(headers["Content-Type"], "text/css; charset=utf-8")
        self.assertGreater(int(headers["Content-Length"]), 0)
        self.assertEqual(body, b"")
        prior = len(self.projects.reads)
        for relative in ("../index.html", "%2e%2e/index.html", "assets%5csite.css", "assets//site.css"):
            with self.subTest(relative=relative):
                self.assertEqual(self.request("GET", f"{prefix}/{relative}")[0], 404)
        self.assertEqual(prior, len(self.projects.reads))
        self.assertEqual(self.request("POST", prefix + "/index.html", body=b"{}", headers=self.write_headers())[0], 404)
        self.assertEqual(self.request("GET", prefix + "/content.json")[0], 404)
        status, headers, _ = self.request("GET", "/dashboard.css")
        self.assertEqual(status, 200)
        self.assertNotIn("sandbox", headers["Content-Security-Policy"])
        self.assertIn("frame-ancestors 'none'", headers["Content-Security-Policy"])


if __name__ == "__main__":
    unittest.main()
