# Architecture

How the repository fits together: the module layers, the entry points, how data
flows from the CSV files to a local site editor, which copies of the code ship
to installs, which tests guard what, and how the frozen baselines are
re-captured. For commands and rules for contributors see [../CLAUDE.md](../CLAUDE.md).
For the template and site commands see [templates/README.md](templates/README.md).

## Module layers

The modules are the top-level `.py` files in `src/ui-ux-pro-max/scripts/`. A
module may import only from its own layer or a lower one.

| Layer | Name | Modules |
|---|---|---|
| L1 | search core | `core`, `reasoning_contract`, `validate_data` |
| L2 | design system | `design_system`, `palette`, `preview`, `search` (the CLI over L1 and L2) |
| L3 | pages | `render_page`, `palette_preview`, `palette_specimens`, `product_delivery_catalog`, `product_delivery_catalog_runtime`, every `template_*` module |
| L4 | sites | `render_site`, `local_site_fields`, `site_composition`, `site_layout`, `site_layout_sections`, `site_maintenance`, `site_navigation`, `site_not_found`, `site_presets`, `site_shared_overrides`, `site_theme`, `site_theme_switch`, `site_visual_components` |
| L5 | local tools | `site_workflow`, `site_edit_workflow`, `site_dashboard`, `site_dashboard_projects`, `site_mcp`, `site_maintenance_preview` |

Two exceptions are allowed, and both must stay function-level (lazy) imports:
`design_system -> palette_preview` and `preview -> template_brand`.
`src/ui-ux-pro-max/scripts/tests/test_module_layers.py` enforces the table. The
same table is in [../CLAUDE.md](../CLAUDE.md). Change all three together.

What each layer is for:

- **L1 search core.** Loads the CSV databases, ranks rows with BM25 plus regex matching (`core`), defines the closed grammar for design-system decision rules (`reasoning_contract`), and checks data integrity (`validate_data`).
- **L2 design system.** Combines several searches and the reasoning rules into one design system (`design_system`), analyzes and generates color palettes from brand colors (`palette`), writes the self-contained `preview.html` (`preview`), and exposes it all as the `search.py` command.
- **L3 pages.** Renders one offline HTML page from a template. `template_*` modules hold the template registry, the per-template content and styling, presets, locale and brand handling, and motion. The palette comparison page and the Product Delivery Catalog also live here.
  Design themes are L3 too: `template_themes` (the registry, slots, palette and layering), one
  `template_theme_<id>` module per theme, `template_typography` and `template_typography_roles` (type
  presets from installed fonts), and `template_decorations` with its four family modules (200
  CSS-only decorations, the last 50 of them playful delights). See [templates/themes.md](templates/themes.md).
  Motion profiles are L3 as well: `template_motion_profiles` holds the `still`, `calm`, `lively` and `playful`
  profiles, our own easing curves and a small runtime. See [templates/motion-profiles.md](templates/motion-profiles.md).
  The hardening round of 2026-12-01 added four more: `template_selectors` (a stdlib CSS selector parser
  and matcher that the per-element decoration conflict check and its measured slot model use),
  `template_decoration_sets` (the self-placing `quiet`, `editorial` and `joy` sets), `template_materials`
  (`paper`, `engraved`, `soft-3d`, `glass`) and `template_describe` (the `--describe` output of both
  renderers), plus three material themes, `template_theme_intaglio`, `template_theme_clay` and
  `template_theme_prism`. See [templates/decoration-sets.md](templates/decoration-sets.md) and
  [templates/materials.md](templates/materials.md).
  The starter pages (2026-12-24) are fifteen more: `template_starter` (kinds, page assembly, content reader, command),
  `template_starter_examples`, `template_starter_examples_fa` and `template_starter_examples_ms` (finished examples in English,
  Persian and Malay), `template_starter_sections`,
  `template_starter_charts`, `template_starter_figures` (reading and writing numbers), `template_starter_look`,
  `template_starter_art` and `template_starter_words`, and for the way from notes `template_starter_facts` (chooses the sections, command line
  of `--facts`), `template_starter_notes` (reads the notes), `template_starter_bill` and `template_starter_bill_words` (bills) and `template_starter_times` (days and times). They share only
  the locale and the file writer with the library templates, so neither route changes the other. See
  [templates/starters.md](templates/starters.md).
