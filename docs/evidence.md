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
| Revision | `7048f0f` (gates and measurements), 2026-11-30 |
| Operating system | Windows 10 Home, build 19045.6466 |
| Python | CPython 3.13.18; pytest 9.2.0 in the local `.venv` |
| Node | v24.22.3, first on `PATH`. No npm and no `node_modules`, so the Node gates did not run (row N1). |
| Shell | Git Bash 4.4.23 |
| Raw logs | [docs/evidence/wrap-up-2026-11-30/gates/](evidence/wrap-up-2026-11-30/gates/), one log per check, with `env.txt` and `status.txt` |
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
```

## 1. Gates on the pull request branch

| ID | Claim | Number | How measured | Raw data | Label |
| --- | --- | --- | --- | --- | --- |
| G1 | The canonical Python suite passes | 535 tests ran: 534 passed, 1 skipped, 0 failed | `unittest discover -p "test_*.py"` | [full-canonical.txt](evidence/wrap-up-2026-11-30/gates/full-canonical.txt) | Fresh |
| G2 | The mirrored skill suites pass | 695 passed, 1 skipped, 9,988 subtests passed | `pytest .claude/skills` | [skill-pytest.txt](evidence/wrap-up-2026-11-30/gates/skill-pytest.txt) | Fresh |
| G3 | The frozen Python baselines hold | 12 of 12 tests pass | `unittest discover -p "test_refactor_*_baseline.py"` | [frozen-baselines.txt](evidence/wrap-up-2026-11-30/gates/frozen-baselines.txt) | Fresh |
| G4 | The search core tests pass | 55 of 55 | `unittest discover -p "test_core*.py"` | [test-core.txt](evidence/wrap-up-2026-11-30/gates/test-core.txt) | Fresh |
| G5 | The module layer rule holds | 5 layers, 2 allowed lazy exceptions, no violation | `test_module_layers.py`, inside G1 | G1 log | Fresh |
| G6 | The data validators pass | 36 runtime CSV files; 12 domain files, 23 stack files and `ui-reasoning.csv`; 26 platforms and 3 locked examples; catalog summary current | the four validator commands | [validate-csv.txt](evidence/wrap-up-2026-11-30/gates/validate-csv.txt), [validate-data.txt](evidence/wrap-up-2026-11-30/gates/validate-data.txt), [agent-guide.txt](evidence/wrap-up-2026-11-30/gates/agent-guide.txt), [catalog-summary.txt](evidence/wrap-up-2026-11-30/gates/catalog-summary.txt) | Fresh |
| G7 | Every domain and stack answers a smoke query | 12 of 12 domains, 23 of 23 stacks | `smoke-domains.sh`, `smoke-stacks.sh` | [smoke-domains.txt](evidence/wrap-up-2026-11-30/gates/smoke-domains.txt), [smoke-stacks.txt](evidence/wrap-up-2026-11-30/gates/smoke-stacks.txt) | Fresh |
| G8 | The mirrors match their sources | in sync | `sync-assets.mjs --check` | [asset-sync.txt](evidence/wrap-up-2026-11-30/gates/asset-sync.txt) | Fresh |
| G9 | The release version updater works | 14 of 14 Node tests | `node --test` | [release-version.txt](evidence/wrap-up-2026-11-30/gates/release-version.txt) | Fresh |
| G10 | The community docs test passes | 1 of 1 | `unittest -v test_community_docs.py`. Calling the file directly with `python` runs no test at all, so an empty run proves nothing. | [community-docs.txt](evidence/wrap-up-2026-11-30/gates/community-docs.txt) | Fresh |
| G11 | The fast checks take about a minute | 75 s for the 13 checks before the two full suites (the fast list in `CLAUDE.md` is a subset); the full suites took 218 s (G1) and 237 s (G2) | whole seconds per check | [status.txt](evidence/wrap-up-2026-11-30/gates/status.txt) | Fresh |
| N1 | Node gates: CLI type check, CLI build, CLI Playwright suite with the frozen installer baseline, gallery tests and build, gallery and stack browser baselines | not run | They need `npm ci` in `cli/` and `gallery/` (decision D9). `8dcc92c` added a platform, so the frozen CLI installer baseline is expected to move. | none | Not verified |
| N2 | Hosted CI (Ubuntu, Node 20) | never run for this branch | Nothing has been pushed. | none | Not verified |

## 2. Search quality

| ID | Claim | Number | How measured | Raw data | Label |
| --- | --- | --- | --- | --- | --- |
| R1 | The relevance gate passes on 92 graded cases | all cases: precision at 1 0.8205, precision at 3 0.3932, MRR at 3 0.8761, nDCG at 3 0.8659, negative abstention 0.9810, routing accuracy 1.0, typo recovery at 3 1.0, design-system coherence 1.0 | `python scripts/evaluate-relevance.py` | [relevance.txt](evidence/wrap-up-2026-11-30/gates/relevance.txt), [measurements.json](evidence/wrap-up-2026-11-30/measurements.json) | Fresh |
| R2 | The held-out split | precision at 1 0.7368, MRR at 3 0.8158, nDCG at 3 0.8086, abstention 0.9619, routing 1.0, typo 1.0, coherence 1.0 | same | same | Fresh |
| R3 | No relevance floor was lowered | all 24 floors are identical at `aa172c0` (the branch before the merges), `968fb31` (upstream) and `7048f0f` | compare every `floor` value in `relevance-thresholds.json` at the three revisions with `git show` | `src/ui-ux-pro-max/scripts/tests/fixtures/relevance-thresholds.json` | Fresh |
| R4 | The proposed final targets | 5 of 7 met. Not met: MRR at 3 (0.876, target 0.88) and nDCG at 3 (0.866, target 0.92). | R1 against `proposedFinalTargets` in the thresholds file | same | Fresh |
| R5 | Relevance at the milestone reference | 90 cases; precision at 1 0.815789, MRR at 3 0.868421, nDCG at 3 0.859592, abstention 0.980392 | `evaluate-relevance.py` at `b5139a6` and `fe41414`, 2026-11-29 | [refactor-report.md](milestones/m943717d3/refactor-report.md), "Before and after" | Historical |

R1 and R5 differ because upstream added two graded cases for the new
`pyside6-qss` stack and changed the oracle (merge `c4be48c`).

## 3. Behavior preservation

| ID | Claim | Number | How measured | Raw data | Label |
| --- | --- | --- | --- | --- | --- |
| B1 | The first upstream merge kept the branch's files | Of 627 files that only the branch changed, all are identical after the merge except 9: the search and pipeline baselines and the search baseline test, in the source and both mirrors. All 118 files that only upstream changed are identical. 26 files changed on both sides were resolved by hand. | `git diff --quiet` per file between each parent and `c4be48c` | Git history | Fresh |
| B2 | Frozen expectations moved only where upstream forced them | `c4be48c`: new `pyside6-qss` stack (search key, error text, 35 to 36 CSVs, 22 to 23 stacks twice, relevance fixture), 3 new `motion.csv` rows, new `lang` and `direction` keys, both relevance fingerprints. `90ef2b8`: 25 to 26 platforms. | commit messages checked against the diffs; G3 passes | [architecture.md](architecture.md), "Expectations that moved with the upstream merge" | Fresh |
| B3 | The track merges dropped nothing | all 9 files of track A and all 21 files of track B are identical in their merges `ab28188` and `a64365b` | `git diff --quiet` per file | Git history | Fresh |
| B4 | Behavior changes after the milestone closed are unratified | 13 proposals (P2-C01 to C13) and `aa172c0`. The changes users can notice: C04 (CIP renderer exits 1 on failure), C08 (`--domain` with `--stack` or `--design-system` exits 2; unknown domain raises `ValueError`), C11 (installs no longer contain `tests/`), C12 (3 tracked coverage files deleted). | commit history | [decisions.md](decisions.md), D2 | Fresh |

## 4. Size of the template and site system

| ID | Claim | Number | How measured | Raw data | Label |
| --- | --- | --- | --- | --- | --- |
| S1 | Templates | 201 templates in 33 families. The eight software-delivery families hold 51 of them: 50 Fieldwork templates and the Product Delivery Catalog. | `render_page.py --list --json` | [measurements.json](evidence/wrap-up-2026-11-30/measurements.json) | Fresh |
| S2 | Modules | 113 top-level Python modules in `src/ui-ux-pro-max/scripts/`, 82 of them `template_*`. Upstream has 6. | file count | same | Fresh |
| S3 | Coupling | 298 import statements between the modules; 41 distinct private names imported across modules, in 30 statements | `ast` walk over the top-level modules, function-level imports included | [measurements.json](evidence/wrap-up-2026-11-30/measurements.json) | Fresh |
| S4 | Interface languages with bundled labels | 10: en, fa, ar, he, zh, ja, hi, de, es, fr | `template_locale.UI_LANGUAGES` | same | Fresh |
| S5 | Catalog photographs | 12 JPEGs, 2,032,946 bytes | `git ls-tree -l` on `template_media/` | Git | Fresh |
| S6 | Platforms the installer supports | 26 platform configs | file count; G6 | same | Fresh |
| S7 | What the template system adds to every install | 131 more runtime files (46 to 177) and 3,620,584 more bytes (3.45 MiB, about 3.6 MB) in `cli/assets/data` and `cli/assets/scripts` without `tests/`, compared with `origin/main` | `git ls-tree -l` at both revisions | same | Fresh |
| S8 | Size of the pull request against `origin/main` | 61 commits; 670 files changed, 156,145 insertions, 943 deletions (at `7048f0f`, before the cleanup) | `git rev-list --count`, `git diff --shortstat` | same | Fresh |

## 5. Catalog counts in README and SKILL.md

README and `.claude/skills/ui-ux-pro-max/SKILL.md` state these counts. Most are
upstream's; the fork did not change them.

| ID | Claim | Number | How measured | Raw data | Label |
| --- | --- | --- | --- | --- | --- |
| C1 | Catalog counts | 80 searchable styles (51 active, 29 supplemental, 9 deprecated, 89 total); 194 products, palettes and reasoning profiles; 74 font pairings; 1,934 Google Fonts; 105 curated icons; 1,512 upstream Phosphor icons; 141 UX guidelines; 20 motion presets; 25 chart types; 23 stacks; 1,346 stack guidelines | `generate-catalog-summary.py --check` regenerates the counts and compares them with the committed file | `src/ui-ux-pro-max/data/catalog-summary.json` | Fresh |
| C2 | Landing patterns | 34 | rows in `landing.csv` | [measurements.json](evidence/wrap-up-2026-11-30/measurements.json) | Fresh |
| C3 | The design-system generator searches 5 domains | 5: product, style, color, landing, typography. README calls them "parallel"; the code runs them one after another. | `SEARCH_CONFIG` in `design_system.py` | source | Fresh |
| C4 | README says 22 stacks (lines 199 and 244); SKILL.md's stack list has 22 names | 23 stacks exist. Both texts come from upstream (decision D10). | C1, G6 | same | Fresh |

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
| M2 | Frozen behavior tests at the candidate | 18 of 18 (12 Python, 6 Node and browser) at `fe41414` | unittest and `run-node-baselines.ps1` | [phase-4.md](milestones/m943717d3/phase-4.md); no log kept | Historical |
| M3 | Full gates at `fbbb125` | `verify:data`: 506 canonical tests passed, 1 skipped; mirrored suites 650 passed, 1 skipped, 9,938 subtests; CLI build and type check passed; CLI Playwright 57 of 57 (Playwright 1.61.1, Edge 158.0.4370.45) | Windows 10 19045, Python 3.13.18, Node 24.22.3 | [evidence/follow-up/logs/](milestones/m943717d3/evidence/follow-up/logs/) | Historical |
| M4 | Speed: medians of 5 timed trials after 1 warm-up | warm ranking batch 11.540 to 5.627 ms (-51.24%); warm design tokens 35.386 to 12.467 ms (-64.77%); Fieldwork operations export 193.769 to 114.143 ms (-41.09%); compiled installer dry run 306.000 to 239.689 ms (-21.67%); cold gallery CSV parser 204.694 to 96.159 ms (-53.02%, unchanged code, so session noise); cold search CLI 218.873 to 257.568 ms (+17.68%, see M5) | [benchmark.py](milestones/m943717d3/benchmark.py) on an Intel i7-6700HQ, 4 cores, 15.94 GB RAM | raw samples in refactor-report.md; `benchmark.py` cannot run now because the `.temp/m943717d3` clients it needs are gone | Historical |
| M5 | The cold-search slowdown did not reproduce | 64 alternating pairs: +0.69% between medians; 96-pair replication: -0.11%; pooled 160 pairs: +0.29%, paired median +1.51 ms, 95% block-bootstrap interval [+0.05, +4.96] ms | `cold-control.py`, fresh Python process per sample, 20,000 bootstrap draws | [cold-search-results.json](milestones/m943717d3/evidence/follow-up/cold-search-results.json), [replication](milestones/m943717d3/evidence/follow-up/replication/cold-search-results.json), [pooled](milestones/m943717d3/evidence/follow-up/cold-search-pooled.json) | Historical |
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
| T7 | Test suite growth | canonical suite 449 (+1 skipped) on 2026-11-28, 494 at the motion work, 506 at `fbbb125`, 512 on 2026-11-30 before the merge, 534 now (G1) | the documents above and G1 | as above | Historical, G1 fresh |

## 9. Search data overhaul (August 2026)

| ID | Claim | Number | Source document | Raw data | Label |
| --- | --- | --- | --- | --- | --- |
| J1 | Search data overhaul | 9 phases; 192 products and 161 reasoning rows at the start (now 194 and 194, C1); 589 rows refreshed; relevance and test counts per journal | [docs/journals/](journals/) | none cited | Not verified |

## 10. Numbers that disagree

| ID | Where | Disagreement | Current value | Action |
| --- | --- | --- | --- | --- |
| X1 | README lines 199 and 244; SKILL.md stack list | 22 stacks | 23 (C1) | Upstream text, decision D10 |
| X2 | `docs/templates/pages.md` | said 200 templates | 201 (S1) | Fixed in the wrap-up |
| X3 | `docs/templates/localization-and-branding.md` | listed 8 label languages | 10 (S4) | Fixed in the wrap-up |
| X4 | `docs/architecture.md` | said 20 private cross-module imports | 41 names in 30 statements (S3) | Fixed in the wrap-up |
| X5 | `template-catalog-redesign.md` | six sample photographs | 12 (S5); the record is undated | Historical record, see `docs/roadmap.md` |
| X6 | `template-completion-plan.md` and `template-catalog-redesign.md` | two different splits of the 201 templates (69/76/56 by review lane, 26/48/62/65 by redesign group) | both are groupings, not counts of the same thing | none |
| X7 | `phase-0.md` and `phase-2.md` | 35 and 34 runtime CSVs | 36 now (G6); the two records counted different scopes | Historical records |
| X8 | journals of 2026-08-13 | relevance "held" at two different value sets on the same day | R1 now | Historical records |
| X9 | `shadcn-html-adoption-plan.md` and `template-validation-findings.md` | the plan says all three findings were fixed and browser-checked; the findings file still has three open regression criteria | the fixes exist; the three automated browser regressions do not | see `docs/roadmap.md` |
| X10 | milestone records | 22 stacks and 25 platforms | 23 and 26 (upstream merges) | Historical records |
