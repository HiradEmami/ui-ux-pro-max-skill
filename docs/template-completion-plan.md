# UI/UX Pro Max template completion plan

> Evidence paths written as `out/...` are local-only. Git ignores `out/`, so they exist only in a checkout that still holds those files. See [the docs index](README.md).

Complete the three deferred features in order. Start with reusable search and
filtering, add a maintenance page, then extend localization. Each phase ends
with a runnable example and recorded verification so another session can
continue from the first unchecked item.

## Start here

- [x] Read [the repository guidance](../CLAUDE.md) and check the branch and
  working tree with `git status --short`. Preserve existing work.
- [x] Start at the first phase whose **Definition of Done** is incomplete.
  Read the linked code and tests and reproduce the starting behavior before
  changing it.
- [x] Use a scratch project with `config.json` for settings and `content.json`
  for authored text and data. Use the normal renderer and local draft workflow.
  Record the fixture path and command in the phase so the next session can
  reproduce the result. [Data folders and local workflows](templates/README.md)
- [x] Make canonical changes under `src/ui-ux-pro-max/`. Synchronize the touched
  files to the existing CLI and Claude mirrors. Any newly imported code,
  dependencies (including transitive dependencies), data, and assets must be
  MIT or Apache-2.0. Check the license before selecting an import and before
  merging.

Run these checks from the repository root when closing a phase.

```sh
node cli/scripts/run-python.mjs -B -m unittest discover -s src/ui-ux-pro-max/scripts/tests -p 'test_*.py'
node cli/scripts/sync-assets.mjs --check
git diff --check
```

Record the command and outcome, the browser and viewport used, and any
remaining limitation under **Completion evidence**. Mark a checkbox after
its result has been verified. At a session handoff, leave the next unchecked
item and its blocker, if there is one.

## Fieldwork integration and catalog review

The live ownership and approval record is the [Fieldwork template review ledger](template-catalog-fieldwork-ledger.json).
It records each template’s primary task, source, built preview, design review,
responsive checks, and interaction evidence. Reopen its approval when an
authored style, generated stylesheet, or shared renderer change affects the
built page.

See [Template motion](template-motions.md) for the 100 interaction patterns,
data configuration, and host event contracts.

Edit the Fieldwork bundles under `projects/fieldwork-supply/data` and
`projects/fieldwork-operations/data`. Both use separate `config.json` and
`content.json` files and local media. The delivery book accepts an optional
`cover_image` with a relative `src` and useful `alt` text.
[Store config](../projects/fieldwork-supply/data/config.json) ·
[Operations config](../projects/fieldwork-operations/data/config.json)

| Style change | Editable source |
| --- | --- |
| Shared brand, colors, and typography | `styles/site-custom.css` |
| A shared component variation on one page | `styles/<slug>/inherited-overrides.css` |
| Composition unique to one page | `styles/<slug>/page-custom.css` |

The renderer emits base, theme, interaction, and page styles. Template-specific
defaults are emitted in generated page CSS. Authored page composition takes
precedence and keeps the approved Fieldwork pages reproducible. Keep author
changes in the data folder and rebuild the output with the normal renderer.

```powershell
python -B src/ui-ux-pro-max/scripts/render_site.py --data-dir projects/fieldwork-supply/data --output-dir out/fieldwork-store-review
python -B src/ui-ux-pro-max/scripts/render_site.py --data-dir projects/fieldwork-operations/data --output-dir out/fieldwork-operations-review
```

### Fieldwork completion evidence

