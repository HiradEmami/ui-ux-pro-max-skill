# The short way from notes to a page, measured, 2026-12-24

The [first test](small-model-test.md) said that a small model writes 3.5 to 7.5 times less with the starter pages, and that the total tokens
were "about the same". The owner's question was where the saving went. This test answers it, and measures the way that came out of it: the model writes only the
facts, once, in one command (`render_page.py --layout KIND --facts -`).

## How it was measured

- Model: Claude Haiku 5.5, one agent per page, each in its own empty folder. Six run at a time. A new round has new agents.
- The same requests for every way. They were written by a separate agent that knew nothing of the tool: ordinary people, in English, Persian, Malay,
  Indonesian, Arabic, Hindi, Spanish, French and Turkish, about bills, funerals, quizzes, trips and sales. Fourteen requests were for development.
  Fourteen others were held out: they were run only after the code and the guide were frozen. After the repairs that followed, twelve more were
  written by two new agents and run once, and at the end another twelve, run once with normal and once with low effort.
- Ways: *short* has the short guide and the one command. *Old* has the guide of the first test: write an example to disk, read it, rewrite its JSON, render. *Without* is
  asked to write one self-contained page, as well designed as it can.
- An agent carries fixed instructions of its own: 55,966 tokens in the first step and 60,629 in every later one. Two empty runs in each round measure them, and they are taken
  off. The first test left them in, and that is why everything looked the same.
- **Read**: what the run had to read for its task, which is the prompt with its guide and what the commands answered. **Written**: what the model wrote, with its thinking.
  **Steps**: how many times the model was asked. **Passed**: everything that went through the model for the task, step by step. A later step reads
  again what came before it, so this is close to what a chat pays without a cache.
- **As in a chat**: a test agent that writes a page by itself may save the file and answer in one step. In a chat the answer comes after the file, so the model reads
  its whole page once more. This column counts that step for every way.

The scripts read the transcripts of the agents. They are not kept in the repository.

## Result on the first held-out requests

Fourteen requests, 42 runs, medians with the means in brackets:

| | Read | Written | Steps | Passed | As in a chat | Seconds |
| --- | --- | --- | --- | --- | --- | --- |
| Short | 1,492 (1,468) | 2,416 (2,592) | 2 | 8,532 (8,864) | 8,532 (8,864) | 21 (21) |
| Without | 622 (588) | 4,340 (4,884) | 1 | 4,982 (6,080) | 9,886 (10,841) | 22 (22) |
| Old | 2,827 (3,302) | 3,344 (3,534) | 5 | 18,706 (24,341) | 18,706 (24,341) | 33 (36) |

- The old way lost its saving by reading the example, rewriting its JSON and taking five steps. It passed more than twice the tokens of the short one.
- The short way writes 44% less than a model that writes the HTML by itself, and is as fast.
- Whether it passes fewer tokens in all depends on the counting. In a chat, where the answer is a message of its own, it passes 14% less. Where file and answer
  go out in one step, writing the HTML passes less, because the short way has to read a guide of about 900 tokens and the answer of the command.
- No run of the short way needed a second try. About two thirds of what the model writes there is thinking; the notes themselves are 300 to 400 tokens.

## Are the pages as good?

Seven independent agents compared the pages of the held-out requests, two requests each. They saw three pages for each request under the letters A, B and C in random order, on a
computer and on a phone, with the request, and did not know how a page was made.

| 14 requests | First | Second | Third | Look, 1 to 5 | Use, 1 to 5 | Wrong | Invented | Left out |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Short | 7 | 2 | 5 | 3.4 | 3.1 | 6 | 7 | 6 |
| Old | 5 | 7 | 2 | 3.6 | 3.4 | 8 | 7 | 10 |
| Without | 2 | 5 | 7 | 2.9 | 3.1 | 8 | 14 | 0 |

A script found layout faults in 6 of 84 views, all on pages without the tool. The short way was first most often, and also last five times. Those five showed what was
still wrong: links that were no buttons, a Persian page with half of its lines in English, smiling people on a funeral page, a gap under a heading, two totals that
contradicted each other.

## What the reviewers found, and what was repaired

Three more independent agents read the code from outside: one gave the notes reader 218 sets of notes in 16 languages as small models write them, one judged the 14 runs and
the guide, one tried the last repairs of the older review with about 600 inputs. Their findings had a few roots:

| Found | Now |
| --- | --- |
| Bills with a silently wrong total: a deposit added, a price for one piece counted once, a discount in percent ignored | A module of its own reads bills. What cannot be counted is named, and a total in the notes is compared |
| Totals that make no sense: the sum of somebody's weight, of a balance at the end of each month, of income and rent together | A total only where the words or the units say that something comes in or is used up |
| False corrections: "per person" counted as a part, a right total called wrong | Such lines stand beside the sum |
| Quizzes with `a)`, `Answer: B`, bullets or headings came out as plain text | Eleven ways to write a quiz give the same quiz |
| Bold lines and `Next steps:` above a list were no headings, and lists ran into each other | They are headings |
| Bare web addresses were text | They are links everywhere |

The 208 sets of notes that have different names were then rendered with the code before and after the repairs, and every changed page text was read. The reviewers' cases are tests now
(`test_template_starter_bill.py`, `test_template_starter_notes.py`). Notes mixed at random (about 27,000 sets) ended in a page without a crash, and the sums of
about 2,600 English bills among them were added up again by a second script: the few differences were tables broken by the mixing.

## The repaired version on new requests

Twelve requests that nobody had seen, with the code and the guide frozen again: a gardener's bill, a costume quote in Spanish, an animal quiz in Indonesian, six weeks of
blood pressure, festival money in Hindi, tenants' meeting notes, a home cook's week in Persian, a CV, three phone contracts in Turkish, a school experiment, a
missing cat in Malay and a weekend for four in French. 24 runs, medians with the means in brackets:

| | Read | Written | Steps | Passed | As in a chat | Seconds |
| --- | --- | --- | --- | --- | --- | --- |
| Short | 1,798 (1,793) | 4,141 (4,250) | 2 | 11,726 (13,245) | 11,726 (13,245) | 21 (22) |
| Without | 852 (864) | 6,053 (6,527) | 1 | 8,777 (9,346) | 13,884 (14,574) | 25 (27) |

- These requests are longer than the first ones, and every way needs more for them. The short way writes 32% less, passes 16% less as in a chat, and is a little faster.
- Where file and answer go out in one step, writing the HTML again passes fewer tokens. That happened in 8 of the 12 runs without the tool.
- One of the twelve runs needed a second try: the model asked for a drawing "pets", which does not exist, and the answer of the command named the right one.

Four new blind judges compared the two pages of each request, three requests each:

| 12 requests | First | Look, 1 to 5 | Use, 1 to 5 | Wrong | Invented | Left out |
| --- | --- | --- | --- | --- | --- | --- |
| Short | 8 | 3.8 | 3.3 | 8 | 2 | 17 |
| Without | 4 | 3.3 | 3.0 | 10 | 9 | 7 |

Over both rounds the judges preferred the page of the short way to the one without the tool in 17 of 26 requests (9 of 14 and 8 of 12). The script found layout faults in 3 of
48 views, again all without the tool: tables cut off on a phone.

The four requests it lost, and other remarks of the judges, led to these repairs. **They came after the round, so its numbers do not include them:**

| Found on a real request | Now |
| --- | --- |
| A trip budget added the lines below its "Total" to the sum: 865 € for 692 € | What stands below the total is said under the sum and not added |
| A Spanish quote with `€1,466.52` in the text and `€1.466,52` in the table | Amounts in euros are written as readers of the language do, `1.466,52 €` |
| Six weeks of blood pressure as a list, where nobody sees that it falls | A chart of two lines, with the readings open below it |
| A drawn grey cat on the page of a missing striped one | A place for the photo |
| `£96` beside `£43.20`, and a total lighter than the lines above it | Cents alike, a real minus sign, a total that stands out |
| The years of a job inside grey text | Beside the job |
| A phone number torn in two in its button; and on paper the button with the number was missing altogether | One line, and printed |

The twelve sets of notes were rendered again with the repairs and looked at, on a computer, a phone and paper: no layout fault. Of the 208 older sets, nine changed, all as intended.

## Three more reviewers after the second round

Three independent agents then tried the frozen repairs with notes of their own: one only with money, one with the way a small model writes, one with every other shape of
line. They reported 48 faults, 23 of them serious. **All of this was repaired after the measured rounds, so the tables above do not include it.** The worst was in the
bills. The reviewers' cases became 139 bills and 19 lists of costs, with sums worked out by hand. Many of the bills differ only in the word for a deposit or a discount in
one of the languages. Before the repairs 111 of the 139 bills and 14 of the 19 lists were wrong, afterwards none.

