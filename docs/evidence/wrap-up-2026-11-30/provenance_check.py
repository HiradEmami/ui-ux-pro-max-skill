"""Re-run the template provenance comparison. Read-only.
Usage: python -I provenance_check.py <repo> <bundle_root> <out.json>"""
import hashlib, json, re, subprocess, sys
from pathlib import Path
repo, bundles, outp = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
IMG = {".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg", ".ico", ".bmp"}
TXT = {".html", ".htm", ".css", ".scss", ".js", ".mjs", ".json", ".md", ".txt", ".less", ".sass"}
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()
tracked = subprocess.check_output(["git", "ls-files", "-z"], cwd=repo).decode("utf-8").split("\0")
tracked = [t for t in tracked if t and not t.startswith(("cli/assets/", ".claude/skills/ui-ux-pro-max/"))]
t_imgs = [t for t in tracked if Path(t).suffix.lower() in IMG]
t_img_hash = {sha(repo / t): t for t in t_imgs}
b_files = [p for p in bundles.rglob("*") if p.is_file()]
b_imgs = [p for p in b_files if p.suffix.lower() in IMG]
img_matches = sorted({t_img_hash[h] for h in (sha(p) for p in b_imgs) if h in t_img_hash})
norm = lambda s: re.sub(r"\s+", " ", s).strip()
def lines(p, n):
    try: text = p.read_text(encoding="utf-8", errors="ignore")
    except OSError: return set()
    return {l for l in (norm(x) for x in text.splitlines()) if len(l) >= n}
b_txt = [p for p in b_files if p.suffix.lower() in TXT]
b_lines = set().union(*(lines(p, 45) for p in b_txt)) if b_txt else set()
scope = ("src/ui-ux-pro-max/scripts/", "projects/", "preview/", "docs/")
t_txt = [t for t in tracked if t.startswith(scope) and Path(t).suffix.lower() in TXT | {".py"}]
overlap = {}
for t in t_txt:
    for l in lines(repo / t, 45) & b_lines: overlap.setdefault(l, []).append(t)
res = {"bundle_root": str(bundles), "bundle_files": len(b_files), "bundle_images": len(b_imgs),
       "tracked_images_non_mirror": len(t_imgs), "image_sha256_matches": img_matches,
       "bundle_text_files": len(b_txt), "bundle_distinct_lines_ge45": len(b_lines),
       "tracked_text_files_compared": len(t_txt), "overlapping_lines": {k[:160]: v[:5] for k, v in sorted(overlap.items())}}
outp.write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
print(json.dumps({k: (v if not isinstance(v, dict) else len(v)) for k, v in res.items()}, indent=1))
