"""Compose the configurable layout shared by exported site pages."""

from html import escape
from urllib.parse import quote

from site_navigation import site_brand_link, ui_text_language
from template_locale import ui_copy
from template_preset_locale import PRESET_COPY


LAYOUT_DEFAULTS = {
    "header": True,
    "footer": True,
    "navigation": "top",
    "mobile_navigation": [],
    "mobile_drawer": False,
    "left_panel": "fixed",
    "right_panel": "hidden",
    "compact_panels": False,
    "icons": "start",
    "animation": False,
}

_PANEL_CHOICES = ("fixed", "collapsible", "hidden")
_LAYOUT_CHOICES = {
    "navigation": ("top", "left", "right", "bottom", "hidden"),
    "left_panel": _PANEL_CHOICES,
    "right_panel": _PANEL_CHOICES,
    "icons": ("start", "end", "hidden"),
}

_SITE_COPY = {
    "es": ("Ir al contenido", "Inicio", "Páginas del sitio", "Todas las páginas", "En esta página",
           "Páginas relacionadas", "Anterior", "Siguiente", "Volver al índice", "Más páginas", "Contenido de la página"),
    "fr": ("Aller au contenu", "Accueil", "Pages du site", "Toutes les pages", "Sur cette page",
           "Pages associées", "Précédent", "Suivant", "Retour à l’index", "Plus de pages", "Contenu de la page"),
    "en": ("Skip to content", "Site home", "Site pages", "All pages", "On this page",
           "Related pages", "Previous", "Next", "Back to page index", "More pages", "Page content"),
    "fa": ("رفتن به محتوا", "خانهٔ سایت", "صفحه‌های سایت", "همهٔ صفحه‌ها", "در این صفحه",
           "صفحه‌های مرتبط", "قبلی", "بعدی", "بازگشت به فهرست صفحه‌ها", "صفحه‌های دیگر", "محتوای صفحه"),
    "ar": ("التخطي إلى المحتوى", "الصفحة الرئيسية للموقع", "صفحات الموقع", "جميع الصفحات", "في هذه الصفحة",
           "صفحات ذات صلة", "السابق", "التالي", "العودة إلى فهرس الصفحات", "المزيد من الصفحات", "محتوى الصفحة"),
    "he": ("דילוג לתוכן", "דף הבית", "דפי האתר", "כל הדפים", "בדף זה", "דפים קשורים",
           "הקודם", "הבא", "חזרה למפתח הדפים", "דפים נוספים", "תוכן הדף"),
    "zh": ("跳转到内容", "网站首页", "网站页面", "所有页面", "本页内容", "相关页面",
           "上一页", "下一页", "返回页面索引", "更多页面", "页面内容"),
    "ja": ("本文へ移動", "サイトのホーム", "サイトのページ", "すべてのページ", "このページの目次",
           "関連ページ", "前へ", "次へ", "ページ一覧へ戻る", "その他のページ", "ページの本文"),
    "hi": ("सामग्री पर जाएँ", "साइट का मुख्य पृष्ठ", "साइट के पृष्ठ", "सभी पृष्ठ", "इस पृष्ठ पर",
           "संबंधित पृष्ठ", "पिछला", "अगला", "पृष्ठ सूची पर लौटें", "और पृष्ठ", "पृष्ठ की सामग्री"),
    "de": ("Zum Inhalt springen", "Startseite", "Websiteseiten", "Alle Seiten", "Auf dieser Seite",
           "Verwandte Seiten", "Zurück", "Weiter", "Zur Seitenübersicht", "Weitere Seiten", "Seiteninhalt"),
}
_DRAWER_CLOSE = {
    "en": "Close", "fa": "بستن",
    **{language: labels[0] for language, labels in PRESET_COPY["overlay"].items()},
}

