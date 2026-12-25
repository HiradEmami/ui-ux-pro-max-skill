# Small-model test of the starter pages, 2026-12-24

Question: does a small model give people a better page with the starter pages than without them?

Model: Claude Haiku 5.5, one agent per request, each in its own empty folder. "With" agents read the guide that is now drafted in
[skill-section-draft.md](../../templates/skill-section-draft.md) and nothing else of the repository. "Without" agents were asked to write one
self-contained page, as well designed as they could, with no script and no file from a network. The requests are ordinary
ones, in the words of a person. The pages were then looked at in Edge at 1280 and 390 px.

| # | Request | With: round 1 | With: round 2, after fixes | Without |
| --- | --- | --- | --- | --- |
| 1 | Physiotherapy practice in Porto, home visits, 45 and 35 euro | Usable; no picture, because the tool had offered a loaf | Not repeated | Not run |
| 2 | Last week's bakery sales, seven daily figures | Wrong kind (a shop page); no chart | Numbers page, chart, 8% worked out correctly | Good, and fuller: average, shares, total |
| 3 | Persian: how a volcano erupts, for grade 5 | Blackboard instead of a volcano | Clean, volcano drawn, all Persian | Broken: labels struck through by their lines, a label cut off, the header over the first card, one word half in Latin letters, Latin digits |
| 4 | Malay: birthday invitation | Good; the tool called the language Indonesian | Not repeated | Not run |
| 5 | Laser or inkjet printer, for the boss | Wrong kind; no table | Comparison with a clear pick; unknown prices left open | Good, and fuller |
| 6 | Scam messages, for a grandfather | Good; no fitting drawing | Good, with a phone | Not run |

What the numbers say:

| | With (round 2) | Without |
| --- | --- | --- |
| Time | 26 to 32 s (4 runs) | 20 to 27 s (3 runs) |
| Text of the page the model wrote | 1.1, 3.1, 1.6 and 2.9 KB | 8.2, 10.9 and 7.7 KB (requests 2, 3 and 5) |
| Layout faults on phone and desktop found by script | 0 of 8 views | 0 of 6 views; the script does not see the faults of request 3 |

For the same three requests the text of the page was 3.5 to 7.5 times shorter with the starter pages. Total tokens were about the same
(64,000 to 65,000 with, 57,000 to 64,000 without).

**This comparison was too kind to the tool.** It counts only the page and not the example that the model read, its thinking or the extra steps, and the total holds
about 60,000 tokens of fixed instructions of the agent. The [second test](short-path-test.md) counts reading, writing, steps and time apart: this way passed
more than twice the tokens of the short way from notes that replaced it.

## Rounds 3 and 4: fifteen more requests

The same model, the same guide, and requests it had not been tried on. In round 3 five agents made two pages each; in round 4 five
agents made one each, after the fixes that round 3 and three sceptical reviews led to.

| # | Request | Kind chosen first | Result |
| --- | --- | --- | --- |
| 7 | A nail salon in Leeds, with prices | Right | Good |
| 8 | Persian: household costs in one month, with the shares | Right | Good, sums and shares right |
| 9 | Malay: monthly sales of a food stall, four weeks | Right | Good |
| 10 | Why we have seasons, for age 12, with a small quiz | Quiz; the agent changed it to an explanation | Good |
| 11 | Persian: a WhatsApp video call, step by step, for a grandmother | Right | Good; name and number left open |
| 12 | Three phone plans for a father who uses 6 GB | Right | Good, with a clear pick |
| 13 | Malay: a housewarming feast | Right | Good |
| 14 | Spanish: a poster to sell a bicycle | A shop; changed to a product page | Good |
| 15 | A CV for a cousin of 19 | A wrong kind; changed | Good; two assumed details, which the agent named |
| 16 | Arabic: a summer course in mathematics | An explanation; changed to a business page | Good |
| 17 | A funeral, for the relatives | Right, in calm colours | Good; a closing line close to the example's |
| 18 | Persian: a cafe with menu, hours and address | Right | Good; address left open |
| 19 | Malay: neighbours clean the playground together | Right | Good |
| 20 | Support tickets of a week, for the team | A comparison; changed to numbers | Good; says "this week" for last week |
| 21 | Notes for a babysitter | A guess at a shop; the agent kept it | Usable; the allergy is stated twice |

All fifteen pages were finished, with 2 to 4 renders and 3 to 9 commands each. No figure on them is wrong. The tool chose the right kind
at once in 9 of 15; it named the other kinds, and the agents changed 5 of the other 6. No page has a layout fault that the script finds
at 1280 and 390 px. Requests 10, 14 to 16, 20 and 21 are test cases now.

## Round 5: the model names the kind

