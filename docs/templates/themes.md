# Design themes

A design theme is a named layer over the template CSS. It can change colors,
typography, component styles, layout and decoration for every template at once,
without touching any template markup. The original look is the theme
`boring-default`. Rendering with `boring-default`, or with no theme at all,
produces exactly the same bytes as before themes existed.

This page is the reference for using a theme and the standard for adding one.
The code is `src/ui-ux-pro-max/scripts/template_themes.py`. The design and the
lane contract are in
[the visual upgrade spec](../superpowers/specs/2026-12-01-template-visual-upgrade-design.md).

## Theme, color mode and brand

Three settings change how a page looks. They stack, and they do not replace each other.

| Setting | What it is | Where you set it |
| --- | --- | --- |
| **Design theme** | A whole visual identity: palette, type, shape, decoration. | `--design-theme`, `design_theme` |
| **Color mode** | Light or dark (or a light, dark and device switcher on a site). | `--palette-mode`, `themes`, `--theme-switcher` |
| **Brand** | One organization's name, logo and seed colors. | `--brand-color`, `--brand-profile`, `brand` |

The existing site key `themes` and the flag `--theme-switcher` keep their old
meaning: they choose light and dark color modes. They never choose a design
theme.

How a brand seed meets a theme palette: the theme palette applies, and the
brand seeds replace only the roles they set. A `primary` seed replaces
`--color-primary`, `--color-on-primary` and `--color-ring`. A `secondary` seed
replaces `--color-secondary` and `--color-on-secondary`. An `accent` seed
replaces `--color-accent` and `--color-on-accent`. A seed role is skipped,
and the theme color kept, when the brand color would be below 3:1 against the
theme's `background` or `card`, or when its `on_*` text would be below 4.5:1
on it. The ring is checked on its own, because the ring that comes with a
`primary` seed belongs to the product type and not to the brand: when it would
be below 3:1 against the theme's `background` or `card`, the theme keeps its own
ring and still takes the brand's primary. Every other role keeps the theme value.
A theme with no palette keeps the design-system colors, and brand seeds work as
they always did.

## Use a theme

The examples use `atelier`, the first theme built on this system. Run `--list-themes` to see
which themes are registered in your checkout.

```bash
python src/ui-ux-pro-max/scripts/render_page.py --list-themes
python src/ui-ux-pro-max/scripts/render_page.py --list-themes --json
python src/ui-ux-pro-max/scripts/render_page.py "B2B analytics SaaS" --layout landing --design-theme atelier --output landing.html
python src/ui-ux-pro-max/scripts/render_site.py "Field operations" --design-theme atelier --layout landing --layout dashboard --output-dir site
python src/ui-ux-pro-max/scripts/render_site.py --list-themes
```

`--design-theme boring-default` is the same as leaving the flag out. An
unknown id fails before anything is written, and the message lists the known
ids. `--list-themes` accepts only `--json`.

In a data folder, add `design_theme` to `config.json`. The key works in a page
folder and in a site folder:

```json
{ "brief": "B2B analytics SaaS", "template": "landing", "design_theme": "atelier" }
```

In a site plan file (`--pages`), add the same key next to `pages`. The CLI flag wins over the plan:

```json
{ "design_theme": "atelier", "pages": [{ "template": "landing" }, { "template": "dashboard" }] }
```

From Python: `render_page(brief, layout, design_theme="atelier")` and
`export_site(brief, output_dir, design_theme="atelier")`. A site applies one
theme to every page and to the site index. There is no per-page theme.

### Defaults: a theme's set and motion

A theme can carry two defaults: a decoration set (`Theme.decoration_set`) and a motion
profile (`Theme.motion_profile`). `--design-theme atelier` alone then gives the finished
look: atelier defaults to the `editorial` set and the `still` motion profile. Every theme defaults to
`still` (owner decision D18, 2026-12-02): no motion is added until you choose `--motion-profile calm`,
`lively` or `playful`, so a full-page capture always shows every section.

```bash
python src/ui-ux-pro-max/scripts/render_page.py "B2B analytics SaaS" --layout landing --design-theme atelier --decoration-set joy --motion-profile lively --output landing.html
python src/ui-ux-pro-max/scripts/render_page.py "B2B analytics SaaS" --layout landing --design-theme atelier --decoration-set none --motion-profile none --output landing.html
```

- An explicit flag or key (`--decoration-set`, `--motion-profile`, `decoration_set`,
  `motion_profile`) always wins over the theme's default.
- `none` turns that part off, even when the theme has a default for it. Leaving the flag out
  means "not given", and the default applies.
- `boring-default` has no default set and no default motion profile, and a check enforces it.
  With no theme, nothing is on unless you ask for it.
- A decoration set without a theme (or on `boring-default`) renders on `boring-default`: the
  layers and the set's decorations, nothing else. A motion profile works without a theme.
- The theme's own `decorations` come first in the layer, then the pairs the set placed.

[decoration-sets.md](decoration-sets.md) describes the sets, the flags and how a set places itself.
`resolve_look(design_theme, decoration_set, motion_profile)` in `template_themes.py` is the one
function that resolves all three into a `Look` (the theme id, the set, the profile and the
decoration pairs); the renderers call it.

### What a themed site contains

| File | Layer | Notes |
| --- | --- | --- |
| `assets/base.css`, `assets/interaction.css`, `index.css`, `pages/<slug>/page.css` | `uipro-base` | The generated CSS, wrapped. |
| `assets/theme.css` | `uipro-base`, or none | The managed light and dark palette. Its marker line stays first. When the theme layer sets no colors (a decoration set without a theme), the file is the same as on a plain site and stays outside the layers. |
| `assets/design-theme.css` | `uipro-theme` | New. The theme layer. Pages link it after `interaction.css`. |
| `assets/<name>.css` and page style files from the data folder | none | Author CSS. It wins over both layers. |
| a page's own `themes` colors | none | Appended to `page.css` outside the layers. The page's `brand_colors` change only the roles they set, with the same contrast checks as a site seed. For those roles they replace the site's seeds; an empty list removes all of the site's seeds from the page. A page with a `palette_id` leaves the theme palette for that mode and gets the whole palette it names. |

Limits of this round:

- The 404 and maintenance pages keep the default look. They carry no theme attribute.
- `render_site.py --apply-theme` refuses a site whose design theme sets colors, with a message that says to export again. The theme palette sits above the managed `theme.css`, so a recolor would have no effect. A site exported with only a decoration set can be recolored.
- No dashboard or MCP theme picker yet.

## How the layers work

A page or site with a non-default theme is built like this:

- `<html>` carries `data-design-theme="<id>"`.
- Every stylesheet the templates generate sits in `@layer uipro-base { ... }`.
- The theme sits in `@layer uipro-theme { ... }`. The order is declared once
  with `@layer uipro-base, uipro-theme;`, so theme rules win over template
  rules regardless of specificity.
- Author CSS is not in a layer, so it wins over both.

```text
cascade, lowest to highest (normal declarations)
  uipro-base   template CSS, preview defaults, the managed palette
  uipro-theme  palette, typography, decorations, the theme's own CSS
  (unlayered)  author CSS from the data folder
```

Because of the layer order, a theme rule never needs a more specific selector,
a repeated class or `!important` to beat a template rule. Write the plain
selector. The check rejects `!important` in theme CSS for that reason.

Two consequences to remember:

- An `!important` declaration in the base layer (for example `[hidden]` and the
  reduced-motion reset) still beats the theme, because for important
  declarations an earlier layer wins. That is intended: a theme cannot
  switch off hiding or reduced motion.
- A custom property set on a descendant beats the same property set on
  `<html>`, because inheritance runs through the tree, not through layers.
  If a template declares a variable on `main` or a wrapper, the theme must set
  it on that element too (the typography roles do this for fonts).

