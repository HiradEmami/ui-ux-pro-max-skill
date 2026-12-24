# Surface materials

A material says what the surfaces of a themed page are made of. A theme chooses one with its `material` field.
The material sets shared tokens (light direction, depth, texture, surface, edge, highlight, shade) and the rules
that cards, buttons, fields, navigation, heroes, tables, stats and figures read from them. Existing decorations
follow, because the material also sets the `--deco-*` tokens.

The code is `src/ui-ux-pro-max/scripts/template_materials.py`. Tests are in `tests/test_template_materials.py`.
Themes are described in [themes.md](themes.md), decorations in [decorations.md](decorations.md).

## The four materials

| Id | What the surfaces are | Shipped by |
| --- | --- | --- |
| `paper` | Flat printed surfaces. The default. It adds no CSS, so a theme on paper renders exactly as before materials existed. | `atelier`, `boring-default` |
| `engraved` | Cut and inked. Cards get a double inset border, headings get a letterpress highlight, stats are ruled with a double rule, controls are stamped plates, tables get a double rule under the header. A fine hatching sits on the cards. | `intaglio` |
| `soft-3d` | Soft clay lit from one side. Cards and heroes rise, fields and stat tiles are pressed in, buttons sink when you press them. | `clay` |
| `glass` | Translucent, blurred panels with a lit rim, over soft coloured orbs that the page paints behind them. | `prism` |

```python
Theme(id="prism", ..., material="glass")
```

`material_css(material_id, theme_id)` returns the CSS, scoped under the theme attribute. `theme_css` puts it between
typography and decorations:

```text
palette, typography, material, decorations, the theme's own CSS
```

The theme CSS comes last, so a theme tunes a material by setting a token again in its own root rule, for example
`--mat-radius` or `--mat-gap`.

## Tokens

Every material sets every token below, on `:root[data-design-theme="<id>"]`. The names are shared; only the values differ.

| Token | Meaning |
| --- | --- |
| `--mat-light-x`, `--mat-light-y` | Where the light sits. `-1` is the start side and the top. Every shadow offset and gradient angle is built from them. `--mat-light-x` flips to `1` for right-to-left, so a mirrored page is lit from the mirrored corner. |
| `--mat-angle` | The gradient angle that runs away from the light: `atan2(...)` of the two numbers. |
| `--mat-black`, `--mat-white` | Both poles of the lightness scale, from a palette role with relative colour syntax (`color(from var(--color-foreground) srgb 0 0 0)`). They keep shadows and highlights free of literal colours. |
| `--mat-shade`, `--mat-highlight` | The shadow and the lit edge. Both use `light-dark()`, so each mode gets its own strength (the palette sets `color-scheme`). |
| `--mat-surface` | The face of a card, a figure, a hero panel and the site header. Opaque, except on glass. |
| `--mat-paper` | An opaque stand-in for the surface. Decorations fade into it. |
| `--mat-field` | The inside of a text field. |
| `--mat-wash` | A band that must read against the canvas (1.06:1 or more in the shipped palettes): stat tiles, table headers, the template tints. The muted colour on engraved and soft 3d, the card at 58% on glass. |
| `--mat-edge` | The hairline of a card or a figure. |
| `--mat-line` | The hairline of a boxed section. At least 1.3:1 against the canvas and the card in the shipped palettes. |
| `--mat-panel` | The fill of a boxed section: the surface on engraved and soft 3d, the wash on glass. |
| `--mat-edge-strong` | The boundary of a control: the foreground at 56% over the card. At least 3:1 on the card and the canvas in every shipped palette. |
| `--mat-radius`, `--mat-radius-control` | Panel and control corners. They also set `--ui-panel-radius`, `--ui-control-radius` and `--desk-radius`, which the templates read. |
| `--mat-gap` | The gap between tiles in a grid. Soft shadows and rim lights need room. |
| `--mat-texture` | A quoted `data:image/svg+xml` image, or `none`. Engraved: diagonal hatching. Glass: a fine grain. |
| `--mat-sheen`, `--mat-sheen-control` | A lit gradient over a surface, and a much fainter one over a button, so the label keeps its contrast. |
| `--mat-blur` | The `backdrop-filter` value. `none` except on glass. Components never write a blur directly, so print and the fallbacks reach it. |
| `--mat-elevation-0` to `--mat-elevation-3` | Shadow stacks from flat to high. |
| `--mat-pressed`, `--mat-well` | A part pressed in, and a field recessed into the page. |
| `--mat-control`, `--mat-control-hover` | A button at rest and under the pointer. A press uses `--mat-pressed`. |
| `--deco-ink`, `--deco-accent`, `--deco-soft`, `--deco-paper` | The decoration tokens, set from the material (see below). |

