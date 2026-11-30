# Follow-up evidence

Milestone **m943717d3** · 2026-11-29 · candidate `fbbb125`

[Final refactor report](../../refactor-report.md)

## Gate logs

- [Candidate revision](logs/candidate.txt) and [process exits](logs/statuses.txt)
- [Full npm aggregate](logs/verify-data-full.txt)
- [Full mirrored Python suite](logs/skill-pytest-full.txt)
- [Locked CLI installation](logs/cli-locked-install.txt), [build](logs/cli-build.txt),
  and [typecheck](logs/cli-typecheck.txt)
- [Full CLI Playwright run](logs/cli-playwright-full.txt)

The saved logs use LF line endings with trailing blank lines trimmed.
Absolute paths to the follow-up
scratch directory were replaced with `<scratch>` in the mirrored Python
and full Playwright logs. The exception, test names, exit codes, test
counts, and relative paths are retained.

## Cold-search runs

- [First run with 64 pairs](cold-search-results.json) and [first runner](cold-control.py)
- [Replication with 96 pairs](replication/cold-search-results.json) and
  [replication runner](replication/cold-control.py)
- [Pooled statistics for all 160 pairs](cold-search-pooled.json)

The two datasets, pooled JSON, and runners are exact byte copies. Both
datasets contain per-pair timings, archive layouts, launch order, runtime
metadata, revision IDs, and the identical search output SHA-256.
Per-run intervals resample adjacent pairs in blocks of two. The pooled
interval resamples those blocks within each run using 20,000 draws
with seed `9437175`.

To repeat a run, copy its runner into a fresh ignored scratch directory
and create a `tmp` child beside it. Run the copy from the repository
root with the project `.venv` and a clean working tree. The runner uses
`HEAD` as the candidate and pins the original revision to `b5139a6`.
Keep the host idle during timing.