SITE_LAYOUT_CSS = """\
.site-layout {
  min-block-size: 100vh;
  display: flex;
  flex-direction: column;
}
.site-layout-grid {
  flex: 1;
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  align-content: start;
  direction: ltr;
}
.site-layout-content, .site-layout-rail { min-inline-size: 0; }
.site-layout-rail { display: grid; align-content: start; gap: .75rem; padding: .75rem; }
.site-layout-header, .site-layout-footer, .site-layout-navigation,
.site-layout-left-panel, .site-layout-right-panel {
  background: var(--color-card);
  color: var(--color-card-foreground);
  padding: .5rem .75rem;
}
.site-layout-header, .site-layout-navigation[data-position="top"] {
  border-block-end: 1px solid var(--color-border);
}
.site-layout-footer, .site-layout-navigation[data-position="bottom"] {
  border-block-start: 1px solid var(--color-border);
}
.site-layout-rail > * {
  border: 1px solid var(--color-border);
  border-radius: .65rem;
}
.site-layout-links {
  display: flex;
  flex-wrap: wrap;
  gap: .2rem .4rem;
  list-style: none;
  margin: 0;
  padding: .15rem;
}
.site-layout-navigation[data-position="top"], .site-layout-navigation[data-position="bottom"] {
  display: flex;
  align-items: start;
  flex-wrap: wrap;
  gap: .4rem;
}
.site-layout-rail .site-layout-links, .site-layout details > .site-layout-links {
  flex-direction: column;
  flex-wrap: nowrap;
  max-block-size: min(20rem, 50vh);
  overflow: auto;
}
.site-layout-link {
  display: inline-flex;
  align-items: center;
  gap: .5rem;
  min-block-size: 44px;
  min-inline-size: 44px;
  max-inline-size: 100%;
  padding: .35rem .6rem;
  border-radius: .3rem;
  color: inherit;
  overflow-wrap: anywhere;
  text-underline-offset: .18em;
}
.site-layout-rail .site-layout-link { inline-size: 100%; }
.site-layout-link[aria-current="page"] {
  color: var(--color-on-primary);
  background: var(--color-primary);
  font-weight: 700;
  text-decoration-thickness: .14em;
}
.site-layout-icon {
  box-sizing: border-box;
  inline-size: .55em;
  block-size: .55em;
  flex: 0 0 auto;
  border: 1px solid currentColor;
  border-radius: 50%;
}
.site-layout-region-label {
  margin: 0;
  padding: .35rem .6rem;
  font-weight: 700;
  overflow-wrap: anywhere;
}
summary.site-layout-region-label {
  min-block-size: 44px;
  padding-block: .6rem;
  cursor: pointer;
}
.site-layout-skip-link {
  position: absolute;
  z-index: 1;
  inset-block-start: .5rem;
  inset-inline-start: .5rem;
  color: var(--color-card-foreground);
  background: var(--color-card);
}
.site-layout-skip-link:not(:focus) { clip-path: inset(50%); }
.site-layout-link:focus-visible, summary.site-layout-region-label:focus-visible,
.site-layout-content:focus-visible {
  outline: 3px solid var(--color-ring, currentColor);
  outline-offset: -3px;
}
.site-layout-navigation[data-compact-navigation="mobile"],
.site-layout-drawer-toggle, .site-layout-drawer { display: none; }
@media (max-width: 48rem) {
  .site-layout-navigation[data-compact-navigation="desktop"] { display: none; }
  .site-layout-navigation[data-compact-navigation="mobile"] {
    display: flex;
    gap: .5rem;
  }
  .site-layout-navigation[data-compact-navigation="mobile"] > .site-layout-links {
    gap: .5rem;
    padding: 0;
    min-inline-size: 0;
  }
  .site-layout-mobile-menu { flex: 1 1 8rem; min-inline-size: 0; }
  .site-layout-mobile-menu > summary {
    box-sizing: border-box;
    min-inline-size: 44px;
    border: 1px solid var(--color-border);
    border-radius: .3rem;
    background: var(--color-muted);
    color: var(--color-muted-foreground);
  }
  .site-layout-mobile-menu > summary bdi { font-weight: 400; }
  .site-layout-mobile-menu > .site-layout-links {
    gap: .5rem;
    margin-block-start: .5rem;
  }
  .site-layout-mobile-menu .site-layout-link { box-sizing: border-box; inline-size: 100%; }
  @supports selector(:popover-open) {
    .site-layout-mobile-menu[data-drawer-fallback] { display: none; }
    .site-layout-drawer-toggle, .site-layout-drawer-close {
      align-items: center;
      min-inline-size: 44px;
      min-block-size: 44px;
      max-inline-size: 100%;
      padding: .55rem .75rem;
      border: 1px solid var(--ui-border);
      border-radius: var(--ui-control-radius);
      background: var(--ui-muted);
      color: var(--ui-muted-text);
      font: inherit;
      font-weight: 700;
      text-align: start;
      overflow-wrap: anywhere;
      cursor: pointer;
    }
    .site-layout-drawer-toggle { display: inline-flex; flex-wrap: wrap; gap: .25rem; }
    .site-layout-drawer-toggle bdi { font-weight: 400; }
    .site-layout-drawer:popover-open {
      display: grid;
      align-content: start;
      gap: var(--ui-space-3);
      position: fixed;
      inset: 0 auto 0 0;
      inset-inline: 0 auto;
      box-sizing: border-box;
      inline-size: min(24rem, calc(100% - 2rem));
      block-size: auto;
      max-inline-size: none;
      max-block-size: none;
      margin: 0;
      padding: var(--ui-space-4);
      border: 0;
      border-inline-end: 1px solid var(--ui-border);
      background: var(--ui-surface);
      color: var(--ui-surface-text);
      overflow: auto;
      overscroll-behavior: contain;
    }
    .site-layout-navigation[data-position="left"] .site-layout-drawer { left: 0; right: auto; }
    .site-layout-navigation[data-position="right"] .site-layout-drawer { left: auto; right: 0; }
    .site-layout-drawer::backdrop { background: rgb(0 0 0 / .35); }
    .site-layout-drawer-heading {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: var(--ui-space-3);
      padding-block-end: var(--ui-space-3);
      border-block-end: 1px solid var(--ui-border);
    }
    .site-layout-drawer-heading h2 { margin: 0; overflow-wrap: anywhere; }
    .site-layout-drawer .site-layout-links { display: grid; max-block-size: none; overflow: visible; }
    .site-layout-drawer .site-layout-link { inline-size: 100%; }
  }
}
@media (min-width: 60rem) {
  .site-layout-grid:has(> .site-layout-rail-left):not(:has(> .site-layout-rail-right)) {
    grid-template-columns: var(--site-panel-left, minmax(10rem, 16%)) minmax(0, 1fr);
  }
  .site-layout-grid:has(> .site-layout-rail-right):not(:has(> .site-layout-rail-left)) {
    grid-template-columns: minmax(0, 1fr) var(--site-panel-right, minmax(10rem, 16%));
  }
}
@media (min-width: 72rem) {
  .site-layout-grid:has(> .site-layout-rail-left):has(> .site-layout-rail-right) {
    grid-template-columns: var(--site-panel-left, minmax(10rem, 16%)) minmax(0, 1fr) var(--site-panel-right, minmax(10rem, 16%));
  }
}
.site-layout[data-animation="false"] *,
.site-layout[data-animation="false"] *::before,
.site-layout[data-animation="false"] *::after {
  animation: none !important;
  transition: none !important;
  scroll-behavior: auto !important;
}
@media (prefers-reduced-motion: no-preference) {
  .site-layout[data-animation="true"] details[open] > .site-layout-links {
    animation: site-layout-reveal .18s ease-out;
  }
  @keyframes site-layout-reveal {
    from { opacity: .65; transform: translateY(-.15rem); }
  }
}
"""