### How each material fills them

| | `engraved` | `soft-3d` | `glass` |
| --- | --- | --- | --- |
| Corners | 2px | 1.25rem, controls 0.9rem | 1.1rem, controls 0.8rem |
| Surface | the card colour | the card colour | the card at 80% over whatever is behind |
| Elevation 1 to 3 | a double inset border, then a stronger one, then a triple | two opposed shadows (dark away from the light, a highlight toward it) at 3, 5 and 9px | a lit top rim and a soft shadow that grows with height |
| Pressed, well | an inset shade | the two shadows inset | an inset shade |
| Blur | none | none | `blur(16px) saturate(1.5)` |

## What reads the tokens

The rules use the slot names in `THEME_SLOTS` (see [themes.md](themes.md)). Two slots are refined: `stat` is the tile, not
the `dl` around it, and `figure` skips a `picture` inside a `figure`. `expand(source, theme_id, extra=None)` writes the full
selectors for a theme module: `ATL` is the theme attribute, `ROOT` the root rule, `%card%` any slot name, `%cta%` the button
slot, `%slabs%` the solid-colour heroes.

| Part | Reads | Properties it sets |
| --- | --- | --- |
| Card | surface, texture, sheen, edge, radius, elevation 1, blur | `background`, `border`, `box-shadow`, `backdrop-filter`, colour |
| Button and call to action | control, control hover, pressed, sheen for controls, radius | `box-shadow`, `background-image`, `border-color` (the text colour at 70%), `border-radius`, `transition` of the shadow |
| Field | field, edge strong, well, radius | `background-color`, `border`, `box-shadow`, colour |
| Navigation link | control hover, pressed, radius | `box-shadow`, `border-radius`, `transition` of the shadow. The current page keeps the template's own fill and gets the pressed shadow. |
| Site header and footer | surface, edge, elevation 1, blur | `background-color`, `border-color`, `box-shadow`, `backdrop-filter` |
| Hero | soft 3d and glass: surface, texture, sheen, edge, elevation 2, blur. Engraved: the strong edge | soft 3d and glass: `background`, `border`, `box-shadow`, `padding`, `backdrop-filter`. Engraved: `border` (a hairline above and below) |
| Table wrapper and table | surface, edge, wash | wrapper: `background`, `border`, `box-shadow`, `backdrop-filter`; header `thead`: `background-color`, colour; cells: `background-color`, `border-color` |
| Stat tile | wash, edge, pressed | `background-color`, `border`, `box-shadow`. Engraved: a double rule above and below instead |
| Figure | surface, edge, elevation 1 | `background-color`, `border`, `box-shadow`, `padding` |
| Boxed sections | line, panel, wash | The template family tokens, on `main` and `.editorial-layout`: hairlines (`--workspace-line`, `--desk-line`, `--report-rule` and seven more) take `--mat-line`; panel fills (`--desk-section-surface`, `--public-paper`, `--commerce-wash`, `--editorial-soft`, `--edition-wash`) take `--mat-panel`; tints (`--report-wash`, `--workspace-tinted`, `--editorial-tint`, `--fieldwork-reading-accent` and more) take `--mat-wash`; `--landing-surface` takes the surface |

A hero keeps the fill the template gives it when that fill is one solid colour (an incident masthead, a workspace heading, a
marquee header). The one rule that fills a hero leaves those blocks out through `:not(%slabs%)`. `SLABS_PRIMARY`, `SLABS_INK`
and `SECTION_SLABS` list them, and a test checks that the markup they name still exists in the templates.

