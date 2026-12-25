# Design review of the starter pages, 2026-12-24

Question: someone gives one sentence and gets a page. Would they be proud to share it?

A separate review session looked at the example pages four times and never changed a file. It scored the English page of each kind
from 1 (poor) to 5 (excellent) in nine columns, on screens of 1280 and 390 px, and printed the pages. Between the looks its
findings were repaired. This is the summary; the full reports and their pictures were not kept in the repository.

## Scores

| Look | What was scored | Mean |
| --- | --- | --- |
| The 201 library templates, for comparison ([design-review.md](design-review.md)) | 33 families | 2.9 |
| First | 16 kinds | 3.78 |
| Second | 18 kinds; with the 5 variants | 3.84; 3.80 |
| Third | 18 kinds; with the 5 variants | 3.87; 3.87 |
| Fourth, after seven kinds got new forms or details | those seven; all 18; with the 5 variants | 3.97; 3.94; 3.93 |

The scores of the last look, with the third look for the kinds it did not see again:

| Kind | Mean | Kind | Mean | Kind | Mean |
| --- | --- | --- | --- | --- | --- |
| `recipe` | 4.1 | `memorial` | 4.0 | `plan` | 3.9 |
| `report` | 4.1 | `explainer` | 4.0 | `invoice` | 3.9 |
| `invitation` | 4.1 | `menu` | 4.0 | `numbers` | 3.9 |
| `quiz` | 4.1 | `notice` | 3.9 | `product` | 3.9 |
| `trip` | 4.1 | `compare` | 3.9 | `person` | 3.7 |
| | | `project` | 3.9 | `business` | 3.7 |
| | | `links` | 3.9 | | |

The strongest columns in the third look were Phone (4.3), Hierarchy and Type (4.0 each). The weakest were Distinct (3.3), because many
kinds open on the same first screen, and Data (3.5).

## What the looks found, and what was done

| Look | The findings that mattered most | Done |
| --- | --- | --- |
| First | "Funeral service for my father" gave smiling people and "Book a free first visit". A page with a dead button was called ready. A dark page printed unreadably. Small numbers were shown as 0 | A `memorial` kind in calm colours, a check of every link, print rules, numbers with as many places as they need |
| Second | Example words of other subjects; pages for a place, lessons and a lost pet below the average; `person` pale; a language guessed wrongly without a word | Variants with their own words, a strong band and side column for `person`; the language is always named with the way to change it |
| Third | Five kinds share one pale first screen: `quiz`, `trip`, `menu`, `plan`, `invoice` | Each got a form of its own: a band with a round picture, a ticket, a printed menu card, and for the last two a head with the figure that matters |
| Fourth | Open marks touching in the head of `menu`; the printed head of `plan` and `invoice` out of line; "۱ / ۴" in Persian can be read as 1.4; the day to pay by far from the total | Repaired: more space, one left edge, "۱ از ۴", and the day stands under the total |

## Where the pages are weaker than a page made by hand

- **The words.** The first draft talks about another subject until someone, or a model, has written the real words. The command lists what
  is left of the example, but it cannot judge whether the new words are good.
- **The picture.** It comes from a fixed list of 46 drawings or from a photo on the computer. A page made by hand gets a drawing of its own
  subject.
- **Difference.** `product`, `business`, `explainer` and `project` still open in the same way. The reviewer named `product` as the page
  they would be least happy to receive, because it runs like every other sales page.
- **Analysis.** A chart marks one point and adds a total. A strong model writes more about what the figures mean.

## Where they are stronger

Every page fits a phone, prints, keeps at least 4.5:1 contrast in light and dark, mirrors fully for right-to-left languages, adds up its own totals, marks
unknown facts and makes no network request. The small models that wrote pages by hand in
[small-model-test.md](small-model-test.md) got some of this right, but never all of it.

## Attempts to break the tool

Three reviewers that had not seen the work tried to break it: one with contents in the shapes that tools really write, one with
requests in many languages, and one with the code. The last one:

- rendered 33,210 pages with injected scripts, event handlers and unsafe addresses. None reached a page;
- gave the reader 531,000 malformed contents;
- reported 20 faults. The serious ones were a line chart with nearly equal values that never finished, a file name (`con.png`) that waits
  for ever on Windows, very long runs of blanks that took minutes, a best offer in white on a light card on dashboards, and long
  values and mail addresses that made a phone page scroll sideways.

All 20 were checked against the current code and repaired where they still held. They are test cases in `test_template_starter.py`,
class `HardInputTests`.

**Then the repairs themselves were checked**, by two more reviewers who had not seen them. They found that the repairs had brought new faults:
a payment note of normal length pushed the title of an invoice into a column of single letters, charts in half-width cards hid names that had
room, and Persian progress charts got a warning that nobody could satisfy. Reading the documents against the code, they found 15 statements that
were wrong or incomplete, among them that a new sentence never replaces a finished page. All 25 were repaired in the code or in the text.

**Those repairs were checked again**, by two more reviewers, with the same result: 21 findings, 12 in the code and 9 in charts. The serious
ones were a `>` before a price that vanished, opening hours that became phone links, a dead "Sign up" link that nobody was told about, and
names of lines that ran out of their card. On 540 pages with charts the names under columns touched each other hundreds of times. That
part was written anew: the tool now works out for 17 widths which names have room, and up to eight columns show all their names on a
phone, on two or three lines in turn.

**A third check** of the repairs had 24 findings, 6 of them serious: mobile numbers with a hyphen were no longer links, two numbers in one
field became one link, `KD.1.250` was added up a thousand times too large, and `-Rs. 5,000` was added instead of taken off. While these were
repaired, one more fault came to light that nobody had reported: a long word in a headline, such as "CONGRATULATIONS", was cut in the
middle on every phone. Headlines now get letters that fit their longest word.

**A fourth check** had 21 findings, 11 of them new faults of the repairs: a quiz marked the wrong option when the right answer began with `>`,
a cell that held only `>` was emptied, and a chart lost its values on paper, also in the Persian and Malay examples. After that the way
of repairing changed. A sign goes only when the text is clearly a quotation, a minus in front of an amount always counts, and a chart on
paper shows its values or prints its table. Each way to write an amount was then tried against 60 signs and names of currencies.

**A fifth check**, by three readers, had 34 findings. Five were new faults of the repairs, such as the values of profit and loss columns printed
over each other on a phone. The other 29 were as old as the tool, and nobody had tried them: a discount without a minus sign was added to
an invoice, `S/ 3,500` and `S/ 200` made `S/ 203,500` on a Spanish page, an amount in parentheses was added when its currency was written in Persian or
Arabic, a quiz ticked `CO` when the answer was `Co`, `020 7946 0123 (9-5)` dialled the opening hours too, and in a chart with lines
that end close together a name stood beside the wrong line. All were repaired and are test cases, class `FifthReviewTests`.

**A sixth check** asked only one thing: what had the last repairs made worse? Two readers ran about 1,500 amounts and 700 texts, links and
quizzes, and thousands of charts, through the code before and after. They had 26 findings, 11 of them serious, and all were new. A row "Total project" above its parts was
counted twice, `1,250` and `900` in a chart in km became 1.25 and 900, "menos de 5 €" (less than 5) became minus 5, "Paid social ads" was taken
for a deduction, `+1 (555) 123 - 4567` was refused as a link, and "Call us at TODO" was no longer named as a gap. The cause was the same
each time: a rule that was wider than the case it was made for. All were narrowed or taken back and are test cases, class
`SixthReviewTests`. Then the same comparison ran once more, by script and read by the author of the repairs: the differences that are left are
wanted, except one that was repaired. No independent reader has checked these last repairs.

## Limits

One reviewer, itself a language model, scored from pictures. Only Edge on Windows was used, so fonts differ elsewhere. No screen reader and no real
phone was tried. Nobody who speaks Persian or Malay as a first language has read the example texts, and nobody has said
whether the time axis of a Persian chart should run from right to left, as it does now. The repairs after the fourth look
were checked by measurement and by eye, but not scored again. The checks kept finding faults, and part of them came from the repairs before,
so there are more: most likely in rare ways to write an amount or a phone number. What the page shows should be compared with what the person said.
