"""Motion for reports, overlays, and optional content sections."""

MOTION_CSS = """
.product-delivery-book .book-index a[aria-current="page"] { position: relative; box-shadow: none; }
.book-index a[aria-current="page"]::before {
  position: absolute;
  inset-block: .45em;
  inset-inline-start: 0;
  inline-size: 2px;
  border-radius: 1px;
  background: currentColor;
  content: "";
}
.book-evidence-rail:target { outline: 2px solid var(--color-ring); outline-offset: .25rem; }
.book-evidence-rail { scroll-margin-block-start: var(--book-clearance, 1rem); }
.book-evidence-link { display: inline-flex; align-items: center; min-block-size: 44px; }
.book-footnote { margin-block: .5rem; }
.book-footnote summary { min-block-size: 44px; align-content: center; cursor: pointer; }
.book-print[aria-busy="true"] { cursor: progress; }
.book-print[aria-busy="true"]::after { content: " …"; }
.preset-tabs-controls[role="tablist"] { position: relative; }
.preset-tabs-indicator {
  position: absolute;
  inset: 0 auto auto 0;
  block-size: 3px;
  inline-size: var(--tab-width, 0);
  translate: var(--tab-x, 0) var(--tab-y, 0);
  background: var(--ui-action);
  border-radius: 99px;
  pointer-events: none;
}
[data-overlay-refocused]:focus {
  outline: 3px solid var(--color-ring);
  outline-offset: 2px;
}
[data-copy-succeeded]::before { content: "✓"; margin-inline-end: .25em; }
.template-overlay-submit[data-feedback-confirmed] { cursor: default; }
.template-preset-slideshow .preset-slideshow-frames,
.template-preset-gallery [data-gallery-fade] .preset-slideshow-frames { overflow: clip; }
.template-preset-gallery [data-gallery-fade] .preset-slideshow-frames { position: relative; }
.motion-gallery-outgoing {
  position: absolute;
  inset: 0;
  z-index: 1;
  pointer-events: none;
}
.template-overlay-native-panel[data-placement="popover"]:popover-open {
  inline-size: min(calc(100% - 2rem), 26rem);
}
@supports (position-area: block-end span-inline-end) {
  .template-overlay-native-panel[data-placement="popover"]:popover-open {
    margin: .5rem;
    position-area: block-end span-inline-end;
    position-try-fallbacks: flip-block, flip-inline;
  }
}
@media print {
  .book-footnote::details-content { display: block; content-visibility: visible; }
}

@media (prefers-reduced-motion: no-preference) {
  @keyframes uipro-content-fade { from { opacity: .45; } }
  @keyframes uipro-chapter-mark { from { transform: scaleY(.15); opacity: .45; } }
  @keyframes uipro-content-shift {
    from { opacity: .45; translate: var(--content-from-x, 0) var(--content-from-y, 0); }
  }
  @keyframes uipro-evidence-outline { from { background-color: var(--color-muted); } }
  @keyframes uipro-overlay-enter {
    from { opacity: 0; translate: var(--overlay-from-x, 0) var(--overlay-from-y, .45rem); }
  }
  @keyframes uipro-overlay-backdrop { from { opacity: 0; } }
  @keyframes uipro-content-confirm {
    50% { background-color: var(--color-muted); color: var(--color-muted-foreground); }
  }

  .book-index a[aria-current="page"]::before {
    animation: uipro-chapter-mark var(--motion-base) var(--motion-ease);
  }
  .book-sheet[data-book-turn="forward"], .preset-slideshow-frame[data-slide="forward"] {
    --content-from-x: .65rem;
  }
  .book-sheet[data-book-turn="back"], .preset-slideshow-frame[data-slide="back"] {
    --content-from-x: -.65rem;
  }
  .book-sheet:dir(rtl)[data-book-turn="forward"], .preset-slideshow-frame:dir(rtl)[data-slide="forward"] {
    --content-from-x: -.65rem;
  }
  .book-sheet:dir(rtl)[data-book-turn="back"], .preset-slideshow-frame:dir(rtl)[data-slide="back"] {
    --content-from-x: .65rem;
  }
  .book-sheet[data-book-turn] .book-opening,
  .preset-slideshow-frame[data-slide]:not([hidden]) {
    animation: uipro-content-shift var(--motion-base) var(--motion-ease);
  }
  @keyframes uipro-gallery-out { to { opacity: 0; } }
  .motion-gallery-outgoing { animation: uipro-gallery-out var(--motion-base) var(--motion-ease) both; }
  .book-progress::-webkit-progress-value { transition: width var(--motion-fast) var(--motion-ease); }
  .book-evidence-rail:target { animation: uipro-evidence-outline var(--motion-slow) var(--motion-ease); }
  .preset-tabs-indicator { transition: translate var(--motion-base) var(--motion-ease),
    inline-size var(--motion-base) var(--motion-ease); }
  :is(.book-footnote, .motion-help-disclosure, .newsletter-preferences)[open] > :not(summary) {
    animation: uipro-content-fade var(--motion-fast) var(--motion-ease);
  }
  :is(.template-overlay-dialog[open], .template-overlay-native-panel:popover-open) {
    animation: uipro-overlay-enter var(--motion-base) var(--motion-ease);
  }
  .template-overlay-dialog[open]::backdrop {
    animation: uipro-overlay-backdrop var(--motion-base) var(--motion-ease);
  }
  :is(.template-overlay-dialog[open], .template-overlay-native-panel:popover-open)[data-placement="drawer"] {
    --overlay-from-x: 1rem;
    --overlay-from-y: 0;
  }
  :is(.template-overlay-dialog[open], .template-overlay-native-panel:popover-open)[data-placement="drawer"]:dir(rtl) {
    --overlay-from-x: -1rem;
  }
  @media (max-width: 32rem) {
    :is(.template-overlay-dialog[open], .template-overlay-native-panel:popover-open)[data-placement="drawer"]:is(:dir(ltr), :dir(rtl)) {
      --overlay-from-x: 0;
      --overlay-from-y: .75rem;
    }
  }
  [data-overlay-refocused]:focus {
    animation: uipro-content-confirm var(--motion-slow) var(--motion-ease);
  }
  .overlay-interaction-choice, .overlay-rating-star, .motion-plan-comparison [data-comparison-column] {
    transition: background-color var(--motion-fast) var(--motion-ease),
      border-color var(--motion-fast) var(--motion-ease), color var(--motion-fast) var(--motion-ease);
  }
  .overlay-vote-results [data-vote-selected] {
    animation: uipro-content-fade var(--motion-base) var(--motion-ease);
  }
  .overlay-utility-actions .overlay-utility-link {
    transition: transform var(--motion-fast) var(--motion-ease);
  }
  .overlay-utility-actions .overlay-utility-link:active { transform: scale(.985); }
  .template-preset-faq .faq-indicator { transition: rotate var(--motion-fast) var(--motion-ease); }
  .motion-period-value { transition: opacity var(--motion-base) var(--motion-ease),
    visibility var(--motion-base) var(--motion-ease); }
  @supports selector(:popover-open) {
    .motion-toast[popover] {
      opacity: 0;
      translate: 0 .6rem;
      transition: opacity var(--motion-fast) var(--motion-ease),
        translate var(--motion-fast) var(--motion-ease),
        overlay var(--motion-fast) allow-discrete, display var(--motion-fast) allow-discrete;
    }
    .motion-toast:popover-open { opacity: 1; translate: none; }
    @starting-style { .motion-toast:popover-open { opacity: 0; translate: 0 .6rem; } }
  }
  .steps-item:has(input:checked) .steps-title, .motion-timeline details[open] p,
  .motion-audio [aria-current="true"], .template-overlay-submit[data-feedback-confirmed] {
    animation: uipro-content-fade var(--motion-base) var(--motion-ease);
  }
}
"""