Boxed sections need care too. Some templates draw a section as a box (a callout, a list of facts, a form) and give it an inset
of 1.5 to 2.4rem; other sections in the same column are open, with no inset. The inset reads as intended only while the box is
visible. If a material blanks the box (a transparent fill, a transparent border) the heading of the boxed section sits 25 to 40px
further in than its neighbours, with nothing around it. The material therefore never blanks the fill or the line that the
template reads from a token: it points them at `--mat-panel` and `--mat-line`, which stay visible. The rule is tested: no
section rule sets a transparent or zero border, and the hairline and the fill clear their contrast floors in every shipped palette.

Table headers need care: some templates paint `thead` with the primary colour. The material sets the header fill and its text
colour together, so a header never has a fill from one rule and text from another.

## How decorations follow

A decoration reads `--deco-ink`, `--deco-accent`, `--deco-soft` and `--deco-paper`. The material sets all four:

- `--deco-ink` is the material's line colour (the edge on engraved and glass, the shade on soft 3d).
- `--deco-accent` is the primary colour, `--deco-soft` the primary at 9%.
- `--deco-paper` is the canvas. Cards and figures set it to `--mat-paper`, the surface they sit on.
- On a block the template fills with one solid colour, `--deco-paper` becomes that fill, `--deco-accent` becomes
  `currentColor`, and `--ui-focus` becomes the block's text colour. A decoration then fades into the block instead of
  painting a paper-coloured haze over white text, an ornament takes the text colour instead of vanishing, and the keyboard ring
  stays visible on the block. A card, figure or table in the block is light again, so it sets `--ui-focus` back to `--color-ring`.

Decorations and the material share channels. A decoration that draws `box-shadow` on a card replaces the card's raised look;
one that draws `background` on a hero replaces the panel fill. Compare the table above with the **Channels** column in
[decorations.md](decorations.md), and prefer decorations on `::before` and `::after` of the slots a material does not decorate.
The channels each material claims:

| Slot | `engraved` | `soft-3d` | `glass` |
| --- | --- | --- | --- |
| card | background, border, box-shadow | same | same, plus `backdrop-filter` |
| hero | border | background, border, box-shadow | background, border, box-shadow, `backdrop-filter` |
| button | box-shadow, background-image | same | same |
| field | background, border, box-shadow | same | same |
| nav link | box-shadow | box-shadow | box-shadow |
| figure | border, box-shadow, background | same | same |
| table | the wrapper's border, box-shadow, background | same | same, plus `backdrop-filter` |
| page | none | none | the root background (the orbs) and a transparent `body` colour |

No material draws on `::before`, `::after`, `::marker` or `::first-letter`.

## Rules

- **Print.** Every rule sits in `@media not print`, so print gets the template look. A short `@media print` block sets
  `color-scheme: light`, points the canvas, card and text tokens at `Canvas` and `CanvasText`, and strips the fill from heroes,
  sections, buttons and links, so a dark page prints as ink on paper, also on a site with a light and dark switcher
  and on a page with its own palette.
  No shadow, blur, texture or translucency reaches paper.
- **Reduced motion.** The only motion is a `box-shadow` transition on buttons and navigation links, and the `@media
  (prefers-reduced-motion: reduce)` block sets it to `none`. A material never animates and never moves a part (no `transform`):
  a press is a shadow swap. Measured in Edge, a page has no running animation with the setting on.
- **Light and direction.** Offsets come from `--mat-light-x` and `--mat-light-y`; `:root:dir(rtl)` flips x. Only logical
  properties are used.
- **Forced colours.** Shadows disappear in forced-colours mode, so cards, fields, stats, figures, table wrappers and heroes
  keep a real `border`. A test fails if one of them sets `border: 0` or `none`.
- **Control boundaries.** A field's border is `--mat-edge-strong`. A button keeps the template's fill or border, and its border
  colour is the text colour at 70%, so a button is never marked by its shadow alone. Both clear 3:1 in the shipped palettes.
  A call to action that is a plain underlined link has no box, as before.
