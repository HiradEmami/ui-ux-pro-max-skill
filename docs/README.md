# Documentation index

This index lists every file under `docs/` and says what kind of document it is.
Read it first. For what is planned and its status, go to [roadmap.md](roadmap.md); the older plans below are historical records.

| Class | Meaning |
| --- | --- |
| Plan | Says what is planned or waits for a decision. [roadmap.md](roadmap.md) holds every planned item with its status; [decisions.md](decisions.md) holds the owner decisions. |
| User reference | Describes how to use or maintain the project as it is now. |
| Historical record | Records what was done and decided at a point in time. Do not rewrite it. Dated notes are added at the top when later work changes a statement in it. |
| Evidence | Logs, ledgers and scripts that back a record. |

## Local-only evidence

Several plans and records link to files under `out/`. Git ignores `out/`, so those
links resolve only in a checkout that still holds the local files. In the plan
documents under `docs/` they are written as plain code paths, not links. The files
inside `docs/milestones/` still carry their original links. Treat an `out/`
reference as a pointer to evidence that you may not have.

## Plans

| File | Notes |
| --- | --- |
| [roadmap.md](roadmap.md) | Status of every planned item: done with evidence, in progress, planned or dropped. Also the ideas explored and still open, and where older plans disagree with the code. |
| [decisions.md](decisions.md) | Log of owner decisions D1 to D19 and their status. |
| [superpowers/specs/2026-12-01-template-visual-upgrade-design.md](superpowers/specs/2026-12-01-template-visual-upgrade-design.md) | Design and lane contract of the template visual upgrade: theme system, typography presets, 200 decorations (the last 50 playful delights), the atelier theme. Its open items are in [roadmap.md](roadmap.md) section 12. |
| [superpowers/specs/2026-12-01-motion-profiles-design.md](superpowers/specs/2026-12-01-motion-profiles-design.md) | Design and contract of the motion profiles built with no npm packages, after a review of seven candidates. |

## User reference

| File | Notes |
| --- | --- |
| [templates/](templates/README.md) | Reference for the HTML page and site renderers and their local tools, moved out of the root `README.md`: [starter pages](templates/starters.md), [pages](templates/pages.md), [sites](templates/sites.md), [local tools](templates/local-tools.md), [localization and branding](templates/localization-and-branding.md), [palettes](templates/palettes.md), [design themes](templates/themes.md), [typography](templates/typography.md), [decorations](templates/decorations.md), [decoration sets](templates/decoration-sets.md), [materials](templates/materials.md), [motion profiles](templates/motion-profiles.md). The [skill guide section draft](templates/skill-section-draft.md) waits for decision D6 and is not installed. |
| [architecture.md](architecture.md) | Module layers, entry points, data flow, mirrors, test suites and frozen baselines. |
| [provenance.md](provenance.md) | Licence and provenance findings for the template system and its demo images. Pending owner confirmation (D4). |
| [INSTALL.md](INSTALL.md) | Installing the skill for AutoClaw. |
| [ime-composition.md](ime-composition.md) | IME-safe Enter shortcuts. A test in `src/ui-ux-pro-max/scripts/tests/test_ime_composition.py` reads it. |
| [template-motions.md](template-motions.md) | Motion presets for template pages and sites. |
| [三个 data-scripts-templates 的区别.md](三个%20data-scripts-templates%20的区别.md) | In Chinese. Explains why `src/ui-ux-pro-max/`, `.claude/skills/ui-ux-pro-max/` and `cli/assets/` all exist and how to sync them. The English version is the Sync Rules section of `../CLAUDE.md`. |

## Historical records

