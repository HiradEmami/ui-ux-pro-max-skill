"""Exercise maintenance exports, the example HTTP host, and local draft preview."""

from contextlib import contextmanager
from http.client import HTTPConnection
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from threading import Thread
import unittest
from urllib.parse import urljoin

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from render_site import export_site_data
from site_dashboard import make_server as dashboard_server
from site_dashboard_projects import DashboardProjects
from site_maintenance_preview import make_server as maintenance_server


@contextmanager
def serving(server):
    with server:
        worker = Thread(target=server.serve_forever, kwargs={"poll_interval": 0.02}, daemon=True)
        worker.start()
        connection = HTTPConnection("127.0.0.1", server.server_port, timeout=5)
        try:
            yield connection
        finally:
            connection.close()
            server.shutdown()
            worker.join()


def request(connection, method, path):
    connection.request(method, path)
    response = connection.getresponse()
    return response.status, response.headers, response.read()


def maintenance_bundle(directory, *, mount="/manual/", enabled=True):
    config = {
        "brief": "A documentation site with local operations information", "language": "fa",
        "brand": {"name": "میزنو"},
        "pages": [{"template": "landing", "slug": "overview"}, {"template": "content", "slug": "status"}],
        "not_found": {"base_path": mount},
    }
    content = {"pages": {}}
    if enabled:
        config["maintenance"] = {"base_path": mount}
        content["maintenance"] = {
            "message": {"$file": "notice.txt"}, "status_url": "pages/status/index.html",
        }
    directory.mkdir()
    write_bundle(directory, config, content)
    (directory / "notice.txt").write_text("به‌روزرسانی سامانه در جریان است.", encoding="utf-8")
    return config, content


def write_bundle(directory, config, content):
    for name, value in (("config", config), ("content", content)):
        (directory / f"{name}.json").write_text(json.dumps(value, ensure_ascii=False), encoding="utf-8")


class MaintenanceTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)

    def test_opt_in_export_keeps_existing_pages_and_404(self):
        for enabled in (False, True):
            source = self.root / f"data-{enabled}"
            maintenance_bundle(source, enabled=enabled)
            index = export_site_data(source, self.root / f"site-{enabled}")
            site = index.parent
            self.assertTrue(index.is_file())
            self.assertTrue((site / "404.html").is_file())
            self.assertTrue((site / "pages/overview/index.html").is_file())
            self.assertEqual((site / "maintenance.html").is_file(), enabled)

    def test_hosted_and_offline_links_show_branded_persian_message(self):
        for mount in (None, "/", "/manual/"):
            case = self.root / ("offline" if mount is None else "root" if mount == "/" else "mounted")
            case.mkdir()
            source = case / "data"
            maintenance_bundle(source, mount=mount)
            site = export_site_data(source, case / "site").parent
            html = (site / "maintenance.html").read_text(encoding="utf-8")
            self.assertIn('<html lang="fa" dir="rtl">', html)
            self.assertIn("میزنو", html)
            self.assertIn("به‌روزرسانی سامانه در جریان است.", html)
            self.assertIn(f'href="{mount or ""}pages/status/index.html"', html)
            self.assertNotIn("زمان تقریبی بازگشت", html)
            self.assertNotIn("<script", html)
            self.assertIn(f'href="{mount or ""}assets/base.css"', html)
            if mount is not None:
                preview = (site / "maintenance-preview.html").read_text(encoding="utf-8")
                self.assertIn('href="assets/base.css"', preview)
            self.assertTrue((site / "assets/base.css").is_file())

    def test_invalid_separate_config_and_content_never_write_output(self):
        source = self.root / "data"
        config, content = maintenance_bundle(source)
        for key, value, message in (
            ("base_path", "/../", "maintenance.base_path"),
            ("status_url", "http://example.com/", "maintenance.status_url"),
            ("recovery_estimate", "", "maintenance.recovery_estimate"),
        ):
            config["maintenance"] = {"base_path": "/manual/"}
            content["maintenance"] = {}
            target = config if key == "base_path" else content
            target["maintenance"][key] = value
            write_bundle(source, config, content)
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, message):
                export_site_data(source, self.root / "site")
            self.assertFalse((self.root / "site").exists())

    def test_loopback_get_head_retry_assets_and_recovery(self):
        for mount in ("/", "/manual/"):
            source = self.root / ("root" if mount == "/" else "mounted")
            maintenance_bundle(source, mount=mount)
            site = export_site_data(source, source.with_name(source.name + "-site")).parent
            for retry in (120, None):
                with serving(maintenance_server(site, mount=mount, maintenance=True, retry_after=retry,
                                                status_path="pages/status/index.html")) as connection:
                    routes = [mount + relative for relative in (
                        "", "index.html", "pages/overview", "pages/overview/", "pages/overview/index.html",
                    )]
                    if mount != "/":
                        routes.append(mount[:-1])
                    for route in routes:
                        code, headers, body = request(connection, "GET", route)
                        self.assertEqual(503, code)
                        self.assertIn("میزنو".encode(), body)
                        self.assertEqual(None if retry is None else str(retry), headers.get("Retry-After"))
                        head_code, head_headers, head_body = request(connection, "HEAD", route)
                        self.assertEqual((503, b""), (head_code, head_body))
                        self.assertEqual(headers.get("Content-Length"), head_headers.get("Content-Length"))
                        self.assertEqual(headers.get("Retry-After"), head_headers.get("Retry-After"))
                    for relative in ("assets/base.css", "assets/theme.css", "maintenance.css", "pages/status/index.html"):
                        self.assertEqual(200, request(connection, "GET", mount + relative)[0])
            with serving(maintenance_server(site, mount=mount)) as connection:
                self.assertEqual(200, request(connection, "GET", mount + "pages/overview/index.html")[0])
                self.assertEqual(404, request(connection, "GET", mount + "pages/missing/index.html")[0])

    def test_normal_preview_redirects_directory_routes_before_loading_relative_styles(self):
        query = "?mode=preview&return=%2Findex.html"
        for mount in ("/", "/manual/"):
            with self.subTest(mount=mount):
                case = self.root / ("root" if mount == "/" else "mounted")
                case.mkdir()
                source = case / "data"
                maintenance_bundle(source, mount=mount)
                site = export_site_data(source, case / "site").parent
                with serving(maintenance_server(site, mount=mount)) as connection:
                    overview = mount + "pages/overview"
                    for method in ("GET", "HEAD"):
                        code, headers, body = request(connection, method, overview + query)
                        self.assertEqual((301, b""), (code, body))
                        self.assertEqual(overview + "/" + query, headers["Location"])
                        self.assertEqual("no-store", headers["Cache-Control"])
                    canonical = headers["Location"]
                    code, _, body = request(connection, "GET", canonical)
                    self.assertEqual(200, code)
                    self.assertIn(b'href="../../assets/base.css"', body)
                    stylesheet = urljoin(canonical, "../../assets/base.css")
                    self.assertEqual(mount + "assets/base.css", stylesheet)
                    code, headers, _ = request(connection, "GET", stylesheet)
                    self.assertEqual(200, code)
                    self.assertEqual("text/css", headers["Content-Type"])
                    self.assertEqual(200, request(connection, "GET", overview + "/index.html")[0])
                    self.assertEqual(404, request(connection, "GET", mount + "pages")[0])
                    self.assertEqual(200, request(connection, "GET", mount)[0])
                    if mount != "/":
                        code, headers, body = request(connection, "GET", mount[:-1] + query)
                        self.assertEqual((301, b""), (code, body))
                        self.assertEqual(mount + query, headers["Location"])

    def test_dashboard_can_open_draft_with_relative_assets_before_activation(self):
        source = self.root / "data"
        config, content = maintenance_bundle(source)
        content["maintenance"]["message"] = "متن فعال"
        write_bundle(source, config, content)
        projects = DashboardProjects(self.root / "dashboard")
        active = projects.import_data(source)
        draft = projects.preview(active["id"], {"revision": active["revision"], "changes": [{
            "document": "content", "path": ["maintenance", "message"], "value": "متن پیش‌نویس",
        }]})
        self.assertEqual(active["revision"], projects.get(active["id"])["revision"])
        self.assertNotEqual(active["maintenance_preview_url"], draft["maintenance_preview_url"])
        with serving(dashboard_server(projects)) as connection:
            code, _, body = request(connection, "GET", draft["maintenance_preview_url"])
            self.assertEqual(200, code)
            self.assertIn("متن پیش‌نویس".encode(), body)
            self.assertIn(b'href="assets/base.css"', body)
            asset = draft["maintenance_preview_url"].rsplit("/", 1)[0] + "/assets/base.css"
            self.assertEqual(200, request(connection, "GET", asset)[0])


if __name__ == "__main__":
    unittest.main()
