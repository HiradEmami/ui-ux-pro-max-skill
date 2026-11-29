"""Native navigation cues and optional motion enhancements for exported pages."""


MOTION_CSS = """
:root {
  --motion-fast: 120ms;
  --motion-base: 180ms;
  --motion-slow: 240ms;
  --motion-ease: cubic-bezier(.2, .7, .25, 1);
  --motion-from-start: -.65rem;
  --motion-from-end: .65rem;
}
:root[dir="rtl"] { --motion-from-start: .65rem; --motion-from-end: -.65rem; }

.motion-theme-icon { display: inline-grid; inline-size: 1em; block-size: 1em; flex: none; }
.motion-theme-icon > svg { grid-area: 1 / 1; inline-size: 100%; block-size: 100%; }
.motion-theme-icon .motion-moon { opacity: 0; }
:root[data-uipro-theme="dark"] .motion-theme-icon .motion-sun { opacity: 0; }
:root[data-uipro-theme="dark"] .motion-theme-icon .motion-moon { opacity: 1; }
@media (prefers-color-scheme: dark) {
  :root[data-uipro-theme="system"] .motion-theme-icon .motion-sun { opacity: 0; }
  :root[data-uipro-theme="system"] .motion-theme-icon .motion-moon { opacity: 1; }
}

.motion-bookmark { display: inline-flex; align-items: center; gap: .55rem; min-block-size: 44px; }
.motion-bookmark[hidden], [data-motion-back-top][hidden] { display: none; }
.motion-bookmark svg { inline-size: 1.125em; block-size: 1.125em; fill: transparent; }
.motion-bookmark[aria-pressed="true"] svg { fill: currentColor; }

.site-layout-panel-icon {
  inline-size: 1.2rem;
  block-size: 1.2rem;
  margin-inline-end: .4em;
  vertical-align: text-bottom;
}
@media screen and (min-width: 60rem) {
  .site-layout[data-compact-panels]:not([data-navigation="left"]) .site-layout-grid:has(
    > .site-layout-rail-left > aside > details:not([open])
  ) { --site-panel-left: minmax(4.5rem, 4.5rem); }
  .site-layout[data-compact-panels]:not([data-navigation="right"]) .site-layout-grid:has(
    > .site-layout-rail-right > aside > details:not([open])
  ) { --site-panel-right: minmax(4.5rem, 4.5rem); }
  .site-layout[data-compact-panels] .site-layout-rail:not(:has(.site-layout-navigation)) aside:has(> details:not([open])) {
    padding-inline: 0;
  }
  .site-layout[data-compact-panels] .site-layout-rail:not(:has(.site-layout-navigation)) details:not([open]) > summary {
    display: grid;
    place-items: center;
    padding-inline: 0;
    position: relative;
  }
  .site-layout[data-compact-panels] .site-layout-rail:not(:has(.site-layout-navigation)) details:not([open]) .site-layout-panel-icon {
    margin: 0;
  }
  .site-layout[data-compact-panels] .site-layout-rail:not(:has(.site-layout-navigation)) details:not([open]) .site-layout-panel-label {
    position: absolute;
    inline-size: 1px;
    block-size: 1px;
    clip-path: inset(50%);
    overflow: hidden;
    white-space: nowrap;
  }
}

@media screen and (prefers-reduced-motion: no-preference) {
  @keyframes uipro-motion-entry { from { opacity: .68; translate: 0 .25rem; } }
  @keyframes uipro-motion-inline { from { opacity: .76; translate: var(--motion-edge) 0; } }
  @keyframes uipro-motion-underline { from { scale: .35 1; } }
  @keyframes uipro-motion-emphasis {
    from { background-color: color-mix(in srgb, var(--color-primary) 19%, transparent); }
  }

  :is(.site-topbar, .site-layout-navigation, .storefront-site-header) a[aria-current="page"] {
    position: relative;
  }
  :is(.site-topbar, .site-layout-navigation, .storefront-site-header) a[aria-current="page"]::after {
    position: absolute;
    content: "";
    inset-inline: .6rem;
    inset-block-end: .2rem;
    block-size: 2px;
    border-radius: 100vw;
    background: currentColor;
    animation: uipro-motion-underline var(--motion-base) var(--motion-ease) both;
    transform-origin: left center;
  }
  :root[dir="rtl"] :is(.site-topbar, .site-layout-navigation, .storefront-site-header) a[aria-current="page"]::after {
    transform-origin: right center;
  }
  .storefront-site-menu[open] .storefront-site-menu-panel,
  .site-layout-navigation[data-position="right"] .site-layout-drawer:popover-open {
    --motion-edge: var(--motion-from-end);
    animation: uipro-motion-inline var(--motion-slow) var(--motion-ease) both;
  }
  .site-layout-navigation:not([data-position="right"]) .site-layout-drawer:popover-open {
    --motion-edge: var(--motion-from-start);
    animation: uipro-motion-inline var(--motion-slow) var(--motion-ease) both;
  }
  .site-layout-navigation[data-position="left"] .site-layout-drawer:popover-open { --motion-edge: -.65rem; }
  .site-layout-navigation[data-position="right"] .site-layout-drawer:popover-open { --motion-edge: .65rem; }
  .site-layout-mobile-menu[open] > .site-layout-links { animation: uipro-motion-entry var(--motion-base) var(--motion-ease); }
  .site-layout[data-compact-panels][data-animation="true"] .site-layout-grid {
    transition: grid-template-columns var(--motion-slow) var(--motion-ease);
  }
  .breadcrumb-items [aria-current="page"],
  main :is(section, article)[id]:target > :is(h2, h3) {
    animation: uipro-motion-emphasis 380ms var(--motion-ease);
  }
  .pagination-items [aria-current="page"] { animation: uipro-motion-entry var(--motion-fast) var(--motion-ease); }
  [data-motion-back-top]:not([hidden]) { animation: uipro-motion-entry var(--motion-base) var(--motion-ease); }
  .motion-theme-icon svg { transition: opacity var(--motion-fast) var(--motion-ease); }
  .motion-bookmark svg { transition: fill var(--motion-fast) var(--motion-ease); }
}

@media screen {
  .template-preset-back-to-top [data-motion-back-top][data-floating] {
    position: fixed;
    z-index: 4;
    inset-inline-end: max(.8rem, env(safe-area-inset-right));
    inset-block-end: max(.8rem, env(safe-area-inset-bottom));
  }
}
@media print {
  [data-motion-back-top][data-floating] { display: none; }
}
"""


