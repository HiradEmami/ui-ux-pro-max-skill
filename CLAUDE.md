# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

UI UX Pro Max is an AI-powered design intelligence toolkit providing searchable databases of UI styles, color palettes, font pairings, chart types, and UX guidelines. It works as a skill/workflow for AI coding assistants (Claude Code, Windsurf, Cursor, etc.).

It also ships an offline HTML template system: page and site renderers, a local dashboard with a visual editor, and an MCP server for local site editing. Those live beside the search engine in `src/ui-ux-pro-max/scripts/`. Their user reference is `docs/templates/README.md`.

## Start Here

Read in this order before changing anything:

1. This file. Then run `git status --short` and `git log --oneline origin/main..HEAD` to see where the branch stands, and preserve existing work.
2. `docs/README.md`. It classifies every document under `docs/` as a plan, a user reference, a historical record or evidence.
   `docs/roadmap.md` is the one place that says what is planned, with the status of every item. `docs/evidence.md` traces every number the project states to its measurement.
3. `docs/architecture.md`: the module layers, entry points, data flow, mirrors, test suites and frozen baselines.
4. `docs/decisions.md`: owner decisions that are still pending. Do not act on a pending decision as if it were approved.

Folders under `docs/milestones/` are historical records. Read the "Status after closure" note at the top of a record before you rely on it. Older plan documents are historical records now; their open items moved to `docs/roadmap.md`. Change an item's status there only after verifying the result, and name the evidence.

Links into `out/` are local-only evidence. Git ignores `out/`, so they resolve only in a checkout that still has those files.

## Search Command

```bash
python3 src/ui-ux-pro-max/scripts/search.py "<query>" --domain <domain> [-n <max_results>]
```

**Domain search:**
- `product` - Product type recommendations (SaaS, e-commerce, portfolio)
- `style` - UI styles (glassmorphism, minimalism, brutalism) + AI prompts and CSS keywords
- `typography` - Font pairings with Google Fonts imports
- `color` - Color palettes by product type
- `landing` - Page structure and CTA strategies
- `chart` - Chart types and library recommendations
- `ux` - Best practices and anti-patterns
- `icons` - Icon recommendations with import code (Phosphor, Heroicons, Lucide)
- `react` - React/Next.js performance patterns
- `web` - App interface guidelines (iOS/Android/React Native)
- `google-fonts` - Individual Google Fonts lookup
- `gsap` - GSAP animation skeletons by intensity tier (hover, scroll reveal, stagger, page transition, parallax, loading)

**Design dials (optional, only with `--design-system`):**
```bash
python3 src/ui-ux-pro-max/scripts/search.py "<query>" --design-system --variance <1-10> --motion <1-10> --density <1-10>
```
`--preview` (only with `--design-system`) writes a self-contained `preview.html` of the generated system. With `--persist` it lands next to `MASTER.md`; without `--persist` it writes to `--output-dir` or a temp file.
`--variance` biases style selection (centered/minimal → bold/asymmetric), `--motion` attaches a matching GSAP snippet from `motion.csv`, `--density` overrides the spacing-scale tokens (spacious → dense/dashboard). Any dial left unset behaves exactly as before.

**RTL filter (optional, `style` and `product` only):**
```bash
python3 src/ui-ux-pro-max/scripts/search.py "<query>" --domain style --rtl[=full|partial|caveats]
```
`styles.csv` and `products.csv` carry an `rtl_level` column (`full`, `partial`, `caveats`) that describes how well the layout survives mirroring for Arabic, Hebrew, Persian and Urdu interfaces. `--rtl` without a value accepts every level; with a value it keeps only that level. The filter runs after BM25 scoring but before `-n/--max-results` truncation, so a small limit cannot hide a matching row. It is rejected with `--design-system`, with `--stack`, and with domains that have no RTL column.

**Stack search:**
```bash
python3 src/ui-ux-pro-max/scripts/search.py "<query>" --stack <stack>
```
Available stacks: `html-tailwind` (default), `react`, `nextjs`, `astro`, `vue`, `nuxtjs`, `nuxt-ui`, `svelte`, `swiftui`, `react-native`, `flutter`, `shadcn`, `jetpack-compose`, `threejs`, `angular`, `laravel`, `javafx`, `wpf`, `winui`, `avalonia`, `uno`, `uwp`, `pyside6-qss`

## Architecture

