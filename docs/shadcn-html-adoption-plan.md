# shadcn/ui adoption plan for the HTML template system

## Status after closure

*Note added 2026-11-30. The original text below is unchanged.*

- This plan is closed and is now a historical record. What is still planned lives in [roadmap.md](roadmap.md).
- The plan reports that all three findings of [template-validation-findings.md](template-validation-findings.md)
  were fixed and checked in a browser. The fixes are in the code and have unit or DOM-harness tests, but the
  three automated browser regressions that file asks for do not exist yet. They are tracked in section 3 of
  [roadmap.md](roadmap.md).

> Evidence paths written as `out/...` are local-only. Git ignores `out/`, so they exist only in a checkout that still holds those files. See [the docs index](README.md).

Improve the first render a person or an agent gets from the template system.
Keep content and assets in `data/`, use `config.json` for presentation choices,
and let the renderer supply polished defaults. Apply the 22 items in order
across four phases. Each phase has its own acceptance checks and handoff.

Use shadcn as a reference for component structure, interaction, and finished
page layouts. Implement those patterns in our existing offline HTML, CSS, and
conditional JavaScript pipeline. The site and standalone renderers must both
benefit. [shadcn components](https://ui.shadcn.com/docs/components) ·
[shadcn blocks](https://ui.shadcn.com/blocks) ·
[Existing HTML template workflow](templates/pages.md#html-template-library)

## Start here

- Read the [repository guidance](../CLAUDE.md), run `git status --short`,
  and preserve existing changes. Start with the first unchecked item in the
  first phase whose Definition of Done is incomplete.
- Read the current renderer, fixtures, and evidence before changing a
  feature. Search and filtering, maintenance, and localization have their own
  work in the [template completion plan](template-completion-plan.md). Direct
  editing, annotations, and version activation have coverage in the
  [visual editor milestones](visual-editor-milestones.md). Reuse their contracts
  and tests when an item touches them.
- Freeze a baseline data bundle before changing output. Include the
  operations Costs page, a weekly report, and checkout. Keep the same JSON and
  local assets for before and after. Also capture the standalone delivery
  catalog and one existing multilingual site. Record the baseline revision,
  fixture paths, locale, viewport, and commands in the first phase's evidence.
- Keep existing data and stable page, section, and preset keys valid.
  New choices are optional, with renderer-owned defaults. Use `config.json`
  for presentation and `content.json` for text, records, and media references.
  Reuse the current site/page override and shared-block rules.
- Keep the workflow local. Use fixtures and mock endpoints for external
  integrations. A draft can be built and inspected before explicit local
  activation. Preserve the previous version for rollback. Use native browser
  controls where they cover the behavior and load scripts on pages that use
  them. Keep editor assets in the local editor.
- Make canonical changes under `src/ui-ux-pro-max/`. Synchronize the
  affected CLI and Claude mirrors using the repo workflow. For copied code,
  dependencies, and assets, verify MIT or Apache-2.0 and preserve applicable
  notices. Review the license of each import and its dependencies separately.
  [Upstream license](https://github.com/shadcn-ui/ui/blob/main/LICENSE.md)

### Run the project locally

Run from the repository root. The example export and the built-in operations
preset work from a fresh checkout. For the data-folder and editor commands,
put the frozen `config.json`, `content.json`, and referenced assets under
`./out/shadcn-review/data` first. Use `shop-checkout` and
`dev-report-owner-weekly` for the checkout and weekly report fixtures, with
Costs from the `operations-dashboard` preset. Use a fresh output folder for
each comparison.
[Data-folder format](templates/sites.md#build-from-a-data-folder)

```sh
python -B src/ui-ux-pro-max/scripts/render_page.py --example shop-checkout
python -B src/ui-ux-pro-max/scripts/render_page.py --example product-delivery-catalog
python -B src/ui-ux-pro-max/scripts/render_site.py --preset operations-dashboard --language fa-IR --output-dir ./out/shadcn-review/operations-fa
python -B src/ui-ux-pro-max/scripts/render_site.py --data-dir ./out/shadcn-review/data --output-dir ./out/shadcn-review/export
python -B src/ui-ux-pro-max/scripts/site_dashboard.py --workspace ./out/shadcn-review/editor --port 0 --import-data ./out/shadcn-review/data
```

### Verify and hand off each phase

- Run the focused tests for the changed feature, then the shared checks
  below. Exercise the normal CLI and, where relevant, the editor entry point.
- Before closing a phase, compare the applicable baseline pages on a
  narrow mobile viewport and on desktop. Cover English LTR, Persian RTL,
  light and dark modes, and keyboard navigation. Check a long label or value,
  the offline output, and essential reading and navigation with scripts off.
- Report model-authored output tokens and exported asset size separately.
  For the first, compare the complete JSON required for the same brief and
  content using the same tokenizer. Existing input must still render with
  zero extra author-written styling or behavior. For the second, compare the
  raw CSS and JavaScript bytes loaded by each baseline page. Record which
  features explain changes in those totals.
- Record the revision, item numbers, fixture and output paths, commands
  and results, and browser evidence under **Completion evidence**. Note any
  unresolved failures or decisions with an exact next unchecked item. Mark an
  acceptance or completion box after verifying it. Close the phase before
  moving on to the next one.

```sh
node cli/scripts/run-python.mjs -B -m unittest discover -s src/ui-ux-pro-max/scripts/tests -p 'test_*.py'
node cli/scripts/sync-assets.mjs --check
git diff --check
```

## Phase 1 — Defaults every template inherits

Use shared tokens and component conventions to raise the quality of an
existing page without asking the author to supply styling. Start in the
[base CSS](../src/ui-ux-pro-max/scripts/preview.py),
[site theme](../src/ui-ux-pro-max/scripts/site_theme.py), and
[preset registry](../src/ui-ux-pro-max/scripts/template_presets.py).

### To-do list

- [x] **01. Semantic design tokens.** Map component surface, text, border,
  focus, status, spacing, and radius to shared CSS roles. Keep both site and
  page palette overrides working. This lets one palette change update related
  controls together. [Theming](https://ui.shadcn.com/docs/theming)
- [x] **02. Typography for different jobs.** Set type scale, line length,
  number alignment, and spacing defaults appropriate to reading reports,
  scanning dashboards, and completing customer forms. [Typeset](https://ui.shadcn.com/docs/typeset)
- [x] **03. Named variants and reusable blocks.** Give supported presets
  small, validated option sets with a default and minimal JSON examples.
  Start with concrete choices such as table density and featured pricing.
  Names should describe an author choice the renderer can implement.
  [Registry item schema](https://ui.shadcn.com/docs/registry/registry-item-json)
- [x] **04. Buttons, links, badges, and button groups.** Standardize primary,
  secondary, and destructive actions, readable statuses, and the order of
  grouped actions on narrow screens. Keep navigation links and action buttons
  semantically appropriate and make focus and disabled states visible.
- [x] **05. Cards, list items, separators, and avatars.** Share title, metadata,
  and action conventions while allowing different priorities in each template.
  A product leads with its image and price. A risk leads with severity and owner.
- [x] **06. Fields and validation.** Reuse labeled fields, help text, field
  groups, and associated error messages in checkout, sign-in, contact, and
  booking. Preserve valid entries when correcting one field.
  [Field](https://ui.shadcn.com/docs/components/base/field)
- [x] **07. Empty, no-match, error, and success states.** Improve existing
  state renderers with specific text and a real next step when one exists.
  Use the collection's reset for no matches and the underlying workflow's
  outcome for success. [Empty](https://ui.shadcn.com/docs/components/radix/empty)

### Acceptance criteria

- [x] **01–02.** Changing the site palette updates shared controls in light
  and dark mode. A page override affects its own page. Long headings wrap on
  mobile, report text has a readable measure, and dashboard numbers align.
- [x] **03–05.** Omitted options use the documented defaults. Valid named
  options render consistently and invalid options show a clear configuration
  error. Cards keep purpose-specific hierarchy. Actions are distinguishable
  by their labels and visual weight, including with keyboard focus.
- [x] **06.** Submit a form with one invalid field. Its error is visible,
  associated with the field, and keyboard reachable. Other valid values remain.
  Complete the test through the existing local or mock submission path.
- [x] **07.** Render empty data, a filter with zero matches, a recoverable
  error, and a successful action. Each has distinct wording, and any action
  shown has a working destination or behavior.

### Definition of Done

- [x] Items 01–07 and their checks are complete in both standalone and site
  output. Existing presets render from their original JSON and known page
  overrides still take precedence.
- [x] The smallest valid examples for new options are documented and rendered
  through the normal entry points. Shared checks pass and before/after evidence
  shows stronger defaults on costs, checkout, and the weekly report.

### Configure the Phase 1 variants

Put `presentation` in a standalone page's `config.json` or under one page in
a site's `config.json`. The preset key still connects it to the same entry in
`content.presets` or `pages.<slug>.presets`. Both variants are optional and
both fall back to `standard`.

```json
{
  "presentation": {
    "presets": [
      {"preset": "table", "key": "stock", "variant": "compact"},
      {"preset": "pricing", "key": "plans", "variant": "featured"}
    ]
  }
}
```

```json
{
  "stock": {"title": "Stock", "rows": [["Item", "Count"], ["Desk pad", 4]]},
  "plans": {"title": "Plans", "plans": [
    {"name": "Standard", "price": "$12"},
    {"name": "Team", "price": "$20", "featured": true}
  ]}
}
```

The compact table reduces vertical cell padding. The featured pricing variant
emphasizes the plans whose content sets `featured` to `true`.

**Completion evidence** — 2026-11-28

- The pre-change working-tree snapshot used HEAD `6ec2bb5`. Its source and
  input hashes, frozen EN/FA site bundles, standalone checkout and delivery
  catalog bundles, and multilingual bundle are in
  the local evidence folder (`out/shadcn-review/phase-1/`).
- Edge passed 24 cases before and 24 after across Costs, Weekly report, and
  checkout at 390 × 844 and 1440 × 900, in light and dark, English LTR and
  Persian RTL. A 320 px probe checked the site palette, an isolated report
  override, long-title wrapping, and tabular numbers on Costs. The Persian
  checkout reused English authored sample copy and localized generated
  controls and errors. Browser matrix (`out/shadcn-review/phase-1/after-browser/matrix.json`) ·
  Theme probe (`out/shadcn-review/phase-1/after-browser/themes.json`)
- Standalone and site variant tests passed omitted defaults, valid settings,
  and invalid-setting rejection. At 390 px in light and dark, Edge confirmed
  reduced padding in the compact table, featured treatment for the selected
  pricing plan, visible keyboard focus, and distinct primary, secondary, and
  destructive actions. Storefront photos and prices and the risk register's
  impact and owner data remained visible.
  Component evidence (`out/shadcn-review/phase-1/after-browser/variants.json`)
- Browser interactions passed invalid-field focus and error association,
  keyboard navigation from the summary, retained input, and local-only
  success across checkout, sign-in, contact inquiry, and booking request.
  Empty, no-match, recovery, and success behavior passed at 320 px in EN/FA.
  With scripts off, the underlying data, navigation, and recovery links
  remained usable. Form interactions (`out/shadcn-review/phase-1/after-browser/interactions.json`) ·
  State evidence (`out/shadcn-review/phase-1/item-07/`)
- All 14 author input files matched byte for byte, so the model-authored
  token delta was zero. The English site pages loaded these raw asset sizes.

  | Page | CSS before → after | JS before → after |
  |---|---:|---:|
  | Costs | 48,953 → 52,237 B | 4,177 → 4,177 B |
  | Weekly report | 51,936 → 55,366 B | 4,177 → 4,177 B |
  | Checkout | 51,697 → 54,910 B | 6,794 → 7,028 B |

  The CSS increase covers shared roles and component styles. The checkout JS
  increase covers field-error associations and summary navigation.
  Measurement details (`out/shadcn-review/phase-1/asset-comparison.json`)
- The English and Persian mobile comparisons show budget figures grouped for
  scanning, decisions leading the report, and shipping steps leading checkout.
  English comparison (`out/shadcn-review/phase-1/en-mobile-comparison.png`) ·
  Persian comparison (`out/shadcn-review/phase-1/fa-mobile-comparison.png`)
- The full Python suite completed 462 tests with 461 passed and 1 skipped.
  It includes the catalog-wide exports and the phase's form, variant,
  theme, and collection-state checks. The asset-sync and Git whitespace
  checks passed. Both distribution mirrors have the Phase 1 changes.

The next unchecked implementation item is **08. Data-table toolbar and row
controls**.

## Phase 2 — Workflows people use most

Refine controls already used in generated pages. Make the same actions
predictable on mobile, with a keyboard, and across page layouts. Relevant seams
include [collection controls](../src/ui-ux-pro-max/scripts/template_preset_collection_controls.py),
[site navigation](../src/ui-ux-pro-max/scripts/site_navigation.py), and the
[interactive preset tests](../src/ui-ux-pro-max/scripts/tests/test_interactive_template_presets.py).

### To-do list

- [x] **08. Data-table toolbar and row controls.** Improve count, labels,
  reset, and mobile wrapping in the existing collection controls. Add sorting
  or row actions for templates with a clear use for them. Preserve native table
  structure and the existing pagination and collection scope.
  [Data Table](https://ui.shadcn.com/docs/components/base/data-table)
- [x] **09. Sidebar, navigation, breadcrumbs, and mobile panels.** Make the
  current page obvious, organize links, and add an optional mobile drawer.
  Respect page-level visibility and placement for existing panels and header.
  [Sidebar](https://ui.shadcn.com/docs/components/base/sidebar)
- [x] **10. Dialogs, confirmations, and popovers.** Use consistent titles,
  controls, focus return, and dismissal. Route confirm and cancel through
  existing action bindings. Keep a native disclosure or popover where it meets
  the interaction's needs. [Alert Dialog](https://ui.shadcn.com/docs/components/radix/alert-dialog)
- [x] **11. Tabs, accordions, and collapsible sections.** Use tabs for peer
  views and disclosures for optional detail. Improve existing keyboard and
  layout behavior while keeping the underlying content available offline.
- [x] **12. Date picking and appointment selection.** Keep the native date
  field as the default. Show date bounds, availability, time zone, and the
  selected time clearly. Use a fuller calendar when showing the available
  dates together helps the visitor choose. Use configured booking destinations.

### Acceptance criteria

- [x] **08.** Query and facet controls update the intended collection's
  count and rows. A second collection is independent. Reset restores source
  order. Any sort has a readable state, row actions reach valid targets,
  pagination still navigates, and rows are readable with scripts off.
- [x] **09.** On desktop and mobile, active links and breadcrumbs identify
  the current page. A phone user can open, use, and close the optional drawer
  by touch or keyboard. A page override changes its own panel configuration.
- [x] **10.** Test opening, canceling, dismissing, and confirming. Focus
  returns to the opener when appropriate. Cancel leaves the target unchanged.
  Confirm invokes the configured action once.
- [x] **11.** Tabs are keyboard operable, disclosure toggles work by keyboard
  and touch, and substantive content is reachable when scripts are off.
- [x] **12.** A date outside the configured bounds fails validation. The
  selected available time and time zone are clear. Unavailable times cannot
  be selected. A configured booking action reaches the intended test target.

### Definition of Done

- [x] Items 08–12 and their checks pass with one integrated data bundle
  using more than one control on the same page. Fixtures cover existing
  collection, navigation, and overlay behavior and newly supported variants.
- [x] The browser evidence verifies keyboard focus, responsive placement,
  and fallback content. Any new behavior is loaded by the pages that use it.
  Shared checks pass and completion evidence is recorded.

### Configure Phase 2 options

Add `sort_fields` to the existing `collection-controls` preset in a page's
`config.json`. Table columns use their one-based field keys. The example sorts
the second column on the current page. The preset still uses the existing
records in `content.json`, and the reset restores source order.

```json
{
  "preset": "collection-controls",
  "key": "order-tools",
  "target": "orders",
  "search_fields": ["column-1"],
  "sort_fields": ["column-2"]
}
```

Set `"mobile_drawer": true` in the site's `layout` to enable the mobile
drawer. A page can override that setting in its own `layout`. Add an optional
ISO `date` to an appointment slot in `content.json` to group it under a dated
heading. Slots without a date still render. Slot-specific links open the
configured time. A general booking link opens the service, where the visitor
confirms the time.

**Completion evidence** — 2026-11-28

- **08 passed.** Five collection tests passed, including column validation
  and conditional script loading. Offline Edge at 320 px in English and
  Persian verified counts, independent filters, ascending and descending
  signed numeric sorting, `aria-sort`, keyboard reset to source order, and
  working pagination. With scripting disabled, the original rows remained
  visible. Browser evidence (`out/shadcn-review/phase-2/item-08/browser.json`)
- **09 passed.** Focused layout and breadcrumb tests checked desktop active
  links, current-page breadcrumbs, and page-level layout overrides. Edge
  opened the opt-in drawer with Enter and touch, moved focus into the links,
  restored focus on Escape, and followed a real page link with scripts off.
  Drawer evidence (`out/shadcn-review/phase-2/item-09/browser.json`)
- **10 passed.** Seven overlay tests and four locale tests passed. The
  translated close hook was restored after the locale suite caught it.
  Offline Edge verified English
  desktop light mode and Persian RTL mobile dark mode. Cancel and Escape
  restored the trigger's focus and left a bound timer idle. Valid confirmation
  started it and dispatched one event. Native notices and disclosure fallbacks
  opened with scripts off. Overlay evidence (`out/shadcn-review/phase-2/item-10/results.json`)
- **11 passed.** Six interactive preset tests passed, including script-free
  single-tab rendering. Offline Edge at 320 px verified arrow direction in
  LTR and RTL, Home and End, focus into the active panel, and touch selection.
  With scripts off, all tab panels stayed visible and native disclosures
  responded to both Enter and touch. Tabs and disclosure evidence (`out/shadcn-review/phase-2/item-11/disclosures-browser.json`)
- **12 passed.** Eight interactive and seven template preset tests passed.
  Eight offline Edge cases covered standalone and site output, English and
  Persian, desktop and mobile, and scripts on and off. Browser checks covered
  native bounds, keyboard and touch selection, unavailable slots, date links,
  and navigation to the configured mock booking destination.
  Date and appointment evidence (`out/shadcn-review/phase-2/item-12/item-12-browser.json`)
- The final offline bundle combined table controls, drawer and breadcrumb,
  overlay actions, tabs and disclosure, and date and time choice on the same
  320 px page in English and Persian. Both cases passed with no horizontal
  page overflow. Integrated browser evidence (`out/shadcn-review/phase-2/integrated-final/integrated-browser.json`)
- The seven frozen Phase 1 bundles were rendered again. All 24 closing Edge
  cases passed across desktop, mobile, English LTR, Persian RTL, light and
  dark. All 14 author input files were byte-identical, yielding zero extra
  model-authored tokens. The tested site pages gained 2,203 shared CSS bytes
  for navigation and breadcrumbs. Their JavaScript and the standalone asset
  sizes were unchanged. Browser matrix (`out/shadcn-review/phase-2/after-browser/matrix.json`) ·
  Asset measurements (`out/shadcn-review/phase-2/asset-comparison.json`)
- The final Python suite ran 468 tests with 467 passed and 1 skipped. The
  repository asset-sync and whitespace checks passed, and both distribution
  mirrors include the final Phase 2 changes.
  Full regression log (`out/shadcn-review/phase-2/full-suite.txt`)

The next unchecked implementation item is **13. Dashboard and costs blocks**.

## Phase 3 — Finished template defaults

Compose the first two phases into pages with different jobs. Reuse the
[operations preset](../src/ui-ux-pro-max/scripts/site_presets.py),
[weekly report renderer](../src/ui-ux-pro-max/scripts/template_weekly_report.py),
[checkout renderer](../src/ui-ux-pro-max/scripts/template_checkout.py), and
[delivery catalog workflow](templates/pages.md#build-a-product-delivery-catalog).

### To-do list

- [x] **13. Dashboard and costs blocks.** Compose overview KPIs, budget
  versus actuals, risks requiring attention, and recent activity. Accept
  values, units, statuses, and rows through existing data. Let the preset
  choose the scan order and mobile arrangement. [Dashboard block](https://ui.shadcn.com/blocks)
- [x] **14. Reports and Product Delivery Catalog blocks.** Put decisions and
  evidence early in weekly reports. Add reusable milestones, acceptance
  results, and artifact links to delivery catalogs while preserving their
  editorial order, cover, and chapter navigation.
- [x] **15. Storefront, product detail, and checkout blocks.** Make browse
  pages image-led with prices, detail pages focused on a product and its
  options, and checkout focused on the form and order summary. Check the
  whole path on mobile with local product data and a mock action.
- [x] **16. Account, public, and support blocks.** Improve default sign-in,
  recovery, pricing, contact, help, and FAQ compositions. Reuse fields,
  disclosures, and actions so each page leads to its own next step.
  [Login and signup blocks](https://ui.shadcn.com/blocks)
- [x] **17. Charts and metric comparisons.** Start with SVG line and bar
  charts from typed JSON, with units, readable labels, a text summary, and
  an HTML data table. Share the data and visual roles with dashboards and
  reports, including locale-aware formatting. [Chart patterns](https://ui.shadcn.com/docs/components/base/chart)
- [x] **18. Developer, agent, and product-owner handoff blocks.** Adapt
  Plan, Task, Test Results, and Sources into sections for ownership, decisions,
  dependencies, status, verification, and review requests. Link evidence to
  the outcome it supports. [AI Elements](https://ui.shadcn.com/docs/ai-elements)
- [x] **19. Media, gallery, and slideshow refinements.** Upgrade existing
  image ratios, crop options, captions, and controls. Keep local media
  readable offline, preserve alt text, and start slide changes on user input.

### Acceptance criteria

- [x] **13.** Costs shows budget and actual values with units, zero and
  negative values are distinguishable from missing data, and an actionable
  risk is visible in the operations overview. Navigation reaches all
  selected dashboard pages.
- [x] **14.** A weekly report leads with decisions and their evidence.
  Adding or removing a catalog chapter updates the contents and previous/next
  destinations. Artifact links resolve and the catalog retains its cover and
  chapter hierarchy.
- [x] **15.** Follow storefront to product detail to checkout in a narrow
  viewport. Images, price, options, form, and summary appear where needed.
  Totals match the fixture and an invalid entry keeps the other field values.
- [x] **16.** Sign-in and recovery, pricing, contact, help, and FAQ examples
  each show a clear next step. Actions use their configured test target.
  Content-only examples remain useful with no service configured.
- [x] **17.** Line and bar fixtures match the text summaries and data tables
  from the same source points. Test zeros, negative and sparse values, and
  two locales. Both charts and fallback data remain readable offline.
- [x] **18.** A shared work item renders its owner, status, dependency,
  decision request, and test result consistently across report and handoff.
  Evidence and artifact links lead to the items they describe.
- [x] **19.** A long caption and a product crop work on mobile. Local images
  load with descriptive alternative text where needed. Keyboard controls
  move slides and all images remain reachable with JavaScript disabled.

### Definition of Done

- [x] Items 13–19 and their checks pass. A catalog-wide export smoke test
  covers every current template. Visual review of the fixed fixtures confirms
  that shopping, reporting, and operations still lead with different tasks.
  [Catalog export tests](../src/ui-ux-pro-max/scripts/tests/test_site_bundle.py)
- [x] The new blocks are discoverable and render from minimal documented
  examples. The existing fixtures retain their input contracts and style
  choices. Shared checks pass and the token and asset-size comparison is
  recorded with browser evidence.

### Configure Phase 3 blocks

An existing dashboard can add an optional `attention` list to its page
content. Supply a title, status, next step and an existing page link for each
item. Use `reports_title` to label the existing activity table. A metric
value can use the existing typed money format or `null` when it is missing.

```json
{
  "attention": [{
    "title": "Slow export at peak use",
    "status": "High impact",
    "detail": "Run the load rehearsal before release.",
    "url": "../risks/index.html"
  }],
  "reports_title": "Recent activity"
}
```

A Product Delivery Catalog chapter page can add `milestones`,
`acceptance_results`, and `artifacts` alongside its existing findings and
sources. A milestone or result has a label and status, with optional detail
and a link. An artifact has a label and a validated HTTPS or catalog-page
link.

```json
{
  "milestones": [{"label": "Export ready", "status": "Complete"}],
  "acceptance_results": [{"label": "Mobile review", "status": "Passed"}],
  "artifacts": [{"label": "Readiness evidence", "url": "#book-page-readiness"}]
}
```

To add a chart, put `{"preset":"chart","key":"weekly-hours"}` in the
page's `presentation.presets` and give `content.presets.weekly-hours` a
title, `kind` of `line` or `bar`, a unit, and labeled points. Each point takes
a typed value or `null`. A site can also reference a shared `points` list
with `$data`.

```json
{
  "title": "Weekly hours",
  "kind": "line",
  "unit": "hours",
  "points": [
    {"label": "Mon", "value": {"type": "number", "value": 7}},
    {"label": "Tue", "value": null}
  ]
}
```

To share a handoff across a report and an agent page, give each page a
`{"preset":"handoff","key":"work"}` in `presentation.presets`. Set
`content.presets.work` on each page to `{"$data":"work_item"}` and put the
record under the site's shared `data` object. Give the handoff a `title`,
`owner`, `status`, and `decision_request`. Add an optional `dependency`,
`verification` list, and `artifacts` list to attach evidence to the work.

Set `media_ratio` to `natural`, `square`, `landscape`, or `portrait` and
`media_fit` to `contain` or `cover` in site or page `presentation`. Set
`{"media_ratio":"square","media_fit":"cover"}` for square product crops.
Individual pages can override those choices. Keep descriptive `alt` text
with each local image in the content.

**Completion evidence** — 2026-11-28

- **13 passed.** Five dashboard project tests passed, including the existing
  preview and rollback workflow. Offline Edge checked the six operations
  routes, keyboard navigation to the risk register, attention before activity,
  and the cost-table action on English desktop and Persian RTL mobile.
  Typed currency stayed readable with scripts off, including zero and negative
  values, and missing data had its own visible label.
  Dashboard and costs evidence (`out/shadcn-review/phase-3/item-13/browser.json`)
- **14 passed.** Seven catalog tests and eight offline Edge cases passed.
  The weekly report presents the decision, then its evidence, then metrics.
  Adding and removing chapters updated navigation and preserved the cover.
  Keyboard focus and artifact navigation passed on English and Persian,
  desktop and mobile, with scripts on and off. The promoted evidence table
  scrolls within its region at 390 px.
  Report and catalog evidence (`out/shadcn-review/phase-3/item-14/item-14-browser.json`)
- **15 passed.** Six commerce-link and five shop-media tests passed. Offline
  Edge followed storefront → product → checkout at 320 px in English and
  390 px in Persian RTL. The raster and price led the storefront. Product
  options stayed with the buying action. Checkout matched the fixture's
  $14 subtotal, $5 shipping, and $19 total. Invalid email kept the other
  entries and the local validation preview succeeded. Script-free links,
  imagery, and totals remained available.
  Storefront and checkout evidence (`out/shadcn-review/phase-3/item-15/browser.json`)
- **16 passed.** The two targeted library tests and six commerce-link tests
  passed. Offline Edge followed sign-in → recovery → help and pricing →
  contact → support ticket → return FAQ at 320 px in English and 390 px in
  Persian RTL. In-page actions, FAQ disclosures, and contact links also
  worked in the script-free English run.
  Account and support evidence (`out/shadcn-review/phase-3/item-16/browser.json`)
- **17 passed.** Four chart and seven component-starter tests passed. Eight
  offline Edge cases verified standalone and site charts in English and
  Persian RTL at 320 and 1100 px, with scripts on and off. Line and bar
  geometry, summaries, and data tables agreed on zero, negative, and missing
  values. The chart uses the existing locale formatter where enabled.
  A final 320 px pass verified one-line scale labels and visible plot marks
  against the dark surface.
  Chart evidence (`out/shadcn-review/phase-3/item-17/item-17-browser.json`)
- **18 passed.** Three handoff and seven visual component tests passed. Eight
  offline Edge cases confirmed that the English and Persian weekly reports
  and agent handoffs showed the same owner, status, dependency, decision, and
  verification result. Keyboard navigation opened the same artifact page from
  both views, with scripts on or off.
  Handoff evidence (`out/shadcn-review/phase-3/item-18/item-18-browser.json`)
- **19 passed.** Twenty focused presentation, preset, and media tests passed.
  Offline Edge checked inherited square crops, page and standalone overrides,
  and long captions and alt text at 320 and 390 px. Arrow keys, Home, End,
  and Enter moved slides in LTR and RTL, while a 30-second clock advance left
  the initial slide in place. All three images were visible with scripts off.
  Media evidence (`out/shadcn-review/phase-3/item-19/browser.json`)
- The seven frozen Phase 2 bundles rendered again. All 24 closing Edge cases
  passed across English LTR, Persian RTL, 390 and 1440 px, and light and dark.
  Visual review confirmed that Costs leads with budget figures, the weekly
  report leads with its decision, and shopping leads with product imagery.
  All 14 author input files matched byte for byte, so the model-authored token
  delta was zero. Measured JavaScript sizes stayed the same. The Costs,
  Weekly report, and Checkout site pages gained 3,821, 4,080, and 4,125 raw
  CSS bytes respectively in both languages.
  Browser matrix (`out/shadcn-review/phase-3/after-browser/matrix.json`) ·
  Asset measurements (`out/shadcn-review/phase-3/asset-comparison.json`)
- The full suite covered the 201-template catalog and ran 483 tests with
  482 passed and 1 skipped. Asset sync and whitespace checks passed, and the
  final Phase 3 source and tests are in both distribution mirrors.
  Full regression log (`out/shadcn-review/phase-3/full-suite.txt`)

### Validation handoff recheck

All three findings reproduced on the Phase 3 checkout and were fixed in the
follow-up. [Validation snapshot and reproduction steps](template-validation-findings.md)

#### Search for localized prices and equivalent Unicode

The rendered French price `1 234,50 €`, raw `1234.50 EUR`, and both Unicode
forms of `Café` now match the product in offline Edge. Title-only search still
excludes both price forms. Category filters, reset, table column scope, and
the script-free raw price also passed.
Before (`out/template-validation-fixes/finding-1/before/browser.json`) ·
After (`out/template-validation-fixes/finding-1/after/browser.json`)

#### Mounted URLs after maintenance

`/manual` and `/manual/pages/overview` now redirect with 301 in normal mode.
Following the redirect returned 200 for the page and its resolved stylesheet.
An explicit `index.html` returned 200 directly. Maintenance GET and HEAD
still returned 503, with optional `Retry-After`, while exempt resources
returned 200. The root and mounted regression checks both passed.
[Maintenance tests](../src/ui-ux-pro-max/scripts/tests/test_site_maintenance.py)

#### Tiny nonzero dashboard metrics

In `en-GB` and `fr-FR`, `1e-21` and `-1e-21` now display as `1E-21` and
`-1E-21`. True zero stays zero. Ordinary localized separators, JPY and KWD
precision, raw values, and script-free fallbacks passed the same checks.
Before (`out/template-validation-findings/finding-03/before-browser.json`) ·
After (`out/template-validation-findings/finding-03/after-browser.json`)

All 43 affected regression tests passed together on the final checkout,
including the catalog export suite. Both distribution mirrors and whitespace
checks passed after the fixes.
Follow-up regression log (`out/template-validation-fixes/final-regressions.txt`)

## Phase 4 — Richer controls where they save time

Make local authoring faster without changing the exported page contract.
Start in the [local dashboard](../src/ui-ux-pro-max/scripts/site_dashboard.py),
[editor assets](../src/ui-ux-pro-max/scripts/site_dashboard_assets/editor.js),
and [visual editor tests](../src/ui-ux-pro-max/scripts/tests/test_site_visual_editor.py).

### To-do list

- [x] **20. Progress, loading, and temporary notifications.** Bind pending,
  success, and failure UI to actual save and preview-build operations. Show
  progress when the action provides it, retain actionable errors, and prevent
  duplicate submissions while the same action runs.
- [x] **21. Searchable pickers and keyboard commands.** Add visible,
  keyboard-accessible ways to find a template, jump to a page, and insert
  a preset. Reuse the local editor's existing commands. Preserve ordinary
  typing and editing shortcuts while the picker is inactive.
  [Command](https://ui.shadcn.com/docs/components/base/command)
- [x] **22. Resizable preview and inspector panels.** Allow pointer and
  keyboard resizing with usable limits and a small-screen layout. Keep the
  panel width as local editor state. Continue saving template section widths
  through the existing page configuration controls.
  [Resizable](https://ui.shadcn.com/docs/components/base/resizable)

### Acceptance criteria

- [x] **20.** Exercise a successful action, a slow action, and a failed
  action. Pending UI appears during work and resolves afterward. Repeated
  input starts one operation. An actionable failure stays readable after
  any temporary notice. The active version changes only after activation.
- [x] **21.** Open the picker by its visible control and by keyboard. Find
  and select a template, page, and preset with the keyboard. Verify an
  empty search, Escape and focus return, and normal shortcuts in text fields.
  The selected command goes through the same local draft workflow.
- [x] **22.** Resize with a pointer and a keyboard, and test both limits.
  Both panes remain reachable on a narrow screen. The selection and its
  annotation persist. Resizing the inspector leaves the exported page and
  saved section widths unchanged.

### Definition of Done

- [x] Items 20–22 and their checks pass in the running local editor, using
  its English and Persian interfaces. Complete a draft through editing,
  preview, explicit activation, and rollback. Verify the previous version
  and its output return on rollback.
- [x] The editor-only assets are absent from exported HTML. Shared checks
  pass, phase evidence is recorded, and the plan has no unchecked acceptance
  criteria across the four phases.

**Completion evidence** — 2026-11-28

Phase 4 started from base revision `6ec2bb5` and the existing Phase 3 working
tree. The frozen inputs (`out/shadcn-review/phase-4/inputs/`) were captured
before item 20. The `verify.cjs` files beside the item-level browser receipts
run against the actual loopback dashboard, one workspace per verification.

- **20 passed.** Edge verified the English desktop and Persian mobile workflows.
  A slow preview showed indeterminate progress and sent one request after a
  repeat click. A failed preview kept its error and focus. Successful activation
  showed a temporary notice, and rollback restored the previous version and exact
  page HTML. The dashboard edit also showed progress and blocked a repeat submit.
  Both scripts passed syntax checking, and all three focused editor tests passed.
  Browser evidence (`out/shadcn-review/phase-4/item-20/browser.json`) ·
  Focused tests (`out/shadcn-review/phase-4/item-20/focused-tests.txt`)
- **21 passed.** Offline Edge verified the launcher, Ctrl+K, arrow and Enter
  selection, empty results, Escape and focus return, and ordinary text-field
  shortcuts. The picker selected the landing template and operations site
  preset in the existing create dialog. In the English desktop and Persian
  mobile editor it opened Costs, staged FAQ through the existing draft action,
  and focused the input for an image preset that needs content. The active
  version stayed unchanged and both outputs excluded picker assets. All eight
  dashboard HTTP tests and three focused editor tests passed.
  Browser evidence (`out/shadcn-review/phase-4/item-21/results.json`) ·
  English picker (`out/shadcn-review/phase-4/item-21/en-commands.png`) ·
  Persian picker (`out/shadcn-review/phase-4/item-21/fa-commands.png`)
- **22 passed.** Offline Edge verified pointer dragging and Arrow, Home, and
  End controls in English LTR and Persian RTL. At 1440 px the inspector
  reached both limits, 256 and 640 px. At 1000 px its limit protected 448 px
  of preview width. Both panes were reachable without overflow at 390 px.
  The selected element, saved annotation, and unsaved note survived resizing
  without a frame reload. The chosen width survived reload. The saved section
  width and active revision were unchanged, and exported HTML was byte-identical.
  The editor script passed syntax checking and all three focused tests passed.
  Browser evidence (`out/shadcn-review/phase-4/item-22/browser.json`)

### Final checks across all four phases

- The final local editor passed the operation lifecycle, command picker, and
  pane resizing checks. The English and Persian flows built a local draft,
  activated it explicitly, and rolled back to the previous version and page
  HTML. The operation and command checks were rerun after item 22.
- All seven frozen bundles rendered again. The 111 export files and 24 Edge
  screenshots matched Phase 3 byte for byte. The matrix covered English LTR,
  Persian RTL, narrow and desktop viewports, and light and dark modes. The
  checkout retained visible keyboard focus, localized validation, and form
  values after an error. Costs, the weekly report, and checkout remained
  readable with JavaScript disabled in both languages.
  Browser matrix (`out/shadcn-review/phase-4/after-browser/matrix.json`) ·
  Interaction checks (`out/shadcn-review/phase-4/after-browser/interactions.json`)
- The complete catalog rendered 201 template pages and its index. No editor
  CSS, scripts, controls, or private runtime markers appeared in the catalog
  or frozen exports. The 14 author inputs matched byte for byte, so the
  model-authored token delta was zero. CSS and JavaScript size changes were
  both zero across the 11 measured pages.
  Export isolation (`out/shadcn-review/phase-4/export-isolation.json`) ·
  Asset measurements (`out/shadcn-review/phase-4/asset-comparison.json`)
- A separate final recheck passed all three validation findings. Offline Edge
  confirmed localized price and Unicode search and preserved tiny nonzero
  metrics in English and French. Six loopback tests confirmed the mounted URL
  redirects, stylesheet loading, and maintenance responses.
  Search (`out/shadcn-review/phase-4/final-validation-findings/search/after/browser.json`) ·
  Metrics (`out/shadcn-review/phase-4/final-validation-findings/numbers/after-browser.json`) ·
  Maintenance (`out/shadcn-review/phase-4/final-validation-findings/maintenance.txt`)
- The full regression suite ran 486 tests. It passed 485 with no failures.
  The brand-profile symbolic-link test was skipped because the Windows test
  process lacked symbolic-link privileges. JavaScript syntax, both
  distribution mirrors, and whitespace checks passed. All 22 implementation
  items and their acceptance and completion checks are recorded above.
  Full regression log (`out/shadcn-review/phase-4/full-suite.txt`) ·
  Asset sync log (`out/shadcn-review/phase-4/asset-sync.txt`)
