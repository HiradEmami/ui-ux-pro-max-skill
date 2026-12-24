# Roadmap

This is the one place that says what is planned. Every item from every plan
source has a status here, checked against the code and against
[evidence.md](evidence.md) on 2026-11-30. Where a plan and the code disagree,
the code wins, and the disagreement is listed at the end with the record that
needs a note.

| Status | Meaning |
| --- | --- |
| **Done** | In the code, with the evidence named. |
| **In progress** | Partly built; the missing part is named. |
| **Planned** | Agreed or proposed, not built. |
| **Dropped** | Not pursued, with the reason. |
| **Pending decision** | Waits for the owner; see [decisions.md](decisions.md). |

Sources covered: [decisions.md](decisions.md); the milestone records in
[milestones/m943717d3/](milestones/m943717d3/refactor-report.md);
[template-validation-findings.md](template-validation-findings.md);
[visual-editor-milestones.md](visual-editor-milestones.md);
[template-completion-plan.md](template-completion-plan.md);
[shadcn-html-adoption-plan.md](shadcn-html-adoption-plan.md);
[template-catalog-redesign.md](template-catalog-redesign.md);
[template-motions.md](template-motions.md); the four
[journals](journals/); and two untracked planning notes from the template work
(a palette engine and a dashboard and landing comparison), summarized in
sections 5 and 6 in our own words.

## 1. Where things stand

- **Shipped, and on the fork's `main`:** an offline HTML page and site system (201
  templates in 33 families, 10 interface languages), a local dashboard with a
  visual editor, an MCP server for local site editing, a palette engine with an
  A/B comparison page, a refactor milestone with frozen behavior tests, and two
  merges of GitHub `main`. Every Python and Node gate passes, locally and on the
  hosted Tests workflow of pull request #1 (rows G1 to G10, N1 and N2 in
  [evidence.md](evidence.md)).
- **Merged:** pull request #1 went into the fork's `main` on 2026-11-30 as merge
  commit `7b1ed4a`. The Tests, Smoke test data and Check asset sync workflows
  passed on that commit (GitHub Actions runs 46530001684, 46530001796 and
  46530001957; checked on 2026-12-23).
