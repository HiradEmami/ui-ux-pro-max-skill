# Sites

Reference for `render_site.py`, which exports several pages with shared assets,
and for the site data folder (`config.json`, `content.json`, local assets).
Commands run from the repository root. Presets and overlays are configured per
page, so read [pages](pages.md) first if you have not rendered a single page.

Related: [local tools](local-tools.md) for review, dashboard and MCP editing,
[localization and branding](localization-and-branding.md) for language and brand
settings, and the [template and site reference](README.md).

### Export a site with shared assets

Use `render_site.py` for a multi-page site. All 201 templates are available.
Every page loads the shared base, theme, and interaction styles, followed by
its own CSS. A page loads shared JavaScript files only for the interactions it
uses. The site index has its own script for live search.

```bash
python src/ui-ux-pro-max/scripts/render_site.py "operations dashboard" --output-dir site
python src/ui-ux-pro-max/scripts/render_site.py "software delivery" --layout dashboard --layout agent-to-developer-handoff --output-dir team-site
```

```text
site/
  index.html
  index.css
  index.js
  assets/
    base.css
    theme.css
    interaction.css
  pages/
    dashboard/
      index.html
      page.css
      page.js
```

For one-off edits to an exported site, shared layout is in `assets/base.css`
and generated page styles are in `page.css`. For changes that survive a new
build, use the editable CSS sources in the data folder described below.
For custom behavior, link the optional `page.js` from the exported page's
HTML with a deferred script tag.

Tables supplied in JSON or CSV render to HTML. Scrolling, disclosures, date
fields, and ordinary links use browser controls. JavaScript provides behavior
such as timers, slideshow navigation, and local form feedback. Standalone
exports include only the scripts their visible components use.

To change the colors of an exported site, supply a new brand color to the
same palette engine. It uses the saved product category and writes the complete
semantic palette to `assets/theme.css`.

```bash
python src/ui-ux-pro-max/scripts/render_site.py --apply-theme --output-dir site --brand-color "#0F6B56"
```

You can also choose `--palette-mode light` or `--palette-mode dark`, and an
eligible `--palette-id`. The shared theme loads before page styles, so
deliberate page-level overrides still apply.

Use `--layout` repeatedly for a subset, or use `--pages` with a UTF-8 JSON array.
Each entry requires a template key and can have its own slug, content, and
right-to-left setting. Use the output of `render_page.py --example TEMPLATE`
as the value of `content` and edit it for that page.

```json
[
  {"template":"dashboard","slug":"overview"},
  {"template":"agent-to-developer-handoff","slug":"review"},
  {"template":"agent-to-developer-handoff","slug":"second-review","rtl":true}
]
```

Choose the palette once with the same flags as `render_page.py`. Open the site
index locally or serve the entire folder over static hosting. Keep the relative
asset paths intact when sharing it. Choose a fresh output folder for a new
export to preserve edits in an existing site. Use `render_page.py` when you
want the standalone, single-file HTML preview.

### Build from a data folder

Put presentation choices in `data/config.json` and source content in
`data/content.json`. Source files can sit in subdirectories of `data/`.
Render to a separate destination and edit the source files for the next build.

Editable CSS is optional and stays next to the JSON source.

| Source file | Edit it for |
| --- | --- |
| `data/styles/site-custom.css` | Brand typography, colors, or styling shared across pages |
| `data/styles/<slug>/inherited-overrides.css` | A page-specific change to a shared component, such as the checkout button |
| `data/styles/<slug>/page-custom.css` | The page's own layout and styling |

Use the page slug from `config.json`, or the template key if the slug is omitted.
For an appearance-only edit, change the corresponding source stylesheet and
render again. Generated HTML, JavaScript and the shared interaction stylesheet
come from the templates. The site loads the generated base, theme and
interaction styles first, then the optional site style, the generated page CSS,
and the two optional page styles in the order above. Empty optional files are
omitted. Standalone data-folder rendering uses the template key and embeds
the same stylesheet sources in its portable HTML output.

