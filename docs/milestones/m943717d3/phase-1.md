# Phase 1 behavior baseline

## Status after closure

*Note added 2026-11-30. The original text below is unchanged.*

- `run-node-baselines.ps1` was removed from the repository on 2026-11-30. It
  needed `.temp/m943717d3/artifacts/node-clients`, which no longer exists. The
  "Node verification runner" link and the two commands below no longer
  resolve; the script remains in Git history, for example at `fbbb125`. To run
  the Node baselines now, use the commands in `.github/workflows/tests.yml`, as
  described under "Test suites" in [architecture.md](../../architecture.md).

**Status** Passed on 2026-11-29.

The source under test is
`b5139a6195c5aeadb79969f59be3c8352fd17c84`. Phase 1 adds tests,
expected results, and measurement records around that implementation.
[Phase 0 record](phase-0.md)

## Expected outputs

| Boundary | Representative inputs and expected outputs |
| --- | --- |
| Search and design | Ranked responses across 12 search domains and 22 stacks, Arabic routing, RTL filtering, abstention, invalid inputs, design defaults and dials, token output, CLI text and JSON, and persisted Markdown, CSS, JSON, and preview HTML |
| Template product | Page and site rendering from authored data, ordered 201-template catalog, exact hashes for 19 files in a two-page branded export, retheming, rejected input, local edit/preview/activation/rollback, MCP stdio, dashboard HTTP, mounted maintenance and recovery, and palette contrast |
| Developer pipelines and subskills | 50 observations across 32 local entry points, including validators, summary and relevance, registry smokes, offline catalog refreshes, asset sync, release manifests, design tokens, brand utilities, and the bundled design and styling commands |
| Installer | Built `uipro` help and version, install and dry-run, update, uninstall, release responses supplied by a fixture, errors, and the normalized 363-file installed tree |
| Gallery and static preview | CSV parsing and filters, actual local Next route with keyboard dialogue and filter states, mobile overflow, missing route, and the shipped standalone preview |
| Website stack | Setup success and optional/required command failures, close-to-production browser audit of a local URL and file, six viewport captures per valid input, and the missing-input exit |

[Search and design test](../../../src/ui-ux-pro-max/scripts/tests/test_refactor_search_baseline.py) ·
[Search and design expected outputs](../../../src/ui-ux-pro-max/scripts/tests/fixtures/refactor-search-baseline.json)

[Template product test](../../../src/ui-ux-pro-max/scripts/tests/test_refactor_site_baseline.py) ·
[Template product expected outputs](../../../src/ui-ux-pro-max/scripts/tests/fixtures/refactor-m943717d3-site.json)

[Pipeline test](../../../src/ui-ux-pro-max/scripts/tests/test_refactor_pipeline_baseline.py) ·
[Pipeline expected outputs](../../../src/ui-ux-pro-max/scripts/tests/fixtures/refactor-pipeline-baseline.json)

[Installer test](../../../cli/tests/e2e/refactor-cli-baseline.spec.ts) ·
[Installer expected outputs](../../../cli/tests/fixtures/refactor-cli-baseline.json) ·
[Gallery parser test](../../../gallery/lib/parseStyles.test.ts) ·
[Gallery browser test](../../../gallery/tests/refactor-browser-baseline.test.mjs) ·
[Gallery browser expected outputs](../../../gallery/tests/refactor-gallery-browser.json) ·
[Stack test](../../../stack/tests/refactor-stack-baseline.test.mjs) ·
[Stack expected outputs](../../../stack/tests/refactor-stack-baseline.json)

The tests keep response ordering, error diagnostics, and exact content where
deterministic. Large files use a SHA-256 digest. Normalization covers
checkout line endings, temporary paths and OS separators, timestamps
explicitly generated for that invocation, loopback transport metadata,
and random identifiers after their shape has been checked. Python argument
errors preserve the exact diagnostic and usage indicator. Ranking floats
use 12 decimal places and palette analysis uses 10 to absorb math-library
differences. Arrays and ranking order remain exact.

## Reproduce the behavior set

Use the project `.venv` and direct temporary files to the milestone before
running Python. The Python suite includes the three new behavior test files.

```powershell
New-Item -ItemType Directory -Force '.temp/m943717d3/tmp' | Out-Null
$env:TEMP = (Resolve-Path '.temp/m943717d3/tmp').Path
$env:TMP = $env:TEMP
$env:TMPDIR = $env:TEMP
$env:PYTHONUTF8 = '1'
$env:PYTHONDONTWRITEBYTECODE = '1'
.venv/Scripts/python.exe -B -m unittest discover -s src/ui-ux-pro-max/scripts/tests -p 'test_refactor_*_baseline.py' -v
```

