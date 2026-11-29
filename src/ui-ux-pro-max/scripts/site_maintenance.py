"""Render an optional maintenance document for a generated site."""

from datetime import datetime
from html import escape
import re

from site_not_found import _asset_prefix
from template_brand import brand_head, brand_mark
from template_locale import language_tag, ui_copy, ui_language
from template_preset_support import check_fields, text, web_link


MAINTENANCE_FIELDS = ("title", "message", "recovery_estimate", "status_url", "recovery_deadline")
_STATUS_PATH = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*(?:/[A-Za-z0-9][A-Za-z0-9._-]*)*")
_DEADLINE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:Z|[+-][0-9]{2}:[0-9]{2})")
MAINTENANCE_CSS = """\
.site-maintenance {
  box-sizing: border-box;
  max-inline-size: 37rem;
  margin: clamp(2rem, 12vh, 7rem) auto 2rem;
  padding: clamp(1rem, 5vw, 2.5rem);
  border: 1px solid var(--color-border);
  border-inline-start: .3rem solid var(--color-primary);
  border-radius: .75rem;
  background: var(--color-card);
  color: var(--color-card-foreground);
  overflow-wrap: anywhere;
}
.site-maintenance .brand-identity { margin-block-end: 1.25rem; }
.site-maintenance h1 { margin-block: .25rem .75rem; font-size: clamp(1.7rem, 6vw, 2.6rem); }
.site-maintenance p { white-space: pre-wrap; }
.site-maintenance a { display: inline-flex; align-items: center; min-block-size: 44px; }
.maintenance-countdown {
  display: inline-block;
  min-inline-size: var(--maintenance-countdown-width, 8ch);
  font-family: ui-monospace, monospace;
  font-variant-numeric: tabular-nums;
}
.maintenance-countdown[hidden] { display: none; }
"""
MAINTENANCE_SCRIPT = r"""
(() => {
  const timer = document.querySelector("[data-maintenance-deadline]");
  if (!timer) return;
  const end = Date.parse(timer.dataset.maintenanceDeadline);
  const format = new Intl.NumberFormat(document.documentElement.lang || "en", {
    minimumIntegerDigits: 2, useGrouping: false,
  });
  const time = () => Math.max(0, Math.ceil((end - Date.now()) / 1000));
  const update = () => {
    const total = time();
    const digits = [Math.floor(total / 3600), Math.floor(total / 60) % 60, total % 60];
    const formatted = digits.map(value => format.format(value)).join(":");
    if (formatted !== timer.textContent) timer.textContent = formatted;
    if (total === 0) clearInterval(interval);
  };
  timer.style.setProperty("--maintenance-countdown-width", (Math.max(2, String(Math.floor(time() / 3600)).length) + 6) + "ch");
  const interval = setInterval(update, 250);
  update();
  timer.hidden = false;
})();
"""
COPY = {
    "es": ("Mantenimiento programado", "El sitio no está disponible temporalmente. Inténtalo más tarde.",
           "Hora prevista de regreso", "Consultar el estado del servicio"),
    "fr": ("Maintenance planifiée", "Le site est temporairement indisponible. Réessayez plus tard.",
           "Rétablissement prévu", "Consulter l’état du service"),
    "en": ("Scheduled maintenance", "The site is temporarily unavailable. Please try again later.",
           "Expected return", "Check service status"),
    "fa": ("تعمیرات برنامه‌ریزی‌شده", "سایت موقتاً در دسترس نیست. لطفاً بعداً دوباره تلاش کنید.",
           "زمان تقریبی بازگشت", "بررسی وضعیت سرویس"),
    "ar": ("صيانة مجدولة", "الموقع غير متاح مؤقتًا. يرجى المحاولة لاحقًا.",
           "العودة المتوقعة", "تحقق من حالة الخدمة"),
    "he": ("תחזוקה מתוכננת", "האתר אינו זמין באופן זמני. נסו שוב מאוחר יותר.",
           "מועד חזרה משוער", "בדיקת מצב השירות"),
    "zh": ("计划维护", "网站暂时无法访问，请稍后重试。", "预计恢复时间", "查看服务状态"),
    "ja": ("定期メンテナンス", "サイトは一時的に利用できません。時間をおいてお試しください。",
           "復旧予定", "サービス状況を確認"),
    "hi": ("निर्धारित रखरखाव", "साइट अस्थायी रूप से उपलब्ध नहीं है। कृपया बाद में फिर कोशिश करें।",
           "वापसी का अनुमान", "सेवा की स्थिति देखें"),
    "de": ("Geplante Wartung", "Die Website ist vorübergehend nicht verfügbar. Bitte versuchen Sie es später erneut.",
           "Voraussichtliche Rückkehr", "Dienststatus prüfen"),
}


