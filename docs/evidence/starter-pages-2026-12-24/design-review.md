# Design review of the template system

Note: this is the report of a separate review session, unchanged. The pictures and folders it names (`sheets/`, `evidence/`,
`haiku/`, `handmade/`, `tools/`) were not kept in the repository, so its picture links do not resolve.

24 December 2026. Reviewed at commit `a2074ee`. Read only: no tracked file was changed.

**The question.** Someone with a small AI model gives a one-line brief and runs one command. Is the page something they would be proud to share with a friend, a teacher or a boss?

## 1. Verdict

**No, not today.** The pages are clean, consistent and safe on a phone, but most look like a tidy wireframe that someone still has to fill in. Four things stand between the person and a page they would share.

1. **There is no such command.** `render_page.py "<brief>"` stops with an error until you also choose one of 201 layouts and an output file. The brief only sets colours and fonts. The text stays the built-in example: a dog walker's landing page is headed "Turn activity into reports".
2. **The installed guide never mentions the templates.** Four Haiku runs used the guide as shipped. All four wrote the page by hand, and one reported that the skill has no page generator.
3. **The most requested pages are the weakest.** `landing` is a card and three lines of text. `dashboard` is three numbers and three rows, with no chart. Their two families score lowest of all 33 (2.2 and 2.1 out of 5).
4. **The template route gave a worse page than no template.** With the draft guide (D6), Haiku found and used the templates. In 3 of 4 pairs its hand-written page was clearly better, and in the fourth (Persian) it suited the brief better, while the template had the finer type. Token use was about the same.

**Where the answer is already close to yes:** the photo pages (`shop-catalog`, `shop-collections`, `property-listing-detail`, `museum-exhibit-guide`), the quiet reading pages (research, library, case study) and the engineering records, once real content is in them.

**The most useful finding.** I gave Haiku a finished, good page and asked it to adapt it to a different brief. Both results were pages I would share. Each took about half a minute and two tool calls. The fastest way to help people is to ship a few excellent finished pages and one command that picks the right one. More templates or more themes would help less.

![Four versions of the dog walking page](sheets/compare-1-landing.jpg)
![Small model from a starter page](sheets/haiku-3.jpg)

## 2. The five changes that help most

| | Change | Why it comes here | Changes the default look? |
|---|---|---|---|
| 1 | **One command from brief to page**, and a short guide section that names it (section 5, S1) | Without it nobody reaches the rest | No |
| 2 | **Eight finished starter pages** for what people ask most, with `landing` and `dashboard` rebuilt from them (S2, S3) | Largest jump in quality I measured | Starters: no. Rebuilding the two templates: yes |
| 3 | **Open the hidden blocks.** Charts, prices, contact and quotes already exist, but no template uses them and `--describe` never lists them (S4) | Most of the code is written | No |
| 4 | **Fix the colour choice** for ordinary briefs (S5) | 19 of 30 everyday briefs matched no subject or the wrong one | Yes |
| 5 | **Fix five shared faults**: form text, phone tables, headline collision, missing header and footer, page title (S6 to S10) | One edit each, many pages | Yes |

## 3. What I did

- Rendered all 201 templates and looked at each at 1280 px. At 390 px I looked at contact sheets of all of them.
- Rendered 71 pages, two or three from every family, in each of the four themes, dark mode, Persian, and Persian with atelier. `sheets/family-*.jpg` shows one page per family in each look.
- Measured structure, tables, numbers, copy and headline gaps in Edge.
- Made six pages by hand for six briefs, with system fonts, one offline file each.
- Ran 11 Haiku agents: 4 with the shipped guide, 4 with the D6 draft, 2 from a starter page and 1 with a half-page guide to the hidden blocks.

**Limits.** One reviewer scored from pictures. Each family got one brief, so its colour score depends partly on that brief. Only Edge on Windows was used, so fonts differ elsewhere. Eleven agent runs show a direction, not a rate. The agents may have had this repository's `CLAUDE.md` in their context, although they were told to ignore it. Print, screen readers and real phones were not tested.

## 4. Scores

1 is poor, 3 is acceptable, 5 is excellent. "Data" is how well numbers, status and tables are shown.

