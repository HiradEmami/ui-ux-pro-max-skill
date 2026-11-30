"""Golden baselines for the public Python local-site product entry points."""

from contextlib import closing, contextmanager
from hashlib import sha256
from http.client import HTTPConnection
import json
import os
from pathlib import Path
from queue import Empty, Queue
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import Thread
import unittest
from urllib.parse import urlencode, urlsplit


SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))

from design_system import _contrast_ratio
from palette import analyze_palettes, parse_locks, parse_seeds


EXPECTED = Path(__file__).with_name("fixtures") / "refactor-m943717d3-site.json"
REPO = next(parent for parent in SCRIPTS.parents if (parent / "CLAUDE.md").is_file())
SCRATCH = REPO / ".temp" / "test-scratch" / "site-baseline"
SCRATCH.mkdir(parents=True, exist_ok=True)
BRIEF = "Local stationery delivery and operations"
TITLE = "دفتر تحویل & evidence"


def digest(text):
    return sha256(text.replace("\r\n", "\n").encode("utf-8")).hexdigest()


class Probe:
    def __init__(self, root):
        self.root = root
        self.bindings = {
            str(root): "<workspace>",
            root.as_posix(): "<workspace>",
            root.as_uri(): "<workspace-uri>",
        }
        self.environment = {
            **os.environ, "TEMP": str(root), "TMP": str(root), "TMPDIR": str(root),
            "PYTHONDONTWRITEBYTECODE": "1", "PYTHONUTF8": "1",
        }

    def bind(self, value, label, pattern="[a-f0-9]{32}"):
        if not re.fullmatch(pattern, value):
            raise AssertionError(f"Unexpected {label} shape")
        existing = self.bindings.setdefault(value, f"<{label}>")
        if existing != f"<{label}>":
            raise AssertionError(f"{label} reused {existing}")
        return value

    def normalize(self, value):
        if isinstance(value, dict):
            return {key: self.normalize(item) for key, item in value.items()}
        if isinstance(value, list):
            return [self.normalize(item) for item in value]
        if isinstance(value, str):
            if value.startswith("{") and value.endswith("}"):
                try:
                    parsed = json.loads(value)
                except ValueError:
                    pass
                else:
                    return json.dumps(self.normalize(parsed), ensure_ascii=False, separators=(",", ":"))
            for actual, label in self.bindings.items():
                value = value.replace(actual, label)
            if value.startswith("<workspace>"):
                value = value.replace("\\", "/")
            # A path inside a message (for example an error) is written with forward slashes too,
            # so a Windows run records what a Linux run records.
            value = re.sub(r"<workspace>[^\s'\"]*", lambda match: match.group(0).replace("\\", "/"), value)
        return value

    def command(self, name, *args):
        return [sys.executable, "-B", str(SCRIPTS / (name + ".py")), *map(str, args)]

    def run(self, name, *args, stdin=None, status=0):
        result = subprocess.run(
            self.command(name, *args), input=stdin, capture_output=True, encoding="utf-8",
            env=self.environment, cwd=self.root, timeout=30,
        )
        if result.returncode != status or (status and result.stdout) or (not status and result.stderr):
            raise AssertionError(f"{name} exited {result.returncode}: {self.normalize(result.stderr)}")
        return (result.returncode, self.normalize(result.stderr.splitlines()[-1])) if status else result.stdout

    @contextmanager
    def server(self, name, *args):
        with subprocess.Popen(
            self.command(name, *args, "--port", "0"), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=True, encoding="utf-8", env=self.environment, cwd=self.root,
        ) as process:
            ready = Queue()
            reader = Thread(target=lambda: ready.put(process.stdout.readline()), daemon=True)
            reader.start()
            try:
                try:
                    line = ready.get(timeout=20)
                except Empty as error:
                    raise AssertionError(f"{name} did not report a loopback origin") from error
                match = re.fullmatch(r"(?:Preview at )?(http://127\.0\.0\.1:\d+)/.*\n", line)
                if match is None:
                    raise AssertionError(f"Unexpected {name} startup message: {line!r}")
                yield match[1], line.replace(match[1], "<origin>").strip()
            finally:
                if process.poll() is None:
                    process.terminate()
                try:
                    process.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait(timeout=10)
                reader.join(timeout=2)

    def bundle(self, name, config, content):
        source = self.root / name
        source.mkdir()
        for file, payload in (("config.json", config), ("content.json", content)):
            (source / file).write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
        return source

    def file_set(self, directory):
        return {p.relative_to(directory).as_posix(): digest(p.read_text(encoding="utf-8"))
                for p in sorted(directory.rglob("*")) if p.is_file()}