def layout_options(value, scope):
    """Validate a layout object and preserve only the settings it specifies."""
    if not isinstance(value, dict):
        raise ValueError(f"{scope} layout must be an object.")
    for option, setting in value.items():
        if option not in LAYOUT_DEFAULTS:
            raise ValueError(f"{scope} layout has an unknown option {option!r}.")
        if option == "mobile_navigation":
            if (
                not isinstance(setting, list) or len(setting) > 2
                or any(not isinstance(slug, str) or not slug or slug.strip() != slug for slug in setting)
                or len(set(setting)) != len(setting)
            ):
                raise ValueError(f"{scope} layout mobile_navigation needs up to two distinct page slugs.")
            continue
        choices = _LAYOUT_CHOICES.get(option)
        if choices is None and not isinstance(setting, bool):
            raise ValueError(f"{scope} layout {option} must be true or false.")
        if choices is not None and setting not in choices:
            raise ValueError(f"{scope} layout {option} must be one of {', '.join(choices)}.")
    return value.copy()


def _link(href, title, icons, *, active=False, skip=False, language=None, prefix=None):
    icon = '<span class="site-layout-icon" aria-hidden="true"></span>'
    language_attr = f' lang="{escape(language)}"' if language else ""
    if prefix is None:
        label = f"<bdi>{escape(title)}</bdi>"
    else:
        label = f'{escape(prefix)} — <bdi{language_attr}>{escape(title)}</bdi>'
        language_attr = ""
    if icons == "start":
        label = icon + label
    elif icons == "end":
        label += icon
    current = ' aria-current="page"' if active else ""
    link_class = "site-layout-link site-layout-skip-link" if skip else "site-layout-link"
    return f'<a class="{link_class}" href="{escape(href)}"{current}{language_attr}>{label}</a>'