- [x] The canonical rebuild matched 31 approved HTML and stylesheet files byte for byte across Store C and Release Operations. All 32 benchmark visits passed in Edge at 390 and 1,440 pixels in light and dark mode. The workflow checks passed for product to local test checkout, the Costs action, catalog search and chapter navigation, print, and Persian RTL. The standalone catalog rendered with and without a local cover. Benchmark identity (`out/fieldwork-integration/benchmark-identity.json`) · Browser visits (`out/fieldwork-integration/benchmarks-verified.json`) · Workflow checks (`out/fieldwork-integration/benchmark-workflows-verified.json`)
- [x] All 201 registry keys were reviewed for their main task at desktop and mobile sizes across three Sol xhigh lanes. The catalog covers 69 public templates, 76 workspace templates, and 56 reports and utility templates. All 1,005 final Edge cases passed the viewport, navigation, local asset, and error checks, with zero flags for sampled text and action contrast. Each key has a case with JavaScript disabled. The report lane’s 56 outputs were reopened after the last stylesheet change. [Review ledger](template-catalog-fieldwork-ledger.json) · Browser matrix (`out/fieldwork-integration/catalog-release-verified.json`)
- [x] Replacement-data checks covered a long German title and action, a Persian RTL catalog, empty and full dashboard states, sparse documentation, and a full timetable. The redesigned catalog can be filtered and opened locally. The comparison page includes all three approved benchmarks and 18 before-and-after examples built with identical input data. Replacement data (`out/fieldwork-integration/reports-variants-evidence/checks.json`) · Dashboard states (`out/fieldwork-integration/workspaces-dashboard-states.json`) · Gallery (`out/fieldwork-integration/index.html`) · Comparisons (`out/fieldwork-integration/compare.html`)
- [x] Both distribution mirrors match canonical sources under the asset synchronizer’s line-ending rules. Smoke exports through the CLI mirror and installed-skill mirror matched the corresponding canonical operations and standalone catalog files. Asset sync (`out/fieldwork-integration/asset-sync.txt`) · Source hashes (`out/fieldwork-integration/mirror-sha256.json`)
- [x] The final renderer suite passed 491 tests and skipped one because the Windows test process lacked permission to create symbolic links. All 36 focused benchmark tests and `git diff --check` passed. Final suite (`out/fieldwork-integration/full-suite-final.txt`) · Focused tests (`out/fieldwork-integration/benchmark-regressions.txt`)

## Phase 1 — Reusable search and filtering

### Goal

Let a site author add search and filters to a specific table, list, or product
grid. Existing search covers page or template navigation. The reusable preset
registry is the starting point for filtering the records inside a page.
[Site index search](../src/ui-ux-pro-max/scripts/render_site.py)
· [Preset registry](../src/ui-ux-pro-max/scripts/template_presets.py)
· [Collection renderers](../src/ui-ux-pro-max/scripts/template_library.py)

### Implementation checklist

- [x] Add an opt-in collection-controls preset with one stable target key.
  Put the target, searchable field IDs, and enabled facet IDs in page
  configuration. Put authored labels and record values in the data bundle.
  Validate that the target and fields exist and that record and facet keys
  are unique where required.
- [x] Adapt the table, list, and product-card renderers to provide explicit
  record bindings. Search the declared fields with trimmed, case-insensitive
  text matching. Use exact facet values, with one selected value per facet
  and AND semantics across the query and facets. Keep the authored item order.
- [x] Use native inputs, selects, and a clear button. Attach the local
  interaction script only on pages that opt in. Scope it to its own
  collection, provide a result count and polite status announcement, and
  distinguish an authored empty collection from a query that finds nothing.
- [x] Keep the full collection readable with JavaScript disabled. Keep
  cross-page pagination links operational and make clear that the preset
  searches the records rendered on the current page.
  [Table preset](../src/ui-ux-pro-max/scripts/template_preset_table.py)
  · [Pagination preset](../src/ui-ux-pro-max/scripts/template_preset_pagination.py)
- [x] Connect the preset to the normal site export and local draft preview.
  Use the existing locale system for generated labels and keep item metadata
  stable across preview, activation, and rollback.

### Acceptance criteria

- [x] A three-item product grid contains **Desk Pad** and **Notebook** under
  Work and **Cable Clips** under Accessories. Searching for `  PAD  ` with
  Work selected shows Desk Pad and a count of one. Switching to Accessories
  shows the no-match state. Clear restores the three cards in source order.
- [x] Two collections on one page work independently. Applying a table
  filter leaves the other collection intact. An unknown target or facet
  produces a validation error before the draft can replace the active version.
- [x] The controls can be reached and used by keyboard at 320 and 1440
  pixels in English and Persian RTL. The result count updates, focus stays on
  the control in use, and the page has no horizontal overflow. With scripts
  disabled, the records and existing pagination links are usable.

### Definition of Done

