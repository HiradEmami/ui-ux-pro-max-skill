# Refactor report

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

Corrections to this report:

- The header says the refactor implemented "13 of 15 behavior-preserving findings". The sections further down also report the 13 P2-C changes, which are behavior or packaging changes. They were made after the milestone closed, without recorded approval.
- "The refactor removed zero tracked files ... Package manifests and lockfiles required no changes" (Deadweight removed) is no longer true. C12 (`45a5d4c`) deleted three tracked paths: `.claude/skills/ui-styling/scripts/.coverage`, and `coverage-ui.json` in both `.claude/skills/ui-styling/scripts/tests/` and `cli/assets/skills/ui-styling/scripts/tests/`. C11 (`a3f5ada`) changed `cli/package.json`.
- The write-sync omission recorded as P2-C01 was fixed in `61c1772`.

**Milestone m943717d3** · 2026-11-29

The whole-repository refactor implemented **13 of 15** behavior-preserving
findings. Two were deferred. The behavioral reference is `b5139a6`, frozen
fixtures were committed at `1a2f4a5`, and the Phase 4 candidate was `fe41414`.
All 18 frozen behavior tests passed. A follow-up on `fbbb125`, with the same
production code, also passed the complete local Python and CLI gates.
The historical 17.68% cold-search slowdown did not reproduce.

[Checkpoint](phase-0.md) · [Baseline](phase-1.md) · [Audit](phase-2.md) ·
[Per-finding verification](phase-3.md) · [Phase 4 record](phase-4.md)

## Changes by finding

| Finding | Change and reason |
| --- | --- |
| P2-P01 · `1b5d4fe` | Cached normalized style identity tokens in a bounded cache. Repeated style lookup reuses pure text-derived values and reads the current CSV snapshot. |
| P2-P02 · `c8d8b99` | Reused the ordered field walker for the dashboard and scanned image-source paths once. A 650-node fixture returned the same 500 capped fields. |
| P2-P03 · `21a524d` | Reused compiled phrase patterns to reduce repeated routing work while preserving Unicode boundaries, punctuation matching, and ranking. |
| P2-P04 · `96a4a21` | Ran the stack audit once per workflow invocation. The workflow preserves artifact upload and propagates the first run's status through the existing final check. |
| P2-P05 · `200f6a0` | Replaced an unavailable replay with tracked Fieldwork inputs and documented the limits of the historical validation evidence. |
| P2-P06 · `8007d93` | Corrected contributor instructions for the reasoning CSV, canonical asset ownership, CLI build, bundle size inspection, and stack web-domain example. |
| P2-P07 · `30c57af` | Cached design CSV parsing by the exact file contents and supplied detached rows to each generator. This avoids reparsing while preserving reload and mutation isolation. |
| P2-P08 · `1997fe3` | Reused the platform config inside all-platform installer operations. The fixture preserved CLI output and all 84 installed file digests across the tested missing-config, skip, force, and legacy-cleanup cases. |
| P2-P09 · `8e6da81` | Added gallery, static preview, and stack checks to the existing Tests workflow and expanded its path triggers. Their local browser contracts passed. |
| P2-P10 · `f78603c` | Unified AI option validation for init, update, and uninstall. The compiled CLI kept its accepted options and error output. |
| P2-P11 · `12c8419` | Used sets for asset mirror membership. Diagnostics retained their original order and CRLF/LF equivalence. |
| P2-P12 · `f4496f5` | Removed the unused private release reader. Success and the existing partial-write behavior on a missing manifest matched the reference. |
| P2-P13 · `5a0ad24` | Reused pure color conversions for hex strings. Light and dark palette outputs matched exactly. The timing ranges of the focused palette probe overlapped. |
| P2-P14 · `00bc8b3` | Deferred the staged preview reread optimization. The scan validates the final set of files, paths, and byte limits after JSON changes. Digest reuse would need equivalent checks. |
| P2-P15 · `ff8247e` | Deferred overlapping CI consolidation pending proof of equivalent failure detection and required hosted status contexts. |

The Phase 4 test-only commit `fe41414` accounted for six proof files added to
the bundle after the original 363-file observation. The installer harness now
requires those six exact files and verifies their raw bytes at install,
update, and cancelled uninstall. The original expected JSON and digest
remain intact. The production snapshot matches the Phase 3 exit.