```
src/ui-ux-pro-max/                # Source of Truth
├── data/                         # Canonical CSV databases
│   ├── products.csv, styles.csv, colors.csv, typography.csv, ...
│   └── stacks/                   # Stack-specific guidelines
├── scripts/
│   ├── search.py                 # Search CLI entry point
│   ├── core.py                   # BM25 + regex hybrid search engine
│   ├── design_system.py          # Design system generation
│   ├── render_page.py            # Template CLI: one offline HTML page
│   ├── render_site.py            # Template CLI: a site with shared assets
│   ├── site_dashboard.py         # Local dashboard and visual editor (loopback HTTP)
│   ├── site_mcp.py               # Local site editing over MCP stdio
│   ├── site_maintenance_preview.py  # Loopback host for an exported maintenance site
│   ├── site_*.py, template_*.py  # Site workflow, template catalog, presets, locales, motion
│   ├── template_media/           # Catalog JPEGs (mirrored byte-for-byte)
│   └── tests/                    # Canonical Python tests and frozen behavior fixtures
└── templates/
    ├── base/                     # Base templates (skill-content.md, quick-reference.md)
    └── platforms/                # Platform configs (claude.json, cursor.json, ...)

cli/                              # CLI installer (ui-ux-pro-max-cli on npm)
├── src/
│   ├── index.ts                  # `uipro` entry point: init, update, uninstall, versions
│   ├── commands/                 # One file per command (init.ts generates from templates)
│   └── utils/template.ts         # Template rendering engine
├── scripts/sync-assets.mjs       # Writes and checks every mirror (see Sync Rules)
├── tests/e2e/                    # Playwright specs
└── assets/                       # Bundled assets -- mirrors, never edit by hand
    ├── data/                     # Copy of src/ui-ux-pro-max/data/
    ├── scripts/                  # Copy of src/ui-ux-pro-max/scripts/
    ├── templates/                # Copy of src/ui-ux-pro-max/templates/
    └── skills/                   # Copy of the six sub-skills in .claude/skills/

.claude/skills/
├── ui-ux-pro-max/                # Claude Code skill: hand-authored SKILL.md +
│                                 # data/, scripts/ mirrored from src/ (see Sync Rules)
└── banner-design/, brand/, design/, design-system/, slides/, ui-styling/
                                  # Sub-skills: edit here, mirrored into cli/assets/skills/
.claude-plugin/                   # Claude Marketplace publishing

gallery/                          # Next.js style gallery; data/styles.csv is mirrored from src/
stack/                            # Separate website-design starter with its own CLAUDE.md
projects/                         # Checked-in page and site fixtures (Fieldwork data folders)
scripts/                          # Root validators, relevance evaluation, smoke scripts,
                                  # catalog refresh, release version sync
docs/                             # Index, architecture, decisions, plans, template reference,
                                  # milestone records, journals
.github/workflows/                # Tests, asset-sync check, data smoke, release, catalog refresh
```

To inspect the tracked bundle size by file, run `git ls-tree -r -l HEAD -- cli/assets`.

### Module layers

The modules are the top-level `.py` files in `src/ui-ux-pro-max/scripts/`. A module may import only from its own layer or a lower one.

| Layer | Name | Modules |
|---|---|---|
| L1 | search core | `core`, `reasoning_contract`, `validate_data` |
| L2 | design system | `design_system`, `palette`, `preview`, `search` (the CLI over L1 and L2) |
| L3 | pages | `render_page`, `palette_preview`, `palette_specimens`, `product_delivery_catalog`, `product_delivery_catalog_runtime`, every `template_*` module |
| L4 | sites | `render_site`, `local_site_fields`, `site_composition`, `site_layout`, `site_layout_sections`, `site_maintenance`, `site_navigation`, `site_not_found`, `site_presets`, `site_shared_overrides`, `site_theme`, `site_theme_switch`, `site_visual_components` |
| L5 | local tools | `site_workflow`, `site_edit_workflow`, `site_dashboard`, `site_dashboard_projects`, `site_mcp`, `site_maintenance_preview` |

Two exceptions are allowed, and both must stay function-level (lazy) imports: `design_system -> palette_preview` and `preview -> template_brand`. `src/ui-ux-pro-max/scripts/tests/test_module_layers.py` enforces the table. If you add a module, place it in a layer and update this table and `docs/architecture.md`, which carries the same table and the entry points.

The search engine uses BM25 ranking combined with regex matching. Domain auto-detection is available when `--domain` is omitted.

## Sync Rules

**Source of Truth:** `src/ui-ux-pro-max/`

There are no symlinks in this repo (git-on-Windows checks them out as plain
text files pointing at a path, which silently breaks the skill) -- every
mirrored copy below is a real, independently-committed file kept in sync by
`cli/scripts/sync-assets.mjs`, enforced by the "Check asset sync" CI workflow.

When modifying files:

1. **Data & Scripts** - Edit in `src/ui-ux-pro-max/`:
   - `data/*.csv` and `data/stacks/*.csv`
   - `scripts/*.py`
   - Then run the sync below -- changes are NOT automatically reflected anywhere else.

2. **Templates** - Edit in `src/ui-ux-pro-max/templates/`:
   - `base/skill-content.md` - Common SKILL.md content
   - `base/quick-reference.md` - Quick reference section (Claude only)
   - `platforms/*.json` - Platform-specific configs