- **Third upstream merge (pull request #3):** `04d6516` on
  `feat/upstream-merge-96cb393` (2026-12-23) takes GitHub `main` up to
  `96cb393`, 71 commits after the second merge. It is a merge commit like the
  first two and just as provisional (D3). The Python gates pass locally (rows
  U1 to U6 in [evidence.md](evidence.md)). The Node gates were not run
  locally, because that needs `npm ci`; they pass on the hosted Tests workflow
  of the pull request at `24d8aa9` (rows U10 to U12).
- **Waiting for the owner:** 13 of the 15 decisions, D1 to D15. D9 and D11 are decided.
- **Next:** the owner's decisions; the browser regressions listed in sections 3
  to 6; the follow-up pull requests in section 9.

## 2. Owner decisions

13 of the 15 are pending; D9 and D11 are decided. Details and recommendations are in
[decisions.md](decisions.md).

| # | Topic | Status | What waits on it |
| --- | --- | --- | --- |
| D1 | Own product or superset of upstream | Pending decision | How future upstream changes are taken (D3, D10, D13) |
| D2 | Ratify the 13 post-closure proposals and `aa172c0` | Pending decision | Whether the compatibility changes C04, C08, C11 and C12 stay |
| D3 | Merge upstream instead of rebasing | Pending decision; applied provisionally in `c4be48c`, `90ef2b8` and `04d6516` | The history of this branch |
| D4 | Licence provenance of the template system | Pending decision | Crediting Gentelella; the claim that the 12 JPEGs are AI-generated |
| D5 | Version split 2.15.0 and 2.5.0 | Pending decision | Nothing; documented in [architecture.md](architecture.md) |
| D6 | Describe the template system in the installed skill document | Pending decision | Follow-up pull request; changes the generated files for 26 platforms |
| D7 | Ship the template system in every install | Pending decision | A possible opt-out, which D8 would make easier |
| D8 | Module restructure | Pending decision; recommended as a follow-up | Section 9 |
| D9 | Verify the Node side | Done: local Node gates pass since 2026-11-30 (owner approved `npm ci`), and the hosted Tests workflow passes on pull request #1 at `4d7f4a3` after `65033d4` fixed two Windows-only test values | Row N2 |
| D10 | Documentation drift inherited from upstream | Pending decision | README stack count and wording, SKILL.md stack list |
| D11 | Pause Codex during the cleanup | Done: decided and applied for the wrap-up on 2026-11-30 | Nothing |
| D12 | Links into `out/` | Pending decision; applied provisionally as plain text | Nothing |
| D13 | Send generic fixes upstream | Pending decision; after D2 | Upstream pull requests |
| D14 | Keep the visual editor plan in Persian | Pending decision | Nothing; section 4 carries its status in English |
| D15 | Time zones on Python-only Windows | Pending decision | Section 9 |

## 3. Refactor milestone m943717d3 and the validation findings

### Behavior-preserving findings (P2-P01 to P2-P15)

| Item | Status | Evidence |
| --- | --- | --- |
| P01 to P13 | Done | One commit each, `1b5d4fe` to `5a0ad24`; frozen tests 18 of 18 (row M2); timings in row M4 |
| P14 Reuse digests when the preview rereads its staged files | Planned, deferred | `00bc8b3`: digest reuse would need checks equal to today's full validation |
| P15 Consolidate overlapping CI jobs | Planned, deferred | `ff8247e`: needs proof that failures are still caught and required statuses keep their names |

### Behavior-changing proposals (P2-C01 to P2-C13) and the socket fix

| Item | Status | Evidence |
| --- | --- | --- |
| C01 catalog JPEGs survive asset sync | Done, ratification pending (D2) | `61c1772`, `catalog-media-sync.spec.ts` |
| C02 transactional release manifest update | Done, ratification pending | `9627880`, 14 of 14 Node tests (G9) |
| C03 collection search uses the content locale | Done, ratification pending | `f45597a`, `test_template_collection_controls.py` |
| C04 CIP renderer exits 1 on failure | Done, ratification pending; compatibility change | `ffe058b` |
| C05 gallery theme toggle uses the resolved theme | Done, ratification pending | `6099e7f`, gallery tests 16 of 16 |
| C06 stack audit measures reachable controls and real names | Done, ratification pending | `fec5e0b`, stack baseline 2 of 2 |
| C07 accessible clipboard feedback in the gallery | Done, ratification pending | `587a63a` |
| C08 strict search modes and domains | Done, ratification pending; compatibility change | `287d328` |
| C09 BM25 resets its state on refit | Done, ratification pending | `cd844b9` |
| C10 icon command discovery works offline | Done in the form `e338307` restored, ratification pending | `1197db7`, `e338307` |
| C11 installs no longer contain tests | Done, ratification pending; compatibility change | `a3f5ada`; row M7 |
| C12 coverage artifacts no longer tracked | Done, ratification pending | `45a5d4c` |
| C13 keep the installer fallback deep import | Done, ratification pending | `63fb33c` |
| `aa172c0` dashboard rejection responses on Windows | Done, ratification pending | 0 of 1,800 split writes aborted after the fix (row M7) |

### Template validation findings of 2026-11-28

| Item | Status | Evidence or what is missing |
| --- | --- | --- |
| 1. Search misses displayed prices and other Unicode forms | Done | `template_preset_collection_controls.py`; `test_template_collection_controls.py` |
| 1a. Title-only search ignores prices; category filter and clear control still work | Planned | Checked in a Node DOM harness only; needs a browser regression |
| 1b. Browser regression with the rendered price and both Unicode forms | Planned | No browser test exists |
| 2. Shortcut URL keeps its styles after maintenance | Done | `test_site_maintenance.py` |
| 3. Tiny numbers no longer round to zero | Done | `template_localized_value.py`; `test_template_localized_values.py` |
| 3a. Browser regression of the visible metric text | Planned | No browser test exists |

## 4. Visual editor milestones

The plan, written in Persian, extends the editor beside the local preview so
that edits are saved back into the project's data or page settings. Every
milestone uses the same path: build a draft, activate it locally, roll back.

| Item | Status | Evidence or what is missing |
| --- | --- | --- |
| M1 Edit the selected element's content | Done | `editor.js`, `site_shared_overrides.apply_visual_field_changes`; `test_site_visual_editor.py`, `test_site_shared_overrides.py` |
| M1 A shared value changes one page by default, or every linked page when switched | Done | `test_scope_toggle_rejoins_page_override_only_after_activation` |
| M1 The edit shows in the live preview frame | Planned | Draft HTML is tested; the live frame update is not |
| M1 Notes and copied instructions still work after an edit | Planned | In the code, no test |
| M2 Full, half or third width saved in page settings | Done | `site_visual_components._change_size`; `test_site_export_preserves_width_order_and_no_scripts_for_passive_components` |
| M2 Width survives a rebuild of an already active component | Planned | Tests only resize a component added in the same batch |
| M2 Persian page at phone width has no horizontal scroll | Planned | CSS fallback only; needs a browser check at 375 px |
| M3 Add, reorder and remove components | Done | `site_visual_components.apply_element_changes`; `test_site_visual_editor.py` |
| M3 Active version stays until confirmed; stale drafts never activate | Done | `test_site_edit_workflow.py` |
| M3 Rollback restores data and structure | Done | rollback returns byte-identical HTML in `test_site_visual_editor.py` |

## 5. Palette engine

An opt-in engine for the design-system generator: brand colors in, ranked
palettes and contrast evidence out, plus generated alternatives and a
comparison page. A run without brand colors behaves as before.

| Item | Status | Evidence or what is missing |
| --- | --- | --- |
| Phase 1 Rank catalog palettes against brand colors, with per-pair contrast and reasons | Done | `palette.py`, `design_system._palette_catalog`, `search.py --brand-color`; `test_palette.py` |
| Phase 1 Dark-mode ranking with per-pair rejections | In progress | Logic exists; no test asserts the rejections of derived dark rows |
| Phase 1 Preview, CSS and DTCG tokens agree | In progress | Download equals CLI tokens (tested); rendered colors are not compared |
| Phase 2 Generate alternatives, repair failing text, keep locks, remove duplicates | Done | `palette._generated_rows`, `parse_locks`; `test_locked_midgray_keeps_surface_and_repairs_text` |
| Phase 2 Order alternatives by a declared priority | Dropped | The ranking uses distance, then palette ID; no priority order was built |
| Phase 2 Compare up to two options with downloads | Done | `palette_preview.py`; `test_compare_download_uses_the_same_selected_tokens` |
| Phase 2 One-option comparison page | Planned | Untested |
| Phase 3 Seed colors from a local image | In progress | `palette-image.html` is built and offline; no fixture or test covers it |
| Large text at 3:1 | Dropped | Every pair must reach 4.5:1 (`palette._MIN_CONTRAST`); the specimens use normal text |

## 6. Dashboard and landing comparison

Turns the palette comparison into a choice between realistic layouts: an
operations dashboard, a product landing page and, added later, a content page.

| Item | Status | Evidence or what is missing |
| --- | --- | --- |
| Dashboard specimen (navigation, three figures, report table, empty state) | Done | `palette_specimens.dashboard_specimen`; `test_palette.py` |
| Landing specimen (one heading, call to action, three feature cards) | Done | `palette_specimens.landing_specimen`; `test_template_library.py` |
| Layout switch keeps the selected option and downloads | Done | `palette_preview._LAYOUT_SCRIPT`; documented in [templates/palettes.md](templates/palettes.md) |
| Rendered card, table and button colors equal the tokens | Planned | `test_render_page.py` checks only the primary color |
| Phone width, right-to-left and keyboard checks | Planned | No browser test |
| Credit the Gentelella-inspired dashboard structure | Pending decision (D4) | [provenance.md](provenance.md) |
| Keep the specimens inside the comparison pilot | Dropped | Superseded: the template catalog reuses the specimens (`render_page._LAYOUTS`, `template_redesign_editorial`) |

## 7. Closed template plans

| Plan | Status | Evidence |
| --- | --- | --- |
| [template-completion-plan.md](template-completion-plan.md): search and filtering, maintenance page, localization | Done, 41 of 41 items | Row T3; ticked on local `out/` evidence and not re-verified item by item |
| [shadcn-html-adoption-plan.md](shadcn-html-adoption-plan.md): 22 items in 4 phases | Done | Row T4; same caveat |
| [template-catalog-redesign.md](template-catalog-redesign.md): all 201 template keys | Done | Rows T1 and T2 |
| [template-motions.md](template-motions.md): 100 motion behaviors | Done | Row T5 |

## 8. Search data overhaul (upstream, August 2026)

| Item | Status | Evidence or what is missing |
| --- | --- | --- |
| Nine phases of the overhaul | Done | Journal of 2026-08-13 18:00 |
| Second human relevance judgment before promoting final thresholds | Planned | `relevance-thresholds.json` is still a provisional gate; two of seven proposed targets are not met (row R4) |
| Inspect weekly catalog refresh output before accepting it | Done as a standing rule | Owner Approval in `CLAUDE.md` |
| Keep the release gates on every release | Done as a standing rule | `.github/workflows/tests.yml` |
| Decide whether to ignore the local `plans/` folder | Done | `.gitignore` ignores `/plans/` |

## 9. Open ideas and follow-ups

| Idea | Status | Notes |
| --- | --- | --- |
| Restructure `scripts/` into subpackages and rename the history-named modules | Planned, follow-up pull request (D8) | Renames change installed paths and the frozen records |
| Short section on the template system in the installed skill document | Planned, follow-up pull request (D6) | Moves the CLI installer baseline again |
| Accept IANA-shaped time zone names when neither `tzdata` nor Node is available | Planned (D15) | Behavior change |
| Send the generic fixes and the doc corrections upstream | Planned (D10, D13) | After D2 |
| Run the Tests workflow on hosted Ubuntu with Node 20 | Done (D9) | Passes on pull request #1 at `4d7f4a3` with CPython 3.15.2 (row N2); the first run failed in 2 frozen tests that `65033d4` fixed |
| Make the installer baseline independent of `.cjs` line endings | Done | `65033d4`: the probe normalizes `.cjs`; a CRLF and an LF checkout give the same hash (row B5) |
| Run `test_community_docs.py` in a workflow | Planned | No workflow runs it, and calling the file directly runs nothing (row G10) |
| Reach the proposed relevance targets for MRR and nDCG at 3 | Planned | 0.876 against 0.88, 0.866 against 0.92 (row R4) |
| Browser regressions for the editor, the comparison page and the validation findings | Planned | Sections 3 to 6 |

## 10. Ideas we explored and how they ended

| Idea | How it ended |
| --- | --- |
| A 17.68% cold-search slowdown after the refactor | Not reproduced: 160 alternating pairs gave +0.29% (row M5) |
| Rewrite the gallery CSV parser | Dropped: the measured hot loop was not a user-facing bottleneck ([phase-2.md](milestones/m943717d3/phase-2.md)) |
| Symbolic links for the mirrors | Dropped: Git on Windows checks them out as plain text, so every mirror is a real file kept by `sync-assets.mjs` |
| Ship tests inside installs | Dropped by C11: 93 test files fewer per install (row M7) |
| Track generated coverage files | Dropped by C12 |
| Use third-party HTML templates as a base | Used only as layout references; no copied images or text found (rows L1 to L3) |
| Rebase the branch onto upstream | Dropped for merges, so the commit ids the milestone records cite stay valid (D3) |
| Six sample photographs | Grown to 12 AI-generated catalog photographs (row S5; D4) |
| A comparison page limited to a pilot | Grown into specimens the whole template catalog uses (section 6) |

## 11. Where plans and reality disagree

| Record | What it says | What is true | Note needed |
| --- | --- | --- | --- |
| [shadcn-html-adoption-plan.md](shadcn-html-adoption-plan.md) | All three validation findings fixed and browser-verified | The fixes exist; three automated browser regressions do not | Dated note |
| [template-validation-findings.md](template-validation-findings.md) | Active plan with three open boxes | The open items now live in section 3 of this file | Classified as a historical record in the docs index |
| [template-catalog-redesign.md](template-catalog-redesign.md) | Six sample photographs | 12 (row S5) | Dated note |
| [phase-0.md](milestones/m943717d3/phase-0.md), [phase-2.md](milestones/m943717d3/phase-2.md) | 35 and 34 runtime CSVs, 22 stacks, 25 platforms | 36 CSVs, 23 stacks, 26 platforms after the upstream merges | Already covered by the status notes; no change |
| Palette engine plan | A derived `#2563EB` alternative and a priority order | `#2563EB` appears only when locked; no priority order (section 5) | This file |
| Dashboard and landing plan | Pilot only, two layouts | Three layouts, reused by the catalog (section 6) | This file |
| [visual-editor-milestones.md](visual-editor-milestones.md) | Silent on page-specific values | A shared edit applied to all pages clears the page-specific values of that field | This file |
| README | 22 stacks; "5 parallel searches" | 23 stacks; the 5 searches run one after another (rows C3, C4) | Upstream text (D10) |
| `CLAUDE.md` | "There is no separate roadmap or backlog file" | This file | Updated |