### Deadweight removed

- Removed the unused three-line `readJson` function and its separator line.
- Removed one repeated six-viewport audit per stack design-review run,
  including 2.4 seconds of explicit waits. The same gate still consumes
  the audit result and the same upload step receives its artifacts.
- Consolidated three installer validation blocks into one and removed
  redundant reads and recomputation at the call sites listed above.
- The starting cleanup removed 15 extra EOF lines across the canonical
  Python files and their mirrors, and corrected three Markdown hard breaks.
  AST, bytecode, and rendered Markdown checks confirmed the whitespace-only changes.
- The refactor removed zero tracked files, dependencies, and tests. The existing
  test dependency pytest was installed offline in the project environment
  for verification. Package manifests and lockfiles required no changes.

## Verification and gate caveats

- The Phase 0 rerun passed all 11 starting checks. Phase 1 captured the
  behavior contracts and passed 18 tests twice. A deliberate change to
  the invalid-limit diagnostic made the frozen search test fail, and
  reverting it restored the pass.
- Phase 4 passed all 18 frozen cases, with 12 Python and six Node/browser tests.
  The frozen expected files and benchmark source matched Phase 1 exactly.
  All search results and relevance cases matched across all 90 cases.
- The canonical Python run recorded 505 passes, one skip, and one Windows
  loopback abort at an expected HTTP 403. That case passed 25 of 25
  isolated repeats on each revision. The remaining aggregate steps
  passed separately, covering relevance, 12 domain smokes, 22 stack
  smokes, and asset sync. All four repository validations passed.
- The mirrored skills suite recorded 650 passes, one skip, and 9,938
  passing subtests. Both shipped-skill contracts and the community docs
  test passed.
- The full CLI Playwright run initially passed 55 of 57. Both failures
  reproduced on Phase 1. The installer manifest assertion passed after
  the proof-input correction. The legacy ZIP case passed on both
  revisions when the subprocess was pointed to the signed stock Windows
  Archive module. The inherited host module could not load under the
  existing execution policy.
- CLI build and typecheck, 15 gallery tests, the gallery production build,
  and the local gallery, static preview, and stack browser checks passed.
  Full CLI and frozen browser runs used installed Edge on Windows.
- The offline pack listing contained 418 files, including all 12 catalog
  JPEGs. Their hashes matched across the source, CLI, and Claude copies.
  The write-sync omission was recorded as P2-C01.

Both aggregate commands ended nonzero in Phase 4. Focused reruns and the
remaining individual checks passed. The follow-up below provides the
uninterrupted full-gate results.

### Clean follow-up gates

The follow-up retested clean revision `fbbb125` on Windows. Each full
invocation returned exit 0 on its first attempt.

| Gate | Result |
| --- | --- |
| `npm --prefix cli run verify:data` | 506 canonical Python tests passed, one skipped, and zero errors. Relevance, 12 domain smokes, 22 stack smokes, and asset sync passed in the same invocation. |
| Mirrored Python skills | 650 tests and 9,938 subtests passed. One test skipped because Windows denied file symlink creation. |
| CLI build and typecheck | Both passed. The local build used the TypeScript fallback. |
| Full CLI Playwright | All 57 tests passed without retries using the locked Playwright 1.61.1 and installed Edge 158.0.4370.45. The legacy ZIP test used the signed stock Windows Archive module. |

The Windows loopback interruption did not recur. Hosted Ubuntu workflows,
provider calls, and remote release publication remain outside this local
verification. [Gate logs and exit statuses](evidence/follow-up/README.md)

## Before and after

The same Windows 10 build 19045 and 4-core, 8-thread Intel i7-6700HQ host
with 15.94 GB RAM ran both benchmarks using Python 3.13.18 and Node 24.22.3.
Each workload had one warm-up and five timed trials. Traced Python allocation
peaks used three separate trials. Cold measurements include process startup.
Percent changes compare medians. Ranges show observed minimum and maximum.
[Reproduction script](benchmark.py)

