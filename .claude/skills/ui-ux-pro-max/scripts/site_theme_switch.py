"""Accessible theme preference control shared by pages in a site export."""

import json

from site_navigation import ui_text_language
from template_locale import ui_copy


THEME_SWITCH_CSS = """\
.uipro-theme-control {
  display: flex;
  justify-content: flex-end;
  inline-size: min(1100px, calc(100% - 2rem));
  margin-inline: auto;
  padding-block: .5rem;
}
.uipro-theme-control[hidden] { display: none; }
.uipro-theme-control label {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: .5rem;
  min-inline-size: 0;
  color: var(--color-foreground);
  font-size: .875rem;
  font-weight: 600;
}
.uipro-theme-control select {
  max-inline-size: 100%;
  min-block-size: 44px;
  padding: .3rem .55rem;
  border: 1px solid var(--color-foreground);
  border-radius: .4rem;
  color: inherit;
  background-color: var(--color-background);
  font: inherit;
}
.uipro-theme-control select:focus-visible {
  outline: 3px solid var(--color-foreground);
  outline-offset: 2px;
}
"""

_THEME_SWITCH_BODY = r"""  const root = document.documentElement;
  const site = new URL("../", document.currentScript.src);
  const storageKey = "uipro-theme-mode:" + site.pathname;
  const queryKey = "uipro-theme";
  const modes = ["system", "light", "dark"];
  const fromUrl = new URL(location.href).searchParams.get(queryKey);
  let useQuery = site.protocol === "file:" || modes.includes(fromUrl);
  let storage;
  let saved;
  let choice;
  let brandIcon;

  if (!useQuery) {
    try {
      storage = window.localStorage;
      saved = storage.getItem(storageKey);
    } catch {
      useQuery = true;
    }
  }

  function recolorBrandIcon() {
    if (!brandIcon) return;
    const colors = getComputedStyle(root);
    const primary = colors.getPropertyValue("--color-primary").trim();
    const onPrimary = colors.getPropertyValue("--color-on-primary").trim();
    const hexColor = /^#[0-9a-f]{6}$/i;
    if (!hexColor.test(primary) || !hexColor.test(onPrimary)) return;
    const svg = decodeURIComponent(brandIcon.dataset.uiproBrandIcon).replace(
      "<svg ", `<svg style="--color-primary: ${primary}; --color-on-primary: ${onPrimary};" `
    );
    const href = "data:image/svg+xml," + encodeURIComponent(svg);
    if (brandIcon.getAttribute("href") !== href) brandIcon.setAttribute("href", href);
  }

  function renderMode(mode) {
    root.dataset.uiproTheme = modes.includes(mode) ? mode : defaultMode;
    if (choice) choice.value = root.dataset.uiproTheme;
    recolorBrandIcon();
  }

  // Set the mode while the parser is still in the head.
  renderMode(useQuery ? fromUrl : saved);

  function carryMode(mode) {
    for (const link of document.querySelectorAll("a[href]:not([download])")) {
      const href = link.getAttribute("href");
      if (!href || href.startsWith("#")) continue;
      let target;
      try {
        target = new URL(href, location.href);
      } catch {
        continue;
      }
      if (target.protocol !== site.protocol || target.host !== site.host ||
          !target.pathname.startsWith(site.pathname)) continue;
      const route = target.pathname.slice(site.pathname.length);
      if (!/^(?:index\.html|pages\/[a-z0-9-]+\/(?:index\.html)?)?$/.test(route)) continue;
      target.searchParams.set(queryKey, mode);
      link.href = target.href;
    }
  }

  document.addEventListener("DOMContentLoaded", () => {
    brandIcon = document.querySelector("link[data-uipro-brand-icon]");
    if (brandIcon) {
      recolorBrandIcon();
      // A page with no deferred scripts can reach DOM ready before its palette CSS.
      window.addEventListener("load", recolorBrandIcon, {once: true});
      window.matchMedia("(prefers-color-scheme: dark)").addEventListener("change", () => {
        if (root.dataset.uiproTheme === "system") recolorBrandIcon();
      });
    }
    choice = document.querySelector("select[data-theme-choice]");
    if (!choice) return;
    choice.value = root.dataset.uiproTheme;
    choice.closest(".uipro-theme-control").hidden = false;
    if (useQuery && modes.includes(fromUrl)) carryMode(fromUrl);

    choice.addEventListener("change", () => {
      if (!modes.includes(choice.value)) return;
      renderMode(choice.value);
      if (!useQuery) {
        try {
          storage.setItem(storageKey, choice.value);
        } catch {
          useQuery = true;
        }
      }
      if (useQuery) {
        const currentUrl = new URL(location.href);
        currentUrl.searchParams.set(queryKey, choice.value);
        try {
          history.replaceState(history.state, "", currentUrl);
        } catch {
          // Some local-file viewers restrict history. Links still carry the choice.
        }
        carryMode(choice.value);
      }
    });
  }, {once: true});

  window.addEventListener("storage", (event) => {
    if (!useQuery && event.storageArea === storage &&
        (event.key === storageKey || event.key === null)) {
      renderMode(event.newValue);
    }
  });

  window.addEventListener("pageshow", (event) => {
    if (!event.persisted || useQuery) return;
    try {
      renderMode(storage.getItem(storageKey));
    } catch {
      useQuery = true;
    }
  });
"""


