# Phase 3 preserving rework

Milestone **m943717d3**. Follow the [ranked Phase 2 audit](phase-2.md). The [Phase 1 expected outputs](phase-1.md) stay frozen. Evidence is under the ignored milestone test-evidence directory.

## P2-P01

Completed. Bounded reuse applies to pure identity tokens while every lookup reads the current snapshot. Eleven taxonomy and frozen search tests passed. The relevance report matched Phase 1 across all cases and metrics. Its runtime fingerprint alone changed. The real installer fixture retained its original expected manifest and separately asserts exact byte copying for the two changed package inputs before projecting their original digests. The candidate installer passed that contract. A seven-sample alternating microbenchmark of 84 warm lookups measured a median of 1,213.18 ms before and 50.09 ms after, with disjoint spreads. This measures the hot path only. Scoped sync ran in a disposable tree because live write sync would remove catalog photos. The live read-only check passed.

## P2-P02

Completed. The dashboard reuses the existing field walker and scans image-source paths once. The paginated API remains available as captured. Field, shared override, and dashboard tests passed. A 650-node mixed fixture returned the same 500 fields in the same order with one image-source scan, and the frozen dashboard case matched exactly. Candidate asset sync and the compiled installer copy contract passed.

## P2-P03

Completed. Reuses bounded compiled patterns by exact phrase. Literal punctuation, Unicode boundaries, ordering, and frozen rankings held. The focused tokenizer, routing and search suites and the live mirror check passed. Seven alternating microbenchmark samples each exercised 45 warm routings. before: median=120.65ms, range=112.87..188.66ms. after: median=23.51ms, range=19.79..27.69ms.

## P2-P04

Completed. The audit result is captured once, artifacts use the same always-run step, and the existing final check enforces the captured status under the default success guard. A local Bash harness using the actual workflow blocks passed exit statuses 0, 1 and 2, single invocation, artifact availability, and missing-status behavior. The frozen browser audit and setup contract passed. The hosted workflow itself remains unrun.

## P2-P05

Completed. Both Fieldwork bundles built through the documented Node wrapper into milestone scratch. Store, overview, and catalog entry pages exist. Five focused collection, number, and maintenance regressions passed. The historical report now records what the runtime, HTML, and loopback checks establish. Browser-only and combined category/clear criteria are identified as still open.

## P2-P06

Completed. Corrected the reasoning CSV, mirror ownership, optional Bun/TypeScript fallback, tracked bundle sizing, and stack web-domain example. Community docs tests and agent-guide validation passed. The local web example returned registered results, the bundle-size command listed tracked files, and the installer build passed in the prepared scratch client.

## P2-P07

Completed. Reads still use current file bytes, and each generator receives detached rows. Focused design API, CLI persistence, and catalog tests passed. The A/B probe preserved missing and invalid-file behavior, same-size preserved-mtime refresh, dialect limits, alias precedence and row isolation. Seven alternating samples each measured 35 warm generator initializations. before: median=221.38ms, range=211.09..253.54ms. after: median=48.36ms, range=39.13..60.29ms. The live mirror check passed.

## P2-P08

Completed. The all-platform loops pass the config they already loaded into private plan/install helpers. Public helpers still load their own config, and deduplication and fallback order are preserved. Before/after all-platform CLI output and fixture file digests matched with a missing config, legacy cleanup, skip, and force planning. Compiled installer and dry-run specs passed against the current bundled inputs.

## P2-P09

Completed. The existing Tests job now covers gallery and static preview browser behavior and the stack setup/audit contract. Relevant PR paths are included. The hosted steps reuse the existing locked Playwright installation and Chromium. Representative trigger assertions and all three local browser/setup checks passed using the existing Windows runner and Edge. The hosted Ubuntu workflow remains unrun.

## P2-P10

Completed. Init, update, and uninstall now share the same optional AI validation. The Phase 2 row named platforms in error. The compiled installer passed its original expected CLI and filesystem contract, including invalid selectors on all three commands, accepted arguments, help and command behavior.

## P2-P11

Completed. Uses sets for file membership and retains the sorted union and comparison order. The scratch A/B check matched clean and stale/missing/extra output, with a CRLF versus LF fixture. The live mirror check and the frozen asset/release writer slice passed.

## P2-P12

Completed. Removed the unreferenced private helper. The frozen release/asset writer slice passed. An isolated missing-manifest fixture retained exit 1, the same ENOENT details and the same partial write, accounting for the removed source lines in the diagnostic stack.

## P2-P13

Completed. A bounded cache reuses pure conversions for ordinary hex strings. Non-string inputs retain the original conversion path. The raw light/dark catalog analyses and the frozen palette output matched. Palette and installer tests and the live mirror check passed. Nine alternating samples each exercised 64 palette analyses. before: median=68.76ms, range=65.10..79.82ms. after: median=65.18ms, range=54.41..78.36ms.

## P2-P14

Deferred. The staged scan reopens the actual files after authored JSON is written. It validates paths, aggregate size, and the effective file set after possible brand profile changes. Carrying forward source digests would skip those checks. The duplicate reads are measured, but the elapsed gain and integrity parity under concurrent modification are unproved. Revisit only with a focused profile plus size, path, staged modification and rollback proof.

## P2-P15

Deferred. The tests, smoke, and sync workflows overlap in some commands and have different triggers and packaging coverage. Removing a step needs failure-parity fixtures and a map of required hosted status contexts. Local runs establish neither. The workflow boundaries stay as captured.

## Phase 3 exit

All 15 findings have a disposition. P2-P01 through P2-P13 were implemented and committed individually. P2-P14 and P2-P15 have documentation-only disposition commits. The behavior-changing proposal list remains in the Phase 2 audit. No test run was paused and no test debt was added.

The palette microbenchmark ranges overlap. Its median is indicative, and the measured decrease in repeated conversion calls is the direct evidence for that change. Other timings recorded here are per-finding microbenchmarks. Use the Phase 1 conditions for the full before-and-after table in Phase 4.

The full gates and final benchmark remain pending. Recreate the isolated Node clients from the final revision before running the frozen suite. The installer expected JSON remains byte-identical to Phase 1. The probe explicitly checks every listed changed package input against the current bundled bytes before comparing the original tree digest.
