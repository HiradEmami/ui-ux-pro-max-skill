"""Shared top navigation for editable site bundles."""

from html import escape

from template_brand import brand_mark
from template_locale import language_tag, ui_copy, ui_language


SITE_NAVIGATION_CSS = """\
.site-topbar {
  background: var(--color-card);
  color: var(--color-card-foreground);
  border-block-end: 1px solid var(--color-border);
}
.site-topbar-links {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: .25rem .5rem;
  inline-size: min(100%, 72rem);
  margin-inline: auto;
  padding: .5rem 1rem;
}
.site-topbar a {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-block-size: 44px;
  min-inline-size: 44px;
  max-inline-size: 100%;
  padding: .45rem .75rem;
  color: inherit;
  border-radius: .4rem;
  text-underline-offset: .16em;
  overflow-wrap: anywhere;
}
.site-topbar a[aria-current="page"] {
  background: var(--color-primary);
  color: var(--color-on-primary);
  font-weight: 700;
}
.site-topbar a:focus-visible {
  outline: 3px solid var(--color-ring, currentColor);
  outline-offset: 2px;
}
.storefront-site-header {
  position: relative;
  z-index: 1;
  inline-size: 100%;
  max-inline-size: none;
  margin: 0;
  padding: 0;
}
.storefront-site-row, .storefront-site-sections {
  display: flex;
  align-items: center;
  gap: .35rem .7rem;
  inline-size: min(100%, 78rem);
  margin-inline: auto;
  padding: .35rem 1rem;
}
.storefront-site-row > .brand-identity {
  justify-content: start;
  gap: .45rem;
  min-inline-size: 0;
  padding-inline: 0;
  font-weight: 720;
  text-decoration: none;
}
.storefront-site-row > .brand-identity bdi {
  min-inline-size: 0;
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
}
.storefront-site-desktop { display: flex; flex-wrap: wrap; justify-content: center; flex: 1; }
.storefront-site-header nav a { justify-content: start; text-decoration: none; }
.storefront-site-header nav a:hover { text-decoration: underline; }
.storefront-site-header nav a[aria-current="page"] {
  background: transparent;
  color: inherit;
  text-decoration: underline;
  text-decoration-thickness: .16em;
  text-decoration-color: var(--color-primary);
  text-underline-offset: .32em;
}
.storefront-site-header .uipro-theme-control { inline-size: auto; margin-inline: 0; padding: 0; }
.storefront-site-sections { flex-wrap: wrap; padding-block: 0; border-block-start: 1px solid var(--color-border); }
.storefront-site-menu { display: none; }
.storefront-site-theme:not([hidden]) { display: block; position: relative; }
.storefront-site-row summary {
  min-block-size: 44px;
  display: list-item;
  align-content: center;
  padding-inline: .45rem;
  white-space: nowrap;
  border-radius: .4rem;
  cursor: pointer;
}
.storefront-site-row summary:focus-visible { outline: 3px solid var(--color-ring, currentColor); }
.storefront-site-theme label {
  position: absolute;
  inset-block-start: calc(100% + .25rem);
  inset-inline-end: 0;
  display: grid;
  min-inline-size: max-content;
  padding: .7rem .9rem;
  border: 1px solid var(--color-border);
  border-radius: .4rem;
  background: var(--color-card);
  box-shadow: 0 .5rem 1rem rgb(0 0 0 / .12);
}
.storefront-site-theme:not([open]) label { display: none; }
@media (width < 49rem) {
  .storefront-site-row { justify-content: space-between; gap: .25rem .55rem; }
  .storefront-site-desktop, .storefront-site-sections { display: none; }
  .storefront-site-menu { display: block; }
  .storefront-site-menu-panel {
    position: absolute;
    inset-block-start: 100%;
    inset-inline: 0;
    display: grid;
    gap: .45rem;
    max-block-size: min(65dvh, 24rem);
    overflow: auto;
    overscroll-behavior: contain;
    padding: .65rem 1rem;
    border-block: 1px solid var(--color-border);
    background: var(--color-card);
    box-shadow: 0 .5rem 1rem rgb(0 0 0 / .12);
  }
  .storefront-site-menu:not([open]) .storefront-site-menu-panel { display: none; }
  .storefront-site-menu-panel nav { display: grid; }
  .storefront-site-menu-panel nav + nav { border-block-start: 1px solid var(--color-border); padding-block-start: .45rem; }
}
@media (width < 23rem) {
  .storefront-site-row { padding-inline: .65rem; gap: .25rem .4rem; }
  .storefront-site-row summary { padding-inline: .35rem; }
  .storefront-site-row > .brand-identity[data-wrap-wordmark] bdi {
    display: -webkit-box;
    -webkit-box-orient: vertical;
    -webkit-line-clamp: 2;
    line-height: 1.2;
    white-space: normal;
    overflow-wrap: normal;
  }
}
"""


_NAV_COPY = {
    "es": ("Páginas del sitio", "Todas las páginas"),
    "fr": ("Pages du site", "Toutes les pages"),
    "en": ("Site pages", "All pages"),
    "fa": ("صفحه‌های سایت", "همهٔ صفحه‌ها"),
    "ar": ("صفحات الموقع", "جميع الصفحات"),
    "he": ("דפי האתר", "כל הדפים"),
    "zh": ("网站页面", "所有页面"),
    "ja": ("サイトのページ", "すべてのページ"),
    "hi": ("साइट के पृष्ठ", "सभी पृष्ठ"),
    "de": ("Websiteseiten", "Alle Seiten"),
}