The [Fieldwork Supply data bundle](../../projects/fieldwork-supply/data/config.json)
includes separate store, product, and checkout styles. The
[Fieldwork Operations bundle](../../projects/fieldwork-operations/data/config.json)
contains the dashboard and the product delivery report.

```bash
python src/ui-ux-pro-max/scripts/render_site.py --data-dir data --output-dir site
```

For example, `data/config.json` selects two templates and gives the report
a page-specific layout.

```json
{
  "brief": "stationery shop and delivery reporting",
  "layout": {"footer": true, "navigation": "top"},
  "themes": {"default": "system"},
  "pages": [
    {"template": "shop-catalog", "slug": "shop"},
    {"template": "dev-report-owner-weekly", "slug": "report",
     "layout": {"footer": false}}
  ]
}
```

In `data/content.json`, the `pages` object supplies each page's content by
slug. A missing page entry or a `null` value uses that template's sample.
Use the template's editable example to see the fields it accepts.

```json
{
  "pages": {
    "shop": {
      "title": "Stationery shop",
      "description": {"$file": "copy/store.txt"},
      "action": "Browse stationery",
      "sections": [
        {
          "kind": "products", "title": "Weekly planners",
          "rows": [["Desk pad", "$14", "A page for the week ahead."]],
          "images": [{"src": "images/desk-pad.jpg", "alt": "Weekly desk pad"}]
        }
      ]
    },
    "report": {
      "title": "Delivery report",
      "description": "This week's decisions and evidence.",
      "action": "Read the review",
      "sections": [
        {"kind": "markdown", "title": "Review", "rows": {"$file": "copy/review.md"}},
        {"kind": "table", "title": "Evidence", "rows": {"$file": "tables/evidence.csv"}}
      ]
    }
  }
}
```

A relative `$file` reference reads UTF-8 TXT or Markdown as text, or CSV as
rows starting with the header. The Markdown section renders headings,
paragraphs, lists, quotes, code, and emphasis, and escapes raw HTML.
Image sources in product and gallery rows can use a local relative path.
The exporter embeds the image so the output works offline. Shared records and
sections can be defined as `data` and `blocks` in `content.json`.

For a standalone file, use `brief` and `template` in `config.json`
with the optional RTL and palette settings, and wrap the page's values in
`{"content": {...}}` in `content.json`.

```bash
python src/ui-ux-pro-max/scripts/render_page.py --data-dir data --output page.html
```

### Reusable section presets

Select presets in a page's `presentation.presets` using a preset name and
a unique section key. Supply the data for each key in that page's
`content.presets`. A page content object containing just `presets` keeps
the template's native example content.

For example, add this to a page in `data/config.json`:

```json
{
  "template": "content",
  "slug": "portfolio",
  "presentation": {
    "presets": [
      {"preset": "about", "key": "bio"},
      {"preset": "gallery", "key": "portfolio-photos"}
    ]
  }
}
```

Then give `pages.portfolio` in `data/content.json` its preset content:

```json
{
  "presets": {
    "bio": {"title": "About me", "name": "Alex", "bio": "I design accessible sites."},
    "portfolio-photos": {
      "title": "Recent work",
      "items": [
        {"image": {"src": "images/desk-pad.jpg", "alt": "A weekly desk pad"}, "caption": "Stationery study"}
      ]
    }
  }
}
```

Each preset needs a title and its own fields.

