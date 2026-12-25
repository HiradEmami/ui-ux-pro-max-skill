# Starter pages

Start here when someone needs one good page: a shop, last week's numbers, a school project, an invitation, a CV.
An AI agent, or a person with a text editor, writes down the facts as a short note, and one command makes the page. Nobody writes HTML
or CSS, chooses colours or draws a chart.

The page is one HTML file. It works offline, has no script, makes no request, fits a phone, prints on paper and can be
sent to a friend as it is.

There are two ways:

- **[From notes](#from-notes)**: the facts go in once, in simple Markdown, and the page is finished. This is the way for an AI agent, and the shortest one.
- **[From an example](#from-an-example)**: one sentence gives a finished example with its words in a JSON file, to look at and to change. Every
  section type and every setting can be reached this way.

## From notes

```bash
python src/ui-ux-pro-max/scripts/render_page.py --layout report --facts - <<'END'
language: en
name: Rosa's Bakery
date: 9 to 15 March
# Sales up 8%, and Saturday did it
We sold $4,310 in the week, $320 more than the week before.

## Sales by day
- Mon: $480
- Tue: $390
- Wed: $430
- Thu: $400
- Fri: $890
- Sat: $1,120
- Sun: $600

! The oven is serviced on Tuesday, so we open at 10.
END
```

This writes `report.html` and, beside it, `report.facts.md` with the notes. The command answers in two to four lines: whether the page is finished,
what it worked out by itself, and which facts are still in `[brackets]`. A line that begins with `Fix:` names something that is wrong,
such as a total that is not the sum of its lines. Without such a line there is nothing more to do. To change the page, change the notes and run
`--facts report.facts.md`.

`--facts` also takes the name of a text file. The kinds of page are [below](#kinds-of-page). Nothing of an example is ever on such a page: a heading
without facts is left out.

### What the notes may hold

| In the notes | On the page |
| --- | --- |
| Lines above the headline: `name:`, `date:`, `picture:`, `tax:`, `language:`, `color:`, `type:`, `mode:`, `strips:` | Settings. `picture` is one of the 51 drawings, the file name of a photo, or `[photo]` for a place that says on the screen that a photo is missing. An empty one is not printed. `language` is a code or an English name |
| `# Headline`, then one or two sentences | The first screen |
| `## Heading` | A section |
| `- Mon: $480`, three or more amounts of one kind | A chart. It gets a total where one makes sense: sales, costs, visitors or kilometres, but not somebody's weight, a balance, rents or prices. In doubt there is none. The point that the headline or the heading names, such as September, is the marked one and gets its share; otherwise the largest is marked, without a share |
| `- 12 March, morning: 152/94`, three or more readings under a name that says blood pressure | A chart of two lines, with the readings open below it. Pairs without that name, such as the results of games, stay a list |
| `- Heels: £9.50` on a shop, product or menu page | A price list. Dishes without prices become a set menu |
| `- Shop: tinapottery.pt/shop`, `- Instagram: @tina`, `- WhatsApp: ...` on a `links` page | A row to tap for each. Lines that lead nowhere, such as opening hours, stand below |
| `- Visitors: 212` and `- Income: $480` | Figures side by side |
| `- 9:00: Doors open`, `- March 2023: ...` | A timetable |
| `- Label: value` | A list of facts |
| `1. First` | Numbered steps, drawn as a diagram in an explanation |
| `- [ ] Book the hall`, `- [x] Send the letters` | A list to tick off. On a notice a plain list, because nobody ticks off a line on a wall |
| `- Reward: £50`, or a sentence such as `We offer a reward of 50 euros` on the notice of something lost | The amount in large figures below the headline |
| `- Name: ______` | A line to write on by hand |
| `strips: 0161 496 0123` above the headline of a notice or an invitation | Nine strips with these words at the bottom of the sheet, to cut between and tear off. `strips: yes` takes the first telephone number of the page |
| `- Question? Answer` | Questions that open |
| `- Phone: 0123 456 789`, `- Email: ...`, `- Camille: 0123 456 789, also at night` | Buttons for the first two ways to reach somebody, in the order of the notes, with the remarks beside them; links for the others. On an invoice plain lines with links |
| `! Text`, also as `- ! Text` in a list | A box that stands out. Between two numbered steps it stands inside the step above it. Several in a row share one box |
| `> Words - Name`, or `His daughter said: "..."` | A quotation |
| A Markdown table, also without a line of column names | A table; on a `compare` page the options side by side, whichever way the table stands, with `*` behind the name of the pick |
| `- Doors: 3 x $200` | $600, worked out, with `3 × $200` in a column of its own |
| The work on an `invoice` page | One bill for the lines of all headings, with subtotal, tax and total: see [Bills](#bills) |
| `1. Question?` with options below, `*` behind the right one and `> why` | A quiz question |
| `[what is missing]` | Highlighted on the page and listed by the command |

The notes are read generously, because small models write the same thing in many ways. Other bullets, bold names, tables without their dashed
line and headings of any level mean the same. A bold line, or `Next steps:` right above a list, is a heading. Quiz options may be `a)`, `B.` or
bullets, and the right one may be marked with `*`, `[x]` or `Answer: B`. An amount of five digits or more gets its separators (`22000000 تومان`
becomes `22,000,000 تومان`), and an amount in euros is written as readers of the language write it: `€1,466.52` is `1.466,52 €` on a Spanish page.
A total in the notes is compared with its lines, and a wrong one is a `Fix:`. Lines below the total of a list of costs, such as who pays how much, stand
under the sum and are not added. The same goes for the budget, what is left of it, what is paid already and what is still to pay, wherever they stand in the list.
In a comparison every column with a total is checked. A list ends at a blank line when the lines below it are of another sort, such as the RSVP under a programme.

An invitation shows its `date:` above the headline when neither the headline nor the first lines say it, and the address with it when `name:` holds one. A long one stands in two
columns on a computer. When the first sentence begins with the day that already stands above the headline, the day is cut there: `Saturday 18 September, behind the fire station.` becomes `Behind the fire station.`
The `name:` stands at the end, as the hosts who sign. The customer's address on a bill is broken into lines.

On an invitation and on the notice of something lost, a day at the end of the headline moves to the line above it: `# Lost: cat Tom, Saturday 8 May` becomes a short headline. Days and hours in the sentences
of a notice are bold.

A notice, an invitation and a memorial card fill their sheet of paper: the type, the photo and the drawing grow with the room that the words leave, and the rest of it is spread evenly. A long text becomes
smaller until it fits, and a very long one takes a second sheet. In the headline of a notice one or two words before a colon are huge (`# Lost: our cat Tom`, `# MISSING: Luna, a black Labrador`), so
that it can be read from afar. The number to call stands in a box of its own, with whose it is above it and "also at night" below it. A line that says only whom to call, such as
`Questions? Call Ruth on 01632 960 555.`, becomes that box too. On the notice of something lost it stands below the animal, once. A reward stands in a box of its own, also when the notes
say it in a sentence. Each heading keeps the ways to reach somebody that stand under it: the undertaker's number stays with the undertaker, and the number of a reference on a CV never stands
beside that of the applicant. The hours of a week (`- Monday to Thursday: from 7:00 to 19:00`) are facts and no timetable.

A line between the settings and the headline of an invitation or a memorial card, such as `With great sadness we announce the death of`, stands above the name. On other pages it is the first sentence.

A notice says above the headline whose it is, from `name:`. When only one number can be called, the name stands above that number too. One about a lost or found animal has a place for its photo and no drawn animal, which would show the wrong one. A lost one is announced in a
signal colour, and so is something stolen. A notice about a cut of water or power shows a tap or a plug with a sign that crosses it out. A line `Day: Saturday 20 February` above a timetable stands with the date, not among the hours.

On a CV the years of a job stand beside it, wherever its line names them: `- Hallam Fixings, warehouse: 2014 to 2021. Started as a picker.`, `- Staff nurse, Leeds (2021 - 2026)` `- January to March 2027: work placement` or `- Since 2019, City Hospital: nurse`.
The telephone number and the mail address stand below the name. Short lists, such as languages and skills, stand in a column at the side when they fill it; otherwise the CV has one column with the headings beside it. A CV shows a photo when there is one, never a drawing. A page in memory of somebody is quiet: two twigs above the name, one line for each sentence, a maiden name in brackets smaller than the name, no
drawing unless the notes ask for one, no coloured button and no line of dots. It is grey-blue or black unless the notes name a colour. A line such as `On behalf of the family` stands at the end, like a signature.

The few words that the tool adds, such as "Total", are in the language of the page if it is one of the 21 languages with labels. A line `language: es` says which.
Without it the command guesses from all the words of the notes. A page in another language, such as Swedish, Czech or Ukrainian, gets English words, not those of a
neighbour. The guess was tried with 242 notes in 38 languages that were set aside for it: the added words were in the right language for 97%, and in a wrong third one
for 2%, nearly all of them Malay taken for Indonesian or the other way round. The notes and the word lists came from the same language model, so expect somewhat less
with real ones. The guide for agents therefore asks for the line.

On paper nobody can click, so a link with words of its own prints its address behind them, once.

When a line of the notes has no place on the page, the command names it in a `Note:`.

### Bills

| In the notes | On the bill |
| --- | --- |
| `- Doors: 3 x $200`, `- 4 chairs: $20 each`, `- Cleaning (3 hours): $25 an hour`, `- Movers: 3 men x 6 hours x $20` | The amount, worked out |
| A table with a quantity and a price, also `Guests` and `Price per guest` | The same table with a column for the amounts |
| `- Discount: 10%`, `- 10% off: $78`, `- Refund: -$40` | Taken off the sum |
| `- Logo discount: 10%`, `- Logo: $200, 10% off` | Taken off the line called Logo only, on a line of its own below it. `- Logo, 10% off: $180` counts as the price after the discount, and the command says so |
| `Discount of 5% on everything` in a sentence only | Not counted, and named with a `Fix:` that shows the line to write |
| `- Rush surcharge: 25%` | Added |
| `- Delivery: free`, `- Shipping: [cost]` | Free counts as nothing. While a price is missing, the bill shows no total. A missing date or account number does not matter |
| `tax: VAT 20%` above the headline, or `- VAT 20%` | Subtotal, tax and total |
| `tax: none` | No tax, and no question about it |
| `- VAT included: $26.83` | Below the total, not added |
| `- Deposit paid: $300`, or lines below `## Payments received` | Taken off behind the tax. The box beside the title shows what is still to pay |
| `- Deposit paid: €100` on a bill in dollars | Named, and not taken off, because nobody knows what it was worth. `- Deposit paid: €100 ($108)` takes off the $108. A line `- Still to pay: $392` is shown as it is |
| `- Deposit: $300`, `- Balance on completion: $480` | Nobody has paid these yet, so they stand below the bill |
| `- Total: $780`, `- Still to pay: $480` | Compared with the lines and not added |
| `- Lights (optional): $80`, `- Hosting: $20 a month`, `- Late fee: $25 after 14 days`, `- 2% off if paid within 10 days` | Stands beside the bill and is not counted. The command says so |
| `## Option A: ...` and `## Option B: ...` | A bill with its own sum for each |

What a line is, is decided by the amounts first: a line that equals the sum of those above it is a total, whatever its name. Then the name decides, word by word, in
the 21 languages with labels. `Balance training` and `Installation` only begin like a payment, and are work. Where a name may mean two things, such as `Deposit box`,
the line counts as work and the command shows how to write both: `1 x $120` is always work, and `-$120` is always taken off.

What cannot be counted stands beside the bill, and the command names it. A total, a product or a headline that contradicts the lines is a `Fix:`.

What a small model needs for this, and how it compares with letting the model write the HTML:
[short-path-test.md](../evidence/starter-pages-2026-12-24/short-path-test.md). The text for an agent's guide is in [skill-section-draft.md](skill-section-draft.md).

## From an example

```bash
python src/ui-ux-pro-max/scripts/render_page.py "last week's sales for my bakery" --layout numbers --language en
```

`--layout` names the kind of page (the table below lists all 18) and `--language` its language. Both can be left out; the
command then guesses from the words of the sentence. An agent should name them, because it understands a request better than
a list of words does: see [How well the guess works](#how-well-the-guess-works).

This writes two files in the current folder and prints the next step:

- `numbers.html`: the page, holding an example.
- `numbers.content.json`: its words.

Edit the JSON, then render it again:

```bash
python src/ui-ux-pro-max/scripts/render_page.py --content numbers.content.json
```

The command answers with what is still open:

- **Example text**: the places that still hold a whole sentence of an example, whatever kind of page it came from, or the
  figures of an example under new names.
  A short text that the example says too, such as `15:00` or `What does it cost?`, may be just as true for this page, so the
  command names it at the end and asks for a look.
- **Facts to ask for**: what is still in `[brackets]`, and whatever else stands for a missing fact: `<your address>`,
  `{name}`, `TBD`, `...`, `Lorem ipsum`.
- **Fix**: something it had to leave out or could not understand, with its place. Every text of the content file is compared
  with the finished page, so a text that stands nowhere is named here. Repair it and render again.
- **Note**: something to check that does not hold the page up.

Repeat until it says `The page is ready`, or `The page is ready except for the facts below` when only the person can give what is missing.

`--starters` prints everything an author needs: the kinds of page, an example of every section, and the colours, type,
drawings and icons. It is about 6,900 characters, so it fits a small model's context.

## Kinds of page

| Kind | For |
| --- | --- |
| `business` | A shop, service or club: what it offers, prices, how it works, contact. Example texts for a service, a place to visit and lessons |
| `product` | One product, app or idea: the offer, features, a comparison, questions |
| `numbers` | Figures at a glance: key numbers with their change, charts, a table |
| `report` | A conclusion with its evidence, for a boss, client or teacher |
| `explainer` | How something works, or what it is, with a diagram |
| `project` | A school or science project: question, method, result |
| `compare` | Two to four options side by side, with a recommendation |
| `person` | A CV or a page about one person |
| `invitation` | A party, wedding or event. Example texts for a birthday, a wedding and a public event |
| `notice` | Something people must know or do: a closure, a change, a warning, a lost pet |
| `memorial` | A funeral, a memorial or an obituary, in calm colours and without cheerful drawings |
| `trip` | A travel plan or a programme, day by day |
| `recipe` | Ingredients to tick off, and steps |
| `plan` | A plan or meeting notes: who does what by when |
| `menu` | A menu or price list |
| `invoice` | An invoice, quote or receipt; the total is added up, with a tax if you name one |
| `links` | A page of links to share |
| `quiz` | Questions that show the right answer at once |

Each kind has a layout that suits it. A quiz opens on a band of colour, a menu is a printed card with dotted lines to the
prices, a trip is a ticket with its facts on the stub, an invoice shows its total beside the title with the day to pay by (its `note`)
under it, and a plan shows how many jobs are done.

Without `--layout` the command chooses the kind from the sentence, says how it chose, and lists all kinds so that a wrong
choice is easy to correct. The colours and the drawing always come from the sentence. A sad or grave subject starts in calm
colours. It starts without a drawing; a memorial page has two twigs above the name.

### How well the guess works

Two sets of ordinary requests in eight languages were written by a language model that did not know the word lists, and were run once
before the lists were touched:

| | Kind right | Language right |
| --- | --- | --- |
| The word lists, 198 requests | 101 (51%) | 187 (94%) |
| The word lists, 132 other requests, after repairs | 74 (56%) | 127 (96%) |
| A small model (Claude Haiku 5.5) that reads the list of kinds, 198 requests | 191 (96%) | 196 (99%) |

Short, plain requests such as "invoice for a customer" are matched well. Long ones, told the way people talk, are not, and more
words in the lists hardly helped with new requests. That is why the kind should be named.

Finished examples exist in English, Persian and Malay, 23 in each. The sentence can be in many other languages. The page then
keeps English example text, uses the labels of that language (21 languages have them), its numbers and its direction, and the
command says which language to write in.

## The content file

```json
{
 "page": "numbers", "language": "en",
 "look": {"color": "honey", "type": "plain", "mode": "light"},
 "site": {"name": "Rosa's Bakery", "date": "9 to 15 March"},
 "title": "Sales up 8%, and Saturday did it",
 "sections": [
  {"type": "chart", "title": "Sales by day", "unit": "$", "total": true, "points": [["Fri", 890], ["Sat", 1120], ["Sun", 600]]}
 ]
}
```

| Field | Meaning |
| --- | --- |
| `title` | The point of the page in one line, not its topic |
| `text`, `eyebrow`, `buttons`, `note` | The rest of the first screen |
| `contact` | On a `person` page only: the lines below the name, such as `["Phone", "0161 496 0123"]` |
| `picture` | One of the 51 drawings, `pattern`, or the file name of a photo (JPEG, PNG or WebP) on this computer, which is then embedded. A picture from the web is never fetched. `"none"` leaves it out. A `numbers` page starts with its figures and shows no picture; a photo there goes into a `gallery` section |
| `look.color` | One of 12 colour sets, a plain word such as `green` or `autumn`, or a hex colour. Without it, a drawing that the notes name brings its own colour. Shades are worked out so that text stays readable. `black and white` has no hue at all, for whoever prints without colour |
| `look.type` | `friendly`, `plain`, `classic` or `poster`, all from fonts already installed on the reader's device |
| `look.mode` | `light`, `dark` or `auto`, which follows the reader's device |
| `sections` | Any section types, in any order; `--starters` shows one line for each |

`**bold**`, `~~struck out~~`, `` `code` `` and `[text](link)` work in any text. A phone number with its `+` and country code
becomes a link anywhere. In a contact section a mail address does too, and so does a phone number without `+` when its name says what it
is, such as Phone, Mobile or WhatsApp, or when it begins with 0 or an open bracket and has nine digits or more. Only the number itself is
dialled, not the opening hours or the extension behind it. Opening hours, dates, fax, tax and account numbers stay text, and so do two
numbers in one field. A contact line may also be one text, such as `Phone: 030 1234567`. A checklist item that starts with `[x]` is ticked. The name and the date of the page stand in its footer when
no other place shows them.

### What the tool does for the author

- **Charts.** `"open": true` shows the table of a chart's numbers at once, on the screen and on paper. The axis of a line chart starts at zero where that
  does not flatten the line.
- **Arithmetic.** `"total": true` on a columns, bars or line chart with one value per point adds the total, the average (only over days, months or years) and
  the share of the point named in `highlight`. On a share chart it adds the total. `"sum": "Amount"` on
  a table adds a column up, and `"tax": "VAT 20%"` beside it (or a list of two taxes) writes the subtotal, the tax and the total.
  `"paid": [["Deposit", "$300"]]` takes off behind the tax what came in already. A payment in another currency is named and not taken off; `"left": "$392"` then says what is still to pay. A row
  that is itself a sum of rows above it, such as a subtotal or a net amount, is not counted again. When one amount of an added-up table has cents, all of them show cents. Shares worked out from amounts always make 100; percentages the author wrote stay as written. A total that
  would be wrong, such as a sum of percentages or of kilograms and grams, is left out and the command says so. Numbers are read
  the way the language writes them, so `1.250,50` is right in German and `1,250.50` in English. Where `1,250` could be both, the
  numbers beside it decide: next to `900` it is more than a thousand, next to `2` it is one and a quarter. An amount in parentheses is a loss. A
  discount written without a minus sign, and a tax that stands beside an invoice but not in its total, are reported. A range such as `3-5 hours`
  or a time is shown as written and never added up. Of `$20 (€18)` the first amount counts. Totals of `₹1,00,000` stay in lakhs. A chart that
  says 420 beside a table that says 420,000 for the same names is reported, because it has lost its thousands.
- **Unknown facts.** Text in `[brackets]` is highlighted on the page and listed by the command, so nobody has to invent a
  price or a phone number.
- **Mistakes.** Other names for a field or section work. A comma too many, curly quotes, a code fence or a sentence around the
  JSON are repaired. Simple HTML tags and markdown headings, quotes, bold words, lists and links in a text become what they
  mean; a table, a picture or other code in a text is reported. Everything that needs a person is reported with its place and an
  example: first what keeps the page from being made, for all sections at once, and then what the finished page lacks.
- **Nothing lost in silence.** Two fields that want the same place are joined where that makes sense, such as the day and the
  time of a timeline. Everything else that is not on the page is named: an unknown field, a fourth button, an empty section,
  a card without a value. The exception is the `menu` word of a section, which only business and product pages show. One text
  may hold 20,000 characters; a longer one is refused with that number.
- **Right answers.** The `answer` of a quiz question is the text of the right option, letter for letter, so `Co` and `CO` are two
  answers. A number is refused, because nobody can tell whether it counts from 0 or from 1, and so is a letter that may be a place
  in the list or a name, such as `C` for Vitamin A, Vitamin C and Vitamin D.
- **Dead ends.** A link that leads nowhere is reported: an empty one, `#`, `https://`, `yourwebsite.com`, or a section that does
  not exist. `bakery.co.uk/shop` gets its `https://`. A button whose address is still in `[brackets]` gets a dashed ring.
- **Printing.** On an invitation, a notice, a page of links, a page in memory of somebody and a CV the size of the type follows the length of the text, from
  70 to 145% of the usual one, so that the page fills its sheet and does not end on a second one. A photo gets the room that is left, and an empty place for one is not printed. In a trial with 186 such pages from
  a model's notes 173 fitted one sheet. The rest have too much text for it and take two in the usual size. The examples of 13 kinds, among them the invitation, invoice, menu, notice, quiz and trip, fit one sheet of A4 in
  all three languages. A button prints with its address. One whose words hold the number prints as it is, and one whose address stands elsewhere
  on the page is left out. Answers print open. A chart whose columns have no
  room for all their names or values prints its table too; a line chart prints its axis and its marked values. A dark page prints dark text on white paper.
- **Accessibility.** Contrast of at least 4.5:1 in every colour set, light and dark, and for any hex colour. One main
  heading, labelled sections, a keyboard focus ring, chart values as text, and right-to-left layout.

## Options

| Option | Effect |
| --- | --- |
| `--facts FILE` or `-` | Make the page from notes in a file or from standard input |
| `--output FILE` | Another place and name for the page; its words go next to it |
| `--content FILE`, `-` or JSON | Read the words from a file, from standard input, or from the command itself |
| `--language TAG`, `--rtl`, `--ltr` | Language and direction |
| `--brand-color HEX`, `--palette-mode light\|dark` | The same as `look.color` and `look.mode` |
| `--force` | Replace a page that was changed by hand, and with `--facts -` the notes beside it. Without it, notes that somebody wrote or changed are never replaced. A content file whose words were edited is never replaced |

A page that this command wrote is replaced when its words are rendered again. A page someone changed by hand is kept
unless you add `--force`. A new sentence never replaces a page with words of its own: without `--output` it writes `numbers-2.html`,
and with the `--output` of such a page it stops. Only an example that nobody has edited yet is replaced.

The options of the library templates (`--design-theme`, `--decoration-set`, `--motion-profile`, `--palette-id`,
`--brand-profile`) do not apply here, and the command says so. For the 201 library templates see [pages.md](pages.md).

## Maintaining the starters

| Module | Holds |
| --- | --- |
| `template_starter.py` | Kinds, page assembly, the content reader and the command |
| `template_starter_facts.py` | The way from notes to a page: it chooses a section for every list and table, and has the command line of `--facts`. `render_page.py` starts it before it loads the template library, which takes a second |
| `template_starter_notes.py` | Reading the notes: the many forms of Markdown, names and amounts, quizzes |
| `template_starter_bill.py` | Bills from notes: what each line comes to, discounts, payments, and what is still to pay |
| `template_starter_bill_words.py` | What the name of a line on a bill says, in 21 languages: work, a payment, a discount, a tax, a sum |
| `template_starter_times.py` | Days, months, years and times of day in many languages, and opening hours |
| `template_starter_examples.py`, `template_starter_examples_fa.py`, `template_starter_examples_ms.py` | The finished examples in English, Persian and Malay |
| `template_starter_sections.py` | The section types and the text rules |
| `template_starter_charts.py` | Charts in HTML and CSS |
| `template_starter_figures.py` | Reading and writing numbers: separators, currencies, units, percentages, totals |
| `template_starter_look.py` | Colour sets, type, layouts, print rules |
| `template_starter_art.py` | Drawings, patterns and icons, drawn for this project as SVG |
| `template_starter_words.py` | Labels, the recognition of languages, and the words that match a sentence to a kind and a drawing |

The example is what a small model copies, so its quality is the quality of the pages people get. Keep examples short and
concrete, put facts nobody can know in `[brackets]`, and write the title as the point of the page. The Persian and Malay texts were
written and checked by language models. A speaker should read them.

To add a language, add its row to `_LABELS`, its words to `_WORDS` and the lists of kinds in `template_starter_words.py`, the names of payments and discounts to `template_starter_bill_words.py`, and, for finished
examples, an `EXAMPLES_XX` module. A word that means something else in English counts only in its own language when it is
written with its code: `fr:pain`. `test_template_starter_facts.py`, `test_template_starter_notes.py`, `test_template_starter_bill.py` and `test_template_starter_bill_words.py` check the way from notes, `test_template_starter_language.py` the recognition of languages, `test_template_starter_shapes.py` photo frames, warnings and long addresses, and `test_template_starter.py` checks every kind in the three languages, the contrast of every
colour set, the arithmetic, the repairs, the inputs that once made it hang, and requests that once got the wrong page.

What the pages score, where they are weaker than a page made by hand, and what was tried to break them:
[starter-review.md](../evidence/starter-pages-2026-12-24/starter-review.md).