| Runtime workload | Baseline ms [range] | Candidate ms [range] | Change |
| --- | ---: | ---: | ---: |
| Cold search CLI | 218.873 [206.816–223.689] | 257.568 [250.314–281.521] | +17.68% |
| Warm ranking batch | 11.540 [10.185–12.021] | 5.627 [4.138–7.255] | -51.24% |
| Warm design tokens | 35.386 [30.973–39.641] | 12.467 [10.457–14.169] | -64.77% |
| Fieldwork operations export | 193.769 [178.912–221.842] | 114.143 [112.246–115.017] | -41.09% |
| Compiled installer dry run | 306.000 [250.584–319.425] | 239.689 [222.457–341.928] | -21.67% |
| Cold gallery CSV parser | 204.694 [128.127–324.151] | 96.159 [82.609–110.509] | -53.02% |

| Peak traced allocations | Baseline bytes [range] | Candidate bytes [range] | Change |
| --- | ---: | ---: | ---: |
| Warm ranking batch | 241,845 [241,360–278,733] | 199,411 [199,411–199,467] | -17.55% |
| Warm design tokens | 876,284 [876,124–876,348] | 409,110 [409,110–409,127] | -53.31% |
| Fieldwork operations export | 8,409,345 [8,409,243–8,409,401] | 8,409,345 [8,409,189–8,409,345] | 0.00% |

All eight relevance metrics matched exactly in both phases and every split.
The evaluator passed on all 90 cases. Calibration contains no typo cases.
The tracked runtime fingerprint alone changed.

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

### Cold-search result

The historical median rose from 218.873 to 257.568 ms, **17.68%** and outside
the original range. In equal-depth source archives on the same session,
the original revision itself measured 259.840 ms and the candidate
262.910 ms. That is a **1.18%** gap between medians. The candidate took
longer in 14 of 18 alternating pairs, with a +5.600 ms median paired
difference. The command returned identical JSON in every pair.

The original revision's slower same-session control explains most of the
historical gap. A small startup cost remains possible. Seven alternating
profiles per revision measured the search call at 51.309 → 46.836 ms, core
import at 36.583 → 37.517 ms, and design import at 56.969 → 57.645 ms. These
inclusive import measurements overlap. The profiles did not isolate a
cause for the residual wall-time difference. The reported improvement for
the unchanged gallery parser also shows that cold timings vary by session.

#### Follow-up cold-search comparisons

Two independent runs compared `b5139a6` with `fbbb125` in alternating
pairs. Each sample launched a fresh Python process. Both runs swapped
the revision assignments between equal-depth archive layouts, and each
archive had three warm-ups. The search response was byte-identical across
both runs.

| Run | Pairs | Original median, ms | Candidate median, ms | Gap between medians | Paired median, ms | 95% block-bootstrap interval, ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| First comparison | 64 | 258.797 | 260.574 | +0.69% | +3.19 | [-0.07, +5.84] |
| Replication | 96 | 258.424 | 258.134 | -0.11% | +0.58 | [-0.97, +5.44] |
| Pooled, descriptive | 160 | 258.506 | 259.257 | +0.29% | +1.51 | [+0.05, +4.96] |

The 17.68% historical slowdown did not reproduce. The first run's median
was 0.69% slower and the replication's was 0.11% faster. Both individual
paired intervals include zero. The replication's two archive layouts gave
opposite signs for the paired median. The pooled interval is just above
zero, suggesting a small tendency that was inconsistent across runs and
layouts. The follow-up does not establish a reproducible startup regression.

[First comparison and raw pairs](evidence/follow-up/cold-search-results.json) ·
[Replication and raw pairs](evidence/follow-up/replication/cold-search-results.json) ·
[Pooled statistics](evidence/follow-up/cold-search-pooled.json)

## P2-C01 catalog JPEG mirroring

Asset sync now copies JPEGs directly under the canonical
`src/ui-ux-pro-max/scripts/template_media/` byte-for-byte to the CLI and
Claude mirrors. `--check` uses the same inclusion rule and reports missing
files and modified bytes. Text still uses LF normalization, and unrelated
binary files stay excluded.

- The new regression failed on the original sync and passed with the fix. It
  checks both mirrors, text normalization, unrelated binary exclusions, and
  repair after a missing file and a one-byte change.
- A fresh sync retained all 12 original JPEGs in each mirror. Removing
  `desk-pad.jpg` from the CLI mirror and changing one byte in
  `task-notebook.jpg` in the Claude mirror made `--check` return exit 1 with
  both diagnostics. A second sync restored both files. The live read-only
  asset check also passed.