| Family (templates) | First impression | Hierarchy | Type | Colour | Spacing | Data | Sample content | Distinct | Phone | Mean | Keep / improve / rework |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Libraries and museums (6) | 4 | 3 | 5 | 3 | 3 | 2 | 4 | 4 | 4 | **3.6** | 3 / 3 / 0 |
| Commerce (7) | 4 | 3 | 4 | 3 | 3 | 3 | 3 | 4 | 3 | **3.3** | 2 / 4 / 1 |
| Events (7) | 3 | 3 | 4 | 3 | 3 | 2 | 4 | 4 | 4 | **3.3** | 3 / 4 / 0 |
| Research (6) | 4 | 3 | 4 | 3 | 3 | 2 | 4 | 3 | 4 | **3.3** | 3 / 3 / 0 |
| Creative services (6) | 3 | 3 | 5 | 3 | 3 | 2 | 4 | 3 | 4 | **3.3** | 3 / 1 / 2 |
| Education (7) | 3 | 3 | 4 | 4 | 3 | 2 | 3 | 3 | 4 | **3.2** | 2 / 5 / 0 |
| Hospitality (6) | 3 | 3 | 4 | 3 | 3 | 2 | 4 | 3 | 4 | **3.2** | 2 / 4 / 0 |
| Transportation (5) | 3 | 3 | 3 | 3 | 3 | 3 | 4 | 3 | 4 | **3.2** | 3 / 2 / 0 |
| Nonprofits (7) | 3 | 3 | 4 | 2 | 3 | 2 | 4 | 3 | 4 | **3.1** | 2 / 5 / 0 |
| Environment (5) | 3 | 3 | 4 | 3 | 3 | 2 | 4 | 2 | 4 | **3.1** | 2 / 3 / 0 |
| Media and entertainment (6) | 3 | 3 | 4 | 3 | 3 | 2 | 4 | 3 | 3 | **3.1** | 0 / 6 / 0 |
| Publishing (6) | 3 | 3 | 4 | 3 | 3 | 2 | 2 | 3 | 4 | **3.0** | 1 / 4 / 1 |
| Public services (7) | 3 | 3 | 3 | 3 | 3 | 2 | 3 | 3 | 4 | **3.0** | 3 / 4 / 0 |
| Project reporting (6) | 3 | 3 | 4 | 2 | 3 | 2 | 4 | 2 | 4 | **3.0** | 1 / 5 / 0 |
| Release and delivery (7) | 3 | 3 | 4 | 3 | 3 | 2 | 3 | 2 | 3 | **2.9** | 2 / 5 / 0 |
| Careers (6) | 3 | 3 | 3 | 3 | 3 | 2 | 3 | 2 | 4 | **2.9** | 2 / 3 / 1 |
| Property (6) | 3 | 3 | 4 | 3 | 3 | 2 | 2 | 3 | 3 | **2.9** | 1 / 4 / 1 |
| Agent collaboration (6) | 3 | 3 | 3 | 3 | 3 | 2 | 4 | 2 | 3 | **2.9** | 1 / 5 / 0 |
| Engineering workflows (7) | 3 | 4 | 3 | 3 | 3 | 2 | 4 | 2 | 2 | **2.9** | 3 / 4 / 0 |
| Accounts (5) | 3 | 3 | 3 | 2 | 3 | – | 2 | 3 | 4 | **2.9** | 0 / 4 / 1 |
| Community (4) | 3 | 3 | 3 | 2 | 3 | 2 | 2 | 3 | 4 | **2.8** | 0 / 4 / 0 |
| Quality and incidents (6) | 3 | 3 | 3 | 2 | 3 | 2 | 4 | 2 | 3 | **2.8** | 1 / 5 / 0 |
| Risk and dependencies (6) | 3 | 3 | 3 | 3 | 3 | 2 | 4 | 2 | 2 | **2.8** | 0 / 6 / 0 |
| Health and wellness (7) | 2 | 3 | 3 | 2 | 3 | 2 | 2 | 3 | 4 | **2.7** | 2 / 5 / 0 |
| Finance (7) | 3 | 3 | 3 | 3 | 3 | 2 | 2 | 2 | 2 | **2.6** | 1 / 5 / 1 |
| Team communication (7) | 2 | 3 | 3 | 1 | 3 | 2 | 3 | 2 | 4 | **2.6** | 0 / 7 / 0 |
| Delivery dashboards (6) | 3 | 3 | 3 | 2 | 3 | 1 | 4 | 2 | 2 | **2.6** | 0 / 6 / 0 |
| Support (4) | 2 | 3 | 3 | 1 | 3 | 2 | 2 | 3 | 3 | **2.4** | 0 / 3 / 1 |
| Logistics (5) | 3 | 3 | 3 | 2 | 3 | 2 | 2 | 2 | 2 | **2.4** | 1 / 4 / 0 |
| Recreation (5) | 2 | 3 | 3 | 1 | 3 | 2 | 2 | 2 | 4 | **2.4** | 0 / 4 / 1 |
| Manufacturing (6) | 2 | 3 | 3 | 3 | 3 | 2 | 2 | 1 | 2 | **2.3** | 0 / 6 / 0 |
| Product (8) | 2 | 2 | 3 | 2 | 2 | 1 | 2 | 3 | 3 | **2.2** | 0 / 7 / 1 |
| Workspaces (6) | 2 | 2 | 3 | 2 | 2 | 1 | 2 | 2 | 3 | **2.1** | 0 / 4 / 2 |
| **All families** | **2.9** | **3.0** | **3.5** | **2.5** | **2.9** | **2.0** | **3.1** | **2.6** | **3.4** | **2.9** | 44 / 144 / 13 |

What the scores say: typography (3.5) and phone layout (3.4) are the strengths. Data display (2.0) and colour (2.5) pull everything down. The families differ less than their names suggest, because most pages use the same sections, hairlines and two-column grid.

![The best today](evidence/06-the-best-today.jpg)
![The weakest today](evidence/08-weakest-today.jpg)

## 5. Systemic problems, ranked by how many people a fix helps

Paths are under `src/ui-ux-pro-max/scripts/` unless shown otherwise. "Defect" means wrong for anyone. "Judgement" means I think it should change, and others may disagree.

### S1. There is no path from a brief to a page (defect, everyone)

**Seen.** `SKILL.md` and `templates/base/skill-content.md` contain no mention of `render_page` or `render_site`. `--layout` and `--output` are required (`render_page.py:507-522`). `--describe` prints 13,500 characters and lists sample titles, such as "Lesson 2: label a chart", instead of what a template is for (`template_describe.py`, `describe()`). `render_page.py` already holds a one-line `description` for each template, which the text output leaves out.

**Do.**
1. Accept a brief alone: `python scripts/render_page.py "<brief>"`. Choose the page kind from the brief with a small word list, write `page.html`, and print which kind was chosen and the two next best.
2. With no `--content`, also write `page.content.json` next to it, so the next step is to edit that file and run again.
3. Group `--describe` by what people want ("show some numbers", "explain something", "sell or book something"), eight lines first, the other templates behind `--describe --all`.
4. Replace the D6 draft with the text in section 9. **Do not install the present draft as it is.** It sent Haiku to the weakest pages.

### S2. Starting from a finished page beats starting from a schema (everyone)

| Run | Brief | Route | Time | Tool calls | Tokens in total | Result |
|---|---|---|---|---|---|---|
| a1 | Dog walking page | Shipped guide, by hand | 82 s | – | 90 k | Full page. One unreadable button, oversized ticks |
| a2 | Bakery numbers | Shipped guide, by hand | 56 s | – | 86 k | Good, with a line chart |
| a3 | Water cycle, Persian | Shipped guide, by hand | 69 s | 8 | 89 k | Lively, with diagram and quiz |
| a4 | Support report | Shipped guide, by hand | 46 s | 6 | 80 k | Plain and clear, with bars |
| b1 | Dog walking page | D6 draft, `landing` + clay | 72 s | – | 84 k | Half empty, confetti, no price or contact |
| b2 | Bakery numbers | D6 draft, `dashboard` + atelier | 41 s | – | 79 k | Black page, revenue in the "Owner" column, no chart |
| b3 | Water cycle, Persian | D6 draft, `education-lesson` + atelier | 55 s | 9 | 84 k | Elegant, text only |
| b4 | Support report | D6 draft, `dashboard` + atelier | 58 s | 9 | 83 k | Change in the "Status" column, no chart |
| **c1** | Piano lessons page | **From a finished landing page** | **32 s** | **2** | **70 k** | **Shareable** |
| **c2** | School library numbers | **From a finished dashboard** | **34 s** | **2** | **71 k** | **Shareable. Dropped the parts it had no data for** |
| c3 | Bakery numbers | Data folder and hidden blocks | 113 s | 15 | 70 k | Has a chart, but dark, with an empty "No reports yet." table |

Token totals include each agent's start-up context, which I did not measure. Compare the differences, not the totals. A dash means I did not note the number. c1 and c2 were handed the starter, so they test the route and not whether a model finds it.