- [x] The table, list, and product grid each have a reproducible fixture.
  Automated tests cover combined matching, reset, two targets, empty and
  no-match states, and invalid configuration. Existing preset and navigation
  regressions pass. [Preset tests](../src/ui-ux-pro-max/scripts/tests/test_template_presets.py)
  · [Navigation preset tests](../src/ui-ux-pro-max/scripts/tests/test_template_navigation_presets.py)
- [x] Usage documentation shows the target and data contract, a working
  example, the current-page search boundary, and the no-script behavior.
- [x] Acceptance cases and shared checks pass. Completion evidence is recorded.

### Configure a collection

Add a preset to a page's `presentation.presets` in `config.json`. Give the
target catalog section an explicit content key, or use the key of a table
preset. This example binds search and a category filter to a product grid.

```json
{
  "preset": "collection-controls",
  "key": "product-search",
  "target": "products",
  "search_fields": ["title"],
  "facets": ["category"]
}
```

Put the corresponding entry in that page's `presets` object in
`content.json`. Give each row a stable record ID and keep the records in the
same order as the target's rows. A facet value must appear in its options.

```json
{
  "product-search": {
    "title": "Find a product",
    "facet_labels": {
      "category": {
        "label": "Category",
        "options": {"work": "Work", "accessories": "Accessories"}
      }
    },
    "records": [
      {"id": "pad", "facets": {"category": "work"}},
      {"id": "notebook", "facets": {"category": "work"}},
      {"id": "cable-clips", "facets": {"category": "accessories"}}
    ]
  }
}
```

Table fields are `column-1`, `column-2`, and so on. Lists use `title` and
`description`. Product grids also support `price`. Queries combine with
every selected facet and keep the target's original order. Each preset
searches one collection on the current page. Pagination continues to open
other pages. With JavaScript disabled, the records and links remain visible
and the interactive controls are hidden.

Run the fixture with a new output path, then open its site index.

```sh
python -B -c "import sys; from pathlib import Path; sys.path.insert(0, 'src/ui-ux-pro-max/scripts/tests'); from test_template_collection_controls import collection_bundle, export_site_data; root = Path('out/collection-plan'); root.mkdir(parents=True); collection_bundle(root / 'data'); print(export_site_data(root / 'data', root / 'site'))"
```

[Runnable English and Persian fixture](../src/ui-ux-pro-max/scripts/tests/test_template_collection_controls.py)

**Completion evidence** — 2026-11-28

- The canonical collection fixture passed four tests through the data
  renderer and draft workflow. It covers stable record bindings, the
  authored empty state, bad targets and fields, duplicate record IDs,
  unknown facet values, activation, and rollback.
- Edge 158 passed four loopback browser cases at 320 and 1440 pixels with
  English LTR and Persian RTL. Keyboard focus reached search, category,
  and clear in order. Typing the query and selecting a category with
  arrow keys gave one match, switching category gave the no-match message,
  and pressing Space on Clear restored the authored order. Table and list
  filtering worked independently. Horizontal page overflow was zero.
- With JavaScript disabled, all records remained visible and the native
  pagination link opened the Persian page.
- The 16 preset tests and seven visual-component tests passed. The two
  asset mirrors and whitespace checks passed. The full Python suite
  completed with 449 cases and one skip.

## Phase 2 — Maintenance page

### Goal

Give a site a branded page for scheduled downtime and a documented way to
serve it as HTTP 503. Use the existing optional 404 page as the example for
site-level configuration and local rendering. [404 renderer](../src/ui-ux-pro-max/scripts/site_not_found.py)
· [Site export](../src/ui-ux-pro-max/scripts/render_site.py)

### Implementation checklist

- [x] Add an optional site-level maintenance setting that exports
  `maintenance.html`. Keep authored title, message, optional recovery
  estimate, and optional status link in `content.json`. Follow the existing
  path and link validation. Omit the estimate when the owner has none.
- [x] Reuse the site brand, theme assets, locale, and direction. Render a
  readable page from disk with native links and styles. Resolve its
  assets in root hosting, a configured mount such as `/manual/`, and file
  preview. Keep the normal pages and configured 404 available in the export.
