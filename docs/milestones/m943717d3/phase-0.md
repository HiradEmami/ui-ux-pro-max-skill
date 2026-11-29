# Phase 0 checkpoint

**Status** Passed on 2026-11-29 after the whitespace cleanup.

The refactor scope is the whole repository. The local baseline on
`feature/hirad-adoption` is `0e73641cfd34fcd47f2d54b3173fb39ae4a077f5`, based
on `6ec2bb58334ca3014573c4cbd4834ee3a40afd9d`. The checkpoint contains
549 new files and 16 modified files. Git reported a clean worktree before
the checks. The `.codex/` scratch directory and `.temp/` are covered by
repository-local exclude rules. The checkpoint contains neither directory.

## First attempt on the original checkpoint

| Check | Result |
| --- | --- |
| Working-tree status and `git diff --check` | Clean |
| `scripts/validate-csv.py` | Passed, 35 runtime CSVs |
| `src/ui-ux-pro-max/scripts/validate_data.py` | Passed, 12 domains and 22 stacks |
| `scripts/validate-agent-guide.py` | Passed, 25 platforms and 3 locked examples |
| `scripts/generate-catalog-summary.py --check` | Passed |
| `node cli/scripts/sync-assets.mjs --check` | Passed |
| Shipped skill path and bundled-skill contracts | Passed |
| `scripts/smoke-domains.sh` and `scripts/smoke-stacks.sh` | Passed, 12 of 12 domains and 22 of 22 stacks |
| `git diff --check 6ec2bb5 0e73641` | Failed with exit 2 |

Python checks used the project's `.venv` with Python 3.13.18. Node reported
v24.22.3. Git Bash on Windows needed the `C.UTF-8` locale for the workflow's
PCRE commands. The original invocation returned an environment error, and
the rerun used the same patterns with the supported locale. The smoke
scripts resolved `python3` to the project's environment.

The checkpoint diff reported five Python files with a blank line at EOF.
Each is mirrored twice, giving 15 diagnostics. It also reported trailing
spaces on three Markdown hard-break lines in
[`template-validation-findings.md`](../../template-validation-findings.md).
[Full whitespace output](../../../.temp/m943717d3/test-evidence/checkpoint-whitespace.txt)

Phase 1 stayed on hold after the first attempt. The checkpoint source was
preserved for the separate whitespace repair.
Raw logs are in [the milestone workspace](../../../.temp/m943717d3/test-evidence/).

## Rerun from the clean baseline

The Phase 1 source baseline is
`b5139a6195c5aeadb79969f59be3c8352fd17c84` on `feature/hirad-adoption`.
Git reported a clean worktree before and after the 11 starting checks.
Both whitespace checks, all four validation scripts, asset sync, both shipped
skill contracts, and the domain and stack smoke tests passed.
[Rerun log](../../../.temp/m943717d3/test-evidence/phase-0-rerun/revision.txt)

The repairs removed the blank EOF line in each of the 15 Python copies and
used backslash hard breaks for the three Markdown lines. Each Python file
produced an identical AST and identical compiled bytecode. The complete
Markdown document produced identical HTML before and after the cleanup.
[Python proof](../../../.temp/m943717d3/test-evidence/whitespace-behavior.txt) ·
[Markdown proof](../../../.temp/m943717d3/test-evidence/whitespace-markdown.txt)

The full aggregate, regression suites, Playwright, and gallery build are
reserved for Phase 4 under the milestone's test policy.
