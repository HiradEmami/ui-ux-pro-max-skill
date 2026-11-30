"""A countdown timer with manual controls and optional page actions."""

from template_locale import language_tag, ui_copy, ui_language
from template_preset_locale import PRESET_COPY
from template_presentation import is_section_key
from template_preset_support import check_fields, text


_MAX_SECONDS = 365 * 24 * 60 * 60
_SECTION_PREFIX = "template-section-"
_DIGITS = {
    "ar": str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩"),
    "fa": str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹"),
}


CSS = """
.template-preset-timer .preset-timer-description {
  white-space: pre-wrap;
}
.template-preset-timer .preset-timer-display {
  display: block;
  inline-size: fit-content;
  max-inline-size: 100%;
  margin-block: .5rem 1rem;
  font-size: clamp(1.5rem, 7vw, 2.75rem);
  font-weight: 700;
  font-variant-numeric: tabular-nums;
  line-height: 1.15;
}
.template-preset-timer .preset-timer-controls {
  display: flex;
  flex-wrap: wrap;
  gap: .5rem;
}
.template-preset-timer .preset-timer-controls[hidden] { display: none; }
.template-preset-timer .preset-timer-controls button {
  min-block-size: 44px;
  min-inline-size: 44px;
  max-inline-size: 100%;
  padding: .45rem .85rem;
  border: 1px solid var(--color-foreground);
  border-radius: .5rem;
  background: var(--color-card);
  color: var(--color-card-foreground);
  font: inherit;
  cursor: pointer;
}
.template-preset-timer .preset-timer-controls button:hover:not([aria-disabled="true"]) {
  background: var(--color-muted);
  color: var(--color-muted-foreground);
}
.template-preset-timer .preset-timer-controls button[aria-disabled="true"] {
  opacity: .65;
  cursor: default;
}
.template-preset-timer .preset-timer-status {
  min-block-size: 1.5em;
  margin-block: .65rem 0;
}
"""


SCRIPT = r"""
(() => {
  const actionStarts = new Map();
  const overlayStarts = new Map();
  const refreshTimers = [];

  for (const timer of document.querySelectorAll("[data-preset-timer]")) {
    const section = timer.closest(".template-preset-timer");
    const display = timer.querySelector("[data-timer-display]");
    const controls = timer.querySelector("[data-timer-controls]");
    const startButton = timer.querySelector("[data-timer-start]");
    const pauseButton = timer.querySelector("[data-timer-pause]");
    const resetButton = timer.querySelector("[data-timer-reset]");
    const status = timer.querySelector("[data-timer-status]");
    const fallback = timer.querySelector("[data-timer-fallback]");
    if (!section || !display || !controls || !startButton || !pauseButton || !resetButton || !status || !fallback) {
      continue;
    }

    const durationSeconds = Number(timer.dataset.timerSeconds);
    const duration = durationSeconds * 1000;
    const digits = new Intl.NumberFormat(timer.lang || "en", {minimumIntegerDigits: 2, useGrouping: false});
    let remaining = duration;
    let deadline = null;
    let timeout = null;
    let shownSeconds = -1;

    function show() {
      const seconds = Math.ceil(remaining / 1000);
      if (seconds === shownSeconds) return;
      shownSeconds = seconds;
      display.textContent = [
        Math.floor(seconds / 3600),
        Math.floor(seconds / 60) % 60,
        seconds % 60,
      ].map(value => digits.format(value)).join(":");
    }

    function state(name, message = "") {
      timer.dataset.timerState = name;
      status.textContent = message;
      startButton.setAttribute("aria-disabled", String(name === "running"));
      pauseButton.setAttribute("aria-disabled", String(name !== "running"));
      resetButton.setAttribute("aria-disabled", String(name === "ready"));
    }

    function tick() {
      clearTimeout(timeout);
      if (deadline === null) return;
      remaining = Math.max(0, deadline - Date.now());
      show();
      if (remaining === 0) {
        deadline = null;
        state("complete", timer.dataset.timerComplete);
        section.dispatchEvent(new CustomEvent("uipro:timer-complete", {
          bubbles: true,
          detail: {section: section.id, key: section.id.slice("template-section-".length), durationSeconds},
        }));
        return;
      }
      timeout = setTimeout(tick, remaining % 1000 || 1000);
    }

    function start() {
      if (deadline !== null) return;
      if (remaining === 0) remaining = duration;
      deadline = Date.now() + remaining;
      state("running", timer.dataset.timerRunning);
      tick();
    }

    function pause() {
      if (deadline === null) return;
      tick();
      if (deadline === null) return;
      clearTimeout(timeout);
      deadline = null;
      state("paused", timer.dataset.timerPaused);
    }

    function reset() {
      if (timer.dataset.timerState === "ready") return;
      clearTimeout(timeout);
      deadline = null;
      remaining = duration;
      show();
      state("ready", timer.dataset.timerReset);
    }

    startButton.addEventListener("click", start);
    pauseButton.addEventListener("click", pause);
    resetButton.addEventListener("click", reset);
    actionStarts.set("#" + section.id, start);
    if (timer.dataset.timerOverlay) {
      const starts = overlayStarts.get(timer.dataset.timerOverlay) || [];
      starts.push(start);
      overlayStarts.set(timer.dataset.timerOverlay, starts);
    }
    refreshTimers.push(tick);
    show();
    state("ready");
    controls.hidden = false;
    fallback.hidden = true;
  }

  document.addEventListener("click", event => {
    if (event.defaultPrevented || event.button !== 0 ||
        event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
    const link = event.target?.closest?.("a[data-preset-action]");
    actionStarts.get(link?.getAttribute("href"))?.();
  });
  document.addEventListener("uipro:overlay-action", event => {
    for (const start of overlayStarts.get(event.detail?.section) || []) start();
  });
  document.addEventListener("visibilitychange", () => {
    if (!document.hidden) refreshTimers.forEach(tick => tick());
  });
})();
"""