def landing(title=TITLE):
    return {
        "title": title, "description": "A local delivery ledger.", "action": "Read more",
        "features": [{"title": "Published", "description": "A reviewed item."}],
    }


def render_outputs(probe):
    page_output = probe.root / "standalone.html"
    page_data = probe.bundle("standalone", {"brief": BRIEF, "template": "landing", "language": "fa"},
                             {"content": landing()})
    listing = probe.run("render_page", "--list", "--json")
    example = probe.run("render_page", "--example", "product-delivery-catalog")
    render = probe.run("render_page", "--data-dir", page_data, "--output", page_output)
    page = page_output.read_text(encoding="utf-8")
    errors = [
        probe.run("render_page", "--example", "landing", "--json", status=2),
        probe.run("render_page", "--data-dir", page_data, "--output", page_output, status=2),
    ]

    site = probe.root / "site"
    site_data = probe.bundle("bundle", {
        "brief": BRIEF, "language": "fa", "brand": {"name": "Delivery & evidence"},
        "themes": {"default": "dark"},
        "pages": [{"template": "landing", "slug": "overview"}, {"template": "content", "slug": "status"}],
        "not_found": {"base_path": "/manual/"}, "maintenance": {"base_path": "/manual/"},
    }, {
        "pages": {"overview": landing()},
        "maintenance": {"message": "به‌روزرسانی سامانه", "status_url": "pages/status/index.html"},
    })
    before = probe.file_set(site_data)
    index = probe.run("render_site", "--data-dir", site_data, "--output-dir", site)
    initial = probe.file_set(site)
    theme = probe.run("render_site", "--apply-theme", "--output-dir", site,
                      "--palette-mode", "light", "--brand-color", "#0F6B56")
    after_theme = probe.file_set(site)
    duplicate = probe.run("render_site", BRIEF, "--layout", "landing", "--layout", "landing",
                          "--output-dir", probe.root / "duplicate", status=2)
    return {
        "page_cli": {
            "template_list": {"count": len(json.loads(listing)["templates"]), "sha256": digest(listing)},
            "example": digest(example),
            "path": probe.normalize(render.strip()),
            "html": digest(page),
            "locale_and_escaping": [fragment in page for fragment in (
                '<html lang="fa" dir="rtl">', "دفتر تحویل &amp; evidence",
            )],
            "errors": errors,
        },
        "site_cli": {
            "index": probe.normalize(index.strip()),
            "artifacts": initial,
            "theme_path": probe.normalize(theme.strip()),
            "changes_after_theme": {name: checksum for name, checksum in after_theme.items()
                                    if initial.get(name) != checksum},
            "removed_after_theme": sorted(initial.keys() - after_theme.keys()),
            "input_untouched": before == probe.file_set(site_data),
            "duplicate": duplicate,
            "duplicate_created_output": (probe.root / "duplicate").exists(),
        },
    }


