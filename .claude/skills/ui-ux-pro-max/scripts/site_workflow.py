"""Review, publish, and roll back immutable versions of a local static site."""

import argparse
from contextlib import contextmanager
from hashlib import sha256
from html import escape
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
from tempfile import TemporaryDirectory
from urllib.parse import quote
from uuid import uuid4

from design_system import _write_persisted_file
from render_site import export_site


_VERSION_ID = re.compile(r"[a-f0-9]{32}")
_REPARSE_POINT = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0)


def _kind(path):
    info = path.lstat()
    if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & _REPARSE_POINT:
        raise ValueError(f"Workflow paths cannot be links or reparse points: {path}")
    if stat.S_ISDIR(info.st_mode):
        return "directory"
    if stat.S_ISREG(info.st_mode):
        return "file"
    raise ValueError(f"Workflow paths must be regular files or directories: {path}")


def _require(path, kind):
    if _kind(path) != kind:
        raise ValueError(f"Expected a {kind} at {path}")


def _workspace(path, *, create=False):
    root = Path(os.path.abspath(Path(path).expanduser()))
    if root == root.parent:
        raise ValueError("Choose a dedicated workflow directory.")
    for parent in reversed(root.parents):
        _require(parent, "directory")
    if create:
        root.mkdir(exist_ok=True)
    _require(root, "directory")
    return root


@contextmanager
def _lock(root):
    lock = root / ".workflow.lock"
    try:
        handle = lock.open("x", encoding="utf-8")
    except FileExistsError as error:
        raise ValueError(f"Workflow is locked. If no workflow command is running, remove {lock} and retry.") from error
    try:
        with handle:
            handle.write(f"{os.getpid()}\n")
        yield
    finally:
        lock.unlink()


def _read_json(path):
    _require(path, "file")
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path, value):
    _write_persisted_file(path, json.dumps(value, indent=2, sort_keys=True) + "\n", force=True)


def _is_id(value):
    return isinstance(value, str) and _VERSION_ID.fullmatch(value) is not None


def _state(root):
    _require(root / "versions", "directory")
    state = _read_json(root / "current.json")
    if (not isinstance(state, dict) or set(state) != {"active", "history", "revision"}
            or not _is_id(state["active"]) or not _is_id(state["revision"])
            or not isinstance(state["history"], list)
            or not all(_is_id(item) for item in state["history"])
            or len(set(state["history"])) != len(state["history"])
            or state["active"] in state["history"]):
        raise ValueError("Invalid current workflow metadata.")
    return state


def _set_active(root, active, history):
    _write_json(root / "current.json", {"active": active, "history": history, "revision": uuid4().hex})


def _digest(path):
    digest = sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _files(site):
    _require(site, "directory")
    files = {}
    remaining = list(site.iterdir())
    while remaining:
        path = remaining.pop()
        if _kind(path) == "directory":
            remaining.extend(path.iterdir())
        else:
            files[path.relative_to(site).as_posix()] = _digest(path)
    if "index.html" not in files:
        raise ValueError(f"Site version has no index.html: {site}")
    return files


def _site(root, version):
    container = root / "versions" / version
    _require(container, "directory")
    return container / "site"


def _verified_files(root, version):
    site = _site(root, version)
    recorded = _read_json(site.parent / "files.json")
    actual = _files(site)
    if recorded != actual:
        raise ValueError(f"Site version {version} was edited. Its files and the active selection were preserved.")
    return actual


def _new_version(root, brief, options):
    version = uuid4().hex
    container = root / "versions" / version
    container.mkdir()
    site = container / "site"
    try:
        export_site(brief, site, **options)
        files = _files(site)
        _write_json(container / "files.json", files)
    except Exception:
        try:
            container.rmdir()
        except OSError:
            pass
        raise
    return version, files


def _discard_failed_initial_version(root, version, expected):
    # The pointer may have been committed immediately before reporting a write error.
    if os.path.lexists(root / "current.json"):
        return
    try:
        versions = _workspace(root / "versions").resolve(strict=True)
        if versions.parent != root.resolve(strict=True):
            return
        site = _site(root, version)
        target = site.parent.resolve(strict=True)
        if target != versions / version:
            return
        if set(site.parent.iterdir()) != {site, site.parent / "files.json"}:
            return
        if _verified_files(root, version) != expected:
            return
        files = {site / name for name in expected}
        directories = {parent for path in files for parent in path.parents if site in parent.parents}
        if set(site.rglob("*")) == files | directories:
            shutil.rmtree(target)
    except (OSError, ValueError):
        # Preserve anything that can no longer be identified as the generated snapshot.
        pass


def _file_changes(before, after):
    return {
        name: "Added" if name not in before else "Removed" if name not in after else "Changed"
        for name in sorted(before.keys() | after.keys())
        if before.get(name) != after.get(name)
    }


