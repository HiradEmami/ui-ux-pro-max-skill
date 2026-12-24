# Template visual upgrade: design and lane contract

Date: 2026-12-01. Branch: `feat/template-visual-upgrade`, cut from `feat/html-template-platform` at `e1bffc3`.

## Why

The owner's verdict on the 201 templates: they still look basic, and much worse than a design an AI writes in one go. Three causes:

1. **Typography never reaches the page.** The design library picks a Google Font pairing for every brief. `render_page._page_design` blanks `google_fonts_url` (templates are offline), so `--font-heading` and `--font-body` fall back to `system-ui`. A serif display pick becomes a plain sans. The template serif variables (`--report-serif`, `--editorial-serif`, `--commerce-serif`, `--public-serif`, `--fieldwork-reading-face`) use only Georgia-class stacks.
2. **Nothing decorative.** No backdrops, textures, dividers, frames, ornaments or accents exist anywhere in the template system.
3. **One neutral skin for all 201 templates.** Colors change with the brief, but shape, type, components, layout and mood are the same everywhere.

## Goals

- A **theme system**: a theme is a named layer over the existing CSS that can change colors, typography, component styles, layout and decoration.
- The current look is kept as the theme **`boring-default`**. Output with `boring-default`, or with no theme, stays **byte-identical**. The frozen baselines (`refactor-m943717d3-site.json` hashes rendered HTML) must not change.
- **One new theme**, `atelier`, that is clearly different in every dimension and sets the standard for adding more.
- **60 decorations** in three families of 20.
- **Typography presets** that reach every template offline, plus a mapping from the design library's 74 Google Font pairings to licence-free system stacks.
- A written **standard for adding a theme**: `docs/templates/themes.md`.

## Non-goals and anti-goals

- No change to default output. Making `atelier` (or any theme) the default is an owner decision; record it, don't do it.
- **No font files**: nothing is downloaded, embedded or committed. Most good fonts are SIL OFL, and the project accepts only MIT or Apache-2.0. Whether to allow embedded OFL fonts is recorded as a pending owner decision. Typography uses font stacks that name fonts already installed on Windows, macOS, iOS, Android and common Linux systems, written by us (not copied from a third-party stack project).
- No dashboard or MCP theme picker in this round (follow-up).
- No catalog data promotion, no installs, nothing from `.codex/`.
- Failure even if it "works": a theme that breaks RTL, dark mode, reduced motion, print, keyboard focus or contrast; decorations that are announced by screen readers; anything that needs the network.

## Approaches considered

| Approach | Trade-off | Verdict |
|---|---|---|
| A. CSS-only theme layer appended after the existing CSS, inside cascade layers | One theme reaches all 201 templates; default bytes untouched; specificity fights avoided by layer order | **Chosen** |
| B. Per-theme template markup | Total control, but 201 templates × N themes; unmaintainable | Rejected |
| C. Rewrite the base CSS into tokens first, then theme the tokens | Cleanest long-term, but changes every default byte and every baseline | Rejected for now |

## Architecture (the contract every lane codes against)

All new modules are layer L3 (`template_*` prefix; `test_module_layers.py` classifies them automatically). Python standard library only.

### Cascade layers (theme lane owns the plumbing)

A page or site rendered with a non-default theme:

- carries `data-design-theme="<id>"` on `<html>`;
- puts every existing stylesheet in `@layer uipro-base { ... }`;
- puts the theme in `@layer uipro-theme { ... }`, declared after `uipro-base` (`@layer uipro-base, uipro-theme;`), so theme rules win over template rules **regardless of specificity**;
- leaves author CSS (user overrides) unlayered, so it still wins over both.

With `boring-default` none of this is emitted. Theme CSS should still scope its rules under `[data-design-theme="<id>"]`, so that themes cannot leak and a later site-level switcher stays possible.

Inside `uipro-theme` the order is: palette → typography → decorations → theme component and layout CSS.

### `template_themes.py` (theme lane, owner: theme-system agent)

```python
@dataclass(frozen=True)
class Theme:
    id: str            # kebab-case, unique
    name: str
    summary: str
    palette: dict | None = None      # {"light": {"--color-background": "#...", ...}, "dark": {...}}; None keeps the design-system colors
    typography: str | None = None    # a TYPE_PRESETS id, "from-design", or None to keep the current fonts
    decorations: tuple = ()          # ((decoration_id, slot_name_or_selector), ...)
    css: str = ""                    # component and layout CSS, every rule under [data-design-theme="<id>"]

DEFAULT_THEME = "boring-default"
THEMES: dict[str, Theme]
THEME_SLOTS: dict[str, str]          # slot name -> selector list that exists across the templates
def get_theme(theme_id: str) -> Theme          # ValueError naming the known ids
def list_themes() -> list[Theme]
def theme_css(theme_id: str, *, mode: str = "light", dual: bool = False) -> str   # "" for boring-default
```

Each non-default theme lives in its own module `template_theme_<id_with_underscores>.py` that exports `THEME`. `template_themes.py` imports each one explicitly; the layer test allows only one computed import, and it is taken.