_BACK_TOP = r"""
(() => {
  const links = [...document.querySelectorAll("[data-motion-back-top]")];
  let frame = 0;
  function update() {
    const visible = window.scrollY >= window.innerHeight;
    const scrollable = document.documentElement.scrollHeight > window.innerHeight * 2;
    for (const link of links) {
      link.toggleAttribute("data-floating", scrollable);
      link.hidden = scrollable && !visible && document.activeElement !== link;
    }
    frame = 0;
  }
  function schedule() {
    if (!frame) frame = requestAnimationFrame(update);
  }
  addEventListener("scroll", schedule, {passive: true});
  addEventListener("resize", schedule, {passive: true});
  addEventListener("pageshow", schedule);
  for (const link of links) link.addEventListener("blur", schedule);
  update();
})();
"""


_BOOKMARK = r"""
(() => {
  for (const button of document.querySelectorAll("[data-motion-bookmark]")) {
    const stateKey = "uipro.saved-page:" + location.pathname + ":" + button.dataset.motionBookmark;
    const label = button.querySelector("span");
    let saved = false;
    function read() {
      try { saved = localStorage.getItem(stateKey) === "1"; } catch {}
    }
    function show() {
      button.setAttribute("aria-pressed", String(saved));
      label.textContent = saved ? button.dataset.removeLabel : button.dataset.saveLabel;
    }
    read();
    show();
    button.hidden = false;
    button.addEventListener("click", () => {
      saved = !saved;
      try {
        if (saved) localStorage.setItem(stateKey, "1");
        else localStorage.removeItem(stateKey);
      } catch {}
      show();
    });
    addEventListener("storage", event => {
      if (event.key !== null && event.key !== stateKey) return;
      read();
      show();
    });
  }
})();
"""


def motion_scripts(body):
    scripts = {}
    if " data-motion-back-top" in body:
        scripts["motion-back-to-top"] = _BACK_TOP.strip()
    if " data-motion-bookmark=" in body:
        scripts["motion-saved-page"] = _BOOKMARK.strip()
    return scripts
