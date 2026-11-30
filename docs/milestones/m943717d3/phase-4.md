# Phase 4 verification

## Status after closure

*Note added 2026-11-30. The original text below is unchanged.*

Milestone m943717d3 closed at `fbbb125` on 2026-11-29. Work continued on
`feature/hirad-adoption` afterwards, so parts of this record no longer describe
the repository:

- `61c1772` through `63fb33c` implement proposals P2-C01 to P2-C13 from the Phase 2 audit, one commit each (`61c1772` is C01, `9627880` C02, `f45597a` C03, `ffe058b` C04, `6099e7f` C05, `fec5e0b` C06, `587a63a` C07, `287d328` C08, `cd844b9` C09, `1197db7` C10, `a3f5ada` C11, `45a5d4c` C12, `63fb33c` C13). The test-only commit `2bddf4e` then refreshed the runtime fingerprint in `relevance-thresholds.json`.
- `aa172c0` preserves dashboard rejection responses on Windows (a socket fix in `site_dashboard.py`).
- `c4be48c` (2026-11-30) merged GitHub `main` (`968fb31`) into the platform branch. Upstream changes moved several frozen expectations: the new `pyside6-qss` stack, new `motion.csv` rows, and new `lang` and `direction` keys in design-system output. Two follow-up fixes landed on the integration branch after the merge: `e338307` (the icon generator loads `.env` files when it is imported) and `bce1fb6` (restores upstream's file mode for `core.py`).
- **No owner approval is recorded for P2-C01 to P2-C13 or for `aa172c0`.** They await ratification (decision D2 in [decisions.md](../../decisions.md)). `phase-2.md` marks C11 "Approval required" and C12 and C13 "Approval hold", and all three were implemented.
- Frozen fixtures were edited inside behavior commits: `a3f5ada` (C11) changed `cli/tests/fixtures/refactor-cli-baseline.json` and `refactor-cli-probe.mjs`, and `aa172c0` changed `refactor-cli-probe.mjs`; the test-only commit `2bddf4e` later refreshed the runtime fingerprint in `relevance-thresholds.json`.
- Real compatibility changes: C08 (`--domain` combined with `--stack` or `--design-system` now exits 2, and Python `search()` raises `ValueError` for an unknown domain), C11 (installs no longer contain `tests/`) and C04 (the CIP renderer exits 1 on failure). C12 deleted the tracked coverage database and `coverage-ui.json`.

Correction: the sentence that the prepublish write-sync issue P2-C01 "remains open" is out of date. It was fixed in `61c1772`.

Milestone **m943717d3** · 2026-11-29

The reference is the [Phase 1 baseline](phase-1.md) at `b5139a6`. The final
candidate is `fe41414`, with the same production files as the Phase 3 exit
`ff8247e`. Phase 4 added one test-only commit for the installer proof fixture.
The candidate was clean when timed. [Phase 3 record](phase-3.md)

## Repository gates

| Check | Result |
| --- | --- |
| CSV, semantic, agent-guide, and catalog validation | Passed in the corrected `verify:data` invocation. |
| Canonical Python suite | 507 tests ran. 505 passed, one skipped, and one dashboard case received Windows socket error 10053 before an HTTP status was read. That exact case passed 25 of 25 subsequent runs on the candidate and 25 of 25 on the Phase 1 control using the same interpreter. |
| Mirrored skills and community docs | 650 mirrored tests passed, one skipped, and 9,938 subtests passed. The separate community docs test passed. |
| Relevance, shell smoke, and asset-sync checks | Passed as separate commands after the aggregate stopped. All 12 domains and 22 stacks returned results. Both shipped-skill Bash contracts passed, and all 12 checked-in JPEGs matched the canonical, CLI, and Claude trees byte for byte. |
| Fresh lockfile installs and CLI build/typecheck | Offline `npm ci` succeeded for both packages from a clean archive. CLI TypeScript fallback build and typecheck passed. |
| Full CLI Playwright suite | 55 of 57 passed in the original run. Both failing cases were reproduced on the Phase 1 control and passed their focused reruns after the fixture and host-launch corrections below. |
| Gallery production build, unit tests, and browser checks | Next production build passed, 15 gallery tests passed, and the gallery and static preview browser tests passed. The stack setup and six-viewport audit contract passed. |
| Local packaging | `npm pack --dry-run --ignore-scripts --offline --json` succeeded and listed 418 files, including all 12 catalog JPEGs. |

The original extracted npm launcher stopped before validation because its
nested command assumed an installed npm layout. A scratch launcher pointing
to the same npm 11.9.0 resolved that setup error. The corrected aggregate
command still exited 1 at the single loopback interruption, and the original
full CLI command exited 1 at the two cases described below. Coverage was
closed with focused reruns and the skipped tail commands. Neither
aggregate command had a single uninterrupted green run.

The Windows browser runs used installed Edge 158.0.4370.45. A temporary
Playwright config selected that executable for the full CLI run. The Bash
contracts used the equivalent Git Bash `C.UTF-8` locale and the project’s
existing Python environment. Hosted Ubuntu workflows, live provider calls,
and remote release publication are outside the local evidence. The known
prepublish write-sync issue [P2-C01](phase-2.md) remains open. The package
listing above used the checked-in bundle.

[Final gate record](refactor-report.md#verification-and-gate-caveats)

## Frozen behavior suite

**18 of 18 passed** on the final verification inputs, with 12 Python and
6 Node/browser cases. The frozen expected files and unchanged benchmark
source were checked against Phase 1.

The original installer digest was captured from 363 installed files.
Phase 1 later added six Python proof files to the bundled inputs. A
fresh archive of both the Phase 1 checkout and the candidate therefore
installed 369 files, yielding the same test failure on both revisions.
The harness now requires all six named files at install, update, and
cancelled-uninstall checkpoints and compares their raw bytes with the
current package inputs before applying the original 363-file digest.
The frozen expected JSON was preserved. Dry-run and completed-uninstall
checks still compare the entire observed manifest.

The other CLI failure was the legacy ZIP success case. Windows PowerShell
selected the host-provided Archive script module through its inherited
module path, and the existing execution policy blocked that module from
loading. With only the signed stock Windows Archive module selected for the
test subprocess, all three legacy ZIP tests passed on each revision.
The Windows policy and production extraction code were left as they were.

[Final behavior proof](refactor-report.md#verification-and-gate-caveats)

## Before and after

Ran the original `benchmark.py` with `--samples 5 --label phase-4`,
the freshly built CLI, and the compiled gallery CSV parser. Machine and
runtime metadata matched Phase 1. Windows 10 build 19045, Intel Core
i7-6700HQ, four cores and eight logical CPUs, 15.94 GB RAM,
Python 3.13.18, and Node 24.22.3. Each operation had one warm-up and five
timed trials. Traced Python allocation used three separate trials.
Cold times include process startup. No other milestone job was running.
Ranges below show the observed minimum and maximum.

### Runtime

| Workload | Phase 1 median [range], ms | Phase 4 median [range], ms | Median change |
| --- | ---: | ---: | ---: |
| Cold search CLI | 218.873 [206.816–223.689] | 257.568 [250.314–281.521] | +17.68% |
| Warm ranking batch | 11.540 [10.185–12.021] | 5.627 [4.138–7.255] | -51.24% |
| Warm design token generation | 35.386 [30.973–39.641] | 12.467 [10.457–14.169] | -64.77% |
| Fieldwork operations export | 193.769 [178.912–221.842] | 114.143 [112.246–115.017] | -41.09% |
| Compiled installer dry run | 306.000 [250.584–319.425] | 239.689 [222.457–341.928] | -21.67% |
| Cold gallery CSV parsing | 204.694 [128.127–324.151] | 96.159 [82.609–110.509] | -53.02% |

### Peak traced Python allocations

| Workload | Phase 1 median [range], bytes | Phase 4 median [range], bytes | Median change |
| --- | ---: | ---: | ---: |
| Warm ranking batch | 241,845 [241,360–278,733] | 199,411 [199,411–199,467] | -17.55% |
| Warm design token generation | 876,284 [876,124–876,348] | 409,110 [409,110–409,127] | -53.31% |
| Fieldwork operations export | 8,409,345 [8,409,243–8,409,401] | 8,409,345 [8,409,189–8,409,345] | 0.00% |

[Retained benchmark samples](refactor-report.md#retained-samples)

### Relevance

The gate passed in both phases. Every result for all 90 cases, sample counts,
and the complete split metrics match exactly. The runtime checksum was the
only changed report field. Calibration still has zero typo cases.

| Metric | All, both phases | Calibration, both phases | Held out, both phases |
| --- | ---: | ---: | ---: |
| Precision at 1 | 0.815789 | 0.897436 | 0.729730 |
| Precision at 3 | 0.381579 | 0.401709 | 0.360360 |
| MRR at 3 | 0.868421 | 0.931624 | 0.801802 |
| nDCG at 3 | 0.859592 | 0.918252 | 0.797762 |
| Negative abstention | 0.980392 | 1.000000 | 0.960784 |
| Routing accuracy | 1.000000 | 1.000000 | 1.000000 |
| Typo recovery at 3 | 1.000000 | 0.000000 | 1.000000 |
| Design-system coherence | 1.000000 | 1.000000 | 1.000000 |

| Samples | All, both phases | Calibration, both phases | Held out, both phases |
| --- | ---: | ---: | ---: |
| Cases | 90 | 46 | 44 |
| Retrieval | 76 | 39 | 37 |
| Negative checks | 204 | 102 | 102 |
| Routing | 8 | 5 | 3 |
| Typo | 5 | 0 | 5 |
| Design system | 8 | 4 | 4 |

[Final relevance comparison](refactor-report.md#before-and-after)

## Regression review

Cold search was the sole median above its original maximum. The historical
comparison rose from 218.873 to 257.568 ms. In the same-session control,
the original revision itself reached 259.840 ms, and the candidate reached
262.910 ms, a separation of about 1.2% between medians. In 18 alternating
pairs the candidate took longer in 14, with a median paired difference of
+5.600 ms across equal-depth source archives. The command emitted exactly
the same JSON on both revisions.

The control accounts for most of the historical cold-search difference.
It leaves a small possible startup cost. Seven additional alternating
profiles per revision measured the search call at 51.309 → 46.836 ms, the
core import at 36.583 → 37.517 ms, and the design import at
56.969 → 57.645 ms. Inclusive import timings overlap and profiler overhead
differs from the wall-time run. The profiles show no slower scoring path
and do not isolate the remaining startup difference. The cold result stays
flagged for review. The compiled installer had one sample above its old
maximum even though its median fell. The gallery parser is unchanged, so its
cold wall-time change also reflects between-session variation.

[Retained cold-search pairs](refactor-report.md#retained-samples)
