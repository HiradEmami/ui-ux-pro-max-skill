# Evidence

Every number this project states about itself should trace to a row in this
file, and every row traces to its raw data. Rows are ordered by importance:
what the pull request can rely on comes first, older records last.

## How to read a row

| Label | Meaning |
| --- | --- |
| **Fresh** | Rerun on `feat/html-template-platform` during the wrap-up on 2026-11-30. |
| **Historical** | Recorded by earlier work and not rerun. The number is as good as the record that holds it. |
| **Not verified** | Not run on this branch, or no raw data is left to check it against. |
| **Merge 3** | Run on `feat/upstream-merge-96cb393` on 2026-12-23, after the third upstream merge: locally, where only the checks that need no installed dependencies ran, or on the hosted workflows of pull request #3 where the row says so. These rows are in section 12. |
| **PR 5** | Run on `feat/consolidate-main` on 2026-12-23 and 2026-12-24, for the pull request that joins the third merge, the slide search fix and the template visual upgrade. These rows are in section 13. |
| **Starters** | Run on `feat/next` on 2026-12-24, for the starter pages: locally, without `cli/node_modules`, `gallery/node_modules` or `pytest`. These rows are in section 14. |

"Local only" means the raw data sits in `out/`, which Git ignores. It exists
only in the checkout that produced it. The `out/` files that the docs cite are
listed in [out-cited-kept.txt](evidence/wrap-up-2026-11-30/out-cited-kept.txt)
(88 files, about 3.2 MB) and
[out-ledger-kept.txt](evidence/wrap-up-2026-11-30/out-ledger-kept.txt) (606
paths from the fieldwork ledger, about 36 MB). Four cited files were already
gone before the wrap-up; see
[out-cited-missing.txt](evidence/wrap-up-2026-11-30/out-cited-missing.txt).

## Environment of the fresh runs

| Item | Value |
| --- | --- |
| Revision | `9e0b301` (gates and measurements), 2026-11-30, the cleaned tree. Later commits on that branch changed only documents; the third upstream merge (Merge 3 rows) and the template visual upgrade came after it. |
| Operating system | Windows 10 Home, build 19045.6466 |
| Python | CPython 3.13.18; pytest 9.2.0 in the local `.venv` |
| Node | v24.22.3 first on `PATH`; npm 11.9.0; dependencies from `npm ci` in `cli/` and `gallery/` (owner-approved, decision D9); browser tests on installed Edge 158.0.4370.45 through Playwright 1.61.1 |
| Shell | Git Bash 4.4.23 |
| Raw logs | [gates/python/](evidence/wrap-up-2026-11-30/gates/python/) and [gates/node/](evidence/wrap-up-2026-11-30/gates/node/), one log per check, with `env.txt`, `node-env.txt` and `status.txt` |
| Measurements | [measurements.json](evidence/wrap-up-2026-11-30/measurements.json), written by [measure.py](evidence/wrap-up-2026-11-30/measure.py) |

The gate commands, run from the repository root:

```bash
git diff --check origin/main...HEAD
python scripts/validate-csv.py
python src/ui-ux-pro-max/scripts/validate_data.py
python scripts/validate-agent-guide.py
python scripts/generate-catalog-summary.py --check
node cli/scripts/sync-assets.mjs --check
node --test scripts/tests/sync-release-version.test.mjs
python -B -m unittest discover -s src/ui-ux-pro-max/scripts/tests -p "test_core*.py"
python -B -m unittest discover -s src/ui-ux-pro-max/scripts/tests -p "test_refactor_*_baseline.py"
python scripts/evaluate-relevance.py
bash scripts/smoke-domains.sh
bash scripts/smoke-stacks.sh
python -B -m unittest -v scripts/tests/test_community_docs.py
python -B -m unittest discover -s src/ui-ux-pro-max/scripts/tests -p "test_*.py"
.venv/Scripts/python.exe -m pytest .claude/skills -q -p no:cacheprovider --basetemp=<writable folder>
npm --prefix cli run typecheck
npm --prefix cli run build
cd cli && npx playwright test --config=<temporary copy of playwright.config.ts with channel: msedge>
cd gallery && npm test && npm run build
node --test gallery/tests/refactor-browser-baseline.test.mjs   # UIPRO_REFACTOR_GALLERY_ROOT, UIPRO_BASELINE_BROWSER=<msedge.exe>
node --test stack/tests/refactor-stack-baseline.test.mjs       # stack/node_modules linked to cli/node_modules, PW_EXECUTABLE_PATH=<msedge.exe>
```

The Edge config and the `stack/node_modules` link were temporary and are not in the
repository. CI uses Playwright's own Chromium and a symbolic link instead.

## 1. Gates on the pull request branch