| Found | Now |
| --- | --- |
| A deposit that was paid was added in Spanish, French, Italian, Turkish and others, and a discount was ignored in French, German, Polish and Japanese | Known by their usual names in every language with labels |
| "Installation" and "Extra hours" were taken for an instalment and an option, and left out | Work, unless the whole name says otherwise |
| `6 Stunden à 62,50 €`, `$1,200 for 3 hours`, `2½ hours`, `Rs. 12,000` were left out without a word | Counted. A line of a bill that holds a price and is not counted is named by the command |
| The budget of a trip, or what was paid already, was added to its costs | Below the sum |
| An invoice number or an account number was added to the total | Never counted |
| `(2016 - 2019)` was torn in two, a web address with `?` was cut, a warning ended the numbered steps | Whole |
| Pages in Swedish, Czech, Romanian or Ukrainian got words of a neighbouring language | English words, where there are no labels |
| The first row of a table without column names became its heading | A row like the others |
| A drawn animal on a notice about a found one, and none on the notice of a vet | A place for the photo, and the drawing |
| On paper a link with words of its own lost its address | Printed behind the words |

## A fourth look, and why bills are read differently now

Three new independent agents tried the repaired state: one only with money, one with the way a small model writes its lines, one with finished pages. They reported 57 faults,
28 of them about money. The same kind of mistake had come back a third time, each time with another word: the bill decided by the *name* of a line whether it was work, a payment
or a sum. So that part was written anew instead of being given more words:

- The amounts decide first. A line that equals the sum of the lines above it is a total, whatever it is called.
- Then the name decides, word by word, in the 21 languages with labels. What only begins like a payment, such as `Balance training`, is work.
- Where a name may mean two things, the line counts as work, and the command shows how to write each meaning.

| Checked by script afterwards | Result |
| --- | --- |
| The 28 findings about money, with the reviewer's own notes | All right, or named by the command |
| 1,186 short bills, the reviewers' cases varied over languages and names | 35 with another total than expected before the question is answered, all of them known; 29 of them ask with a `Fix:`, the other 6 are named by a `Note:` |
| The 57 bills of the reviewer, 139 bills of the review before, 19 lists of costs | None wrong |
| 324 proposals that the command makes about 987 bills, each one followed | Every one settles its question |
| About 7,500 sets of notes mixed at random | No crash; 676 bills among them added up again by a second script, none wrong |
| 208 real sets of notes, on a computer and a phone | No layout fault |

What else was repaired: the budget of a plan and what is left of it (33 of 108 variations were wrong, now none), the recognition of the language, links pages, a frame for a photo that is still
missing, warnings between numbered steps, and comparisons of three or four options on a phone, which now stand as blocks.

## Two closing rounds

The code and the guide were frozen once more, and two new agents wrote twelve new requests: a painter's invoice in German, the plan for an 80th birthday, a kuih seller in Malay, a used bicycle in
Portuguese, an apple cake, a school project in Indonesian, three moving companies, a taekwondo club in Persian, a school party in Dutch, the CV of a carer, a report of a fishers' group in Kenya, a lost
dog in French. Each was made twice in each way: by the model as it normally works, and by the same model told to think little (`effort: low`), which comes closer to a weaker one. 48 runs,
medians with the means in brackets:

| Normal effort | Read | Written | Steps | Passed | As in a chat | Seconds |
| --- | --- | --- | --- | --- | --- | --- |
| Short | 1,713 (1,725) | 4,344 (4,485) | 2 | 11,882 (11,983) | 11,882 (11,983) | 23 (23) |
| Without | 860 (854) | 5,008 (5,303) | 1 | 6,558 (6,938) | 11,764 (12,169) | 20 (22) |

| Low effort | Read | Written | Steps | Passed | As in a chat | Seconds |
| --- | --- | --- | --- | --- | --- | --- |
| Short | 1,702 (1,728) | 2,430 (2,939) | 2 | 7,940 (8,951) | 7,940 (8,951) | 18 (17) |
| Without | 778 (802) | 4,434 (4,547) | 1 | 5,519 (5,667) | 10,628 (10,617) | 18 (19) |

- With normal effort the saving was small here: 13% less written, and as many tokens in a chat. The model spent most of what it wrote on thinking about the notes. With low effort it
  wrote 45% less and passed 25% less as in a chat. In time the short way was three seconds behind with normal effort and level with low effort.