def workflow_outputs(probe):
    workspace = probe.root / "render-workflow"

    def call(action, *args, status=0):
        return probe.run("site_workflow", action, "--workspace", workspace, *args, status=status)

    first = Path(call("build", BRIEF, "--layout", "landing").strip())
    probe.bind(first.parent.name, "render-original")
    review = Path(call("preview", BRIEF, "--layout", "content").strip())
    probe.bind(review.parent.name, "render-review")
    review_digest = digest(probe.normalize(review.read_text(encoding="utf-8")))
    before = call("active").strip()
    published = call("publish", "--review", review).strip()
    repeated = call("publish", "--review", review, status=2)
    restored = call("rollback").strip()
    exhausted = call("rollback", status=2)
    return probe.normalize({
        "initial": str(first), "review": str(review), "review_html": review_digest,
        "still_active": before, "published": published, "stale_review": repeated,
        "restored": restored, "no_history": exhausted,
        "current": call("active").strip(),
    })


def rpc(identifier, method, params=None):
    return {**({"id": identifier} if identifier is not None else {}), "jsonrpc": "2.0", "method": method,
            **({"params": params} if params is not None else {})}


def tool(identifier, name, arguments=None):
    return rpc(identifier, "tools/call", {"name": name, "arguments": arguments or {}})


def mcp_outputs(probe):
    data = probe.bundle("mcp-seed", {"brief": BRIEF, "pages": [{"template": "landing", "slug": "home"}]},
                        {"pages": {"home": landing()}})
    workspace = probe.root / "mcp-workflow"
    initial = json.loads(probe.run("site_mcp", "init", "--workspace", workspace, "--data-dir", data))
    probe.bind(initial["version"], "mcp-original")
    probe.bind(initial["revision"], "mcp-revision")
    first = rpc(1, "initialize", {
        "protocolVersion": "2099-01-01", "capabilities": {}, "clientInfo": {"name": "baseline", "version": "1"},
    })

    def call(*messages):
        body = "\n".join([json.dumps(first), json.dumps(rpc(None, "notifications/initialized")),
                           *(msg if isinstance(msg, str) else json.dumps(msg, ensure_ascii=False) for msg in messages), ""])
        return [json.loads(line) for line in probe.run("site_mcp", "serve", "--workspace", workspace, stdin=body).splitlines()]

    change = {"document": "content", "path": ["pages", "home", "title"], "value": "نسخهٔ دوم"}
    sequence = call(
        "{malformed", rpc(2, "tools/list"),
        tool(3, "site_status"), tool(4, "site_fields", {"document": "content", "path": ["pages", "home"], "limit": 2}),
        tool(5, "site_preview", {"revision": initial["revision"], "changes": [change]}),
        tool(6, "site_status"), tool(7, "site_fields", {"document": "content", "limit": 0}),
    )
    candidate = sequence[5]["result"]["structuredContent"]
    probe.bind(candidate["review_id"], "mcp-review")
    activated = call(tool(8, "site_activate", {"review_id": candidate["review_id"]}),
                     tool(9, "site_activate", {"review_id": candidate["review_id"]}))
    version = activated[1]["result"]["structuredContent"]
    probe.bind(version["revision"], "mcp-active-revision")
    restored = call(tool(10, "site_rollback", {"revision": version["revision"]}), tool(11, "site_status"))
    probe.bind(restored[1]["result"]["structuredContent"]["revision"], "mcp-restored-revision")
    return probe.normalize({"init": initial, "preview_session": sequence, "activate_session": activated,
                            "rollback_session": restored})


def request(origin, method, path, *, payload=None, headers=None):
    address = urlsplit(origin)
    with closing(HTTPConnection(address.hostname, address.port, timeout=10)) as connection:
        body = None if payload is None else json.dumps(payload, ensure_ascii=False).encode("utf-8")
        connection.request(method, path, body=body, headers=headers or {})
        response = connection.getresponse()
        return response.status, response.headers, response.read()


def http_artifact(response):
    status, headers, body = response
    return {
        "status": status,
        "headers": {name: headers.get(name) for name in (
            "Content-Type", "Content-Security-Policy", "Cache-Control", "Retry-After", "Location",
        ) if name in headers},
        "body": digest(body.decode("utf-8")) if body else "",
    }


