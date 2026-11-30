"""Fresh measurements for docs/evidence.md. Usage: python measure.py <repo> <relevance.log>"""
import collections, csv, json, subprocess, sys
from pathlib import Path
repo = Path(sys.argv[1]); rel_log = Path(sys.argv[2])
def git(*a): return subprocess.check_output(["git", *a], cwd=repo, text=True, encoding="utf-8")
out = {"revision": git("rev-parse", "HEAD").strip()}
listing = json.loads(subprocess.check_output([sys.executable, "src/ui-ux-pro-max/scripts/render_page.py", "--list", "--json"], cwd=repo, text=True, encoding="utf-8"))
t = listing["templates"]
out["templates"] = len(t); out["template_families"] = len({x["family"] for x in t})
out["templates_per_family"] = dict(sorted(collections.Counter(x["family"] for x in t).items(), key=lambda kv: (-kv[1], kv[0])))
scripts = repo / "src/ui-ux-pro-max/scripts"
mods = sorted(p.stem for p in scripts.glob("*.py"))
out["script_modules"] = len(mods); out["template_modules"] = sum(m.startswith("template_") for m in mods)
out["catalog_jpegs"] = len(list((scripts / "template_media").glob("*.jpg")))
import ast
edges = private_statements = 0; private_names = set()
for p in scripts.glob("*.py"):
    for node in ast.walk(ast.parse(p.read_text(encoding="utf-8"))):
        if isinstance(node, ast.ImportFrom) and node.level == 0 and node.module in mods:
            edges += 1
            private = [a.name for a in node.names if a.name.startswith("_") and not a.name.startswith("__")]
            private_statements += bool(private); private_names.update(private)
        elif isinstance(node, ast.Import):
            edges += sum(a.name in mods for a in node.names)
out["module_import_statements"] = edges
out["private_names_imported_across_modules"] = len(private_names)
out["import_statements_with_private_names"] = private_statements
sys.path.insert(0, str(scripts)); import template_locale
out["ui_languages"] = list(template_locale.UI_LANGUAGES)
out["platform_configs"] = len(list((repo / "src/ui-ux-pro-max/templates/platforms").glob("*.json")))
with open(repo / "src/ui-ux-pro-max/data/landing.csv", encoding="utf-8", newline="") as f: out["landing_patterns"] = sum(1 for _ in csv.DictReader(f))
out["catalog_summary_counts"] = json.loads((repo / "src/ui-ux-pro-max/data/catalog-summary.json").read_text(encoding="utf-8"))["counts"]
r = json.loads(rel_log.read_text(encoding="utf-8"))
out["relevance"] = {"all": r["metrics"], "cases": r["samples"]["cases"], "splits": {k: v["metrics"] for k, v in r.get("splits", {}).items()}}
def runtime(rev):
    n = s = 0
    for line in git("ls-tree", "-r", "-l", rev, "--", "cli/assets/data", "cli/assets/scripts").splitlines():
        meta, path = line.split("\t", 1)
        if "/tests/" in path: continue
        n += 1; s += int(meta.split()[3])
    return n, s
for rev in ("origin/main", "HEAD"):
    n, s = runtime(rev); out[f"install_runtime_{rev}"] = {"files": n, "bytes": s}
stat = git("diff", "--shortstat", "origin/main", "HEAD").strip(); out["pr_shortstat_vs_origin_main"] = stat
out["pr_commits_ahead"] = int(git("rev-list", "--count", "origin/main..HEAD"))

