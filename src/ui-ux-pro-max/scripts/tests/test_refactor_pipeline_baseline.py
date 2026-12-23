"""Frozen CLI contracts for the developer pipelines and bundled subskills."""

import base64
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = next((p for p in HERE.parents if (p / "scripts" / "validate-csv.py").is_file()), None)
FIXTURES = HERE / "fixtures"
CATALOGS = FIXTURES / "catalogs"
EXPECTED = FIXTURES / "refactor-pipeline-baseline.json"
SIBLINGS = ("banner-design", "brand", "design", "design-system", "slides", "ui-styling")


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")
    return path


def copy(source, target):
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)
    return target


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def fingerprint(text):
    encoded = text.encode("utf-8")
    return {"bytes": len(encoded), "sha256": hashlib.sha256(encoded).hexdigest()}


@unittest.skipIf(ROOT is None, "repository pipeline entry points require a source checkout")
class PipelineBaseline(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="pipeline-contract-")
        self.addCleanup(temp.cleanup)
        self.scratch = Path(temp.name).resolve()
        self.skills = ROOT / ".claude" / "skills"

    def expect(self, case, observation):
        with self.subTest(case=case):
            self.assertEqual(load(EXPECTED)["cases"][case], observation)

    def normalized(self, text):
        # The repository and per-case working directory differ by machine.
        for directory, name in ((self.scratch, "<scratch>"), (ROOT, "<repo>")):
            native = str(directory)
            for value in {native, directory.as_posix(), json.dumps(native, ensure_ascii=False)[1:-1]}:
                text = text.replace(value, name)
        text = re.sub(r"(<(?:repo|scratch)>)(?:\\\\|\\)", r"\1/", text)
        text = re.sub(
            r"<(?:repo|scratch)>/[^\s\"'\r\n]*",
            lambda match: match[0].replace("\\\\", "/").replace("\\", "/"),
            text,
        )
        return text.replace("src\\ui-ux-pro-max\\data\\", "src/ui-ux-pro-max/data/").replace("\r\n", "\n")

    def observe(self, case, argv, *, cwd=None, files=(), environment=None,
                stdout_filter=None, artifact_filter=None, argparse_error=False):
        env = {
            **os.environ, "PYTHONUTF8": "1", "PYTHONDONTWRITEBYTECODE": "1",
            "COLUMNS": "80", "NO_COLOR": "1",
            "PATH": os.pathsep.join((str(Path(sys.executable).parent), os.environ.get("PATH", ""))),
            **(environment or {}),
        }
        result = subprocess.run(
            list(map(str, argv)), cwd=cwd or self.scratch, env=env, text=True, encoding="utf-8",
            errors="strict", capture_output=True, timeout=60,
        )
        stdout, stderr = self.normalized(result.stdout), self.normalized(result.stderr)
        if stdout_filter:
            stdout = stdout_filter(stdout)
        if argparse_error:
            # Usage wrapping and command spelling differ by interpreter version.
            stderr = stderr.strip().splitlines()[-1].split(": error: ", 1)[-1]
        outputs = {}
        for file in files:
            key = file.relative_to(self.scratch).as_posix().replace("/.claude/skills/", "/<skills>/")
            if file.is_file():
                with file.open(encoding="utf-8") as stream:
                    content = self.normalized(stream.read())
                # Large deterministic artifacts keep a byte count and digest of
                # their normalized UTF-8 instead of duplicating rendered files.
                outputs[key] = fingerprint(artifact_filter(content) if artifact_filter else content)
            else:
                outputs[key] = None
        self.expect(case, {"exit": result.returncode, "stdout": stdout, "stderr": stderr, "outputs": outputs})

    def python(self, case, path, *args, **kwargs):
        self.observe(case, [sys.executable, "-B", path, *args], **kwargs)

    def node(self, case, path, *args, **kwargs):
        if not (node := shutil.which("node")):
            self.skipTest("Node is required for the shipped Node entry points")
        self.observe(case, [node, path, *args], **kwargs)

    def test_data_validation_and_summary(self):
        self.python("csv-current", ROOT / "scripts" / "validate-csv.py")
        self.python("semantic-current", ROOT / "src/ui-ux-pro-max/scripts/validate_data.py")
        self.python("agent-guide-current", ROOT / "scripts" / "validate-agent-guide.py")
        summary = ROOT / "scripts" / "generate-catalog-summary.py"
        self.python("summary-check", summary, "--check")
        self.python("summary-invalid-date", summary, "--verified-at", "2002-15-00")

        staged = self.scratch / "pipeline"
        validator = copy(ROOT / "scripts" / "validate-csv.py", staged / "scripts" / "validate-csv.py")
        data = staged / "src/ui-ux-pro-max/data"
        write(data / "shape.csv", "name,,name\nfirst,only\n\nlast,ok,last,extra\n")
        self.python("csv-invalid-shape", validator)
        # The writer's miniature catalog is independent of live catalog refreshes.
        write(data / "styles.csv", "Status\nactive\nsupplemental\ndeprecated\n")
        for name in ("products", "colors", "ui-reasoning", "typography", "google-fonts",
                     "icons", "ux-guidelines", "motion", "charts", "stacks/fixture"):
            write(data / f"{name}.csv", "Label\nFixture row\n")
        write(data / "google-font-licenses.json", '{"excludedFamilies":[{"name":"Fixture","reason":"review"}]}')
        write(data / "phosphor-icons-upstream.json", '{"iconCount": 2}')
        summary = copy(summary, staged / "scripts" / "generate-catalog-summary.py")
        output = data / "catalog-summary.json"
        self.python("summary-write", summary, "--verified-at", "2000-01-01", files=(output,))
        write(staged / "README.md", "**1 approved Google Fonts**\n**1 review exclusions**\n"
              "**1 curated rows**\n**2-icon upstream Phosphor manifest**\n")
        write(staged / "README.zh.md", "**1 个已批准的 Google Fonts**\n**1 个待审核的排除项**\n"
              "**1 条精选记录**\n**2-icon Phosphor upstream manifest**\n")
        self.python("summary-write-then-check", summary, "--check")

    def test_offline_catalog_writers(self):
        font_csv = self.scratch / "fonts.csv"
        licenses = self.scratch / "licenses.json"
        font_args = [
            "--metadata-input", CATALOGS / "google-metadata.json",
            "--existing-csv", CATALOGS / "google-existing.csv",
            "--overrides", CATALOGS / "google-overrides.json",
            "--output-csv", font_csv, "--license-output", licenses,
            "--verified-at", "2000-01-01", "--metadata-revision", "fixture-catalogs-v1",
            "--expected-count", "2",
        ]
        font = ROOT / "scripts" / "refresh-google-fonts.py"
        api = ["--api-input", CATALOGS / "google-api.json"]
        existing_rows = (CATALOGS / "google-existing.csv").read_text(encoding="utf-8").splitlines()
        existing = write(self.scratch / "fonts-before-review.csv", "\n".join(existing_rows[:2]) + "\n")
        needs_review = list(font_args)
        needs_review[needs_review.index("--existing-csv") + 1] = existing
        self.python("font-review-required", font, *api, *needs_review, files=(font_csv, licenses))
        self.python("font-api-write", font, *api, *font_args, "--approve-changes", files=(font_csv, licenses))
        self.python(
            "font-catalog-write", font, "--catalog-input", CATALOGS / "google-catalog.json",
            *font_args, "--approve-changes", files=(font_csv, licenses),
        )
        icon_output = self.scratch / "icons.json"
        icon = ROOT / "scripts" / "refresh-icon-catalog.py"
        icon_args = [
            "--input", CATALOGS / "phosphor-core.json",
            "--package-json", CATALOGS / "phosphor-package.json",
            "--react-package-json", CATALOGS / "phosphor-react-package.json",
            "--react-exports-input", CATALOGS / "phosphor-react-exports.json",
            "--curated-csv", CATALOGS / "icons-curated.csv",
            "--output", icon_output, "--verified-at", "2000-01-01",
        ]
        self.python("icon-count-mismatch", icon, *icon_args, "--expected-count", "3", files=(icon_output,))
        self.python("icon-write", icon, *icon_args, "--expected-count", "2", files=(icon_output,))

    def test_evaluator_json_and_fixture_validation(self):
        evaluator = ROOT / "scripts" / "evaluate-relevance.py"
        corpus = load(FIXTURES / "relevance-cases.json")
        case_id = "domain-style-glassmorphism"
        for case in corpus["cases"]:
            case["split"] = "held_out" if case["id"] == case_id else "calibration"
        source = write(self.scratch / "relevance-cases.json", json.dumps(corpus))
        self.python(
            "relevance-single-held-out", evaluator, "--cases", source,
            "--split", "held_out", "--no-thresholds",
        )
        invalid = write(self.scratch / "invalid-relevance.json", '{"schemaVersion": 0, "cases": []}')
        self.python("relevance-invalid-fixture", evaluator, "--cases", invalid)

    def test_release_and_asset_writers(self):
        version = ROOT / "scripts" / "sync-release-version.mjs"
        manifests = {
            "skill.json": {"name": "fixture", "version": "1.0.0"},
            ".claude-plugin/plugin.json": {"name": "fixture", "version": "1.0.0"},
            ".claude-plugin/marketplace.json": {
                "metadata": {"version": "1.0.0"},
                "plugins": [{"name": "fixture", "version": "1.0.0"}],
            },
            "cli/package.json": {"name": "fixture", "version": "1.0.0"},
            "cli/package-lock.json": {"version": "1.0.0", "packages": {"": {"version": "1.0.0"}}},
        }
        paths = tuple(
            write(self.scratch / filename, json.dumps(manifest, indent=2) + "\n")
            for filename, manifest in manifests.items()
        )
        self.node("release-usage", version)
        self.node("release-write", version, "2.5.317", files=paths)

        repo = self.scratch / "assets-fixture"
        sync = copy(ROOT / "cli/scripts/sync-assets.mjs", repo / "cli/scripts/sync-assets.mjs")
        src = repo / "src/ui-ux-pro-max"
        write(src / "data/styles.csv", "Style\nFixture\n")
        write(src / "scripts/search.py", 'print("baseline")\n')
        write(src / "templates/base.md", "# Fixture template\n")
        for skill in SIBLINGS:
            write(repo / ".claude" / "skills" / skill / "SKILL.md", f"# {skill}\n")
        mirrors = (
            repo / "cli/assets/data/styles.csv",
            repo / "cli/assets/scripts/search.py",
            repo / "cli/assets/templates/base.md",
            repo / "cli" / "assets" / "skills" / "design" / "SKILL.md",
            repo / ".claude" / "skills" / "ui-ux-pro-max" / "scripts" / "search.py",
            repo / "gallery/data/styles.csv",
        )
        # All directories the copied writer can replace are descendants of repo.
        self.assertTrue(repo.resolve().is_relative_to(self.scratch))
        self.node("assets-sync", sync, cwd=repo, files=mirrors, stdout_filter=fingerprint)
        self.node("assets-current", sync, "--check", cwd=repo, files=mirrors)
        write(repo / "gallery/data/styles.csv", "Style\nDrift\n")
        self.node("assets-stale", sync, "--check", cwd=repo, files=mirrors)
        runner = ROOT / "cli/scripts/run-python.mjs"
        self.node("python-launcher-encoding-and-exit", runner, "-B", "-c", "print('Baseline café'); raise SystemExit(7)")

    def test_smoke_registry_guards(self):
        bash = shutil.which("bash")
        if bash is None and os.name == "nt" and (git := shutil.which("git")):
            bundled = Path(git).parent.parent / "bin" / "bash.exe"
            if bundled.is_file():
                bash = str(bundled)
        if not bash:
            self.skipTest("Bash is required for the shipped smoke entry points")
        for name in ("domains", "stacks"):
            entry = ROOT / "scripts" / f"smoke-{name}.sh"
            environment = {
                f"EXPECTED_{'DOMAIN' if name == 'domains' else 'STACK'}_COUNT": "999",
                "UIPRO_PIPELINE_BASELINE_PYTHON": Path(sys.executable).as_posix(),
            }
            self.observe(
                f"smoke-{name}-registry-guard",
                [bash, "-c", 'python3() { "$UIPRO_PIPELINE_BASELINE_PYTHON" "$@"; }; '
                 'export -f python3; "$BASH" "$1"', "_", entry.as_posix()],
                environment=environment,
            )

    def test_brand_utilities(self):
        brand = self.skills / "brand"
        guidelines = copy(brand / "templates/brand-guidelines-starter.md",
                          self.scratch / "docs/brand-guidelines.md")
        source = copy(self.skills / "design-system/templates/design-tokens-starter.json",
                      self.scratch / "assets/design-tokens.json")
        target = self.scratch / "assets/design-tokens.css"

        def normalize_brand_json(stdout):
            data = json.loads(stdout)
            datetime.fromisoformat(data["extractedAt"])
            data["extractedAt"] = "<timestamp>"
            return data

        self.node(
            "brand-context-json", brand / "scripts/inject-brand-context.cjs", guidelines, "--json",
            stdout_filter=normalize_brand_json,
        )
        self.node("brand-context-missing", brand / "scripts/inject-brand-context.cjs", "missing.md", "--json")
        self.node("brand-palette-json", brand / "scripts/extract-colors.cjs", "--palette", "--json")
        missing = self.scratch / "missing.svg"
        self.node("brand-invalid-asset", brand / "scripts/validate-asset.cjs", missing, "--json")
        self.node("brand-sync-conflict", brand / "scripts/sync-brand-to-tokens.cjs", files=(source, target))
        self.node("brand-sync-forced", brand / "scripts/sync-brand-to-tokens.cjs", "--force", files=(source, target))

    def test_design_token_and_slide_utilities(self):
        tools = self.skills / "design-system"
        tokens = tools / "templates/design-tokens-starter.json"
        css = self.scratch / "assets/design-tokens.css"
        self.node("tokens-css-write", tools / "scripts/generate-tokens.cjs", "--config", tokens, "-o", css, files=(css,))
        self.node("tokens-embed-minimal", tools / "scripts/embed-tokens.cjs", "--minimal", "--style",
                  stdout_filter=fingerprint)
        component = write(self.scratch / "component/style.css", ".card { color: #1a2b3c; padding: 16px; }\n")
        self.node("tokens-validation-violations", tools / "scripts/validate-tokens.cjs", "--dir", component.parent)
        self.python("slide-search-json", tools / "scripts/search-slides.py", "investor pitch", "--domain", "strategy",
                    "--max-results", "1", "--json")
        self.python("slide-background-types", tools / "scripts/fetch-background.py", "--list")
        slides = write(self.scratch / "slides.json", json.dumps({
            "title": "Baseline deck", "slides": [{"type": "title", "title": "Pipeline", "date": "January 2000"}],
        }))
        html = self.scratch / "deck.html"

        def portable_tokens_link(content):
            # The deck links design-tokens.css relative to the folder it is saved in. The route from
            # the scratch folder differs by machine: a relative path on one volume, a file URI
            # across Windows drives. Freeze the link target, not the route to it.
            return re.sub(r'(<link rel="stylesheet" href=")[^"]*(assets/design-tokens\.css">)',
                          r"\1<deck-to-repo>/\2", content)

        self.python("slide-render-html", tools / "scripts/generate-slide.py", "--json", slides, "--output", html,
                    files=(html,), artifact_filter=portable_tokens_link)
        self.python("html-token-file-missing", tools / "scripts/html-token-validator.py", "missing.html")
        self.python("slide-token-wrapper-missing", tools / "scripts/slide-token-validator.py", "missing.html")

    def test_design_and_ui_styling_utilities(self):
        design = self.skills / "design" / "scripts"
        styling = self.skills / "ui-styling" / "scripts"
        self.python("logo-style-search", design / "logo/search.py", "minimal geometric", "--domain", "style", "-n", "1", "--json")
        self.python("logo-style-inventory", design / "logo/generate.py", "--list-styles")
        self.python("logo-generator-invalid-flags", design / "logo/generate.py", "--provider", "atlas", "--pro",
                    argparse_error=True)
        icon = design / "icon/generate.py"
        isolated = [sys.executable, "-I", "-S", "-B", "-X", "utf8"]
        icon_output = self.scratch / "icon.svg"
        self.observe("icon-generation-provider-missing",
                     [*isolated, icon, "--prompt", "crane", "--output", icon_output], files=(icon_output,))
        self.observe("icon-style-inventory", [*isolated, icon, "--list-styles"])
        self.python("cip-deliverable-search", design / "cip/search.py", "business card", "--domain", "deliverable", "--max", "1", "--json")
        self.python("cip-prompt-only", design / "cip/generate.py", "--brand", "Baseline", "--deliverable",
                    "business card", "--prompt-only", "--json")
        render_cip = (design / "cip/render-html.py", "--brand", "Baseline", "--images")
        images = self.scratch / "images"
        images.mkdir()
        cip = self.scratch / "cip.html"
        self.python("cip-missing-images", *render_cip, self.scratch / "missing-images", "--output", cip, files=(cip,))
        self.python("cip-no-images", *render_cip, images, "--output", cip, files=(cip,))
        empty_png = images / "empty.png"
        empty_png.touch()
        self.python("cip-empty-image", *render_cip, images, "--output", cip, files=(cip,))
        (images / "business-card.png").write_bytes(base64.b64decode(
            "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII="
        ))
        mixed = self.scratch / "cip-mixed.html"
        self.python("cip-mixed-images", *render_cip, images, "--output", mixed, files=(mixed,))
        empty_png.unlink()
        self.python(
            "cip-render-html", *render_cip, images, "--output", cip, files=(cip,),
            artifact_filter=lambda html: re.sub(r"(<p>Generated on )[^<]+(</p>)", r"\1<date>\2", html),
        )
        config = self.scratch / "tailwind.config.ts"
        tailwind = styling / "tailwind_config_gen.py"
        options = ["--framework", "svelte", "--output", config, "--colors", "brand:#243b53", "--spacing", "drawer:4rem"]
        self.python("tailwind-create", tailwind, *options, files=(config,))
        self.python("tailwind-existing-protected", tailwind, *options, files=(config,))

        shadcn = styling / "shadcn_add.py"
        self.python("shadcn-uninitialized", shadcn, "button", "--dry-run", "--project-root", self.scratch)
        write(self.scratch / "components.json", "{}\n")
        write(self.scratch / "package.json", '{"devDependencies": {"shadcn": "^2.3.0"}}\n')
        self.python("shadcn-pinned-command", shadcn, "button", "card", "--dry-run", "--project-root", self.scratch)


if __name__ == "__main__":
    unittest.main()
