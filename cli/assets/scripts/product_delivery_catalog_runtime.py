"""Progressive search, reading position, and print controls for the delivery catalog."""

STYLE = """
.product-delivery-book .book-masthead {
  background: var(--color-background);
}
.product-delivery-book .book-pages > .book-sheet { scroll-margin-block-start: 1rem; }
@media (min-width: 52rem) {
  .product-delivery-book .book-masthead {
    position: sticky;
    inset-block-start: 0;
    z-index: 2;
  }
  .product-delivery-book .book-pages > .book-sheet,
  .product-delivery-book .book-side-index {
    --book-clearance: calc(var(--book-masthead-height, 4.5rem) + 1rem);
    scroll-margin-block-start: var(--book-clearance);
  }
  .product-delivery-book .book-side-index {
    inset-block-start: var(--book-clearance);
    max-block-size: calc(100dvh - var(--book-clearance) - 1rem);
  }
}
.product-delivery-book .book-tools {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: .35rem .85rem;
}
.product-delivery-book .book-print {
  min-block-size: 44px;
  padding: .45rem .75rem;
  border: 1px solid var(--color-border);
  border-radius: .4rem;
  color: inherit;
  background: var(--color-card);
  font: inherit;
  cursor: pointer;
}
.product-delivery-book .book-progress {
  display: block;
  flex: 0 0 100%;
  inline-size: 100%;
  block-size: .15rem;
  border: 0;
  appearance: none;
  color: var(--color-primary);
  background: var(--color-border);
  accent-color: var(--color-primary);
}
.product-delivery-book .book-progress::-webkit-progress-bar { background: var(--color-border); }
.product-delivery-book .book-progress::-webkit-progress-value { background: var(--color-primary); }
.product-delivery-book .book-progress::-moz-progress-bar { background: var(--color-primary); }
.product-delivery-book .book-search {
  display: grid;
  gap: .35rem;
  padding-block-end: .7rem;
}
.product-delivery-book .book-search input {
  box-sizing: border-box;
  inline-size: 100%;
  min-block-size: 44px;
  padding: .45rem .6rem;
  border: 1px solid var(--color-border);
  border-radius: .4rem;
  background: var(--color-card);
  color: var(--color-card-foreground);
  font: inherit;
}
.product-delivery-book .book-search-status:empty { display: none; }
.product-delivery-book :is(.book-print,.book-search input):focus-visible {
  outline: 3px solid var(--color-ring);
  outline-offset: 2px;
}
.product-delivery-book .book-index [hidden] { display: none !important; }
.product-delivery-book .book-index a[aria-current="page"] {
  background: var(--color-muted);
  color: var(--color-muted-foreground);
  box-shadow: inset 2px 0 var(--color-primary);
  font-weight: 700;
}
.product-delivery-book:dir(rtl) .book-index a[aria-current="page"] {
  box-shadow: inset -2px 0 var(--color-primary);
}
"""

