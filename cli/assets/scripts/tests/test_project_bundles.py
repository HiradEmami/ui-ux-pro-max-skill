"""Smoke test: the checked-in Fieldwork project bundles still render a site."""

import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent
ROOT = next((p for p in HERE.parents if (p / "scripts" / "validate-csv.py").is_file()), None)


@unittest.skipIf(ROOT is None, "project bundles require a source checkout")
class ProjectBundleTests(unittest.TestCase):
    def render(self, bundle):
        source = ROOT / "projects" / bundle / "data"
        if not source.is_dir():
            self.skipTest(f"{source} is not part of this checkout")
        with TemporaryDirectory(prefix="project-bundle-") as directory:
            work = Path(directory)
            data = work / "data"
            shutil.copytree(source, data)
            output = work / "site"
            result = subprocess.run(
                [
                    sys.executable, "-B", str(SCRIPTS / "render_site.py"),
                    "--data-dir", str(data), "--output-dir", str(output),
                ],
                cwd=work, capture_output=True, text=True, encoding="utf-8",
                env={**os.environ, "PYTHONUTF8": "1", "PYTHONDONTWRITEBYTECODE": "1"},
                timeout=180,
            )
            self.assertEqual(
                result.returncode, 0,
                f"render_site.py failed for {bundle}:\n{result.stdout}\n{result.stderr}",
            )
            pages = sorted(output.rglob("*.html"))
            self.assertTrue(pages, f"render_site.py wrote no HTML for {bundle}")

    def test_fieldwork_supply_renders(self):
        self.render("fieldwork-supply")

    def test_fieldwork_operations_renders(self):
        self.render("fieldwork-operations")


if __name__ == "__main__":
    unittest.main()
