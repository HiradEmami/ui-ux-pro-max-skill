# Pages

Reference for `render_page.py`, which writes one self-contained HTML page from a
template. Commands run from the repository root. An installed skill ships
`render_page.py` beside `search.py`.

For one good page from a few notes or one sentence, begin with the [starter pages](starters.md).

Related: [sites](sites.md) for several pages with shared assets,
[palettes](palettes.md) for the palette flags, and the
[template and site reference](README.md).

### Editable HTML pages from templates

Render one self-contained page using the same design system as the comparison.
Use `--layout dashboard`, `landing`, or `content`. Each layout has an example
and accepts an optional UTF-8 JSON file with your text and data.

```bash
python3 src/ui-ux-pro-max/scripts/render_page.py "operations dashboard" --layout dashboard --content dashboard.json --brand-color "#2563EB" --palette-mode light --palette-id generated-deeper --output dashboard.html
```

The installed skill includes `render_page.py` beside `search.py`. Leave out
`--content` for an example, use `--rtl` for Persian right-to-left layout, and
add `--force` to replace an existing HTML output. Open the result in a browser
or edit it as normal HTML. Use the selected palette ID from a palette comparison
with the same brief and brand colors.

The examples show the input for dashboard, landing, and content pages.

```json
{"title":"Team activity","description":"Review this week's work.","action":"View reports","metrics":[{"label":"Published","value":24}],"reports":[{"name":"Weekly summary","owner":"Analytics","status":"Ready"}]}
```

```json
{"title":"Reporting for teams","description":"Turn activity into reports.","action":"Explore features","features":[{"title":"Review queues","description":"See what still needs a review."}]}
```

```json
{"title":"Reporting guides","description":"Find guidance for your team.","featured":{"title":"Start a report","description":"Choose the measures that matter."},"articles":[{"title":"Write a summary","description":"Include the decision and the next action."}]}
```

The sections use semantic color roles and locally available fonts. Content fields
are rendered as text. New code and fixtures belong to the MIT-licensed project.

### HTML template library

The library offers 201 editable HTML templates across 33 families. Fifty
templates focus on software delivery, covering dashboards, reports, team and
agent communication, engineering workflows, quality, risks, dependencies, and
releases. Each template has an editable example. The design-system generator
supplies its palette and typography. The standalone HTML works offline.

For a product owner update, start with `--example dev-report-owner-weekly`
and use `--layout dev-report-owner-weekly` when rendering your edited example.

The examples for `agent-task-brief`, `agent-progress-checkpoint`, and
`agent-to-developer-handoff` follow the same work item. Use the brief to set
acceptance checks, the checkpoint to request a decision, and the handoff to
record that decision and show the developer how to rerun verification. Carry
the work item, fixture references, and decision ID forward in your own examples.

```bash
python src/ui-ux-pro-max/scripts/render_page.py --list
python src/ui-ux-pro-max/scripts/render_page.py --list --json
python src/ui-ux-pro-max/scripts/render_page.py --example shop-checkout > checkout.json
python src/ui-ux-pro-max/scripts/render_page.py "checkout shipping ecommerce" --layout shop-checkout --content checkout.json --output checkout.html
```

Edit the section titles and rows in the example JSON, then render again. The
example shows the fields and row order for each section. For Persian text, save
your content as UTF-8 JSON and use `--rtl` to set the direction and shared control
labels. Use the palette flags to apply a specific design.

In Windows PowerShell, pipe the `--example` command to
`Set-Content -Encoding utf8 checkout.json` to save an editable JSON file.

Example forms validate sample fields in the browser and display an explanation
when JavaScript is disabled. Connect checkout, accounts, and other backend
actions in your app.

### Layouts matched to page purpose

The template key selects the page composition. Product browsing, deadlines,
forms, decisions, dashboards, and other tasks each put the relevant sections
first. Alternate section content still uses stable local anchors and the
site's shared color tokens.

A catalog `products` or `gallery` section can include an optional `images`
array with one entry per row. Use `null` for a row without an image or an
object with `src` (a PNG, JPEG, or WebP base64 data URL) and `alt`
(descriptive alternative text). Offline outputs embed the images. Each
image can be up to 512 KiB and 4,096 pixels per side, with 4 MiB per page.
The storefront, product detail, and collections examples include demo
photos. Supplying `images` gives the author control over every row in that
section.

For a `products` section, add `links` with one URL or `null` per row.
A URL makes that product's name a link. Use
`../PRODUCT-SLUG/index.html` to link to a generated product page.

The `landing` and `shop-product` templates can also use `action_url` in their
page content to set the destination of the main link. Its label comes from
`action`. Omit `action_url` to use the template's in-page destination.
Site exports check local destinations before creating the output.

### Page presentation options