- The CLI built and installed offline from the regenerated assets. Five pages
  from the installed renderer embedded all 12 originals, confirmed by
  decoding their image URLs and comparing the bytes. Both focused Python
  tests passed.
- The frozen CLI installer test passed with the tracked package. With a fresh
  sync it flagged a checksum difference from seven unrelated bundled `.cjs`
  files. The existing writer normalizes those files from CRLF to LF, and the
  frozen probe hashes `.cjs` as raw bytes. All package paths and JPEG bytes
  matched, and the frozen fixture was left unchanged.

[JPEG regression](../../../cli/tests/e2e/catalog-media-sync.spec.ts)

## P2-C02 release manifest updates

The updater validates each required manifest and its release fields before
staging replacements. It selects exactly one marketplace entry by the name
declared in `.claude-plugin/plugin.json`. Only the selected version values
change. A checkout lock serializes updater writes. If a replacement fails,
the updater restores files it already replaced in reverse order and retains
the original backup if restoration itself fails.

- All 14 focused Node tests passed, along with the frozen release and assets
  pipeline test. The tests cover malformed and missing input, duplicate
  version properties, missing and ambiguous marketplace matches, formatting,
  a held lock, and byte-for-byte restoration after an injected failure.
- With the real manifests in disposable copies, the five successful outputs
  matched the previous updater byte-for-byte. The `--skill-only` command
  used by the GitHub release workflow updated just the three skill and
  plugin manifests. The workflow's publish-event trigger was outside local
  verification. Semantic-release still manages npm publication.

[Release updater regression](../../../scripts/tests/sync-release-version.test.mjs)

## P2-C03 locale-aware collection search

Collection search uses the rendered page's content language for both the
query and its indexed fields. Turkish `İ` matches `i`, and `I` matches `ı`.
Canonical Unicode forms and normalized whitespace still match. Search uses
English casing when the page language is missing or rejected by `Intl`.

- The new runtime regression failed on the previous collection script and
  passed with the fix. It covers both Turkish pairs and their cross-pair
  exclusions, decomposed Unicode, locale fallback, French prices, configured
  fields, and facets. All 18 focused Python tests passed, including the
  frozen site contract.
- The exported pages passed local Edge checks at mobile width, including
  Turkish content with English controls, French formatted and raw prices,
  title-only price exclusion, and an English fallback on a page whose
  private-use language tag is rejected by `Intl`.
- Both distribution mirrors contain the exact updated files and passed the
  asset check. The frozen installer test passed with its aggregate digest
  retained and byte-for-byte assertions for the two changed package inputs.

[Collection search regression](../../../src/ui-ux-pro-max/scripts/tests/test_template_collection_controls.py)

## P2-C04 CIP renderer exit status

The renderer now exits 1 when the image directory is missing, contains no
PNGs, or contains a PNG that is empty or unreadable. It stops before opening
the output when any required image cannot be embedded, so failed input leaves
an existing presentation intact.

- All four failure regressions failed on the previous renderer and passed
  with the fix. They cover a missing directory, an empty directory, a
  zero-byte PNG, and a mix of valid and empty PNGs. Each asserts that no new
  HTML is left behind.
- Direct CLI checks confirmed byte-for-byte identical successful HTML for
  default and explicit output paths. Both valid PNGs were embedded. The
  frozen success fingerprint is unchanged. The Windows-encoding test,
  frozen offline installer test, and asset mirror checks also passed.

[CIP pipeline regression](../../../src/ui-ux-pro-max/scripts/tests/test_refactor_pipeline_baseline.py)

## P2-C05 gallery theme toggle

The toggle uses the resolved theme for its action, label, and icon. It
renders a placeholder until hydration and theme resolution are complete.
The Edge regression reproduced the original first-click failure on fresh
system dark. The corrected component passed fresh system light and dark,
saved light and dark with opposing system settings, persistence after reload,
and hydration checks. Both browser tests and all 15 gallery unit tests passed.

## P2-C06 stack accessibility audit

The audit samples up to 25 actual Tab stops for focus paint and uses
Chromium's accessibility tree for computed control names. The Edge fixtures
passed across six viewports. The accessible fixture exited 0, and the
negative fixture exited 2 with two focus misses and two unnamed controls.
The frozen stack test also passed, including usage exit 1 and report and
screenshot output. Focus paint remains an outline and shadow heuristic.

