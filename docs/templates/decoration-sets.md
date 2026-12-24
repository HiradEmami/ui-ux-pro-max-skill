# Decoration sets

A decoration set is a small, curated group of decorations that places itself on any theme.
A theme's own `decorations` field names fixed targets. A set names wishes by slot, and the
code finds the places that are free on the theme you combine it with. A set never makes a
theme fail its own checks, and it skips a wish when nothing fits.

The code is `src/ui-ux-pro-max/scripts/template_decoration_sets.py`. The decorations are
listed in [decorations.md](decorations.md). The theme standard is [themes.md](themes.md).

## Use a set

```bash
python src/ui-ux-pro-max/scripts/render_page.py "B2B analytics SaaS" --layout landing --decoration-set editorial --output landing.html
python src/ui-ux-pro-max/scripts/render_page.py "B2B analytics SaaS" --layout landing --design-theme atelier --decoration-set none --output landing.html
python src/ui-ux-pro-max/scripts/render_site.py "Field operations" --design-theme atelier --decoration-set joy --layout landing --output-dir site
```

- `--decoration-set ID` picks a set. `ID` is `quiet`, `editorial` or `joy`. `--decoration-set none` turns a set off.
- In a page or site `config.json`, and in a site plan (`--pages`), the key is `decoration_set`. It takes the same values. The CLI flag wins over the plan.
- From Python: `render_page(brief, layout, decoration_set="quiet")` and `export_site(brief, output_dir, decoration_set="quiet")`.
- Leave the flag out and the theme's default applies. `atelier` defaults to `editorial`. `boring-default` has no default set.
- A set with no theme renders on `boring-default`: the layers and the set's decorations, nothing else. A set on `--design-theme boring-default` does the same.
- An unknown id fails before anything is written. The message lists the known ids.

The default set and the default motion profile of a theme are two fields of `Theme`
(`decoration_set` and `motion_profile`). An explicit flag always wins over them, and `none` turns the part off.
Every theme's default motion profile is `still` (decision D18): motion is opt-in.
See "The Theme fields" in [themes.md](themes.md).

## The three sets

A set is an ordered list of wishes. A wish names a slot (and sometimes a narrowing selector) and lists
candidate decorations in order of preference. Placement takes the first candidate of each wish that fits.

`TITLES` below is the selector `main section > h2`: the section titles, without the page title (`h1`) and
without the small headings inside cards. It sits inside the `heading` slot.

### `quiet`

Barely there: a faint texture, hairline rules and soft link underlines. Nothing moves except one link underline.

| Slot | Candidates, in order | Why |
| --- | --- | --- |
| `page` | `dot-grid-fade`, `paper-grain` | A faint texture on the page background. It sits behind everything and never touches text. |
| `section` | `fade-rule`, `hairline-double-rule` | A hairline at the end of each section, with a short accent dash. |
| `table` | `table-header-rule` | One accent rule under the header and hairlines between rows. |
| `quote` | `quote-mark` | A single quotation mark, nothing more. |
| `link` | `grow-underline`, `squiggle-link` | A soft underline that grows on hover and focus. |
| `footer` | `fade-rule`, `hairline-double-rule` | The same hairline at the end of a site footer. |

### `editorial`

A printed-page finish: ruled headings, framed figures, quote marks and table rules.

| Slot | Candidates, in order | Why |
| --- | --- | --- |
| `heading` on `TITLES` | `heading-rule` | An accent tick and a hairline on each section title, like a running head. It stays off the page title, where it would shift the title and could vanish on a colour block, and off card titles. |
| `figure` | `passe-partout`, `double-frame` | A matted print or a keyline frame. |
| `quote` | `quote-mark`, `quote-rail` | An opening mark, or a rail down the side if the mark is taken. |
| `table` | `table-header-rule` | The editorial table rule. |
| `footer` | `footer-ticks` | A fine ruler along the top of a site footer. |

There is no hero wish. A hero often has no bottom padding, and a rule drawn on its end edge then touches the
button above it.

### `joy`

