"""A manually controlled photo slideshow with an all-images fallback."""

from template_locale import ui_copy, ui_language
from template_preset_locale import PRESET_COPY
from template_preset_support import check_fields, photo, text


CSS = """
.template-preset-slideshow .preset-slideshow-controls {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: .5rem .75rem;
  margin-block-end: .875rem;
  padding: .5rem;
  border: 1px solid var(--color-border);
  border-radius: var(--ui-control-radius);
  background: var(--color-muted);
  color: var(--color-muted-foreground);
}
.template-preset-slideshow .preset-slideshow-controls[hidden],
.template-preset-slideshow .preset-slideshow-frame[hidden] {
  display: none;
}
.template-preset-slideshow .preset-slideshow-controls button {
  min-block-size: 44px;
  min-inline-size: 44px;
  max-inline-size: 100%;
  padding: .45rem .75rem;
  border: 1px solid var(--color-foreground);
  border-radius: .5rem;
  background: var(--color-card);
  color: var(--color-card-foreground);
  font: inherit;
  overflow-wrap: anywhere;
  cursor: pointer;
}
.template-preset-slideshow .preset-slideshow-controls button:hover {
  background: var(--color-muted);
  color: var(--color-muted-foreground);
}
.template-preset-slideshow .preset-slideshow-controls [role="status"] {
  font-variant-numeric: tabular-nums;
}
.template-preset-slideshow .preset-slideshow-frames {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: var(--presentation-gap, 1rem);
  margin: 0;
  padding: 0;
  list-style: none;
}
.template-preset-slideshow .preset-slideshow-frame {
  min-inline-size: 0;
}
.template-preset-slideshow .preset-slideshow-frame figure {
  margin: 0;
}
.template-preset-slideshow figure > .catalog-raster {
  display: block;
  inline-size: 100%;
  block-size: auto;
  aspect-ratio: auto;
  border-radius: .55rem;
}
.template-preset-slideshow figcaption {
  margin-block-start: .6rem;
  max-inline-size: 64ch;
  line-height: 1.55;
  overflow-wrap: anywhere;
  white-space: pre-wrap;
}
""".replace(".template-preset-slideshow", ":is(.template-preset-slideshow,[data-gallery-fade])")

SCRIPT = r"""
(() => {
  for (const slideshow of document.querySelectorAll("[data-preset-slideshow]")) {
    const controls = slideshow.querySelector(".preset-slideshow-controls");
    const frames = Array.from(slideshow.querySelectorAll(".preset-slideshow-frame"));
    if (!controls || frames.length < 2) continue;

    const previous = controls.querySelector("[data-slideshow-previous]");
    const next = controls.querySelector("[data-slideshow-next]");
    const status = controls.querySelector("[role='status']");
    const formatNumber = new Intl.NumberFormat(controls.lang || "en");
    const pattern = controls.dataset.slideshowStatus;
    const gallery = slideshow.hasAttribute("data-gallery-fade");
    const stage = frames[0].parentElement;
    let current = 0;
    let leaving;

    function show(index, direction = "") {
      const selected = (index + frames.length) % frames.length;
      if (selected !== current && direction) {
        if (gallery) {
          leaving?.remove();
          const copy = frames[current].cloneNode(true);
          copy.hidden = false;
          copy.inert = true;
          copy.setAttribute("aria-hidden", "true");
          copy.classList.add("motion-gallery-outgoing");
          stage.append(copy);
          leaving = copy;
          const animations = copy.getAnimations?.() || [];
          Promise.allSettled(animations.map(animation => animation.finished)).then(() => copy.remove());
        } else frames[selected].dataset.slide = direction;
      }
      current = selected;
      frames.forEach((frame, position) => {
        frame.hidden = position !== current;
        if (frame.hidden) delete frame.dataset.slide;
      });
      status.textContent = pattern
        .replace("{current}", formatNumber.format(current + 1))
        .replace("{total}", formatNumber.format(frames.length));
    }

    function move(offset) { show(current + offset, offset > 0 ? "forward" : "back"); }
    previous.addEventListener("click", () => move(-1));
    next.addEventListener("click", () => move(1));
    controls.addEventListener("keydown", event => {
      if (event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
      const rightToLeft = getComputedStyle(controls).direction === "rtl";
      const forward = rightToLeft ? "ArrowLeft" : "ArrowRight";
      const back = rightToLeft ? "ArrowRight" : "ArrowLeft";
      if (event.key === forward) move(1);
      else if (event.key === back) move(-1);
      else if (event.key === "Home") show(0, "back");
      else if (event.key === "End") show(frames.length - 1, "forward");
      else return;
      event.preventDefault();
    });
    show(0);
    controls.hidden = false;
  }
})();
"""

_COPY = {
    **PRESET_COPY['slideshow'],
    False: ("Previous image", "Next image", "Image {current} of {total}"),
    True: ("تصویر قبلی", "تصویر بعدی", "تصویر {current} از {total}"),
}


def render(data, section_id, rtl, *, gallery=False):
    """Render source-order photos, with controls progressively enabled for multiple photos."""
    check_fields(data, ("items",), field="Slideshow")
    items = data["items"]
    if not isinstance(items, list) or not items:
        raise ValueError("Slideshow.items must be a nonempty array.")

    frames = []
    for index, item in enumerate(items):
        field = f"Slideshow.items[{index}]"
        check_fields(item, ("image",), ("caption",), field)
        image = photo(item["image"], f"{field}.image")
        caption = ""
        if "caption" in item:
            caption = f'<figcaption>{text(item["caption"], f"{field}.caption")}</figcaption>'
        frames.append(f'<li class="preset-slideshow-frame"><figure>{image}{caption}</figure></li>')

    controls = ""
    if len(frames) > 1:
        previous, next_label, status = ui_copy(rtl, _COPY)
        language = ui_language(rtl)
        controls = (
            f'<div class="preset-slideshow-controls" lang="{language}" '
            f'data-slideshow-status="{status}" hidden>'
            f'<button type="button" data-slideshow-previous>{previous}</button>'
            f'<button type="button" data-slideshow-next>{next_label}</button>'
            '<span role="status" aria-atomic="true"></span></div>'
        )
    treatment = " data-gallery-fade" if gallery else ""
    return (
        f'<div data-preset-slideshow{treatment}>{controls}'
        f'<ol class="preset-slideshow-frames" role="list">{"".join(frames)}</ol></div>'
    )
