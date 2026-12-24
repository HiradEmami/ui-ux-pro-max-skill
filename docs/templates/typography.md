# Template typography

Templates are offline, so no font is downloaded or embedded. The design library still picks Google Fonts for every brief, and until now those picks fell back to the system sans-serif (`render_page._page_design` blanks `google_fonts_url`). Typography now reaches the page through font stacks that name fonts already installed on Windows 10 and 11, macOS, iOS, Android and common Linux desktops, plus typographic craft: a fluid scale, tracking, leading, numerals, wrapping and per-script rules.

Code: `src/ui-ux-pro-max/scripts/template_typography.py` (presets, stacks, scale, base craft) and `template_typography_roles.py` (maps the result onto template roles). Tests: `tests/test_template_typography.py`.

## Licence position

System fonts only. No font file is committed, no `@font-face`, no `url()`, no `@import`, nothing fetched at render or view time. A stack that names a font a machine lacks falls through to the next name, so every stack works everywhere and looks best where the first names are installed. The stacks are written by this project from what each operating system ships; no third-party font-stack list is copied.

Embedding OFL fonts (Inter, Playfair Display and similar) would give identical rendering on every machine. The project accepts only MIT or Apache-2.0 material, so that is a pending owner decision (see `docs/superpowers/specs/2026-12-01-template-visual-upgrade-design.md`; the lead records it in `docs/decisions.md`). Nothing in this module depends on the answer.

## Presets

`TYPE_PRESETS` holds eleven systems. Every preset sets heading, body, mono and display stacks, base size, modular ratio, weights, tracking, leading, font features, numerals and eyebrow style.

| Id | Name | Heading / body (first name) | Base / ratio | Heading weight | Heading tracking | Leading (heading / body) | Eyebrow |
|---|---|---|---|---|---|---|---|
| `system-neutral` | System neutral | system-ui / system-ui | 1rem / 1.2 | 650 | -0.02em | 1.15 / 1.6 | uppercase |
| `editorial-serif` | Editorial serif | Baskerville (Sitka Heading on Windows) / Iowan Old Style (Sitka Text) | 1.125rem / 1.25 | 600 | -0.018em | 1.1 / 1.62 | smallcaps |
| `humanist-sans` | Humanist sans | Optima (Candara) / Seravek (Segoe UI) | 1.0625rem / 1.2 | 700 | -0.008em | 1.2 / 1.65 | uppercase |
| `geometric-sans` | Geometric sans | Avenir Next (Century Gothic, with Office) / Avenir Next (Segoe UI) | 1rem / 1.25 | 600 | -0.014em | 1.08 / 1.6 | uppercase |
| `grotesk-display` | Grotesk display | Helvetica Neue (Arial) / system-ui | 1rem / 1.333 | 800 | -0.045em | 1.0 / 1.55 | uppercase |
| `slab-industrial` | Slab industrial | Rockwell (Cambria) / system-ui | 1rem / 1.25 | 700 | -0.005em | 1.12 / 1.58 | uppercase |
| `technical-mono` | Technical mono | Bahnschrift (Helvetica Neue) / system-ui, mono for code | 1rem / 1.2 | 600 | -0.01em | 1.14 / 1.58 | uppercase |
| `classic-book` | Classic book | Palatino / Palatino, old-style figures | 1.1875rem / 1.2 | 700 | -0.005em | 1.15 / 1.7 | smallcaps |
| `rounded-friendly` | Rounded friendly | ui-rounded, Arial Rounded (Trebuchet MS) / the same | 1.0625rem / 1.25 | 700 | -0.012em | 1.15 / 1.65 | none |
| `luxury-didone` | Luxury didone | Bodoni 72 or Bodoni MT (Sitka Display) / Avenir Next (Gill Sans MT, Segoe UI) | 1.0625rem / 1.333 | 400 | -0.012em | 1.05 / 1.75 | uppercase |
| `condensed-poster` | Condensed poster | Bahnschrift SemiCondensed (Avenir Next Condensed) / system-ui | 1rem / 1.333 | 700 | 0.004em | 1.02 / 1.55 | uppercase |

Names in brackets are what a Windows machine without the first names uses. Rendering was reviewed on Windows 10 with Office fonts installed; macOS, iOS, Android and Linux results depend on the first names in each stack and are not screenshot-verified here.

Known platform limits. Rounded faces are scarce on Windows and Android, so `rounded-friendly` falls back to Trebuchet MS or the system sans there. Didone faces come with macOS and Office; a bare Windows install gets Sitka Display. Single-weight Office faces (Baskerville Old Face, Franklin Gothic Book) are left out of the stacks on purpose, because the browser would fake the bold.

## What `typography_css` emits

```python
from template_typography import typography_css
css = typography_css("editorial-serif", scope='[data-design-theme="atelier"]')
```

`scope` defaults to `:root`. The theme plumbing calls it with an attribute selector on `<html>` inside `@layer uipro-theme`; every rule descends from the scope, and the base-craft rules sit in `:where()` so they add no specificity. In order:

1. **Variables on the scope.** `--font-heading`, `--font-body`, `--font-mono`, `--font-display`, `--type-base`, `--type-ratio`, `--type-weight-*`, `--type-tracking-heading`, `--type-tracking-display`, `--type-leading-*`, `--type-features`, `--type-numeric`, `--measure` (66ch), `--measure-wide`, and the fluid scale `--step--2` to `--step-6`.
2. **Template font variables.** The templates declare `--report-serif`, `--editorial-serif`, `--edition-serif`, `--commerce-serif`, `--public-serif`, `--fieldwork-reading-face`, `--book-serif`, `--report-mono` and `--workspace-mono` on inner elements, which an `<html>`-level declaration would not override. The CSS therefore sets them on the scope and on every descendant. `template_typography_roles.role_css` repeats the routing to `--font-heading` afterwards, and its declarations are the ones that win.
3. **Per-script font variables** (see below).
4. **Base craft:** body face, size (`--step-0`), weight and leading; kerning, optical sizing, common ligatures; headings with face, weight, tracking and leading, `text-wrap: balance`; `text-wrap: pretty` on running text; tabular, lining numerals in tables, `output` and `data`; monospace for code with ligatures off; underline offset; measure and `hyphens: auto` only inside `article`, `.prose` and `[data-prose]` and only for en, de, fr and es; `hanging-punctuation` on quotes where supported.
5. **Roles**: `template_typography_roles.role_css(preset, scope=scope)`.
6. **Script safety** (last, so it wins).

The scale is a clamp per step, rising from a 320px viewport (base x 0.9375, ratio flattened by about a fifth) to a 1240px viewport (base, full ratio). Heading sizes in the templates are not forced from this module; the roles layer chooses them.

## Scripts and languages

Templates ship in ten languages, including Persian (RTL).

* Arabic-script text (`fa`, `ar`, `ur`, `ps`, `ckb`, `sd`, `ug`), Hebrew, Devanagari, Thai, Japanese, Chinese and Korean are never letter-spaced, uppercased or small-capped, and Arabic-script and Hebrew italics are turned off. These rules close the stylesheet and use an id-level `:not(#uipro-script)` guard, so they win over role and theme CSS without `!important`.
* Leading is raised for Arabic script (1.8 body), Indic and Thai (1.7), CJK (1.75) and Hebrew (1.65). Japanese and Chinese get `line-break: strict`; Japanese also `word-break: auto-phrase`.
* Cyrillic and Greek halve the heading tracking.
* Per-script font variables insert script fonts before the final generic family, so the preset's own faces still render Latin text: Segoe UI, Tahoma, Geeza Pro and Noto for Arabic script; Yu Gothic, Hiragino, PingFang, Microsoft YaHei, JhengHei, Apple SD Gothic Neo and Malgun for CJK; Nirmala UI and Kohinoor for Devanagari; and others. Serif presets get a serif tail where one exists.

## From-design mode

`stack_for_font(family)` classifies a Google Font into one of the classes in `_CLASSES` (didone, transitional, old-style, book, slab, display serif, Roman caps, neutral, humanist, geometric, grotesk, rounded, techno, condensed, condensed display, display, mono, script, handwriting, and script-specific classes for CJK, Thai, Hebrew, Arabic and Devanagari). It returns the family first, then the installed fonts of that class, then the generic:

```python
stack_for_font("Playfair Display")
# '"Playfair Display", "Bodoni 72", "Bodoni MT", "Modern No. 20", "Didot", "Sitka Display", ..., serif'
```

A reader who has the Google font installed gets it. Everyone else gets a font of the same character. About 380 family names are classified, including all 91 in `typography.csv`; an unknown family is classified from its name (`Mono`, `Slab`, `Condensed`, `Script`...) and otherwise gets the neutral sans stack. Family names are stripped to word characters, spaces, dots, plus and hyphen, so a hostile name cannot leave the stack or the comment that names the preset.

```python
from design_system import generate_design_system
from template_typography import design_typography_css
design = generate_design_system("luxury skincare brand", "Brand")["design_system"]
css = design_typography_css(design, scope='[data-design-theme="atelier"]')
```

`design_typography_css` reads `design["typography"]["heading"]` and `["body"]`, builds a `TypePreset` with id `from-design` and returns the same CSS as `typography_css`. Weight, tracking, leading and ratio follow the heading's class (Didone: weight 400, tight leading, ratio 1.333; grotesk: weight 700, -0.035em; and so on), body size and leading follow the body's class, a monospace pick becomes `--font-mono`, and the eyebrow style follows the heading's class. `typography_css("from-design", design=design)` is the same call. A theme whose `typography` is `"from-design"` uses this path.

## Adding a preset

1. In `_PRESET_LIST` in `template_typography.py`, add a `_preset(...)` with every field. Build stacks with `_class_stack("<class>")` or `_font_stack((names...), generic)`. Order names best first, end with a generic, and avoid single-weight faces unless the heading weight is 400.
2. Pick a clearly different personality. The test requires at least ten presets, at least eight distinct heading stacks and five distinct tracking values.
3. `TypePreset` validates itself: kebab-case id, `base` in `rem`, ratio between 1.05 and 1.7, an `eyebrow` of `smallcaps`, `uppercase` or `none`, and a generic family at the end of every stack.
4. Render a landing page, a content page, a dashboard and a pricing page with the CSS as a theme layer (`apply_layer.py`), screenshot them, and iterate until the preset looks deliberate. Check Persian with `--language fa --rtl`.
5. Add the row to the table above. `tests/test_template_typography.py` covers the rest: variables present, no network reference, every rule under the scope, scale monotonic.