| ID | Claim | Number | How measured | Raw data | Label |
| --- | --- | --- | --- | --- | --- |
| G1 | The canonical Python suite passes | 535 tests ran: 534 passed, 1 skipped, 0 failed | `unittest discover -p "test_*.py"` | [full-canonical.txt](evidence/wrap-up-2026-11-30/gates/python/full-canonical.txt) | Fresh |
| G2 | The mirrored skill suites pass | 695 passed, 1 skipped, 9,988 subtests passed | `pytest .claude/skills` | [skill-pytest.txt](evidence/wrap-up-2026-11-30/gates/python/skill-pytest.txt) | Fresh |
| G3 | The frozen Python baselines hold | 12 of 12 tests pass | `unittest discover -p "test_refactor_*_baseline.py"` | [frozen-baselines.txt](evidence/wrap-up-2026-11-30/gates/python/frozen-baselines.txt) | Fresh |
| G4 | The search core tests pass | 55 of 55 | `unittest discover -p "test_core*.py"` | [test-core.txt](evidence/wrap-up-2026-11-30/gates/python/test-core.txt) | Fresh |
| G5 | The module layer rule holds | 5 layers, 2 allowed lazy exceptions, no violation | `test_module_layers.py`, inside G1 | G1 log | Fresh |
| G6 | The data validators pass | 36 runtime CSV files; 12 domain files, 23 stack files and `ui-reasoning.csv`; 26 platforms and 3 locked examples; catalog summary current | the four validator commands | [validate-csv.txt](evidence/wrap-up-2026-11-30/gates/python/validate-csv.txt), [validate-data.txt](evidence/wrap-up-2026-11-30/gates/python/validate-data.txt), [agent-guide.txt](evidence/wrap-up-2026-11-30/gates/python/agent-guide.txt), [catalog-summary.txt](evidence/wrap-up-2026-11-30/gates/python/catalog-summary.txt) | Fresh |
| G7 | Every domain and stack answers a smoke query | 12 of 12 domains, 23 of 23 stacks | `smoke-domains.sh`, `smoke-stacks.sh` | [smoke-domains.txt](evidence/wrap-up-2026-11-30/gates/python/smoke-domains.txt), [smoke-stacks.txt](evidence/wrap-up-2026-11-30/gates/python/smoke-stacks.txt) | Fresh |
| G8 | The mirrors match their sources | in sync | `sync-assets.mjs --check` | [asset-sync.txt](evidence/wrap-up-2026-11-30/gates/python/asset-sync.txt) | Fresh |
| G9 | The release version updater works | 14 of 14 Node tests | `node --test` | [release-version.txt](evidence/wrap-up-2026-11-30/gates/python/release-version.txt) | Fresh |
| G10 | The community docs test passes | 1 of 1 | `unittest -v test_community_docs.py`. Calling the file directly with `python` runs no test at all, so an empty run proves nothing. | [community-docs.txt](evidence/wrap-up-2026-11-30/gates/python/community-docs.txt) | Fresh |
| G11 | The fast checks take about a minute | 74 s for the 13 checks before the two full suites (the fast list in `CLAUDE.md` is a subset); the full suites took 216 s (G1) and 226 s (G2) | whole seconds per check | [status.txt](evidence/wrap-up-2026-11-30/gates/python/status.txt) | Fresh |
| N1 | The CLI type check and build pass | both pass; the build uses the TypeScript fallback because Bun is not installed | `npm --prefix cli run typecheck`, `npm --prefix cli run build` | [cli-typecheck.txt](evidence/wrap-up-2026-11-30/gates/node/cli-typecheck.txt), [cli-build.txt](evidence/wrap-up-2026-11-30/gates/node/cli-build.txt) | Fresh |
| N1a | The CLI end-to-end suite passes, including the frozen installer baseline | 63 of 63 | Playwright 1.61.1 on installed Edge | [cli-playwright.txt](evidence/wrap-up-2026-11-30/gates/node/cli-playwright.txt) | Fresh |
| N1b | The gallery tests and build pass | 16 of 16 tests; the build passes | `npm test`, `npm run build` in `gallery/` | [gallery-test.txt](evidence/wrap-up-2026-11-30/gates/node/gallery-test.txt), [gallery-build.txt](evidence/wrap-up-2026-11-30/gates/node/gallery-build.txt) | Fresh |
| N1c | The gallery and stack browser baselines hold | 2 of 2 and 2 of 2 | `node --test` on Edge | [gallery-browser-baseline.txt](evidence/wrap-up-2026-11-30/gates/node/gallery-browser-baseline.txt), [stack-baseline.txt](evidence/wrap-up-2026-11-30/gates/node/stack-baseline.txt) | Fresh |
| N2 | Hosted CI passes on pull request #1 (Ubuntu, CPython 3.15.2, Node 20.20.2, Playwright's own Chromium) | at `4d7f4a3` all three workflows pass. Tests: release updater 14 of 14; `verify:data` with 36 CSVs, 12 domains, 23 stacks, 26 platforms, 535 canonical tests OK, 12/12 and 23/23 smokes, assets in sync; skill suites 696 passed with 9,988 subtests (the symbolic-link test that Windows skips runs on Linux); CLI Playwright 63 passed; gallery 16 of 16 and build; gallery and stack browser baselines 2 of 2 each. Smoke test data and Check asset sync pass. The first run, at `7a53fbd`, failed in 2 frozen tests that held Windows path separators; `65033d4` fixed them. | GitHub Actions on pull request #1: Tests runs 46499894543 (failed) and 46510168937 (passed), Smoke test data 46510168928, Check asset sync 46510169026 | the Actions logs of those runs (sign-in required) | Fresh |

## 2. Search quality

| ID | Claim | Number | How measured | Raw data | Label |
| --- | --- | --- | --- | --- | --- |
| R1 | The relevance gate passes on 92 graded cases | all cases: precision at 1 0.8205, precision at 3 0.3932, MRR at 3 0.8761, nDCG at 3 0.8659, negative abstention 0.9810, routing accuracy 1.0, typo recovery at 3 1.0, design-system coherence 1.0 | `python scripts/evaluate-relevance.py` | [relevance.txt](evidence/wrap-up-2026-11-30/gates/python/relevance.txt), [measurements.json](evidence/wrap-up-2026-11-30/measurements.json) | Fresh |
| R2 | The held-out split | precision at 1 0.7368, precision at 3 0.3772, MRR at 3 0.8158, nDCG at 3 0.8086, abstention 0.9619, routing 1.0, typo 1.0, coherence 1.0 | same | same | Fresh |
| R3 | No relevance floor was lowered | all 24 floors are identical at `aa172c0` (the branch before the merges), `968fb31` (upstream) and `7048f0f` | compare every `floor` value in `relevance-thresholds.json` at the three revisions with `git show` | `src/ui-ux-pro-max/scripts/tests/fixtures/relevance-thresholds.json` | Fresh |
| R4 | The proposed final targets | 5 of 7 met. Not met: MRR at 3 (0.876, target 0.88) and nDCG at 3 (0.866, target 0.92). | R1 against `proposedFinalTargets` in the thresholds file | same | Fresh |
| R6 | The floors and proposed final targets the gate compares against (all cases) | floors: precision at 1 0.7632, precision at 3 0.3816, MRR at 3 0.8355, nDCG at 3 0.8366, negative abstention 0.9118, routing accuracy 0.875, typo recovery at 3 1.0, design-system coherence 0.7188; targets: precision at 1 0.80, MRR at 3 0.88, nDCG at 3 0.92, negative abstention 0.95, routing accuracy 0.93, typo recovery at 3 0.85, design-system coherence 0.90 (no target for precision at 3) | values in the thresholds file, rounded to four places | `src/ui-ux-pro-max/scripts/tests/fixtures/relevance-thresholds.json` | Fresh |
| R5 | Relevance at the milestone reference | 90 cases; precision at 1 0.815789, MRR at 3 0.868421, nDCG at 3 0.859592, abstention 0.980392 | `evaluate-relevance.py` at `b5139a6` and `fe41414`, 2026-11-29 | [refactor-report.md](milestones/m943717d3/refactor-report.md), "Before and after" | Historical |

R1 and R5 differ because upstream added two graded cases for the new
`pyside6-qss` stack and changed the oracle (merge `c4be48c`).

## 3. Behavior preservation