_STOREFRONT_COPY = {
    "en": ("Menu", "Home", "On this page"),
    "es": ("Menú", "Inicio", "En esta página"),
    "fr": ("Menu", "Accueil", "Sur cette page"),
    "fa": ("منو", "خانه", "در این صفحه"),
    "ar": ("القائمة", "الرئيسية", "في هذه الصفحة"),
    "he": ("תפריט", "בית", "בדף זה"),
    "zh": ("菜单", "首页", "本页内容"),
    "ja": ("メニュー", "ホーム", "このページ内"),
    "hi": ("मेनू", "मुखपृष्ठ", "इस पृष्ठ पर"),
    "de": ("Menü", "Startseite", "Auf dieser Seite"),
}


def ui_text_language(rtl):
    """Mark generated site controls when their language differs from the document."""
    language = ui_language(rtl)
    return language if language_tag(rtl).split("-", 1)[0].lower() != language else None


def site_brand_link(brand, href, *, src=None, language=None, layout=False, active=False, wrap_wordmark=False):
    """Render the named home link with a decorative brand mark."""
    classes = ("site-layout-link " if layout else "") + "brand-identity"
    lang = f' lang="{escape(language)}"' if language else ""
    current = ' aria-current="page"' if active else ""
    wrap = ' data-wrap-wordmark' if wrap_wordmark and len(brand.name.split()) > 1 else ""
    return (
        f'<a class="{classes}" href="{escape(href)}"{current}{wrap}>'
        f'{brand_mark(brand, src=src)}<bdi{lang}>{escape(brand.name)}</bdi></a>'
    )


def _page_link(href, title, *, active=False, language=None):
    current = ' aria-current="page"' if active else ""
    lang = f' lang="{escape(language)}"' if language else ""
    return f'<a href="{escape(href)}"{current}{lang}><bdi>{escape(title)}</bdi></a>'


def storefront_site_header(pages, sections, *, current, home, rtl, theme, section_language,
                           page_languages=None, brand=None, brand_src=None, brand_language=None):
    """Give a storefront one native navigation header, including its local section links."""
    pages_label, gallery = ui_copy(rtl, _NAV_COPY)
    menu, home_label, section_label = ui_copy(rtl, _STOREFRONT_COPY)
    ui_lang = ui_text_language(rtl)
    lang = f' lang="{ui_lang}"' if ui_lang else ""
    page_languages = page_languages or {}
    gallery_href = "../../index.html"
    identity = (site_brand_link(brand, gallery_href, src=brand_src, language=brand_language, wrap_wordmark=True) if brand else
                _page_link(gallery_href, gallery, language=ui_lang))
    page_links = []
    for slug, title in pages:
        language = page_languages.get(slug)
        if slug == home and brand and title.strip().casefold() == brand.name.strip().casefold():
            title, language = home_label, ui_lang
        page_links.append(_page_link(f"../{slug}/index.html", title, active=slug == current, language=language))
    page_links = "".join(page_links)
    section_links = "".join(_page_link(f"#{target}", label, language=section_language) for target, label in sections)
    mobile_sections = f'<nav aria-label="{section_label}"{lang}>{section_links}</nav>' if section_links else ""
    desktop_sections = (f'<nav class="storefront-site-sections" aria-label="{section_label}"{lang}>'
                        f'{section_links}</nav>') if section_links else ""
    return f'''<header class="site-topbar storefront-site-header">
  <div class="storefront-site-row">
    {identity}
    <nav class="storefront-site-desktop" aria-label="{pages_label}"{lang}>{page_links}</nav>
    <details class="storefront-site-menu" name="storefront-controls">
      <summary{lang}>{menu}</summary>
      <div class="storefront-site-menu-panel"><nav aria-label="{pages_label}"{lang}>{page_links}</nav>{mobile_sections}</div>
    </details>
    {theme}
  </div>
  {desktop_sections}
</header>'''


def site_topbar(pages, *, current=None, rtl=False, from_index=False, page_languages=None,
                brand=None, brand_src=None, brand_language=None):
    """Render the gallery and site-page links in their declared order."""
    label, gallery = ui_copy(rtl, _NAV_COPY)
    page_languages = page_languages or {}
    ui_lang = ui_text_language(rtl)
    lang_attr = f' lang="{ui_lang}"' if ui_lang else ""
    gallery_href = "index.html" if from_index else "../../index.html"
    page_prefix = "pages" if from_index else ".."
    destinations = [(gallery_href, gallery, from_index, None)]
    destinations.extend(
        (f"{page_prefix}/{slug}/index.html", title, slug == current and not from_index, page_languages.get(slug))
        for slug, title in pages
    )
    links = ["    " + _page_link(href, title, active=active, language=language)
             for href, title, active, language in destinations]
    if brand is not None:
        links[0] = "    " + site_brand_link(
            brand, gallery_href, src=brand_src, language=brand_language, active=from_index,
        )
    return "\n".join([
        f'<nav class="site-topbar" aria-label="{label}"{lang_attr}>',
        '  <div class="site-topbar-links">',
        *links,
        "  </div>",
        "</nav>",
    ])
