"""Render an optional branded error document for static site hosting."""

from html import escape
import re

from site_navigation import ui_text_language
from template_brand import brand_head
from template_locale import language_tag, ui_copy
from template_preset_support import check_fields, text


_BASE_PATH = re.compile(r"/(?:[A-Za-z0-9_.~-]+/)*[A-Za-z0-9_.~-]*/?")
_COPY = {
    "es": ("Página no encontrada", "Comprueba la dirección o vuelve a la página principal.", "Volver al inicio"),
    "fr": ("Page introuvable", "Vérifiez l’adresse ou revenez à l’accueil.", "Retour à l’accueil"),
    "en": ("Page not found", "Check the address or return to the home page.", "Back to home"),
    "fa": ("صفحه پیدا نشد", "نشانی را بررسی کنید یا به صفحهٔ اصلی برگردید.", "بازگشت به صفحهٔ اصلی"),
    "ar": ("الصفحة غير موجودة", "تحقّق من العنوان أو عد إلى الصفحة الرئيسية.", "العودة إلى الصفحة الرئيسية"),
    "he": ("הדף לא נמצא", "בדקו את הכתובת או חזרו לדף הבית.", "חזרה לדף הבית"),
    "zh": ("找不到页面", "请检查网址或返回首页。", "返回首页"),
    "ja": ("ページが見つかりません", "アドレスを確認するか、ホームに戻ってください。", "ホームに戻る"),
    "hi": ("पृष्ठ नहीं मिला", "पता जाँचें या मुख्य पृष्ठ पर लौटें।", "मुख्य पृष्ठ पर लौटें"),
    "de": ("Seite nicht gefunden", "Prüfen Sie die Adresse oder kehren Sie zur Startseite zurück.", "Zur Startseite"),
}

NOT_FOUND_COPY_FIELDS = ("title", "message", "home_label")
NOT_FOUND_CSS = """\
.site-not-found {
  max-inline-size: 39rem;
  margin-block: clamp(2rem, 12vh, 8rem) 2rem;
  padding: clamp(1rem, 5vw, 2.5rem);
  border: 1px solid var(--color-border);
  border-radius: .9rem;
  background: var(--color-card);
  color: var(--color-card-foreground);
  overflow-wrap: anywhere;
}
.site-not-found-code { margin: 0; font-weight: 700; }
.site-not-found h1 { margin-block: .35rem 0; font-size: clamp(1.8rem, 6vw, 2.75rem); }
.site-not-found p { white-space: pre-wrap; }
.site-not-found-home {
  display: inline-flex;
  align-items: center;
  min-block-size: 44px;
  max-inline-size: 100%;
  padding: .5rem .875rem;
  border-radius: .5rem;
  background: var(--color-primary);
  color: var(--color-on-primary);
  font-weight: 700;
  text-underline-offset: .16em;
}
"""


def _asset_prefix(base_path, field="Site not_found.base_path"):
    if base_path is None:
        return ""
    if (
        not isinstance(base_path, str) or not _BASE_PATH.fullmatch(base_path)
        or "//" in base_path or {".", ".."}.intersection(base_path.split("/"))
    ):
        raise ValueError(f"{field} must be a path like /docs/ or null for offline use.")
    return base_path.rstrip("/") + "/"


def render_not_found(options, rtl, *, brand=None, brand_src=None,
                     stylesheets=("assets/base.css", "assets/theme.css")):
    """Use a stable hosted prefix so the document works at any missing URL."""
    check_fields(options, (), (*NOT_FOUND_COPY_FIELDS, "base_path"), "Site not_found")
    default_title, default_message, default_home_label = ui_copy(rtl, _COPY)
    title = text(options.get("title", default_title), "Site not_found.title")
    message = text(options.get("message", default_message), "Site not_found.message")
    home_label = text(options.get("home_label", default_home_label), "Site not_found.home_label")
    prefix = _asset_prefix(options.get("base_path", "/"))
    language = language_tag(rtl)
    direction = "rtl" if rtl else "ltr"
    ui_lang = ui_text_language(rtl)
    default_lang = f' lang="{ui_lang}"' if ui_lang else ""
    lang_attrs = {name: "" if name in options else default_lang for name in NOT_FOUND_COPY_FIELDS}
    brand_meta = "" if brand is None else brand_head(brand, src=prefix + brand_src if brand_src else None)
    styles = "".join(f'  <link rel="stylesheet" href="{escape(prefix + path, quote=True)}">\n'
                     for path in stylesheets)
    return f"""<!doctype html>
<html lang="{language}" dir="{direction}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="color-scheme" content="light dark">
  <meta name="robots" content="noindex">
  <title{lang_attrs["title"]}>404 — {title}</title>
{brand_meta}{styles}  <link rel="stylesheet" href="{prefix}404.css">
</head>
<body>
  <main class="site-not-found">
    <p class="site-not-found-code"><bdi>404</bdi></p>
    <h1{lang_attrs["title"]}>{title}</h1>
    <p{lang_attrs["message"]}>{message}</p>
    <a class="site-not-found-home" href="{prefix}index.html"{lang_attrs["home_label"]}>{home_label}</a>
  </main>
</body>
</html>
"""
