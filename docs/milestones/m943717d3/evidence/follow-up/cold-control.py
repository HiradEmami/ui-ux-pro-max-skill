"""Compare fresh search CLI processes in alternating same-session pairs."""
import gc
import hashlib
import json
import os
from pathlib import Path
import platform
import random
import statistics
import subprocess
import sys
import tarfile
import tempfile
from time import perf_counter_ns

REPOSITORY = Path.cwd()
WORKSPACE = Path(__file__).resolve().parent
BASELINE_REVISION = "b5139a6195c5aeadb79969f59be3c8352fd17c84"
SEARCH = Path("src/ui-ux-pro-max/scripts/search.py")
COMMAND = ("keyboard accessibility", "--domain", "ux", "--json")
PAIRS_PER_LAYOUT = 32
WARMUPS_PER_REVISION = 3


def git(*args):
    return subprocess.check_output(["git", *args], cwd=REPOSITORY, text=True).strip()


def extract(archive, destination):
    destination.mkdir(parents=True)
    with tarfile.open(archive) as bundle:
        bundle.extractall(destination, filter="data")


def summary(values):
    return {"median": statistics.median(values), "minimum": min(values),
            "maximum": max(values), "samples": len(values)}


def main():
    candidate_revision = git("rev-parse", "HEAD")
    if git("status", "--porcelain", "-uall"):
        raise RuntimeError("The candidate checkout has uncommitted files.")
    roots = WORKSPACE / "cold-archives"
    roots.mkdir()
    revisions = {"old": BASELINE_REVISION, "new": candidate_revision}
    for role, revision in revisions.items():
        subprocess.run(
            ["git", "archive", "--format=tar", f"--output={roots / (role + '.tar')}",
             revision, "src/ui-ux-pro-max/scripts", "src/ui-ux-pro-max/data"],
            cwd=REPOSITORY, check=True,
        )

    layouts = []
    for index, assignments in enumerate((("old", "new"), ("new", "old")), start=1):
        paths = {}
        for role, letter in zip(assignments, ("a", "b"), strict=True):
            archive_root = roots / f"layout-{index}" / letter
            extract(roots / (role + ".tar"), archive_root)
            paths[role] = archive_root
        layouts.append(paths)

    expected = None

    def timed(root):
        nonlocal expected
        gc.collect()
        with tempfile.TemporaryDirectory(prefix="cold-", dir=WORKSPACE / "tmp"):
            start = perf_counter_ns()
            result = subprocess.run(
                [sys.executable, "-B", str(root / SEARCH), *COMMAND],
                cwd=root, capture_output=True, check=True, timeout=20,
            )
            elapsed_ms = (perf_counter_ns() - start) / 1_000_000
        if result.stderr:
            raise RuntimeError(result.stderr.decode("utf-8", errors="replace"))
        if expected is None:
            json.loads(result.stdout)
            expected = result.stdout
        if result.stdout != expected:
            raise RuntimeError(f"Search JSON bytes differed in {root.name}")
        return elapsed_ms

    rows = []
    for index, paths in enumerate(layouts, start=1):
        initial = ("old", "new") if index == 1 else ("new", "old")
        for round_index in range(WARMUPS_PER_REVISION):
            order = initial if round_index % 2 == 0 else initial[::-1]
            for role in order:
                timed(paths[role])
        for pair in range(PAIRS_PER_LAYOUT):
            order = initial if pair % 2 == 0 else initial[::-1]
            lengths = {role: timed(paths[role]) for role in order}
            rows.append({"layout": index, "first": order[0],
                         "old_ms": lengths["old"], "new_ms": lengths["new"],
                         "delta_ms": lengths["new"] - lengths["old"]})

    def summarize(pairs):
        previous = summary([row["old_ms"] for row in pairs])
        current = summary([row["new_ms"] for row in pairs])
        differences = [row["delta_ms"] for row in pairs]
        return {
            "old_ms": previous, "new_ms": current,
            "median_gap_percent": (current["median"] / previous["median"] - 1) * 100,
            "paired_delta_ms": summary(differences),
            "slower_pairs": sum(value > 0 for value in differences),
            "faster_pairs": sum(value < 0 for value in differences),
        }

    delta_blocks = [(rows[i]["delta_ms"], rows[i + 1]["delta_ms"])
                    for i in range(0, len(rows), 2)]
    rng = random.Random(9437173)
    bootstraps = sorted(statistics.median(
        value for block in rng.choices(delta_blocks, k=len(delta_blocks)) for value in block
    ) for _ in range(10000))
    combined = summarize(rows)
    combined["paired_median_block_bootstrap_95_ms"] = [bootstraps[249], bootstraps[9749]]
    record = {
        "revisions": revisions,
        "environment": {"system": platform.platform(), "cpu": platform.processor(),
                        "python": platform.python_version(), "logical_cpus": os.cpu_count()},
        "command": ["python", "-B", SEARCH.as_posix(), *COMMAND],
        "warmups_per_archive": WARMUPS_PER_REVISION,
        "pairs_per_layout": PAIRS_PER_LAYOUT, "stdout_sha256": hashlib.sha256(expected).hexdigest(),
        "combined": combined,
        "by_layout": [summarize([row for row in rows if row["layout"] == index])
                      for index in (1, 2)],
        "by_first": {role: summarize([row for row in rows if row["first"] == role])
                     for role in ("old", "new")},
        "pairs": rows,
    }
    (WORKSPACE / "cold-search-results.json").write_text(
        json.dumps(record, indent=2) + "\n", encoding="utf-8",
    )
    print(json.dumps({key: value for key, value in record.items() if key != "pairs"}, indent=2))


if __name__ == "__main__":
    main()