- **L4 sites.** Exports several pages with shared CSS and JavaScript, and owns the site-level features: navigation, layout, themes, shared sections and data, the maintenance and 404 documents, and the ready-made site presets.
- **L5 local tools.** Keeps immutable local versions of a site, serves the dashboard and visual editor, exposes editing over MCP, and serves an exported maintenance site for verification. Nothing in this layer hosts a site.

The `template_*` modules are the largest group (113 of 144 top-level modules).
Modules also import 53 distinct private names from one another, in 35
`from ... import` statements (for example `_write_persisted_file`, `_path_parts`
and `_READ_FLAGS`). Treat them as shared internals before you rename one. Both
counts are rows S2 and S3 in [evidence.md](evidence.md).

### Terminology

The scripts use two words for the same step. `site_workflow.py` calls it
`publish`. The MCP server (`site_activate`) and the dashboard call it
"activate". In both cases the step only selects a reviewed version inside the
local workspace. These docs use each tool's own word.

## Entry points

All entry points stay in `src/ui-ux-pro-max/scripts/`. In an installed skill the
same files sit in the skill's `scripts` folder. Descriptions come from each
script's `--help` text or module docstring.

| Command | Layer | What it does |
|---|---|---|
| `search.py "<query>"` | L2 | BM25 search of a domain (`--domain`) or a stack (`--stack`), RTL filtering (`--rtl`), and design-system generation (`--design-system`) with persistence, tokens, palettes, preview and the variance, motion and density dials. |
| `design_system.py "<query>"` | L2 | Generates a design system for a query. `-p` sets the project name and `-f` picks ascii or markdown output. |
| `validate_data.py` | L1 | Data integrity check for the CSV databases and stacks. It prints one `OK` line on success. |
| `render_page.py` | L3 | `--layout KIND --facts FILE` makes a finished starter page from notes. A sentence alone makes one with an example's words and its content JSON (`--starters` prints the guide). With `--layout` or `--data-dir` it renders a library template from a brief or a data folder; `--list` and `--example` show templates and their input. |
| `render_site.py` | L4 | Exports template pages with one set of shared site assets. Input is `--layout`, `--pages`, `--data-dir` or `--preset`. `--apply-theme` recolors an export. |
| `site_workflow.py` | L5 | Subcommands `build`, `preview`, `publish`, `rollback` and `active` over immutable local versions of a static site. |
| `site_dashboard.py` | L5 | Serves the template management dashboard and visual editor on a local loopback address. |
| `site_mcp.py` | L5 | Subcommands `init` and `serve`. Exposes a fixed local site-editing workspace over MCP stdio. |
| `site_maintenance_preview.py` | L5 | Serves an exported maintenance site over loopback for local verification. |
| `palette-image.html` | none | Offline page that reads a PNG or JPEG in the browser and prints a color argument for the design-system command. |

Outside the skill:

| Command | What it does |
|---|---|
| `uipro` (`cli/src/index.ts`) | The installer: `init`, `update`, `uninstall`, `versions`. |
| `scripts/validate-csv.py`, `scripts/validate-agent-guide.py`, `scripts/generate-catalog-summary.py --check` | Root validators for the CSV files, the agent guide and the catalog summary. |
| `scripts/evaluate-relevance.py` | Relevance metrics against frozen cases and thresholds. |
| `scripts/smoke-domains.sh`, `scripts/smoke-stacks.sh` | Smoke tests for every search domain and stack. |
| `scripts/sync-release-version.mjs` | Writes a release version into all five manifests: `skill.json`, `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`, `cli/package.json` and `cli/package-lock.json`. With `--skill-only` it writes only the first three. |
| `scripts/refresh-google-fonts.py`, `scripts/refresh-icon-catalog.py` | Produce candidate catalog data for review. Promoting it into `src/ui-ux-pro-max/data/` needs the owner. |
| `cli/scripts/sync-assets.mjs` | Writes and checks every mirror (see Mirrors below). |

## Data flow