- **Glass contrast.** Text on glass keeps AA on its real composited background, in both modes. Rules that make it hold:
  - the panel is the card at 80% or more (a test sets the floor at 78%), so even a card over a block of the primary colour
    keeps the text at AA;
  - the palette keeps wide margins, because a panel or a paragraph can sit on the peak of an orb. The `prism` muted text is 8.5:1
    on the card and 7.4:1 on the canvas;
  - the orbs are faint (22%, 20% and 16% of a palette role);
  - `@supports not (backdrop-filter: blur(1px))` and `@media (prefers-reduced-transparency: reduce)` turn the surfaces opaque.
  The measurement reads the page in Edge with all text hidden, samples the pixels under every line of text, and takes the
  15th-percentile worst ratio, so an underline under a link does not decide it.
- **CSS 3D only.** Shadows, gradients, `backdrop-filter` and a data-URI SVG. No WebGL, no canvas, no script, no `transform`.
- **Browser features.** `light-dark()`, relative colour (`color(from ...)`), `atan2()` and `backdrop-filter` are in every current
  browser. Without them a shadow or a gradient is dropped and the surface, the border and the text stay.
- **Size.** One material is about 12 to 13 KB, most of it selector text (the slot selectors are long). The whole theme layer for
  one mode must stay at most 64,000 bytes.

## What the review measured

The three themes on these materials were audited in Edge. Each audit renders all 201 templates and reads the pixels under every
line of text (about 7,200 text nodes per run).

| Run | Result |
| --- | --- |
| Light and dark at 1440px, light and dark at 390px, light and dark right-to-left at 1440px, for `intaglio`, `clay` and `prism` (18 runs) | No contrast failure, no horizontal scroll, no console error, no network request |
| A 41-page themed site export (layout, header, navigation, footer, index page) in light and dark, for each theme (6 runs) | The same |
| Lowest measured ratio per run | 5.1:1 (glass, dark, 390px) to 6.8:1; the need is 4.5:1 |
| Every tab stop on 20 templates, light and dark, for each theme | A ring of at least 2px at every stop (a probe of the pixels around the ring flags only a decoration that sits next to it, and the delivery book's own white ring, which the unthemed page shares) |
| Every button, link call to action and field in the 201 `clay` pages, light and dark | 368 of 371 have a fill or border of at least 3:1; the other three are a plain underlined link and the show-password toggle inside the password field |
| Section headings in one column, all 201 templates, light, 1440px: a heading that sits further in than its column-mates while its section shows no box (fill 1.06:1, border 1.25:1) | 0 of 898 sections for each theme. Before the fix: `clay` 89 headings on 60 pages, `intaglio` 28 on 27, `prism` 14 on 14. The unthemed page: 0 |
| Reduced motion on | No running animation on any page (with it off, `clay` runs 13 to 28 for its playful profile) |

The audit script, its raw results and the screenshots are local review evidence (`.temp/template-hardening/review/materials/`, ignored by Git).

## Add a material

1. Add a `Material(id, name, summary)` to `MATERIALS` in `template_materials.py`.
2. Add a token block (`_<ID>_TOKENS`) that sets every token in the table. Reuse the offset shorthands (`D3` is three pixels away
   from the light, `L3` toward it, `DY2` is a vertical offset away from it); `_offsets()` expands them.
3. Add a block of rules that belong only to the new material (`_<ID>_EXTRA`) and register both in `_TOKENS` and `_EXTRAS`.
   Shared rules in `_COMMON` read the tokens already.
4. Keep every rule in `@media not print` (the `_COMMON` wrapper does it for you), write colours only as palette tokens,
   `color-mix()`, `light-dark()` and the two poles, and give every `transition` a reduced-motion reset.
5. Add the material to `SHIPPED` in `tests/test_template_materials.py`. The generic tests then check the checks, the scope, the
   shared tokens, print, motion, borders and size.
6. Build a theme on it, review it the way [themes.md](themes.md) describes, and measure contrast the way "Glass contrast" above describes, on all 201 templates in light and
   dark at 1440 and 390 pixels and in right-to-left, and on a themed site export (its header and navigation sit outside `main`).
