"""Motion and accessible status for real updates supplied by a page integration."""

import json
from html import escape

from template_preset_support import check_fields, text


_STATES = (
    "loading", "refreshing", "ready", "empty", "first-item", "error", "restored",
    "exporting", "export-ready", "saving", "saved",
)

CSS = """
.motion-feedback { display: grid; gap: .6rem; }
.motion-feedback p { margin: 0; max-inline-size: 70ch; }
.motion-feedback [hidden] { display: none; }
.motion-feedback-stage { position: relative; min-block-size: var(--motion-reserve, 3rem); }
.motion-feedback[data-state="loading"] .motion-feedback-placeholder {
  display: grid;
  align-content: end;
  gap: .45rem;
  padding-block: .65rem;
}
.motion-feedback[data-state="loading"] [data-feedback-content] { display: none; }
[data-feedback-content]:empty { display: none; }
.motion-feedback-placeholder { display: none; }
.motion-feedback-placeholder span {
  display: block;
  block-size: .55rem;
  border-radius: .3rem;
  background: var(--ui-border);
}
.motion-feedback-placeholder span:nth-child(2) { max-inline-size: 64%; }
.motion-feedback .motion-feedback-control {
  display: inline-flex;
  align-items: center;
  justify-self: start;
  min-block-size: 44px;
  padding-inline: .8rem;
  border: 1px solid var(--ui-border);
  border-radius: var(--ui-control-radius);
  background: var(--ui-muted);
  color: var(--ui-muted-text);
  font: inherit;
}
.motion-feedback .motion-feedback-control:disabled { opacity: .7; }
.motion-feedback .motion-feedback-control[hidden] { display: none; }
.motion-feedback-notice { display: grid; justify-items: start; gap: .45rem; }
.motion-feedback-notice[hidden] { display: none; }
.motion-feedback progress { max-inline-size: 100%; }
.motion-feedback [aria-busy="true"] { cursor: progress; }
@media screen and (prefers-reduced-motion: no-preference) {
  .motion-feedback[data-state="ready"] .motion-feedback-stage,
  .motion-feedback[data-state="export-ready"] a:not([hidden]),
  .motion-feedback[data-state="saved"] [data-feedback-message] {
    animation: uipro-motion-entry var(--motion-base) var(--motion-ease);
  }
  [data-motion-emphasis] { animation: uipro-motion-emphasis 380ms var(--motion-ease); }
}
@media screen and (prefers-reduced-motion: reduce) {
  .motion-feedback-stage progress:indeterminate:not([hidden]) {
    position: absolute;
    inline-size: 1px;
    block-size: 1px;
    clip-path: inset(50%);
  }
  .motion-feedback-stage:has(progress:indeterminate:not([hidden]))::after {
    content: "";
    display: block;
    inline-size: 3rem;
    block-size: .25rem;
    margin-block-start: .5rem;
    border-radius: .15rem;
    background: var(--color-primary);
  }
}
"""


SCRIPT = r"""
(() => {
  const busy = new Set(["loading", "refreshing", "exporting", "saving"]);
  const marked = new WeakMap();

  function emphasize(item, panel) {
    if (!(item instanceof HTMLElement) || !item.isConnected || !item.closest("main") ||
        item.closest("main") !== panel.closest("main")) return;
    clearTimeout(marked.get(item));
    item.setAttribute("data-motion-emphasis", "");
    marked.set(item, setTimeout(() => {
      item.removeAttribute("data-motion-emphasis");
      marked.delete(item);
    }, 420));
  }

  function startNotice(notice) {
    const bar = notice.querySelector("progress");
    const toggle = notice.querySelector("button");
    let remaining = bar.max * 1000;
    let elapsedAt = performance.now();
    let paused = false;
    let timer = 0;
    const update = () => {
      const now = performance.now();
      if (!paused && !notice.matches(":focus-within")) remaining = Math.max(0, remaining - (now - elapsedAt));
      elapsedAt = now;
      bar.value = remaining / 1000;
      if (remaining === 0) {
        notice.hidden = true;
        clearInterval(timer);
      }
    };
    toggle.addEventListener("click", () => {
      update();
      paused = !paused;
      toggle.textContent = paused ? toggle.dataset.resume : toggle.dataset.pause;
    });
    notice.addEventListener("focusin", () => { elapsedAt = performance.now(); });
    notice.addEventListener("focusout", () => { elapsedAt = performance.now(); });
    timer = setInterval(update, 125);
  }

  for (const panel of document.querySelectorAll("[data-motion-feedback]")) {
    const messages = JSON.parse(panel.dataset.motionFeedback);
    const message = panel.querySelector("[data-feedback-message]");
    const retry = panel.querySelector("[data-feedback-retry]");
    const download = panel.querySelector("[data-feedback-download]");
    const progress = panel.querySelector("[data-feedback-busy]");
    const content = panel.querySelector("[data-feedback-content]");
    let objectUrl;
    let retrying = false;
    let updateCount = 0;

    function clearDownload() {
      if (objectUrl) URL.revokeObjectURL(objectUrl);
      objectUrl = undefined;
      if (download) {
        download.removeAttribute("href");
        download.hidden = true;
      }
    }
    function show(detail) {
      if (!detail || !Object.hasOwn(messages, detail.state)) return;
      const state = detail.state;
      updateCount += 1;
      if (state !== "loading" && state !== "refreshing") retrying = false;
      panel.dataset.state = state;
      progress.hidden = !busy.has(state);
      if (retry) {
        const focused = document.activeElement === retry;
        retry.hidden = state !== "error" && !retrying;
        retry.disabled = retrying;
        if (focused && (retry.hidden || retry.disabled)) message.focus({preventScroll: true});
      }
      message.textContent = messages[state];
      if (typeof detail.content === "string") content.textContent = detail.content;
      clearDownload();
      if (state === "export-ready" && download && detail.file instanceof Blob) {
        objectUrl = URL.createObjectURL(detail.file);
        download.href = objectUrl;
        download.download = typeof detail.filename === "string" && detail.filename.trim()
          ? detail.filename.slice(0, 160) : "export";
        download.hidden = false;
      }
      if (state === "first-item" || state === "restored") emphasize(detail.item, panel);
    }
    panel.addEventListener("uipro:feedback", event => {
      if (event.target === panel) show(event.detail);
    });
    retry?.addEventListener("click", () => {
      const before = updateCount;
      retrying = true;
      const handled = !panel.dispatchEvent(new CustomEvent("uipro:retry", {bubbles: true, cancelable: true}));
      if (!handled) {
        location.reload();
      } else if (before === updateCount) {
        if (Object.hasOwn(messages, "loading")) show({state: "loading"});
        else retrying = false;
      }
    });
    if (retry && panel.dataset.state === "error") retry.hidden = false;
    const connection = panel.querySelector("[data-feedback-connection]");
    if (connection) {
      const update = event => {
        connection.textContent = navigator.onLine
          ? (event ? connection.dataset.online : "") : connection.dataset.offline;
      };
      update();
      addEventListener("online", update);
      addEventListener("offline", update);
    }
    const notice = panel.querySelector("[data-feedback-notice]");
    if (notice) {
      notice.querySelector("button").hidden = false;
      notice.querySelector("progress").hidden = false;
      startNotice(notice);
    }
    addEventListener("pagehide", event => { if (!event.persisted) clearDownload(); });
  }
})();
"""