def dashboard_outputs(probe):
    with probe.server("site_dashboard", "--workspace", probe.root / "dashboard") as (origin, startup):
        status, _, body = request(origin, "GET", "/api/session")
        if status != 200:
            raise AssertionError(f"Session returned {status}")
        token = json.loads(body)["token"]
        probe.bind(token, "dashboard-token", "[a-zA-Z0-9_-]{43}")

        def get(path):
            code, _, data = request(origin, "GET", path)
            return {"status": code, "json": json.loads(data)}

        def post(path, payload, *, authorize=True):
            headers = {"Origin": origin, "X-Uipro-Token": token, "Content-Type": "application/json"} if authorize else {}
            code, _, data = request(origin, "POST", path, payload=payload, headers=headers)
            return {"status": code, "json": json.loads(data)}

        listing = get("/api/projects")
        entry = post("/api/projects", {"name": "Delivery ledger", "language": "fa", "templates": ["landing"]})
        project = entry["json"]
        project_id = probe.bind(project["id"], "dashboard-project", "delivery-ledger-[a-f0-9]{12}")
        probe.bind(project["version"], "dashboard-original")
        probe.bind(project["revision"], "dashboard-revision")
        base = "/api/projects/" + project_id
        preview = project["pages"][0]["preview_url"]
        visual = base + "/visual?" + urlencode({"version": project["version"], "page": "landing"})
        fields = base + "/fields?document=content&offset=0&limit=2"
        change = {"document": "content", "path": ["pages", "landing", "title"], "value": "بازبینی تحویل"}
        candidate = post(base + "/visual-preview", {"revision": project["revision"], "changes": [change], "elements": []})
        review_id = probe.bind(candidate["json"]["review_id"], "dashboard-review")
        unchanged = get(base)
        active = post(base + "/activate", {"review_id": review_id})
        probe.bind(active["json"]["revision"], "dashboard-active-revision")
        stale = post(base + "/preview", {"revision": project["revision"], "changes": [change]})
        restored = post(base + "/rollback", {"revision": active["json"]["revision"]})
        probe.bind(restored["json"]["revision"], "dashboard-restored-revision")
        return probe.normalize({
            "startup": startup, "session": {"status": status, "token": token},
            "shell": http_artifact(request(origin, "GET", "/")),
            "editor": http_artifact(request(origin, "GET", "/editor")),
            "catalog": http_artifact(request(origin, "GET", "/api/catalog")),
            "empty_projects": listing, "create": entry,
            "fields": get(fields), "visual": http_artifact(request(origin, "GET", visual)),
            "preview": http_artifact(request(origin, "GET", preview)),
            "inspection": http_artifact(request(origin, "GET", preview.replace("/preview/", "/inspect/", 1))),
            "candidate": candidate, "unchanged": unchanged, "active": active, "rollback": restored,
            "stale": stale, "missing": get("/api/projects/missing"),
            "missing_auth": post("/api/projects", {"name": "Rejected"}, authorize=False),
        })


def maintenance_outputs(probe):
    # The maintenance host consumes the real site build in render_outputs.
    site = probe.root / "site"

    def collect(*options, requests):
        with probe.server("site_maintenance_preview", site, "--mount", "/manual/", *options) as (origin, startup):
            return {"startup": startup, "requests": {
                f"{method} {route}": http_artifact(request(origin, method, "/manual/" + route))
                for method, route in requests
            }}

    return {
        "maintenance": collect("--maintenance", "--retry-after", "120", "--status-path", "pages/status/index.html",
                               requests=(("GET", "pages/overview"), ("HEAD", "pages/overview"),
                                         ("GET", "pages/status/index.html"), ("GET", "assets/base.css"))),
        "healthy": collect(requests=(("GET", "pages/overview?mode=preview&return=%2Findex.html"),
                                     ("GET", "pages/overview/"), ("GET", "pages/missing/index.html"))),
        "invalid_interval": probe.run("site_maintenance_preview", site, "--retry-after", "-1", status=2),
    }


