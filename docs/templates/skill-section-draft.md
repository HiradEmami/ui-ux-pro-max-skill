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
    date: its day, with the time
    picture: DRAWING
    # Headline that says what the facts mean
    One or two sentences.
    - Phone: 0123 456 789

    ## Heading of a part
    - Label: value, and a few words
    ! A warning that stands out
    END

KIND: business (shop, service, club), product, menu, numbers (figures at a glance), report, compare, invoice (or quote), explainer, project (school), quiz, recipe, trip, invitation, notice (also lost and found), memorial, person (CV), plan (tasks, meeting notes) or links.

DRAWING: bike birthday bonfire bridge books bread cake camera candle car cat chart city cleaning clothes coffee dog energy fitness flowers football graduation guitar health house laptop meal mountain music nowruz paint party paws people phone plane planets plant plug ramadan rocket school science scissors sea shop tap tools volcano water wedding. Leave out `date:` when they named none, and `picture:` where nothing fits; add `color:` when they wish for one, any word or hex code (`navy`, `#B8500C` for autumn, `black and white`); report, compare, numbers, plan, invoice, person and memorial show no picture.

Under a heading use a list, a numbered list for steps, `- [ ]` for things to tick off, `- Question? Answer`, a table or plain sentences. Lines with amounts (`- Mon: $480`) become a chart or a price list, and lines with times (`- 9:00: Doors open`) a timetable.

- compare: a table with a column for each option, and `*` behind the name of the one you recommend
- invoice: the headline only names it (`# Invoice 2026-047`). `- To: name, address`, then `- Doors: 3 x $200`, one line for each piece of work, without a total. `tax: VAT 20%` (or `tax: none`) goes above the headline. `- Deposit paid: $300` is taken off. A discount is a line of its own: `- Discount: 10%` for everything, `- Doors discount: 10%` for that one line, never a remark in another line or only in a sentence
- notice: day and hours go into the headline or the first sentence, and what people must do comes next. For a lost animal the headline is only `# Lost: our cat Tom`. `strips: 0123 456 789` above it adds strips to tear off, if they want them
- invitation: `name:` says who invites, and who they are (`Grandparents Kamla and Suresh`)
- memorial: the headline is only the name. A line such as "With great sadness we announce the death of" stands above it, before the `#`. Below it come the dates, and what the person was to whom. `name:` is the family, who sign at the end
- person: jobs before school, the newest first
- quiz: `1. Question?`, below it the options as `   - Venus`, with `*` behind the right one, then `   > why`

In a comparison, a report or a plan, say what the facts mean: what each offer costs in all, what to do next. Work such sums out before you write them. Write every word in their language, labels and questions too. Use every fact they gave, each once, the small ones too: who somebody is to whom, the day of the week, "from" and "until", what it was before. Invent none about them, no date either. What they say about the page itself, such as its look or where it will hang, does not stand on it; what anybody can look up, such as the names of the planets, you may add. Only what the page cannot do without stands in [brackets]. Write the command at once. Then compare each total it worked out with the person's numbers. If one is wrong, or if it answers `Fix`, correct the notes and run it again; otherwise the page is finished.

For a site of several pages, or one of the 201 library templates with a design theme, run
`python <skill>/scripts/render_page.py --describe` or `python <skill>/scripts/render_site.py --describe` first.
