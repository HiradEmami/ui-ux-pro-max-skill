"use strict";

window.attachCommandPicker = function (launcher, findCommands) {
  const labels = {
    en: {title: "Commands", search: "Search commands", close: "Close", empty: "No commands match."},
    fa: {title: "فرمان‌ها", search: "جست‌وجوی فرمان‌ها", close: "بستن", empty: "فرمانی پیدا نشد."}
  };
  const dialog = document.createElement("dialog");
  dialog.id = "command-picker";
  dialog.className = "command-picker";
  dialog.setAttribute("aria-labelledby", "command-picker-title");
  dialog.innerHTML = [
    '<div class="command-picker-header">',
    '  <h2 id="command-picker-title"></h2>',
    '  <button class="button secondary" type="button" id="command-picker-close"></button>',
    '</div>',
    '<div class="command-picker-field">',
    '  <label for="command-picker-search"></label>',
    '  <input type="search" id="command-picker-search" role="combobox" aria-autocomplete="list"',
    '    aria-controls="command-picker-results" aria-expanded="false" autocomplete="off" dir="auto">',
    '</div>',
    '<ul id="command-picker-results" role="listbox" aria-labelledby="command-picker-title"></ul>',
    '<p class="command-picker-empty" role="status" hidden></p>'
  ].join("\n");
  document.body.append(dialog);
  launcher.setAttribute("aria-controls", dialog.id);

  const heading = dialog.querySelector("h2");
  const search = dialog.querySelector("input");
  const close = dialog.querySelector("button");
  const list = dialog.querySelector("ul");
  const empty = dialog.querySelector(".command-picker-empty");
  const normalize = value => value.normalize("NFKC").toLowerCase().replace(/[\s\u200b-\u200d]+/g, " ").trim();
  let commands = [];
  let matches = [];
  let index = 0;
  let returnFocus = launcher;

  function highlight(next, scroll = false) {
    const previous = list.children[index];
    index = next;
    const options = [...list.children];
    options.forEach((option, position) => option.setAttribute("aria-selected", String(position === index)));
    const active = options[index];
    if (active) {
      search.setAttribute("aria-activedescendant", active.id);
      if (scroll) active.scrollIntoView({block: "nearest"});
      if (previous && previous !== active) {
        const offset = previous.getBoundingClientRect().top - active.getBoundingClientRect().top;
        active.style.setProperty("--command-marker-offset", Math.max(-56, Math.min(56, offset)) + "px");
      } else {
        active.style.removeProperty("--command-marker-offset");
      }
    } else {
      search.removeAttribute("aria-activedescendant");
    }
  }

  function render() {
    const query = normalize(search.value);
    const terms = query ? query.split(" ") : [];
    const filtered = commands.filter(command => terms.every(term => command.haystack.includes(term)));
    const exact = query ? filtered.findIndex(command => command.key === query || command.title === query) : -1;
    if (exact > 0) filtered.unshift(...filtered.splice(exact, 1));
    matches = filtered.slice(0, 12);
    const options = matches.map(({label, kind}, position) => {
      const option = document.createElement("li");
      option.id = "command-result-" + position;
      option.setAttribute("role", "option");
      option.dataset.index = String(position);
      const title = document.createElement("span");
      title.dir = "auto";
      title.textContent = label;
      const type = document.createElement("small");
      type.textContent = kind;
      option.append(title, type);
      return option;
    });
    list.replaceChildren(...options);
    list.hidden = matches.length === 0;
    empty.hidden = matches.length !== 0;
    search.setAttribute("aria-expanded", String(matches.length !== 0));
    highlight(0);
    list.scrollTop = 0;
  }

  function open(trigger) {
    if (launcher.disabled || document.querySelector("dialog[open]")) return false;
    returnFocus = trigger instanceof HTMLElement && trigger !== document.body ? trigger : launcher;
    const copy = document.documentElement.lang === "fa" ? labels.fa : labels.en;
    heading.textContent = copy.title;
    dialog.querySelector("label").textContent = copy.search;
    close.textContent = copy.close;
    empty.textContent = copy.empty;
    commands = findCommands().map(command => ({
      ...command,
      key: normalize(command.key),
      title: normalize(command.label),
      haystack: normalize([command.key, command.label, command.kind, command.search].join(" "))
    }));
    search.value = "";
    render();
    dialog.showModal();
    search.focus();
    return true;
  }

  function dismiss() {
    dialog.close();
    search.setAttribute("aria-expanded", "false");
    search.removeAttribute("aria-activedescendant");
    if (returnFocus.isConnected) returnFocus.focus();
  }

  function invoke(position) {
    const command = matches[position];
    if (!command) return;
    dismiss();
    command.run();
  }

  launcher.addEventListener("click", () => open(launcher));
  close.addEventListener("click", dismiss);
  dialog.addEventListener("cancel", event => {
    event.preventDefault();
    dismiss();
  });
  search.addEventListener("input", render);
  search.addEventListener("keydown", event => {
    if (event.defaultPrevented || event.isComposing || event.ctrlKey || event.metaKey || event.altKey || event.shiftKey) return;
    if (event.key === "Escape") {
      event.preventDefault();
      dismiss();
    } else if (event.key === "Enter") {
      event.preventDefault();
      invoke(index);
    } else if (matches.length && (event.key === "ArrowDown" || event.key === "ArrowUp")) {
      event.preventDefault();
      const step = event.key === "ArrowDown" ? 1 : -1;
      highlight((index + step + matches.length) % matches.length, true);
    }
  });
  list.addEventListener("click", event => {
    const option = event.target.closest("[role='option']");
    if (option) invoke(Number(option.dataset.index));
  });
  document.addEventListener("keydown", event => {
    if (event.defaultPrevented || event.isComposing || event.repeat || event.altKey || event.shiftKey
        || !(event.ctrlKey || event.metaKey) || event.key.toLowerCase() !== "k") return;
    const target = event.target;
    if (target instanceof Element
        && (target.isContentEditable || target.closest("input, textarea, select, [role='textbox']"))) return;
    if (open(document.activeElement)) event.preventDefault();
  });
};
