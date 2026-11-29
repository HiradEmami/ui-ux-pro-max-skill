# Phase 0 checkpoint

**Status** Blocked by the checkpoint whitespace check on 2026-11-29.

The refactor scope is the whole repository. The local baseline on
`feature/hirad-adoption` is `0e73641cfd34fcd47f2d54b3173fb39ae4a077f5`, based
on `6ec2bb58334ca3014573c4cbd4834ee3a40afd9d`. The checkpoint contains
549 new files and 16 modified files. Git reported a clean worktree before
the checks. The `.codex/` scratch directory and `.temp/` are covered by
repository-local exclude rules. The checkpoint contains neither directory.

## Starting checks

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

Phase 1 did not start. The aggregate data run, regression suites, Playwright,
and gallery build remain unverified on the checkpoint. The source in the
checkpoint was preserved so the recorded failure can be addressed separately.
Raw logs are in [the milestone workspace](../../../.temp/m943717d3/test-evidence/).
