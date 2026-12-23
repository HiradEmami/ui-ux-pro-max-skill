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
| D3 | Integration strategy for the 21 newer upstream commits on GitHub `main`. | Merge `origin/main`. The merges are commits `c4be48c` (20 commits, up to `968fb31`) and `90ef2b8` (1 commit, `8dcc92c`), and the cleanup builds on them. A third merge, `04d6516` (71 more commits, up to `96cb393`), was made the same way on 2026-12-23. | Pending. Applied provisionally by the cleanup; not yet confirmed by the owner. |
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

## Notes

- D3: the merge changed frozen expectations that upstream caused. They are listed in the baseline section of [architecture.md](architecture.md).
- D3: the third merge `04d6516` takes upstream the same provisional way as the first two, so that the fork does not fall further behind while the decision is open. It does not decide D3 or any other row. Its moved expectations are listed in [architecture.md](architecture.md#expectations-that-moved-with-the-third-upstream-merge).
- D2, after the third merge: upstream's `a242a3e` and `2fb3173` now reject `--domain` with `--stack` and `--domain` with `--design-system` themselves, with exit status 2. Where the fork's C08 and upstream disagreed, on the wording of the two messages, the merge keeps upstream's. What remains of C08 as the fork's own change is the `ValueError` that `search()` raises for an unknown domain. D2 is still open for it and for the other proposals.
- D12: the cleanup converted the links in the plan documents under `docs/`. It left the milestone folder as it was and put a status note on three of its records.
- D10: the documentation errors inherited from upstream were not touched by the cleanup. They stay until this decision is made.
- D13, 2026-12-24: one more generic fix exists in the fork. The third upstream merge brought a regression from upstream's `dcb7d30`: in the `design-system` sub-skill, `search("bar-chart")` found no chart results, because `detect_domain()` in `slide_search_core.py` kept a hyphenated query as one word. The owner chose to fix it in the fork: a hyphenated word now also counts as each of its parts. The file therefore differs from upstream's, and the next upstream merge will meet that difference. The fix is a candidate for an upstream pull request under this decision, which is still pending.