Entry points (exact flag and key names are the theme-system agent's call, documented in `docs/templates/themes.md`): a `--design-theme <id>` option and a theme listing on `render_page.py` and `render_site.py`; `design_theme` in page `config.json` and in the site plan. The existing `themes` key and `--theme-switcher` keep meaning light and dark color modes.

### `template_typography.py` (typography lane, agent T1)

```python
@dataclass(frozen=True)
class TypePreset:
    id: str; name: str; summary: str
    heading: str          # CSS font-family stack
    body: str
    mono: str
    display: str          # stack for the largest headings (may equal heading)
    base: str             # root body size, e.g. "1.0625rem"
    scale: float          # modular ratio, e.g. 1.25
    heading_weight: int
    body_weight: int
    heading_tracking: str # letter-spacing, e.g. "-0.02em"
    heading_leading: float
    body_leading: float
    features: str         # font-feature-settings for running text
    numeric: str          # font-variant-numeric for data, e.g. "tabular-nums lining-nums"
    eyebrow: str          # "smallcaps" | "uppercase" | "none"

TYPE_PRESETS: dict[str, TypePreset]
def typography_css(preset_id: str, *, scope: str = ":root") -> str   # also accepts "from-design" via design_typography_css
def stack_for_font(family: str) -> str                               # Google Font family -> licence-free stack, font name first
def design_typography_css(design: dict, *, scope: str = ":root") -> str
```

`typography_css` sets `--font-heading`, `--font-body` and the template serif variables, emits the type scale and the typographic details (measure, `text-wrap: balance` for headings, `text-wrap: pretty` for paragraphs, numerals, small caps, hanging punctuation where supported), and appends `template_typography_roles.role_css(preset, scope=scope)`.

### `template_typography_roles.py` (typography lane, agent T2)

```python
TEMPLATE_FONT_VARIABLES: tuple[str, ...]   # every font custom property the template modules declare
def role_css(preset, *, scope: str = ":root") -> str   # duck-typed TypePreset; imports nothing from template_typography
```

It maps typographic roles onto the hooks that exist across the templates (font variables, headings, eyebrows and kickers, lead paragraphs, key figures, tables, quotes, code, captions, navigation, buttons, form labels). A test scans the `template_*` modules and fails when a font variable appears that `TEMPLATE_FONT_VARIABLES` does not cover.

### `template_decorations.py` (core written by the lead; family modules by the decoration teams)

See the module docstring for the full rules. In short:

```python
@dataclass(frozen=True)
class Decoration:
    id: str; family: str; kind: str; name: str; description: str
    css: str                 # template with %SEL% and the token placeholders below
    uses: tuple              # which channels it occupies on the target: "background", "::before", "::after", "border", "outline", "box-shadow", "text-decoration", "mask"
    targets: tuple           # suggested slots: page, hero, section, card, heading, link, figure, table, quote, list, button, nav, footer
    motion: bool = False

def decorations() -> dict[str, Decoration]
def decoration_css(decoration_id: str, selector: str) -> str
def check(decorations) -> list[str]          # problems; empty means valid
```

Placeholders: `%SEL%` target selector; `%INK%` main decoration colour; `%ACCENT%` accent; `%SOFT%` faint tint of the accent; `%PAPER%` the surface behind; `%SIZE%` pattern cell length. They expand to `var(--deco-*, <fallback>)`, so a decoration works with no theme tokens set, follows light and dark automatically, and a theme can tune it.

Families: `template_decorations_backdrops.py` (backdrops and textures), `template_decorations_dividers.py` (dividers, frames, ornaments), `template_decorations_accents.py` (accents and highlights). 20 each.

## Verification

- Frozen baselines and every existing suite pass unchanged.
- New tests: themes (byte identity of `boring-default` across all 201 templates and a site export; atelier renders every template), typography (every font in `typography.csv` maps; every template font variable covered), decorations (60 entries, all pass `check`).
- Visual review: screenshots of representative templates in `boring-default` and `atelier`, light and dark, LTR and RTL, with Playwright on the installed Edge.

## Lanes

| Lane | Agents | Owns |
|---|---|---|
| Typography | 2 × Sonnet, effort high | `template_typography.py`, `template_typography_roles.py`, their tests, `docs/templates/typography.md` |
| Decorations | 3 teams × (1 Sonnet lead + 2 Haiku), effort xhigh | one family module each, its test, its section of `docs/templates/decorations.md` |
| Themes | lead (this session) + 2 × Sonnet, effort xhigh | `template_themes.py`, plumbing in `preview.py`, `render_page.py`, `render_site.py`, `template_theme_atelier.py`, `docs/templates/themes.md` |

Shared checkout, disjoint files. Agents do not commit, switch branches, stash, or run the asset sync; the lead integrates, syncs the mirrors, runs all gates and commits.

## Round two: 200 decorations (2026-12-01)

The owner asked for 200 decorations, the last 50 of them delightful: small moments that make a reader smile, even for a second.

- **Shape.** Four families of 50 in registry order: backdrops, dividers, accents, then the new `delights` family. The first 20 of each existing family keep their ids and order (atelier uses seven of them); 30 new ones follow.
- **Delights.** Kinds `character` (a small creature or object with personality), `celebration` (confetti, balloons, sparkles of joy), `interaction` (a micro-reaction to hover, focus or press) and `doodle` (hand-drawn playful marks). They follow every decoration rule, and also: charming at rest, because reduced motion shows only the still frame; never covering or moving text or controls; motion triggered by hover, focus or one play on load, or looping slowly and small; nothing flashing; tasteful enough for a real product page.
- **Two new rules for all 200**, enforced by `check()`: a `:hover` effect must also answer keyboard focus, and a looping animation lasts at least 2 seconds per cycle. All 60 existing entries already comply. The size limit per decoration rises from 6000 to 8000 bytes for richer drawings.

| Lane | Agents | Owns |
|---|---|---|
| Backdrops, dividers, accents | per family: 1 Sonnet lead (designs 30, builds the 10 hardest, merges, tests) + 2 Haiku (10 each from the lead's specs) | the family module and its test |
| Delights | 2 Sonnet builders, 25 each: characters and doodles; celebrations and interactions | `template_decorations_delights.py` (first builder) and a candidate file the lead merges |