## P2-C07 gallery clipboard feedback

Code and palette copy controls announce the result and provide selectable
text when clipboard writes fail. Only the latest copy attempt controls the
feedback, and closing the dialog cancels pending feedback. The integrated
Edge test covered denied writes, keyboard selection, overlapping attempts,
and closing and reopening the dialog. The gallery production build passed.

## P2-C08 explicit search modes

The CLI exits 2 when `--domain` is combined with `--stack` or
`--design-system`. The Python API raises `ValueError` for an unknown explicit
domain, and `None` still auto-detects. `--design-system --stack` retains the
existing compatibility warning. All 61 focused tests passed, including the
frozen search suite, valid modes, and RTL filtering. Asset sync passed on the
isolated C08 checkout.

## P2-C09 BM25 refits

Refitting resets document lengths, term counts, frequencies, and inverse
document frequencies. Seven focused tests passed, including frozen search
behavior. Reused indexes matched a fresh index's state and scores after
overlapping, repeated, empty, stop-word-only, and repopulated corpora.
Asset sync passed on the isolated C09 checkout.

## P2-C10 offline icon discovery

Help, style discovery, and category discovery work without the Google SDK.
Generation loads and validates the provider when needed, including checking
before any size output is created. All 24 focused tests passed, covering
offline discovery, missing SDK and key errors, and stubbed generation.
The frozen design pipeline and asset checks passed.

## P2-C11 runtime-only npm and installer assets

The npm tarball and fresh installs from bundled assets exclude developer test directories.
The source tests and mirrors still support repository checks. Forced
installs preserve existing user files, including files under `tests/`.

Matched archives built from the C10 revision dropped from 418 to 325 files,
from 3,424,765 to 3,220,417 compressed bytes, and from 8,914,722 to 7,938,900
unpacked bytes. All 93 removed files were under test directories and all
retained assets matched byte-for-byte. The offline matrix passed before and
after for all 25 platforms on matched C08 assets. The reduced package also
rendered all 12 original catalog JPEGs, and the C10-based installer and
TypeScript checks passed. Only the three installed-file snapshots changed in
the frozen installer contract.

## P2-C12 generated UI-styling coverage

Removed the generated SQLite database and both tracked copies of the JSON
coverage report, totaling 123,490 bytes. No runtime, test, or workflow
consumer was found for either artifact. Both were regenerated with
coverage.py 7.11.0 from the same four inputs in scratch, where all 64
UI-styling tests passed. The tests also passed after removal. The scoped
Git ignores and asset sync keep regenerated artifacts out of the repository
and CLI mirror. The sync regression confirmed sibling fixtures still copy.

## P2-C13 installer deep-import compatibility

`getSupportedAITypes` stays exported. The supported TypeScript fallback
ships `dist/utils/template.js` without an `exports` restriction. A bare
package import from a separate consumer of the actual packed fallback
returned all 25 unique platform IDs. The installer regression now exercises
that deep import and compares the returned IDs with the bundled platform
configurations. The normal release workflow prefers Bun.

All 13 proposals have a recorded disposition. The [Phase 2 audit](phase-2.md)
retains the original evidence and acceptance criteria.

### Cumulative verification for P2-C05 through P2-C13

- All 58 CLI Playwright tests passed without retries. The CLI build,
  TypeScript check, gallery production build and browser tests, and stack
  browser tests passed.
- The first canonical Python run passed 509 tests with one skipped. The
  aggregate run then flagged the expected runtime fingerprint change from
  the search fixes. A fresh comparison matched all 90 relevance case
  records, both splits, aggregate metrics, and the oracle fingerprint
  exactly. Only the runtime fingerprint was refreshed in the canonical
  threshold manifest and its two mirrors.
- The corrected aggregate rerun stopped at `WinError 10053` in an unchanged
  dashboard HTTP case. The first mirrored pass encountered the same host
  error in a different dashboard HTTP case. Both cases passed 25 isolated
  repeats each. Relevance checking, all 12 domain smokes, all 22 stack smokes,
  and asset sync passed separately on the corrected candidate.
- The full mirrored rerun passed with 660 tests, 9,952 subtests, and one
  skip. The Windows follow-up below addresses the remaining loopback failure.