SCRIPT = r"""
(() => {
  for (const widget of document.querySelectorAll("[data-motion-comparison]")) {
    const slider = widget.querySelector('input[type="range"]');
    const update = () => widget.style.setProperty("--comparison-point", slider.value + "%");
    slider.addEventListener("input", update);
    slider.parentElement.hidden = false;
    update();
    widget.setAttribute("data-ready", "");
  }

  for (const widget of document.querySelectorAll("[data-motion-audio]")) {
    const audio = widget.querySelector("audio");
    const buttons = [...widget.querySelectorAll("[data-audio-position]")];
    function mark() {
      const active = buttons.findLast(button => !button.hidden && +button.dataset.audioPosition <= audio.currentTime);
      for (const button of buttons) {
        if (button === active) button.setAttribute("aria-current", "true");
        else button.removeAttribute("aria-current");
      }
    }
    function enable() {
      for (const button of buttons) {
        button.hidden = !Number.isFinite(audio.duration) || +button.dataset.audioPosition > audio.duration;
        button.previousElementSibling.hidden = !button.hidden;
      }
      mark();
    }
    for (const button of buttons) {
      button.addEventListener("click", () => {
        audio.currentTime = +button.dataset.audioPosition;
        mark();
      });
    }
    audio.addEventListener("loadedmetadata", enable);
    audio.addEventListener("durationchange", enable);
    audio.addEventListener("timeupdate", mark);
    audio.addEventListener("seeked", mark);
    if (audio.readyState) enable();
  }

  for (const comparison of document.querySelectorAll("[data-motion-plans]")) {
    const group = comparison.querySelector("fieldset");
    const cells = [...comparison.querySelectorAll("[data-comparison-column]")];
    function select() {
      const active = group.querySelector("input:checked")?.value;
      for (const cell of cells) {
        cell.toggleAttribute("data-comparison-selected", cell.dataset.comparisonColumn === active);
      }
    }
    group.addEventListener("change", select);
    select();
    group.hidden = false;
  }
})();
"""


def motion_scripts(body):
    """Attach content behavior to pages with interactive comparison or audio controls."""
    markers = (" data-motion-comparison>", " data-motion-audio>", " data-motion-plans>")
    return {"content-motion": SCRIPT.strip()} if any(marker in body for marker in markers) else {}
