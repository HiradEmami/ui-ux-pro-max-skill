"""Check behind row U11 of docs/evidence.md: why the frozen CLI installer hash moved.

This is a model of manifest() in cli/tests/fixtures/refactor-cli-probe.mjs. It
rebuilds, from Git objects alone, the file tree that `uipro init --ai amazonq`
writes into the probe's project folder, and hashes it the way the probe does.
It needs no Node, no build and no checkout of the revision. It is a model, not
the probe: it is only as good as its last match with a real run, and it has to
follow any change to the installer (cli/src/utils/template.ts) or to the probe.

Run from the repository root. It reads Git objects only and writes nothing:

    python docs/evidence/upstream-merge-2026-12-23/installer_hash.py > docs/evidence/upstream-merge-2026-12-23/installer-hash.txt
    python docs/evidence/upstream-merge-2026-12-23/installer_hash.py <rev> [<rev> ...]
"""

import hashlib
import json
import re
import subprocess
import sys

BASE = "8dcc92c"        # last upstream commit the fork already had
FORK = "7b1ed4a"        # first parent of the merge: the fork's main
UPSTREAM = "96cb393"    # second parent of the merge: GitHub main
MERGE = "04d6516"       # the merge commit
FIX = "54c57d4"         # template_brand_profile.py made importable on Python 3.9
MOVED = "4defa47"       # the Python expectations moved
HOSTED = "89a60d1"      # head of the hosted Tests run 51451167174

FROZEN_BEFORE = "c1d8a7fa4cce10347c40605c3095addbe565d89ec1247e3f5f18dbcd811b4998"
HOSTED_RECEIVED = "1aaf2ca3aa8b191b54fac7a44b830504a56da0585ceb2b2096250707baeda1af"

ASSETS = "cli/assets/"
SKILLS = ".amazonq/skills/"
PREFIX = SKILLS + "ui-ux-pro-max/"
RULES = ".amazonq/rules/"
TEXT = re.compile(r"\.(?:md|csv|txt|py|json|html|css|js|cjs|sh|mjs)$", re.I)
PROBE = "cli/tests/fixtures/refactor-cli-probe.mjs"
TEMPLATE = "templates/base/skill-content.md"
PLATFORM = "templates/platforms/amazonq.json"

_blob_cache = {}


def git(*args, text=True):
    out = subprocess.run(("git",) + args, capture_output=True, check=True).stdout
    return out.decode("utf-8") if text else out


def blobs(rev, path):
    found = {}
    for line in git("ls-tree", "-r", "-z", rev, "--", path).split("\0"):
        if line:
            meta, name = line.split("\t", 1)
            found[name] = meta.split()[2]
    return found


def read(blob):
    if blob not in _blob_cache:
        _blob_cache[blob] = git("cat-file", "blob", blob, text=False)
    return _blob_cache[blob]


def copied_inputs(rev):
    """The digests the probe at this revision uses for package inputs that are copied unchanged."""
    source = git("show", f"{rev}:{PROBE}")
    block = source.split("const copiedInputs = new Map([", 1)[1].split("]);", 1)[0]
    return dict(re.findall(r"\['([^']+)',\s*'([0-9a-f]{64})'\]", block))


def render_skill(assets):
    """renderSkillFile() of cli/src/utils/template.ts for the amazonq platform."""
    config = json.loads(read(assets[ASSETS + PLATFORM]).decode("utf-8"))
    assert config["frontmatter"] is None and config["sections"]["quickReference"] is False
    content = read(assets[ASSETS + TEMPLATE]).decode("utf-8")
    content = re.sub(r"\{\{#QR\}\}[\s\S]*?\{\{/QR\}\}", "", content)
    content = re.sub(r"\{\{#NOQR\}\}([\s\S]*?)\{\{/NOQR\}\}", lambda match: match.group(1), content)
    folder = config["folderStructure"]
    script = re.sub(r"/{2,}", "/", f"{folder['root']}/{config['scriptPath']}")
    for key, value in (("TITLE", config["title"]), ("DESCRIPTION", config["description"]),
                       ("SCRIPT_PATH", script), ("SKILL_OR_WORKFLOW", config["skillOrWorkflow"]),
                       ("QUICK_REFERENCE", "")):
        assert "$" not in value          # String.replace() would read "$" as a pattern
        content = content.replace("{{" + key + "}}", value)
    return f"{folder['root']}/{folder['skillPath']}/{folder['filename']}", content.encode("utf-8")


def installed(rev):
    """Path -> bytes, or blob id, of every file in the project folder after the install."""
    assets = blobs(rev, ASSETS)
    files = {"keep.txt": b"keep fixture data\n"}          # written by the probe itself
    path, content = render_skill(assets)
    files[path] = content
    for name, blob in assets.items():
        relative = name[len(ASSETS):]
        parts = relative.split("/")
        if "tests" in parts[:-1]:
            continue                                      # copyRuntimeAssets() skips folders named tests
        if parts[0] in ("data", "scripts"):
            files[PREFIX + relative] = blob
        elif parts[0] == "skills" and len(parts) > 2:
            files[SKILLS + "/".join(parts[1:])] = blob
    return files