- [x] Provide one reproducible local HTTP example and instructions for
  setting up the same behavior on a compatible host. The host serves the
  maintenance document with 503 on managed page routes while maintenance
  is enabled. Keep the page's assets and any configured status route
  available. If the owner supplies a retry interval, send a valid
  `Retry-After` header. Turning maintenance off restores normal routing.
  [HTTP 503 and Retry-After](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.6.4)
- [x] Expose the artifact through the existing local preview or export
  path. Treat exporting the page and activating host maintenance as
  separate actions.

### Acceptance criteria

- [x] An existing bundle without maintenance configuration exports normally.
  Enabling the feature adds a previewable `maintenance.html`. A Persian
  example shows the site brand, RTL layout, and configured message. With
  no recovery estimate configured, the page displays its message and status
  link without an estimated return time.
- [x] The local HTTP example returns 503 for GET and HEAD on a normal
  route and a nested route while enabled. GET shows the maintenance page.
  HEAD has no body. Its CSS loads and a configured retry interval appears
  as a valid header. A case without an interval omits that header.
- [x] Turning maintenance off restores 200 for an existing page and 404 for
  a missing page. Root and `/manual/` hosting and local file preview load
  the correct assets. The dashboard can preview the draft before activation.

### Definition of Done

- [x] Renderer and routing tests cover opt-in and disabled modes, invalid
  input, path resolution, status codes, and recovery. Existing 404
  tests pass. [404 tests](../src/ui-ux-pro-max/scripts/tests/test_site_not_found.py)
- [x] Documentation provides the data-folder example, the HTTP example
  commands, the host configuration steps, and the steps to restore normal
  routing.
- [x] Acceptance cases and shared checks pass. Completion evidence includes
  the observed HTTP status and headers.

### Configure and verify the maintenance page

Add a top-level setting to an existing site in `config.json`. Use `"/"` at
the host root, a prefix such as `"/manual/"` for a mounted site, or
`null` for a file-only export.

```json
{"maintenance": {"base_path": "/manual/"}}
```

Add the copy in `content.json`. An omitted recovery estimate leaves the
date or time out of the page. The status URL can be HTTPS or a file path
relative to the site root.

```json
{
  "maintenance": {
    "title": "Scheduled maintenance",
    "message": "We are upgrading the workspace. Please check back later.",
    "status_url": "pages/status/index.html"
  }
}
```

Export the bundle with `render_site.py --data-dir`. Open
`maintenance-preview.html` directly from disk for a hosted export, or
`maintenance.html` for a file-only export. The local dashboard also shows a
maintenance preview link for the active or draft version.

For the mounted example, run these commands from the repository root
with new source and export paths. The fixture generates a site with a
status page and a configured 404.

```sh
python -B -c "import sys; from pathlib import Path; sys.path.insert(0, 'src/ui-ux-pro-max/scripts/tests'); from test_site_maintenance import maintenance_bundle; root = Path('out'); root.mkdir(exist_ok=True); maintenance_bundle(root / 'maintenance-data')"
node cli/scripts/run-python.mjs -B src/ui-ux-pro-max/scripts/render_site.py --data-dir ./out/maintenance-data --output-dir ./out/maintenance-site
node cli/scripts/run-python.mjs -B src/ui-ux-pro-max/scripts/site_maintenance_preview.py ./out/maintenance-site --mount /manual/ --maintenance --retry-after 120 --status-path pages/status/index.html
```

From another terminal, check both GET and HEAD and the asset and status
paths. Omit `--retry-after` on a second run to verify the header is absent.

```sh
curl -i http://127.0.0.1:8766/manual/index.html
curl -I http://127.0.0.1:8766/manual/pages/overview/index.html
curl -I http://127.0.0.1:8766/manual/maintenance.css
curl -I http://127.0.0.1:8766/manual/pages/status/index.html
```

Stop the local example and run the same command with `--maintenance`
and `--retry-after 120` removed. The overview should return 200 and a
missing page should return 404. On a real host, enable the equivalent
route rule during downtime. Serve the maintenance artifact internally
with status 503, exempt shared assets, the maintenance stylesheet, and
the status route, and add `Retry-After` only when you have an interval.
Disable the rule to restore normal page and 404 handling. These example
commands only serve files on loopback.