Small delights: doodles, a celebration on the hero and playful hover moments. Every candidate is a delight, and
every delight is a single moment: it goes on the first match of its slot, never on all of them (see "Single moments").

| Slot | Candidates, in order | Why |
| --- | --- | --- |
| `hero` | `confetti-sprinkle`, `bunting-flags`, `streamer-curls` | A celebration in the strip above the hero. None of them draws over the hero text. |
| `heading` on `TITLES` | `star-doodles`, `scribble-flourish` | A small doodle after the first section title. |
| `button` | `hop-arrow`, `swirl-arrow` | An arrow that hops on hover and focus, on the first button. |
| `card` | `houseplant-corner`, `hedgehog-corner` | A small character in a corner of the first card. |
| `nav` | `wink-dot-nav` | A dot that winks under each link of the first navigation. |

`joy` has no list wish on purpose. Its list decorations replace the markers, so a numbered list would lose
its numbers, and the templates style their own timelines and step lists. It has no footer wish either: every
footer delight is a character, and a set adds only one character (see "Single moments").

## How placement works

`place_set(set_id, theme)` returns the `(decoration_id, target)` pairs a set adds to a theme, in wish
order. The target is the wish's slot, or its narrowing selector when it has one. The result depends only
on the set and the theme.

For each wish, the first candidate that passes every test below is picked, and the wish is done. If no
candidate passes, the wish is skipped.

1. **New.** The theme does not already use the decoration. A set adds; it does not repeat.
2. **Channels on the theme's decorations and on earlier picks.** A decoration uses channels: `background`,
   `::before`, `::after`, `::first-letter`, `::marker`, `border`, `outline`, `box-shadow`, `text-decoration` and
   `mask`. Two decorations may not share a channel on one element. The code asks whether the two can
   paint the same element (next section).
3. **Channels in the theme's own CSS and its material.** The theme's CSS, or the CSS of its material
   ([materials.md](materials.md)), may already style the same property on the same element, and that rule
   would win or erase the decoration (a set must not replace the shadow a `soft-3d` card is raised with).
   `template_themes.theme_claims(theme)` reads both. See "The theme's CSS" below.
4. **Headroom.** See below.
5. **Budget.** The whole theme layer stays within `LAYER_BUDGET`, 64,000 bytes, in its widest form.

`resolve_look` calls `place_set` and puts the pairs after the theme's own decorations. Every registered
theme with every set passes `check_theme`, stays within the budget in light, dark and on a switchable
site, and (checked on all 201 templates and a 201-page site) never puts two decorations on one channel of
one real element. `tests/test_template_decoration_sets.py` runs all of it.

### Single moments

A delight that sat on every match was noise: six doodles on six headings, a plant in every card. So a set places
each delight on the first element that matches its slot, in document order, and nowhere else. The target is
`first_of(S)` (in `template_themes.py`), where `S` is the slot's selector or the wish's narrowing selector:

```css
:is(S):not(:is(S) *, :is(S, :has(:is(S))) ~ *, :is(S, :has(:is(S))) ~ * *)
```

It is CSS only and adds no markup. An element that matches `S` stays unless it is inside another `S`, or it
comes after (as a following sibling, or inside one) an element that is, or holds, an `S`. What is left is the
first `S` of the page. `S` sits inside `:is()` within `:has()` on purpose: a bare `main section` there would look
for a `main` below the element instead of above it.

- Checked in Edge on all 403 pages (the 201 templates and the 201-page site plus its index): for the 16 slots,
  `main section > h2` and `nav a`, the selector returns exactly the first match, never more, and
  `template_selectors` returns the same element in every case.
- Tested on every theme and every set: a delight that a set places matches at most one element on each of
  the 403 pages.
- Only delights are narrowed. A hairline under every section, or a rule on every table, is a finish, not a moment.
- A set also adds at most one character-kind delight (a cat, a plant, a hedgehog), counting the theme's own.
  If the theme already has one, the set adds none. Celebrations, doodles and interactions are not limited.
- The price is size. The selector repeats `S` six times, so a delight costs more bytes than it would on the slot:
  `confetti-sprinkle` on the hero is 7.2 KB on the slot and 11.9 KB on the first hero. The budget check counts
  the real size and skips what does not fit.