Inside `uipro-theme` the order is fixed: palette, typography, decorations, the
theme's own CSS. `theme_css(theme_id, ...)` returns that CSS, unwrapped. The
renderers wrap it.

For a single page the design is recolored with the theme palette before the
base CSS is written, so the preview defaults that spell out hex values, such as
`.btn-primary`, and the brand icon follow the theme. A site keeps the managed
`theme.css` as the design-system palette and applies the theme palette only in
the theme layer.

## Files and registration

```text
src/ui-ux-pro-max/scripts/
  template_themes.py            registry, slots, checks, theme_css (this standard)
  template_theme_<id>.py        one module per theme, id with underscores: template_theme_atelier.py
  tests/test_template_theme_<id>.py
```

A theme module imports `Theme` and `register_theme` from `template_themes`,
builds a `Theme` named `THEME`, and calls `register_theme(THEME)` as its last
line. `register_theme` runs the checks below and raises a `ValueError` that
lists every problem, so a bad theme cannot be imported. The four shipped
themes pass `check=False`, because the checks load and read all 200
decorations at every start. `test_template_themes.py` runs `check_theme` on
every registered theme instead. Keep the default for a new theme.

`template_themes.py` imports each theme module explicitly in the block at the
bottom of the file, one `import template_theme_<id>` line per theme. Do not
build the module name at run time: `test_module_layers.py` allows exactly one
computed import in the whole scripts folder, and `template_presets` already
uses it. Importing in either order is safe, because `Theme` and
`register_theme` exist before that block runs.

Layer rule: every `template_*` module is L3. A theme module may import
`template_themes`, `template_typography`, `template_decorations` and L1 or L2
modules. It must not import a `site_*` module or `render_*`.

## The Theme fields

```python
Theme(
    id="atelier",                         # kebab-case, at most 40 characters, unique
    name="Atelier",                       # shown in listings
    summary="One sentence on the look.",  # shown in listings
    palette={"light": {...}, "dark": {...}},   # None keeps the design-system colors
    typography="...",                     # a TYPE_PRESETS id, "from-design", or None
    decorations=(("paper-grain", "page"), ...),   # (decoration id, slot name or selector)
    css="...",                            # component and layout CSS, scoped
    material="paper",                     # a template_materials id; "paper" adds nothing
    decoration_set="editorial",           # the theme's default decoration set, or None for none
    motion_profile="still",               # the theme's default motion profile; every theme uses still (D18)
)
```

The last three fields are optional.

- `material` says what the surfaces are made of: `paper` (the default), `engraved`, `soft-3d` or `glass`.
  It adds CSS between the typography and the decorations. See [materials.md](materials.md).
- `decoration_set` is the id of a set in [decoration-sets.md](decoration-sets.md) (`quiet`, `editorial`
  or `joy`) that renders with the theme when no flag asks for another. `None` means no set.
- `motion_profile` is the id of a profile in [motion-profiles.md](motion-profiles.md) (`still`, `calm`,
  `lively` or `playful`) with the same rule. `None` means none.
- Explicit flags win over both defaults, and `none` turns one off (see "Defaults: a theme's set and
  motion"). `boring-default` keeps `paper`, no set and no profile.

Pick the defaults for the character of the theme, not for how much they add. A theme that already places
the set's wishes by hand (atelier and `editorial`) loses nothing by naming it, and a loud set on a quiet
theme (atelier and `joy`) fights it.

`register_theme` rejects an id that is not kebab-case, a missing name or
summary, an invalid palette, an unknown typography preset, an unknown material,
default set or default motion profile, an unknown decoration, two decorations
that can share an element and use the same channel (see "Decorations"), and any
problem listed under "Component and layout CSS".

## The scoping rule

Every selector a theme writes is under `[data-design-theme="<id>"]`, so two
themes cannot leak into each other and a later site-level switcher stays
possible. A selector that targets the page root (`:root` or `html`) is written
`:root[data-design-theme="<id>"]`.

Slot names and decoration targets are scoped for you. `scope_selector()` and
`target_selector()` in `template_themes` do it: a slot with a selector list is
wrapped in `:is(...)` so a decoration can add `::before` to it, and a
`:root` part becomes the root rule.

Write rules flat. Native CSS nesting is rejected, because the check reads rules
one by one. `@media`, `@supports`, `@container` and `@starting-style` blocks are
allowed. `@keyframes` names must start with the theme id (`atelier-rise`).
`@import`, `@font-face`, `@property`, `@layer` and `@page` are not allowed.

## Slots

A slot is a name for a selector list that really matches across the templates.
Decorations and theme rules may use the name instead of repeating the
selector. Coverage was measured in Edge on all 201 templates rendered with the
default brief, and on a 201-page site with the layout enabled. The first number
is the count of single-page templates that contain at least one match, the
second the same for site pages.

| Slot | Selector | Pages (of 201) | Site pages (of 201) |
| --- | --- | --- | --- |
| `page` | `body` | 201 | 201 |
| `content` | `main` | 201 | 201 |
| `hero` | the page heading block: `main > header`, `header[class$="-heading"]`, `-header`, `-masthead`, `[class$="-hero"]` | 200 | 200 |
| `section` | `main section` | 201 | 201 |
| `card` | `main :is([class*="-card"], article)` | 147 | 147 |
| `heading` | `main :is(h1, h2, h3, h4)` | 201 | 201 |
| `link` | `main a`, minus buttons and calls to action | 200 | 3 |
| `figure` | `main :is(figure, picture)` | 22 | 22 |
| `table` | `main table` | 125 | 125 |
| `quote` | `main :is(blockquote, q)` | 19 | 19 |
| `list` | `main :is(ul, ol)` | 187 | 187 |
| `button` | `main` buttons and `a` elements whose class ends in `-button`, `-action` or `-cta`, and `.btn` | 200 | 200 |
| `nav` | `nav` | 200 | 201 |
| `footer` | `footer` | 0 | 201 |
| `field` | `main` text inputs, `select`, `textarea` | 47 | 47 |
| `stat` | `main :is(dl, [class$="-kpi"], [class$="-stat"], [class$="-metrics"])` | 153 | 153 |

Reading the table:

- `footer` is empty on a bare page, because no template renders a footer. A
  site layout adds `footer.site-layout-footer`, so a footer decoration shows
  up on sites only.
- `link` drops on sites because the layout moves the in-page navigation out of
  `main`. In page templates, most `main a` elements are the "On this page"
  navigation and the call-to-action buttons. Inline links are rare. Style
  navigation through `nav`.
- `card`, `figure`, `table`, `quote`, `field` and `stat` exist only in the
  templates that use those parts. A theme must still look right on a template
  where a slot is empty. Do not rely on `card` being present.
- Site chrome (`header.site-layout-header`, the site navigation, the footer)
  sits outside `main`. Reach it with `nav`, `footer` or a literal selector
  such as `.site-layout-header`.
- `hero` skips `product-delivery-catalog`. Its `book-masthead` is a sticky
  toolbar in a `div`, not a heading block, so a masthead counts as a hero only
  when it is a `header`. A hero decoration on a sticky bar would make it scroll
  away or let the text behind it show through.

The page counts were re-measured on 2026-12-01 with `template_selectors`, which
agrees with Edge on every slot: `button` misses only `product-delivery-catalog`,
and `field` reaches 47 pages (the first count said 201 and 48).

To change a slot, edit `THEME_SLOTS` in `template_themes.py`, re-measure all
201 templates, and update this table in the same change. Update `SLOT_TAGS`,
`SLOT_OVERLAPS` and `SLOT_NESTS` in `template_themes.py` too: the conflict check
reads them, and `test_template_themes.SlotModelTests` re-measures all 201
templates and a 201-page site and fails when one of them is stale.

## Palette

A palette gives both modes a complete map of `--color-*` roles. The roles are
the same names `specimen_color_css` emits, so every template CSS rule that reads
`--color-*` or the `--ui-*` aliases follows the theme.

```python
palette = {
    "light": {"--color-primary": "#7A2E1D", "--color-on-primary": "#FFFFFF", ...},
    "dark":  {"--color-primary": "#E8A87C", "--color-on-primary": "#1A0F08", ...},
}
```

Rules, all checked by `palette_problems()`:

- Both `light` and `dark`, each with all sixteen roles: primary, on-primary,
  secondary, on-secondary, accent, on-accent, background, foreground, card,
  card-foreground, muted, muted-foreground, border, destructive,
  on-destructive and ring.
- Values are `#RRGGBB`. Do not set `--color-outline-text`. It is computed, as
  `var(--color-primary)` when primary reads on the background and
  `var(--color-foreground)` otherwise.
- `palette.dark` has a darker background than `palette.light`.
- Text roles pass WCAG AA, 4.5:1:
  - `foreground` on background and card
  - `card-foreground` on card and background
  - `muted-foreground` on muted, background and card
  - each `on-*` role on its fill (primary, secondary, accent, destructive)
  - `destructive` on background (error text)
  - the computed outline text on background and card
- `ring` is at least 3:1 against background (focus indicators).
- Borders are not checked, but keep them visible against both surfaces.

Reuse the project's helpers instead of a second contrast formula:
`design_system._contrast_ratio(first, second)` returns the WCAG ratio, and
`template_themes.palette_problems(palette)` runs every rule above and names the
failing pair. Call it while you tune the colors.

A single page uses the page's color mode (`--palette-mode`, or the mode the
design system picks for the brief). A site with a light, dark and device
switcher emits both palettes under the same selectors as the site's own color
CSS, one attribute deeper, so the switcher keeps working:

```css
:root[data-uipro-theme="dark"][data-design-theme="atelier"] { ... }
@media (prefers-color-scheme: dark) {
  :root[data-uipro-theme="system"][data-design-theme="atelier"] { ... }
}
```

## Typography

Set `typography` to one of three things:

- the id of a preset in `template_typography.TYPE_PRESETS`. The theme layer
  then sets the fonts, the type scale, the numerals and the role mapping for
  every template, scoped under the theme attribute;
- `"from-design"`, which maps the design library's Google Font pairing to
  licence-free system stacks (`design_typography_css`). Use it when the theme
  should follow the brief's pairing;
- `None`, to keep the current fonts.

Nothing is downloaded and no font files are shipped. Choose a preset for the
mood of the theme, not for a font name that may not be installed. Typography is
emitted before decorations and component CSS, so the theme's own CSS can refine it.

## Decorations

`decorations` is a tuple of `(decoration_id, slot_or_selector)` pairs. The
200 decorations (the last 50 are playful delights) are CSS only, take their color from tokens, and follow light
and dark. See [decorations.md](decorations.md) for the list and the channels.

- The target is a slot name from the table, or a plain literal selector. Both
  are scoped under the theme attribute for you.
- Each decoration declares the channels it occupies (`background`,
  `::before`, `::after`, `::first-letter`, `::marker`, `border`, `outline`,
  `box-shadow`, `text-decoration`, `mask`). Two decorations may not share a
  channel on one element. Registration fails when they do (see below).
- Do not use the same channel in the theme's own CSS on a target that carries
  a decoration. The registration check cannot see it, so review it. A decoration
  set (see [decoration-sets.md](decoration-sets.md)) does see it: it reads the
  theme's CSS and keeps clear.
- Tune a decoration through its tokens in the theme CSS, for example
  `[data-design-theme="atelier"] { --deco-accent: var(--color-accent); }`. The
  tokens are `--deco-ink`, `--deco-accent`, `--deco-soft`, `--deco-paper` and
  `--deco-size`.
- Decorations are wrapped in `@media not print`. Keep them subtle: a
  decoration that lowers text contrast fails the review.

### Conflicts are checked per element

The check does not compare selector strings. It asks whether two decorations that share a channel can paint
the same element. That element is mostly the target. A few decorations paint an element below it, and the check
follows them there: `wink-dot-nav` on `nav` paints the links in the nav (`nav a::after`), and the list markers paint
the items (`> li::before`), so `wink-dot-nav` can clash with `link-arrow` on `link`. `painted_targets` in
`template_themes.py` reads this from the decoration's CSS.

Two stages answer the question, because a theme may use any selector it likes, such as `.workspace-heading` or
`.catalog-card:nth-of-type(2)`, and a static check cannot know what those select.

**1. Registration rejects what it can prove.** `register_theme` fails when two decorations share a channel and
their targets certainly select a common element: the same selector, the same slot, two slots measured to share
elements, or one target that covers the other (`template_selectors.covers`: the `heading` slot covers
`main section > h2`, and `main h2` covers it too). It fails with a message that names both decorations and
targets, the channel, the elements and what to do:

```text
atelier: decorations 'heading-rule' (on 'main section > h2') and 'star-doodles' (on 'main h2') both use ::after
on the same <h2> elements. On one element, ::after can carry only one decoration, so one of the two would never
show. Instead: replace 'star-doodles' with a decoration that uses none of ::after and ::before there
('marker-highlight', 'double-underline' or 'label-tab'); or remove one of the two
```

**2. The rendered page settles the rest.** Two decorations that share a channel on targets that may overlap but
are not proven to (`uncertain_pairs`) pass registration. `render_page` and `render_site` (every page of the site
and its index) then parse the page they produced and select what both paint. They fail only when that is one
real element:

```text
Design theme 'doodle-probe': decorations 'heading-rule' (on 'main section > h2') and 'star-doodles'
(on '[data-section-kind="steps"] h2') both use ::after on a real element of template 'account-recovery', for
example <h2 id="template-section-1-heading"> "Account recovery". On one element, ::after can carry only one
decoration, so one of the two would never show. Instead: replace 'star-doodles' with a decoration that uses
none of ::after and ::before there ('marker-highlight', 'double-underline' or 'label-tab'); or remove one of the
two
```

A site export fails before it writes a file. The message names the template (or the site page and its template),
the element (tag, id, classes and the first words of its text) and how many elements clash. When narrowing the
later target (`h2:not(first target)`) would still leave something to decorate on that page, the message offers it
first; here every steps heading is also a `main section > h2`, so it does not.

- A page is parsed only when the look has an uncertain pair. No theme, `boring-default`, the shipped themes with
  any decoration set, and every decoration set parse nothing and pay nothing.
- `render_page.check_theme_on_templates(theme_id, keys=None)` asks the same question of many templates at once and
  returns `{template: message}` for the ones that clash, so a new theme can be tested against all 201 (or a
  sample) without exporting anything. It renders nothing when the theme has no uncertain pair.
- Registration rejects a target that the selector engine cannot parse, because an unclosed bracket makes a browser
  drop the rest of the theme layer. Write targets as plain CSS selectors, without comments or namespaces.

How the static answers are found:

- Two slots use a measured model in `template_themes.py`: `SLOT_OVERLAPS` (pairs of slots that share an
  element, only `hero` and `section` today), `SLOT_NESTS` (pairs where one stands inside the other) and
  `SLOT_TAGS` (the tags a slot's elements have). A test measures all 201 templates and a 201-page site
  again and fails when a literal is stale. Change `THEME_SLOTS` and these literals drift: re-measure.
- A target written out as a selector is judged from the selector. Two targets cannot overlap when the tags of
  their subjects do not intersect, or a pair of subjects contradicts (`[x="a"]` against `[x="b"]`,
  `:nth-of-type(1)` against `:nth-of-type(2)`, or `a.btn` against `a:not(.btn)`). A condition on an ancestor
  cannot separate two targets, because one element can have both ancestors.
- `targets_may_overlap` is the cautious answer (when in doubt, yes). `targets_overlap_proven` is the certain one.
  A decoration set uses the cautious answer, so it never leaves an uncertain pair for a page to find.

How to fix a conflict, in the order the message lists them:

1. Narrow one target so the two cannot meet, for example `h2:not(main section > h2)`. This keeps both.
2. Replace the later decoration with one that uses none of the channels already taken on those elements.
   The message names up to three that suit the target.
3. Move it to another slot where its channels are free. The message names up to three, when there are any.
4. Remove one of the two.

Two decorations on slots that cannot share an element never conflict, for example `card` and `footer`.

A table decoration names the part of the table it paints (`background@header`, `background@rows`, `border@cells`),
so `table-header-rule` and `row-pointer` can share a table. `row-marker` and `row-pointer` both use `background@rows`
and conflict. See [decorations.md](decorations.md).

## Component and layout CSS

`Theme.css` holds everything else: shape (radius, borders, shadow), spacing,
component styles, and layout changes. Mechanical rules, all checked by
`css_problems()`:

- Every rule is under the theme attribute (see "The scoping rule").
- No `!important`, no `@import`, no `@font-face`, no native nesting.
- No network reference. `url()` is allowed only for a quoted
  `data:image/svg+xml` image.
- No literal colors. Use `var(--color-*)`, `var(--deco-*)`, `color-mix()`,
  `currentColor` and `transparent`, so the CSS follows both modes. For a
  shadow write `color-mix(in srgb, var(--color-foreground) 14%, transparent)`.
- No `prefers-color-scheme` branch. The palette tokens already change with the mode.
- Logical properties only, for right-to-left support: `margin-inline`,
  `padding-block`, `inset-inline-start`, `border-inline-start`,
  `border-start-start-radius`, `text-align: start`. A physical `left`,
  `right`, `margin-left`, `padding-right`, `border-left`, `float: left` or
  `text-align: right` fails the check. A theme that breaks RTL fails review.
- Motion is optional and subtle, and every `animation`, `transition` and
  `@keyframes` needs an `@media (prefers-reduced-motion: reduce)` rule in the same CSS.
- Never remove an outline. Restyle `:focus-visible` with a visible outline of at
  least 2px and 3:1 contrast. `outline: none` and `outline: 0` fail the check.
- Size budget: `Theme.css` is at most 24,000 bytes, and the whole theme layer
  for one mode (palette, typography, decorations and CSS) at most 64,000
  bytes. A test measures the second.

Rules that need review, because no check can see them:

- Print: the page must stay readable on paper. Decorations are already
  screen-only. Put any decorative backgrounds, shadows and fixed colors of the
  theme CSS in `@media not print`, or reset them in `@media print`. A rule that
  resets the palette tokens needs the theme attribute twice,
  `:root[data-design-theme="<id>"][data-design-theme]`: the palettes of a
  switchable site are one attribute deeper than the plain root rule and would win.
- Presentation options: a page may set `data-presentation-width` or
  `data-presentation-density` on `main`. Leave the width of such a page alone, and
  read `--presentation-gap`, `--presentation-page-padding` and
  `--presentation-panel-padding` before the theme's own values.
- Touch targets stay at least 44px, as the templates already guarantee.
- Do not hide content (`display: none`, `visibility: hidden`) and do not move
  reading order with `order` or absolute positioning.
- Content that scrolls sideways (tables) keeps its scroll region and its focus ring.

## Review checklist

Render each of these with and without the theme, take a screenshot of each in
Edge (see "Screenshots" below), and read it. Do all of them, not a sample.

| Check | Templates |
| --- | --- |
| A bare landing page | `landing`, `content` |
| A dense data page | `dashboard`, `agent-independent-review-findings` |
| A form | `account-sign-in`, `careers-application` |
| A table and facts | `account-team-invite`, `archive-finding-aid` |
| Cards and images | `shop-catalog` |
| A long report | `product-delivery-catalog` |
| A timeline and steps | any template whose sections include `timeline` and `steps` |
| A site with the layout, top navigation and footer | a three-page export with `--layout` options |

For each of those:

- light and dark (`--palette-mode dark`, and a switchable site);
- left-to-right and right-to-left (`--language fa --rtl`);
- desktop (1440px) and mobile (390px) width;
- keyboard: tab through the page and see the focus ring on every control;
- print preview;
- reduced motion, with the OS setting on;
- the browser console shows no error and no network request.

Fail the theme when: text contrast drops below AA anywhere, a control loses its
focus ring, anything overlaps at 390px, RTL mirrors wrongly or leaves a gap on
the wrong side, a decoration hides or lowers the contrast of text, or the page
scrolls sideways.

Screenshots (from the repository root, with Node first on `PATH`):

```bash
python src/ui-ux-pro-max/scripts/render_page.py "B2B analytics SaaS" --layout landing --design-theme atelier --output out.html --force
node .temp/template-visual-upgrade/tools/shoot.cjs out.html out.png 1440 0 light
```

## Tests a new theme must add

Create `tests/test_template_theme_<id>.py`. The generic checks in
`tests/test_template_themes.py` already run for every registered theme (the
checks and the size budget). The theme's own test adds:

- it is registered, and `check_theme(THEME)` returns `[]`;
- every one of the 201 templates renders with it, in light and in dark, and each
  page has `data-design-theme="<id>"` and exactly one `@layer uipro-theme` block;
- an RTL sample (`language="fa"`) and a site export render with it;
- the palette: both modes, and the exact roles the design depends on;
- every decoration id it uses exists and is placed on a slot that matches
  elements (use the table above);
- a site export has `assets/design-theme.css` and links it.

Do not change `boring-default` output. The frozen baselines and
`tests/test_template_themes.py` fail if a theme or a change to the plumbing alters the
bytes of a page or site rendered without a theme.

Finish a theme by running, with Node first on `PATH`:

```bash
python -B -m unittest discover -s src/ui-ux-pro-max/scripts/tests -p "test_template_theme*.py"
python -B -m unittest discover -s src/ui-ux-pro-max/scripts/tests -p "test_module_layers.py"
python -B -m unittest discover -s src/ui-ux-pro-max/scripts/tests -p "test_refactor_site_baseline.py"
```

Then ask the lead to run the asset sync. Do not edit the mirrors under
`cli/assets/` or `.claude/skills/ui-ux-pro-max/` by hand.

## Worked example: atelier

`atelier` is the first real theme and the pattern to copy. Code:
`src/ui-ux-pro-max/scripts/template_theme_atelier.py`. Tests:
`src/ui-ux-pro-max/scripts/tests/test_template_theme_atelier.py`. Use it with
`--design-theme atelier`.

The look is a warm editorial studio: a printed quarterly or a design studio's
monograph. Confident, calm, crafted. It differs from `boring-default` in every
dimension, so a reader sees a different product, not a recolor.

| Dimension | `boring-default` | `atelier` |
| --- | --- | --- |
| Colour | Cool slate, blue actions | Warm paper and ink, one terracotta accent, an olive second voice |
| Type | System sans, tight tracking | Editorial serif display and body, a humanist sans for controls, small caps for labels |
| Shape | 8 to 12px corners, filled boxes | 2px corners, hairline rules instead of boxes |
| Rhythm | 1100px column, 2rem sections | 76rem column, clamp() spacing from 2.5rem to 5.5rem, asymmetric mastheads |
| Decoration | None | Seven quiet ones: grain, rules, ticks, a mat |

### How it is built

The module has five parts, in this order. Copy the order, not the values.

1. **Palette** as two plain dicts of role to hex (`_LIGHT`, `_DARK`). They are the only hex values in the module. `Theme.css` uses tokens only.
2. **Decorations**, a tuple of `(id, target)` pairs.
3. **Selector helpers.** `Theme.css` is written with short tokens that `_expand()` turns into the full scoped selectors: `ATL` is the theme attribute, `ROOT` the root rule, `%hero%`, `%card%`, `%link%` and the other slot names are the slots (a list becomes one `:is()`), and `%slabP%`, `%narrow%`, `%masthead%`, `%cta%` are selector groups the theme defines itself. This keeps the CSS readable and the size down, because a long selector group is written once. The expanded CSS is what the checks lint.
4. **`_CSS_SOURCE`**, grouped by concern with a one-line comment per group: tokens, page, display type, heroes, sections, links and navigation, buttons, cards, figures, forms, tables, colour blocks, print, reduced motion.
5. `THEME = Theme(...)` and the `register_theme` call as the last line. `template_themes.py` gets one `import template_theme_atelier` line.

Sizes: `Theme.css` is 23.1 KB of the 24 KB budget, and the whole theme layer is 54.7 KB of the 64 KB budget for one mode (palette 0.6 KB, typography 24.7 KB, decorations 6.2 KB, the theme's CSS 23.1 KB; 56.9 KB for a switchable site, which carries both palettes). Budget the CSS early. A selector group that is repeated ten times costs ten times, so the colour-block list is applied in one block (see below) instead of as a `:not()` on every rule.

### Palette

The roles in each mode, and the contrast the standard checks. All text roles clear 4.5:1 and `ring` clears 3:1.

| Role | Light | Dark | Notes |
| --- | --- | --- | --- |
| background | `#F5EFE4` paper | `#171411` warm charcoal | foreground 15.3:1 and 15.4:1 |
| card | `#FBF8F1` ivory, a shade lighter than the paper | `#201C17` | a shade, not a box: under 1.2:1 against the canvas |
| foreground | `#1C1915` warm ink | `#F2EADB` cream | |
| muted / muted-foreground | `#EAE2D2` / `#5C5448` | `#2B251E` / `#B9AD9B` | 5.8:1 and 6.9:1 on muted |
| primary / on-primary | `#B4432A` terracotta / `#FFFFFF` | `#E27651` ember / `#1B100A` | 5.6:1 and 6.2:1; primary also reads as text on the canvas, 4.9:1 and 6.1:1 |
| secondary / on-secondary | `#3E5B4C` olive / `#FFFFFF` | `#97BBA5` sage / `#0E1A13` | 7.5:1 and 8.5:1 |
| accent / on-accent | `#D6A64A` ochre / `#1C1915` | `#E4B65C` / `#1A1206` | the quiet third voice: only the alert colour block uses it |
| destructive / on-destructive | `#A8261C` / `#FFFFFF` | `#F29184` / `#220B07` | 6.2:1 and 8.0:1 as error text |
| border | `#D8CFBE` | `#3B342B` | ink at about 17% on paper; the hairline is visible but never a box |
| ring | `#9A3722` | `#F0A07F` | a deeper terracotta, 6.2:1 and 8.8:1 |

Decisions:

- **Terracotta is `primary` and the decorations' accent** (`--deco-accent: var(--color-primary)`). The ochre `accent` stays out of the way, so the page has one accent colour.
- **Dark mode is a different mood, not an inversion.** A charcoal with a brown cast, cream ink and an ember. The ember is a little deeper than a pure tint (`#E27651`) because large colour blocks in a bright salmon look neon on a dark page.
- **Hairlines are tokens, not hexes.** `--atelier-rule` is the ink at 22% over the canvas, `--atelier-hair` 12%, `--atelier-strong` 80%. They are opaque mixes, not transparent ones, because several templates draw a hairline grid by painting a container with the line colour and leaving a one pixel gap between its children; a transparent line colour would show as a grey band.
- **No literal colour in the CSS.** Print uses the system colours `Canvas` and `CanvasText`.

### Typography

The preset is `editorial-serif`: a transitional serif for headings and an old-style serif for body text (Sitka on Windows, Baskerville and Iowan Old Style on Apple systems). Beyond the preset, the theme sets:

- **A humanist sans for controls only** (the body stack of the `humanist-sans` preset, so no font name is repeated): navigation, buttons, badges, the site footer. The stack is written into each rule, not kept in a custom property: a custom property that holds a font stack must be routed by the typography roles, and `test_every_template_font_variable_is_covered` fails for one that is not. A page set entirely in serif reads as a book; controls in a sans stay legible at 13px and look like furniture, not prose.
- **Display size.** `main h1` is `--atelier-display`, `clamp(2.5rem, 1.1rem + 5.4vw, 5rem)`, weight 400, leading 1.08, tracking -0.026em, at most 18ch, `text-wrap: balance`. A hero heading (`[class$="-hero"] h1`, `#landing-title`) goes up to 5.75rem. Weight 400 on a display serif is the editorial choice: the contrast of the face does the work, not the weight.
- **The collision fix.** The original landing hero set the heading at line-height 1.02 and margin 0, so descenders touched the intro. Atelier gives the heading leading 1.08, `margin-block: 0 0.32em` and `padding-block-end: 0.08em`, and puts a larger gap before the call to action. A test pins all three.
- **Intro paragraphs** are step 1.15 to 1.5rem, leading 1.5, muted, at most 46ch, `text-wrap: pretty`. Only `p[class$="-intro"]`, `h1 + p` and the two heading-block intros get it: an early version matched `[class$="-intro"]` and caught the `workspace-intro` container, which greyed out every heading in 47 templates.
- **Small caps** for eyebrows, table headers, labels, navigation and badges (`font-variant-caps: all-small-caps` with tracking), **tabular lining numerals** in tables and stat figures, **large light figures** in stats (`2.25rem` to `3.9rem`, weight 400).
- **Persian and other joined scripts** need nothing from the theme. The typography layer's closing script-safety rules remove tracking, case and small caps, and a probe of five Persian pages found no spaced, uppercase, small-capped or italic joined text.

### Layout

- **Width and gutter.** `inline-size: min(100% - 2 * gutter, 76rem)` on every `main`, gutter `clamp(1.25rem, 0.5rem + 3.4vw, 3.5rem)`, and generous block padding. The templates ranged from 1100px to 1232px; atelier makes them one width. A page that sets `presentation.width` keeps the width it asks for, and at `reading` (736px) its `h1` takes the smaller size of the narrow pages, so in a heading that spans the column a word breaks only when it is longer than about 15 letters. On the few templates whose heading sits in a half-width column, a word can break from about 10 letters.
- **Narrow pages keep their column.** Seven templates narrow their `main` on purpose (a sign-in panel, reading columns). `_NARROW_PAGES` lists them, and the theme leaves their width alone and falls back to a stacked masthead there. A test checks every name is a real template.
- **Asymmetric masthead.** From 62rem, the three masthead blocks that share an `h1`, `p`, `a` structure (`.report-design > .report-masthead`, `.editorial-layout > .editorial-header`, `main > .commerce-heading`) become a two-column grid: the display heading on the left spanning two rows, the deck and the call to action on the right. It reaches 112 templates. The selector is the direct-child form on purpose: 150 templates have one of the three blocks, but some sit inside a half-width column. The first version matched every masthead and set the heading at 5rem in that column, which broke words mid-letter in 18 templates.
- **Sections are ruled, not boxed.** `main > section` and `section[data-section-kind]` lose background, border and radius. The `heading-rule` decoration on their `h2` is the rule.
- **Rhythm tokens.** `--atelier-flow` (`clamp(2.5rem, 1.4rem + 4.6vw, 5.5rem)`) is written into `--presentation-gap` on the root, and `--atelier-gap` into the report and workspace gap tokens, so the templates' own grids take the theme's spacing. A page that sets `presentation.density` gets the gaps, page padding and section padding of that density instead. They are the same values as on an unthemed page, so even `spacious` is tighter than atelier's default. Colour blocks and mastheads keep their own padding.

### Components

| Part | Atelier |
| --- | --- |
| Corners | 2px. `--ui-control-radius`, `--ui-panel-radius` and `--desk-radius` are set, and one zero-specificity rule (`main :where(*:not(radio, checkbox))`) squares everything else. In the default templates every circle is a pseudo-element (the timeline dots), so none is lost; the filter chips and tab indicator of the interactive presets are squared too, which suits the theme. |
| Cards | An ivory ruled panel: a 1px hairline frame and a short 3px terracotta tab at the start edge on a hairline top rule. The tab is a background gradient, mirrored for right-to-left with `:dir(rtl)`. |
| Buttons | Solid terracotta, 2px corners, small caps in the sans. Hover swaps to ink with paper text. There is no secondary button in the 201 templates; a secondary action is a link. |
| Links | Ink, with a hairline underline that thickens on hover. Colour is `inherit`, so a link inside a colour block stays readable. |
| Navigation | Small caps in the sans. The `grow-underline` decoration draws the underline. The current page is bold, not filled. |
| Tables | The `table-header-rule` decoration draws a 2px terracotta rule under the header and hairlines between rows. The theme clears the template zebra and header fill and sets tabular numerals. |
| Forms | 1px ink-tinted fields on ivory, 46px high, a 2px terracotta focus ring with a 2px offset on every control (`--color-ring`). On a solid colour block the ring of a link, button or field takes the block's text colour (`--ui-focus`). Checkboxes and radios take `accent-color`. |
| Stats | A strong hairline above, a large light figure, a small-caps caption. The template's grid-gap background trick is cleared. |
| Badges | Outlined small caps. No default template renders a badge, but the book status uses the same rule. |

### Colour blocks

Nineteen templates fill a block with one solid colour: sixteen with `--color-primary` and `--color-on-primary` text on it (a decision callout, an incident masthead, a workspace heading), one with `--color-accent`, and two with the ink colour, and the header of a site's index page (`.site-library > header`) is a primary block too. Atelier keeps them as colour blocks. They are the loud moments of a page.

The general rules open everything (heroes and sections lose their fill, cards get ivory), so a block needs its colour and its text back. Do it once, after the general rules, with one selector group per family (`%slabP%` primary, `%slabA%` accent, `%slabI%` ink):

- the block gets its background and text colour, 2px corners and padding, and `--deco-accent: currentColor`, so the `heading-rule` tick takes the text colour and does not vanish on terracotta;
- paragraphs and cards inside it take `color: inherit` and a transparent fill;
- a button inside it inverts (paper on terracotta). On hover a button on a primary block swaps to the block's own pair, `--color-on-primary` on `--color-primary` with an outline, because a brand primary is checked at 4.5:1 only against that text colour;
- in print a block becomes an outlined box.

The alternative, a `:not(slab)` on every general rule, repeated the long group about ten times and pushed `Theme.css` over its budget. The rule of thumb for any theme: never set `color` on a descendant in a general rule. Use `inherit`, `currentColor` or `color-mix()` from `currentColor`, and a block that changes the text colour will still work.

### Decorations

Seven, placed with restraint. The rest of the first 60 were tried or considered and left out; the delights, added later, would break atelier's calm.

| Decoration | Target | Why |
| --- | --- | --- |
| `paper-grain` | `page` | Tactile warmth on the whole canvas. The mottle layer is too strong at full opacity, so a `body::before` veil of the canvas colour at 55% sits under the content and softens it (see below). |
| `hairline-double-rule` | `hero` | A thick-thin rule under the masthead, like the rule under a newspaper title. |
| `heading-rule` | `main section > h2` | A terracotta tick, the title, and a hairline that runs to the edge. It is the section divider of the whole theme. |
| `table-header-rule` | `table` | The editorial table: a terracotta header rule and hairline rows. |
| `quote-mark` | `quote` | A large accent quote mark. Quotes are in 19 templates. |
| `grow-underline` | `nav a` | A literal selector, so the underline grows per link, not along the whole bar (which is what the `nav` slot does). |
| `passe-partout` | `main figure` | A matted print for the product and listing photographs. A literal selector, because the `figure` slot also matches `picture`, and a `picture` inside a `figure` would be matted twice. |

Notes for the next theme:

- **Channels.** The theme CSS sets `background-color` on the hero, not the `background` shorthand. The shorthand resets `background-image`, and `hairline-double-rule` is a background image: the first version silently erased the rule. A test fails if a rule written for exactly a decorated target sets a channel its decoration uses. It cannot see a broader selector that happens to match the same elements, so review those by eye.
- **The grain veil.** A decoration's strength is fixed. `body::before` is a 55% veil of the canvas colour at `z-index: -1`, which paints above the canvas (where the body background goes) and below every in-flow block. It is `position: absolute` on a `position: relative` body, not `fixed`: a fixed veil covers only the first viewport, and a full-page screenshot shows a seam where it ends. Print removes it.
- **Tokens.** `--deco-ink`, `--deco-accent`, `--deco-soft` and `--deco-paper` follow the palette. `--deco-paper` is the canvas colour; only `passe-partout` paints it, and it sits on the canvas.
- **`section-number`** was tried and rejected: its pill is an in-flow `::before`, so in a section that is a grid it becomes a grid cell, and the counter needs a `counter-reset` on `main` to run across wrappers. It added clutter and a layout risk for a small gain.
- **Collisions.** `body::before` is the one pseudo-element the theme CSS uses, and no decoration draws on it (`paper-grain` is a background). The two decorations that draw a pseudo-element are `heading-rule` on `main section > h2` (200 templates) and `quote-mark` on quotes (19). A probe of all 201 plain renders found no template that styles `::before` or `::after` on either, on figures, or on `body`.

### Tokens the templates define

A template family defines its own tints, lines and hues, usually on `main` and sometimes on an inner container. The theme layer beats the base layer on the same element, but not on a more inner one, so the theme sets them on `main` **and** on `.editorial-layout` (`--presentation-gap` stays on the root, so the density rule on `main` can replace it). The editorial lane gave each of its 13 characters a different hue (`--editorial-hue`); atelier points them all at `--color-primary`, so no editorial page leaves the palette. The overridden families: `--report-*`, `--workspace-*`, `--landing-*`, `--public-*`, `--desk-*`, `--editorial-*`, `--commerce-*`, `--fieldwork-reading-*`, `--edition-*`, `--dashboard-*`, `--presentation-gap`, and on the delivery book `--book-panel`, `--book-trim` and `--book-lime` (which was a lime highlight). Find a family's tokens by listing every custom property declared outside `:root` in a rendered page.

### Motion and print

- **Motion** is hover and focus only: the link underline and the button colours. `@media (prefers-reduced-motion: reduce)` repeats the same selector groups (`%link%`, `%cta%`, `nav a`) with `transition: none`; a test checks that every transitioning selector has a matching reset. There are no keyframes.
- **Print.** A `@media print` block sets `color-scheme: light` and points the canvas, card and text tokens at `Canvas` and `CanvasText`, so a dark page prints as ink on paper, also on a switchable site (with `color-scheme: dark` the system colours would be dark too) and on a page of it that has its own `palette_id`. It removes the top bar and the veil, outlines the colour blocks and the buttons, and relies on decorations being screen-only.

### What the review found

Reviewed on 14 hand-checked templates (landing, content, dashboard, the shop and account families, pricing, the delivery catalog, and one each from the reports, public, workspaces and editorial lanes), in light and dark, left-to-right and Persian, at 1440, 1280 and 390px, plus a scripted audit of all 201 templates in four modes (light and dark at 1440px, light and dark at 390px). The audit walks every text node, resolves the colour over the real stacked backgrounds, and checks contrast, horizontal overflow, headings that overlap their next sibling, and words broken mid-letter. Final result: no contrast failure, no horizontal scroll, no overlap, no console error and no network request in any of them. The only broken words left are hyphenated compounds that wrap at the hyphen.

What the review changed, in order of how much a future theme could repeat it:

1. **Invisible text on colour blocks** (an h1 on terracotta, an ink block with a transparent fill). Fixed by the colour-block group and by never setting `color` on descendants.
2. **Greyed headings** from a selector (`[class$="-intro"]`) that also matched a container. Match the element, not a class suffix: `p[class$="-intro"]`.
3. **Tints that stayed rainbow** because tokens were set on `main` but redefined on an inner container.
4. **The hero rule erased** by `background:` instead of `background-color:`.
5. **A grey band** where a hairline grid painted its container with a transparent line colour.
6. **A masthead grid inside a half-width column**, breaking words. Use the direct-child selector.
7. **A form page stretched to 1150px** because a blanket width replaced a template's deliberate 640px column.
8. **The current site link** rendered ink on terracotta (3.1:1) because the theme coloured every `nav a`. A current link keeps `inherit`, and the base fill is cleared.
9. **A site chrome** (header, navigation, footer bands filled with the card colour) that looked pasted on. They are transparent with a hairline.
10. **A site index heading that vanished** (white on paper): its header is a primary colour block that the template audit does not reach. Audit a site export as well as the templates. The index header joined the primary block list, and the site pages, in light and dark, now pass the same audit.
11. **A false positive in the theme check.** `css_problems` read `white-space` as the colour white. The literal-colour pattern now ignores a colour word inside a name (`white-space`, `--red`) and still rejects `white`, `red` and `navy` as values. A test pins both.

Known limits: the 404 and maintenance pages keep the default look (a system limit, see "What a themed site contains"); `section-number` and the decorations that need markup the templates do not have (`drop-cap` needs a leading paragraph, `corner-brackets` needs padding the cards do not have) were not used; the screenshots were reviewed on Windows with Office fonts, so macOS and Linux stacks are not screenshot-verified.

### What to copy

1. Write the palette first and run `palette_problems` while you tune it.
2. Render a broad sample before designing. Make a contact sheet of 30 templates per image; gross breakage shows at thumbnail size.
3. Neutralize the template tokens on `main` and on inner containers, then style the shared structure (`catalog-*`, `report-*`, `workspace-*`, `editorial-*`), not one template.
4. Treat colour blocks as a family and restore them once.
5. Keep text colours inherited, hairlines opaque and decorations on channels the theme CSS leaves alone.
6. Audit all 201 templates in four modes before calling the theme finished, and pin each fix with a test.

## Worked examples: the material themes

`intaglio` (on `engraved`), `clay` (on `soft-3d`) and `prism` (on `glass`) are the first themes
built on a material. The material reference is [materials.md](materials.md). Code:
`template_theme_<id>.py`. Tests: `tests/test_template_theme_<id>.py`. Each declares a default
decoration set and motion profile; a set places only where neither the material nor the theme CSS
already styles the same channel, so on these themes a set adds less than on a bare page.

### What a theme on a material still has to do

A material sets the surfaces. The theme still owns the palette, the type, the character of headings, links and controls, and
the spacing. The pattern, in the order each module is written:

1. **Palette** as two plain dicts. Run `palette_problems` while tuning. Then check the numbers the material needs: the
   control boundary (the foreground at 56% over the card, at least 3:1 on the card and the canvas), the primary on both surfaces
   (3:1 for a raised button's own edge), and for glass the muted text with a wide margin over AA.
2. **A few decorations of its own**, on channels the material leaves alone (see "How decorations follow" in materials.md).
3. **`Theme.css` through `template_materials.expand()`**: `ATL`, `ROOT` and `%slot%` write the long selectors, so the CSS stays
   3 KB. The theme CSS only sets what the material does not: heading style, links, button labels, field height, card padding,
   gaps between tiles.
4. `Theme(..., material="...", decoration_set="...", motion_profile="...")` and `register_theme(THEME)`.

Do not set `font-size` on `main h1`. The templates size their headings from the width of their own column, and a fixed display
size broke words mid-letter and overlapped the next column in `publish-case-study`, `shop-catalog` and
`media-podcast-episode`. Set weight, tracking, leading and case, and leave the size.

### intaglio: an engraved archive

The look: a bank note, a land registry, a certificate cut into a copper plate. Cool stone paper, prussian ink, a little brass,
small-caps headings, double rules, square corners. It differs from atelier (warm, editorial, asymmetric) by being formal and
symmetrical, and from the other two by having no depth at all: only lines.

| Dimension | `intaglio` |
| --- | --- |
| Colour | Stone paper `#ECEFE7`, blue-black ink `#131E29`, prussian `#1F3A5F` for actions, verdigris second voice, brass `#B08A2E` for rules |
| Dark | A night archive: blue-black plate `#0E1620`, bone ink `#E7EADF`, pale steel `#8FB4E3` |
| Type | `classic-book` (Palatino), headings and labels in small caps with tracking, lining figures in tables and tiles |
| Shape | 2px corners everywhere |
| Surfaces | `engraved`: a double inset border on cards, hairline-hatched card faces, a hairline above and below heroes, stats ruled with a double rule, letterpress highlight under headings, stamped buttons |
| Own decorations | `laurel-sprig` on section headings, `quote-mark` |
| Defaults | `editorial` set, `still` motion |

Notes:

- The double border is an inset `box-shadow` (4px). Cards get 1.1 to 1.6rem of padding so content never touches it.
- A table wrapper takes a single border, not the double one: the header row fills the top of the wrapper and would cover half of it.
- A hero is ruled, never filled. A first version put a hairline on all four sides of a transparent hero and drew a box around a
  heading. Now only the block axis has a rule.
- The `editorial` default set adds nothing to intaglio: the engraved material already frames figures and rules tables,
  and its own `laurel-sprig` and `quote-mark` cover headings and quotes. The set is still the right default, because it
  names the theme's character and a later change to the material or the set keeps them aligned.
- `section-sign` was tried as the heading ornament and rejected: its number comes from a CSS counter that restarts in every
  panel, so every section read "1". `laurel-sprig` has no counter.
- Size: material 12.2 KB, `Theme.css` 3.5 KB, whole layer 44.7 KB for one mode (palette 0.6 KB, typography 25.9 KB,
  its own decorations), 46.8 KB for a switchable site.

### clay: soft and pressable

The look: a toy-shop app made of moulded clay. A lilac-grey canvas, violet ink, a peach second voice, round type, pill buttons.
Surfaces are lit from the top start corner: cards and heroes rise, fields and stat tiles are pressed in, a button sinks.

| Dimension | `clay` |
| --- | --- |
| Colour | Lilac-grey `#E6E2F3`, violet `#5A3FD6`, teal `#127567`, peach `#FFA27E`. The canvas is a mid-tone so a white highlight and a dark shadow both show. |
| Dark | A plum night `#1B1829` with pale violet `#A99BFF` |
| Type | `rounded-friendly`, heading weight 800, no uppercase |
| Shape | 1.25rem panels, pill buttons and navigation links (the theme sets `border-radius: 999px`), 0.9rem fields |
| Surfaces | `soft-3d`: two opposed shadows (dark away from the light, a highlight toward it) at 3, 5 and 9px, pressed wells, a faint sheen |
| Own decoration | `wink-dot-nav` |
| Defaults | `joy` set, `still` motion (D18; `playful` fits it when motion is wanted) |

Notes:

- **Never shadow only.** A raised button's boundary is its fill (the primary clears 3:1 on both surfaces) or the template's
  border. A probe of every button and field in the 201 templates found 82 of 371 below 3:1 on first build (transparent
  buttons with a faint hairline). The fix is one rule: the border colour is the text colour at 70%. Fields use the strong edge.
- **The button sheen** has its own, fainter token. The card sheen (75% of the highlight) lightened the left of a violet
  button until white text read 1.9:1.
- **Room.** Soft shadows need space: `--mat-gap` is 1.1 to 1.95rem, and the landing page's feature cards (display block, no
  gap in the template) get a grid and a gap.
- **Boxed sections are outlined panels.** A callout, a list of facts or a form keeps the template's box, drawn with
  `--mat-line` and `--mat-panel`; open sections (tables, timelines, steps) stay open. Raised cards inside an outlined panel read
  fine. Blanking the box made the inset look like a misaligned heading.
- **A decoration on a list was removed** (`bounce-bullet`): it draws on the list's `::before` and replaced the timeline's
  own markers.
- Size: material 13.1 KB, `Theme.css` 3.0 KB, whole layer 61.8 KB (typography 26.7 KB; the joy set places `confetti-sprinkle`
  on the first hero, `star-doodles` on the first section title and `houseplant-corner` on the first card, each once per
  page), 64.0 KB for a switchable site. This is the
  tightest of the three.

### prism: frosted glass over coloured light

The look: a modern operations console behind a frosted window. An icy canvas (a blue night in dark mode) with faint orbs of
teal, violet and rose, translucent panels with a lit rim, a clean geometric sans.

| Dimension | `prism` |
| --- | --- |
| Colour | Icy `#E7F1F5`, deep teal `#0A6A83`, violet `#6039B0`, rose `#D6336C` |
| Dark | Blue night `#0A1420`, aqua `#5CCBE8`, lilac `#B79BFF`, rose `#FF8AB0` |
| Type | `geometric-sans`, heading weight 600, tight tracking |
| Surfaces | `glass`: the card at 80% over a blur of 16px with saturation, a lit top rim, a soft shadow that grows with height, a fine grain; three radial orbs on the root |
| Own decorations | `gradient-hairline` on cards, `edge-light` on heroes |
| Defaults | `quiet` set, `still` motion (D18; `calm` fits it when motion is wanted) |

Notes:

- **The backdrop is the root, not the body.** The orbs are radial gradients on the root element, with `no-repeat` and no fixed
  attachment, so a full-page capture and a long page both show them; `body` and the few containers that paint the canvas colour
  (`main`, `main > section`, `.content-group`, `.content-index`) are transparent, or each would cut a hard-edged patch out of an orb.
- **Contrast has three guards.** The panel is at least 78% opaque (80% shipped), the orbs are 22%, 20% and 16% of a palette role,
  and the muted text is 8.5:1 on the card and 7.4:1 on the canvas. The first build had orbs at 30% and a muted text at 7.5:1 on the
  card, and muted text on an orb peak measured 4.3:1. Text hidden under the pixel measurement (see materials.md) is the proof.
- **No panel per section.** Panelling every section made the editorial and quiet sets' `fade-rule` look like a stray dash under
  each box, and doubled the glass behind every card. Since sets also avoid the channels the material styles, the `quiet`
  default adds only `quote-mark` to prism: the glass backdrop, panels and table frames are the material's own. Glass is on heroes, cards, stat tiles, tables, figures and the site header.
  Boxed sections are frosted by token only (`--mat-panel` is the wash, and the line is a faint foreground hairline); no
  `backdrop-filter` is put on a section, so an open section never shows a blurred patch.
- **Opaque way out.** `@supports not (backdrop-filter: blur(1px))` and `prefers-reduced-transparency: reduce` make every
  surface the card colour.
- Size: material 13.3 KB, `Theme.css` 3.2 KB, whole layer 44.3 KB (typography 24.1 KB, its own decorations and the quiet
  set's `quote-mark`), 46.5 KB for a switchable site.

### What the review found (all three)

Reviewed on `landing`, `dev-dashboard-sprint-health` and `product-pricing` in light, dark and right-to-left at 1440 and 390px,
on 20 contact-sheet templates, in print emulation with the OS in dark mode, with reduced motion, with forced colours, with the
keyboard (every tab stop on 20 pages), and by a scripted audit of all 201 templates in six modes (light and dark at 1440 and at
390px, light and dark right-to-left at 1440px) plus a 41-page themed site in light and dark. The audit hides all text,
screenshots the page, samples the pixels under every line of text, and takes the 15th-percentile worst contrast, so a
hairline under a link does not decide it and text scrolled out of a table is not counted.

What the review changed, in the order a future material could repeat it:

1. **Invisible text on solid blocks.** Heroes the templates fill with one colour (an incident masthead, a workspace heading, a
   marquee header, a site index header) must not get a panel fill. The one rule that fills a hero excludes them by name, and a
   test checks that the markup the lists name still exists. The site index header was found only by auditing a site export.
2. **A table header painted in two places.** Two templates paint `thead` with the primary colour and `th` with the muted
   one. Making `th` transparent exposed the primary fill under muted text (1.4:1). Set fill and colour on `thead`, and
   `color: inherit` on `th`.
3. **Decorations that assume a paper surface.** The quiet set's dot grid fades into `--deco-paper`; on a primary hero it
   painted a pale haze over white text (1.1:1). The material points `--deco-paper` at the block's fill, `--deco-accent` at
   `currentColor` and `--ui-focus` at the block's text colour, so ornaments and the keyboard ring survive on a solid block.
4. **A grey band** where a hairline grid painted its container with the line colour. Stat containers are transparent and the
   gap is a token.
5. **Offsets that drew nothing.** `0 1px 0 colour` written through a shorthand that already held the zero offset became an
   invalid shadow and was dropped silently. The helper tokens now stand for a whole offset pair, and a test pins every
   elevation to the light vector.
6. **A current page link** that took the wash as its fill but kept the template's on-primary text. Leave the fill; add the shadow.
7. **Fixed heading sizes** (see above).
8. **Text-on-orb contrast** (see prism).
9. **Button and field boundaries** (see clay).
10. **A false alarm to know about:** a decoration that draws a line inside the text box (an underline as a background image)
    looks like a contrast failure to a pixel audit. The percentile rule absorbs it.
11. **A heading that sits off its column.** A boxed section (a callout, a list of facts, a form) has an inset of 25 to 40px.
    The first build blanked the box through the template family tokens (fills set to `transparent`, tints at 1.03:1, clay's
    section borders transparent), so only the inset remained and the heading looked misaligned: in `dev-dashboard-sprint-health`
    "Decision for the product owner" sat 29px further in than "Sprint totals". Do not blank a fill or a line the template reads
    from a token; point it at a visible token (`--mat-line`, `--mat-panel`). An Edge check over all 201 templates flags a heading
    further in than its column-mates when nothing around it shows a box (a fill from 1.06:1, a border from 1.25:1): before the
    fix clay 89 headings on 60 pages, intaglio 28 on 27, prism 14 on 14; after it 0 on each. The unthemed page has 0.

Known limits: the 404 and maintenance pages keep the default look; `book-command` in the delivery catalog keeps its own white
focus ring, which is faint on a light surface (the unthemed page does the same); the screenshots were reviewed on Windows
with Office fonts; a call to action that is only an underlined link has no box, so it has no boundary to measure.

### What to copy

1. Set the palette first and run the numbers the material depends on, not only `palette_problems`.
2. Keep component values in tokens and let a theme set tokens; print then resets by dropping the whole material.
3. Never repaint a block the template fills with one colour. Set the text colour together with any fill you do set.
4. Audit the pixels, in all six modes, on the 201 templates and on a site export, and pin each fix with a test.