Prepare the candidate's `cli`, `gallery`, and `stack` packages under
`.temp/m943717d3/artifacts/node-clients/`. Install the locked CLI and gallery
dependencies there with `npm ci`, build the CLI with
`node scripts/build.mjs`, and keep npm's cache under the milestone. The
baseline used npm 11.9.0 with Node 24.22.3. The runner compiles the gallery
test modules and owns the gallery and stack test subprocesses. For Phase 4,
recreate those artifacts from the final candidate before using the runner.

```powershell
./docs/milestones/m943717d3/run-node-baselines.ps1 -Run 1
./docs/milestones/m943717d3/run-node-baselines.ps1 -Run 2
```

[Node verification runner](run-node-baselines.ps1)

## Behavior proof

Each run passed all 18 focused tests. Python passed 12 of 12 in 47.532 s
and 45.635 s. The installer, gallery parser, gallery browser and static
preview, and stack tests passed 6 of 6 in each Node run.
[Final behavior proof](refactor-report.md#verification-and-gate-caveats)

The mutation used a Git archive of the baseline in the milestone workspace.
It replaced the invalid-limit error text in `core.search`. The frozen
ranking test failed once. Restoring the file to its original SHA-256 made the
same test pass. The captures and both verification runs used unchanged
implementation files.

## Performance baseline

Measured on Windows 10 build 19045, Intel Core i7-6700HQ, 4 cores and
8 logical CPUs, 15.94 GB RAM, Python 3.13.18 and Node 24.22.3. Timing ran
alone among milestone jobs. Each fixed workload had one warm-up and five
timed trials. Cold measurements include process startup. Python allocation
peaks were measured on three separate trials with `tracemalloc`.

| Operation | Median ms | Min–max ms | Median allocation peak bytes | Min–max allocation bytes |
| --- | ---: | ---: | ---: | ---: |
| Search CLI, cold | 218.873 | 206.816–223.689 | — | — |
| Three ranking calls, warm | 11.540 | 10.185–12.021 | 241,845 | 241,360–278,733 |
| Generate design tokens, warm | 35.386 | 30.973–39.641 | 876,284 | 876,124–876,348 |
| Export the Fieldwork operations bundle | 193.769 | 178.912–221.842 | 8,409,345 | 8,409,243–8,409,401 |
| Compiled installer dry run | 306.000 | 250.584–319.425 | — | — |
| Gallery CSV parser, cold | 204.694 | 128.127–324.151 | — | — |

```powershell
$clients = '.temp/m943717d3/artifacts/node-clients'
.venv/Scripts/python.exe -B docs/milestones/m943717d3/benchmark.py --samples 5 --cli-dist "$clients/cli/dist/index.js" --gallery-parser "$clients/gallery/.test-dist/lib/parseStyles.js"
```

[Benchmark source](benchmark.py) ·
[Retained timing samples](refactor-report.md#retained-samples)

The relevance evaluator passed its configured thresholds on 90 cases. The
calibration split has no typo cases. Its reported zero for typo recovery is
kept in the table.

| Tracked metric | All cases | Calibration | Held out |
| --- | ---: | ---: | ---: |
| Precision at 1 | 0.815789 | 0.897436 | 0.729730 |
| Precision at 3 | 0.381579 | 0.401709 | 0.360360 |
| MRR at 3 | 0.868421 | 0.931624 | 0.801802 |
| nDCG at 3 | 0.859592 | 0.918252 | 0.797762 |
| Negative abstention | 0.980392 | 1.000000 | 0.960784 |
| Routing accuracy | 1.000000 | 1.000000 | 1.000000 |
| Typo recovery at 3 | 1.000000 | 0.000000 | 1.000000 |
| Design-system coherence | 1.000000 | 1.000000 | 1.000000 |

[Final relevance comparison](refactor-report.md#before-and-after)

## Observed behavior for audit

- The CIP renderer prints a missing-PNG diagnostic and exits zero. The
  expected result includes the exit status and empty output set.
- The icon style-list CLI imports the optional Google SDK before listing
  styles. The expected set includes both the missing-SDK outcome and the
  style list with a fixture import.
- The font refresh requires explicit approval for a family-set change. The
  unapproved fixture returns 2 and leaves both output files absent.

The milestone's full CI and release gates are reserved for Phase 4. The
baseline uses local files, loopback services, or controlled provider
responses. Live provider integration and remote release publication remain
outside the local verification evidence.