| ID | Claim | Number | How measured | Raw data | Label |
| --- | --- | --- | --- | --- | --- |
| B1 | The first upstream merge kept the branch's files | Of 627 files that only the branch changed, all are identical after the merge except 9: the search and pipeline baselines and the search baseline test, in the source and both mirrors. All 118 files that only upstream changed are identical. 26 files changed on both sides were resolved by hand. | `git diff --quiet` per file between each parent and `c4be48c` | Git history | Fresh |
| B2 | Frozen expectations moved only where upstream forced them | `c4be48c`: new `pyside6-qss` stack (search key, error text, 35 to 36 CSVs, 22 to 23 stacks twice, relevance fixture), 3 new `motion.csv` rows, new `lang` and `direction` keys, both relevance fingerprints. `90ef2b8`: 25 to 26 platforms. | commit messages checked against the diffs; G3 passes | [architecture.md](architecture.md), "Expectations that moved with the upstream merge" | Fresh |
| B3 | The track merges dropped nothing | all 9 files of track A and all 21 files of track B are identical in their merges `ab28188` and `a64365b` | `git diff --quiet` per file | Git history | Fresh |
| B5 | The frozen CLI installer baseline moved only where upstream or a decided change forced it | 276 to 277 installed files and a new hash. A build of `aa172c0` reproduces the old values, builds of `8c03c67` and the branch give the new ones, and the one new installed file is upstream's `data/stacks/pyside6-qss.csv` (`c4be48c`). `minimax` joins the valid `--ai` types (`8dcc92c`). Since `65033d4` the probe normalizes `.cjs` line endings, and a Windows (CRLF) and an LF checkout both give hash `c1d8a7fa…`; the `514c00cd…` recorded in `801581b` held only on Windows. The template visual upgrade of 2026-12-01 moved it on purpose to 287 files and hash `5add58d3…` (10 new theme, decoration and motion modules), and its hardening round the same day to 294 files and hash `4c32ae6d…` (7 new modules: the selector matcher, decoration sets, materials, `--describe` and three material themes; see [architecture.md](architecture.md)). The 294 and `4c32ae6d…` came from the spec's assertion diff on the installed Edge, then the full CLI suite passed, 63 tests. Decision D18 (2026-12-02, every theme's motion default becomes `still`) moved the hash once more to `bddf80de…`, still 294 files. The third upstream merge moved it on its own branch (U11), and pull request #5 joined the two lines and its review fixes at 294 files and hash `1a96c6e9…` (K4). | the frozen probe run against builds of the three revisions, then on a CRLF and an LF checkout | messages of commits `801581b` and `65033d4`; [architecture.md](architecture.md) | Fresh |
| B4 | Behavior changes after the milestone closed are unratified | 13 proposals (P2-C01 to C13) and `aa172c0`. The changes users can notice: C04 (CIP renderer exits 1 on failure), C08 (`--domain` with `--stack` or `--design-system` exits 2; unknown domain raises `ValueError`), C11 (installs no longer contain `tests/`), C12 (3 tracked coverage files deleted). | commit history | [decisions.md](decisions.md), D2 | Fresh |

## 4. Size of the template and site system

| ID | Claim | Number | How measured | Raw data | Label |
| --- | --- | --- | --- | --- | --- |
| S1 | Templates | 201 templates in 33 families, from 8 in the largest family down to 4 in the smallest (`templates_per_family`). The eight software-delivery families hold 51 of them: 50 Fieldwork templates and the Product Delivery Catalog. | `render_page.py --list --json` | [measurements.json](evidence/wrap-up-2026-11-30/measurements.json) | Fresh |
| S2 | Modules | 145 top-level Python modules in `src/ui-ux-pro-max/scripts/`, 114 of them `template_*`, with the starter pages of 2026-12-24 (130 and 99 after the template visual upgrade of 2026-12-01 and its hardening round; 123 and 92 after the upgrade alone; 113 and 82 before it, as measurements.json holds at `9e0b301`). Upstream has 6. | file count | same | Fresh |
| S3 | Coupling | 394 import statements between the modules; 54 distinct private names imported across modules, in 36 statements, with the starter pages of 2026-12-24 (352, 43 and 32 after the consolidation of the same day; 351, 43 and 32 after the hardening round of the template visual upgrade; 321, 43 and 32 after the upgrade alone; 298, 41 and 30 at `9e0b301`) | `ast` walk over the top-level modules, function-level imports included | [measurements.json](evidence/wrap-up-2026-11-30/measurements.json) | Fresh |
| S4 | Interface languages with bundled labels | 10: en, fa, ar, he, zh, ja, hi, de, es, fr | `template_locale.UI_LANGUAGES` | same | Fresh |
| S5 | Catalog photographs | 12 JPEGs, 2,032,946 bytes | `git ls-tree -l` on `template_media/` | Git | Fresh |
| S6 | Platforms the installer supports | 26 platform configs | file count; G6 | same | Fresh |
| S7 | What the template system adds to every install | 148 more runtime files (46 to 194) and 4,335,184 more bytes (4.13 MiB, about 4.3 MB) in `cli/assets/data` and `cli/assets/scripts` without `tests/`, compared with upstream at `96cb393`, after the consolidation of 2026-12-24. It was 131 files and 3,620,584 bytes at `9e0b301`, before the template visual upgrade. | `git ls-tree -l` at both revisions | same | Fresh |
| S8 | Size of the pull request against `origin/main` | 65 commits; 695 files changed, 157,708 insertions, 943 deletions (at `9e0b301`) | `git rev-list --count`, `git diff --shortstat` | [measurements.json](evidence/wrap-up-2026-11-30/measurements.json) | Fresh |

## 5. Catalog counts in README and SKILL.md

README and `.claude/skills/ui-ux-pro-max/SKILL.md` state these counts. Most are
upstream's; the fork did not change them.

| ID | Claim | Number | How measured | Raw data | Label |
| --- | --- | --- | --- | --- | --- |
| C1 | Catalog counts | 80 searchable styles (51 active, 29 supplemental, 9 deprecated, 89 total); 194 products, palettes and reasoning profiles; 74 font pairings; 1,934 Google Fonts; 105 curated icons; 1,512 upstream Phosphor icons; 141 UX guidelines; 20 motion presets; 25 chart types; 23 stacks; 1,355 stack guidelines (1,346 before the third upstream merge, see U4) | `generate-catalog-summary.py --check` regenerates the counts and compares them with the committed file | `src/ui-ux-pro-max/data/catalog-summary.json` | Fresh |
| C2 | Landing patterns | 34 | rows in `landing.csv` | [measurements.json](evidence/wrap-up-2026-11-30/measurements.json) | Fresh |
| C3 | The design-system generator searches 5 domains | 5: product, style, color, landing, typography. README calls them "parallel"; the code runs them one after another. | `SEARCH_CONFIG` in `design_system.py` | source | Fresh |
| C4 | README says 22 stacks (lines 203 and 248); SKILL.md's stack list has 22 names | 23 stacks exist. Both texts come from upstream (decision D10). | C1, G6 | same | Fresh |

## 6. Licence provenance

| ID | Claim | Number | How measured | Raw data | Label |
| --- | --- | --- | --- | --- | --- |
| L1 | No tracked image is a copy of a third-party bundle image | 0 matches between 10,134 bundle images and the 25 tracked images outside the mirrors (SHA-256) | [provenance_check.py](evidence/wrap-up-2026-11-30/provenance_check.py) over the ignored local bundle folder | [provenance-check.json](evidence/wrap-up-2026-11-30/provenance-check.json) | Fresh |
| L2 | No tracked text copies bundle text | Of 150,930 distinct whitespace-normalized lines of 45 or more characters from 8,882 bundle text files, only 2 occur in the 278 tracked text files compared (scripts, projects, preview, docs): both are the standard `<meta name="viewport">` line. | same script | same | Fresh |
| L3 | The cleanup lead's earlier run | 10,103 images against 49 tracked images (mirrors counted), 0 matches; 101,075 lines from 6,403 text files, only the viewport line overlaps; lines of 28 or more characters from Gentelella, New Age and five HTML5 UP themes overlap only on generic CSS | the lead's own scripts | not kept | Historical |
| L4 | The 12 JPEGs are AI-generated | stated in `src/ui-ux-pro-max/scripts/template_media/README.md` | none possible from the repository | none | Not verified (decision D4) |

L1 and L2 count more files than L3 because they include more file types
(`.svg`, `.ico`, `.json`, `.md`, `.txt`). Both runs reach the same conclusion.
Exact-match checks cannot rule out re-typed code or design derivation.

## 7. Refactor milestone m943717d3 (2026-11-29)

| ID | Claim | Number | How measured | Raw data | Label |
| --- | --- | --- | --- | --- | --- |
| M1 | Audit and outcome | 15 behavior-preserving findings: 13 implemented, 2 deferred. 13 behavior-changing proposals, all implemented after closure. | audit and per-finding verification | [phase-2.md](milestones/m943717d3/phase-2.md), [phase-3.md](milestones/m943717d3/phase-3.md), [refactor-report.md](milestones/m943717d3/refactor-report.md) | Historical |
| M2 | Frozen behavior tests at the candidate | 18 of 18 (12 Python, 6 Node and browser) at `fe41414` | unittest and `run-node-baselines.ps1` (removed 2026-11-30) | [phase-4.md](milestones/m943717d3/phase-4.md); no log kept | Historical |
| M3 | Full gates at `fbbb125` | `verify:data`: 506 canonical tests passed, 1 skipped; mirrored suites 650 passed, 1 skipped, 9,938 subtests; CLI build and type check passed; CLI Playwright 57 of 57 (Playwright 1.61.1, Edge 158.0.4370.45) | Windows 10 19045, Python 3.13.18, Node 24.22.3 | [evidence/follow-up/logs/](milestones/m943717d3/evidence/follow-up/logs/) | Historical |
| M4 | Speed: medians of 5 timed trials after 1 warm-up | warm ranking batch 11.540 to 5.627 ms (-51.24%); warm design tokens 35.386 to 12.467 ms (-64.77%); Fieldwork operations export 193.769 to 114.143 ms (-41.09%); compiled installer dry run 306.000 to 239.689 ms (-21.67%); cold gallery CSV parser 204.694 to 96.159 ms (-53.02%, unchanged code, so session noise); cold search CLI 218.873 to 257.568 ms (+17.68%, see M5) | [benchmark.py](milestones/m943717d3/benchmark.py) on an Intel i7-6700HQ, 4 cores, 15.94 GB RAM | raw samples in refactor-report.md; `benchmark.py` cannot run now because the `.temp/m943717d3` clients it needs are gone | Historical |
| M5 | The cold-search slowdown did not reproduce | 64 alternating pairs: +0.69% between medians, paired median +3.19 ms, interval [-0.07, +5.84] ms; 96-pair replication: -0.11%, paired median +0.58 ms, interval [-0.97, +5.44] ms; pooled 160 pairs: +0.29%, paired median +1.51 ms, 95% block-bootstrap interval [+0.05, +4.96] ms | `cold-control.py`, fresh Python process per sample, 20,000 bootstrap draws | [cold-search-results.json](milestones/m943717d3/evidence/follow-up/cold-search-results.json), [replication](milestones/m943717d3/evidence/follow-up/replication/cold-search-results.json), [pooled](milestones/m943717d3/evidence/follow-up/cold-search-pooled.json) | Historical |
| M6 | Memory: traced allocation peaks, 3 trials | warm ranking batch 241,845 to 199,411 bytes (-17.55%); warm design tokens 876,284 to 409,110 bytes (-53.31%); Fieldwork export unchanged | `tracemalloc` in `benchmark.py` | refactor-report.md | Historical |
| M7 | Results of the post-closure proposals | C11: npm package listing 418 to 325 files, 3,424,765 to 3,220,417 packed bytes, 8,914,722 to 7,938,900 unpacked bytes, 93 test files removed; C12: 123,490 bytes of coverage files removed; `aa172c0`: 1,386 of 1,800 split-write requests aborted before the fix, 0 of 1,800 after; after C13: 509 canonical tests + 1 skipped, mirrored 660 + 9,952 subtests, 58 Playwright tests | per-proposal probes | refactor-report.md, sections P2-C01 to P2-C13; no logs kept | Historical |

## 8. Template work before the milestone

The numbers in these documents are kept as written. Each was measured at its
own revision; none was rerun.

| ID | Claim | Number | Source document | Raw data | Label |
| --- | --- | --- | --- | --- | --- |
| T1 | Fieldwork catalog review | 201 template keys, all approved; 1,005 browser cases clean; 0 contrast flags; 18 before-and-after comparisons | ledger summary | [template-catalog-fieldwork-ledger.json](template-catalog-fieldwork-ledger.json) (tracked); screenshots and previews local only (`out-ledger-kept.txt`) | Historical |
| T2 | Catalog redesign | 201 keys (26 commerce, 48 workspaces, 62 marketing, 65 reports); 402 offline Edge cases at 1440×1000 and 390×844; 611 frozen files byte-identical; 201-page export in 2.481 s | [template-catalog-redesign.md](template-catalog-redesign.md) | `out/catalog-redesign/`, local only | Historical |
| T3 | Template completion plan | all 41 work items ticked; per-item unit and browser counts dated 2026-11-28 | [template-completion-plan.md](template-completion-plan.md) | `out/fieldwork-integration/`, local only | Historical |
| T4 | shadcn-inspired defaults | 22 items in 4 phases; per-item tests; CSS byte deltas | [shadcn-html-adoption-plan.md](shadcn-html-adoption-plan.md) | `out/shadcn-review/`, local only | Historical |
| T5 | Motion presets | 100 numbered behaviors in 10 groups; browser checks in standard and reduced motion | [template-motions.md](template-motions.md) | `out/motion-*`, local only | Historical |
| T6 | Validation of 2026-11-28 | 3 defects found and fixed; 3 browser-regression criteria still open | [template-validation-findings.md](template-validation-findings.md) | `out/template-validation-*`, local only | Historical |
| T7 | Test suite growth | canonical suite 449 (+1 skipped) on 2026-11-28, 494 at the motion work, 506 at `fbbb125`, 512 on 2026-11-30 before the merge, 534 at the wrap-up (G1), 601 after the third merge (U1), 1,315 after the consolidation (K1) | the documents above, G1, U1 and K1 | as above | Historical, G1 fresh |

## 9. Search data overhaul (August 2026)

| ID | Claim | Number | Source document | Raw data | Label |
| --- | --- | --- | --- | --- | --- |
| J1 | Search data overhaul | 9 phases; 192 products and 161 reasoning rows at the start (now 194 and 194, C1); 589 rows refreshed; relevance and test counts per journal | [docs/journals/](journals/) | none cited | Not verified |

## 10. History and cleanup

| ID | Claim | Number | How measured | Raw data | Label |
| --- | --- | --- | --- | --- | --- |
| H1 | Commits on the branch ahead of `origin/main` | 65 at `9e0b301`: 38 on 2026-11-29 and 27 on 2026-11-30, 4 of them merges. The third upstream merge has its own branch, `feat/upstream-merge-96cb393`: 75 commits ahead of the fork's `main` (`d577fcf`) at `13e646e`, before its documentation commit. 71 of them are upstream's, 2 are merges (`04d6516` and `13e646e`, which brings in the fork's `main`) and 2 are follow-ups (`54c57d4`, `4defa47`). | `git log origin/main..HEAD`; `git rev-list --merges --count` | `history_commits`, `history_commits_per_day` in [measurements.json](evidence/wrap-up-2026-11-30/measurements.json); for the third merge, row U9 | Fresh; the third merge: Merge 3 |
| H2 | The history in phases | 11 phases, from the template checkpoint (1 commit, 565 files, 136,349 lines added) to the wrap-up, with commits, merges, times and lines for each | `git diff --numstat` of each commit against its first parent; the phases are explicit commit lists in [measure.py](evidence/wrap-up-2026-11-30/measure.py) | `history_phases` in measurements.json | Fresh |
| H3 | Upstream commits merged | 21: 20 in `c4be48c` and 1 in `90ef2b8`. The third merge `04d6516` (2026-12-23) adds 71, up to `96cb393`, which makes 92. | `git log 6ec2bb5..origin/main`; for the third merge `git rev-list --count 8dcc92c..96cb393` | `history_upstream_commits_merged`; for the third merge, row U9 | Fresh; the third merge: Merge 3 |
| H4 | Branches, worktrees and local folders cleaned | 8 branches deleted with `git branch -d`; 3 worktrees removed; `out/` from 546 MB to 40 MB (27,008 files and 484.7 MB removed); `.temp/` (1.7 GB) removed | `du -sh`, file sizes, Git | [cleanup.txt](evidence/wrap-up-2026-11-30/cleanup.txt) | Fresh |
| P1 | Status of every planned item | 112 items in [roadmap.md](roadmap.md): 58 done, 3 in progress, 26 planned, 8 dropped, 17 waiting for an owner decision (recounted 2026-12-02 after D18 was decided), after the template visual upgrade of 2026-12-01 added section 12 (with the motion profiles) and D16 and D17, and its hardening round added 11 rows to section 12 and D18 (100 items after the upgrade alone: 48, 3, 25, 8 and 16; 87 before it: 42, 3, 20, 8 and 14; measurements.json holds the count at `9e0b301`: 39, 4 and 22). Of the 18 owner decisions in [decisions.md](decisions.md), 15 are pending (2 of them applied provisionally), and D9, D11 and D18 are decided. | first status word in the Status column of each roadmap table | `roadmap_status_counts` in measurements.json | Fresh |

## 11. Numbers that disagree

| ID | Where | Disagreement | Current value | Action |
| --- | --- | --- | --- | --- |
| X1 | README lines 203 and 248; SKILL.md stack list | 22 stacks | 23 (C1) | Upstream text, decision D10 |
| X2 | `docs/templates/pages.md` | said 200 templates | 201 (S1) | Fixed in the wrap-up |
| X3 | `docs/templates/localization-and-branding.md` | listed 8 label languages | 10 (S4) | Fixed in the wrap-up |
| X4 | `docs/architecture.md` | said 20 private cross-module imports | 41 names in 30 statements (S3) | Fixed in the wrap-up |
| X5 | `template-catalog-redesign.md` | six sample photographs | 12 (S5); the record is undated | Historical record, see `docs/roadmap.md` |
| X6 | `template-completion-plan.md` and `template-catalog-redesign.md` | two different splits of the 201 templates (69/76/56 by review lane, 26/48/62/65 by redesign group) | both are groupings, not counts of the same thing | none |
| X7 | `phase-0.md` and `phase-2.md` | 35 and 34 runtime CSVs | 36 now (G6); the two records counted different scopes | Historical records |
| X8 | journals of 2026-08-13 | relevance "held" at two different value sets on the same day | R1 now | Historical records |
| X9 | `shadcn-html-adoption-plan.md` and `template-validation-findings.md` | the plan says all three findings were fixed and browser-checked; the findings file still has three open regression criteria | the fixes exist; the three automated browser regressions do not | see `docs/roadmap.md` |
| X10 | milestone records | 22 stacks and 25 platforms | 23 and 26 (upstream merges) | Historical records |

## 12. The third upstream merge (2026-12-23)

Merge `04d6516` on `feat/upstream-merge-96cb393` takes GitHub `main` at
`96cb393` into the fork's `main` at `7b1ed4a`. The local gates ran at
`4defa47`. Later commits on the branch change only documents and, in `24d8aa9`,
the CLI installer fixture. The hosted gates are in rows U10 to U12. The local
environment was Windows
10 build 19045.6466, CPython 3.13.18, Node v24.22.3 first on `PATH` and Git
Bash 4.4.23 ([env.txt](evidence/upstream-merge-2026-12-23/gates/python/env.txt)), with no installed dependencies: no
`cli/node_modules`, no `gallery/node_modules`, no `pytest`. The 15 checks took
101 s for the 14 fast ones and 261 s for the canonical suite
([status.txt](evidence/upstream-merge-2026-12-23/gates/python/status.txt)).

| ID | Claim | Number | How measured | Raw data | Label |
| --- | --- | --- | --- | --- | --- |
| U1 | The canonical Python suite passes after the third merge | 602 tests ran: 601 passed, 1 skipped, 0 failed. It was 535 at the wrap-up (G1); the 67 more come from upstream's 8 new and 6 extended test files. | `unittest discover -p "test_*.py"` | [full-canonical.txt](evidence/upstream-merge-2026-12-23/gates/python/full-canonical.txt) | Merge 3 |
| U2 | The frozen Python baselines hold with the moved expectations | 12 of 12 tests pass | `unittest discover -p "test_refactor_*_baseline.py"` | [frozen-baselines.txt](evidence/upstream-merge-2026-12-23/gates/python/frozen-baselines.txt) | Merge 3 |
| U3 | The search core tests pass | 58 of 58 (55 at G4; upstream added 3) | `unittest discover -p "test_core*.py"` | [test-core.txt](evidence/upstream-merge-2026-12-23/gates/python/test-core.txt) | Merge 3 |
| U4 | The validators, smokes, asset check, release updater and community docs test pass | 36 runtime CSV files; 12 domain files, 23 stack files and `ui-reasoning.csv`; 26 platforms and 3 locked examples; catalog summary current, with 1,355 stack guidelines where C1 has 1,346 (upstream regenerated the summary); 12 of 12 domains and 23 of 23 stacks; mirrors in sync; 14 of 14 Node tests; 1 of 1 | the commands of G6 to G10 | [validate-csv.txt](evidence/upstream-merge-2026-12-23/gates/python/validate-csv.txt), [validate-data.txt](evidence/upstream-merge-2026-12-23/gates/python/validate-data.txt), [agent-guide.txt](evidence/upstream-merge-2026-12-23/gates/python/agent-guide.txt), [catalog-summary.txt](evidence/upstream-merge-2026-12-23/gates/python/catalog-summary.txt), [smoke-domains.txt](evidence/upstream-merge-2026-12-23/gates/python/smoke-domains.txt), [smoke-stacks.txt](evidence/upstream-merge-2026-12-23/gates/python/smoke-stacks.txt), [asset-sync.txt](evidence/upstream-merge-2026-12-23/gates/python/asset-sync.txt), [release-version.txt](evidence/upstream-merge-2026-12-23/gates/python/release-version.txt), [community-docs.txt](evidence/upstream-merge-2026-12-23/gates/python/community-docs.txt) | Merge 3 |
| U5 | Relevance is unchanged by the third merge | the output equals the wrap-up log of R1 and R2 character for character; all 24 floors are identical at `7b1ed4a`, `96cb393` and `4defa47`; only `runtimeFingerprint` was recomputed | `python scripts/evaluate-relevance.py`; `diff` against the wrap-up log; floors compared by `merge_check.py` | [relevance.txt](evidence/upstream-merge-2026-12-23/gates/python/relevance.txt), [merge-check.txt](evidence/upstream-merge-2026-12-23/merge-check.txt) | Merge 3 |
| U6 | Upstream's RTL filter fix (`a1f412b`) works in the merged tree | `search.py "dashboard" --domain style --rtl=full` returns 1 result, `bento-box-grid` | the command with `--json` | [rtl-full.txt](evidence/upstream-merge-2026-12-23/gates/python/rtl-full.txt) | Merge 3 |
| U7 | The third upstream merge kept both sides' files | All 677 files that only the fork changed are identical after the merge, and so are all 156 that only upstream changed. 30 changed on both sides: 14 mirrors, regenerated by `sync-assets.mjs`, and 16 others, of which Git merged 9 without a conflict and 7 were resolved by hand. One of the 16, `stack/scripts/design-audit.mjs`, keeps the fork's content. | blob ids of `8dcc92c`, `7b1ed4a`, `96cb393` and `04d6516` compared per file | [merge-check.txt](evidence/upstream-merge-2026-12-23/merge-check.txt), written by [merge_check.py](evidence/upstream-merge-2026-12-23/merge_check.py) | Merge 3 |
| U8 | Frozen expectations moved only where upstream forced them | search baseline: 6 of 135 entries (12 of 223 values); pipeline baseline: 5 of 53 cases (11 of 297 values); relevance: the runtime fingerprint; site baseline: 0 of 1,108 values. The causes are upstream commits `49ae512`, `b37ebc7`, `b8226e2`, `8b1c526`, `8b5fb8c`, `10228aa`, `0c17f2c`, `80fd422` and `96cb393`. | the same probe run on upstream's own tree at every commit between `8dcc92c` and `96cb393` (probe output not kept); the moved values listed by `merge_check.py` | [merge-check.txt](evidence/upstream-merge-2026-12-23/merge-check.txt); [architecture.md](architecture.md), "Expectations that moved with the third upstream merge" | Merge 3 |
| U9 | Upstream commits in the third merge | 71, none of them a merge commit; 186 files; no new top-level module (113 before and after) | `git rev-list --count 8dcc92c..96cb393`; module files counted by `merge_check.py` | [merge-check.txt](evidence/upstream-merge-2026-12-23/merge-check.txt) | Merge 3 |
| U10 | The hosted gates pass after the third merge, the Node side included | Not run locally: the Node gates and the mirrored skill suites need `npm ci` in `cli/` and `gallery/`, or `pytest`. Hosted at `24d8aa9` (Ubuntu, CPython 3.15.3, Node 20.20.2) all three workflows pass. Tests: release updater 14 of 14; `verify:data` with 36 CSVs, 12 domains, 23 stacks, 26 platforms, 602 canonical tests OK, relevance output identical to the local log of U5, 12/12 and 23/23 smokes, assets in sync; skill suites 920 passed with 14,318 subtests; CLI Playwright 85 of 85; the gallery and stack steps of U12; and upstream's `tarball-smoke` job, which runs `npm ci` and the CLI build, on Ubuntu and on Windows. Smoke test data and Check asset sync pass. The first run, at `89a60d1`, failed in one test, the frozen installer baseline (U11): CLI Playwright 84 passed and 1 failed, and the four steps after it were skipped. | GitHub Actions on pull request #3: Tests runs 51451167174 (failed) and 51453847676 (passed), Smoke test data 51453847454, Check asset sync 51453847446 | the Actions logs of those runs (sign-in required) | Merge 3 |
| U11 | The frozen CLI installer baseline moved only where the merge forced it (since superseded by K4) | The `hash` of `installed`, `updated` and `cancelledFiles` went from `c1d8a7fa…` to `1aaf2ca3…`; the count stays 277 and no other key changed. A model of the probe's manifest, computed from Git objects, gives the old value at `7b1ed4a` and the hosted value at `89a60d1`, and the hosted run on `24d8aa9` passes with the new value (U10). 24 installed files changed at the merge `04d6516`: 22 with exactly upstream's content, and `preview.py` and the rendered rule file with both sides (35 upstream commits in all). 1 more changed at `54c57d4`: `template_brand_profile.py`, the Python 3.9 fix that upstream's test from `b423bd5` required. | the assertion diff of hosted run 51451167174, identical in 3 attempts; `installer_hash.py` | [installer-hash.txt](evidence/upstream-merge-2026-12-23/installer-hash.txt), written by [installer_hash.py](evidence/upstream-merge-2026-12-23/installer_hash.py); [architecture.md](architecture.md), "Expectations that moved with the third upstream merge" | Merge 3 |
| U12 | The gallery and stack gates pass after the third merge, and their frozen baselines did not move | Gallery tests 22 of 22 (16 at N1b) and the build passes; gallery and static preview browser baseline 2 of 2; stack setup and design audit baseline 2 of 2. `gallery/tests/refactor-gallery-browser.json` and `stack/tests/refactor-stack-baseline.json` are unchanged since `7b1ed4a`. Not run locally. | the four steps of the hosted Tests job that the first run had skipped; `git diff` of the two fixtures | Tests run 51453847676 on `24d8aa9` (sign-in required) | Merge 3 |

## 13. The consolidation of `main` (pull request #5, 2026-12-24)

Pull request #5 joins three lines of work: the third upstream merge (pull request #3), the slide search fix (pull request
#4) and the template visual upgrade, which had been finished on 2026-12-02 but not committed. They were merged at
`bc62d2e`. The commits after it are the fixes from a review of the whole pull request and from two checks of those fixes.
The local gates ran on the code of `24ab1ad`; later commits on the branch change only documents and the CLI installer
fixture. The local environment was the one of section 12, again without `cli/node_modules`, `gallery/node_modules` or
`pytest`.

| ID | Claim | Number | How measured | Raw data | Label |
| --- | --- | --- | --- | --- | --- |
| K1 | The canonical Python suite passes | 1,316 tests ran: 1,315 passed, 1 skipped, 0 failed. It was 602 after the third merge (U1); the rest come with the template visual upgrade and the review fixes. | `unittest`, one process per file and shard, four at a time; the sum equals what `unittest discover` finds | [full-canonical.txt](evidence/consolidation-2026-12-24/full-canonical.txt) | PR 5 |
| K2 | The quick gates and the smokes pass | 36 runtime CSV files; 26 platforms and 3 locked examples; catalog summary current; mirrors in sync; 14 of 14 release updater tests; community docs 1 of 1; 12 of 12 domains and 23 of 23 stacks; relevance output unchanged with all 24 floors | the commands of G6 to G10, U4 and U5 | [quick-gates.txt](evidence/consolidation-2026-12-24/quick-gates.txt) | PR 5 |
| K3 | The hosted gates pass on the joined tree | At `bc62d2e`: 1,250 canonical tests, 1,572 mirrored skill tests with 22,138 subtests, CLI Playwright 85 of 85, the gallery and stack steps, and the tarball smoke on Ubuntu and Windows. The result for the last commit is on the pull request. | the Tests, Smoke test data and Check asset sync workflows | Tests run 51470041394 (sign-in required) | PR 5 |
| K4 | The frozen CLI installer baseline is explained | The merge `bc62d2e` joins 277 files with hash `1aaf2ca3…` and 294 files with hash `bddf80de…` into 294 files with hash `e991be67…`; the hosted run of K3 confirmed the modelled value. The review fixes change the content of installed files and move the hash to `1a96c6e9…`, still 294 files. | `installer_hash.py`, which models the installer from Git objects | [installer-hash.txt](evidence/consolidation-2026-12-24/installer-hash.txt) | PR 5 |
| K5 | The review fixes made the search and the page renderer faster, with the same output | Median CPU time: a `google-fonts` search 6,203 to 906 ms, a design system 1,109 to 469 ms, a landing page 2,125 to 1,094 ms, each with identical output. The machine was busy with other work, so read the ratios and not the absolute times. | [search_speed.py](evidence/consolidation-2026-12-24/search_speed.py): 5 runs per tree, `bc62d2e` against `24ab1ad`, alternating | [search-speed.txt](evidence/consolidation-2026-12-24/search-speed.txt) | PR 5 |
| K6 | The focus ring is visible in the four design themes | At least 3:1 against the surface it stands on for all 5,312 focusable elements of 320 pages (4 themes, light and dark, 8 report templates, 5 kinds of section content inside their solid blocks) and all 283 of 35 site pages with their index pages. Without a theme it is lower in several report templates, down to 1:1 on controls inside a solid block; the default look does not change without the owner. | headless Edge over the DevTools protocol, each element focused, contrast of the computed colours | none kept | PR 5 |
| K7 | The selector engine that checks decorations agrees with a second implementation | 17,850 random selectors on random trees, each tried in every hover and focus state: no element missed, 42 selectors matched more than they should, which only makes a check stricter. | a brute-force matcher written by the reviewer | none kept | PR 5 |

## 14. The starter pages (2026-12-24)

The starter pages ([templates/starters.md](templates/starters.md)) follow a design review of the 201 library templates. The checks ran
on the working tree of `feat/next` on top of `a2074ee`.

| ID | Claim | Number | How measured | Raw data | Label |
| --- | --- | --- | --- | --- | --- |
| P1 | The library templates are clean but plain | Mean 2.9 of 5 over 201 templates; 44 keep, 144 improve, 13 rework. Weakest: showing data (2.0) and colour (2.5). One reviewer, one brief per family, Edge on Windows. | A separate review session looked at every template at 1280 px and at contact sheets at 390 px | [design-review.md](evidence/starter-pages-2026-12-24/design-review.md) | Starters |
| P2 | The starter pages score higher on the same scale | 3.78 at the first look (16 kinds), 3.94 for 18 kinds and 3.93 with the 5 variants at the fourth. No page under 3.7. | The same session, nine columns, English pages at 1280 and 390 px and on paper | [starter-review.md](evidence/starter-pages-2026-12-24/starter-review.md) | Starters |
| P3 | A small model finishes a page with one sentence and one short guide | Claude Haiku 5.5, 8 rounds, 40 runs. In rounds 3 to 8 all 30 pages were finished, with 1 to 4 renders. The kind was right at once in 9 of 15 when the tool guessed it (rounds 3 and 4) and in 15 of 15 when the model named it (rounds 5 to 8). One of the 30 had a wrong amount: a quote without its tax, for which the tool had no field then. | One agent per request or two; pages looked at in Edge at 1280 and 390 px; in rounds 5 to 8 the facts compared with the request | [small-model-test.md](evidence/starter-pages-2026-12-24/small-model-test.md) | Starters |
| P4 | The model writes less with the starter pages | 1.1, 3.1 and 1.6 KB against 8.2, 10.9 and 7.7 KB for the same three requests. Too kind a comparison, because it leaves out what the model read and thought; P15 replaces it | File sizes of what the model wrote | [with/](evidence/starter-pages-2026-12-24/with/), [without/](evidence/starter-pages-2026-12-24/without/) | Starters |
| P5 | The kind should be named, not guessed | Kind right: 101 of 198 and 74 of 132 new requests by the word lists; 191 of 198 by Claude Haiku 5.5 with the list of kinds. Language right: 187, 127 and 196. | Two sets of requests written by a model that had not seen the word lists, each run once before the lists were changed. The model wrote the expected kind with each request, so an answer counts as wrong even where another kind would also do | none kept | Starters |
| P6 | Every example is a sound page | 69 examples (18 kinds with 5 variants, in English, Persian and Malay): no note, 27 to 49 KB, no script, no request. No sideways scrolling, cut text or touching labels in 276 views: 320, 390 and 1280 px in light and 1280 px in dark. On paper 13 kinds take one sheet of A4 in all three languages, `report` one or two, and `business`, `explainer`, `product` and `project` two. | `test_template_starter.py`; headless Edge over the DevTools protocol. The script also lists day names that are wider than their column and touch nothing, and one line for screen readers | none kept | Starters |
| P7 | Text is readable in every look | At least 4.5:1 for 24 pairs of text and background and 3:1 for the focus ring, in 12 colour sets and 10 difficult hex colours, light and dark | `test_template_starter.py`, class `LookTests` | the test | Starters |
| P8 | Odd input ends in a page or in a message | 11,925 random contents gave 8,511 pages and 3,414 refusals with a message, no crash and no script in a page (seeds 401 and 402). A reviewer rendered 33,210 pages with injected code; none got through. | a random generator over the section types; the reviewer's own scripts | none kept | Starters |
| P8b | Names and values of a chart stay apart | No two overlap in 40,487 charts on 617 pages at 320, 390, 768 and 1280 px, nor in 948 charts on 60 more pages, nor in 235 charts of these 60 on paper. The smallest gap is 0.4 px, between two long German words at 390 px. In 18 charts a value stands up to 10 px beside its column, inside the margin of the page. | Pages made by script: 9 languages, names of many lengths, 1 to 33 columns, and random charts; the boxes of all labels measured in headless Edge | none kept | Starters |
| P9 | What it holds | 18 kinds, 23 examples in each of 3 languages, 24 section types, 51 drawings, 41 icons, 12 colour sets, 4 type voices, labels in 21 languages | `len()` of the registries | the modules | Starters |
| P10 | The canonical Python suite passes | 1,885 of 1,885 discovered tests, 1 skipped (106 shards, 255 s) | `unittest`, one process per file and shard, four at a time; the sum equals what `unittest discover` finds | [full-canonical.txt](evidence/starter-pages-2026-12-24/full-canonical.txt) | Starters |
| P11 | The quick gates pass | 36 runtime CSV files; 26 platforms and 3 locked examples; catalog summary current; mirrors in sync; 14 of 14 release updater tests; 12 of 12 domains and 23 of 23 stacks; the relevance output is unchanged | the commands of K2 | [quick-gates.txt](evidence/starter-pages-2026-12-24/quick-gates.txt) | Starters |
| P12 | The frozen CLI installer baseline moved only because files were added | 309 files with hash `5f8bb946…`, from 294 files with hash `1a96c6e9…` (K4): 15 new `template_starter*.py` modules, and changed content of `render_page.py` and `template_describe.py`. The hosted checks confirmed the model twice, with `fb960506…` for `b5641d2` and `a3e277df…` for `c503e3a`, before the later repairs and the new design of the printed pages changed twelve of the modules. | `installer_hash.py`, which models the installer from Git objects | [installer-hash.txt](evidence/starter-pages-2026-12-24/installer-hash.txt) | Starters |
| P13 | From notes, a small model writes less and is about as fast (superseded by P15) | The page without the tool was not told to invent nothing, so the two sides had different work. Claude Haiku 5.5, medians, four rounds. 14 held-out requests: 2,416 tokens written against 4,340 for a page without the tool, 21 s against 22 s; passed as in a chat 8,532 against 9,886. 12 more after the repairs: 4,141 against 6,053, 21 s against 25 s, 11,726 against 13,884. The last 12 with normal effort: 4,344 against 5,008, 23 s against 20 s, 11,882 against 11,764; with low effort: 2,430 against 4,434, 18 s against 18 s, 7,940 against 10,628. Where the model sends the file and its answer in one step, the page without the tool passes fewer tokens (4,982, 8,777, 6,558 and 5,519). | The transcripts of 42, 26, 26 and 26 test agents, counted by script, without the fixed instructions of the agent | [short-path-test.md](evidence/starter-pages-2026-12-24/short-path-test.md) | Starters |
| P14 | Blind judges prefer the page made from notes to the one made without the tool (**does not hold with the same rule on both sides**, see P16) | 34 of 50 requests (9 of 14, 8 of 12, 9 of 12, and 8 of 12 with low effort). Look 3.4 against 2.9, 3.8 against 3.3, 3.8 against 3.0 and 3.3 against 3.3 of 5; use 3.1 against 3.1, 3.3 against 3.0, 3.5 against 3.1 and 3.4 against 2.8. It invents less (19 against 55) and leaves out more (69 against 26). The repairs after the last round have not been judged | 19 agents that saw the pages in random order without knowing how they were made | the same file | Starters |
| P15 | With the same rule on both sides a small model writes less with the tool, and passes as much or more | Claude Haiku 5.5, medians of six rounds with 42 new requests: written 2,818 against 3,868, 2,818 against 4,053, 3,019 against 3,664, 2,735 against 3,801, 3,073 against 3,843 and 4,215 against 4,265 tokens; passed as in a chat 8,810 against 8,850, 8,953 against 9,214, 9,522 against 8,472, 9,025 against 8,803, 10,283 against 8,991 and 14,533 against 9,842. Seconds within 2.5 of each other. Where file and answer go out in one step, the page without the tool passed fewer tokens in every round. | The transcripts of the test agents, counted by script, without the fixed instructions of the agent | [short-path-test.md](evidence/starter-pages-2026-12-24/short-path-test.md) | Starters |
| P16 | With the same rule on both sides the judges are divided | The tool got 46 of 116 votes: 11 of 32 in the independent review, 14 of 24 over all kinds, and 21 of 60 for printed and sent pages (4, 4, 3, 4 and 6 of 12; the last two after their new design). Look in the six rounds 3.67 against 3.33, 3.42 against 3.58, 3.33 against 3.58, 3.42 against 3.83, 3.42 against 3.42 and 3.58 against 2.92 of 5. It invents less (11 against 32), leaves out more (39 against 17) and has as many wrong facts (14 against 14). The repairs after the last round have not been judged | Two judges for each request, who saw the pages in random order without knowing how they were made | the same file | Starters |
| P17 | Bills from notes add up | 10 of 10 new bills with discounts, their notes written by Claude Haiku 5.5 after the repair, had the right total. Before it 15 of 21 bills were right, and all six wrong ones had a discount for one line | Totals compared with the request, and 215 bills and price lists of the author's own by script | the same file; `starter-discounts.txt` in the test fixtures | Starters |