def palette_outputs(_probe):
    columns = {
        "background": "#F8FAFC", "foreground": "#14161D", "card": "#FFFFFF", "card_foreground": "#14161D",
        "muted": "#E9EFF8", "muted_foreground": "#475569", "primary": "#2563EB", "on_primary": "#FFFFFF",
        "secondary": "#1D4ED8", "on_secondary": "#FFFFFF", "accent": "#0F766E", "on_accent": "#FFFFFF",
        "destructive": "#B91C1C", "on_destructive": "#FFFFFF", "border": "#E2E8F0", "ring": "#2563EB",
    }
    rows = [{"id": identity, "category": "Operations Dashboard", "source": {"number": identity},
             "colors": {**columns, "primary": primary}} for identity, primary in (
        ("readable", "#2563EB"), ("below-contrast-gate", "#006FFB"),
    )]

    def rounded(value):
        # Contrast and distance are binary floats. Keep ten decimal places so libm
        # rounding cannot hide the observable difference at the 4.5 gate.
        if isinstance(value, float):
            return round(value, 10)
        if isinstance(value, list):
            return [rounded(item) for item in value]
        if isinstance(value, dict):
            return {key: rounded(item) for key, item in value.items()}
        return value

    seeds = parse_seeds(["primary=#006ffb", "image:accent=#0f766e"])
    analysis = analyze_palettes(rows, seeds, category="Operations Dashboard", mode="light", contrast_ratio=_contrast_ratio)
    impossible = analyze_palettes([], seeds, category="Operations Dashboard", mode="dark", contrast_ratio=_contrast_ratio,
                                  generate=True, locked=parse_locks(["background=#000000", "foreground=#000000"]))
    try:
        parse_seeds(["#GG63EB"])
    except ValueError as error:
        rejected = str(error)
    else:
        raise AssertionError("The invalid palette seed was accepted")
    return rounded({"analysis": analysis, "incompatible_locks": impossible, "invalid_seed": rejected})


CASES = {
    "rendering": render_outputs, "workflow": workflow_outputs, "mcp": mcp_outputs,
    "dashboard": dashboard_outputs, "maintenance": maintenance_outputs, "palette": palette_outputs,
}


def observe(case):
    with TemporaryDirectory(dir=SCRATCH, prefix="site-case-") as directory:
        probe = Probe(Path(directory).resolve())
        if case == "maintenance":
            render_outputs(probe)
        return CASES[case](probe)


class RefactorSiteBaselineTests(unittest.TestCase):
    maxDiff = 2400

    def test_python_site_entry_points(self):
        expected = json.loads(EXPECTED.read_text(encoding="utf-8"))
        self.assertEqual(expected.keys(), CASES.keys())
        for case in CASES:
            with self.subTest(case=case):
                # A round trip mirrors the fixture form where tuple case results
                # are arrays and all the visible JSON object keys retain their names.
                actual = json.loads(json.dumps(observe(case), ensure_ascii=False))
                self.assertEqual(actual, expected[case])


if __name__ == "__main__":
    if sys.argv[1:2] == ["--capture"] and len(sys.argv) == 3:
        # Explicit observation mode is intended for the untouched baseline only.
        # It cannot overwrite the expected fixture.
        output = Path(sys.argv[2]).resolve()
        if not output.is_relative_to(SCRATCH.parent.resolve()):
            sys.exit("Capture destination must be in the test scratch workspace (.temp/test-scratch).")
        observations = {case: observe(case) for case in CASES}
        with output.open("x", encoding="utf-8", newline="\n") as stream:
            json.dump(observations, stream, ensure_ascii=False, indent=2, sort_keys=True)
            stream.write("\n")
    else:
        unittest.main()
