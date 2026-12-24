# Owner decisions

This log holds the decisions that only the owner can make. Each row has the
question, the recommendation of the platform cleanup, and a status. Only D9 and D11
are decided. A decision becomes approved only when the owner records it in
this file with a date.

Status values: **Pending** (nobody has decided), **Pending, applied provisionally**
(the cleanup acted on the recommendation so that work could continue, and the
owner has not confirmed it).

| # | Question | Recommendation | Status |
| --- | --- | --- | --- |
| D1 | Is the fork its own product, or a superset that keeps tracking upstream (`nextlevelbuilder/ui-ux-pro-max-skill`)? | Superset that tracks upstream. | Pending |
| D2 | Ratify or revert proposals P2-C01 to P2-C13 and `aa172c0` (the dashboard socket fix)? They changed behavior after milestone m943717d3 closed, and no owner approval is recorded. See [the status note in the refactor report](milestones/m943717d3/refactor-report.md). `e338307` also restores import-time `.env` loading in `icon/generate.py`, which partly reverts C10's lazy setup to match upstream. Ratifying C10 means accepting it in this form. | Ratify all. | Pending |
| D3 | Integration strategy for the 21 newer upstream commits on GitHub `main`. | Merge `origin/main`. The merges are commits `c4be48c` (20 commits, up to `968fb31`) and `90ef2b8` (1 commit, `8dcc92c`), and the cleanup builds on them. | Pending. Applied provisionally by the cleanup; not yet confirmed by the owner. |
| D4 | Licence provenance: confirm that the 12 template JPEGs are AI-generated, accept the Gentelella-inspired (MIT) structure of the palette dashboard specimen, and keep the `.codex` template bundles out of the repository. See [provenance.md](provenance.md). | Confirm, and credit Gentelella. | Pending |
| D5 | The version split: the skill manifests are at 2.15.0 and `cli/package.json` is at 2.5.0. | Leave it and document why. The reason is in [architecture.md](architecture.md). | Pending |
| D6 | Describe the template and site system in the installed skill document. This changes the generated files for all 26 platforms. | Yes, with a short section. | Pending |
| D7 | Keep shipping the template system in every install (+131 runtime files, about 3.6 MB). | Keep for now. | Pending |
| D8 | Move `src/ui-ux-pro-max/scripts/` into subpackages and rename the history-named modules. | Defer to a follow-up. | Pending |
| D9 | Verify the Node side: run `npm ci` in a worktree, and push a draft branch so the Tests workflow runs. | Both. | Decided 2026-11-30: the owner approved `npm ci` in `cli/` and `gallery/` (Node 24, installed Edge) and the push of pull request #1. The local Node gates pass (row N1 in [evidence.md](evidence.md)), and so does the hosted Tests workflow on Ubuntu (row N2). |
| D10 | Fix the documentation drift inherited from upstream (the `.factory/` mentions, the `CHANGELOG.md` claim, the `colors.csv` columns in `CONTRIBUTING.md`, the platform and stack counts in the manifests, and `.claude/skills/ui-ux-pro-max/SKILL.md` saying 23 stacks while its "Available stacks" list omits `pyside6-qss`, inherited from upstream) in the fork or upstream. | Send upstream pull requests. | Pending |
| D11 | Pause the Codex process during the cleanup. | Yes. | Decided 2026-11-30: the owner paused Codex for the wrap-up. |
| D12 | The 96 Markdown links that point into the ignored `out/` folder: (a) turn them into plain text, (b) publish selected evidence, or (c) leave them. | (a) | Pending. Applied provisionally by the cleanup; not yet confirmed by the owner. |
| D13 | Send the generic fixes (C02 and C04 to C10) upstream. | Yes, after D2. | Pending |
| D14 | `docs/visual-editor-milestones.md` is written in Persian. | Keep it, with an English one-line summary in the [docs index](README.md). | Pending |
| D15 | A Python-only Windows user with neither `tzdata` nor Node on `PATH` gets valid time zones rejected by the localized-value validation, because `template_localized_value._known_zone` falls back to `node`. Change the runtime fallback? | Leave the runtime fallback as it is until the owner decides. See [Running the suites on Windows](architecture.md#running-the-suites-on-windows). | Pending |
| D16 | Embed font files in templates? Typography uses only fonts already installed on the reader's system, because most good web fonts are SIL OFL and the project accepts only MIT or Apache-2.0. Embedding OFL fonts (as base64 `@font-face` in each page, or one shared file per site) would make the design library's Google Font pairings render exactly, at roughly 20 to 80 KB per family and weight. | Keep system fonts for now. If wanted, allow OFL for font files only, with the licence text shipped beside them. See [templates/typography.md](templates/typography.md). | Pending |
| D17 | Make a design theme the default? `boring-default` reproduces the earlier look byte for byte and is the default, so the frozen baselines stay unchanged. Switching the default to `atelier` (or another theme) changes every rendered page and needs new baselines. | Keep `boring-default` as the default; offer `--design-theme atelier` and review it on real projects first. See [templates/themes.md](templates/themes.md). | Pending |
| D18 | Scroll reveals by default? Since 2026-12-01 each theme names a default motion profile: atelier and prism use `calm`, clay `playful`, intaglio `still`. `calm`, `lively` and `playful` reveal sections on scroll, so a full-page screenshot that does not scroll (an agent checking its own page, for example) shows content below the first screen in its faint start state, and a count-up caught mid-run. The motion spec counts content hidden in a screenshot as a failure. | Default every theme to `still` until the reveal is changed so a capture shows content at rest; `--motion-profile calm` stays available. Until then, check pages with reduced motion. See [templates/motion-profiles.md](templates/motion-profiles.md). | Decided 2026-12-02: the owner chose `still` as every theme's default; motion is opt-in. Applied the same day: atelier, prism, clay and intaglio default to `still`, and `--motion-profile calm`, `lively` or `playful` (or `motion_profile` in `config.json` or the site plan) turns motion on. |

## Notes

- D3: the merge changed frozen expectations that upstream caused. They are listed in the baseline section of [architecture.md](architecture.md).
- D12: the cleanup converted the links in the plan documents under `docs/`. It left the milestone folder as it was and put a status note on three of its records.
- D10: the documentation errors inherited from upstream were not touched by the cleanup. They stay until this decision is made.