- A browser without `:has()` drops the whole rule, so the delight does not show. Nothing breaks.

### Which targets can share an element

Two decorations conflict only if both paint some element through one channel. The check is per element, not per
selector string. Two different selectors can reach the same `<h2>`. The painted element is mostly the target, but
`wink-dot-nav` on `nav` paints the links in the nav, so `joy` leaves it out on a theme that has `link-arrow` on `link`.

- Two slots use a measured model in `template_themes.py`: `SLOT_OVERLAPS` lists the pairs of slots that
  select a common element (only `hero` and `section`, because a few sections are heroes), and `SLOT_NESTS`
  lists the pairs where one stands inside the other. `SLOT_TAGS` lists the tags a slot's elements have.
  `tests/test_template_themes.py` measures all 201 templates and a 201-page layout site again, and fails if
  a literal drifts.
- A selector written out (`main section > h2`, `nav a`, `.site-layout-header`) is judged from the selector:
  the tags of its subject must intersect, and no pair of subjects may contradict (`[x="a"]` against
  `[x="b"]`, or `a.btn` against `a:not(.btn)`).
- When in doubt, the answer is yes. A selector with no tag, such as `.card`, may reach any element.
  A selector the parser cannot read overlaps everything.
- A theme's own CSS often writes a slot out in full, with the theme scope and an outer `:is(...)`. The code
  recognises that as the slot, so `%card%` in a theme's CSS means the card slot and nothing wider.

A set uses the cautious answer: any pair of targets that may overlap, even unproven, counts as a conflict. A
theme is held to a weaker rule (see "Conflicts are checked per element" in [themes.md](themes.md)): registration
rejects only overlaps it can prove, and the rendered page settles the rest. Because sets stay cautious, a set can
never leave a pair for the page to find: placing a set never makes a render fail, and a look with only a theme's
own provable targets and a set parses no page at all. `tests/test_template_decoration_sets.py` checks that
for every theme and set, and renders a sample of templates with each.

`template_selectors.py` is the small selector engine behind this. It was checked against Edge on all 403
pages for the 16 slots and 65 targets: the same elements, apart from the state and pseudo-element selectors
that a browser never matches in a query and that it treats as matching.

### The theme's CSS

The code reads the theme's CSS, with its material's CSS in front of it, and records, for each selector,
the channels its declarations touch. On a material theme a set therefore adds less: `editorial` adds
nothing to `intaglio`, and `quiet` adds only `quote-mark` to `prism`.

| Declaration | Channel |
| --- | --- |
| `background`, `background-image`, `-size`, `-position`, `-repeat`, `-origin`, `-clip`, `-attachment` | `background` (`background-color` is not: no decoration paints it) |
| `border` and every `border-*` except the radii | `border` |
| `box-shadow` | `box-shadow` |
| `outline`, `outline-*` | `outline` |
| `text-decoration`, `text-decoration-*` | `text-decoration` |
| `mask`, `mask-*` | `mask` |
| a selector that ends in `::before`, `::after`, `::marker` or `::first-letter` | that pseudo-element, and nothing else |
| `margin`, `margin-block` and the top or bottom parts | `margin-start`, `margin-end` (for headroom) |
| `overflow` other than `visible`, and `clip-path`, `mask`, `mask-image` or `mask-border` other than `none` | `clip` (for headroom) |

A candidate is skipped when one of its channels is claimed by a selector that may reach the same elements.
Print-only rules and keyframes claim nothing, because decorations are screen only.

This is deliberately cautious. A reset such as `border: 0` counts, and so does a class-only selector like
`.dashboard-nav`, which could in principle sit on any element.

### Headroom

Some delights stand above their target: a character peeking over a card, a strip of confetti above a hero.
Their CSS reserves the room with `margin-block-start: var(--deco-headroom, X)` (or `margin-block-end`).
Placement protects that room:

- The target's margin on that side must be free. If the theme's CSS sets `margin`, `margin-block` or the
  start margin on an overlapping selector, the decoration is skipped.
