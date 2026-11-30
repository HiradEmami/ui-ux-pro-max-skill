# Localization and branding

Reference for the language, direction and brand settings that apply to both
`render_page.py` and `render_site.py`. Commands run from the repository root.

Related: [sites](sites.md) for the site plan these settings live in, and the
[template and site reference](README.md).

### Set the language of an HTML export

Set `language` in `config.json` or pass `--language` to the page or site
renderer. Use a language tag such as `ar-EG`, `he`, or `ja-JP`. Put the
actual translated page content in `content.json`. Generated controls such
as menus, forms, overlays, and the delivery catalog use bundled labels
for English, Persian, Arabic, Hebrew, Simplified Chinese, Japanese,
Hindi, German, Spanish, and French.

```json
{
  "brief": "product delivery review",
  "language": "ar-EG",
  "pages": [
    {"template": "product-delivery-catalog", "slug": "review"},
    {"template": "landing", "slug": "summary-ja", "language": "ja-JP"}
  ]
}
```

A page can inherit the site language or set its own. The renderer infers a
default reading direction for the chosen language and script. Set `rtl`
to `true` or `false`, or pass `--rtl` or `--ltr`, when the design calls
for an explicit direction. Existing settings with only `rtl` keep their
Persian or English defaults.

A language without a bundled label set still appears in the document's
language metadata and can render supplied Unicode content. Generated
controls use English labels in that case. Fonts and language-specific
reading behavior depend on the browser and the available system fonts.
[Language-tag specification](https://www.rfc-editor.org/rfc/rfc5646.html) ·
[Language and direction in HTML](https://www.w3.org/International/questions/qa-html-dir)

### Set a shared brand for a site or delivery report

Add an optional `brand` object to `config.json`. For a repository report,
use the repository name for `brand.name` and put the report's own title in
`content.json`. The same `brand` object works with the site renderer's
`--pages` plan.

```json
{
  "brief": "release delivery review",
  "template": "product-delivery-catalog",
  "language": "fa-IR",
  "brand": {
    "name": "Pelagion Needle",
    "description": "Release notes and experiment results",
    "location": "Amsterdam",
    "contact": {"email": "delivery@example.com", "website": "https://example.com"}
  }
}
```

Only `name` is required within `brand`. With no logo, the renderer draws
a local SVG monogram from the first letter or digit in the name and uses
it as the favicon. The visible monogram uses the active palette's primary
and on-primary colors, including page-specific light and dark palettes.
On sites with a theme switcher, the browser-tab favicon follows the active
palette too. Static outputs use the export palette for the favicon.

Put a PNG, JPEG or WebP in the data folder and set
`"logo": {"src": "images/logo.png", "alt": "Pelagion Needle"}` to use it
instead. Uploaded logos keep their original colors. The monogram uses
system fonts. Contact links open when
the visitor clicks them, and site generation runs locally.

### Reuse one brand profile across exports

Save the fields inside `brand` as a standalone UTF-8 JSON file. Both
renderers accept the same file with `--brand-profile`. Relative logo paths
inside the profile are resolved from the profile's folder.

```sh
python src/ui-ux-pro-max/scripts/render_site.py --data-dir data --brand-profile shared/brand.json --output-dir out/site
python src/ui-ux-pro-max/scripts/render_page.py "delivery review" --layout product-delivery-catalog --brand-profile shared/brand.json --output out/report.html
```

For a self-contained data folder, put a relative path such as
`"brand_profile": "profiles/brand.json"` in `config.json`. The local
editing workflow snapshots that file with the project. Each export uses
one source of brand data. Choose an inline `brand`, a `brand_profile` in
the data folder, or the explicit command-line path. Rebuilding reads the
latest profile. Previously exported HTML is a local snapshot.