1. **CSV data.** `src/ui-ux-pro-max/data/*.csv` and `data/stacks/*.csv` are the databases (products, styles, colors, typography, charts, icons, UX guidelines, motion, reasoning rules, stack guidelines). `validate-csv.py` and `validate_data.py` guard their structure.
2. **Search.** `core.py` loads them and ranks rows with BM25 plus regex matching. `search.py` is the command over it. Domain auto-detection applies when `--domain` is omitted.
3. **Design system.** `design_system.py` runs several searches for one brief (product, style, color, landing, typography) and applies the reasoning rules. `palette.py` can rank or generate palettes from a brand color. The output is text, markdown, tokens (`--tokens dtcg` or `css`), a persisted `MASTER.md` and an optional `preview.html`.
4. **Pages.** `render_page.py` takes the design system for a brief, picks a template from the `template_*` registry, merges the content from JSON, and writes one self-contained HTML page. With `--design-theme <id>` (any id but
   `boring-default`) the page's existing CSS goes into `@layer uipro-base` and the theme into `@layer uipro-theme`, so the
   theme wins whatever the specificity; with no theme the output is byte-identical to the output before themes existed.
   `--motion-profile <id>` adds a motion profile the same way, in `@layer uipro-motion` after the theme (or unlayered
   without a theme), with its runtime inline for a page and in `assets/motion-profile.js` for a site.
5. **Sites.** `render_site.py` renders many pages with shared base, theme and interaction CSS, and adds navigation, layout, themes, shared data and the optional maintenance and 404 documents. A data folder (`config.json`, `content.json`, local assets) is the editable source.
6. **Local tools.** `site_workflow.py` builds, reviews and selects immutable versions of an export. `site_edit_workflow.py` applies field edits to a data folder and builds drafts through that workflow. `site_dashboard.py` (through `site_dashboard_projects.py`) and `site_mcp.py` drive the editing workflow from a browser and from an agent. `site_maintenance_preview.py` serves an exported site to check its maintenance behavior.

## Mirrors and what ships

`src/ui-ux-pro-max/` is the source of truth. Every other copy is a real file,
not a symlink, kept in step by `cli/scripts/sync-assets.mjs`. Run
`npm run sync:assets` in `cli/` to write the copies and `npm run check:assets`,
or `node cli/scripts/sync-assets.mjs --check`, to verify them. The "Check asset
sync" workflow enforces it. `.gitattributes` marks the generated copies so
reviews and language statistics treat them as generated.

| Copy | Source | Notes |
|---|---|---|
| `cli/assets/data`, `cli/assets/scripts`, `cli/assets/templates` | `src/ui-ux-pro-max/data`, `scripts`, `templates` | What the npm package bundles. |
| `.claude/skills/ui-ux-pro-max/data`, `.claude/skills/ui-ux-pro-max/scripts` | `src/ui-ux-pro-max/data`, `scripts` | What Claude Code loads from this repository. `SKILL.md` and `references/` there are hand-authored and not mirrored. |
| `cli/assets/skills/<six sub-skills>` | `.claude/skills/<six sub-skills>` | The one reverse direction: `banner-design`, `brand`, `design`, `design-system`, `slides` and `ui-styling` are edited under `.claude/skills/`. |
| `gallery/data/styles.csv` | `src/ui-ux-pro-max/data/styles.csv` | Style data for the gallery. |

The sync normalizes text to LF. It leaves out fonts, images, `__pycache__`,
`canvas-fonts` and coverage files, with one exception: the JPEGs directly under
`src/ui-ux-pro-max/scripts/template_media/` are copied byte for byte.

An install (`uipro init`) does three things. It renders the skill document for
the chosen platform from `src/ui-ux-pro-max/templates/` (26 platform configs in
`templates/platforms/`). It copies `data/` and `scripts/` from the bundled
assets, leaving out every `tests/` folder. It copies the six sub-skills. The npm
package `files` list also excludes `assets/**/tests/**`. The template and site
system is part of every install; whether to keep that is decision D7 in
[decisions.md](decisions.md).

### Version split

