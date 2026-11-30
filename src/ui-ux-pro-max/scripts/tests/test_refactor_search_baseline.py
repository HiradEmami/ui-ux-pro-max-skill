"""Characterize public search and design outputs before milestone m943717d3."""

from hashlib import sha256
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


SCRIPTS = Path(__file__).resolve().parents[1]
EXPECTED = Path(__file__).with_name("fixtures") / "refactor-search-baseline.json"
sys.path.insert(0, str(SCRIPTS))

from core import AVAILABLE_STACKS, CSV_CONFIG, search, search_stack
from design_system import generate_design_system


DOMAIN_QUERIES = {
    "style": "Glassmorphism",
    "color": "healthcare app calming trustworthy",
    "chart": "time series chart trend dashboard",
    "landing": "hero testimonials cta conversion landing page",
    "product": "saas dashboard product",
    "ux": "accessibility keyboard navigation focus",
    "typography": "font pairing heading body typography",
    "icons": "warning icon glyph symbol",
    "gsap": "gsap scroll reveal stagger",
    "react": "React reduce rendering useEffect",
    "web": "aria form accessibility input outline",
    "google-fonts": "google font family sans serif variable",
}
STACK_QUERIES = {
    "react": "React useState for component local state",
    "nextjs": "Next.js App Router for a new project",
    "vue": "Vue Composition API for a new project",
    "svelte": "Svelte 5 $state rune for reactive state",
    "astro": "Astro islands architecture interactive components",
    "swiftui": "SwiftUI @State for view-local value state",
    "react-native": "React Native functional components",
    "flutter": "Flutter rebuild performance const widget",
    "nuxtjs": "Nuxt file-based page routing",
    "nuxt-ui": "Nuxt UI module install",
    "html-tailwind": "Tailwind keyboard focus",
    "shadcn": "install shadcn components with the CLI",
    "jetpack-compose": "Compose remember state",
    "threejs": "Three.js OrbitControls import",
    "angular": "standalone Angular components",
    "laravel": "Laravel Blade components",
    "javafx": "JavaFX scene graph layout",
    "avalonia": "Avalonia MVVM binding",
    "wpf": "WPF binding",
    "winui": "Windows App SDK WinUI styling Mica",
    "uno": "Uno Platform responsive layout",
    "uwp": "UWP adaptive layout",
    "pyside6-qss": "PySide6 qfluentwidgets QSS theme",
}


def fingerprint(text):
    """Normalize transport line endings and the two explicit Generated stamp formats."""
    text = text.replace("\r\n", "\n")
    text = re.sub(
        r"(?m)^((?:> )?\*\*Generated:\*\* )\d{4}-\d\d-\d\d \d\d:\d\d:\d\d$",
        r"\g<1><generated-at>", text,
    )
    return {"sha256": sha256(text.encode("utf-8")).hexdigest(), "characters": len(text)}


def ranked(value):
    """Keep order and round floats to 12 decimal places for math-library portability."""
    if isinstance(value, float):
        return round(value, 12)
    if isinstance(value, list):
        return [ranked(item) for item in value]
    if isinstance(value, dict):
        return {key: ranked(item) for key, item in value.items()}
    return value


def object_fingerprint(value):
    return fingerprint(json.dumps(ranked(value), ensure_ascii=False, sort_keys=True))


_WORKDIR_PATH = re.compile(r"<workdir>[^\s'\"]*")


def portable(text):
    """Write paths under <workdir> with forward slashes, so Windows and Linux record the same text."""
    return _WORKDIR_PATH.sub(lambda match: match.group(0).replace("\\", "/"), text)


def invoke(script, *args, cwd, json_output=False):
    completed = subprocess.run(
        [sys.executable, "-B", str(SCRIPTS / script), *args], cwd=cwd, capture_output=True,
        encoding="utf-8", errors="strict", timeout=20, check=False,
        env={**os.environ, "PYTHONUTF8": "1", "PYTHONDONTWRITEBYTECODE": "1", "COLUMNS": "80",
             "NO_COLOR": "1", "PYTHON_COLORS": "0"},
    )
    stderr = portable(completed.stderr.replace(str(cwd), "<workdir>"))
    if stderr.startswith("usage:") and completed.returncode != 0:
        # Python versions can reflow usage. The explicit diagnostic is the error contract.
        stderr = {"usage": True, "diagnostic": stderr.strip().splitlines()[-1]}
    return {
        "exit": completed.returncode,
        "stdout": (ranked(json.loads(completed.stdout)) if json_output and completed.stdout else
                   fingerprint(portable(completed.stdout.replace(str(cwd), "<workdir>")))),
        "stderr": stderr,
    }