[Reproducible Persian bundle and HTTP tests](../src/ui-ux-pro-max/scripts/tests/test_site_maintenance.py)

**Completion evidence** — 2026-11-28

- Five maintenance tests passed. The Persian export kept its brand and
  RTL layout, showed the configured message and status link, and omitted
  the return estimate. The disabled export kept the original pages
  and 404. Invalid input left the output folder untouched.
- A loopback host returned 503 for GET and HEAD on the site and a nested
  page at both `/` and `/manual/`. HEAD returned an empty body. The host
  returned `Retry-After: 120` when configured and omitted the header on the
  second run. The base, theme, and maintenance stylesheets and status
  page returned 200. Disabling maintenance restored 200 and 404.
- Edge 158 opened the relative-path preview from disk at 320 and 1440
  pixels, loaded all three stylesheets, and followed the status link.
  The dashboard served the draft preview and its styles before activation.
- Six existing 404 tests and 12 dashboard tests passed. Asset parity,
  whitespace, and dashboard script syntax checks passed. The full Python
  suite completed with 454 cases and one skip.

## Phase 3 — Language packs and locale-aware values

### Goal

Add Spanish and French to the eight existing generated interface language
packs. Format explicit numbers, money, and dates with the requested locale.
Start with dashboard metrics, pricing and costs, and report deadlines.
[Locale resolver and label packs](../src/ui-ux-pro-max/scripts/template_locale.py)
· [Pricing preset](../src/ui-ux-pro-max/scripts/template_preset_pricing.py)
· [Dashboard and report presets](../src/ui-ux-pro-max/scripts/site_presets.py)

### Implementation checklist

- [x] Inventory generated labels in site navigation, the delivery catalog,
  and reusable presets, including the Phase 1 and 2 controls. Add and review
  Spanish and French packs against that inventory. Keep the eight existing
  packs and document the coverage of the English/Persian editor separately.
- [x] Use the existing locale resolver for document metadata, direction,
  and label fallback. Preserve each page's regional tag and direction
  override. Resolve a regional tag such as `fr-CA` to French labels while
  retaining that tag for formatting.
- [x] Document an explicit typed-value format and validate it at the opted-in
  rendering surfaces. Use finite numbers, a decimal amount with an explicit
  currency code, or an ISO calendar date or timestamp. Preserve raw data and
  keep authored strings as authored. Define a deterministic Gregorian
  date-only display. Require an explicit display time zone for timestamps.