`skill.json`, `.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json`
are at 2.15.0, while `cli/package.json` and its lock file are at 2.5.0. This is
the release design inherited from upstream, not drift. `release.yml` runs
semantic-release, which publishes the CLI from `cli/` and has no plugin that
commits `package.json` back. `bump-versions.yml` then runs
`sync-release-version.mjs --skill-only` and opens a pull request that updates
only the skill manifests. The two numbers therefore advance separately. Whether
to keep it is decision D5 in [decisions.md](decisions.md).

## Test suites

| Suite | Where | Command (from the repository root) |
|---|---|---|
| Canonical Python tests, including the frozen search, pipeline and site baselines and the layer test | `src/ui-ux-pro-max/scripts/tests/` | `python -B -m unittest discover -s src/ui-ux-pro-max/scripts/tests -p "test_*.py"` |
| Search core only | same folder | `python -B -m unittest discover -s src/ui-ux-pro-max/scripts/tests -p "test_core*.py"` |
| Data validators and relevance | `scripts/`, `src/ui-ux-pro-max/scripts/validate_data.py` | `python scripts/validate-csv.py`, `python src/ui-ux-pro-max/scripts/validate_data.py`, `python scripts/validate-agent-guide.py`, `python scripts/generate-catalog-summary.py --check`, `python scripts/evaluate-relevance.py`, `bash scripts/smoke-domains.sh`, `bash scripts/smoke-stacks.sh` |
| Community docs | `scripts/tests/test_community_docs.py` | `python -B -m unittest scripts/tests/test_community_docs.py` |
| Release version updater | `scripts/tests/sync-release-version.test.mjs` | `node --test scripts/tests/sync-release-version.test.mjs` |
| Asset sync | `cli/scripts/sync-assets.mjs` | `node cli/scripts/sync-assets.mjs --check` |
| Mirrored skill suites | `.claude/skills/**` | `python3 -m pytest .claude/skills -v` (needs `pytest`) |
| CLI end to end | `cli/tests/e2e/` | `cd cli && npx playwright test` (needs `npm ci`) |
| Type check and build | `cli/` | `npm --prefix cli run typecheck`, `npm --prefix cli run build` |
| Gallery | `gallery/tests/` | `cd gallery && npm test && npm run build`, and `node --test gallery/tests/refactor-browser-baseline.test.mjs` with `UIPRO_REFACTOR_GALLERY_ROOT` set |
| Stack starter | `stack/tests/` | `node --test stack/tests/refactor-stack-baseline.test.mjs` with `UIPRO_REFACTOR_STACK_ROOT` set |
| Packed CLI smoke | `cli/scripts/smoke-tarball.mjs` | `npm --prefix cli run smoke:tarball` after the build (needs `npm ci`). It packs `cli/`, installs the tarball into an empty folder, runs `uipro init --ai codex` and one search through the installed script. Upstream added it in the third merge. |

`npm --prefix cli run verify:data` runs the validators, the canonical Python
suite, relevance, both smoke scripts and the asset check in one call. The Tests
workflow (`.github/workflows/tests.yml`) runs everything above except the
community docs test, which no workflow runs (it is outside the `test:python`
discovery path). It runs the packed CLI smoke as its own job, `tarball-smoke`,
on Ubuntu and on Windows. The workflow is the reference for the exact
invocations, including the environment variables.

### Running the suites on Windows

- Put Node first on `PATH` for every Python suite. Time-zone validation in `template_localized_value` falls back to the `node` executable when Python has no `tzdata` package, which is the normal case on Windows. Without either, tests in `test_template_localized_values.py` fail. The pipeline baseline also skips its Node cases when Node is not on `PATH`.
- Pass `--basetemp <a writable folder>` to `pytest` when the default temporary directory is not writable.
- A dashboard HTTP case can abort with `WinError 10053` in a full run. Rerun that case alone before treating it as a regression.
- With Node first on `PATH`, the mirrored skill suite at `bce1fb6` gave 684 passed, 1 skipped and 0 failed. The 8 failures seen earlier in `test_template_localized_values.py` came from this environment, not from the code. Whether a Python-only user without `tzdata` or Node should get a different result is decision D15 in [decisions.md](decisions.md).

## Frozen baselines

The `test_refactor_*_baseline.py` files and their fixtures freeze current
behavior. Change an expected output only for a behavior change that was decided
on purpose (see Owner Approval in [../CLAUDE.md](../CLAUDE.md)).

