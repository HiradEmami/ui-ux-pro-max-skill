# Draft for owner decision D6; not installed

This section is a draft. It is not in the installed skill guide. Do not install it until the owner decides D6 in `docs/decisions.md`.

It is the third draft. The first (2026-12-01) began with `--describe` and a choice between 201 templates. The second (2026-12-24) let the model
write a finished example to disk, read it, rewrite its JSON and render again. That took five steps and four times the tokens of a page the model writes
by itself, so this one asks for the words only, once, in one command ([short-path-test.md](../evidence/starter-pages-2026-12-24/short-path-test.md)).

What the trials with a small model changed in this text: it became half as long; the model picks the drawing, because it does so better than a list of words does; it is
told to say what the facts mean, because pages without that line were neat and empty; and it is told to write in the person's language, because one recipe came out in English.

## Make an HTML page

When someone wants a page to share, print or look at, do not write HTML. Write its words once, as notes in simple Markdown, in this one command. It makes the design and the charts and adds up lists:

    python <skill>/scripts/render_page.py --layout KIND --facts - <<'END'
    language: that of the page, such as es
    name: who the page is from
    date: its day or period
    picture: DRAWING
    # Headline that says what the facts mean
    One or two sentences.
    - Phone: 0123 456 789

    ## Heading of a part
    - Label: value, and a few words
    ! A warning that stands out
    END

KIND: business (shop, service, club), product, menu, numbers (figures at a glance), report, compare, invoice (or quote), explainer, project (school), quiz, recipe, trip, invitation, notice (also lost and found), memorial, person (CV), plan (tasks, meeting notes) or links.

DRAWING: bike birthday bridge books bread cake camera candle car cat chart city cleaning clothes coffee dog energy fitness football graduation guitar health house lantern laptop meal mountain music nowruz paint party paws people phone plane planets plant rocket school science scissors sea shop tools volcano water wedding. Leave out `date:` or `picture:` where nothing fits; report, compare, numbers, plan and invoice show no picture.

Under a heading use a list, a numbered list for steps, `- [ ]` for things to tick off, `- Question? Answer`, a table or plain sentences. Lines with amounts (`- Mon: $480`) become a chart or a price list, and lines with times (`- 9:00: Doors open`) a timetable.

- compare: a table with a column for each option, and `*` behind the name of the one you recommend
- invoice: the headline only names it (`# Invoice 2026-047`). `- To: name, address`, then `- Doors: 3 x $200`, one line for each piece of work, without a total. `tax: VAT 20%` goes above the headline, and `- Deposit paid: $300` is taken off
- quiz: `1. Question?`, below it the options as `   - Venus`, with `*` behind the right one, then `   > why`

Say what the facts mean for the person: what each offer costs in all, what they should do first. Write every word in their language, labels and questions too. Use every fact they gave, but not their wishes about the page, and invent none about them; what anybody can look up, such as the names of the planets, you may add. Only what the page cannot do without stands in [brackets]. Write the command at once. Only if it answers `Fix`, correct that and run it again; otherwise the page is finished.

For a site of several pages, or one of the 201 library templates with a design theme, run
`python <skill>/scripts/render_page.py --describe` or `python <skill>/scripts/render_site.py --describe` first.
