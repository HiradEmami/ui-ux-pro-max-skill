(() => {
  "use strict";

  const page = new URL(document.URL);
  if (window.parent === window || page.protocol !== "http:" || !page.pathname.startsWith("/inspect/")
      || !["127.0.0.1", "localhost", "[::1]"].includes(page.hostname)) return;

  const selector = "main, section, article, h1, h2, h3, h4, h5, h6, p, li, dt, dd, td, th, caption, "
    + "figcaption, blockquote, label, summary, a[href], button, img, [data-preset]";
  const nonText = new Set(["main", "section", "article"]);
  const nativeFocus = "a[href], button, summary, input, select, textarea, [tabindex]";
  const noncePattern = /^[A-Za-z0-9_-]{16,128}$/;
  const presetSelector = "[data-preset][id]";
  const presetPrefix = "template-section-";
  const presetKeyPattern = /^[a-z][a-z0-9-]{0,127}$/;
  const widths = new Set(["full", "half", "third"]);
  const isPersian = document.documentElement.lang.toLowerCase().startsWith("fa");
  const neutralLabels = isPersian
    ? {main: "صفحه", section: "بخش", article: "مطلب", img: "تصویر", button: "دکمه", a: "پیوند"}
    : {main: "Page", section: "Section", article: "Article", img: "Image", button: "Button", a: "Link"};
  const known = new Map();
  const entries = new WeakMap();
  const grip = document.createElement("span");
  const guide = document.createElement("span");
  grip.className = "uipro-inspect-grip";
  grip.setAttribute("aria-hidden", "true");
  grip.title = isPersian ? "برای جابه‌جایی بخش بکشید" : "Drag to move this section";
  guide.className = "uipro-inspect-drop-guide";
  guide.setAttribute("aria-hidden", "true");
  let sequence = 0;
  let nonce;
  let mode = "browse";
  let editable = true;
  let hovered;
  let picked;
  let drag;
  let pinned;
  let previewed;
  const pin = document.createElement("span");
  pin.className = "uipro-inspect-pin";
  pin.hidden = true;
  pin.setAttribute("aria-hidden", "true");
  const ink = document.createElement("canvas");
  ink.width = ink.height = 1;
  const inkContext = ink.getContext("2d", {willReadFrequently: true});

  function compact(value) {
    return value.slice(0, 2000).replace(/\s+/g, " ").trim().slice(0, 500);
  }

  function elementText(element) {
    if (element.localName === "img") return compact(element.getAttribute("alt") || "");
    if (nonText.has(element.localName)) return "";
    return compact(element.textContent || "");
  }

  function presetKey(element) {
    if (!element?.matches(presetSelector) || !element.id.startsWith(presetPrefix)) return null;
    const key = element.id.slice(presetPrefix.length);
    return presetKeyPattern.test(key) ? key : null;
  }

  function presetOf(element) {
    const wrapper = element?.closest(presetSelector);
    return presetKey(wrapper) ? wrapper : null;
  }

  function describe(element) {
    const stored = recordFor(element).target;
    const width = presetOf(element)?.dataset.presetWidth;
    const target = {...stored, adjustable: editable && stored.adjustable};
    if (stored.preset_key) target.preset_width = widths.has(width) ? width : "full";
    return target;
  }

  function recordFor(element) {
    const previous = entries.get(element);
    if (previous) return previous;

    let id = element.id;
    if (!/^[A-Za-z][A-Za-z0-9_.:-]{0,127}$/.test(id) || known.has(id)) {
      do {
        id = `uipro-item-${++sequence}`;
      } while (known.has(id) || document.getElementById(id));
    }
    const tag = element.localName;
    const kind = tag === "h1" ? "title" : tag === "img" ? "image" : tag === "a" || tag === "button" ? "link"
      : nonText.has(tag) || element.hasAttribute("data-preset") ? "section" : "text";
    const text = elementText(element);
    const label = compact(element.getAttribute("aria-label") || text
      || element.querySelector(":scope > h1, :scope > h2, :scope > h3, :scope > h4")?.textContent
      || neutralLabels[tag] || tag);
    const key = presetKey(presetOf(element));
    const adjustable = kind !== "section" && kind !== "image" && element.childElementCount === 0;
    const target = {id, tag, kind, label, text, adjustable};
    if (key) target.preset_key = key;
    const entry = {element, target};
    known.set(id, entry);
    entries.set(element, entry);
    return entry;
  }

  function isVisible(element) {
    return element.getClientRects().length > 0 && getComputedStyle(element).visibility === "visible";
  }

  function targetOf(event) {
    if (event.target === grip) return null;
    const element = event.target instanceof Element ? event.target.closest(selector) : null;
    return element && isVisible(element) ? element : null;
  }

  function send(type, detail = {}) {
    window.parent.postMessage({type, nonce, ...detail}, page.origin);
  }

  function markHover(element) {
    if (hovered === element) return;
    hovered?.classList.remove("uipro-inspect-hover");
    hovered = element;
    hovered?.classList.add("uipro-inspect-hover");
  }

  function positionPin() {
    if (!pinned?.isConnected || mode !== "select") {
      pin.hidden = true;
      return;
    }
    const box = pinned.getBoundingClientRect();
    pin.hidden = !isVisible(pinned) || box.bottom <= 0 || box.top >= innerHeight || box.right <= 0 || box.left >= innerWidth;
    if (pin.hidden) return;
    pin.style.left = Math.max(0, Math.min(innerWidth - pin.offsetWidth, box.right - pin.offsetWidth)) + "px";
    pin.style.top = Math.max(0, box.top) + "px";
  }

  function restoreInk() {
    if (!previewed) return;
    const {element, value, priority} = previewed;
    if (value) element.style.setProperty("color", value, priority);
    else element.style.removeProperty("color");
    previewed = null;
  }

  function currentInk(element) {
    if (!inkContext) return null;
    inkContext.clearRect(0, 0, 1, 1);
    inkContext.fillStyle = "#000000";
    inkContext.fillStyle = getComputedStyle(element).color;
    inkContext.fillRect(0, 0, 1, 1);
    return "#" + [...inkContext.getImageData(0, 0, 1, 1).data.slice(0, 3)]
      .map(channel => channel.toString(16).padStart(2, "0")).join("");
  }

  function markPicked(element, scroll = false) {
    if (picked !== element) restoreInk();
    finishDrag();
    grip.parentElement?.classList.remove("uipro-inspect-grip-parent");
    grip.remove();
    picked?.classList.remove("uipro-inspect-picked");
    picked = element;
    picked?.classList.add("uipro-inspect-picked");
    const wrapper = presetOf(picked);
    if (editable && wrapper && siblingsOf(wrapper).some(sibling => sibling !== wrapper && isVisible(sibling))) {
      wrapper.classList.add("uipro-inspect-grip-parent");
      wrapper.append(grip);
    }
    if (picked && scroll) picked.scrollIntoView({block: "nearest", inline: "nearest"});
  }

  function pick(event, element) {
    event.preventDefault();
    event.stopImmediatePropagation();
    markHover(null);
    markPicked(element);
    send("uipro:select", {target: describe(element)});
  }

  function placement(element) {
    if (element.dataset.preset === "breadcrumb") return "before";
    if (element.dataset.preset === "pagination") return "after";
    return "content";
  }

  function siblingsOf(element) {
    const group = placement(element);
    return [...element.parentElement.children].filter(sibling => presetKey(sibling) && placement(sibling) === group);
  }

  function reorder(key, before) {
    if (typeof key !== "string" || !presetKeyPattern.test(key) || key === before
        || (before !== null && (typeof before !== "string" || !presetKeyPattern.test(before)))) return false;
    const element = document.getElementById(presetPrefix + key);
    if (!presetKey(element)) return false;
    const siblings = siblingsOf(element);
    const current = siblings.indexOf(element);
    const destination = before === null ? null : siblings.find(sibling => presetKey(sibling) === before);
    if (destination === undefined || (siblings[current + 1] || null) === destination) return false;

    const reference = destination || siblings.at(-1).nextSibling;
    element.parentElement.insertBefore(element, reference);
    return true;
  }

  function clearGuide() {
    guide.parentElement?.classList.remove("uipro-inspect-drop-parent");
    guide.remove();
  }

  function finishDrag() {
    clearGuide();
    if (!drag) return;
    const pointer = drag.pointer;
    drag = null;
    grip.classList.remove("uipro-inspect-grip-moving");
    if (grip.hasPointerCapture(pointer)) grip.releasePointerCapture(pointer);
  }

  function moveDrag(event) {
    if (!drag || drag.pointer !== event.pointerId) return;
    if (!drag.moving) {
      if (Math.hypot(event.clientX - drag.x, event.clientY - drag.y) < 6) return;
      drag.moving = true;
      grip.classList.add("uipro-inspect-grip-moving");
      markHover(null);
    }
    const target = presetOf(document.elementFromPoint(event.clientX, event.clientY));
    const peers = siblingsOf(drag.element);
    if (target === drag.element || !peers.includes(target)) {
      drag.drop = null;
      clearGuide();
      return;
    }

    const box = target.getBoundingClientRect();
    const across = peers.some(sibling => {
      if (sibling === target) return false;
      const peer = sibling.getBoundingClientRect();
      return peer.top < box.bottom && peer.bottom > box.top && (peer.left >= box.right || peer.right <= box.left);
    });
    const rtl = getComputedStyle(target).direction === "rtl";
    const before = across ? rtl === (event.clientX > box.left + box.width / 2)
      : event.clientY < box.top + box.height / 2;
    const remaining = peers.filter(sibling => sibling !== drag.element);
    const next = remaining[remaining.indexOf(target) + 1];
    drag.drop = before ? presetKey(target) : presetKey(next);
    const side = before ? "start" : "end";
    const axis = across ? "inline" : "block";
    if (guide.parentElement !== target) {
      clearGuide();
      target.classList.add("uipro-inspect-drop-parent");
      target.append(guide);
    }
    guide.className = `uipro-inspect-drop-guide uipro-inspect-drop-${axis}-${side}`;
  }

  grip.addEventListener("pointerdown", event => {
    const element = presetOf(grip);
    if (mode !== "select" || !editable || !element || !event.isPrimary || event.button !== 0) return;
    event.preventDefault();
    grip.setPointerCapture(event.pointerId);
    drag = {element, pointer: event.pointerId, x: event.clientX, y: event.clientY, moving: false, drop: null};
  });
  grip.addEventListener("pointermove", moveDrag);
  grip.addEventListener("pointerup", event => {
    if (!drag || drag.pointer !== event.pointerId) return;
    const canDrop = drag.moving && guide.isConnected;
    const key = presetKey(drag.element);
    const before = drag.drop;
    finishDrag();
    if (canDrop && reorder(key, before)) send("uipro:reorder", {key, before});
  });
  for (const type of ["pointercancel", "lostpointercapture"]) {
    grip.addEventListener(type, event => {
      if (event.pointerId === drag?.pointer) finishDrag();
    });
  }

  window.addEventListener("message", event => {
    const message = event.data;
    if (event.source !== window.parent || event.origin !== page.origin || !message || typeof message !== "object") return;

    if (message.type === "uipro:connect" && typeof message.nonce === "string"
        && noncePattern.test(message.nonce) && ["select", "browse"].includes(message.mode)) {
      if (nonce !== message.nonce) finishDrag();
      nonce = message.nonce;
      mode = message.mode;
      editable = message.editable !== false;
      document.documentElement.classList.toggle("uipro-inspect-mode", mode === "select");
      if (mode === "browse") {
        markHover(null);
        markPicked(null);
        pinned = null;
        positionPin();
      } else if (picked) {
        markPicked(picked);
      }
      const targets = [];
      for (const element of document.querySelectorAll(selector)) {
        const target = describe(element);
        if (targets.length < 160 && isVisible(element)) targets.push(target);
      }
      send("uipro:ready", {path: page.pathname, targets});
      return;
    }
    if (!nonce || message.nonce !== nonce || mode !== "select") return;
    if (message.type === "uipro:reorder") {
      if (editable) {
        finishDrag();
        reorder(message.key, message.before);
      }
      return;
    }
    const entry = known.get(message.id);
    if (message.type === "uipro:annotation-pin") {
      pinned = entry?.element;
      if (pinned && !pin.isConnected) document.body.append(pin);
      positionPin();
    } else if (message.type === "uipro:style-request" && entry?.element.isConnected) {
      const color = currentInk(entry.element);
      if (color) send("uipro:style-color", {id: message.id, color});
    } else if (message.type === "uipro:style-preview" && entry && entry.element === picked &&
               typeof message.color === "string" && /^#[a-f0-9]{6}$/i.test(message.color)) {
      const element = entry.element;
      if (!previewed) previewed = {element, value: element.style.getPropertyValue("color"),
        priority: element.style.getPropertyPriority("color")};
      element.style.setProperty("color", message.color, "important");
    } else if (message.type === "uipro:highlight") {
      if (message.id === null) markPicked(null);
      else if (entry && isVisible(entry.element)) markPicked(entry.element, true);
    } else if (editable && message.type === "uipro:adjust" && entry?.element.isConnected) {
      if (entry.target.adjustable && entry.element.childElementCount === 0
          && typeof message.text === "string" && message.text.length <= 2000) {
        entry.element.textContent = message.text;
      }
      const wrapper = presetOf(entry.element);
      if (wrapper && widths.has(message.width) && (message.preset_key === undefined || message.preset_key === presetKey(wrapper))) {
        wrapper.dataset.presetWidth = message.width;
      }
    }
  });

  window.addEventListener("resize", positionPin, {passive: true});
  window.addEventListener("scroll", positionPin, {passive: true, capture: true});

  document.addEventListener("pointerover", event => {
    if (mode === "select" && !drag && event.pointerType !== "touch") markHover(targetOf(event));
  });
  document.documentElement.addEventListener("pointerleave", () => markHover(null));
  document.addEventListener("focusin", event => {
    if (mode === "select") markHover(targetOf(event));
  });
  document.addEventListener("focusout", () => markHover(null));
  window.addEventListener("click", event => {
    if (mode !== "select" || event.button !== 0) return;
    if (event.target === grip) {
      event.preventDefault();
      event.stopImmediatePropagation();
      return;
    }
    const element = targetOf(event);
    if (element) pick(event, element);
  }, {capture: true});
  window.addEventListener("keydown", event => {
    if (mode !== "select") return;
    if (event.key === "Escape" && picked) {
      event.preventDefault();
      markHover(null);
      markPicked(null);
      send("uipro:select", {target: null});
    } else if (event.key === "Enter" && event.target instanceof Element && event.target.matches(nativeFocus)) {
      const element = targetOf(event);
      if (element) pick(event, element);
    }
  }, {capture: true});
})();