| Baseline | Test | What it freezes |
|---|---|---|
| `src/ui-ux-pro-max/scripts/tests/fixtures/refactor-search-baseline.json` | `test_refactor_search_baseline.py` | Search results per domain and stack, design-system output, and the command line. |
| `src/ui-ux-pro-max/scripts/tests/fixtures/refactor-pipeline-baseline.json` | `test_refactor_pipeline_baseline.py` | File and stack counts, release and asset pipeline behavior, and the smoke registry guard. Its Node cases are skipped when Node is not on `PATH`. |
| `src/ui-ux-pro-max/scripts/tests/fixtures/refactor-m943717d3-site.json` | `test_refactor_site_baseline.py` | Site export output. |
| `src/ui-ux-pro-max/scripts/tests/fixtures/relevance-thresholds.json` | `scripts/evaluate-relevance.py` | Relevance floors plus two fingerprints. |
| `cli/tests/fixtures/refactor-cli-baseline.json` (with `refactor-cli-probe.mjs`) | `cli/tests/e2e/refactor-cli-baseline.spec.ts` | Installer output and installed file digests. |
| `gallery/tests/refactor-gallery-browser.json` | `gallery/tests/refactor-browser-baseline.test.mjs` | Gallery and static preview browser behavior. |
| `stack/tests/refactor-stack-baseline.json` | `stack/tests/refactor-stack-baseline.test.mjs` | Stack setup and design-audit behavior. |

### Re-capturing

- **Search baseline.** Run `python -B src/ui-ux-pro-max/scripts/tests/test_refactor_search_baseline.py --capture > <file>`. Compare the output with `tests/fixtures/refactor-search-baseline.json` key by key and justify every key that moved.
- **Pipeline baseline.** There is no capture mode. Edit the expectation of the failing subtest by hand. Put Node on `PATH` first so the Node cases are not skipped.
- **Relevance.** `oracleFingerprint` follows the cases file. `runtimeFingerprint` comes from `runtime_fingerprint()` in `scripts/evaluate-relevance.py`. Then `python scripts/evaluate-relevance.py` must pass. Never lower a floor.
- **Node-only fixtures** (CLI, gallery, stack). The three test files have no capture mode. The actual values come from the Playwright or `node:test` assertion diff, and you edit the expected JSON by hand when the change was decided on purpose. For the CLI baseline the values can also come from `collectCliBaseline(packageDir, projectDir)`, exported by `cli/tests/fixtures/refactor-cli-probe.mjs`, after the `tsc` build that the spec performs. Running any of this needs `npm ci`, which needs owner approval (decision D9 in [decisions.md](decisions.md)). `refactor-cli-baseline.spec.ts` runs inside `cd cli && npx playwright test`, not as its own workflow step. The gallery and stack tests run as separate steps in `.github/workflows/tests.yml`. The `hash` of the installed tree can be cross-checked without a build: `docs/evidence/upstream-merge-2026-12-23/installer_hash.py` models the probe's manifest from Git objects (`python <that file> <rev>`). It matched the frozen and the hosted value at the third merge. It is a model, so it must follow any change to the installer or the probe, and it does not replace the probe.

### Expectations that moved with the upstream merge