def _review_markup(base, candidate, before, after):
    changes = _file_changes(before, after)
    home = {name: status for name, status in changes.items() if "/" not in name and name.startswith("index.")}
    shared = {name: status for name, status in changes.items()
              if name not in home and not name.startswith("pages/")}
    pages = {
        name for name in before.keys() | after.keys()
        if len(PurePosixPath(name).parts) == 3 and name.startswith("pages/") and name.endswith("/index.html")
    }
    page_changes = {}
    for name, status in changes.items():
        parts = PurePosixPath(name).parts
        if len(parts) >= 3 and parts[0] == "pages":
            page_changes.setdefault("/".join(parts[:2]), {})[name] = status

    def link(version, name, exists, label):
        if not exists:
            return "—"
        href = f"../../versions/{version}/site/{quote(name, safe='/')}"
        return f'<a href="{href}" aria-label="{label} {escape(name, quote=True)}">{label}</a>'

    def files_list(items):
        if not items:
            return "—"
        entries = "".join(f"<li>{status} <code>{escape(name)}</code></li>" for name, status in items.items())
        return f"<ul>{entries}</ul>"

    def row(title, name, status, items):
        return (f"<tr><th scope=\"row\">{escape(title)}</th><td>{status}</td>"
                f"<td>{link(base, name, name in before, 'Before')}</td>"
                f"<td>{link(candidate, name, name in after, 'After')}</td><td>{files_list(items)}</td></tr>")

    home_status = "Changed" if home else "Shared assets changed" if shared else "Unchanged"
    rows = [row("Site index", "index.html", home_status, home)]
    for name in sorted(pages):
        directory = PurePosixPath(name).parent
        items = page_changes.get(directory.as_posix(), {})
        if name not in before:
            status = "Added"
        elif name not in after:
            status = "Removed"
        elif items:
            status = "Changed"
        elif shared:
            status = "Shared assets changed"
        else:
            continue
        rows.append(row(directory.name, name, status, items))
    page_assets = {
        name: status for name, status in changes.items()
        if name.startswith("pages/") and "/".join(PurePosixPath(name).parts[:2]) + "/index.html" not in pages
    }
    shared_notice = ("Shared files can affect the site index and retained pages."
                     if shared else "No shared files changed.")
    empty_notice = "" if changes else "<p>No files changed.</p>"
    extra = f"<h2>Other page files</h2>{files_list(page_assets)}" if page_assets else ""
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Review site changes</title>
<style>
:root {{ font: 1rem/1.6 system-ui, sans-serif; color: #172235; background: #f4f6f9; }}
body {{ max-width: 76rem; margin: 0 auto; padding: clamp(.75rem, 4vw, 2.5rem); }}
h1, h2 {{ line-height: 1.2; }}
a {{ color: #153ca2; text-underline-offset: .2em; }}
a:focus-visible {{ outline: .15rem solid #153ca2; outline-offset: .2rem; }}
.table-wrap {{ overflow-x: auto; }}
table {{ width: 100%; border-collapse: collapse; background: #fff; }}
th, td {{ text-align: start; vertical-align: top; padding: .65rem; border-bottom: 1px solid #c4ccda; }}
td ul {{ margin: 0; padding-inline-start: 1.25rem; }}
code {{ overflow-wrap: anywhere; }}
</style>
</head>
<body><main>
<h1>Review site changes</h1>
<p>Before is the version active when this review was created. After is the proposed version.</p>
{empty_notice}
<h2>Pages and site index</h2>
<div class="table-wrap" role="region" aria-label="Pages and site index" tabindex="0">
<table><thead><tr><th scope="col">Page</th><th scope="col">Status</th><th scope="col">Before</th>
<th scope="col">After</th><th scope="col">Changed files</th></tr></thead>
<tbody>{"".join(rows)}</tbody></table></div>
<h2>Shared files</h2><p>{shared_notice}</p>{files_list(shared)}{extra}
</main></body></html>
"""


@contextmanager
def _empty_workspace(root):
    for entry in root.iterdir():
        if entry.name in {"versions", "reviews"}:
            _require(entry, "directory")
            if any(entry.iterdir()):
                raise ValueError(f"Choose a new workflow directory. {entry} is already populated.")
        elif entry.name != ".workflow.lock":
            raise ValueError(f"Choose a new workflow directory. It already contains {entry.name}.")
    created = []
    try:
        for name in ("versions", "reviews"):
            directory = root / name
            if not directory.exists():
                directory.mkdir()
                created.append(directory)
        yield
    except Exception:
        for directory in created:
            try:
                directory.rmdir()
            except OSError:
                pass
        raise


def start_workflow(brief, workspace, **site_options):
    """Create a workspace and its first active version."""
    root = _workspace(workspace, create=True)
    with _lock(root), _empty_workspace(root):
        version, files = _new_version(root, brief, site_options)
        try:
            _set_active(root, version, [])
        except OSError:
            _discard_failed_initial_version(root, version, files)
            raise
    return _site(root, version)


def _require_render_only(root, state):
    if os.path.lexists(_site(root, state["active"]).parent / "data"):
        raise ValueError("Use the local site edit interface to change this data-backed workspace.")


def review_changes(brief, workspace, **site_options):
    """Build a candidate and return its local Before/After review document."""
    root = _workspace(workspace)
    with _lock(root):
        state = _state(root)
        _require_render_only(root, state)
        _require(root / "reviews", "directory")
        before = _verified_files(root, state["active"])
        candidate, after = _new_version(root, brief, site_options)
        return _save_review(root, state, candidate, before, after)


def _save_review(root, state, candidate, before, after):
    reviews = root / "reviews"
    with TemporaryDirectory(prefix=".review-", dir=reviews) as temporary:
        pending = Path(temporary) / "review"
        pending.mkdir()
        index = pending / "index.html"
        _write_persisted_file(index, _review_markup(state["active"], candidate, before, after), force=True)
        _write_json(pending / "review.json", {
            "base": state["active"], "candidate": candidate, "revision": state["revision"],
            "report_digest": _digest(index),
        })
        pending.rename(reviews / candidate)
    return reviews / candidate / "index.html"


def _review(root, supplied):
    path = Path(os.path.abspath(Path(supplied).expanduser()))
    _require(root / "reviews", "directory")
    directory = path.parent if path.name == "index.html" else path
    if directory.parent != root / "reviews" or not _is_id(directory.name):
        raise ValueError("Choose a review directory or review index.html from this workflow.")
    _require(directory, "directory")
    index = directory / "index.html"
    _require(index, "file")
    review = _read_json(directory / "review.json")
    if (not isinstance(review, dict) or set(review) != {"base", "candidate", "revision", "report_digest"}
            or review["candidate"] != directory.name or not _is_id(review["base"])
            or not _is_id(review["revision"]) or review["report_digest"] != _digest(index)):
        raise ValueError("Invalid or modified review metadata or report.")
    return review


def _require_fresh_review(state, review):
    if (review["base"] != state["active"] or review["revision"] != state["revision"]
            or review["candidate"] in [state["active"], *state["history"]]):
        raise ValueError("This review is stale. Create a fresh review against the active site.")


def publish_review(workspace, review_dir):
    """Activate a reviewed candidate if its base is still current and both versions are intact."""
    root = _workspace(workspace)
    with _lock(root):
        state = _state(root)
        _require_render_only(root, state)
        review = _review(root, review_dir)
        _require_fresh_review(state, review)
        _verified_files(root, state["active"])
        _verified_files(root, review["candidate"])
        _set_active(root, review["candidate"], [*state["history"], state["active"]])
    return _site(root, review["candidate"])


def rollback_workflow(workspace):
    """Restore the previous active version."""
    root = _workspace(workspace)
    with _lock(root):
        state = _state(root)
        _require_render_only(root, state)
        if not state["history"]:
            raise ValueError("There is no previous site version to restore.")
        previous = state["history"][-1]
        _verified_files(root, state["active"])
        _verified_files(root, previous)
        _set_active(root, previous, state["history"][:-1])
    return _site(root, previous)


def active_site(workspace):
    """Return the currently active site directory."""
    root = _workspace(workspace)
    active = _state(root)["active"]
    _verified_files(root, active)
    return _site(root, active)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("build", "preview", "publish", "rollback", "active"):
        command = commands.add_parser(name)
        command.add_argument("--workspace", type=Path, required=True, help="Local workflow directory")
        if name in {"build", "preview"}:
            command.add_argument("brief", help="Product brief used when generating the site")
            selection = command.add_mutually_exclusive_group()
            selection.add_argument("--pages", type=Path, help="UTF-8 JSON site plan")
            selection.add_argument("--layout", action="append", metavar="TEMPLATE",
                                   help="Select a page template, repeat for multiple pages")
            command.add_argument("--rtl", action="store_true", help="Use right-to-left layout")
            command.add_argument("--brand-color", action="append", help="HEX seed or ROLE=HEX, repeatable")
            command.add_argument("--palette-mode", choices=("light", "dark"))
            command.add_argument("--palette-id", help="Select an eligible site palette")
        if name == "publish":
            command.add_argument("--review", type=Path, required=True, help="Review directory or index.html")
    args = parser.parse_args()
    try:
        if args.command in {"build", "preview"}:
            options = {}
            if args.pages is not None:
                from render_site import load_site_plan
                options = load_site_plan(args.pages)
            elif args.layout:
                options["pages"] = [{"template": name} for name in args.layout]
            operation = start_workflow if args.command == "build" else review_changes
            if args.rtl:
                options["rtl"] = True
            options.update(brand_colors=args.brand_color, palette_mode=args.palette_mode, palette_id=args.palette_id)
            result = operation(args.brief, args.workspace, **options)
        elif args.command == "publish":
            result = publish_review(args.workspace, args.review)
        else:
            operation = rollback_workflow if args.command == "rollback" else active_site
            result = operation(args.workspace)
    except (OSError, ValueError, RecursionError) as error:
        parser.error(str(error))
    print(result)


if __name__ == "__main__":
    main()