# History of the branch: every commit ahead of origin/main, oldest first, with
# files and lines changed against its first parent, grouped into named phases.
# The phase boundaries are the first commit of each phase (a judgement, written here).
# Phases are explicit lists of commits (a judgement, written down here). Anything
# after 8c03c67 on the branch belongs to the wrap-up.
PHASES = [
    ("checkpoint", "Template work committed", "0e73641"),
    ("baseline", "Milestone: baseline", "8a29834 b5139a6 1a2f4a5"),
    ("findings", "Milestone: audit and findings", "ab6ab3a 1b5d4fe c8d8b99 21a524d 96a4a21 200f6a0 8007d93 30c57af 1997fe3 8e6da81 f78603c 12c8419 f4496f5 5a0ad24 00bc8b3 ff8247e"),
    ("closure", "Milestone: closure", "fe41414 fbbb125 965ea71"),
    ("proposals", "Post-closure proposals", "61c1772 9627880 f45597a ffe058b 6099e7f fec5e0b 587a63a 287d328 cd844b9 1197db7 a3f5ada 45a5d4c 63fb33c 2bddf4e"),
    ("fixes", "Guide and Windows fix", "7788bf1 aa172c0"),
    ("merge1", "First upstream merge", "c4be48c e338307 bce1fb6"),
    ("tracka", "Cleanup track A: tests", "e1238cd 78612df cf3c823 ab28188"),
    ("trackb", "Cleanup track B: documents", "15d4532 f3f7a7b dc0699a dfa3e7f f72dc4d 9c5aa2a a24962b 3ce61a3 f72db99 b926950 5854be3 a64365b"),
    ("hardening", "Layer test hardening", "8c03c67"),
]
phase_of = {h: (k, n) for k, n, hs in PHASES for h in hs.split()}
names = {k: n for k, n, _ in PHASES}; names["wrapup"] = "Wrap-up"
order = []
for line in git("log", "--reverse", "--topo-order", "--format=%H%x1f%h%x1f%ad%x1f%s%x1f%P", "--date=format:%Y-%m-%d %H:%M", "origin/main..HEAD").splitlines():
    full, short, when, subject, parents = line.split("\x1f")
    order.append((full, short, when, subject, parents.split()))
rows = []
for full, short, when, subject, parents in sorted(order, key=lambda r: r[2]):
    key = phase_of.get(short, ("wrapup", "Wrap-up"))[0]
    files = ins = dele = 0
    for l in git("diff", "--numstat", parents[0], full).splitlines():
        a, d, _ = l.split("\t", 2); files += 1
        if a != "-": ins += int(a)
        if d != "-": dele += int(d)
    rows.append({"commit": short, "when": when, "subject": subject, "merge": len(parents) > 1,
                 "phase": key, "files": files, "insertions": ins, "deletions": dele})
out["history_commits"] = rows
agg = {}
for r in rows:
    a = agg.setdefault(r["phase"], {"name": names[r["phase"]], "commits": 0, "merges": 0, "from": r["when"], "to": r["when"], "insertions": 0, "deletions": 0})
    a["commits"] += 1; a["merges"] += r["merge"]; a["to"] = r["when"]
    if not r["merge"]: a["insertions"] += r["insertions"]; a["deletions"] += r["deletions"]
out["history_phases"] = agg
days = collections.Counter(r["when"][:10] for r in rows)
out["history_commits_per_day"] = dict(sorted(days.items()))
out["history_upstream_commits_merged"] = [
    dict(zip(("commit", "when", "subject"), l.split("\x1f")))
    for l in git("log", "--reverse", "--format=%h%x1f%ad%x1f%s", "--date=format:%Y-%m-%d %H:%M", "6ec2bb5..origin/main").splitlines() if l]
roadmap = (repo / "docs/roadmap.md").read_text(encoding="utf-8")
status_counts = collections.Counter()
for line in roadmap.splitlines():
    cells = [c.strip() for c in line.strip().strip("|").split("|")] if line.startswith("|") else []
    if len(cells) >= 2 and cells[0] not in ("Item", "Idea", "#", "Plan", "Record", "Status", "---") and not set(cells[0]) <= set("- "):
        for label in ("Pending decision", "In progress", "Planned", "Dropped", "Done"):
            if any(c.startswith(label) for c in cells[1:3]):
                status_counts[label] += 1; break
out["roadmap_status_counts"] = dict(status_counts)
sys.stdout.reconfigure(encoding="utf-8")
print(json.dumps(out, indent=2, ensure_ascii=False))