| Preset | Fields |
|---|---|
| `about` | `name` and `bio`, optional `role` and `image` |
| `contact` | At least one of `email`, `phone`, `address`, or a HTTPS `website`, optional `hours` |
| `appointment` | `timezone` and `slots`, optional `description` and HTTPS `booking_url`. Each slot needs a `label` and can include `details`, `available`, and `booking_url` |
| `table` | `rows` beginning with the header, optional `description` or `empty`. Rows can come from a CSV `$file` |
| `image` | `image`, optional `caption` and `credit` |
| `gallery` | `items` with an `image` and optional `caption`, optional column cap `columns` |
| `slideshow` | `items` with an `image` and optional `caption`. Uses manual controls and displays the images with JavaScript disabled |
| `faq` | `items` with a `question` and `answer` for each disclosure |
| `pricing` | `plans` with `name` and `price`, optional `period`, `description`, `features`, `featured`, and `action` |
| `testimonials` | `items` with `quote` and `name`, optional `role` and `image` |
| `tabs` | `items` with `label` and `body`, optional `heading` and `image` |
| `cta` | `description` and `primary` action, optional `secondary` action. Actions can link to another exported page |
| `newsletter` | HTTPS form `action`, optional `description`, `submit_label`, `email_field`, and `privacy` link |
| `steps` | Ordered `items` with a `title` and `description` |
| `help` | `topics` with `title` and `body`, optional `intro` and `glossary` entries with `term` and `definition` |
| `back-to-top` | Optional `label`. Clicking returns focus to the start of the page |
| `timer` | Positive integer `duration_seconds`, optional `description` and `start_on_overlay` key. Includes Start, Pause, and Reset |
| `date-picker` | Native date field. Optional ISO `min`, `max`, and `value`, optional `label` and `description` |
| `collapsible` | `items` with `label` and `body`, optional `open` and `image`. Set `exclusive` to open one at a time |
| `empty-state` | `message` and an optional `action` with `label` and `url` |
| `error-state` | `message` and an optional `action` with `label` and `url` |
| `breadcrumb` | Ordered `items` with `label` and `url`. The last item has just a label |
| `pagination` | Ordered `items` with `label` and `url`. Exactly one item has just a label and represents the current page |


An image has a local `src` and descriptive `alt` text. Exports embed raster
images for offline viewing. Appointment data lists the provided slots;
a booking link hands the visitor to the service that manages reservations.

On a catalog page, use preset keys in `presentation.sections` to hide
presets or reorder content presets. On the three pages with bespoke content
schemas, content presets follow the native sections in config order.
The standalone renderer uses the same `presentation.presets` option
and reads the page's `presets` inside `content.json`'s `content` object.

### Navigation, empty states, and recovery

A table with only a header can use `"empty": {"message": "No orders yet."}`.
Rows take precedence when present. Empty and error presets can offer a next
step such as a link to the shop or a real retry URL. An action can use HTTPS,
a fragment on the current page, or a generated site page path.

Breadcrumbs appear before page content, and pagination follows it. Pagination
takes links to pages you have chosen and adds Previous and Next where
available. It is omitted when the list contains just the current page.
For example, a pagination preset's content can be:

```json
{
  "title": "Order pages",
  "items": [
    {"label": "1"},
    {"label": "2", "url": "../orders-2/index.html"}
  ]
}
```

Use `../SLUG/index.html` for another generated page or `../../index.html`
for the site's index. Site exports verify these destinations before writing.
All four presets work without JavaScript.

Enable the optional `404.html` with `"not_found": {}` in the site's
`data/config.json`. Add an optional `not_found` object to `data/content.json`
for `title`, `message`, or `home_label`. The default text follows the site's
language. Set `base_path` in the config to the site's mount path, such as
`/manual/`, for links and assets to resolve even from a nested missing URL.
The default mount path is `/`. Use `"base_path": null` for opening the file
directly from disk. Configure the host to serve this document with HTTP 404.
The `--pages` site object accepts the same options and copy in its single
`not_found` object.

### Overlay presets

Choose an overlay by name in `presentation.presets`. Supply its `title` and
fields under the same key in `content.presets`. All overlays accept an optional
`trigger` label. Notices, previews, and other informational overlays open and
close as native popovers without JavaScript. Older browsers show their content
in an expandable section. Overlays that submit a result or copy to the
clipboard use JavaScript and retain readable content without it.