- The target must not hide what stands outside it: no `overflow`, `clip-path` or mask in the theme's CSS, and no
  decoration that masks the same target, such as `torn-edge` or `wave-edge`.
- Two headroom decorations never go on targets that may overlap or nest: hero and heading, card and heading,
  hero and page. A literal selector is assumed to nest with anything.

Set `--deco-headroom` in the theme's CSS to change the room, for example
`[data-design-theme="x"] { --deco-headroom: 3rem; }`.

### Budget

`LAYER_BUDGET` is 64,000 bytes for one colour mode, and `layer_bytes(theme, decorations)` measures the widest
case, a switchable site with both palettes. Placement adds the real size of each candidate's CSS and skips a
candidate that would not fit. The budget is not raised. A theme whose typography follows the design keeps
3,000 bytes in reserve, because pairings differ in size.

## The sets on the shipped themes

Layer size is the widest case (a switchable site). The budget is 64,000 bytes.

| Theme | Without a set | `quiet` | `editorial` | `joy` |
| --- | --- | --- | --- | --- |
| none (`boring-default`) | 35 B | 6 decorations, 4.4 KB | 5 decorations, 3.7 KB | 5 delights, 24.3 KB |
| `atelier` | 56.9 KB | nothing | nothing | `streamer-curls` on the first hero, 64.0 KB |
| `clay` | 46.9 KB | `quote-mark` | `heading-rule`, `quote-mark` | `confetti-sprinkle`, `star-doodles`, `houseplant-corner`, 64.0 KB |
| `intaglio` | 46.6 KB | nothing | nothing | `confetti-sprinkle`, `hop-arrow`, 63.5 KB |
| `prism` | 45.8 KB | `quote-mark` | `heading-rule`, `quote-mark` | `star-doodles`, `hop-arrow`, `houseplant-corner`, `wink-dot-nav`, 57.9 KB |

- **Atelier already carries the editorial wishes by hand.** It places a heading rule, a table rule, a quote mark,
  a figure mat and a hero rule itself, so `editorial` finds those slots taken, and `quiet` finds the page, the
  sections and the links taken. That is why `editorial` is its default: it is the set that describes atelier, and
  it can never fight the theme's restraint. Its effect on atelier is nil, and the default is there so a later
  change to either one stays consistent.
- **Joy runs out of budget on every shipped theme.** Each theme alone is 46 to 56 KB, and a delight on the first
  match costs 2 to 12 KB. Placement takes what fits, in wish order: on atelier the confetti (11.9 KB) no longer fits
  the 7.6 KB left, so the streamers do (7.1 KB), and nothing else.
- **A site footer on atelier.** `footer-ticks` is skipped: atelier's CSS has class-only selectors that set a
  background, and a class-only selector may reach a footer. `ornament-rule` would fit, but it straddles the end
  edge of the page and is cut off there, so no set uses it on a footer.

## Add or change a set

1. Edit `SETS` in `template_decoration_sets.py`. Each wish names a slot from `THEME_SLOTS`, and each candidate
   must list that slot in its `targets`. Use `target=` to narrow a wish to a selector inside the slot.
2. `set_problems()` must return an empty list. It checks slots, candidates, duplicates and narrowing selectors.
3. Put the candidates in order: the best one first, then compact ones that use different channels, so the
   wish still has an answer on a busy theme. Prefer small decorations, because every theme pays for them
   from the same budget.
4. Run `tests/test_template_decoration_sets.py`. It places every set on every registered theme and checks the
   result on the real templates.
5. Look at it on `landing`, `dev-dashboard-sprint-health` and `product-pricing`, light and dark, on a theme and
   on none. No decoration may cover or touch text, and nothing may be clipped.

Known limits:

- A delight is a single moment, so a page shows it once. A page that wants one per section needs the theme's own `decorations`.
- The `section` slot includes sections nested inside sections, so a decoration there repeats at every level.
- `list` decorations replace the markers, so the sets keep away from them.
- Whether a decoration looks right on a template still needs a human look. The checks prove that decorations do not share a channel on an element, not that the result is pretty.