def _links(links):
    return '<ul class="site-layout-links">' + "".join(f"<li>{link}</li>" for link in links) + "</ul>"


def _disclosure(label, body):
    return f'<details><summary class="site-layout-region-label">{label}</summary>{body}</details>'


def _mobile_drawer(trigger, label, links, close):
    return (
        '<button class="site-layout-drawer-toggle" type="button" '
        f'popovertarget="site-layout-drawer" aria-haspopup="dialog">{trigger}</button>'
        '<div class="site-layout-drawer" id="site-layout-drawer" popover="auto" '
        'role="dialog" aria-labelledby="site-layout-drawer-title">'
        '<div class="site-layout-drawer-heading">'
        f'<h2 id="site-layout-drawer-title">{label}</h2>'
        '<button class="site-layout-drawer-close" type="button" popovertarget="site-layout-drawer" '
        f'popovertargetaction="hide" autofocus>{escape(close)}</button></div>{links}</div>'
    )


def _mobile_navigation(destinations, featured, pinned, *, position, icons, current, gallery_link, label,
                       summary, close, page_languages, lang_attr):
    by_slug = {slug: (href, title) for slug, href, title in destinations}
    missing = [slug for slug in pinned if slug not in by_slug]
    if missing:
        raise ValueError("Page layout mobile_navigation links to missing pages: " + ", ".join(missing) + ".")

    pinned_links = [_link(*by_slug[slug], icons, active=slug == current, language=page_languages.get(slug))
                    for slug in pinned]
    other_links = [gallery_link] + [
        _link(*by_slug[slug], icons, active=slug == current, language=page_languages.get(slug))
        for slug in featured if slug not in pinned
    ]
    if current in by_slug and current not in pinned:
        language = page_languages.get(current)
        title_lang = f' lang="{escape(language)}"' if language else ""
        summary += f' <bdi{title_lang}>({escape(by_slug[current][1])})</bdi>'
    links = _links(other_links)
    fallback = ' data-drawer-fallback' if close else ""
    drawer = _mobile_drawer(summary, label, links, close) if close else ""
    return (
        f'<nav class="site-layout-navigation" data-position="{position}" data-compact-navigation="mobile" '
        f'aria-label="{label}"{lang_attr}>{_links(pinned_links) if pinned_links else ""}{drawer}'
        f'<details class="site-layout-mobile-menu"{fallback}><summary class="site-layout-region-label">'
        f'{summary}</summary>{links}</details></nav>'
    )


def _panel(side, mode, label, links, lang_attr, *, compact=False):
    if mode == "hidden":
        return ""
    body = _links(links)
    if mode == "collapsible":
        summary = label
        if compact:
            summary = (
                '<svg class="site-layout-panel-icon" viewBox="0 0 24 24" aria-hidden="true" '
                'fill="none" stroke="currentColor" stroke-width="1.8"><rect x="3" y="4" width="18" height="16" '
                f'rx="2"/><path d="M{9 if side == "left" else 15} 4v16"/></svg>'
                f'<span class="site-layout-panel-label">{label}</span>'
            )
        body = _disclosure(summary, body)
    else:
        body = f'<p class="site-layout-region-label">{label}</p>{body}'
    return f'<aside class="site-layout-{side}-panel" aria-label="{label}"{lang_attr}>{body}</aside>'