The two sets of requests described in [starters.md](../../templates/starters.md#how-well-the-guess-works) showed that the word
lists of the tool guess the kind of only about half of new requests. The guide therefore asks the model to name the kind and the language. In a
separate run, one agent for each part of the list read only the list of kinds and chose for all 198 requests of the first set: the kind was right in 191
(96%) and the language in 196 (99%).

Then five agents made one page each, from requests that the word lists get wrong:

| # | Request | The word lists say | The model chose | Result |
| --- | --- | --- | --- | --- |
| 22 | One place for everything the parents of a school ask about | A menu | Links | Usable; odd icons, because the guide had not listed them, and a drawing of soup |
| 23 | Indonesian: where the money of the neighbourhood went this month | A report | Numbers | Usable; the chart said 420 beside a table with 420.000 |
| 24 | French: three jobs are cut; a page for the whole team | A plan | Notice | Usable; a contact person that nobody had named |
| 25 | Arabic dialect: the school trip is put off because of rain | A trip | Notice | Usable; "contact us at any time" was invented |
| 26 | Turkish: a course or private lessons for our daughter | Lessons | Comparison | Usable, with a clear pick |

Five of five were finished with the right kind at the first attempt, with 1 or 2 renders and 2 to 4 commands each, and without a
layout fault in 10 views. Another agent compared every fact on the pages with the request; the errors in the table are what it found. After the test the guide
lists the icons, a school page of links gets a school, and a chart that has lost its thousands is reported. A friendly
sentence that nobody asked for is something the tool cannot see.

## Round 6: the final code

Three more agents made one page each with the guide and the code as they are now, apart from the repairs that the check of the same day led to:

| # | Request | The model chose | Result |
| --- | --- | --- | --- |
| 27 | Spanish: an invoice for three lessons and a book, to be paid before 15 January by Bizum | Invoice | Usable; the total of 78,50 € is right. One line gives the 15th itself as the last day |
| 28 | A season of a children's football club, for the parents at the Christmas party | Report | Usable; every figure is right, also the total, the average and the shares. Four friendly phrases were invented, and the footer speaks of points that the page does not show |
| 29 | Persian: the lift is being repaired, for the neighbours | Notice | Usable; nothing invented and nothing left out |

Three of three were finished, with 2 renders and 3 to 5 commands each. As in round 5, another agent compared the facts. Two agents found
something in the guide unclear: which chart suits monthly figures (the list of section types says so now), and whether a generic greeting
of the example has to be changed.

## Rounds 7 and 8: new requests, and what they still found

Four agents got one new request each:

| # | Request | The model chose | Result |
| --- | --- | --- | --- |
| 30 | Malay: a pupil's experiment with mung beans, with the measurements | Project | Usable; every figure is right |
| 31 | Persian: a week in a stationery shop, for the father who owns it | Report | Usable; the total and the 12% are right; two days are both called the lowest; no chart |
| 32 | A tuition centre in Klang that wants more pupils | Business | Usable |
| 33 | Spanish: a painter's quote for a living room, with 10% tax | Invoice | The large total said 451,50 € although 496,65 € is due with the tax |

Four of four were finished with the right kind, with 2 renders and 4 to 6 commands each, in about 34 seconds, and without a layout fault in 8 views.

Request 33 found a gap that five reviews had missed: the tool added up an invoice but had no way to add a tax, so the agent wrote the tax beside the
table and the wrong amount stood largest. Tables now take `"tax": "VAT 20%"`, and a tax beside the table is reported. Then three agents made
one invoice each:

| # | Request | Result |
| --- | --- | --- |
| 34 | Spanish: the same quote, with a discount | Right: 451,50 €, 45,15 €, 496,65 € |
| 35 | Malay: an air conditioner service with 8% SST | Right: RM475, RM38, RM513 |
| 36 | Web design by someone who is not registered for VAT | Right: no tax, £636 |

Three of three found the field in the guide by themselves and were finished with 1 or 2 renders and 4 or 5 commands, in under 30 seconds.

What this shows, and what it does not:

- In English, Haiku 5.5 writes a decent page without help. There the gain is a clear headline, a chart that can be read on a phone,
  drawings, a page that prints, and unknown facts that are marked. It is not a jump in beauty, and the page without the tool
  held more analysis. That is why charts can now work out the total, the average and the share of the best point.
- In Persian the gain is large. The page without the tool was not fit to hand to a class.
- No model smaller than Haiku 5.5 was available. The people this is for often have one. The test shows a direction, not a rate.

What the test changed: which words lead to which kind and drawing (a French word for bread had matched "back pain"), telling Malay from
Indonesian, a choice such as "laser or inkjet" becoming a comparison, a drawing of a phone, smaller type for long headlines,
icons on every card or on none, a drawing when the author names none, totals under a chart, and a clear last line,
`Example text: none left`. Requests 1 to 6, 10, 14 to 16, 20 and 21 are now test cases in `test_template_starter.py`.

Kept here: the words the model wrote in round 2 ([with/](with/)) and the pages it wrote alone ([without/](without/)).
Render the first with `render_page.py --content FILE --output page.html`.