def search_outputs():
    return {
        "domains": {domain: object_fingerprint(search(query, domain, max_results=2, diagnostics=True))
                    for domain, query in DOMAIN_QUERIES.items()},
        "stacks": {stack: object_fingerprint(search_stack(query, stack, max_results=2, diagnostics=True))
                   for stack, query in STACK_QUERIES.items()},
        "edge": {
            "arabic-auto": ranked(search("لوحة تحكم", max_results=2, diagnostics=True)),
            "rtl-full": ranked(search("minimal dashboard", "style", max_results=2, diagnostics=True, rtl="full")),
            "query-abstention": ranked(search("zzqvv-nine-nonesuch", "ux", diagnostics=True)),
            "unsupported-library": ranked(search("lucide bell", "icons", diagnostics=True)),
            "unknown-stack": search_stack("buttons", "not-a-stack"),
            "invalid-limit": search("contact", "ux", 0),
            "legacy-svelte": object_fingerprint(search_stack("Svelte 4 legacy reactive statement", "svelte", diagnostics=True)),
        },
    }


def design_outputs():
    default = generate_design_system("SaaS operations dashboard", "Baseline design", "markdown")
    tokenized = generate_design_system(
        "stationery retail product", "Baseline store", token_format="dtcg",
        variance=2, motion=8, density=5,
    )
    try:
        generate_design_system("SaaS dashboard", locked_colors=["primary=#123456"])
    except ValueError as error:
        invalid = {"type": type(error).__name__, "message": str(error)}
    else:
        invalid = {"type": None}
    return {
        "default": object_fingerprint(default),
        "tokenized": object_fingerprint(tokenized),
        "invalid-options": invalid,
    }


def cli_outputs():
    with TemporaryDirectory(prefix="refactor-search-") as directory:
        workdir = Path(directory)
        outputs = {
            "search-text": invoke("search.py", "keyboard accessibility", "-d", "ux", "-n", "1", cwd=workdir),
            "search-stack-json": invoke(
                "search.py", "Angular standalone Angular components", "-s", "angular", "-n", "1", "--json",
                cwd=workdir, json_output=True,
            ),
            "search-cli-error": invoke("search.py", "layouts", "--preview", cwd=workdir),
            "design-cli": invoke("design_system.py", "operations dashboard", "-p", "Baseline dashboard",
                                 "--format", "markdown", cwd=workdir),
            "design-cli-error": invoke("design_system.py", "operations dashboard", "--format", "json", cwd=workdir),
            "persist": invoke(
                "search.py", "reporting dashboard", "--design-system", "--project-name", "Phase One",
                "--persist", "--preview", "--tokens", "css", "--output-dir", str(workdir), cwd=workdir,
            ),
            "persisted-outputs": {
                file.relative_to(workdir).as_posix(): fingerprint(file.read_text(encoding="utf-8"))
                for file in sorted(workdir.rglob("*")) if file.is_file()
            },
        }
    return outputs


class SearchBehaviorBaselineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.expected = json.loads(EXPECTED.read_text(encoding="utf-8"))

    def test_ranked_search_and_stack_results(self):
        self.assertEqual(set(DOMAIN_QUERIES), set(CSV_CONFIG))
        self.assertEqual(set(STACK_QUERIES), set(AVAILABLE_STACKS))
        self.assertEqual(search_outputs(), self.expected["search"])

    def test_design_api(self):
        self.assertEqual(design_outputs(), self.expected["design"])

    def test_command_line_and_persistence(self):
        self.assertEqual(cli_outputs(), self.expected["cli"])


if __name__ == "__main__":
    if sys.argv[1:] == ["--capture"]:
        outputs = {"search": search_outputs(), "design": design_outputs(), "cli": cli_outputs()}
        print(json.dumps(outputs, indent=2, ensure_ascii=False, sort_keys=True))
    else:
        unittest.main()
