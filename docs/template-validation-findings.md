# Template validation findings

The November 28, 2026 validation reproduced three defects across search,
maintenance recovery, and locale-aware number formatting. The normal
acceptance paths passed. The cases below capture the inputs, observed
results, and checks needed to close each finding. The reproduction and cause
sections describe the November 28 snapshot. The verification notes below
record the checks on the current renderer.

## 1. Search misses displayed prices and equivalent Unicode text

**Impact**\
A shopper can paste the price shown on a product card and get an empty
result. A pasted product title can also fail to match when its accented
characters have a different Unicode representation.

### Reproduce

1. Use the [scratch export](#scratch-export) and open
   `pages/english/index.html` in Edge with JavaScript enabled. This fixture
   uses French (`fr-FR`), searches both `title` and `price`, and displays
   the product `Café Desk Pad` with a typed EUR price of `1234.50`.
2. Paste the price directly from the card into the product search box.
   The displayed text is `1 234,50 €`. The result is empty. Enter
   `1234.50 EUR` and the product is found.
3. Search for `CAFÉ` with a precomposed accented letter (U+00C9). The
   product is found. Replace the query with `Café`, where a combining
   acute accent (U+0301) follows the letter `e`. This query returns no match.

### Cause and acceptance criteria

Search builds its index from source-field metadata. Typed prices contribute
their raw fallback text, and localized formatting changes the displayed
price afterward. The runtime lowercases the index values and query without
normalizing their Unicode representation. [Collection controls](../src/ui-ux-pro-max/scripts/template_preset_collection_controls.py)

- [x] Searching with either the displayed French price or `1234.50 EUR`
  finds the product when `price` is a configured search field.
- [x] Both Unicode representations of `Café` match the same product.
- [ ] A collection configured to search only titles does not match a query
  that appears only in a price. Category filters still combine with search,
  and clearing the controls restores the full collection.
- [ ] The browser regression uses the actual rendered price and both
  Unicode representations as search input.

**Current verification.** The shipped collection script matched the
rendered French price, its raw equivalent, and both Unicode forms of
the product title in a Node DOM harness. A title-only fixture excluded
the price. The dedicated browser regression and the combined category
and clear-control criterion still need direct verification.
[Collection regression](../src/ui-ux-pro-max/scripts/tests/test_template_collection_controls.py)

## 2. A shortcut URL loses its styles after maintenance is disabled

**Impact**\
Under a mount such as `/manual/`, the local preview host can return a
successful page response with missing styles when someone visits a
directory URL without its trailing slash.

### Reproduce

1. Build the mounted [maintenance fixture](../src/ui-ux-pro-max/scripts/tests/test_site_maintenance.py)
   using the scratch export below. Serve the printed **Maintenance site**
   directory with the local preview host in normal mode.

   ```sh
   python -B src/ui-ux-pro-max/scripts/site_maintenance_preview.py "<maintenance site>" --mount /manual/
   ```

2. Request `http://127.0.0.1:8766/manual/pages/overview`. The host returns
   HTTP 200 and the overview document. The document references
   `../../assets/base.css`, which resolves to `/assets/base.css` from the
   requested URL. That stylesheet request returns HTTP 404.
3. Request `/manual/pages/overview/` or
   `/manual/pages/overview/index.html`. Both routes return HTTP 200 and
   resolve the stylesheet to `/manual/assets/base.css`, which returns
   HTTP 200. The bare mount `/manual` also returned HTTP 404 in the review,
   and `/manual/` returned HTTP 200.

### Cause and acceptance criteria

In normal mode, the loopback host serves a directory's index at the
requested URL without first redirecting the no-slash form to its
canonical URL. The browser resolves relative links from the original
URL. [Local preview routing](../src/ui-ux-pro-max/scripts/site_maintenance_preview.py)

- [x] In normal mode, `/manual/pages/overview` redirects to the canonical
  directory URL, and the page and shared styles load with HTTP 200.
  The explicit `index.html` URL continues to load directly.
- [x] The mounted entry point `/manual` redirects to `/manual/`.
- [x] With maintenance enabled, managed page routes still return HTTP 503.
  HEAD sends an empty body, the configured retry header remains optional,
  and maintenance CSS and an exempt status route still return HTTP 200.
- [x] Regression tests verify directory URLs at the root and under a
  mount, including the stylesheet request after following the redirect.

**Current verification.** The loopback regressions assert query-preserving
GET and HEAD redirects, stylesheet HTTP 200 after following the redirect,
direct index access, and bare-mount redirects. The maintenance-on test
also checks the 503 responses, the optional retry header, and reachable
assets and exempt routes.
[Maintenance regressions](../src/ui-ux-pro-max/scripts/tests/test_site_maintenance.py)

## 3. Tiny nonzero metrics display as zero

**Impact**\
A dashboard can visually report zero when its data contains a small
nonzero measurement.

### Reproduce

1. Open `pages/numbers-english/index.html` in the combined scratch export.
   The `en-GB` dashboard includes a metric with this input.

   ```json
   {"label": "Very small metric", "value": {"type": "number", "value": 1e-21}}
   ```

2. In Edge with JavaScript enabled, the metric displays `0`.
3. Inspect the generated element or open the scratch dashboard with
   JavaScript disabled. The raw value and fallback still contain `1e-21`.

### Cause and acceptance criteria

The decimal formatter caps the output at 20 fractional digits. The valid
input falls below the display precision and is rounded to zero.
[Locale-aware number formatter](../src/ui-ux-pro-max/scripts/template_localized_value.py)

- [x] The dashboard displays `1e-21` and `-1e-21` as distinguishable nonzero
  values in `en-GB` and `fr-FR`. Locale-aware scientific notation is
  acceptable for values below the ordinary decimal display precision.
- [x] A true zero still displays as zero. Ordinary numbers keep their
  locale-specific separators. JPY and KWD retain their currency
  precision, and raw values and no-script fallbacks stay intact.
- [ ] A browser regression checks the visible metric text as well as the
  raw input, including the positive, negative, and exact-zero cases.

**Current verification.** The shipped number formatter was exercised
in a Node DOM harness for positive and negative tiny values, true zero,
ordinary decimals, and JPY and KWD precision. The HTML regression checks
retained raw values and no-script text. A dedicated browser check of
the tiny values remains open.
[Localized value regressions](../src/ui-ux-pro-max/scripts/tests/test_template_localized_values.py)

## Scratch export

Run this in PowerShell from the repository root. It builds both fixtures in
the system temporary directory and prints the two locations.

```powershell
@'
import sys
from pathlib import Path
from tempfile import mkdtemp

sys.path.insert(0, "src/ui-ux-pro-max/scripts/tests")
from test_template_localized_values import combined_bundle, export_site_data, write_bundle
from test_site_maintenance import maintenance_bundle

root = Path(mkdtemp(prefix="uipro-validation-findings-"))
source = root / "combined-data"
config, content = combined_bundle(source)
config["pages"][0]["language"] = "fr-FR"
config["pages"][0]["presentation"]["presets"][0]["search_fields"] = ["title", "price"]
row = content["pages"]["english"]["sections"][0]["rows"][0]
row[0] = "Caf\u00e9 Desk Pad"
row[1] = {"type": "money", "value": "1234.50", "currency": "EUR"}
for slug in ("numbers-english", "numbers-french"):
    content["pages"][slug]["metrics"].append(
        {"label": "Very small metric", "value": {"type": "number", "value": 1e-21}}
    )
write_bundle(source, config, content)
combined = export_site_data(source, root / "combined-site")

maintenance = root / "maintenance-data"
maintenance_bundle(maintenance, mount="/manual/")
maintenance_index = export_site_data(maintenance, root / "maintenance-site")

print(f"Combined site: {combined.parent}")
print(f"Maintenance site: {maintenance_index.parent}")
'@ | python -B -
```

## Review evidence

- The regression run completed with 458 passing tests and one skip.
  Windows denied symbolic-link creation for the brand-profile test.
- Edge passed the planned keyboard, responsive, RTL, offline, and
  no-JavaScript checks. The additional cases above exposed the defects.
- All 402 Spanish and French page exports had valid language metadata
  and local stylesheet and script references. Both asset mirrors passed.

[Original three-phase plan and acceptance evidence](template-completion-plan.md)