Use `presentation` in a page's design configuration. `width` can be
`reading`, `standard`, or `wide`. `density` sets the spacing to `compact`,
`comfortable`, or `spacious` and retains the size of interactive controls.
A site can also set these two options as defaults for its pages.

Catalog pages support three compositions. `purpose` uses the template's
task-specific arrangement. `stack` places the sections in one column.
`split` puts the first section alongside the remaining sections when
space permits and collapses to one column on narrower screens.

For example, in a page configuration in `config.json`:

```json
{
  "template": "dev-report-owner-weekly",
  "slug": "review",
  "presentation": {
    "composition": "split",
    "density": "compact",
    "width": "wide",
    "sections": {"order": ["decision", "evidence"], "hide": ["background"]}
  }
}
```

In `content.json`, give the relevant sections optional unique `key`
values such as `"decision"`. Sections without a key can be selected by
their original positions, such as `"section-1"`. Use keys to preserve
anchors when editing the source order. Explicit ordering is available in
`stack` and `split`. Unlisted sections follow in their source order.
Hidden sections are omitted from the page and its section navigation.

### Build a Product Delivery Catalog

Select `product-delivery-catalog` for one complete report with a cover,
chapter index, and linked report pages. Each report page has a starting
point, the change, findings, and a takeaway. Add status, measurements, or
source links when the evidence calls for them.

```bash
python src/ui-ux-pro-max/scripts/render_page.py --example product-delivery-catalog
python src/ui-ux-pro-max/scripts/render_page.py "product delivery evidence" --layout product-delivery-catalog --content report.json --output delivery.html
```

Save the example JSON as `report.json` and edit its contents. To use a data
folder, put `"template": "product-delivery-catalog"` and a brief in
`config.json` and wrap the report in the `content` field of `content.json`. To add a cover photo,
set `cover_image` to an object with `src` and `alt`. Use a path relative to the
data folder for a local PNG, JPEG, or WebP file.

Each chapter has a title and a `pages` array. Each page has a stable `key`,
`title`, `summary`, `starting_point`, `what_changed`, `findings` and
`takeaway`. Keep keys unique across the report. Adding, removing, or
reordering pages updates the index and previous/next links. Every page
has its own anchor in the document. Search narrows the chapter index by
the report text. Use “Print all pages” or the browser's print command for
the complete report.

### Motion profiles

A motion profile adds entrances, scroll reveals and count-up numbers to a page, with no package and no network request. The profiles are `still`, `calm`, `lively` and `playful`. With no profile and no theme default, the page is byte-identical to a page rendered without the option. `none` turns the profile off, including a theme's default one. Reduced-motion settings always win, and content is never hidden. The reference is [motion-profiles.md](motion-profiles.md).

```bash
python src/ui-ux-pro-max/scripts/render_page.py --list-motion-profiles
python src/ui-ux-pro-max/scripts/render_page.py --list-motion-profiles --json
python src/ui-ux-pro-max/scripts/render_page.py "B2B analytics SaaS" --layout landing --motion-profile lively --output landing.html
```

In a data folder, add `motion_profile` to `config.json`. From Python, pass `motion_profile="lively"` to `render_page`. The page carries `data-motion-profile` on `<html>`. The profile CSS comes after the template and theme CSS and before author CSS. With a design theme it sits in `@layer uipro-motion`, declared after `uipro-theme`; without one it is unlayered. The runtime script, when the page needs one, is inline. An unknown id fails before anything is written and lists the known ids. `--data-dir` takes the profile from `config.json` only.

### Design themes, decoration sets and defaults

Pass `--design-theme <id>` to render with a design theme. See [themes.md](themes.md). A theme can also name a default decoration set and a default motion profile. Those defaults apply when you leave the option out. A flag replaces its default, and `none` turns it off:

- `--decoration-set <id>` adds a decoration set. Run `--describe` to list the ids. `--decoration-set none` turns off the theme's default set.
- `--motion-profile <id>` replaces the theme's default profile. `--motion-profile none` turns it off.

Without a theme, a decoration set still applies, on the default look `boring-default`. The page then carries `data-design-theme="boring-default"`. Without a theme and without a set, the output is the same as before.

In a data folder, put `design_theme`, `decoration_set` or `motion_profile` in `config.json`. `--data-dir` accepts only `--output`, `--brand-profile` and `--force`, so set these in the file. An unknown id fails before anything is written. The error names the field and lists the known ids.

### Describe the template system

`--describe` prints the templates, the design themes, the motion profiles, the decoration sets and the materials. It prints one line for each item, with the flag to use. Add `--json` for the same data as compact JSON. `--describe` runs alone, so it takes no rendering option.

```bash
python src/ui-ux-pro-max/scripts/render_page.py --describe
python src/ui-ux-pro-max/scripts/render_page.py --describe --json
```

A theme chooses its material with its `material` field. [materials.md](materials.md) describes the materials.
