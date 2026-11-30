# Template catalog redesign

## Status after closure

*Note added 2026-11-30. The original text below is unchanged.*

- "Six bundled sample photographs" below describes the set at the time of this record. The catalog now
  ships 12 JPEGs (row S5 in [evidence.md](evidence.md)).

> Evidence paths written as `out/...` are local-only. Git ignores `out/`, so they exist only in a checkout that still holds those files. See [the docs index](README.md).

The redesign covers all 201 existing template keys. The standard page and site
renderers still accept `config.json`, `content.json`, and local assets. The
default layouts now lead with the job of the page. A store shows products and
prices, a workspace gives actions and metrics their own space, and a report
puts decisions, evidence, and references in reading order.

Open the local gallery (`out/catalog-redesign/index.html`) ·
Before and after (`out/catalog-redesign/compare.html`) ·
Final per-template ledger (`out/catalog-redesign/template-acceptance.json`)

## Coverage

| Track | Redesigned | Rendered | Opened in Edge | Visually reviewed |
| --- | ---: | ---: | ---: | ---: |
| Commerce and transactions | 26 | 26 | 26 | 26 |
| Workspaces and operations | 48 | 48 | 48 | 48 |
| Marketing and editorial | 62 | 62 | 62 | 62 |
| Reports and specialized pages | 65 | 65 | 65 | 65 |
| Total | 201 | 201 | 201 | 201 |

Five distinct GPT-6.2 Sol subagents used Ultra reasoning. Three parallel design
tracks started first. Reports and independent review started as slots freed.
The lead integrated the four tracks and verified the final source and exports.
The catalog inventory assigns each existing key to exactly one track.
Ownership (`out/catalog-redesign/ownership.json`)

The full catalog exported from the same frozen config and content before and
after the redesign. Offline Edge checks passed for 402 cases at 1440 × 1000
and 390 × 844. The independent visual pass inspected every key’s first viewport
at both widths and rechecked reported problems at full size. The comparison
gallery contains paired desktop and mobile views for 24 representatives.
Frozen inputs and source baseline (`out/catalog-redesign/baseline.json`) ·
Browser results (`out/catalog-redesign/after-all-browser.json`) ·
Independent visual ledger (`out/catalog-redesign/independent-review.json`)

The gallery itself passed file-based search and navigation in Edge. Its
workflow links open the connected store, operations site, Product Delivery
Catalog, and Persian dark dashboard. Authored portfolio and hospitality
examples show how to supply your own photos. Six bundled sample photographs
were generated for the property and museum examples and documented under the
project’s MIT license.
Gallery check (`out/catalog-redesign/gallery-smoke.json`) ·
[Sample image provenance](../src/ui-ux-pro-max/scripts/template_media/README.md)

## Workflow verification

- The mobile store led from product photography and price to the product
  detail and checkout summary. The sample order totaled $19. Supplying
  replacement JSON and a new image changed the rendered item, image, and
  total to $29. Invalid checkout input retained other values, and valid
  sample input reached the local confirmation. Shipping comes first on
  mobile with a direct link to the order summary.
  Store workflow (`out/catalog-redesign/after-workflows.json`)
- The operations dashboard showed KPI values and the shared delivery record.
  The delivery book passed its keyboard, search, print, and script-free
  navigation checks. A 320 px Arabic dark report kept the decision action
  visible, and wider evidence tables supported keyboard scrolling.
  Delivery book (`out/catalog-redesign/reports-final-review-book-probe.json`) ·
  Arabic report (`out/catalog-redesign/reports-final-review-rtl-probe.json`)
- The local picker created storefront, sprint dashboard, and delivery-book
  projects. Editing the JSON-backed title produced a visible draft while the
  active version kept its previous title. An independent roadwork notice run
  also activated the draft and rolled back to its previous approved version.
  Independent picker workflow (`out/catalog-redesign/independent-picker.json`)
- The independent rerun verified localized French price and Unicode search,
  canonical mounted addresses after maintenance, and readable tiny nonzero
  metrics in English and French.
  Validation findings recheck (`out/catalog-redesign/independent-regressions.json`)

## Local preview timings