**Do.** Ship `starters/` with eight finished pages: small business, numbers dashboard, one-page report, explainer, school project, product page, personal page or CV, and invitation. My six pages in `handmade/` can seed the first six, although the explainer exists only in Persian so far. The personal page and the invitation still have to be made. Everything in them is hand-drawn SVG or comes from `template_media/`, so there is no licence question. Each starter opens with a comment that lists what to replace.

**Guard against invented facts.** a1 claimed "insured and fully bonded", b1 "background-checked", and c1 made up prices, areas and a "Most popular" badge. Write unknown facts in starters as `[your price]`, and tell the model to leave brackets it cannot fill and to list them at the end.

![Report](sheets/compare-3-report.jpg)
![First small-model pairs](sheets/haiku-1.jpg)
![Second small-model pairs](sheets/haiku-2.jpg)

### S3. `landing` and `dashboard` cannot hold what people need (defect, most people)

**Seen.** `landing` accepts a title, description, action and features (`palette_specimens.py:328`, `landing_specimen()`). There is no place for a price, phone, area, picture or steps. `dashboard` always prints "Report, Owner, Status" (`palette_specimens.py:112`), so two agents put revenue under "Owner".

**Do.** Add optional fields, which leave today's output byte for byte the same when absent:
- `landing`: `contact`, `prices`, `steps`, `faq`, `image`, `areas`, `footer`.
- `dashboard`: `columns`, a `change` and `period` per metric, `chart`, `notes`. Drop the table when `reports` is empty and another block is present (`palette_specimens.py:118`).

### S4. The good blocks are hidden (most people)

**Seen.** `template_presets.py:17` defines blocks for charts, prices, quotes, contact, images, calls to action and more. **0 of 201 templates use one.** `--describe` does not list them. They need `presentation.presets` in a data folder, and `docs/templates/sites.md:177` is the only description, outside the installed skill. The same `dashboard` with real content and three of these blocks already looks nearly finished:

![Existing blocks](sheets/existing-blocks.jpg)

**Do.**
1. Accept `presets` in the plain `--content` file. The code that reads it is at `render_page.py:178-192`.
2. List the ten most useful blocks in `--describe`, with one line of JSON each.
3. Repair the chart block (`template_preset_chart.py`). Remove "Recorded range: 480 to 1,120. Missing values: 0." (line 114) unless something is missing. Print the value on the highest bar. Put the repeated table inside a closed `<details>`. The bars use the text colour (line 66), so they are nearly white on a dark page; use the primary colour.
4. Add four small forms that the pages need most: a change next to a number, a progress bar, horizontal bars inside a table row, and a before-and-after pair.
5. Fix link targets: `"#details"` for a block with the key `details` fails with "missing page targets", and the message does not say which targets exist.

### S5. Ordinary briefs get the wrong colours (defect, everyone who does not set a colour)

**Seen.** I ran 30 everyday briefs (`scratch/pal.py`):
- **13** matched no subject ("General"), including report, invitation, recipe, sign-in page and travel plan.
- **6** matched a wrong subject: help center → Arcade and Retro Game, yoga timetable → Photography Studio, team update → Construction, physiotherapy → Veterinary Clinic, dog walking and language school → Link-in-Bio Page Builder.
- **5** got red as the main colour. That can suit a restaurant or a football club. A "report for my boss" is pink with red blocks, like an error page.
- **3** came out dark without anyone asking. In the full render 4 of 33 families did too (support, media, agents, quality), and they stay dark in every theme.
- **4** put black text on a mid-tone button. In the data, 66 of 194 palettes use dark text on the primary colour. In 50 of them white would reach 3:1, but in none does it reach 4.5:1.

![Palettes that miss](evidence/04-palettes-that-miss.jpg)

**Cause.** `_select_palette_for_mode()` in `design_system.py` returns the first search hit (`palettes[0]`) when there is no category match, so one shared word decides the colour. Page blocks also use the primary colour for state, so a live incident turns green.

**Do.**
1. When the category is "General", choose from six reviewed neutral palettes by page kind (document, numbers, shop, people, school, event). Do not use `palettes[0]`.
2. Never give a document or dashboard a red primary colour unless the person asked for it or set a brand colour.
3. Use a dark page only when the brief asks for it. A subject may prefer dark, but should not decide it for a budget or a help page.
4. Darken the primary in those 50 palettes until white text reaches 4.5:1. Do not switch the text to white on the colours as they are.
5. Use fixed status colours for notices and incidents, not the primary.
6. Add search words for the briefs above.

### S6. Pages have no beginning and no end (judgement, nearly every page)

**Seen.** By my selector, 1 of 201 pages has site navigation and none has a footer. No page says who made it, when, or how to reach them. The row of small links (`template_library.py:862`) jumps within the page. On cart, checkout and account pages it sits alone at the bottom, and on a phone it can take three or four lines.

**Do.** Add an optional `site` object to content: `name`, `links`, `contact`, `updated`. Render a slim header and footer from it. Show the jump links only on pages with five or more sections, always under the header.

### S7. The pages talk about being a template (defect, 47 pages with forms and 113 with sample words)

**Seen.** All 47 form pages say "Preview form. Use sample information." and their button says "Check sample fields" (`template_library.py:330`, `_form()` at 594). The example value is printed under the field as if it were help ("Taylor Rivera"). The words sample, example or fictional appear 387 times on 113 pages. On 199 of 201 pages the main button only jumps to the next section, with labels like "Review registration fields".

![Form text](evidence/03-form-placeholder-text.jpg)

**Do.** Put the example in `placeholder` and print a hint only when there is a real one. Give each form a real button ("Create account", "Request a viewing"). Keep it honest after the click: "Nothing was sent. Connect this form before you publish it." Rewrite the samples in `template_catalog_*.py` as if the business were real, and name it once in the footer as an example.

### S8. Tables hide columns on phones although they fit (defect, 65 pages)

**Seen.** At 390 px, 65 of the 125 pages with a table cut off a column, and on 62 the table would have fitted. In 7 a whole column is off screen, such as "Next owner". "Scroll sideways if some columns are out of view." shows on 124 pages, needed or not, and on 29 pages at desktop width, where only one hides anything.

**Cause.** Forced widths: `template_library.py:219` (24rem), `template_redesign_workspaces.py:272` (28rem) and `:516` (32rem), `palette_specimens.py:74`, `template_preset_table.py:29`. The hint is always printed (`template_library.py:587`).