def assemble_site_layout(body, *, layout, pages, sections, current=None, rtl=False,
                         from_index=False, section_language=None, page_languages=None,
                         brand=None, brand_src=None, brand_language=None):
    """Place site controls around the template's original main landmark."""
    options = {**LAYOUT_DEFAULTS, **layout_options(layout, "Page")}
    icons = options["icons"]
    position = options["navigation"]
    left_mode, right_mode = options["left_panel"], options["right_panel"]
    skip, home, site_pages, all_pages, on_page, related, previous, following, back, more, content = ui_copy(rtl, _SITE_COPY)
    page_languages = page_languages or {}
    ui_lang = ui_text_language(rtl)
    lang_attr = f' lang="{ui_lang}"' if ui_lang else ""
    gallery_href = "index.html" if from_index else "../../index.html"
    prefix = "pages" if from_index else ".."
    destinations = [
        (slug, f"{prefix}/{quote(slug, safe='')}/index.html", title) for slug, title in pages
    ]
    gallery_link = _link(gallery_href, all_pages, icons, active=from_index)
    header = ""
    if options["header"]:
        home_link = (_link(gallery_href, home, icons) if brand is None else
                     site_brand_link(brand, gallery_href, src=brand_src, language=brand_language, layout=True))
        header = f'<header class="site-layout-header"{lang_attr}>{home_link}</header>'
    footer = (
        f'<footer class="site-layout-footer"{lang_attr}>{_link(gallery_href, back, icons)}</footer>'
        if options["footer"] else ""
    )

    active_index = next((index for index, entry in enumerate(destinations) if entry[0] == current), None)
    navigation = ""
    if position != "hidden":
        # The searchable index lists every page. Keep a short list of nearby
        # pages here so large exports do not duplicate the full index on every page.
        disclosure = ""
        nearby = []
        if len(destinations) > 8:
            visible = [destinations[active_index]] if active_index is not None else []
            center = active_index if active_index is not None else 0
            nearby = destinations[max(0, center - 2):center + 3]
            disclosure = _disclosure(more, _links(
                _link(href, title, icons, language=page_languages.get(slug))
                for slug, href, title in nearby if slug != current
            ))
        else:
            visible = destinations
        links = [gallery_link] + [
            _link(href, title, icons, active=slug == current, language=page_languages.get(slug))
            for slug, href, title in visible
        ]
        pinned = options["mobile_navigation"] if position == "top" else []
        close = ui_copy(rtl, _DRAWER_CLOSE) if options["mobile_drawer"] else None
        compact = ' data-compact-navigation="desktop"' if pinned or close else ""
        navigation = (
            f'<nav class="site-layout-navigation" data-position="{position}"{compact} aria-label="{site_pages}"{lang_attr}>'
            f'{_links(links)}{disclosure}</nav>'
        )
        if pinned or close:
            featured = tuple(dict.fromkeys(slug for slug, _, _ in (*visible, *nearby)))
            navigation += _mobile_navigation(
                destinations, featured, pinned, position=position, icons=icons, current=current,
                gallery_link=gallery_link, label=site_pages, summary=all_pages if from_index else more,
                close=close, page_languages=page_languages, lang_attr=lang_attr,
            )

    local = [
        _link(f"#{quote(anchor, safe='')}", title, icons, language=section_language)
        for anchor, title in sections
    ]
    left_panel = _panel("left", left_mode, on_page,
                        local or [_link("#site-layout-content", content, icons)], lang_attr,
                        compact=options["compact_panels"])

    siblings = []
    if right_mode != "hidden" and active_index is not None:
        for offset, label in ((-1, previous), (1, following)):
            index = active_index + offset
            if 0 <= index < len(destinations):
                slug, href, title = destinations[index]
                language = page_languages.get(slug)
                if language:
                    siblings.append(_link(href, title, icons, language=language, prefix=label))
                else:
                    siblings.append(_link(href, f"{label} — {title}", icons))
    right_panel = _panel("right", right_mode, related, siblings + [gallery_link], lang_attr,
                         compact=options["compact_panels"])

    direction = "rtl" if rtl else "ltr"
    # The grid places physical rails left and right. Each region keeps its own direction.
    left = (navigation if position == "left" else "") + left_panel
    right = (navigation if position == "right" else "") + right_panel
    left = f'<div class="site-layout-rail site-layout-rail-left" dir="{direction}">{left}</div>' if left else ""
    right = f'<div class="site-layout-rail site-layout-rail-right" dir="{direction}">{right}</div>' if right else ""
    top = navigation if position == "top" else ""
    bottom = navigation if position == "bottom" else ""
    animation = "true" if options["animation"] else "false"
    compact = " data-compact-panels" if options["compact_panels"] else ""
    jump = _link("#site-layout-content", skip, "hidden", skip=True, language=ui_lang)
    return (
        f'<div class="site-layout" data-navigation="{position}" data-left-panel="{left_mode}" '
        f'data-right-panel="{right_mode}" data-icons="{icons}" data-animation="{animation}"{compact}>\n'
        f'{jump}{header}{top}\n<div class="site-layout-grid">\n{left}\n'
        f'<div class="site-layout-content" id="site-layout-content" dir="{direction}" tabindex="-1">{body}</div>\n'
        f'{right}\n</div>\n{bottom}{footer}\n</div>'
    )