These are single runs in headless Microsoft Edge on Windows over loopback.
Selection measures the picker search and selection through the visible page.
Draft measures submitting the edited title through the visible draft. The
first three measurements ran with the browser capture and regression suite
stopped. The roadwork check was a separate independent run.

| Template | Picker to visible preview | Edited data to visible draft |
| --- | ---: | ---: |
| Storefront | 1.694 s | 1.184 s |
| Sprint health dashboard | 1.044 s | 0.901 s |
| Product Delivery Catalog | 1.234 s | 1.060 s |
| Public roadwork notice | 2.460 s | 1.029 s |

A fresh 201-page export from the frozen inputs took 2.481 seconds. When the
full browser capture and regression suite ran concurrently, picker timings
were 6.370–26.149 seconds and drafts were 5.753–12.967 seconds.
Picker timings (`out/catalog-redesign/after-picker-timings.json`) ·
Final export timing (`out/catalog-redesign/costs-target-verify-build.json`) ·
Concurrent run (`out/catalog-redesign/after-workflows.json`)

## Storefront headline and mobile header

The original “collection” stayed on one line at 1440 px. The longer authored
headline kept whole words at 390 and 320 px. The compact header has one brand
link and native menu and theme controls. At 320 px “Fieldwork Supply” wraps
onto two intact lines, and the long single-word fixture truncates visually
while preserving its full accessible name. Site and section destinations,
current-page state, and keyboard navigation without JavaScript passed.
Headline measurements (`out/catalog-redesign/commerce-evidence/headline-checks.json`) ·
Six final header cases (`out/catalog-redesign/storefront-recheck/storefront-approved.json`)

## Persian dark dashboard

At 390 px the third KPI spans the remaining row. It fills 356 px, removing
the measured 178.5 px gap. The three desktop KPI cards retain equal widths,
and the 320 px view uses a single column. The tested layouts had zero
viewport overflow.
Before-and-after geometry (`out/catalog-redesign/kpi-recheck/geometry.json`)

## Costs action

The existing missing, zero, and negative amount regression passed with its
original assertions. “Review cost lines” jumps to and focuses “Spend by area”
in Edge at both widths. Authored table IDs and explicit destinations passed
to the workspace renderer are preserved. Hiding the table targets the first
visible section. Only the Costs action changed in the English and Persian
demo exports. The 611 frozen
catalog files were byte-identical after the correction because the default
catalog fixture already placed its spend table first.
Browser interaction (`out/catalog-redesign/cost-action-recheck/browser.json`) ·
Export comparison (`out/catalog-redesign/costs-export-delta.json`)

## Final regressions and packaging

The final source passed 488 of 489 tests with zero failures. Windows
symbolic-link privileges prevented the brand-profile symlink test from
running. The last storefront correction separately passed its 16 focused
navigation, brand, and theme tests. Both distribution mirrors passed sync,
all 23 changed or added sources matched across the mirrors, and the six
binary samples passed SHA-256 verification. The changed text files and full
working diff passed whitespace checks.
Full regression log (`out/catalog-redesign/full-suite-final.txt`) ·
Focused storefront regressions (`out/catalog-redesign/storefront-final-regressions.txt`) ·
Asset sync (`out/catalog-redesign/asset-sync.txt`) ·
Mirror hashes (`out/catalog-redesign/asset-mirror-hashes.json`)

## Reproduce locally

From the repository root, use the tracked Fieldwork input bundles and
fresh output directories. Each bundle supplies its configuration, content,
and local media to the normal renderer.

```sh
node cli/scripts/run-python.mjs -B src/ui-ux-pro-max/scripts/render_site.py --data-dir projects/fieldwork-supply/data --output-dir out/fieldwork-store-review
node cli/scripts/run-python.mjs -B src/ui-ux-pro-max/scripts/render_site.py --data-dir projects/fieldwork-operations/data --output-dir out/fieldwork-operations-review
```

Open the storefront at `out/fieldwork-store-review/pages/store/index.html`.
The operations dashboard and delivery catalog are under
`out/fieldwork-operations-review/pages/overview/index.html` and
`out/fieldwork-operations-review/pages/catalog/index.html`.

The review fixtures, browser captures, and capture scripts in
`out/catalog-redesign/` are optional historical evidence from a separate
run. The Fieldwork commands reproduce the current showcase, with the
original review inputs documented above.
