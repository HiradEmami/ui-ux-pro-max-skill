"""Repeatable performance and quality probe for milestone m943717d3."""

import argparse
from contextlib import contextmanager
import gc
import json
import os
from pathlib import Path
import platform
from statistics import median
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter_ns
import tracemalloc


ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / "src/ui-ux-pro-max/scripts"
SCRATCH = ROOT / ".temp/m943717d3"
sys.path.insert(0, str(SOURCE))

from core import search, search_stack
from design_system import generate_design_system
from render_site import export_site_data


def summarize(values):
    return {"median": median(values), "minimum": min(values), "maximum": max(values), "samples": values}


@contextmanager
def trial_dir():
    with TemporaryDirectory(prefix="benchmark-", dir=SCRATCH / "tmp") as directory:
        yield Path(directory)


def timed(operation, count):
    with trial_dir() as workspace:
        operation(workspace)
    samples = []
    for _ in range(count):
        gc.collect()
        with trial_dir() as workspace:
            started = perf_counter_ns()
            operation(workspace)
            samples.append(round((perf_counter_ns() - started) / 1_000_000, 3))
    return summarize(samples)


def allocation_peak(operation):
    samples = []
    for _ in range(3):
        gc.collect()
        with trial_dir() as workspace:
            tracemalloc.start()
            try:
                operation(workspace)
                samples.append(tracemalloc.get_traced_memory()[1])
            finally:
                tracemalloc.stop()
    return summarize(samples)


def python_script(*args, stdin=None, check=True, cwd=ROOT):
    return subprocess.run(
        [sys.executable, "-B", *args], cwd=cwd, input=stdin, encoding="utf-8",
        capture_output=True, check=check,
    )


def warm_ranking(_workspace):
    search("accessibility keyboard navigation focus", "ux", max_results=3, diagnostics=True)
    search("لوحة تحكم", max_results=3, diagnostics=True)
    search_stack("Svelte 5 $state rune for reactive state", "svelte", max_results=3, diagnostics=True)


def design_tokens(_workspace):
    return generate_design_system("SaaS operations dashboard", "Baseline benchmark", token_format="css")


def fieldwork_export(workspace):
    return export_site_data(ROOT / "projects/fieldwork-operations/data", workspace / "output")


def cold_search(_workspace):
    return python_script(str(SOURCE / "search.py"), "keyboard accessibility", "--domain", "ux", "--json")


def installer_command(cli_dist):
    def run(workspace):
        return subprocess.run(
            ["node", str(cli_dist), "init", "--ai", "claude", "--offline", "--dry-run"],
            cwd=workspace, capture_output=True, check=True,
        )
    return run


def gallery_parse_command(gallery_parser):
    def run(_workspace):
        return subprocess.run(
            ["node", "-e",
             "const fs=require('node:fs');"
             "const {parseStylesCSV}=require(process.argv[1]);"
             "if(!parseStylesCSV(fs.readFileSync(process.argv[2],'utf8')).length)process.exit(1);",
             str(gallery_parser), str(ROOT / "gallery/data/styles.csv")],
            cwd=ROOT, capture_output=True, check=True,
        )
    return run


def relevance(output):
    command = ("scripts/evaluate-relevance.py", "--write-baseline", str(output))
    result = python_script(*command, check=False)
    report = json.loads(result.stdout)
    report["exit"] = result.returncode
    report["stderr"] = result.stderr
    report["command"] = command
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--samples", type=int, default=5)
    parser.add_argument("--label", default="phase-1")
    parser.add_argument("--cli-dist", type=Path)
    parser.add_argument("--gallery-parser", type=Path)
    args = parser.parse_args()
    if args.samples < 3 or not args.label.replace("-", "").isalnum():
        parser.error("use at least three samples and an alphanumeric label with optional hyphens")
    for directory in ("tmp", "artifacts"):
        (SCRATCH / directory).mkdir(parents=True, exist_ok=True)
    os.environ["PYTHONUTF8"] = "1"
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    for name in ("TEMP", "TMP", "TMPDIR"):
        os.environ[name] = str(SCRATCH / "tmp")

    operations = {
        "search_cli_cold": cold_search,
        "search_batch_warm": warm_ranking,
        "design_tokens_warm": design_tokens,
        "fieldwork_operations_export": fieldwork_export,
    }
    if args.cli_dist:
        operations["installer_dry_run"] = installer_command(args.cli_dist.resolve())
    if args.gallery_parser:
        operations["gallery_parse_cold"] = gallery_parse_command(args.gallery_parser.resolve())

    report = {
        "revision": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
        "environment": {"system": platform.platform(), "cpu": platform.processor(),
                        "logical_cpus": os.cpu_count(), "python": sys.version.split()[0],
                        "node": subprocess.check_output(["node", "--version"], cwd=ROOT, text=True).strip()},
        "invocation": [sys.executable, *sys.argv],
        "warmup_runs": 1,
        "runtime_ms": {},
        "peak_traced_python_bytes": {},
    }
    for name, operation in operations.items():
        report["runtime_ms"][name] = timed(operation, args.samples)
        print(name, report["runtime_ms"][name]["median"], "ms", flush=True)
    for name in ("search_batch_warm", "design_tokens_warm", "fieldwork_operations_export"):
        report["peak_traced_python_bytes"][name] = allocation_peak(operations[name])
    report["relevance"] = relevance(SCRATCH / "artifacts" / f"{args.label}-relevance.json")
    output = SCRATCH / "artifacts" / f"{args.label}-benchmark.json"
    output.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(output)
    return report["relevance"]["exit"]


if __name__ == "__main__":
    raise SystemExit(main())