**Do, tested on rendered copies.** Remove the forced width, set `overflow-wrap: normal` in cells, and use `.45rem` side padding below 33rem. **Clipped pages went from 66 to 3**, with no page overflow. The median table keeps its height; the tallest grows by 78%. (This count says 66 and not 65 because it also catches one column cut by a pixel or two.) The three left are `archive-finding-aid`, `dev-report-evidence-index` and `delivery-risk-register`. Show the hint only when a table really scrolls.

![Phone tables](evidence/02-phone-tables.jpg)

### S9. Numbers and states are shown as plain text (judgement, about 50 pages)

**Seen.** 199 of 201 pages contain no SVG, so no chart and no icon. Budgets, cash flow, energy, throughput and campaign progress ($3,400 of $5,000) are words in a table. Blocked, Ready and Passed look the same. On 21 pages number columns are left-aligned, and finance pages right-align only the last one (`template_redesign_workspaces.py:530`).

**Do.** Add typed cells to table rows: `{"state": "good|warn|bad|neutral", "text": "Blocked"}` as a chip with an icon, and right alignment for number and money values. `_TYPED_COLUMNS` (`template_library.py:315`) already does something similar for other sections. Give these eleven pages a chart from S4: `finance-budget-review`, `finance-cash-flow`, `finance-grant-spend`, `nonprofit-campaign`, `nonprofit-impact-report`, `environment-energy-inventory`, `environment-watershed-report`, `dev-report-effort-budget`, `dev-dashboard-delivery-forecast`, `dev-dashboard-sprint-health`, `manufacturing-capacity-brief`.

### S10. The headline runs into the text on `landing` and `content` (defect, two popular pages)

**Seen.** The gap between headline and text is 0 px, and the letters overlap by 13 px. Persian is worse. **Cause:** `template_fieldwork_public.py:185` sets a large size with no margin. **Do, tested on `landing`:** `line-height: 1.06; margin-block-end: .3em` gives a 26 px gap. `content` also shows "Group 1 / Group 2" links to readers (`palette_specimens.py:505`); drop them.

![Headline](evidence/01-landing-headline-collision.jpg)

### S11. The page title is wrong in tabs and shared links (defect, every single page)

**Seen.** `<title>` reads "A DOG WALKING SERVICE IN LEEDS design system preview". A page made from a data folder has the same ending. One agent had to repair it with `sed`. **Cause:** `design_system.py:879` puts the brief in capitals, and `preview.py:478` adds the suffix. **Do:** use the content title. Add a `description` and Open Graph title, so a shared link looks right.

### S12. Pages about visual things show nothing (judgement, about 30 pages)

**Seen.** Only 5 pages have images. A portfolio, a game shelf, a podcast, homes for rent, a lodge and a campground "map" have none. **Do.** Draw what can be drawn offline: initials for people, a pattern cover for works and episodes, a simple plan for places. Where a photo is needed, show a labelled slot ("Add a photo of the room") so the gap is clear. An icon set must be MIT or Apache-2.0 (Phosphor, Heroicons and Tabler state MIT; check before use).

### S13. Persian pages are English inside (defect, Persian and other right-to-left users)

**Seen.** Of 71 pages rendered in Persian, only `landing`, `dashboard` and `content` have Persian example text. The others translate a few interface labels at most. A Persian brief for a lesson gives "Lesson 2: label a chart", right-aligned, with "weeks 12" and "to 20:00 15:00" turned around. In search, `--rtl` is refused together with `--design-system`, and the fonts it suggested for a Persian brief have no Persian letters.

**Do.** Give untranslated example text its own `dir="ltr"`. Write Persian content for the eight starters. Put a Persian system stack (Vazirmatn, Segoe UI, Tahoma) in the design system when the language is `fa`, as the code already does for Chinese (`_CHINESE_TYPOGRAPHY`).

![Persian](evidence/05-persian-brief-english-page.jpg)

### S14. Themes change the skin, not the page (judgement, theme users)

![Themes](evidence/07-themes-same-page.jpg)

- **All four** replace the brief's colours, so a clinic and a warehouse look the same. Emptiness, missing charts and missing footers stay.
- **atelier** is the most refined and the only one I would offer first. Its buttons and links are 13 px capitals, which is small.
- **clay** puts confetti, stars and a cactus on nearly every page, including sign-in, cart and rollout runbook.
- **intaglio** puts a laurel wreath around nearly every second-level heading. One per page is elegant; eight are noise.
- **prism** puts the same three blobs in the same places, with a pink one behind the text.

**Do.** Let the brief's accent colour through. Place each decoration once per page. Give each theme a list of families where its decoration set stays off (accounts, checkout, quality, engineering). Set atelier's small capitals at 14 px or more.

## 6. My six pages against the templates

Pages: `handmade/*.html`. Pictures: `sheets/compare-*.jpg` and `sheets/handmade-mobile.jpg`.

![Dashboard](sheets/compare-2-dashboard.jpg)
![Shop, school, Persian](sheets/compare-456.jpg)

| Brief | What makes the hand-made page better | Can a template carry it? |
|---|---|---|
| Dog walking page | A headline about the reader's problem; a drawing; prices in view; contact and areas at the end; full-width colour bands that give rhythm | Yes, all but the drawing, which can be a slot |
| Bakery numbers | The finding is the headline ("$4,860, up 8%"); every number has a change; one chart with one highlighted bar; three suggested actions | Yes |
| Support report | The conclusion is the title; before-and-after bars; a decision box; a note where a comparison is missing | Yes |
| Shop page | Price and Add to basket next to the photo; delivery and returns under the button; related products; a buy bar on phones | Yes, with the photos already in `template_media/` |
| School project | A question as the title and the answer straight after; numbered steps; labelled lines; a drawing | Yes |
| Water cycle, Persian | A labelled scene that explains the idea; Persian numerals; larger text and line height | The layout yes, the scene per topic |

**Seven qualities a template can hold for everyone:** the main finding or offer as the headline; one strong colour used in large areas instead of a tint everywhere; a change or comparison with each number; a visual in the first screen; three to five real rows per section; one real action, repeated at the end; a footer with name and contact.