The merge `c4be48c` of GitHub `main` (`968fb31`) moved these expectations. All
of the changes come from upstream. Two follow-up fixes followed on the integration
branch: `e338307` (the icon generator loads `.env` files when it is imported) and
`bce1fb6` (restores upstream's file mode for `core.py`). Decision D3 in [decisions.md](decisions.md)
covers the merge.

- `refactor-search-baseline.json`: a new key `search.stacks.pyside6-qss`; the "Available:" list in `search.edge.unknown-stack.error` gained `pyside6-qss`; the `search.domains.gsap` fingerprint moved because upstream added three rows to `motion.csv`; `design.default` and `design.tokenized` gained `lang` and `direction` keys. Their fingerprints equal the old values once those two keys are removed.
- `refactor-pipeline-baseline.json`: `csv-current` went from 35 to 36 CSV files, `semantic-current` from 22 to 23 stack files, `smoke-stacks-registry-guard` from 22 to 23 stacks, and `relevance-invalid-fixture` gained `pyside6-qss`.
- `relevance-thresholds.json`: the oracle fingerprint comes from `origin/main` and the runtime fingerprint was recomputed. No floor was lowered.
- `refactor-m943717d3-site.json` did not change.

The second merge `90ef2b8` brought in GitHub `main` at `8dcc92c` (one commit,
which adds the MiniMax Code platform as the 26th platform config). It moved one
expectation:

- `refactor-pipeline-baseline.json`: `agent-guide-current` now reports 26
  platforms instead of 25, because `scripts/validate-agent-guide.py` raised
  `PLATFORM_COUNT` with the new config.

The Node-only CLI installer baseline (`cli/tests/fixtures/refactor-cli-baseline.json`)
was re-captured on 2026-11-30, after `npm ci` became available (decision D9).
Each moved value was traced by running the probe against builds of `aa172c0`
(before both merges), `8c03c67` (after the first) and the current branch:

- `installed`, `updated` and `cancelledFiles`: 276 to 277 files and a new
  content hash. Both come from the first merge `c4be48c`: upstream added
  `data/stacks/pyside6-qss.csv` (the one new installed file) and changed the
  content of other installed files. `aa172c0` reproduces the old values exactly;
  `8c03c67` and the current branch give the new ones.
- The `Valid types` line of the three invalid-command cases gained `minimax`,
  from `8dcc92c`.

The probe compares installed text files with LF line endings. Until `65033d4`
it hashed the seven bundled `.cjs` files as raw bytes; Git stores them with LF,
but a Windows checkout (`core.autocrlf=true`) has CRLF, so the hash recorded in
`801581b` held only on Windows. Since `65033d4` `.cjs` is normalized like the
other text types, and a CRLF and an LF checkout give the same hash.

### Expectations that moved with the third upstream merge

The third merge `04d6516` brought in GitHub `main` at `96cb393` (71 commits
after `8dcc92c`). All of the changes below come from upstream. Each was traced
by running the same probe on upstream's own tree at every commit between
`8dcc92c` and `96cb393` and noting where the value changed. The expectations
moved in `4defa47`, apart from the relevance fingerprint, which is part of the
merge commit. One follow-up fix followed on the integration branch: `54c57d4`
(`template_brand_profile` annotates with `typing.Union`, because upstream's
`b423bd5` added a test that rejects `str | Path` annotations, which Python 3.9
cannot evaluate). Upstream added no top-level module under
`src/ui-ux-pro-max/scripts/`, so the layer table did not change. Decision D3 in
[decisions.md](decisions.md) covers this merge as well.

- `refactor-search-baseline.json`: 6 of its 135 entries moved.
  - `design.default`: `49ae512` adds the `ui_direction` key. `b37ebc7` adds
    the `dial_conflicts` key and `source_derivations.pattern`, and for the
    query "SaaS operations dashboard" it now selects the app-shell pattern and
    Flat Design, where it selected Hero + Features + CTA and Glassmorphism.
  - `design.tokenized`: the same new keys (`49ae512`, `b37ebc7`). The style,
    pattern and tokens of this query did not change.
  - `cli.design-cli.stdout`: `b37ebc7`, the app-shell pattern for "operations
    dashboard".
  - `cli.persisted-outputs`, file `design-system/phase-one/preview.html`:
    `49ae512`, which adds `dir="auto"` to the two project headings and a
    `[dir="auto"]` rule.
  - `search.stacks.nuxt-ui`: `b8226e2` raises "Applies To" from Nuxt UI 4.12.0
    to 4.13.3 and refreshes rows of `nuxt-ui.csv`, which shifts scores.
  - `search.stacks.threejs`: `8b1c526` changes a Docs URL, and `8b5fb8c`
    rewrites the pointer snippets in `threejs.csv`, which shifts the scores of
    the same two rows.

  For five of the six, upstream's tree gives the fork's old value at `8dcc92c`
  and the fork's new value at `96cb393`. The sixth, `preview.html`, differs
  from upstream's because the fork has its own preview shell; its change holds
  only the three lines from `49ae512`.
- `refactor-pipeline-baseline.json`: 5 of its 53 cases moved.
  - `brand-sync-conflict` and `tokens-css-write`: `10228aa` (dark starter
    colors for cards and secondary buttons) changes the starter tokens and the
    CSS written from them.
  - `brand-sync-forced`: `10228aa`, then `0c17f2c` (a sync keeps the brand
    name and the coral, purple and mint palettes).
  - `cip-no-images`: `96cb393`. The message now reads "No PNG, JPEG or WebP
    images found". The exit status stays 1.
  - `slide-render-html`: `80fd422` links `design-tokens.css` relative to the
    folder the deck is saved in. See the note on `<deck-to-repo>` below.
- `relevance-thresholds.json`: the runtime fingerprint was recomputed
  (`4ec66e62…`), because upstream changed `core.py`, `design_system.py` and
  data files. The oracle fingerprint and all 24 floors are unchanged, and the
  metrics equal those before the merge. No floor was lowered.
- `refactor-m943717d3-site.json` did not change. Upstream's `49ae512` put its
  `[dir="auto"] { unicode-bidi: isolate; }` rule into `specimen_base_css`,
  which the fork's template pages and site exports share with the preview.
  Taking it there would have moved 3 of the 1,108 site values (`assets/base.css`
  twice and one page) for pages that have no `dir="auto"` element. The merge
  writes the rule into the preview document only, so template output stays
  byte-identical.

**The `<deck-to-repo>` placeholder.** Since `80fd422` the route from the deck
to `design-tokens.css` depends on where the deck is saved: a relative path
when the scratch folder and the repository are on one volume, a `file:` URI
when they are on different Windows drives. `test_refactor_pipeline_baseline.py`
now replaces that route with `<deck-to-repo>` before hashing and freezes the
rest of the deck, which is byte-identical to the deck before the merge. The
case passes with the scratch folder on the repository's volume and on another
one.

**The CLI installer baseline.** `cli/tests/fixtures/refactor-cli-baseline.json`
moved in one value, held in three places: the `hash` of `installed`, `updated`
and `cancelledFiles` went from `c1d8a7fa…` to `1aaf2ca3…`. `count` stays 277,
and no message and no other key changed. The value comes from the assertion
diff of the hosted Tests workflow on pull request #3 (run 51451167174, head
`89a60d1`), which failed in this one test with the same diff in all three
attempts. It was also checked without a build:
[installer_hash.py](evidence/upstream-merge-2026-12-23/installer_hash.py)
rebuilds the installed tree from Git objects and hashes it as the probe does.
It gives the old frozen value at `7b1ed4a` and the hosted value at `89a60d1`,
and it shows where the hash moved:

- At the merge `04d6516`, 24 of the 277 installed files changed. 22 of them
  have exactly upstream's content: 15 files of the sub-skills `brand`,
  `design`, `design-system` and `ui-styling`, and 7 files of the main skill
  (`catalog-summary.json`, `data-provenance.json`, the stack CSVs
  `jetpack-compose`, `nuxt-ui`, `swiftui` and `threejs`, and
  `validate_data.py`). The other two carry both sides: `preview.py`, resolved
  by hand as described above, and the installed rule file, which is rendered
  from `skill-content.md` (upstream `b37ebc7`, `a3cceff`, `435d25c`). 35
  upstream commits touch these 24 files;
  [installer-hash.txt](evidence/upstream-merge-2026-12-23/installer-hash.txt)
  names them for each file.
- At `54c57d4`, one more file changed: `template_brand_profile.py`. This is
  the fork's own Python 3.9 fix, which upstream's test from `b423bd5` required.

`search.py`, `design_system.py`, `core.py` and `cip/render-html.py` also changed
in the merge. They do not move this value, because the probe hashes them
through the fixed digests in its `copiedInputs` list.

**The other Node-only baselines held.** Because the installer test failed, the
hosted run on `89a60d1` skipped the four steps after it. The next run, on
`24d8aa9` (Tests run 51453847676), passed every step: CLI Playwright with the
new installer hash (85 of 85), the gallery tests (22 of 22) and build, the
gallery browser baseline (2 of 2) and the stack baseline (2 of 2). Neither
`gallery/tests/refactor-gallery-browser.json` nor
`stack/tests/refactor-stack-baseline.json` moved, although upstream changed
components and filters under `gallery/`.