To open an overlay as part of another action, point the action's `url` to its
section. An action URL of `#template-section-confirm-order` opens a configured
overlay with the key `confirm-order`. Closing returns focus to the control
that opened it. Action objects contain `label` and `url`. URLs can be HTTPS or
a valid fragment in the same page. A linked preset action uses a small shared script to coordinate
opening an overlay or closing it before navigating to another section. The
link still points to its section without JavaScript.

| Overlay preset | Fields in addition to title and trigger |
|---|---|
| `overlay-confirm` | `description`, optional `submit` label |
| `overlay-typed-confirm` | `description` and exact `confirmation` text, optional `submit` |
| `overlay-select` | `prompt` and `options` for a single choice |
| `overlay-multi-select` | `prompt` and `options` for one or more choices |
| `overlay-vote` | `prompt` and `options` for a single vote |
| `overlay-rating` | Optional `prompt` for a rating from 1 to 5 |
| `overlay-feedback` | Optional `prompt` for written feedback |
| `overlay-report-issue` | `categories` for a report with summary and details |
| `overlay-preferences` | `options` with optional `checked` defaults, optional `prompt` |
| `overlay-date` | Optional ISO dates `min`, `max`, and `value`, optional `prompt` |
| `overlay-notice` | `message`, optional `action` |
| `overlay-welcome` | `intro` and `features` text array, optional `action` |
| `overlay-shortcuts` | `shortcuts` with `label` and `keys` arrays |
| `overlay-image-preview` | Local `image`, optional `caption` |
| `overlay-share` | HTTPS `url`, optional `description` |
| `overlay-code` | `code`, optional `language` |
| `overlay-acknowledge` | `message`, optional `checkbox_label` and `submit_label` |
| `overlay-download` | `file` with `label` and HTTPS `url`, optional `description` and `size` |
| `overlay-quick-actions` | `actions` with `label` and `url`, optional `description` per item |
| `overlay-detail-drawer` | `description` and `details` with `label` and `value`, optional `action` |

The decision and input overlays also accept `description` and `submit`.
Choice options and categories use `{label, value}` objects. Vote, multi-select,
and preferences accept an optional description per option.

Submitting a local overlay dispatches a bubbling `uipro:overlay-action`
event. Its detail contains `overlay`, `section`, and the ordered `fields`
name/value pairs. Connect a site handler to persist votes or feedback or
apply confirmation to application data. The share and code overlays offer
manual selection when clipboard access is unavailable.

The newsletter form submits directly to its configured HTTPS provider.
The appointment preset uses the links to its configured booking service.

### Connecting interactive presets

A timer starts from its own control, from a preset action linked to its
section, or after the overlay selected in `start_on_overlay` submits.
For example, a CTA with URL `#template-section-break` starts the timer
whose key is `break`. In the timer's content, `"start_on_overlay": "approve"`
starts it after completing the action overlay whose key is `approve`.
The builder checks that the configured overlay is present and can submit.

The timer uses a deadline so a background tab can catch up. On completion it
dispatches the bubbling `uipro:timer-complete` event. The date picker uses
the browser's date control and dispatches `uipro:date-selected` with the
section ID and selected ISO date or `null` when cleared. Date entry and
collapsible sections retain their native behavior with JavaScript disabled.

### Light and dark site themes

Add `--theme-switcher` when exporting to offer Light, Dark, and Device
settings. The existing color engine builds both palettes from the same brand
input. The visitor's choice follows them between pages of the export.

```bash
python src/ui-ux-pro-max/scripts/render_site.py "operations dashboard" --theme-switcher --brand-color "#0F6B56" --output-dir team-site
```

For different palettes by mode or page, put a `themes` object in the
`--pages` JSON. The site default can be `system`, `light`, or `dark`.
A page inherits each mode that it leaves unspecified. Each configured mode
accepts `brand_colors` (a list with one HEX seed or explicit `ROLE=HEX` values) and an
eligible `palette_id`. Here the weekly report inherits the site's light
palette and defines its own dark palette.

