"""CPU time of three commands before and after the synonym pre-filter fix (row K5 of docs/evidence.md).

Run from the repository root with two folders that hold a checkout of `src/`:

    git archive bc62d2e src | tar -x -C <before>
    git archive HEAD src | tar -x -C <after>
    python docs/evidence/consolidation-2026-12-24/search_speed.py <before> <after>

Each run is a fresh Python process that reports its own CPU time, so other work on the machine matters
little. The runs of both trees alternate, and the output of both must be the same.
"""

import hashlib
import pathlib
import statistics
import subprocess
import sys
import tempfile

COMMANDS = {
    "google-fonts search": ["search.py", "elegant serif", "--domain", "google-fonts"],
    "design system": ["search.py", "SaaS dashboard for hospitals", "--design-system"],
    "landing page": ["render_page.py", "Habit Tracker", "--layout", "landing", "--force", "--output", "PAGE"],
}
RUNS = 5
CHILD = """
import contextlib, hashlib, io, runpy, sys, time
script, sys.argv = sys.argv[1], sys.argv[1:]
sys.path.insert(0, script.rpartition("/")[0])
out = io.TextIOWrapper(io.BytesIO(), encoding="utf-8", newline="")
code = 0
with contextlib.redirect_stdout(out):
    try:
        runpy.run_path(script, run_name="__main__")
    except SystemExit as stop:
        code = stop.code or 0
    sys.stdout.flush()
print(time.process_time(), code, hashlib.sha256(out.buffer.getvalue()).hexdigest())
"""


def run(tree, command, page):
    script = (pathlib.Path(tree).resolve() / "src/ui-ux-pro-max/scripts" / command[0]).as_posix()
    done = subprocess.run([sys.executable, "-B", "-c", CHILD, script,
                           *(str(page) if part == "PAGE" else part for part in command[1:])], capture_output=True, text=True,
                          encoding="utf-8", check=True)
    seconds, code, digest = done.stdout.split()[-3:]
    assert code == "0", (command, code, done.stderr[-400:])
    if "PAGE" in command:
        digest = hashlib.sha256(page.read_bytes()).hexdigest()
    return float(seconds) * 1000, digest


def main(before, after, page):
    print(f"CPython {sys.version.split()[0]}, median CPU time of {RUNS} runs per tree, in ms (lowest to highest)")
    for name, command in COMMANDS.items():
        times, outputs = {before: [], after: []}, set()
        for _ in range(RUNS):
            for tree in times:
                spent, digest = run(tree, command, page)
                times[tree].append(spent)
                outputs.add(digest)
        (old, new) = (times[before], times[after])
        print(f"{name}: {statistics.median(old):.0f} ({min(old):.0f} to {max(old):.0f}) -> "
              f"{statistics.median(new):.0f} ({min(new):.0f} to {max(new):.0f}); "
              f"output {'identical' if len(outputs) == 1 else 'DIFFERENT'}")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        main(*sys.argv[1:3], pathlib.Path(folder) / "page.html")
