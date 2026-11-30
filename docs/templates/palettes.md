# Brand palettes and image colors

Reference for choosing a palette from a brand color or an image. The palette
engine feeds every page and site renderer. Commands run from the repository
root. In an installed skill, replace `.claude/skills/ui-ux-pro-max/` with the
skill folder of your platform.

Back to the [template and site reference](README.md).

### Brand palettes and local image colors

Use a brand color to rank semantic palettes for the current brief. Use
`--generate-palettes` to request new color combinations and `--preview` to compare
up to two eligible options in `palette-compare.html`. Open the file in a browser
and use **Layout** to switch both panels between an operations dashboard,
product landing, and content page. **Content** switches between English (LTR) and Persian (RTL);
**Dashboard data** switches between the report and empty fixtures. At narrow
widths the panels stack. The page works offline, and changing the layout keeps
the selected palette and its CSS and DTCG downloads. One eligible palette
provides one panel in either layout; zero eligible palettes provide a message.

```bash
python3 .claude/skills/ui-ux-pro-max/scripts/search.py "operations dashboard" --design-system --brand-color "#2563EB" --json
python3 .claude/skills/ui-ux-pro-max/scripts/search.py "operations dashboard" --design-system --brand-color "#2563EB" --generate-palettes --preview --output-dir .
```

A single `#RRGGBB` targets `primary`. For multiple colors, repeat `--brand-color`
with explicit roles such as `primary=#2563EB` and `accent=#0F766E`. The palette
analysis identifies the original input, resolved role colors, mean Euclidean
OKLab distance, and the unrounded contrast checks. Its specimens use normal
text, so tested text pairs must reach 4.5:1. Use `--palette-mode light` or
`--palette-mode dark` to choose the mode explicitly. During generation,
`--lock-color ROLE=#RRGGBB` keeps that semantic role fixed.

The top eligible option is selected by default. Use `--palette-id` with an ID from
the same analysis to select another option. Download CSS or DTCG in the preview,
or pass the same inputs and `--tokens css` or `--tokens dtcg` to the command. Plain
token output stays on stdout and palette analysis goes to stderr. When no
palette is eligible, the analysis explains the result and token export fails
without writing a token document.

Open the local [image color tool](../../src/ui-ux-pro-max/scripts/palette-image.html)
from the checkout or your installed skill's `scripts` directory in a browser.
Choose a PNG or JPEG, select a color and role or enter a HEX override, and append
the displayed argument to the design-system command. Image selection is recorded
as `image`; manual input is recorded as `manual`. The tool runs offline and
does not save the image. It accepts up to 12 MiB, 12 million pixels, and 8,192
pixels on each side. Transparent pixels are ignored, partially transparent
pixels contribute in proportion to opacity, and similar colors are grouped.