**Faults in my own pages**, so nobody copies them blindly: on a phone, chart labels shrink with the drawing (the dashboard's are too small), and the school chart and the Persian scene need sideways scrolling. Put chart labels in HTML. They are light mode only.

## 7. Steps that need more knowledge than a small model has

| Step | What happened | Fix |
|---|---|---|
| Find the templates | None of the 4 agents with the shipped guide did | S1 |
| Choose one of 201 | The list shows sample titles; b4 looked for a report layout, found none that fitted and used `dashboard` | Group by need |
| Give a brief and `--layout` and `--output` | First command failed for b1 | Make them optional |
| Learn the content fields | Only `--example KEY` shows them, and it cannot be combined with `--layout` | Write the content file next to the page |
| Pass `--content` | Help says "UTF-8 JSON values"; inline JSON fails with "Errno 22" | Say "path to a JSON file", and say so in the error |
| Read more | The draft points to `docs/templates/*.md`, which is not in the installed skill | Keep the guide self-contained |
| Trust the design system | It proposed a logo carousel and "Contact Sales" for a dog walker and for a child's water cycle page | S5, and page kinds |
| Save its output | `--output-dir` needs `--persist` or `--preview` | Imply `--preview` |
| Print Persian on Windows | `UnicodeEncodeError` in the agent's own check | Set UTF-8 output; mention `PYTHONIOENCODING` |

## 8. What is missing, ranked

**Pages people ask an AI for** (no template today unless noted):
1. Numbers on one page, with charts (`dashboard` has none)
2. One-page report that leads with the conclusion (the report templates are for software teams)
3. Explain a concept (`education-lesson` is close, without a figure)
4. Small local business: prices, hours, area, contact
5. School or science project
6. Personal page and CV
7. Invitation or party page
8. Comparison that helps decide (`product-compare` has two options and two rows)
9. Travel plan (`stay-trip-itinerary` is good; make it easy to find)
10. Recipe
11. Printable invoice (`finance-invoice-record` is a record, not an invoice)
12. Quiz or flash cards
13. Timeline or history
14. Slide-like page
15. Link page

**Charts and number forms:** change next to a number, progress bar, horizontal bars, before-and-after pair, share bar, small trend line. Line and column exist but are hidden. Leave out maps, gauges and 3D.

**Parts and states:** page header and footer, status chip, initials avatar, icon set, photo slot, contact block with hours, call to action at the end, note box, figure with caption, print layout.

**In the flow:** choosing a page from a brief, a content file next to the page, a list of facts still to confirm, and a clear message when a field is unknown.

## 9. Text to install instead of the D6 draft

It describes the command from S1 and the starters from S2, so install it only after both exist.

> ## Make a page to share
>
> For a page someone wants to open, send or print, start from a finished page. Do not write one from nothing.
>
> 1. Run `python scripts/render_page.py "<what the person asked for>"`. It picks a page, writes `page.html` and `page.content.json`, and names two other choices.
> 2. Edit `page.content.json`: put the main point in `title`, then replace every example. Keep `[brackets]` for facts you do not know.
> 3. Run the command again with `--content page.content.json --force`.
> 4. Tell the person which facts are still in brackets.
>
> Choose the page yourself with `--layout`: `business`, `numbers`, `report`, `explainer`, `project`, `product`, `person`, `invitation`. Add a chart with `"chart": {"title": "...", "kind": "bar", "points": [["Mon", 480], ["Tue", 520]]}`. For Persian or Arabic add `--language fa` or `--language ar`.

## 10. For the owner to decide

**These change the default look without any flag**, so they need the owner's yes and new baselines. My order:

1. S7, form text and sample wording
2. S8, phone tables (tested)
3. S10 and S11, headline gap and page title (gap tested on `landing`)
4. S5, colour choice, including the 50 palettes
5. S3, new default examples for `landing` and `dashboard`
6. S9, chips, number alignment and charts on eleven pages
7. S6, header and footer in the examples
8. S12, drawn covers, initials and photo slots
9. The 13 reworks and the layout faults in the table below

**These change nothing by default** and can start once planned: S1, S2, the optional fields in S3, S4, Persian starters, theme fixes (these change only themed pages).

**Open decisions, my view:**
- **D6 (guide): yes, but not with the present draft.** Use section 9 after S1 and S2.
- **D16 (embed fonts): keep "no" for now.** My six pages use only system fonts, and type is already the strongest score. Look at Persian again on phones.
- **D17 (theme as default): no.** A theme hides the thin pages and makes every subject look the same. Fix the pages first.

## 11. Leave these alone

- Heading typography and the serif pairings on museum, library, research, creative and commerce pages
- The five photo pages' use of images (`shop-product` needs its layout rebuilt around them)
- One column on phones, with no page overflow at either width
- 16 px body text, comfortable buttons and fields, visible focus
- `product-delivery-catalog`
- `event-conference-agenda`, `transit-route-timetable`, `publish-case-study`, `research-dataset`, `archive-finding-aid`
- The example content of the engineering, delivery and agent families, which reads like real work
- Offline output with no external requests, and themes that are still by default

## 12. Verdict for every template

44 keep, 144 improve, 13 rework. "Keep" means keep the composition; the shared fixes still apply.

Measured column: **T** a table column is cut off at 390 px, **T!** a whole column is off screen, **N** a number column is left-aligned, **F** has the form text from S7, **S5** has the words sample, example or fictional 5 times (shown from 3).

**Release and delivery**

| Template | Verdict | First change, or why it stays | Measured |
|---|---|---|---|
| `product-delivery-catalog` | Keep | Strongest report page. Leave it. |  |
| `delivery-release-readiness` | Improve | Show gate state as chips; the decision box should come first. | S3 |
| `delivery-rollout-runbook` | Improve | Rollout stages deserve a drawn track, not a grey box. |  |
| `delivery-rollback-decision` | Improve | The solid block is good; the rest is hairline lists. | S6 |
| `delivery-receipt` | Keep | Clear summary and items. Fits its purpose. |  |
| `delivery-change-calendar` | Improve | A calendar with no calendar. Draw the week. |  |
| `delivery-product-acceptance` | Improve | Accepted and Needs work look the same. Add chips. |  |

**Workspaces**

| Template | Verdict | First change, or why it stays | Measured |
|---|---|---|---|
| `dashboard` | **Rework** | Three numbers and three rows. Needs a chart, changes, chips and free column names. | T |
| `work-project-overview` | Improve | Black text and a black button on indigo. Add a milestone track. |  |
| `work-issue-triage` | **Rework** | Two rows and a side box; no priority or status signal. | T |
| `work-team-directory` | Improve | Teams without people. Add initials and names. |  |
| `work-release-plan` | Improve | Good three-step schedule, thin below it. |  |
| `work-meeting-notes` | Improve | Decisions should lead, larger than the meeting details. | T |

**Product**

| Template | Verdict | First change, or why it stays | Measured |
|---|---|---|---|
| `landing` | **Rework** | Hero card and three text lines. No prices, contact, picture or footer; the headline runs into the text. |  |
| `product-launch` | Improve | The best product hero; add a picture and one real call to action. |  |
| `product-feature` | Improve | Shows no feature. Needs a picture or drawn screen. |  |
| `product-pricing` | Improve | No recommended plan, no button per plan, words instead of ticks. | T S4 |
| `product-compare` | Improve | Two options, two rows. Add ticks, a verdict line and more rows. | T |
| `product-onboarding` | Improve | A checklist that cannot be ticked. Show progress. |  |
| `product-integrations` | Improve | Integrations without marks or names. | F S3 |
| `product-demo` | Improve | Solid form layout; fix the form text. | F S6 |

**Publishing**

| Template | Verdict | First change, or why it stays | Measured |
|---|---|---|---|
| `content` | Improve | "Group 1 / Group 2" links, and the headline touches the lead. |  |
| `publish-newsroom` | Improve | Good type, no dates on the news. |  |
| `publish-documentation` | Improve | Side nav works. Needs a code or note block. |  |
| `publish-case-study` | Keep | Quote, numbers and story in the right order. |  |
| `publish-changelog` | Improve | Add version tags and Added/Fixed chips. | T |
| `publish-portfolio` | **Rework** | A portfolio with no pictures. |  |

**Commerce**

| Template | Verdict | First change, or why it stays | Measured |
|---|---|---|---|
| `shop-catalog` | Keep | Real photos, clear prices. |  |
| `shop-product` | **Rework** | No buy button; the price sits in the specifications; visible radio buttons and checkboxes drive the photos. |  |
| `shop-cart` | Improve | No checkout button and no thumbnails. | N |
| `shop-checkout` | Improve | The order summary is fine; the button says "Check sample fields". | F S4 |
| `shop-order-status` | Improve | Draw the delivery steps as a track. |  |
| `shop-returns` | Improve | Clear; fix the form text. | F |
| `shop-collections` | Keep | Large photos carry the page. |  |

**Accounts**

| Template | Verdict | First change, or why it stays | Measured |
|---|---|---|---|
| `account-sign-in` | Improve | Two headings say the same thing; black text on teal. | F S5 |
| `account-sign-up` | Improve | Good split layout; fix the form text and button. | F S4 |
| `account-recovery` | Improve | Heading and columns do not line up. | F S3 |
| `account-settings` | **Rework** | Empty right half, three fields, no toggles or groups. | F S3 |
| `account-team-invite` | Improve | "Invitation note" outranks the members list. Show role chips. | F S3 |

**Support**

| Template | Verdict | First change, or why it stays | Measured |
|---|---|---|---|
| `support-help-center` | **Rework** | The search box is a "preview" at the bottom. It must lead the page. | F S4 |
| `support-ticket` | Improve | Good split; the palette is alarming. | F S4 |
| `support-system-status` | Improve | Red banner although one service is only degraded. Use status colours. | T |
| `support-return-guide` | Improve | Fine structure, empty right side. |  |

**Community**

| Template | Verdict | First change, or why it stays | Measured |
|---|---|---|---|
| `community-event-detail` | Improve | Date and place should be the largest facts. | F S5 |
| `community-forum-index` | Improve | Threads need author, replies and time. | T N |
| `community-volunteer` | Improve | Roles and form are clear; too much space between them. | F S3 |
| `community-member-profile` | Improve | A profile without a face or initials. |  |

**Education**

| Template | Verdict | First change, or why it stays | Measured |
|---|---|---|---|
| `education-program-finder` | Improve | Finder without filters or levels; good table. | T |
| `education-course-detail` | Keep | Syllabus, facts and quote work together. |  |
| `education-lesson` | Improve | Best base for an explainer. Needs a figure slot; the lesson is about charts and shows none. |  |
| `education-cohort-calendar` | Improve | Draw the week; the table alone is dry. | T |
| `education-assignment` | Improve | Fine; fix the form text. | F |
| `education-progress-record` | Improve | "3 of 4 lessons" with no progress bar. | T |
| `education-research-guide` | Keep | Calm reading page with a useful side nav. |  |

**Careers**

| Template | Verdict | First change, or why it stays | Measured |
|---|---|---|---|
| `careers-job-board` | Improve | Roles should link and show type chips. | T |
| `careers-job-detail` | Keep | Complete and well ordered. | F S3 |
| `careers-application` | Improve | Good form page; fix the form text. | F S6 |
| `careers-interview-prep` | Keep | The agenda is easy to follow. |  |
| `careers-recruiting-pipeline` | **Rework** | A pipeline with no stages. "Next owner" is off screen on a phone. | T! |
| `careers-internship-program` | Improve | Good content; the centred hero does not match the rest. |  |

**Public services**

| Template | Verdict | First change, or why it stays | Measured |
|---|---|---|---|
| `public-service-finder` | Improve | Tasks work; add icons and a search box. |  |
| `public-permit-application` | Improve | Clear; the estimate box is good. Fix the form text. | F S5 |
| `public-transit-status` | Improve | Notices need severity chips. | T N |
| `public-library-membership` | Keep | Friendly and complete. |  |
| `public-town-hall` | Keep | Agenda, reading and comment form fit well. | F |
| `public-roadwork-notice` | Keep | The notice leads, dates follow. | T |
| `public-recreation-registration` | Improve | Two tasks compete: choose an activity, then register. | F S3 |

**Events**

| Template | Verdict | First change, or why it stays | Measured |
|---|---|---|---|
| `event-conference-agenda` | Keep | The best schedule in the set. |  |
| `event-workshop-registration` | Keep | Facts and form side by side. | F S3 |
| `event-festival-lineup` | Keep | Distinct dark hero, clear set times. | T |
| `event-venue-guide` | Improve | A way-finding page with no map or floor sketch. | T |
| `event-speaker-directory` | Improve | Speakers without portraits or initials. |  |
| `event-webinar` | Improve | Date and time are buried under the hero. | F S4 |
| `event-waitlist` | Improve | Narrow form, wide empty sides. | F S3 |

**Hospitality**

| Template | Verdict | First change, or why it stays | Measured |
|---|---|---|---|
| `stay-retreat-home` | Improve | Lovely type; a lodge with no picture. |  |
| `stay-room-detail` | Improve | A room with no picture; a price is missing. | T |
| `stay-dining-menu` | Improve | Prices sit in a table far from the dishes. Join them. | T N |
| `stay-reservation-request` | Improve | Good estimate box; fix the form text. | F S7 |
| `stay-guest-guide` | Keep | Side nav and short answers work. |  |
| `stay-trip-itinerary` | Keep | Clear days and stops. | T N |

**Nonprofits**

| Template | Verdict | First change, or why it stays | Measured |
|---|---|---|---|
| `nonprofit-campaign` | Improve | $3,400 of $5,000 with no progress bar. No donate button near it. |  |
| `nonprofit-donation` | Improve | Offer amounts to pick; fix the form text. | F S8 |
| `nonprofit-volunteer-match` | Improve | Roles need dates and places. | F S3 |
| `nonprofit-impact-report` | Improve | Good numbers and quote; the table wants bars. | N |
| `nonprofit-membership` | Keep | Options and form are clear. | F S3 |
| `nonprofit-resource-directory` | Keep | Topics, hours and visits are easy to scan. | T |
| `nonprofit-partners` | Improve | Three boxes and quotes; partners have no names or marks. |  |

**Finance**

| Template | Verdict | First change, or why it stays | Measured |
|---|---|---|---|
| `finance-budget-review` | **Rework** | Budget against actual without a bar or a difference; "Recorded" is cut off on a phone. | T N S3 |
| `finance-invoice-record` | Improve | Cannot be sent as an invoice: no parties, tax, total block or print layout. |  |
| `finance-expense-claim` | Improve | Fine form; fix the form text. | F S9 |
| `finance-cash-flow` | Improve | Four weeks in and out ask for paired bars. | T N |
| `finance-statement-reconcile` | Improve | Matched and Pending need chips; align the numbers. | T N |
| `finance-service-estimates` | Keep | Three estimates compare well. | T |
| `finance-grant-spend` | Improve | Show spent against budget as a bar. | T N S4 |

**Health and wellness**

| Template | Verdict | First change, or why it stays | Measured |
|---|---|---|---|
| `wellness-class-timetable` | Improve | Good table; the grey palette drains it. |  |
| `wellness-visit-planning` | Improve | Step numbers hang between the columns. |  |
| `wellness-session-request` | Improve | The word sample appears 12 times. | F S12 |
| `wellness-access-directory` | Keep | Useful facts, easy to find. |  |
| `wellness-habit-journal` | Improve | A habit journal with no streak or week view. | F S7 |
| `wellness-center-programs` | Keep | Programs, times and quote fit well. |  |
| `wellness-space-guide` | Improve | Rooms with no picture or plan. |  |

**Property**

| Template | Verdict | First change, or why it stays | Measured |
|---|---|---|---|
| `property-listing-browser` | **Rework** | Homes with no photo and no price. | S3 |
| `property-listing-detail` | Keep | The best page in the set. | S3 |
| `property-viewing-request` | Improve | Clear; fix the form text. | F S9 |
| `property-maintenance-portal` | Improve | Request status needs chips; sample words 11 times. | T F S11 |
| `property-move-in-guide` | Improve | Steps are squeezed into half of the panel. |  |
| `property-building-overview` | Improve | Fine; the two numbers say little. |  |

**Research**

| Template | Verdict | First change, or why it stays | Measured |
|---|---|---|---|
| `research-paper` | Improve | Good reading page; the results want a figure. | N |
| `research-dataset` | Keep | The data dictionary is the right lead. |  |
| `research-method-protocol` | Keep | Clear procedure. | S3 |
| `research-lab-profile` | Improve | A group with no people. |  |
| `research-review-intake` | Improve | Fine; fix the form text. | F |
| `research-field-log` | Keep | Reads like a real log. |  |

**Libraries and museums**

| Template | Verdict | First change, or why it stays | Measured |
|---|---|---|---|
| `library-catalog-record` | Keep | Quiet and exact. |  |
| `museum-exhibit-guide` | Keep | Photos and serif type. A model for the rest. |  |
| `archive-finding-aid` | Keep | Good use of a nested panel. |  |
| `archive-reading-room-booking` | Improve | Good; fix the form text. | F |
| `museum-conservation-case` | Improve | An object report with no picture of the object. |  |
| `archive-digitization-guide` | Improve | Good steps; add one figure. |  |

**Environment**

| Template | Verdict | First change, or why it stays | Measured |
|---|---|---|---|
| `environment-watershed-report` | Improve | Readings want a small chart per site. |  |
| `environment-restoration-plan` | Keep | Clear plan with roles and dates. |  |
| `environment-energy-inventory` | Improve | 680, 440 and 120 kWh in plain text. Use bars. | N |
| `environment-habitat-observations` | Improve | Add a count per sighting and a picture slot. |  |
| `environment-compost-guide` | Keep | Useful and well ordered. |  |

**Media and entertainment**

| Template | Verdict | First change, or why it stays | Measured |
|---|---|---|---|
| `media-screening-guide` | Improve | Strong hero; the films need still images. | T |
| `media-podcast-episode` | Improve | No cover and no player. | F S3 |
| `media-release-calendar` | Improve | Draw the dates; the table alone is flat. | T |
| `media-watchlist` | Improve | Status words need chips; no covers. | T |
| `media-broadcast-guide` | Improve | The coverage panel is good; the rest is plain. | T |
| `media-game-discovery` | Improve | Games with no pictures. |  |

**Creative services**

| Template | Verdict | First change, or why it stays | Measured |
|---|---|---|---|
| `creative-portfolio` | **Rework** | Beautiful type, no work shown. |  |
| `creative-case-study` | Improve | Needs one large image; the quote column is too narrow. |  |
| `creative-studio-services` | Keep | Services, scopes and prices are clear. | F S5 |
| `creative-project-inquiry` | Keep | Good form page once the form text is fixed. | F S3 |
| `creative-asset-brief` | Keep | Practical, well ordered. | T |
| `creative-exhibition-archive` | **Rework** | An exhibition archive with no pieces to look at. | T |

**Transportation**

| Template | Verdict | First change, or why it stays | Measured |
|---|---|---|---|
| `transit-route-timetable` | Keep | The best table in the set. |  |
| `transit-service-advisory` | Keep | The notice cannot be missed. | N |
| `transit-trip-plan` | Improve | Draw the trip as a line with stops. | F S6 |
| `transit-station-guide` | Improve | A station guide with no plan. | N |
| `transit-fares-pass` | Keep | Prices and coverage are clear. |  |

**Manufacturing**

| Template | Verdict | First change, or why it stays | Measured |
|---|---|---|---|
| `manufacturing-shift-handover` | Improve | Good lead block; output against target is missing. | T S5 |
| `manufacturing-tool-service` | Improve | Due dates need a late or soon signal. | T F S6 |
| `manufacturing-quality-review` | Improve | Pass and review need chips. | T S9 |
| `manufacturing-material-kit` | Improve | Short and ready look alike; align the counts. | T N S4 |
| `manufacturing-changeover` | Improve | A sequence with no durations or timeline. | T S8 |
| `manufacturing-capacity-brief` | Improve | Supplier capacity wants bars against the need. | T N S4 |

**Logistics**

| Template | Verdict | First change, or why it stays | Measured |
|---|---|---|---|
| `logistics-dispatch-board` | Improve | Runs need status chips; good lead block. | T S3 |
| `logistics-shipment-trace` | Keep | The movement history leads. | T S4 |
| `logistics-inbound-appointments` | Improve | Wide empty fields; fix the form text. | F S7 |
| `logistics-inventory-count` | Improve | "Review state" is off screen on a phone; show the difference. | T! N F S6 |
| `logistics-delivery-exception` | Improve | Attempts are clear; the cause should lead. | F S8 |

**Recreation**

| Template | Verdict | First change, or why it stays | Measured |
|---|---|---|---|
| `recreation-park-guide` | Improve | Danger red for a park; no map. | N |
| `recreation-pool-sessions` | Improve | Good timetable, wrong colour. |  |
| `recreation-sports-facility` | Improve | Fine content, wrong colour. |  |
| `recreation-equipment-reserve` | Improve | Sample words 11 times; no pictures of the kit. | F S11 |
| `recreation-campground-map` | **Rework** | Named a map, has no map. |  |

**Team communication**

| Template | Verdict | First change, or why it stays | Measured |
|---|---|---|---|
| `team-developer-owner-update` | Improve | Good summary; the colour reads as an alarm. |  |
| `team-product-decision-request` | Improve | The recommendation should lead the page. |  |
| `team-implementation-handoff` | Improve | Solid content; colour. | S4 |
| `team-scope-clarification` | Improve | Solid content; fix the form text. | F S4 |
| `team-stakeholder-signoff` | Improve | The verdict should lead; fix the form text. | F S4 |
| `team-owner-weekly-digest` | Improve | Best of the family; the owner question is a good touch. |  |
| `team-decision-meeting-followup` | Improve | Decisions lead well; colour. |  |

**Agent collaboration**

| Template | Verdict | First change, or why it stays | Measured |
|---|---|---|---|
| `agent-task-brief` | Keep | The contract and stop condition lead. |  |
| `agent-progress-checkpoint` | Improve | Confirmed and awaiting need chips. |  |
| `agent-to-developer-handoff` | Improve | Good; dark by default without being asked. |  |
| `agent-patch-review-request` | Improve | Fix the form text; the diff summary is missing. | F S4 |
| `agent-independent-review-findings` | Improve | Severity needs chips. |  |
| `agent-owner-escalation` | Improve | The decision leads well; fix the form text. | F S3 |

**Delivery dashboards**

| Template | Verdict | First change, or why it stays | Measured |
|---|---|---|---|
| `dev-dashboard-sprint-health` | Improve | Good numbers row, no burndown or progress bar. | T |
| `dev-dashboard-release-train` | Improve | Windows want a drawn track. | T |
| `dev-dashboard-review-flow` | Improve | Waiting times want bars; "Next owner" is off screen on a phone. | T! N |
| `dev-dashboard-delivery-forecast` | Improve | Weekly throughput with no chart. | T N |
| `dev-dashboard-workstream-health` | Improve | On track and at risk look the same. | T |
| `dev-dashboard-service-ownership` | Improve | Fine; mark the gap in the table itself. | T |

**Project reporting**

| Template | Verdict | First change, or why it stays | Measured |
|---|---|---|---|
| `dev-report-owner-weekly` | Keep | The decision block is the right idea. |  |
| `dev-report-scope-change` | Improve | Show days before and after as a bar pair. |  |
| `dev-report-evidence-index` | Improve | Reviewed and missing need chips; "Owner" is off screen on a phone. | T! |
| `dev-report-cycle-retro` | Improve | The quote lead is good; numbers are plain. |  |
| `dev-report-effort-budget` | Improve | Planned, recorded and forecast want bars. | N |
| `dev-report-backlog-reconciliation` | Improve | Three times the number 1 is not a finding. |  |

**Engineering workflows**

| Template | Verdict | First change, or why it stays | Measured |
|---|---|---|---|
| `engineering-implementation-brief` | Keep | Goal, scope and slices in the right order. | T |
| `engineering-architecture-decision` | Keep | Reads like a real record. | T |
| `engineering-code-review` | Keep | Blocking feedback stands out. | T |
| `engineering-codebase-onboarding` | Improve | Add a drawn module map. | T |
| `engineering-debt-register` | Improve | "Priority" and "Owner" are off screen on a phone. | T! |
| `engineering-migration-runbook` | Improve | Long; checkpoints should be tickable. | T S3 |
| `engineering-ci-triage` | Improve | The failing step should be marked in the sequence. | T |

**Quality and incidents**

| Template | Verdict | First change, or why it stays | Measured |
|---|---|---|---|
| `quality-test-plan` | Improve | Good matrix; dark by default without being asked. | T |
| `quality-regression-evidence` | Improve | Before and after belong side by side. |  |
| `quality-defect-report` | Improve | Expected and actual should be the largest pair. | F S7 |
| `quality-incident-timeline` | Keep | Right layout; a live incident must not be green. | S3 |
| `quality-post-incident-review` | Improve | Black text on green; add a drawn timeline. | T |
| `quality-release-gate` | Improve | Passed and pending need chips. | T |

**Risk and dependencies**

| Template | Verdict | First change, or why it stays | Measured |
|---|---|---|---|
| `delivery-risk-register` | Improve | Likelihood and impact need a signal; "Next check" is off screen on a phone. | T! S3 |
| `delivery-mitigation-plan` | Improve | Fine; narrow boxes break the text. | T S4 |
| `delivery-dependency-board` | Improve | "State" is off screen on a phone. Add chips. | T! S6 |
| `delivery-dependency-escalation` | Improve | The decision leads well. | T S4 |
| `delivery-scope-impact` | Improve | The narrow first box breaks its text. | T |
| `delivery-milestone-contingency` | Improve | Triggers want a track with dates. | T |

## 13. Files

- `sheets/overview-0..9.jpg`: every template at 1280 px, 21 per sheet
- `sheets/mob-00..12.jpg`: every template at 390 px
- `sheets/family-*.jpg`: one page per family in each theme, dark, Persian, and Persian with atelier
- `sheets/compare-*.jpg`, `sheets/haiku-*.jpg`, `sheets/existing-blocks.jpg`
- `evidence/`: one picture per defect
- `handmade/`: my six pages and the scripts that build them
- `haiku/`: the pages the small model made
