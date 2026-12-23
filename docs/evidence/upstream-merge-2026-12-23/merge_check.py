"""Checks behind rows U7 to U10 of docs/evidence.md (the third upstream merge).

Run from the repository root. It reads Git objects only and writes nothing:

    python docs/evidence/upstream-merge-2026-12-23/merge_check.py > docs/evidence/upstream-merge-2026-12-23/merge-check.txt
"""

import json
import subprocess

BASE = "8dcc92c"        # last upstream commit the fork already had
FORK = "7b1ed4a"        # first parent of the merge: the fork's main
UPSTREAM = "96cb393"    # second parent of the merge: GitHub main
MERGE = "04d6516"       # the merge commit
MOVED = "4defa47"       # the commit that moves the frozen expectations

FIXTURES = "src/ui-ux-pro-max/scripts/tests/fixtures/"
MIRROR_PREFIXES = (
    "cli/assets/",
    ".claude/skills/ui-ux-pro-max/data/",
    ".claude/skills/ui-ux-pro-max/scripts/",
)
MIRROR_FILES = ("gallery/data/styles.csv",)


def git(*args):
    return subprocess.run(("git",) + args, capture_output=True, check=True).stdout.decode("utf-8")


def tree(rev):
    blobs = {}
    for line in git("ls-tree", "-r", "-z", rev).split("\0"):
        if line:
            meta, path = line.split("\t", 1)
            blobs[path] = meta.split()[2]
    return blobs


def changed(old, new):
    return {path for path in set(old) | set(new) if old.get(path) != new.get(path)}


def is_mirror(path):
    return path.startswith(MIRROR_PREFIXES) or path in MIRROR_FILES


def leaves(value, prefix=""):
    if isinstance(value, dict):
        for key, item in value.items():
            yield from leaves(item, f"{prefix}/{key}")
    elif isinstance(value, list):
        for index, item in enumerate(value):
            yield from leaves(item, f"{prefix}/{index}")
    else:
        yield prefix, value


def fixture(rev, name):
    return dict(leaves(json.loads(git("show", f"{rev}:{FIXTURES}{name}"))))


def short(value):
    text = " ".join(str(value).split())
    return text if len(text) <= 72 else text[:69] + "..."


def main():
    print(f"base {BASE}  fork {FORK}  upstream {UPSTREAM}  merge {MERGE}  expectations {MOVED}")
    print()
    print("Upstream commits merged")
    print(f"  commits {BASE}..{UPSTREAM}: {git('rev-list', '--count', f'{BASE}..{UPSTREAM}').strip()}")
    print(f"  merge commits among them: {git('rev-list', '--count', '--merges', f'{BASE}..{UPSTREAM}').strip()}")
    print(f"  parents of {MERGE}: {' '.join(p[:7] for p in git('show', '-s', '--format=%P', MERGE).split())}")

    base, fork, upstream, merge = tree(BASE), tree(FORK), tree(UPSTREAM), tree(MERGE)
    fork_changed, upstream_changed = changed(base, fork), changed(base, upstream)
    both = fork_changed & upstream_changed
    fork_only, upstream_only = fork_changed - both, upstream_changed - both
    print()
    print("Files changed since the base")
    print(f"  by upstream: {len(upstream_changed)}")
    print(f"  by the fork only: {len(fork_only)}; identical to the fork in the merge: "
          f"{sum(merge.get(p) == fork.get(p) for p in fork_only)}")
    print(f"  by upstream only: {len(upstream_only)}; identical to upstream in the merge: "
          f"{sum(merge.get(p) == upstream.get(p) for p in upstream_only)}")
    mirrors = sorted(p for p in both if is_mirror(p))
    sources = sorted(p for p in both if not is_mirror(p))
    print(f"  by both: {len(both)} ({len(mirrors)} mirrors, {len(sources)} others)")
    for path in sources:
        if merge.get(path) == fork.get(path):
            result = "equals the fork's"
        elif merge.get(path) == upstream.get(path):
            result = "equals upstream's"
        else:
            result = "differs from both"
        print(f"    {path}: {result}")
    top = "src/ui-ux-pro-max/scripts/"
    modules = lambda t: {p for p in t if p.startswith(top) and p.endswith(".py") and "/" not in p[len(top):]}
    print(f"  top-level modules: {len(modules(fork))} in the fork, {len(modules(merge))} in the merge, "
          f"{len(modules(upstream) - modules(base))} added by upstream")

    print()
    print(f"Frozen values, {FORK} against {MOVED}")
    for name in ("refactor-search-baseline.json", "refactor-pipeline-baseline.json",
                 "refactor-m943717d3-site.json", "relevance-thresholds.json"):
        before, after = fixture(FORK, name), fixture(MOVED, name)
        moved = sorted(key for key in before if key in after and before[key] != after[key])
        print(f"  {name}: {len(after)} values, {len(moved)} moved, "
              f"{len(set(after) - set(before))} added, {len(set(before) - set(after))} removed")
        for key in moved:
            print(f"    {key}: {short(before[key])} -> {short(after[key])}")

    print()
    print("Relevance floors")
    name = "relevance-thresholds.json"
    floors = {rev: {k: v for k, v in fixture(rev, name).items() if k.endswith("/floor")}
              for rev in (FORK, UPSTREAM, MOVED)}
    print(f"  floors: {len(floors[MOVED])}")
    print(f"  identical at {FORK}, {UPSTREAM} and {MOVED}: {floors[FORK] == floors[UPSTREAM] == floors[MOVED]}")


if __name__ == "__main__":
    main()