_COPY = {
    **PRESET_COPY['timer'],
    False: {
        "start": "Start",
        "pause": "Pause",
        "reset": "Reset",
        "running": "Timer started.",
        "paused": "Timer paused.",
        "reset_status": "Timer reset.",
        "complete": "Time is up.",
        "fallback": "Turn on JavaScript to run this timer.",
    },
    True: {
        "start": "شروع",
        "pause": "مکث",
        "reset": "بازنشانی",
        "running": "تایمر شروع شد.",
        "paused": "تایمر در حالت مکث است.",
        "reset_status": "تایمر بازنشانی شد.",
        "complete": "زمان به پایان رسید.",
        "fallback": "برای اجرای تایمر، جاوااسکریپت را فعال کنید.",
    },
}


def render(data, section_id, rtl):
    check_fields(data, ("duration_seconds",), ("description", "start_on_overlay"), field="Timer")
    duration = data["duration_seconds"]
    if type(duration) is not int or not 1 <= duration <= _MAX_SECONDS:
        raise ValueError(f"Timer.duration_seconds must be an integer between 1 and {_MAX_SECONDS}.")

    overlay_attr = ""
    if "start_on_overlay" in data:
        key = data["start_on_overlay"]
        if not is_section_key(key):
            raise ValueError("Timer.start_on_overlay must be a valid section key.")
        overlay_attr = f' data-timer-overlay="{_SECTION_PREFIX}{key}"'

    language = ui_language(rtl)
    author_language = language_tag(rtl)
    author_attributes = f' lang="{author_language}"' if author_language != language else ""
    description = ""
    if "description" in data:
        description = f'<p class="preset-timer-description"{author_attributes}>{text(data["description"], "Timer.description")}</p>'

    copy = ui_copy(rtl, _COPY)
    hours, rest = divmod(duration, 3600)
    minutes, seconds = divmod(rest, 60)
    display = f"{hours:02}:{minutes:02}:{seconds:02}"
    if language in _DIGITS:
        display = display.translate(_DIGITS[language])

    return (
        f'<div data-preset-timer lang="{language}" data-timer-seconds="{duration}"{overlay_attr} '
        f'data-timer-running="{copy["running"]}" data-timer-paused="{copy["paused"]}" '
        f'data-timer-reset="{copy["reset_status"]}" data-timer-complete="{copy["complete"]}">'
        f'{description}<span class="preset-timer-display" data-timer-display role="timer" '
        f'aria-live="off" dir="ltr">{display}</span>'
        '<div class="preset-timer-controls" data-timer-controls hidden>'
        f'<button type="button" data-timer-start>{copy["start"]}</button>'
        f'<button type="button" data-timer-pause>{copy["pause"]}</button>'
        f'<button type="button" data-timer-reset>{copy["reset"]}</button>'
        '</div><p class="preset-timer-status" data-timer-status role="status"></p>'
        f'<p data-timer-fallback>{copy["fallback"]}</p></div>'
    )
