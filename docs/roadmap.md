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
sections 5 and 6 in our own words; and the design of the template visual upgrade,
[superpowers/specs/2026-12-01-template-visual-upgrade-design.md](superpowers/specs/2026-12-01-template-visual-upgrade-design.md)
(section 12).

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
- **Template visual upgrade** (branch `feat/template-visual-upgrade`, 2026-12-01): a design theme
  system that keeps the earlier look byte for byte as `boring-default`, the new `atelier` theme,
  11 type presets from installed fonts and 200 CSS-only decorations, the last 50 of them
  playful delights (section 12). A hardening round the same day added per-element decoration
  conflict checks, theme defaults with self-placing decoration sets, `--describe`, materials
  with three material themes, and closed the decoration catalogue at 200.
- **Consolidation (pull request #5, 2026-12-24):** joins the third upstream merge, the slide search fix of pull
  request #4 (hyphenated keywords) and the template visual upgrade for `main`, together with the fixes from the reviews of
  the whole pull request (section 13 of [evidence.md](evidence.md)).
- **Starter pages** (branch `feat/next`, 2026-12-24): notes in simple Markdown, or one sentence, give a finished page in 18 kinds
  (section 13).
- **Waiting for the owner:** 16 of the 19 decisions, D1 to D19. D9, D11 and D18 are decided.
- **Next:** the owner's decisions; the browser regressions listed in sections 3
  to 6; the follow-up pull requests in section 9.

## 2. Owner decisions

16 of the 19 are pending. Details and recommendations are in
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
| D16 | Embed font files in templates | Pending decision | Exact rendering of the design library's Google Font pairings (section 12) |
| D17 | Make a design theme the default | Pending decision | New frozen baselines; until then `boring-default` stays the default (section 12) |
| D18 | Scroll reveals on by default with a theme | Done: decided 2026-12-02, every theme defaults to `still` and motion is opt-in; applied the same day | Nothing (section 12) |
| D19 | Change the default look of the library templates where the design review found faults | Pending decision | Section 13; moves the frozen site baseline |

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

## 12. Template visual upgrade (2026-12-01)

The owner judged the 201 templates too plain. The design is in
[superpowers/specs/2026-12-01-template-visual-upgrade-design.md](superpowers/specs/2026-12-01-template-visual-upgrade-design.md);
the user reference is [templates/themes.md](templates/themes.md),
[templates/typography.md](templates/typography.md),
[templates/decorations.md](templates/decorations.md),
[templates/decoration-sets.md](templates/decoration-sets.md) and
[templates/materials.md](templates/materials.md). The hardening round of the
same day (per-element conflicts, theme defaults, sets, `--describe`,
materials, the closed catalogue) is recorded in the rows after the motion
profiles.

| Item | Status | Notes |
| --- | --- | --- |
| Design theme system with cascade layers; the earlier look kept as `boring-default` | Done | `template_themes.py`; `test_template_themes.py` compares no theme and `boring-default` byte for byte on all 201 templates and four site exports; the frozen site baseline is unchanged |
| Type presets from installed system fonts, and a from-design mode for the library's Google Font pairings | Done | 11 presets in `template_typography.py`, roles in `template_typography_roles.py`; every font in `typography.csv` maps to a stack of its class |
| 200 decorations in four families of 50, the last 50 playful delights | Done | `template_decorations*.py`; `check()` enforces offline, token-only colour, RTL, reduced motion, screen-reader, keyboard-focus and slow-loop rules; the delights test adds placement safety |
| The `atelier` theme | Done | `template_theme_atelier.py`; all 201 templates render with it in light and dark; `test_template_theme_atelier.py` |
| Standard for adding a theme, with atelier as the worked example | Done | [templates/themes.md](templates/themes.md) |
| Theme picker in the dashboard and the MCP server | Planned | Themes are chosen on the command line, in `config.json` or in the site plan |
| Per-page theme on sites; themed 404 and maintenance pages | Planned | A site applies one theme everywhere; the two special pages keep the default look |
| Check the font stacks on macOS, iOS, Android and Linux | Planned | Reviewed on Windows 10 only |
| A decoration strength token | Planned | Atelier softens paper-grain with an extra veil |
| Motion profiles `still`, `calm`, `lively`, `playful`, with our own easings and runtime and no npm package | Done | `template_motion_profiles.py`; `test_template_motion_profiles.py` and `test_motion_profile_plumbing.py`; Edge checks for reduced motion, JavaScript off, layout shift, count-up and RTL; site page transitions checked over HTTP |
| Optional vendored `motion` runtime for springs on gestures and sequences | Planned | Needs an owner decision: its dependency `tslib` is 0BSD, outside the MIT or Apache-2.0 rule. Six other reviewed packages (framer-motion, d3-ease, d3-timer, d3-transition, log-update, react-transition-group) were not adopted |
| Decoration conflicts checked per element, not per selector string | Done | `template_selectors.py` (stdlib selector matcher); `SLOT_TAGS`, `SLOT_OVERLAPS` and `SLOT_NESTS` in `template_themes.py`, re-measured on all 201 templates and a 201-page site by `test_template_themes.py`; registration rejects only proven overlaps; a pair that may overlap is settled on the rendered page, which fails only when one real element carries both (naming the template and the element). `star-doodles` on `[data-section-kind="steps"] h2` next to atelier's `heading-rule` fails on 89 templates, first `account-recovery`; the lead's six-delight example renders. Table decorations name the part they paint (`background@header`, `background@rows`) |
| `confetti-sprinkle` settles clear of text | Done | It reserves 5rem of headroom and settles in a strip above its target; in Edge, 0 of 497 settled pieces touch text on 5 pages at 1440 and 390 px (212 of 454 before) |
| Theme defaults: each theme names a decoration set and a motion profile; flags override, `none` turns a part off | Done | `resolve_look` in `template_themes.py`; atelier defaults to `editorial` and `still`; `test_theme_defaults_plumbing.py` keeps no theme and `boring-default` byte-identical on all 201 templates and a site |
| Self-placing decoration sets `quiet`, `editorial`, `joy` | Done | `template_decoration_sets.py`; `--decoration-set`, `decoration_set` in `config.json` and the site plan; placement avoids channel conflicts with the theme's decorations, CSS and material, reserves headroom and keeps the layer within 64,000 bytes; a delight a set places matches at most one element per page (the first fitting one, CSS only), and a set adds at most one character; [templates/decoration-sets.md](templates/decoration-sets.md) |
| `--describe [--json]` on both renderers | Done | `template_describe.py`; `test_template_describe.py` holds text and JSON to their budgets |
| Short template section for the installed skill guide | Pending decision | Draft in [templates/skill-section-draft.md](templates/skill-section-draft.md); installing it waits for D6 |
| Materials `paper`, `engraved`, `soft-3d`, `glass` with shared depth, light and texture tokens | Done | `template_materials.py`; `paper` adds nothing; a set avoids the channels a material styles (`theme_claims`); [templates/materials.md](templates/materials.md) |
| Three material themes: `intaglio` (engraved), `clay` (soft-3d), `prism` (glass) | Done | `template_theme_intaglio.py`, `template_theme_clay.py`, `template_theme_prism.py` and their tests; all 201 templates render; an Edge audit of all 201 in light, dark, 390 px and RTL found no text under AA, and an alignment check finds no section heading pushed in by an invisible box (89, 28 and 14 before the fix); worked notes in [templates/themes.md](templates/themes.md) |
| Scroll reveals off by default: every theme defaults to `still` | Done | Owner decision D18, 2026-12-02. Atelier and prism had defaulted to `calm` and clay to `playful`, so a full-page screenshot that does not scroll showed content below the first screen in its reveal start state. Now `--design-theme <id>` alone adds no reveal or entrance motion (a decoration set keeps its own effects, such as the confetti of clay's joy set), and `--motion-profile calm`, `lively` or `playful` opts in. A full-page capture of atelier on `dev-dashboard-sprint-health` shows every section at full opacity |
| The decoration catalogue closed at 200 | Done | It grows through sets and materials ([templates/decorations.md](templates/decorations.md)); `test_catalogue_is_closed_at_200` pins the count |
| Decorations that misbehave on some slots | Planned | Found while curating the sets: `star-rain` scatters over hero text, the bullet decorations drop ordered-list numbers, `asterism` and `ornament-rule` are cut off on a site footer, and a pseudo-element decoration inherits stray properties from a template's own `::before` or `::after`. No set uses the affected placements |

Embedding font files and making a theme the default wait for the owner (D16 and D17 in section 2). D18 is decided: every theme defaults to the `still` motion profile.

## 13. Design review and starter pages (2026-12-24)

A review of all 201 library templates ([design-review.md](evidence/starter-pages-2026-12-24/design-review.md)) found that they are
clean but plain (mean 2.9 of 5), that no command leads from a sentence to a page, and that a small model does better with a
finished page to adapt than with a list of templates. The starter pages answer that; the reference is
[templates/starters.md](templates/starters.md). Nothing about the library templates changed.

| Item | Status | Notes |
| --- | --- | --- |
| One command from a sentence to a finished page and its words (review S1) | Done | `template_starter.py`; `test_template_starter.py` |
| Finished examples for 18 kinds in English, Persian and Malay, 23 in each language (review S2) | Done | `template_starter_examples.py` and its `_fa` and `_ms` modules; every example renders without a note; layout checked at 1280 and 390 px |
| Charts, prices, tables with states, menus, quizzes and 24 section types in all | Done | `template_starter_sections.py`, `template_starter_charts.py` |
| 51 drawings and 12 colour sets, chosen from the sentence | Done | `template_starter_art.py`, `template_starter_look.py`; contrast tested in light and dark and for any hex colour |
| Tested with a small model in eight rounds, and corrected from what it got wrong | Done | [small-model-test.md](evidence/starter-pages-2026-12-24/small-model-test.md) |
| Reviewed four times by a separate session (mean 3.78, then 3.93 of 5), and searched for faults by independent readers six times | Done | [starter-review.md](evidence/starter-pages-2026-12-24/starter-review.md) |
| The short way: the facts once, as notes, in one command | Done | `render_page.py --facts`; `template_starter_facts.py`, `template_starter_notes.py`, `template_starter_bill.py`, `template_starter_bill_words.py`, `template_starter_times.py` and their tests. Nothing of an example is on such a page |
| Reading, writing, steps and time measured apart, with and without the tool, and the pages judged blind: 38 held-out requests, then 42 with the same rule on both sides | Done | [short-path-test.md](evidence/starter-pages-2026-12-24/short-path-test.md) |
| An independent review of the last repairs: the recognition of the language, the rewritten bill reader and what changed on finished pages after the last measured round | Done | It found wrong totals with discounts and an unfair comparison. Both are corrected: [short-path-test.md](evidence/starter-pages-2026-12-24/short-path-test.md), section "The independent review" |
| A design of their own for the printed and sent kinds: notice, invitation, memorial card and CV | Done | `CardAndCvDesignTests`; look 3.42 against 3.83 in the last blind round before it, 3.42 against 3.42 and 3.58 against 2.92 in the two after it, six requests each |
| Tell agents about it in the installed skill document | Pending decision | D6. The draft teaches the short way now |
| Faults of the library templates that change their default look (review S5 to S12, and the new default examples of S3) | Pending decision | D19 |
| List the hidden preset blocks in `--describe`, with optional fields in `landing` and `dashboard` (review S3, S4) | Planned | Changes no page by default |
| Have the Persian and Malay examples read by people who speak them | Planned | They were written by a model |
| Finished examples in more languages | Planned | Arabic, Spanish and Indonesian first; needs a reader of each language |
| Test with models smaller than Haiku 5.5, on a local machine | Planned | None was available for the test |