| File | Notes |
| --- | --- |
| [checkpoint/ui-ux-pro-max-checkpoint-2026-11-30.html](checkpoint/ui-ux-pro-max-checkpoint-2026-11-30.html) | A self-contained page, readable by anyone, on where the project stood on 2026-11-30: the problem and the idea, the story, the architecture, the measurements and evidence, the ideas explored and open, the plans and the dev log, at three reading depths. Open it with a double click; it makes no network request. Every number in it comes from [evidence.md](evidence.md). |
| [template-completion-plan.md](template-completion-plan.md) | Former plan: search and filtering, maintenance page, localization. All 41 boxes are ticked, on local `out/` evidence that was not re-verified item by item. Status in [roadmap.md](roadmap.md), section 7. |
| [shadcn-html-adoption-plan.md](shadcn-html-adoption-plan.md) | Former plan: four phases of shadcn-inspired defaults for the HTML templates. Every work item is ticked, on the same kind of evidence. Starts with a "Status after closure" note. |
| [visual-editor-milestones.md](visual-editor-milestones.md) | Former plan, in Persian: three visual editor milestones (edit the selected element's content, set component width, add or reorder or remove sections), all using the same draft, local activation and rollback path. Status in English in [roadmap.md](roadmap.md), section 4. |
| [template-validation-findings.md](template-validation-findings.md) | Three defects found on 2026-11-28, their causes and acceptance criteria. The defects are fixed; its three open browser-regression criteria are tracked in [roadmap.md](roadmap.md), section 3. |
| [template-catalog-redesign.md](template-catalog-redesign.md) | The redesign of all 201 template keys and its review coverage. Its evidence paths into `out/` are plain text. Starts with a "Status after closure" note. |
| [milestones/m943717d3/refactor-report.md](milestones/m943717d3/refactor-report.md) | The main record of refactor milestone m943717d3 (closed 2026-11-29). Starts with a "Status after closure" note. |
| [milestones/m943717d3/phase-0.md](milestones/m943717d3/phase-0.md) to [phase-4.md](milestones/m943717d3/phase-4.md) | One record per phase, written as each phase closed. Later commits may have changed a statement. `phase-1.md`, `phase-2.md` and `phase-4.md` carry a "Status after closure" note. |
| [journals/](journals/) | Four session journals from August 2026 on the search data overhaul. |

## Evidence

| File | Notes |
| --- | --- |
| [evidence.md](evidence.md) | Start here. Every number the project states, how it was measured, at which revision, where its raw data lives, and whether it was rerun (fresh), recorded earlier (historical) or not verified. |
| [evidence/wrap-up-2026-11-30/](evidence/wrap-up-2026-11-30/) | Raw data of the fresh rows: gate logs, measurements, the provenance check, and the lists of `out/` files the docs cite. |
| [evidence/upstream-merge-2026-12-23/](evidence/upstream-merge-2026-12-23/) | Raw data of the rows for the third upstream merge (section 12 of evidence.md): the Python gate logs, `merge-check.txt` with the per-file merge check and every frozen Python value that moved, and `installer-hash.txt` with the installed files behind the new CLI installer hash. |
| [evidence/consolidation-2026-12-24/](evidence/consolidation-2026-12-24/) | Raw data of the rows for the consolidation of all branches into `main` (section 13 of evidence.md): gate logs, installer hash and search speed. |
| [evidence/starter-pages-2026-12-24/](evidence/starter-pages-2026-12-24/) | The design review of the library templates, the reviews of the starter pages, the two tests with a small model, and the gate logs (section 14 of evidence.md). |
| [template-catalog-fieldwork-ledger.json](template-catalog-fieldwork-ledger.json) | Per-template review ledger for the 201 template keys. |
| [milestones/m943717d3/evidence/](milestones/m943717d3/evidence/) | Gate logs and cold-search measurements for the milestone follow-up. Start at its `follow-up/README.md`. |
| [milestones/m943717d3/benchmark.py](milestones/m943717d3/benchmark.py) | Benchmark script for the milestone. Creates its own scratch folders under `.temp/m943717d3`. The CLI and gallery timings need `--cli-dist` and `--gallery-parser` pointing at built clients. |