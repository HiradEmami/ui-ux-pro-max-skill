"""Fresh measurements for docs/evidence.md. Usage: python measure.py <repo> <relevance.log>"""
import collections, csv, json, subprocess, sys
from pathlib import Path
repo = Path(sys.argv[1]); rel_log = Path(sys.argv[2])
def git(*a): return subprocess.check_output(["git", *a], cwd=repo, text=True, encoding="utf-8")
out = {"revision": git("rev-parse", "HEAD").strip()}
listing = json.loads(subprocess.check_output([sys.executable, "src/ui-ux-pro-max/scripts/render_page.py", "--list", "--json"], cwd=repo, text=True, encoding="utf-8"))
t = listing["templates"]
out["templates"] = len(t); out["template_families"] = len({x["family"] for x in t})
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
print(json.dumps(out, indent=2, ensure_ascii=False))