```json
{
  "themes": {
    "default": "system",
    "light": {"brand_colors": ["#0F6B56"]},
    "dark": {"brand_colors": ["#0F6B56"]}
  },
  "pages": [
    {"template": "dashboard", "slug": "overview"},
    {"template": "dev-report-owner-weekly", "slug": "weekly-report",
     "themes": {"dark": {"brand_colors": ["#0E7490"]}}}
  ]
}
```

On a switchable export, `--apply-theme` recolors both shared modes, or only
the selected mode when combined with `--palette-mode light` or
`--palette-mode dark`. Page palettes remain in their own stylesheets.
Change the default or a page's palette in the plan and export again to
apply that configuration.

### Top navigation and dashboard sidebar

Use a site configuration with `--pages` to try both navigation settings.
The top bar links the exported pages. The dashboard sidebar links to sections
within the dashboard. Set site defaults in `navigation` and change either
setting for a specific page in its own `navigation` object.

```json
{
  "navigation": {"topbar": true, "sidebar": true},
  "pages": [
    {"template": "dashboard", "slug": "overview"},
    {"template": "dashboard", "slug": "compact", "navigation": {"sidebar": false}},
    {"template": "dev-report-owner-weekly", "slug": "weekly-report"}
  ]
}
```

```bash
python src/ui-ux-pro-max/scripts/render_site.py "operations dashboard" --pages navigation.json --output-dir team-site
```

The sidebar flag in this navigation shorthand applies to the dashboard template.
Use the layout settings below to control both panels on any template.

### Modular site layout

Use a `layout` object in the `--pages` configuration to assemble the shared
header, footer, site navigation, and panels around any of the 201 templates.
Site settings apply across the export. Each page can specify its own values
in its `layout` object. The template supplies the page content and local
section targets.

| Setting | Values |
|---|---|
| `header`, `footer` | `true` or `false` for each shared region |
| `navigation` | `"top"`, `"left"`, `"right"`, `"bottom"`, or `"hidden"` |
| `mobile_navigation` | One or two exported page slugs pinned in the narrow-screen top navigation. Use `[]` to disable |
| `mobile_drawer` | `true` opens the narrow-screen site menu as a drawer. Default `false` |
| `left_panel`, `right_panel` | `"fixed"`, `"collapsible"`, or `"hidden"` for each physical side on desktop |
| `icons` | `"start"`, `"end"`, or `"hidden"` for navigation link icons |
| `animation` | `true` or `false`. Motion follows the reduced-motion preference. |

Panels use a single-column reading order on narrow screens. The left panel
links to sections on the current page. The right panel links to adjacent
pages. Use the site navigation to jump to exported pages.
With top navigation and `mobile_navigation`, narrow screens show the pinned
links and a native menu for the remaining destinations. For example,
`"mobile_navigation": ["overview", "weekly-report"]` keeps those two pages
directly reachable on a phone. The full top navigation is available on desktop.
Set `"mobile_drawer": true` to open the narrow menu as a native drawer with
a close button. Browsers without popover support use a disclosure. The
drawer also works without pinned links, and a page can turn it off in its
own `layout` object.

```json
{
  "layout": {
    "header": true, "footer": true, "navigation": "top",
    "left_panel": "fixed", "right_panel": "collapsible",
    "icons": "start", "animation": false
  },
  "pages": [
    {"template": "dashboard", "slug": "overview"},
    {"template": "dev-report-owner-weekly", "slug": "weekly-report",
     "layout": {"navigation": "right", "left_panel": "collapsible", "icons": "end"}},
    {"template": "agent-to-developer-handoff", "slug": "handoff",
     "layout": {"header": false, "footer": false, "navigation": "bottom", "left_panel": "hidden"}}
  ]
}
```