- "Without" sent the file and its answer in one step in 21 of 24 runs. Counted like that it passes fewer tokens in both rounds.
- All 24 pages of the short way were finished with the first command.
- In 9 of the 24 short runs the agent also called tools of the desktop app it ran in, such as a list of other sessions, which no other user has. Those steps are left out. With them the
  short way wrote 4,478 (4,625) with normal effort and passed 12,312 (16,277).

Eight new blind judges, three requests each:

| 12 requests each | First | Look, 1 to 5 | Use, 1 to 5 | Wrong | Invented | Left out |
| --- | --- | --- | --- | --- | --- | --- |
| Short, normal effort | 9 | 3.8 | 3.5 | 8 | 5 | 17 |
| Without, normal effort | 3 | 3.0 | 3.1 | 9 | 12 | 8 |
| Short, low effort | 8 | 3.3 | 3.4 | 7 | 5 | 29 |
| Without, low effort | 4 | 3.3 | 2.8 | 14 | 20 | 11 |

The script found 2 layout faults in 96 views, both without the tool.

What the judges named on several pages came from the tool and not from the model, so it was repaired. **These repairs came after the closing rounds. The tables above do not include them, and no
blind judge has seen them yet:**

| Found on a finished page | Now |
| --- | --- |
| The button of the lost dog called the second number, because the first had a remark behind it | The first number is the button, and the remark stands beside it with its name |
| An invitation with its date only in the last line | Date and address above the headline |
| A long programme beside an empty half of the sheet | The headline across the top, the parts in two columns |
| Candles and party flags on the page of an apple cake | A plain cake. The candles belong to birthdays (47 drawings now) |
| "Nov 21%" under a chart, which nobody had asked for | A share only for the point that the headline names, and that point is the marked one |
| A chart on a phone with the value of one column only | All the numbers stand open below it |
| A bill that hid `9 Std. x 46 EUR` in brackets | A column of its own beside the amount, and addresses in lines as on a letter |
| Two warnings in two boxes, and the best sentence of a CV as plain text | One box, and a quotation |
| The same name in the first and in the last line | Once |
| Coloured buttons for the sender's own mail address and number on an invoice | Plain lines that can still be tapped |
| "Tell Nuria by 18 January: 612 555 014" as a task whose number could not be tapped | A link |
| A missing dog on calm green, and heavy lines around one row of a comparison on a phone | A signal colour, and no lines |

The 24 sets of notes and the 208 older ones were rendered again: 696 views on a computer, a phone and paper without a real layout fault, and every changed page text was read.

Last of all, four new requests (an invoice in English, a birthday in Spanish, a library's case for more hours, a lost cat in German) went to the same model with the final guide. All four pages were
finished with the first command and without a layout fault. They were looked at by the author only and are in no table.

**One more wrong total, found late.** The mixing by script came upon a bill in which 4 x 310 € stood beside 38,50 €. On an English page the product was written as 1,240 €, and the sum then read it as
1.24. The same happened with 4 x CHF 310 beside CHF 38.50 on a German page, with dollars on a Spanish or Indonesian one, and in the budget of a plan, where the wrong sum even replaced a right one of
the author. The product is now written with the signs the author uses. After that the bills and proposals of the table above gave the same results as before, 1,493 more random sets were free of
wrong sums (141 bills added up again), and of the 208 older sets three changed, in the way that was meant. It is a warning as well: the scripts had passed before, and a mix nobody had thought of was still wrong.

## What this shows, and what it does not

- One small model was tested, Claude Haiku 5.5. The people this is for often have a smaller one. None was available.
- **Where the saving went:** into thinking and into the second step. The notes of the last 24 pages have 640 to 2,570 characters, a few hundred tokens. The rest of
  what the model writes on the short way is thinking, which no tool can shorten. So the saving is large where the model thinks little.
- Over all rounds the judges preferred the short way to no tool in 26 of 38 requests with normal effort, and in 34 of 50 with those of low effort. In the last two rounds
  it lost the same three requests both times, the invoice, the report with three decisions and the lost dog, and it left out more facts: 17 against 8 and 29 against 11.
- In the bare count of tokens, with file and answer in one step, a page without the tool stays cheaper.
- The judges are language models as well. They see layout and compare facts carefully, but they are no customers and no native readers.
- Between two rounds on the same requests the medians move by about 10%. A smaller difference means nothing.
- A page made without the tool holds more analysis and leaves out less. A page made with it invents less, never broke its layout in this test, prints, and marks what is missing.
