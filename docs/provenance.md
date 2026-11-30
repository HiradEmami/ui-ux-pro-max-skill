# Provenance and licence findings

Findings from the platform cleanup on where the template and site system, its
demo images and its layouts came from. **Every conclusion here is pending owner
confirmation** (decision D4 in [decisions.md](decisions.md)). Nothing in this file
is a legal opinion.

The project rule is that anything imported (code, dependencies including
transitive ones, data, assets) must be MIT or Apache-2.0. Check the licence
before you select an import.

## What was compared

The owner's machine has an ignored local folder with third-party HTML template
bundles. It is not part of the repository and
nothing from it is copied into this repository or into these docs. It holds:

- 39 HTML5 UP bundles, licensed CC BY 3.0.
- A collection of 100 templates with mixed licences. Gentelella and New Age are MIT. Metronic has a "freebie" licence with a resale restriction. GARAGE is CC BY 4.0.

CC BY 3.0, CC BY 4.0 and the Metronic freebie licence are not MIT or Apache-2.0,
so material from those bundles may not be imported under the project rule.

## Checks run

| Check | Result |
| --- | --- |
| SHA-256 of all 10,103 bundle images against all 49 tracked images | 0 matches. |
| 101,075 distinct normalized lines of 45 or more characters from 6,403 bundle text files, against the tracked scripts, projects, preview and docs | The only overlap is the boilerplate `<meta name="viewport">` line. |
| Lines of 28 or more characters from Gentelella, New Age and five HTML5 UP themes | Overlap only on generic CSS. |
| Re-run on 2026-11-30 with a broader set of file types: SHA-256 of 10,134 bundle images against the 25 tracked images outside the mirrors; 150,930 distinct lines of 45 or more characters from 8,882 bundle text files against 278 tracked text files | 0 image matches; the only shared lines are the two forms of the `<meta name="viewport">` line. Rows L1 and L2 in [evidence.md](evidence.md). |

## Other evidence

- An untracked local note from an earlier milestone says the palette dashboard specimen used a structure inspired by Gentelella (MIT), and that HTML5 UP themes served only as a layout reference.
- `src/ui-ux-pro-max/scripts/template_media/README.md` says all 12 catalog JPEGs were generated with the built-in ImageGen tool, and are distributed under the project's MIT licence.

## The checkpoint page

`docs/checkpoint/ui-ux-pro-max-checkpoint-2026-11-30.html` embeds no third-party
library, script or font: its CSS and JavaScript were written for it, and it uses
the reader's system fonts. Its five screenshots are renders of this project's own
templates from the catalogue review; the photos inside them are the catalog JPEGs
covered by the first open item below.

## Conclusion

No verbatim reuse was found. The exact-match checks cannot rule out design
derivation or code that was re-typed from a reference, so the question of
derivation stays open.

## Open items for the owner (D4)

- Confirm that the 12 catalog JPEGs are AI-generated.
- Decide whether to accept the Gentelella-inspired (MIT) structure and credit Gentelella. The cleanup recommends doing both.
- Keep the third-party bundles out of the repository. The cleanup recommends keeping them out.