- [x] Use a shared, conditional local formatter and native `Intl` formatting
  where appropriate. Output meaningful plain-text fallbacks in HTML for
  browsers with scripts disabled. Keep currency codes and time-zone
  information available in the fallback. Preserve the raw data in the
  preview, activation, and rollback workflow.
  [ECMAScript internationalization specification](https://tc39.es/ecma402/2026/)

### Acceptance criteria

- [x] Spanish and French fixtures show translated navigation, delivery
  catalog controls, and labels for search and maintenance. A French
  regional tag still receives French labels. An unbundled locale keeps
  its document tag and uses the documented label fallback. The existing
  eight packs and an explicit RTL override still work.
- [x] The same typed metric renders with different number separators in
  `en-GB` and `fr-FR`. Zero and negative values are readable. JPY and KWD
  display the expected currency precision without changing the source
  amounts or converting them.
- [x] `2026-01-01` remains the same calendar day in different browser time
  zones. `2026-01-01T00:30:00Z` can display December 31 in
  `America/Los_Angeles` and January 1 in UTC when those zones are specified.
  Invalid dates, malformed currency codes, and invalid time zones produce
  validation errors.
- [x] Values remain readable offline and with scripts disabled. A legacy
  authored price or deadline string displays as supplied. The same source
  data can render with different locales on two pages, and rollback restores
  the earlier display settings and values.

### Definition of Done

- [x] Translation coverage and formatting rules are documented with
  supported tags, fallbacks, field examples, and the calendar and time-zone
  contract. A review checks the new labels and tests retain the existing
  locale matrix. [Locale tests](../src/ui-ux-pro-max/scripts/tests/test_template_locale.py)
  · [Site locale tests](../src/ui-ux-pro-max/scripts/tests/test_site_locales.py)
- [x] Tests cover the typed-value fixtures and unchanged legacy strings.
  Render one combined local site with all three phases and verify it with
  keyboard, on a narrow viewport, and in RTL. Verify that the ordinary
  local draft, activation, and rollback flow still works.
- [x] Acceptance cases and shared checks pass. Completion evidence is recorded.

### Configure locale and values

Generated site pages, the Product Delivery Catalog, and preset controls
include UI copy in `en`, `fa`, `ar`, `he`, Simplified Chinese `zh`,
`ja`, `hi`, `de`, `es`, and `fr`. Set `language` in `config.json` for
the site or in a page's configuration. A regional tag such as `fr-CA`
uses the French UI copy and keeps the full tag for formatting and document
metadata. Unbundled UI packs use English labels with the appropriate
language attribute. Set `rtl` on the site or page to override direction.
The local dashboard and visual editor interface supports English and
Persian. Authored text and template sample copy keep their supplied wording.

Use a typed object in a supported value field to opt in to formatting.
The original value remains available in the data bundle and the HTML.

```json
{"type": "number", "value": 12345.5}
{"type": "money", "value": "1200.125", "currency": "KWD"}
{"type": "date", "value": "2026-01-01"}
{"type": "timestamp", "value": "2026-01-01T00:30:00Z", "time_zone": "America/Los_Angeles"}
```

Use number and money objects for dashboard metrics and catalog stats, money
for prices, date or timestamp for timeline dates, and any of the four types
for table data cells or the values in facts and order summaries. Existing
strings such as `"$12 per seat"` continue to display as supplied. Money uses
a decimal string and a three-letter uppercase currency code. Formatting
uses each currency's display precision and keeps the original amount.

Calendar dates use the Gregorian calendar and keep their date across
browser time zones. Timestamps require seconds, an explicit offset in
the instant, and `UTC` or an IANA area/location display zone. During export,
named zones are validated using Python's system time-zone data or the
installed Node.js runtime when system data is unavailable. The local
formatting script is included only on pages with typed values. Without
the script, the HTML shows the raw number, currency code, or date and zone.
[Python zone data sources](https://docs.python.org/3/library/zoneinfo.html#data-sources)

To reproduce the combined fixture and open it locally, run the following
from the repository root with a new output path in place of
`out/combined-template-plan`.

```sh
python -B -c "import sys; from pathlib import Path; sys.path.insert(0, 'src/ui-ux-pro-max/scripts/tests'); from test_template_localized_values import combined_bundle, export_site_data; root = Path('out/combined-template-plan'); root.mkdir(parents=True); combined_bundle(root / 'data'); print(export_site_data(root / 'data', root / 'site'))"
```

The fixture includes the independent collection controls, the French
maintenance page, two localized copies of the same dashboard measure, and
a report with calendar dates, zoned timestamps, and authored text.
[Combined fixture and validation tests](../src/ui-ux-pro-max/scripts/tests/test_template_localized_values.py)

**Completion evidence** — 2026-11-28

- Five combined fixture tests and 15 existing locale and control tests
  passed. The price and date fields reject malformed input before output.
  Spanish and French navigation, catalog controls, and new phase labels
  are present. The regional tag, English fallback for unbundled UI copy,
  previous locale matrix, and independent direction are covered. All 33
  generated label groups retain their required fields and placeholders.
- Edge 158 rendered the same value as `12,345.5` under `en-GB` and
  `12 345,5` under `fr-FR`. Zero and negatives remained legible. JPY
  used no fractional digits and KWD used three. Currency values remained
  unchanged in the input and the HTML data attributes.
- The date-only value stayed January 1 with both Los Angeles and Tokyo
  as the browser zone. The same instant displayed December 31 at 16:30
  in the chosen Los Angeles zone and January 1 at 00:30 in UTC.
- The combined export worked from disk. At 320 pixels, Persian RTL
  search was keyboard-operable without page overflow. The French
  maintenance page and the French and Spanish catalog controls rendered.
  With JavaScript disabled, raw values and authored legacy wording
  remained readable.
- An ordinary local draft changed a shared metric and one page's
  language. Activation selected the draft and rollback restored both
  values. Both asset mirrors and whitespace checks passed. The full
  Python suite completed with 459 cases and one skip.
