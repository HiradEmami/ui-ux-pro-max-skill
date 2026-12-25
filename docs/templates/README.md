# HTML templates and sites

Reference for the offline HTML template system that sits beside the search
engine. It renders editable, self-contained pages and multi-page sites from a
design system, and it ships local tools to review and edit them. Nothing here
needs a network connection or hosts a site.

The code lives in `src/ui-ux-pro-max/scripts/`. For how the modules fit together
see [../architecture.md](../architecture.md). The sections in these files were
moved without changes from the root `README.md`. Commands run from the
repository root, and an installed skill ships the same scripts in its `scripts`
folder.

## Entry points

| Command | What it does | Read |
| --- | --- | --- |
| `render_page.py --layout KIND --facts -` | Makes a finished page from notes in simple Markdown: 18 kinds, from a shop to a quiz. Start here for one page. | [starters.md](starters.md#from-notes) |
| `render_page.py "one sentence"` | Makes a page of the same kinds with example words, and a JSON file to change them in. `--starters` prints the guide. | [starters.md](starters.md) |
| `render_page.py --layout …` | Renders one self-contained HTML page from a template, or from a data folder. `--list` and `--example` show the templates and their input. `--describe` lists the templates, themes, motion profiles, decoration sets and materials. | [pages.md](pages.md) |
| `render_site.py` | Exports several pages with shared CSS and JavaScript, from a template list, a `--pages` file, a data folder, or the `operations-dashboard` preset. `--describe` lists the same choices for a site. | [sites.md](sites.md) |
| `site_workflow.py` | `build`, `preview`, `publish`, `rollback` and `active` over immutable local site versions. | [local-tools.md](local-tools.md) |
| `site_dashboard.py` | Local loopback dashboard with a visual editor. | [local-tools.md](local-tools.md) |
| `site_mcp.py` | Local site editing over MCP stdio (`init`, `serve`). | [local-tools.md](local-tools.md) |
| `site_maintenance_preview.py` | Serves an exported maintenance site over loopback for local verification (`--mount`, `--maintenance`, `--retry-after`, `--status-path`, `--port`). | [template-completion-plan.md](../template-completion-plan.md#configure-and-verify-the-maintenance-page) |
| `palette-image.html` | Offline page that picks colors from a PNG or JPEG. | [palettes.md](palettes.md) |

The workflow script calls the step that selects a reviewed version `publish`.
The dashboard and the MCP server call it `activate`. All three only select a
version inside the local workspace.

## Files

| File | Sections |
| --- | --- |
| [starters.md](starters.md) | Starter pages: notes to a finished page; bills; one sentence to a page; kinds of page; the content file; options; maintaining the examples |
| [pages.md](pages.md) | Editable HTML pages from templates; HTML template library; Layouts matched to page purpose; Page presentation options; Build a Product Delivery Catalog; Motion profiles; Design themes, decoration sets and defaults; Describe the template system |
| [sites.md](sites.md) | Export a site with shared assets; Build from a data folder; Reusable section presets; Navigation, empty states, and recovery; Overlay presets; Connecting interactive presets; Light and dark site themes; Top navigation and dashboard sidebar; Modular site layout; Shared sections and project data; Motion profiles; Design themes, decoration sets and defaults |
| [local-tools.md](local-tools.md) | Review changes and select a local version; Manage local projects in the dashboard; Annotate a local preview; Edit a local preview visually; Edit a local site through MCP |
| [localization-and-branding.md](localization-and-branding.md) | Set the language of an HTML export; Set a shared brand for a site or delivery report; Reuse one brand profile across exports |
| [palettes.md](palettes.md) | Brand palettes and local image colors |
| [themes.md](themes.md) | Design themes: use one, how the cascade layers work, and the standard for adding a theme |
| [typography.md](typography.md) | Type presets from installed system fonts; the from-design mode that maps the library's Google Font pairings; adding a preset |
| [decorations.md](decorations.md) | The 200 CSS-only decorations by family (the last 50 are playful delights), their tokens, channels and rules; adding a decoration |
| [motion-profiles.md](motion-profiles.md) | Motion profiles: still, calm, lively and playful; use one on a page or site; a theme's default profile and `none`; easing, scroll reveals, count-up and the rules every profile follows |
| [decoration-sets.md](decoration-sets.md) | Decoration sets: curated groups that place decorations on a theme, and how to choose one with `--decoration-set` |
| [materials.md](materials.md) | Surface materials a theme can choose (paper, engraved, soft-3d, glass) and what each one adds |

## Related documents

- [Template motion](../template-motions.md): motion presets and reduced-motion behavior.
- [Template validation findings](../template-validation-findings.md): open browser-regression criteria for search, maintenance recovery and number formatting.
- [Fieldwork data folders](../../projects/fieldwork-supply/data/config.json) and [operations bundle](../../projects/fieldwork-operations/data/config.json): checked-in examples of a data folder.