3. **Sync before publishing / committing data or script changes:**
   ```bash
   cd cli
   npm run sync:assets   # mirrors src/ -> cli/assets/ AND src/ -> .claude/skills/ui-ux-pro-max/{data,scripts}
   npm run check:assets  # verify, no npm install required
   ```
   JPEGs directly under the canonical `scripts/template_media/` are copied
   byte-for-byte to both mirrors and checked for binary drift.

   The same run copies the six sub-skills from `.claude/skills/` into
   `cli/assets/skills/` and refreshes `gallery/data/styles.csv` from
   `src/ui-ux-pro-max/data/styles.csv`. Sub-skills are the one case where
   `.claude/skills/` is the source and `cli/assets/` is the copy.

   `.claude/skills/ui-ux-pro-max/SKILL.md` itself is hand-authored, not
   mirrored or template-generated -- edit it directly.

4. **Reference Folders** - No manual sync needed. The CLI generates these from templates during `uipro init`.

## Health Checks

**Fast checks** need no `npm ci` and finish in about a minute. Run them before and after a change. On Windows, put Node first on `PATH` for every Python suite and see "Running the suites on Windows" in `docs/architecture.md`.

```bash
git diff --check
python3 scripts/validate-csv.py
python3 src/ui-ux-pro-max/scripts/validate_data.py
python3 scripts/validate-agent-guide.py
python3 scripts/generate-catalog-summary.py --check
node cli/scripts/sync-assets.mjs --check
node --test scripts/tests/sync-release-version.test.mjs
python3 -B -m unittest discover -s src/ui-ux-pro-max/scripts/tests -p "test_core*.py"
python3 -B -m unittest discover -s src/ui-ux-pro-max/scripts/tests -p "test_refactor_search_baseline.py"
```

**Full gates** are what the Tests workflow runs (`.github/workflows/tests.yml`). They are much slower and need `npm ci` in `cli/` and `gallery/`:

```bash
npm --prefix cli run verify:data      # validators, Python tests, relevance, domain and stack smokes, asset check
python3 -m pytest .claude/skills -v   # mirrored skill suites
npm --prefix cli run typecheck
npm --prefix cli run build
npm --prefix cli run smoke:tarball    # packs cli/, installs the tarball in an empty folder, runs init and one search
cd cli && npx playwright test
cd gallery && npm test && npm run build
```

The gallery and stack browser baselines run with `node --test` plus environment variables; copy their invocation from the workflow.

The `test_refactor_*_baseline.py` files and their fixtures freeze current behavior. Change an expected output only for a behavior change that was decided on purpose (see Owner Approval).

On Windows, a dashboard HTTP test can abort with `WinError 10053` during a full run. Rerun that case alone before treating it as a regression.

## Prerequisites

Python 3.x (no external dependencies required)

**Note:** On Windows, use `python` instead of `python3` to run the scripts.

## Environment

- **Python:** the runtime uses the standard library only, so there is no Python lock file. The mirrored skill suites need `pytest`; CI installs it with `pip install pytest`. A local `.venv/` (ignored by Git) is the usual place for it.
- **Node:** 18+ with npm, for the CLI, the sync script, and the gates. Bun is optional. The lock files are `cli/package-lock.json`, `cli/bun.lock`, and `gallery/package-lock.json`; `stack/` has none. Install with `npm ci` so the lock files stay unchanged.
- **Check before assuming:** run `node --version` and look for `cli/node_modules` first. Node may be missing from `PATH`. If the runtime or the dependencies are missing, say so and ask the owner; do not install either on your own.
- **Shell:** `verify:data` calls `bash` and Python. On Windows, run it from Git Bash.
- **Local-only folders:** `.temp/` (scratch workspaces from earlier tasks), `out/` (rendered evidence that the plan documents link to), `.codex/` (unrelated projects), and `.venv/`. None are tracked. Do not edit or delete them unless the task says to. Put new scratch files under `.temp/<task>/`.

## Git Workflow

Never push directly to `main`. Always:

1. Create a new branch: `git checkout -b feat/...` or `fix/...`
2. Commit changes
3. Push branch: `git push -u origin <branch>`
4. Create PR: `gh pr create`

## Owner Approval

Stop and ask the owner before any of these:

- **Changing observable behavior.** Milestone audits list such changes as proposals that need a separate decision before they are implemented (see `phase-2.md` in the milestone folder).
- **Promoting refreshed catalog data** into `src/ui-ux-pro-max/data/`. The refresh workflow only produces candidates for review, and a changed font family set needs `--approve-changes`.
- **Installing a runtime or dependencies** (see Environment).

Anything imported into the project (code, dependencies including transitive ones, data, assets) must be MIT or Apache-2.0. Check the license before selecting it.
