# Documentation index

This index lists every file under `docs/` and says what kind of document it is.
Read it before you open a plan, so you know whether the plan still asks for work.

| Class | Meaning |
| --- | --- |
| Active plan | Has open work. "Resume at the first unchecked item" applies only to these. |
| Closed plan | Every work item is ticked, or the plan has no checkboxes. Do not resume it. |
| User reference | Describes how to use or maintain the project as it is now. |
| Historical record | Records what was done and decided at a point in time. Do not rewrite it. Dated notes are added at the top when later work changes a statement in it. |
| Evidence | Logs, ledgers and scripts that back a record. |

## Local-only evidence

Several plans and records link to files under `out/`. Git ignores `out/`, so those
links resolve only in a checkout that still holds the local files. In the plan
documents under `docs/` they are written as plain code paths, not links. The files
inside `docs/milestones/` still carry their original links. Treat an `out/`
reference as a pointer to evidence that you may not have.

## Active plans

| File | Notes |
| --- | --- |
| [decisions.md](decisions.md) | Log of owner decisions D1 to D15. All are pending. |
| [template-validation-findings.md](template-validation-findings.md) | Three defects from the 2026-11-28 validation. Three browser-regression criteria are still unchecked (lines 40, 43 and 135). |

## Closed plans

| File | Notes |
| --- | --- |
| [template-completion-plan.md](template-completion-plan.md) | Search and filtering, maintenance page, localization. All 41 boxes are ticked. Boxes were ticked by the original agent on local `out/` evidence and were not re-verified by the cleanup. |
| [shadcn-html-adoption-plan.md](shadcn-html-adoption-plan.md) | Four phases of shadcn-inspired defaults for the HTML templates. Every work item is ticked. Boxes were ticked by the original agent on local `out/` evidence and were not re-verified by the cleanup. The "Start here" and "Verify and hand off" rules are plain bullets because they are standing rules, not work. |
| [visual-editor-milestones.md](visual-editor-milestones.md) | Three visual editor milestones with acceptance criteria. It has no checkboxes. The text is in Persian. In English: three milestones for the visual editor beside the local preview (edit the selected element's content, set component width, add or reorder or remove sections), each with acceptance criteria, all using the same draft, local activation and rollback path. |

## User reference

| File | Notes |
| --- | --- |
| [templates/](templates/README.md) | Reference for the HTML page and site renderers and their local tools, moved out of the root `README.md`: [pages](templates/pages.md), [sites](templates/sites.md), [local tools](templates/local-tools.md), [localization and branding](templates/localization-and-branding.md), [palettes](templates/palettes.md). |
| [architecture.md](architecture.md) | Module layers, entry points, data flow, mirrors, test suites and frozen baselines. |
| [provenance.md](provenance.md) | Licence and provenance findings for the template system and its demo images. Pending owner confirmation (D4). |
| [INSTALL.md](INSTALL.md) | Installing the skill for AutoClaw. |
| [ime-composition.md](ime-composition.md) | IME-safe Enter shortcuts. A test in `src/ui-ux-pro-max/scripts/tests/test_ime_composition.py` reads it. |
| [template-motions.md](template-motions.md) | Motion presets for template pages and sites. |
| [三个 data-scripts-templates 的区别.md](三个%20data-scripts-templates%20的区别.md) | In Chinese. Explains why `src/ui-ux-pro-max/`, `.claude/skills/ui-ux-pro-max/` and `cli/assets/` all exist and how to sync them. The English version is the Sync Rules section of `../CLAUDE.md`. |

## Historical records

| File | Notes |
| --- | --- |
| [template-catalog-redesign.md](template-catalog-redesign.md) | The redesign of all 201 template keys and its review coverage. Its evidence paths into `out/` are plain text. |
| [milestones/m943717d3/refactor-report.md](milestones/m943717d3/refactor-report.md) | The main record of refactor milestone m943717d3 (closed 2026-11-29). Starts with a "Status after closure" note. |
| [milestones/m943717d3/phase-0.md](milestones/m943717d3/phase-0.md) to [phase-4.md](milestones/m943717d3/phase-4.md) | One record per phase, written as each phase closed. Later commits may have changed a statement. `phase-2.md` and `phase-4.md` carry a "Status after closure" note. |
| [journals/](journals/) | Four session journals from August 2026 on the search data overhaul. |

## Evidence

| File | Notes |
| --- | --- |
| [evidence.md](evidence.md) | Start here. Every number the project states, how it was measured, at which revision, where its raw data lives, and whether it was rerun (fresh), recorded earlier (historical) or not verified. |
| [evidence/wrap-up-2026-11-30/](evidence/wrap-up-2026-11-30/) | Raw data of the fresh rows: gate logs, measurements, the provenance check, and the lists of `out/` files the docs cite. |
| [template-catalog-fieldwork-ledger.json](template-catalog-fieldwork-ledger.json) | Per-template review ledger for the 201 template keys. |
| [milestones/m943717d3/evidence/](milestones/m943717d3/evidence/) | Gate logs and cold-search measurements for the milestone follow-up. Start at its `follow-up/README.md`. |
| [milestones/m943717d3/benchmark.py](milestones/m943717d3/benchmark.py) | Benchmark script for the milestone. Creates its own scratch folders under `.temp/m943717d3`. The CLI and gallery timings need `--cli-dist` and `--gallery-parser` pointing at built clients. |
| [milestones/m943717d3/run-node-baselines.ps1](milestones/m943717d3/run-node-baselines.ps1) | Historical PowerShell runner for the Node baselines. Has the same missing prerequisite. |