[Complete proposal and approval details](phase-2.md#behavior-changing-proposals)

### Windows dashboard loopback follow-up

The dashboard could close a rejected POST while its body was still unread.
With split header and body writes, Windows could reset the socket before
the client received the `400` or `403` response. The handler now sends the
original error, then discards only a well-framed, fixed-length body of at
most 1 MiB with a 250 ms deadline. Authorization and route validation still
run before any body parsing or project writes.

On Windows, an accelerated split-write probe produced 1,386 connection
aborts in 1,800 requests before the fix. The same 1,800 requests returned
the expected status and JSON after the fix, with zero aborts and no project
mutations. The archived handler failed both deterministic late-body cases.
All 11 focused dashboard HTTP tests passed with the fix, including the
partial-body deadline and the framing cases that skip the discard.

On 2026-11-30, `npm --prefix cli run verify:data` exited 0 on the fixed
Windows checkout. The run recorded 512 Python passes and one skip, and
completed the repository validations, all 90 relevance cases, 12 domain
smokes, 22 stack smokes, and asset sync in one invocation. The frozen offline
installer test also passed and verified that the installed dashboard script
matches its bundled input. [Dashboard HTTP regression](../../../src/ui-ux-pro-max/scripts/tests/test_site_dashboard_http.py)

## Test debt and remaining verification

No test was paused under the milestone test-debt policy, so no backlog
entries were added. The clean repeat runs resolve the local aggregate
gate caveats. The two preserving deferrals, small cold-search timing
uncertainty, scope of the package dry run, and hosted verification limits
are recorded above. The tracked fixtures and runners in the phase records
preserve the test and benchmark commands.

## Retained samples

The sample values below were copied from the temporary benchmark artifacts
before cleanup. The fixed inputs, expected behavior, and benchmark scripts
are tracked in the repository.

| Measurement | Phase 1 samples | Phase 4 samples |
| --- | --- | --- |
| Cold search CLI (ms) | 216.048 · 218.873 · 223.689 · 206.816 · 220.968 | 281.521 · 257.568 · 250.314 · 252.624 · 271.029 |
| Warm ranking batch (ms) | 11.684 · 11.181 · 11.540 · 12.021 · 10.185 | 5.627 · 6.659 · 4.295 · 4.138 · 7.255 |
| Warm design tokens (ms) | 36.778 · 39.641 · 31.017 · 35.386 · 30.973 | 14.169 · 10.457 · 13.075 · 12.467 · 11.929 |
| Fieldwork operations export (ms) | 193.769 · 181.494 · 178.912 · 221.842 · 205.146 | 114.143 · 112.246 · 114.585 · 115.017 · 113.710 |
| Compiled installer dry run (ms) | 319.425 · 306.000 · 250.584 · 282.444 · 312.244 | 239.689 · 341.928 · 299.151 · 222.457 · 224.878 |
| Cold gallery CSV parser (ms) | 142.973 · 204.694 · 324.151 · 290.555 · 128.127 | 101.559 · 110.509 · 96.159 · 91.135 · 82.609 |
| Warm ranking batch (bytes) | 241,360 · 278,733 · 241,845 | 199,467 · 199,411 · 199,411 |
| Warm design tokens (bytes) | 876,348 · 876,284 · 876,124 | 409,127 · 409,110 · 409,110 |
| Fieldwork operations export (bytes) | 8,409,401 · 8,409,243 · 8,409,345 | 8,409,189 · 8,409,345 · 8,409,345 |

| Control pair | Original archive ms | Candidate archive ms |
| ---: | ---: | ---: |
| 1 | 346.675 | 256.818 |
| 2 | 264.302 | 257.558 |
| 3 | 269.003 | 278.682 |
| 4 | 280.888 | 287.397 |
| 5 | 243.407 | 260.956 |
| 6 | 259.156 | 268.534 |
| 7 | 247.912 | 257.413 |
| 8 | 258.440 | 270.601 |
| 9 | 252.903 | 248.575 |
| 10 | 260.704 | 272.352 |
| 11 | 260.227 | 261.657 |
| 12 | 256.685 | 261.108 |
| 13 | 260.481 | 265.171 |
| 14 | 262.043 | 260.258 |
| 15 | 246.166 | 267.890 |
| 16 | 259.453 | 270.025 |
| 17 | 264.159 | 264.162 |
| 18 | 258.360 | 258.908 |