def digests(rev):
    frozen = copied_inputs(rev)
    result = {}
    for relative, value in installed(rev).items():
        packaged = (relative[len(PREFIX):] if relative.startswith(PREFIX)
                    else "skills/" + relative[len(SKILLS):] if relative.startswith(SKILLS) else "")
        if packaged in frozen:
            result[relative] = frozen[packaged]
            continue
        raw = value if isinstance(value, bytes) else read(value)
        if TEXT.search(relative.rsplit("/", 1)[-1]):
            raw = raw.decode("utf-8", errors="replace").replace("\r\n", "\n").encode("utf-8")
        result[relative] = hashlib.sha256(raw).hexdigest()
    return result


def walk_order(paths):
    """The probe visits a folder's entries sorted by name (UTF-16 code units), depth first."""
    tree = {}
    for path in paths:
        node = tree
        for part in path.split("/"):
            node = node.setdefault(part, {})
    ordered = []

    def visit(node, base):
        for name in sorted(node, key=lambda item: item.encode("utf-16-be")):
            if node[name]:
                visit(node[name], base + name + "/")
            else:
                ordered.append(base + name)

    visit(tree, "")
    return ordered


def manifest(by_path):
    content = hashlib.sha256()
    for relative in walk_order(by_path):
        content.update(relative.encode("utf-8") + b"\0")
        content.update(bytes.fromhex(by_path[relative]))
    return len(by_path), content.hexdigest()


def sources(relative):
    """The files an installed file is made from, as paths the sync script mirrors into cli/assets/."""
    if relative.startswith(RULES):
        return ["src/ui-ux-pro-max/" + TEMPLATE, "src/ui-ux-pro-max/" + PLATFORM]
    if relative.startswith(PREFIX):
        return ["src/ui-ux-pro-max/" + relative[len(PREFIX):]]
    return [".claude/skills/" + relative[len(SKILLS):]]


def blob_at(rev, path):
    return blobs(rev, path).get(path)


def changed(old, new):
    return sorted(path for path in set(old) | set(new) if old.get(path) != new.get(path))


def report():
    print("Model of manifest() in cli/tests/fixtures/refactor-cli-probe.mjs, computed from Git objects.")
    print()
    print("Manifest of the tree that `uipro init --ai amazonq` installs")
    by_rev = {rev: digests(rev) for rev in (FORK, MERGE, FIX, MOVED, HOSTED)}
    notes = {
        FORK: ("frozen in the fixture before the merge", FROZEN_BEFORE),
        HOSTED: ("received by hosted Tests run 51451167174", HOSTED_RECEIVED),
    }
    for rev, by_path in by_rev.items():
        count, digest = manifest(by_path)
        line = f"  {rev}  count {count}  hash {digest}"
        if rev in notes:
            label, expected = notes[rev]
            line += f"  ({label}: {'match' if digest == expected else 'MISMATCH'})"
        print(line)

    upstream_commits = set()
    for old, new in ((FORK, MERGE), (MERGE, FIX), (FIX, HOSTED)):
        paths = changed(by_rev[old], by_rev[new])
        print()
        print(f"Installed files whose digest differs, {old} against {new}: {len(paths)}")
        for relative in paths:
            print(f"  {relative}")
            for source in sources(relative):
                now, theirs, ours = blob_at(new, source), blob_at(UPSTREAM, source), blob_at(old, source)
                if now == ours:
                    continue                              # this source did not change
                from_upstream = git("log", "--format=%h", "--reverse", f"{BASE}..{UPSTREAM}", "--", source).split()
                from_fork = git("log", "--format=%h", "--reverse", "--no-merges", "--first-parent",
                                f"{old}..{new}", "--", source).split()
                upstream_commits.update(from_upstream)
                content = "equals upstream's" if now == theirs else "carries both sides" if from_upstream else "the fork's"
                causes = []
                if from_upstream:
                    causes.append("upstream " + ", ".join(from_upstream))
                if from_fork:
                    causes.append("fork " + ", ".join(from_fork))
                print(f"      {source}: {'; '.join(causes)}; content {content}")
    print()
    print(f"Upstream commits behind the changed installed files: {len(upstream_commits)}")
    order = git("log", "--format=%h", "--reverse", f"{BASE}..{UPSTREAM}").split()
    print("  " + " ".join(commit for commit in order if commit in upstream_commits))


def main(argv):
    if not argv:
        report()
        return
    for rev in argv:
        count, digest = manifest(digests(rev))
        print(f"{rev}  count {count}  hash {digest}")


if __name__ == "__main__":
    main(sys.argv[1:])