def theme_switch_script(default_mode: str) -> str:
    """Build the script in a closure so template scripts stay independent."""
    if default_mode not in ("system", "light", "dark"):
        raise ValueError("Default theme must be system, light, or dark.")
    return f"((defaultMode) => {{\n{_THEME_SWITCH_BODY}}})({json.dumps(default_mode)});\n"


_THEME_COPY = {
    "es": ("Tema", "Según el dispositivo", "Claro", "Oscuro"),
    "fr": ("Thème", "Selon l’appareil", "Clair", "Sombre"),
    "en": ("Theme", "Follow device", "Light", "Dark"),
    "fa": ("پوسته", "مطابق دستگاه", "روشن", "تیره"),
    "ar": ("المظهر", "مطابقة إعداد الجهاز", "فاتح", "داكن"),
    "he": ("ערכת נושא", "לפי הגדרות המכשיר", "בהירה", "כהה"),
    "zh": ("主题", "跟随设备", "浅色", "深色"),
    "ja": ("テーマ", "端末の設定に合わせる", "ライト", "ダーク"),
    "hi": ("थीम", "डिवाइस की सेटिंग के अनुसार", "हल्की", "गहरी"),
    "de": ("Design", "Geräteeinstellung übernehmen", "Hell", "Dunkel"),
}

_THEME_ICON = (
    '<span class="motion-theme-icon" aria-hidden="true">'
    '<svg class="motion-sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">'
    '<circle cx="12" cy="12" r="4"/><path d="M12 2v3m0 14v3M2 12h3m14 0h3M5 5l2 2m10 10 2 2M5 19l2-2M17 7l2-2"/></svg>'
    '<svg class="motion-moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">'
    '<path d="M20.5 15a9 9 0 0 1-11.5-11.5A9 9 0 1 0 20.5 15Z"/></svg></span>'
)


def theme_switcher_markup(rtl: bool, *, compact=False) -> str:
    """Keep the control out of the tab order until the script is ready."""
    label, system, light, dark = ui_copy(rtl, _THEME_COPY)
    ui_lang = ui_text_language(rtl)
    lang_attr = f' lang="{ui_lang}"' if ui_lang else ""
    select = (
        f'<label>{_THEME_ICON}<span>{label}</span><select data-theme-choice>'
        f'<option value="system">{system}</option>'
        f'<option value="light">{light}</option>'
        f'<option value="dark">{dark}</option>'
        '</select></label>'
    )
    if compact:
        return (f'<details class="uipro-theme-control storefront-site-theme" name="storefront-controls" hidden{lang_attr}>'
                f'<summary>{label}</summary>{select}</details>')
    return f'<div class="uipro-theme-control" hidden{lang_attr}>{select}</div>'