def render_maintenance(options, rtl, *, brand=None, brand_src=None, offline=False,
                       stylesheets=("assets/base.css", "assets/theme.css")):
    check_fields(options, (), (*MAINTENANCE_FIELDS, "base_path"), "Site maintenance")
    prefix = _asset_prefix(options.get("base_path"), "Site maintenance.base_path")
    if offline:
        prefix = ""
    language = language_tag(rtl)
    direction = "rtl" if rtl else "ltr"
    ui_lang = ui_language(rtl)
    default_lang = "" if ui_lang == language else f' lang="{ui_lang}"'
    default_title, default_message, estimate_label, status_label = (escape(label) for label in ui_copy(rtl, COPY))
    title = text(options["title"], "Site maintenance.title") if "title" in options else default_title
    message = text(options["message"], "Site maintenance.message") if "message" in options else default_message
    title_lang = "" if "title" in options else default_lang
    message_lang = "" if "message" in options else default_lang
    details = ""
    countdown_script = ""
    deadline = options.get("recovery_deadline")
    if "recovery_deadline" in options:
        try:
            if not isinstance(deadline, str) or not _DEADLINE.fullmatch(deadline):
                raise ValueError
            parsed = datetime.fromisoformat(deadline)
            if parsed.tzinfo is None:
                raise ValueError
        except ValueError as error:
            raise ValueError("Site maintenance.recovery_deadline must be an ISO timestamp with a timezone.") from error
        countdown_script = f'  <script defer src="{prefix}assets/maintenance-countdown.js"></script>\n'
    if "recovery_estimate" in options or deadline is not None:
        estimate = text(options.get("recovery_estimate", deadline), "Site maintenance.recovery_estimate")
        if deadline is not None:
            estimate = (
                f'<time datetime="{deadline}"><bdi>{estimate}</bdi></time> '
                f'<bdi class="maintenance-countdown" data-maintenance-deadline="{deadline}" aria-hidden="true" hidden></bdi>'
            )
        else:
            estimate = f"<bdi>{estimate}</bdi>"
        details += f'<p><strong{default_lang}>{estimate_label}</strong> {estimate}</p>'
    if "status_url" in options:
        destination = options["status_url"]
        if isinstance(destination, str) and _STATUS_PATH.fullmatch(destination):
            url = prefix + destination
        else:
            url = web_link(destination, "Site maintenance.status_url")
        details += f'<a href="{url}"{default_lang}>{status_label}</a>'
    brand_asset = prefix + brand_src if brand_src else None
    identity = ""
    if brand is not None:
        identity = f'<div class="brand-identity">{brand_mark(brand, src=brand_asset)}<bdi>{escape(brand.name)}</bdi></div>'
    styles = "".join(f'  <link rel="stylesheet" href="{escape(prefix + path, quote=True)}">\n'
                     for path in stylesheets)
    return f"""<!doctype html>
<html lang="{language}" dir="{direction}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="color-scheme" content="light dark">
  <meta name="robots" content="noindex">
  <title{title_lang}>503 — {title}</title>
  {brand_head(brand, src=brand_asset)}
{styles}  <link rel="stylesheet" href="{prefix}maintenance.css">
{countdown_script.rstrip()}
</head>
<body>
  <main class="site-maintenance">
    {identity}
    <h1{title_lang}>{title}</h1>
    <p{message_lang}>{message}</p>
    {details}
  </main>
</body>
</html>
"""