def _timed_notice(data):
    check_fields(data, ("message", "seconds", "pause_label", "resume_label", "time_label"), field="Timed notice")
    seconds = data["seconds"]
    if type(seconds) is not int or not 5 <= seconds <= 86400:
        raise ValueError("Timed notice.seconds must be between 5 and 86400.")
    message = text(data["message"], "Timed notice.message")
    pause = text(data["pause_label"], "Timed notice.pause_label")
    resume = text(data["resume_label"], "Timed notice.resume_label")
    time = text(data["time_label"], "Timed notice.time_label")
    return (
        f'<div class="motion-feedback-notice" data-feedback-notice><p>{message}</p>'
        f'<progress max="{seconds}" value="{seconds}" aria-label="{time}" hidden></progress>'
        '<button type="button" class="motion-feedback-control" '
        f'data-pause="{pause}" data-resume="{resume}" hidden>{pause}</button></div>'
    )


def render(data, section_id, _rtl):
    check_fields(
        data, ("messages", "activity_label"),
        ("initial", "initial_content", "retry_label", "download_label", "connection", "notice", "reserve_lines"),
        "Motion feedback",
    )
    messages = data["messages"]
    check_fields(messages, (), _STATES, "Motion feedback.messages")
    if not messages:
        raise ValueError("Motion feedback.messages needs at least one state label.")
    for state, message in messages.items():
        text(message, f"Motion feedback.messages.{state}")
    initial = data.get("initial", "idle")
    if not isinstance(initial, str) or initial != "idle" and initial not in messages:
        raise ValueError("Motion feedback.initial must name a configured state.")
    lines = data.get("reserve_lines", 2)
    if type(lines) is not int or not 1 <= lines <= 12:
        raise ValueError("Motion feedback.reserve_lines must be between 1 and 12.")
    activity = text(data["activity_label"], "Motion feedback.activity_label")
    initial_content = text(data["initial_content"], "Motion feedback.initial_content") if "initial_content" in data else ""
    attrs = escape(json.dumps(messages, ensure_ascii=False), quote=True)
    first = escape(messages.get(initial, ""))
    retry = download = connection = notice = ""
    if "retry_label" in data:
        label = text(data["retry_label"], "Motion feedback.retry_label")
        retry = f'<button type="button" class="motion-feedback-control" data-feedback-retry hidden>{label}</button>'
    if "download_label" in data:
        label = text(data["download_label"], "Motion feedback.download_label")
        download = f'<a class="motion-feedback-control" data-feedback-download hidden>{label}</a>'
    if "connection" in data:
        labels = data["connection"]
        check_fields(labels, ("online", "offline"), field="Motion feedback.connection")
        online = text(labels["online"], "Motion feedback.connection.online")
        offline = text(labels["offline"], "Motion feedback.connection.offline")
        connection = f'<p role="status" data-feedback-connection data-online="{online}" data-offline="{offline}"></p>'
    if "notice" in data:
        notice = _timed_notice(data["notice"])
    busy = "" if initial in {"loading", "refreshing", "exporting", "saving"} else " hidden"
    placeholder = "<span></span>" * lines
    return (
        f'<div class="motion-feedback" id="{section_id}-feedback" data-motion-feedback="{attrs}" '
        f'data-state="{initial}" style="--motion-reserve:{lines * 1.5}rem">'
        '<div class="motion-feedback-stage">'
        f'<p role="status" tabindex="-1" data-feedback-message>{first}</p>'
        f'<div class="motion-feedback-placeholder" aria-hidden="true">{placeholder}</div>'
        f'<div data-feedback-content>{initial_content}</div>'
        f'<progress aria-label="{activity}" data-feedback-busy{busy}></progress></div>'
        f'{retry}{download}{connection}{notice}</div>'
    )