```bash
python src/ui-ux-pro-max/scripts/render_site.py "software delivery" --pages layout.json --output-dir team-site
```

For a single-page customization, put `layout` on that page and use the
site-level settings only when you want them across the whole export.
Export to a fresh folder to apply a new layout plan to a copy of the site.
The shared palette can be updated in place with `--apply-theme`.

### Shared sections and project data

A site plan can keep named catalog sections in `blocks` and shared records in
`data`. Place a `$block` object in a catalog page's `content.sections` list
to use that section. A page can override its title or its rows. Use
`{"$data": "project.deadline"}` wherever a content field should read from
the shared record. The value keeps its JSON type and must fit the expected
field. The same data references also work in content fields of the
dashboard, landing, and content layouts.

```json
{
  "data": {"project": {"deadline": "10 December 2026"}},
  "blocks": {
    "delivery": {
      "kind": "facts", "title": "Delivery snapshot",
      "rows": [["Delivery date", {"$data": "project.deadline"}]]
    }
  },
  "pages": [
    {"template": "dev-dashboard-sprint-health", "slug": "dashboard",
     "content": {"title": "Delivery dashboard", "description": "Current delivery plan.",
       "action": "Read delivery details", "sections": [{"$block": "delivery"}]}},
    {"template": "dev-report-owner-weekly", "slug": "weekly-report",
     "content": {"title": "Weekly delivery report", "description": "Update for the product owner.",
       "action": "Open the weekly snapshot",
       "sections": [{"$block": "delivery", "overrides": {"title": "Weekly delivery snapshot"}}]}}
  ]
}
```

### Design themes, decoration sets and defaults

`--design-theme <id>`, `--decoration-set <id>` and `--motion-profile <id>` on `render_site.py` set the look of every page and of the site index. In a site plan file or in the site `config.json`, the same settings are the keys `design_theme`, `decoration_set` and `motion_profile`. A theme can name a default decoration set and a default motion profile. Those defaults apply when the option is left out. A flag replaces its default, and `none` turns the set or the profile off. The CLI flag wins over a plan file.

```bash
python src/ui-ux-pro-max/scripts/render_site.py "operations dashboard" --layout dashboard --layout content --design-theme atelier --output-dir site
```

Without a theme, a decoration set renders on `boring-default`. The site then carries `data-design-theme="boring-default"`, and its theme file holds only the set's decorations. Without a theme and without a set, the export is the same as before.

`--describe` prints the themes, the decoration sets, the motion profiles and the materials, with their defaults. Add `--json` for compact JSON. `--describe` runs alone and rejects the other site options. A data folder takes these settings in `config.json`, because `--data-dir` accepts only `--output-dir` and `--brand-profile`. See [themes.md](themes.md) for how a theme is built.

### Motion profiles

`--motion-profile <id>` on `render_site.py` (or `motion_profile` in a site plan file, in the site `config.json`, or in `export_site`) applies one profile to every page and to the site index. The ids and rules are the ones in [motion-profiles.md](motion-profiles.md); the CLI flag wins over a plan file. With no profile and no theme default, the export is byte-identical to one made without the option. `none` turns the profile off, including a theme's default one.

```bash
python src/ui-ux-pro-max/scripts/render_site.py "Field operations" --layout landing --layout dashboard --layout content --motion-profile lively --output-dir site
```

| File | Notes |
| --- | --- |
| `assets/motion-profile.css` | New. Linked after `interaction.css` (and after `assets/design-theme.css` on a themed site), before the author's style files. On a themed site it is `@layer uipro-motion`, declared after `uipro-theme`. Without a theme it is unlayered. |
| `assets/motion-profile.js` | Written only when a page needs the runtime, and linked with a deferred script tag only on the pages that need it. |

Every page and the index carry `data-motion-profile` on `<html>`. The 404 and maintenance pages keep the default look and carry no profile. Page-to-page view transitions, for profiles that ask for them, need pages served over HTTP(S) and do nothing on `file://`.