SCRIPT = r"""
(() => {
  const book = document.querySelector('[data-specimen="product-delivery-catalog"]');
  if (!book) return;

  const {bookUiLanguage, bookSearch, bookEmpty, bookPrint, bookProgress} = book.dataset;
  const format = new Intl.NumberFormat(bookUiLanguage);
  const masthead = book.querySelector(".book-masthead");
  const sheets = Array.from(book.querySelectorAll(".book-pages > .book-sheet"));
  if (!masthead || !sheets.length) return;
  const paginated = window.CSS?.supports("selector(:has(*))");

  const toolbar = document.createElement("div");
  toolbar.className = "book-tools";
  toolbar.lang = bookUiLanguage;
  const count = masthead.querySelector("p") || document.createElement("p");
  count.dir = "ltr";
  const print = document.createElement("button");
  print.className = "book-print";
  print.type = "button";
  print.textContent = bookPrint;
  print.addEventListener("click", async () => {
    if (print.hasAttribute("aria-busy")) return;
    const pending = Array.from(book.querySelectorAll("img")).filter(image => !image.complete);
    if (pending.length) {
      print.setAttribute("aria-busy", "true");
      let timeout;
      try {
        await Promise.race([
          Promise.allSettled(pending.map(image => {
            image.loading = "eager";
            return image.decode();
          })),
          new Promise(resolve => { timeout = setTimeout(resolve, 1200); }),
        ]);
      } finally {
        clearTimeout(timeout);
        print.removeAttribute("aria-busy");
      }
    }
    window.print();
  });
  toolbar.append(count, print);

  const progress = document.createElement("progress");
  progress.className = "book-progress";
  progress.max = sheets.length;
  progress.lang = bookUiLanguage;
  progress.setAttribute("aria-label", bookProgress);
  masthead.append(toolbar, progress);

  function measureMasthead() {
    book.style.setProperty("--book-masthead-height", masthead.getBoundingClientRect().height + "px");
  }
  measureMasthead();
  if ("ResizeObserver" in window) new ResizeObserver(measureMasthead).observe(masthead);

  function searchable(value) {
    return value.normalize("NFKD").toLowerCase().replace(/\p{M}/gu, "")
      .replace(/[يى]/gu, "ی").replace(/ك/gu, "ک").replace(/\s+/gu, " ").trim();
  }

  const records = new Map(sheets.map(sheet => ["#" + sheet.id, searchable(sheet.textContent)]));
  const initialOpen = new Map();
  const controls = Array.from(book.querySelectorAll(".book-index"), (navigation, index) => {
    const search = document.createElement("div");
    search.className = "book-search";
    search.lang = bookUiLanguage;
    const label = document.createElement("label");
    const input = document.createElement("input");
    input.type = "search";
    input.id = "book-search-" + (index + 1);
    label.htmlFor = input.id;
    label.textContent = bookSearch;
    const status = document.createElement("p");
    status.className = "book-search-status";
    status.setAttribute("role", "status");
    search.append(label, input, status);
    navigation.prepend(search);
    input.addEventListener("input", () => filter(input.value));
    const chapters = Array.from(navigation.querySelectorAll("details"), chapter => ({
      chapter,
      links: Array.from(chapter.querySelectorAll('a[href^="#book-page-"]'))
    }));
    const mobileIndex = navigation.closest(".book-mobile-index");
    if (mobileIndex) {
      navigation.addEventListener("click", event => {
        if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
        if (event.target.closest('a[href^="#"]')) mobileIndex.open = false;
      });
    }
    return {navigation, input, status, chapters};
  });

  function filter(value) {
    const terms = searchable(value).split(" ").filter(Boolean);
    for (const {input, status, chapters} of controls) {
      if (input.value !== value) input.value = value;
      let found = false;
      for (const {chapter, links} of chapters) {
        if (terms.length && !initialOpen.has(chapter)) initialOpen.set(chapter, chapter.open);
        let chapterMatch = false;
        for (const link of links) {
          const record = records.get(link.getAttribute("href")) || "";
          const match = terms.every(term => record.includes(term));
          link.closest("li").hidden = !match;
          chapterMatch ||= match;
        }
        chapter.hidden = !chapterMatch;
        if (terms.length) chapter.open = chapterMatch;
        else if (initialOpen.has(chapter)) {
          chapter.open = initialOpen.get(chapter);
          initialOpen.delete(chapter);
        }
        found ||= chapterMatch;
      }
      status.textContent = terms.length && !found ? bookEmpty : "";
    }
  }

  let activePage = -1;
  function markPage(active) {
    if (activePage === active) return;
    activePage = active;
    const hash = "#" + sheets[active].id;
    count.textContent = format.format(active + 1) + " / " + format.format(sheets.length);
    for (const {navigation, input} of controls) {
      for (const link of navigation.querySelectorAll("a[href]")) {
        if (link.getAttribute("href") === hash) {
          link.setAttribute("aria-current", "page");
          const chapter = link.closest("details");
          if (chapter && navigation.contains(chapter) && !input.value.trim()) chapter.open = true;
        } else link.removeAttribute("aria-current");
      }
    }
  }

  function route() {
    const target = document.getElementById(location.hash.slice(1))?.closest(".book-sheet");
    const index = Math.max(0, sheets.indexOf(target));
    markPage(index);
    progress.value = index;
  }

  function readingProgress() {
    let index = activePage;
    if (!paginated) {
      const clearance = Math.min(masthead.getBoundingClientRect().height + 24, innerHeight * .45);
      const next = sheets.findIndex(sheet => sheet.getBoundingClientRect().top > clearance);
      index = next === -1 ? sheets.length - 1 : Math.max(0, next - 1);
    }
    const {top, height} = sheets[index].getBoundingClientRect();
    const position = Math.min(1, Math.max(0, (innerHeight - top) / Math.max(1, height)));
    markPage(index);
    progress.value = index + position;
  }
  let scheduled = false;
  function scheduleReadingProgress() {
    if (scheduled) return;
    scheduled = true;
    requestAnimationFrame(() => {
      scheduled = false;
      readingProgress();
    });
  }

  book.addEventListener("click", event => {
    const paging = event.target.closest?.(".book-paging a");
    if (!paging || event.defaultPrevented || event.button ||
        event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
    const destination = document.getElementById(paging.hash.slice(1));
    if (!sheets.includes(destination)) return;
    for (const sheet of sheets) delete sheet.dataset.bookTurn;
    destination.dataset.bookTurn = paging.classList.contains("book-next") ? "forward" : "back";
  });
  window.addEventListener("hashchange", () => {
    route();
    scheduleReadingProgress();
  });
  window.addEventListener("scroll", scheduleReadingProgress, {passive: true});
  window.addEventListener("resize", scheduleReadingProgress);
  route();
  scheduleReadingProgress();
})();
"""