### Expectations that moved with the template visual upgrade

The design theme work of 2026-12-01 (branch `feat/template-visual-upgrade`) moved one
frozen value, on purpose: the installer now ships the theme system.

- `refactor-cli-baseline.json`: `installed`, `updated` and `cancelledFiles` went from
  277 to 287 files, with hash `5add58d3…` instead of `c1d8a7fa…` (285 files after the first
  round of 60 decorations, 286 after the delights module). The 10 new installed files are
  `template_themes.py`, `template_theme_atelier.py`, `template_typography.py`,
  `template_typography_roles.py`, `template_decorations.py` and its four family
  modules, and `template_motion_profiles.py`; the content of `preview.py`, `render_page.py`, `render_site.py` and
  `site_theme.py` changed too. Their tests are not installed.
- The hardening round of the same day moved it again, from 287 to 294 files, with hash
  `4c32ae6d…` instead of `5add58d3…`. The 7 new installed files are `template_selectors.py`,
  `template_decoration_sets.py`, `template_materials.py`, `template_describe.py`,
  `template_theme_intaglio.py`, `template_theme_clay.py` and `template_theme_prism.py`; the
  content of `render_page.py`, `render_site.py`, `template_themes.py`,
  `template_theme_atelier.py`, `template_decorations.py` and three of its family modules
  (`template_decorations_delights.py`, `template_decorations_dividers.py`, `template_decorations_accents.py`)
  changed too. The values
  come from the assertion diff of `refactor-cli-baseline.spec.ts` on the installed Edge, and
  only those six lines moved; the whole CLI suite then passed (63 tests).
- Decision D18 (2026-12-02) moved it once more, to hash `bddf80de…` (still 294 files): the
  content of `template_theme_atelier.py`, `template_theme_clay.py` and `template_theme_prism.py` changed when
  their default motion profile became `still`. Only the three hash lines moved, and the suite passed again.
- The merge `bc62d2e` (2026-12-23) joined this line with the third upstream merge: 294 files with hash `bddf80de…` and
  277 files with hash `1aaf2ca3…` became 294 files with hash `e991be67…`. No file is new; the content is that of both sides.
- The review fixes of pull request #5 (2026-12-24) moved the hash to `1a96c6e9…`, still 294 files: the content of
  `core.py` and of the theme, decoration, motion and site modules changed. The value comes from
  `docs/evidence/upstream-merge-2026-12-23/installer_hash.py`, which models the installer from Git objects.
- The starter pages (2026-12-24, [templates/starters.md](templates/starters.md)) moved it to 309 files with hash `fb960506…`: the fifteen
  `template_starter*.py` modules are new, and the content of `render_page.py` and `template_describe.py` changed. No page of a
  library template changed. The value came from the same model, and the hosted checks of `b5641d2` confirmed it.
- The first review fixes of pull request #6 (2026-12-25) moved the hash to `a3e277df…`, still 309 files: the content of five
  `template_starter*.py` modules changed (notes that somebody wrote are kept, and a payment in another currency is not subtracted). Its hosted checks confirmed it.
- The new design of the printed starter pages and the repairs of the independent review (2026-12-25) moved the hash to `5f8bb946…`,
  still 309 files: the content of twelve `template_starter*.py` modules changed. No page of a library template changed.
- `relevance-thresholds.json`: the runtime fingerprint went from `4ec66e62…` to `f975167d…`, because the synonym lookup in
  `core.py` became faster. The search results are the same, and no floor changed.
- `refactor-m943717d3-site.json`, `refactor-search-baseline.json`,
  `refactor-pipeline-baseline.json` and the gallery and stack baselines did not change:
  with no theme and no new flag, page and site output is byte-identical.

### Platform-neutral baselines

The first hosted CI run (Ubuntu, CPython 3.15.2) showed that two frozen values
had been captured with Windows path separators. Since `65033d4` the search
baseline writes paths under its `<workdir>` placeholder with forward slashes,
and the site probe does the same for paths under `<workspace>` anywhere in a
recorded value. A capture on Windows therefore matches a run on Linux. When you
re-capture on Windows, check the result for backslashes after a placeholder.
