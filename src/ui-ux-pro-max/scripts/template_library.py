"""Shared semantic sections for the project-owned HTML templates."""

import json
from html import escape
from itertools import repeat

import template_checkout
import template_redesign_commerce
import template_redesign_editorial
import template_redesign_reports
import template_redesign_workspaces
import template_sign_in
import template_weekly_report
import template_workflow_discovery
import template_workflow_operations
import template_workflow_services
from template_catalog import TEMPLATES
from template_locale import language_tag, ui_copy, ui_language
from template_localized_value import localized_markup, missing_value_markup
from template_markdown import render_markdown
from template_model import Section
from template_presentation import arrange_sections, compose_sections, is_section_key, presentation_attributes
from template_preset_navigation_support import navigation_href
from template_presets import page_navigation_sections
from template_shop_media import MAX_PAGE_IMAGE_BYTES, photo_markup, product_alternate_photos, section_photos


CATALOG_INTERACTION_STYLE = """
.catalog-page .catalog-error { color: var(--ui-text, var(--color-foreground)); font-weight: 650; }
.catalog-page .catalog-field [aria-invalid="true"] {
  border-color: var(--ui-danger, var(--color-destructive));
  box-shadow: inset 0 0 0 1px var(--ui-danger, var(--color-destructive));
}
.catalog-page .catalog-summary {
  inline-size: 100%;
  padding: var(--ui-space-2, .7rem);
  border: 2px solid var(--ui-danger, var(--color-destructive));
  border-radius: var(--ui-control-radius, .45rem);
}
.catalog-page .catalog-summary a {
  display: inline-flex;
  align-items: center;
  min-block-size: 44px;
  color: inherit;
}
.catalog-page .catalog-form button:disabled { cursor: not-allowed; }
.catalog-page .catalog-form [role="status"] { margin: 0; }
.catalog-page .catalog-form [data-form-outcome="success"]:not(:empty) {
  inline-size: 100%;
  padding: var(--ui-space-2) var(--ui-space-4);
  border-inline-start: .25rem solid var(--ui-success);
  border-radius: var(--ui-control-radius);
  background: var(--ui-muted);
  color: var(--ui-muted-text);
}
"""

CATALOG_BASE_STYLE = """
.catalog-page { gap: 1.5rem; padding-block: 1.75rem 3rem; overflow-wrap: anywhere; }
.catalog-page > header { width: 100%; padding: 0; border: 0; }
.catalog-page > header h1 {
  max-inline-size: 25ch;
  font-size: clamp(1.85rem, 5vw, 3rem);
  text-wrap: balance;
}
.catalog-page > header p { max-inline-size: 62ch; line-height: 1.55; }
/* Keep built-in English prose in reading order inside an RTL layout. */
.catalog-page[dir="rtl"][lang="en"] { text-align: right; }
:where(.catalog-page[dir="rtl"][lang="en"]) :where([dir]) { text-align: start; }
:where(.catalog-page[dir="rtl"][lang="en"]) :is(h1, h2, h3, p, blockquote, figcaption):lang(en) {
  unicode-bidi: plaintext;
}
.catalog-page .catalog-button {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-block-size: 44px;
  min-inline-size: 44px;
  max-inline-size: 100%;
  padding: .55rem 1rem;
  border: 1px solid transparent;
  border-radius: var(--ui-control-radius);
  background: var(--ui-action);
  color: var(--ui-action-text);
  font: inherit;
  font-weight: 700;
  line-height: 1.3;
  text-align: center;
  overflow-wrap: anywhere;
  text-decoration: none;
  cursor: pointer;
}
.catalog-page .catalog-button[data-action-kind="secondary"] {
  border-color: var(--color-outline-text);
  background: transparent;
  color: var(--color-outline-text);
}
.catalog-page .catalog-button:hover:not(:disabled) { text-decoration: underline; text-underline-offset: .16em; }
.catalog-page .catalog-button:disabled {
  border-color: var(--ui-border);
  background: var(--ui-muted);
  color: var(--ui-muted-text);
  cursor: not-allowed;
}
.catalog-page .catalog-body, .catalog-page .catalog-structure { display: grid; gap: 1rem; min-inline-size: 0; }
.catalog-page [data-section-kind] { min-inline-size: 0; padding: clamp(1rem, 2.4vw, 1.5rem); }
.catalog-page .catalog-body :is(p, dd, blockquote) { white-space: pre-wrap; }
.catalog-page nav { min-inline-size: 0; }
.catalog-page nav a {
  display: inline-flex;
  align-items: center;
  min-inline-size: 44px;
  min-block-size: 44px;
  padding-inline: .65rem;
  color: inherit;
}
.catalog-page .catalog-nav { display: flex; flex-wrap: wrap; gap: .5rem; align-self: start; }
.catalog-page .catalog-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 12rem), 1fr));
  gap: .75rem;
  margin-block-start: .75rem;
}
.catalog-page .catalog-card, .catalog-page .catalog-stat {
  min-inline-size: 0;
  padding: var(--ui-space-4);
  border: 1px solid var(--ui-border);
  border-radius: var(--ui-panel-radius);
  background: var(--ui-surface);
  color: var(--ui-surface-text);
}
.catalog-page .catalog-card h3 { font-size: 1.08rem; }
.catalog-page .catalog-stat dt { font-size: .875rem; line-height: 1.4; }
.catalog-page .catalog-grid--products .catalog-product-card {
  display: flex;
  flex-direction: column;
  min-inline-size: 0;
  overflow: hidden;
  padding: 0;
}
.catalog-page .catalog-product-info { padding: var(--ui-space-4); }
.catalog-page .catalog-product-info h3 { margin: 0; }
.catalog-page .catalog-product-link {
  display: inline-flex;
  align-items: center;
  min-block-size: 44px;
  min-inline-size: 44px;
  max-inline-size: 100%;
  color: inherit;
  text-decoration: underline;
  text-underline-offset: .16em;
}
.catalog-page .catalog-product-link:hover { text-decoration-thickness: .12em; }
.catalog-page .catalog-raster {
  display: block;
  inline-size: 100%;
  block-size: auto;
  aspect-ratio: 4 / 3;
  object-fit: contain;
  background: var(--color-muted);
}
.catalog-page .catalog-product-card .catalog-raster {
  border-block-end: 1px solid var(--color-border);
}
.catalog-page .catalog-photo-gallery {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 12rem), 1fr));
  gap: .75rem;
  margin-block-start: .75rem;
}
.catalog-page .catalog-photo-gallery :is(figure, article) {
  min-inline-size: 0;
  margin: 0;
  padding: 0;
  overflow: hidden;
  border: 1px solid var(--color-border);
  border-radius: .65rem;
  background: var(--color-card);
  color: var(--color-card-foreground);
}
.catalog-page .catalog-photo-gallery :is(figcaption, .catalog-image-caption) { padding: .85rem; }
.catalog-page .catalog-photo-gallery h3 { margin: 0; }
.catalog-page .catalog-photo-gallery p { margin-block: .35rem 0; }
.catalog-page .catalog-card p, .catalog-page .catalog-stat dd { margin-block: .5rem 0; margin-inline: 0; }
.catalog-page .catalog-product-info .catalog-price { margin-block-start: var(--ui-space-1); }
.catalog-page [data-section-kind="list"] > ul {
  display: grid;
  gap: var(--ui-space-3);
  margin-block-end: 0;
}
.catalog-page [data-section-kind="list"] > ul > li + li {
  border-block-start: 1px solid var(--ui-border);
  padding-block-start: var(--ui-space-3);
}
.catalog-page [data-section-kind="list"] > ul > li > p { margin-block: var(--ui-space-1) 0; }
.catalog-page :is(.catalog-stat dd, .catalog-price) {
  font-size: clamp(1.25rem, 1rem + 1vw, 1.65rem);
  font-weight: 700;
  line-height: 1.2;
  font-variant-numeric: tabular-nums;
}
.catalog-page :is(td, .catalog-order dd, .catalog-facts dd) { font-variant-numeric: tabular-nums; }
.catalog-page .metric-missing { font-size: .875rem; font-weight: 500; }
.catalog-page .catalog-timeline { list-style: none; padding-inline-start: 0; }
.catalog-page .catalog-timeline li { border-inline-start: 2px solid var(--color-border); padding: .6rem 1rem; }
.catalog-page .catalog-timeline li p { margin-block: .25rem .6rem; }
.catalog-page .catalog-facts > div {
  display: grid;
  grid-template-columns: minmax(5rem,.85fr) minmax(0,1.15fr);
  gap: .75rem;
  border-block-end: 1px solid var(--color-border);
  padding-block: .55rem;
}
.catalog-page .catalog-facts dd { margin: 0; }
.catalog-page .catalog-order > div:last-child { font-weight: 700; }
.catalog-page .catalog-table-region { min-inline-size: 0; }
.catalog-page .catalog-table-hint { margin-block: 0 .45rem; font-size: .9rem; }
.catalog-page .catalog-table { overflow-x: auto; max-inline-size: 100%; }
.catalog-page table { inline-size: 100%; min-inline-size: 24rem; border-collapse: collapse; }
.catalog-page th, .catalog-page td {
  border-block-end: 1px solid var(--color-border);
  padding: .65rem;
  text-align: start;
  overflow-wrap: break-word;
  white-space: pre-wrap;
}
.catalog-page summary { min-block-size: 44px; padding-block: .6rem; cursor: pointer; }
.catalog-page details + details { margin-block-start: .5rem; }
.catalog-page .catalog-markdown pre {
  padding: .75rem;
  border: 1px solid var(--color-border);
  border-radius: .45rem;
  background: var(--color-muted);
  color: var(--color-muted-foreground);
  white-space: pre-wrap;
}
.catalog-page blockquote { margin-inline: 0; padding-inline-start: 1rem; border-inline-start: 3px solid var(--color-border); }
.catalog-page .catalog-form { display: grid; gap: var(--ui-space-4, 1rem); max-inline-size: 39rem; justify-items: start; }
.catalog-page .catalog-field-group {
  display: grid;
  align-items: start;
  gap: var(--ui-space-4, 1rem);
  inline-size: 100%;
  min-inline-size: 0;
  margin: 0;
  padding: 0;
  border: 0;
}
.catalog-page .catalog-field { display: grid; gap: .35rem; inline-size: 100%; min-inline-size: 0; }
.catalog-page .catalog-field label { font-weight: 650; }
.catalog-page .catalog-field :is(input,textarea) {
  inline-size: 100%;
  min-block-size: 44px;
  padding: .55rem .7rem;
  border: 1px solid var(--ui-text, var(--color-foreground));
  border-radius: var(--ui-control-radius, .45rem);
  background: var(--ui-canvas, var(--color-background));
  color: var(--ui-text, var(--color-foreground));
  font: inherit;
}
.catalog-page .catalog-field textarea { min-block-size: 6rem; resize: vertical; }
.catalog-page .catalog-field small { color: var(--ui-muted-text, var(--color-muted-foreground)); }
.catalog-page :focus-visible { outline: 3px solid var(--ui-focus, currentColor); outline-offset: 2px; }
.catalog-page .catalog-table:focus-visible { outline-offset: -3px; }
.catalog-page [tabindex="-1"] { scroll-margin-block-start: .7rem; }
@media (min-width: 50rem) {
  .catalog-rail:not(.catalog-page--no-nav, .catalog-workflow) .catalog-structure { grid-template-columns: minmax(10rem,.7fr) minmax(0,2.8fr); }
  .catalog-rail:not(.catalog-workflow) .catalog-nav { display: grid; }
  .catalog-split:not(.catalog-workflow) .catalog-body { grid-template-columns: minmax(0,1.3fr) minmax(0,1fr); align-items: start; }
  .catalog-split:not(.catalog-workflow) [data-section-kind="table"] { grid-column: 1 / -1; }
}
"""

CATALOG_STYLE = CATALOG_BASE_STYLE + CATALOG_INTERACTION_STYLE

_SPECIALIZED = {
    "account-sign-in": ("sign-in", template_sign_in),
    "shop-checkout": ("checkout", template_checkout),
    "dev-report-owner-weekly": ("weekly-report", template_weekly_report),
}

_WORKFLOW_MODULES = (
    template_workflow_discovery,
    template_workflow_operations,
    template_workflow_services,
)
_WORKFLOWS = {
    key: (profile, module)
    for module in _WORKFLOW_MODULES
    for key, profile in module.WORKFLOWS.items()
}

_REDESIGN_MODULES = (
    ("commerce", template_redesign_commerce),
    ("workspaces", template_redesign_workspaces),
    ("editorial", template_redesign_editorial),
    ("reports", template_redesign_reports),
)
_REDESIGNS = {key: (track, module) for track, module in _REDESIGN_MODULES for key in module.KEYS}

_PAIR_SECTIONS = {"cards", "stats", "list", "steps", "facts", "faq", "callout", "quote", "articles", "gallery", "order", "navigation"}
_TRIPLE_SECTIONS = {"timeline", "pricing", "form", "products"}
_INPUT_TYPES = {"text", "email", "password", "tel", "date", "search", "number", "decimal", "textarea"}
_PASSWORD_VISIBILITY = {
    "en": "Show password", "fa": "نمایش رمز عبور", "ar": "إظهار كلمة المرور",
    "he": "הצגת סיסמה", "zh": "显示密码", "ja": "パスワードを表示", "hi": "पासवर्ड दिखाएँ",
    "de": "Passwort anzeigen", "es": "Mostrar contraseña", "fr": "Afficher le mot de passe",
}
_CARD_KINDS = {"cards", "articles", "gallery", "callout"}
SECTION_OPTIONAL_FIELDS = frozenset({"images", "alternate_images", "key", "links"})
_ACTION_LINK_TEMPLATES = {
    "shop-product", "account-sign-in", "account-recovery", "product-pricing",
    "creative-project-inquiry", "support-help-center", "support-ticket", "support-return-guide",
}
_TYPED_COLUMNS = {
    ("stats", 0): ("number", "money"),
    ("timeline", 0): ("date", "timestamp"),
    ("facts", 1): ("number", "money", "date", "timestamp"),
    ("order", 1): ("number", "money", "date", "timestamp"),
    ("pricing", 1): ("money",),
    ("products", 1): ("money",),
}
_LOCALE = {
    "es": ("En esta página", "Formulario de ejemplo. Usa datos de prueba.", "Validar los campos de ejemplo",
           "Campos de ejemplo comprobados. No se enviaron datos.", "Revisa los campos resaltados.",
           "Activa JavaScript para comprobar los campos de ejemplo de esta página."),
    "fr": ("Sur cette page", "Formulaire de démonstration. Utilisez des données fictives.", "Vérifier les champs d’exemple",
           "Champs d’exemple vérifiés. Aucune information n’a été envoyée.", "Vérifiez les champs signalés.",
           "Activez JavaScript pour vérifier les champs d’exemple de cette page."),
    False: ("On this page", "Preview form. Use sample information.", "Check sample fields",
            "Sample fields checked. No information was submitted.", "Review the highlighted fields.",
            "Enable JavaScript to check the sample fields on this page."),
    True: ("در این صفحه", "فرم پیش‌نمایش است. از اطلاعات نمونه استفاده کنید.", "بررسی فیلدهای نمونه",
           "فیلدهای نمونه بررسی شدند. هیچ اطلاعاتی ارسال نشد.", "فیلدهای مشخص‌شده را بررسی کنید.",
           "برای بررسی فیلدهای نمونه در همین صفحه، جاوااسکریپت را فعال کنید."),
    'ar': ('في هذه الصفحة', 'نموذج معاينة. استخدم بيانات تجريبية.', 'تحقق من الحقول التجريبية', 'تم التحقق من الحقول التجريبية. لم تُرسل أي بيانات.', 'راجع الحقول المميزة.', 'فعّل JavaScript للتحقق من الحقول التجريبية في هذه الصفحة.'),
    'he': ('בעמוד זה', 'טופס תצוגה מקדימה. יש להזין נתונים לדוגמה.', 'בדיקת השדות לדוגמה', 'השדות לדוגמה נבדקו. לא נשלחו נתונים.', 'יש לבדוק את השדות המודגשים.', 'יש להפעיל JavaScript כדי לבדוק את השדות לדוגמה בעמוד זה.'),
    'zh': ('本页内容', '表单预览。请使用示例数据。', '检查示例字段', '示例字段已检查，未提交任何信息。', '请检查高亮显示的字段。', '请启用 JavaScript 以检查本页的示例字段。'),
    'ja': ('このページの内容', 'フォームのプレビューです。サンプル情報を使用してください。', 'サンプル項目を確認', 'サンプル項目を確認しました。情報は送信されていません。', '強調表示された項目を確認してください。', 'このページのサンプル項目を確認するには、JavaScript を有効にしてください。'),
    'hi': ('इस पेज पर', 'फ़ॉर्म की झलक। नमूना जानकारी इस्तेमाल करें।', 'नमूना फ़ील्ड जाँचें', 'नमूना फ़ील्ड जाँच लिए गए। कोई जानकारी नहीं भेजी गई।', 'हाइलाइट किए गए फ़ील्ड देखें।', 'इस पेज के नमूना फ़ील्ड जाँचने के लिए JavaScript चालू करें।'),
    'de': ('Auf dieser Seite', 'Formularvorschau. Bitte Beispieldaten verwenden.', 'Beispielfelder prüfen', 'Beispielfelder geprüft. Es wurden keine Daten übermittelt.', 'Markierte Felder prüfen.', 'JavaScript aktivieren, um die Beispielfelder auf dieser Seite zu prüfen.'),
}
_FORM_MESSAGES = {
    "es": {"required": "Introduce un valor.", "email": "Introduce una dirección de correo con nombre y dominio.",
           "wholeNumber": "Introduce un número entero.", "invalid": "Introduce un valor válido."},
    "fr": {"required": "Saisissez une valeur.", "email": "Saisissez une adresse e-mail avec un nom et un domaine.",
           "wholeNumber": "Saisissez un nombre entier.", "invalid": "Saisissez une valeur valide."},
    False: {
        "required": "Enter a value for this field.",
        "email": "Enter an email address with a name and domain.",
        "wholeNumber": "Enter a whole number.",
        "invalid": "Enter a valid value for this field.",
    },
    True: {
        "required": "برای این فیلد مقداری وارد کنید.",
        "email": "نشانی ایمیل را با نام کاربری و دامنه وارد کنید.",
        "wholeNumber": "یک عدد صحیح وارد کنید.",
        "invalid": "برای این فیلد مقدار معتبری وارد کنید.",
    },
    'ar': {
        'required': 'أدخل قيمة لهذا الحقل.',
        'email': 'أدخل عنوان بريد إلكتروني يحتوي على اسم ونطاق.',
        'wholeNumber': 'أدخل عددًا صحيحًا.',
        'invalid': 'أدخل قيمة صالحة لهذا الحقل.',
    },
    'he': {
        'required': 'יש להזין ערך בשדה זה.',
        'email': 'יש להזין כתובת דוא״ל תקינה עם שם ותחום.',
        'wholeNumber': 'יש להזין מספר שלם.',
        'invalid': 'יש להזין ערך תקין בשדה זה.',
    },
    'zh': {
        'required': '请输入此字段的值。',
        'email': '请输入包含用户名和域名的电子邮件地址。',
        'wholeNumber': '请输入整数。',
        'invalid': '请输入此字段的有效值。',
    },
    'ja': {
        'required': 'この項目に値を入力してください。',
        'email': 'ユーザー名とドメインを含むメールアドレスを入力してください。',
        'wholeNumber': '整数を入力してください。',
        'invalid': 'この項目に有効な値を入力してください。',
    },
    'hi': {
        'required': 'इस फ़ील्ड में कोई मान दर्ज करें।',
        'email': 'नाम और डोमेन वाला ईमेल पता दर्ज करें।',
        'wholeNumber': 'एक पूर्णांक दर्ज करें।',
        'invalid': 'इस फ़ील्ड में मान्य मान दर्ज करें।',
    },
    'de': {
        'required': 'Geben Sie einen Wert für dieses Feld ein.',
        'email': 'Geben Sie eine E-Mail-Adresse mit Name und Domain ein.',
        'wholeNumber': 'Geben Sie eine ganze Zahl ein.',
        'invalid': 'Geben Sie einen gültigen Wert für dieses Feld ein.',
    },
}
_TABLE_HINT = {
    "es": "Desplázate lateralmente si no se ven todas las columnas.",
    "fr": "Faites défiler horizontalement si certaines colonnes sont masquées.",
    "en": "Scroll sideways if some columns are out of view.",
    "fa": "اگر برخی ستون‌ها دیده نمی‌شوند، جدول را افقی پیمایش کنید.",
    'ar': 'مرّر الجدول أفقيًا إذا لم تظهر بعض الأعمدة.',
    'he': 'אם חלק מהעמודות אינן גלויות, יש לגלול את הטבלה לרוחב.',
    'zh': '如果部分列不可见，请横向滚动表格。',
    'ja': '表示されない列がある場合は、表を横にスクロールしてください。',
    'hi': 'कुछ कॉलम न दिखें तो तालिका को आड़ा स्क्रॉल करें।',
    'de': 'Scrollen Sie horizontal, wenn nicht alle Spalten sichtbar sind.',
}
_FORM_BEHAVIOR = """
for (const form of document.querySelectorAll(".catalog-form")) {
  if (form.dataset.catalogEnhanced === "true") continue;
  const fields = [...form.querySelectorAll("input, textarea")];
  const summary = form.querySelector(".catalog-summary");
  const links = summary.querySelector("ul");
  const status = form.querySelector("[role=status]");
  const submit = form.querySelector('button[type="submit"]');
  const fallback = form.querySelector(".catalog-form-fallback");
  const messages = JSON.parse(form.dataset.fieldErrors);
  const checkout = form.closest(".commerce-checkout-grid")?.closest('[data-template-key="shop-checkout"]');
  const checkoutSteps = checkout?.querySelectorAll(".commerce-checkout-progress ol > li");
  let previousStep;

  function showStatus(message) {
    status.textContent = message;
    if (!checkoutSteps || checkoutSteps.length < 2) return;
    const step = checkoutSteps[Number(Boolean(message))];
    if (step === previousStep) return;
    previousStep?.removeAttribute("aria-current");
    step.setAttribute("aria-current", "step");
    previousStep = step;
  }

  function messageFor(field) {
    const validity = field.validity;
    if (validity.badInput) return messages.invalid;
    if (validity.valueMissing || (field.required && !field.hasAttribute("data-catalog-password") && !field.value.trim())) {
      return messages.required;
    }
    if (validity.typeMismatch && field.type === "email") return messages.email;
    if (validity.stepMismatch) return messages.wholeNumber;
    return validity.valid ? "" : messages.invalid;
  }

  function showError(field, message) {
    const error = document.getElementById(field.id + "-error");
    const hint = field.id + "-hint";
    field.setAttribute("aria-describedby", message ? hint + " " + error.id : hint);
    if (message) field.setAttribute("aria-invalid", "true");
    else field.removeAttribute("aria-invalid");
    if (error.textContent !== message) error.textContent = message;
  }

  function updateSummary(invalid) {
    links.replaceChildren();
    summary.hidden = invalid.length < 2;
    if (summary.hidden) return;
    for (const field of invalid) {
      const item = document.createElement("li");
      const link = document.createElement("a");
      link.href = "#" + field.id;
      link.textContent = field.labels[0].textContent;
      link.addEventListener("click", event => {
        event.preventDefault();
        field.focus();
      });
      item.append(link);
      links.append(item);
    }
  }

  for (const field of fields) {
    field.addEventListener("input", () => {
      if (field.hasAttribute("aria-invalid")) {
        const message = messageFor(field);
        showError(field, message);
        if (!message) updateSummary(fields.filter(control => control.hasAttribute("aria-invalid")));
      }
      showStatus("");
    });
  }
  for (const toggle of form.querySelectorAll("[data-password-visibility]")) {
    const field = document.getElementById(toggle.getAttribute("aria-controls"));
    toggle.hidden = false;
    toggle.addEventListener("click", () => {
      const visible = field.type === "password";
      field.type = visible ? "text" : "password";
      toggle.setAttribute("aria-pressed", String(visible));
    });
  }
  form.addEventListener("submit", event => {
    event.preventDefault();
    showStatus("");
    const invalid = fields.filter(field => {
      const message = messageFor(field);
      showError(field, message);
      return message !== "";
    });
    updateSummary(invalid);
    if (invalid.length > 1) summary.focus();
    else if (invalid.length === 1) invalid[0].focus();
    else showStatus(form.dataset.confirmation);
  });
  form.noValidate = true;
  submit.disabled = false;
  fallback.hidden = true;
  form.dataset.catalogEnhanced = "true";
  showStatus("");
}
"""
CATALOG_BASE_JS = _FORM_BEHAVIOR.lstrip()


def catalog_page_style(key):
    """Return the stylesheet for a layout with its own page composition."""
    variant = _SPECIALIZED.get(key)
    return variant[1].STYLE if variant else ""


def catalog_workflow_styles(keys):
    """Return each reusable workflow stylesheet used by the selected templates once."""
    modules = {_WORKFLOWS[key][1] for key in keys if key in _WORKFLOWS}
    return "".join(module.STYLE for module in _WORKFLOW_MODULES if module in modules)


def catalog_redesign_styles(keys):
    """Load each selected design track’s styles once in a site export."""
    modules = {_REDESIGNS[key][1] for key in keys if key in _REDESIGNS}
    return "".join(module.CSS for _, module in _REDESIGN_MODULES if module in modules)


def template_example(key):
    template = TEMPLATES[key]
    return {
        "title": template.title,
        "description": template.description,
        "action": template.action,
        "sections": [
            {"kind": section.kind, "title": section.title, "rows": [list(row) for row in section.rows]}
            for section in template.sections
        ],
    }


def _validate_section_key(key, field):
    if not is_section_key(key):
        raise ValueError(f"{field} must start with a lowercase ASCII letter and use lowercase letters, digits, or hyphens.")


def _validate_section(section, *, allow_empty=False):
    if not section.rows:
        if allow_empty and section.kind in {"list", "products"}:
            return
        raise ValueError(f"{section.title} needs at least one row")
    if section.kind == "markdown":
        if len(section.rows) != 1 or len(section.rows[0]) != 1 or not isinstance(section.rows[0][0], str):
            raise ValueError(f"{section.title} needs one row of Markdown text")
        return
    if section.kind == "table":
        width = len(section.rows[0])
        if width < 2 or (not allow_empty and len(section.rows) < 2) or any(len(row) != width for row in section.rows):
            raise ValueError(f"{section.title} needs headings and rows of the same width")
        return
    if section.kind in _PAIR_SECTIONS:
        width = 2
    elif section.kind in _TRIPLE_SECTIONS:
        width = 3
    else:
        raise ValueError(f"Unsupported section kind: {section.kind}")
    if any(len(row) != width for row in section.rows):
        raise ValueError(f"{section.title} needs {width} text values per row")
    if section.kind == "form" and any(not isinstance(row[1], str) or row[1] not in _INPUT_TYPES for row in section.rows):
        raise ValueError(f"{section.title} uses an unsupported field type")


def _table(rows, heading, rtl, *, record_attributes=None, row_details=None):
    hint = ui_copy(rtl, _TABLE_HINT)
    ui_lang = ui_language(rtl)
    columns = "".join(f'<th scope="col">{label}</th>' for label in rows[0])
    body = "".join(
        f'<tr{attrs}><th scope="row">{name}</th>' + "".join(f"<td>{value}</td>" for value in others) + "</tr>" + detail
        for (name, *others), attrs, detail in zip(
            rows[1:], record_attributes if record_attributes is not None else repeat(""),
            row_details if row_details is not None else repeat(""),
        )
    )
    return (
        f'<div class="catalog-table-region"><p class="catalog-table-hint" lang="{ui_lang}">{hint}</p>'
        f'<div class="catalog-table" role="region" aria-labelledby="{heading}" tabindex="0">'
        f'<table aria-labelledby="{heading}"><thead><tr>{columns}</tr></thead><tbody>{body}</tbody></table>'
        f'</div></div>'
    )


def _form(rows, section_id, rtl):
    _, hint, action, confirmation, errors, unavailable = ui_copy(rtl, _LOCALE)
    ui_lang = ui_language(rtl)
    messages = escape(json.dumps(ui_copy(rtl, _FORM_MESSAGES), ensure_ascii=False))
    parts = []
    for index, (label, kind, example) in enumerate(rows, 1):
        field = f"{section_id}-field-{index}"
        attrs = f'id="{field}" aria-describedby="{field}-hint" required'
        if kind == "textarea":
            control = f'<textarea {attrs} rows="3"></textarea>'
        else:
            input_type = "number" if kind == "decimal" else kind
            step = ' step="any"' if kind == "decimal" else ""
            password_flag = ' data-catalog-password' if kind == "password" else ""
            control = f'<input type="{input_type}"{step}{password_flag} {attrs}>'
            if kind == "password":
                visibility = escape(ui_copy(rtl, _PASSWORD_VISIBILITY), quote=True)
                control = (
                    f'<div class="catalog-password-control">{control}'
                    f'<button type="button" data-password-visibility aria-controls="{field}" '
                    f'aria-label="{visibility}" aria-pressed="false" lang="{ui_lang}" hidden>'
                    '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" '
                    'stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
                    '<path d="M2 12s3.5-6 10-6 10 6 10 6-3.5 6-10 6S2 12 2 12Z"/><circle cx="12" cy="12" r="2.5"/>'
                    '<path class="password-slash" d="m5 4 14 16"/></svg></button></div>'
                )
        parts.append(
            f'<div class="catalog-field"><label for="{field}">{label}</label>{control}'
            f'<small id="{field}-hint">{example}</small>'
            f'<span id="{field}-error" class="catalog-error" lang="{ui_lang}" aria-live="polite"></span></div>'
        )
    return (
        f'<form class="catalog-form" method="dialog" autocomplete="off" '
        f'data-confirmation="{escape(confirmation)}" data-field-errors="{messages}">'
        f'<p lang="{ui_lang}">{hint}</p><div class="catalog-summary" role="group" '
        f'aria-label="{escape(errors)}" lang="{ui_lang}" tabindex="-1" hidden>'
        f'<strong lang="{ui_lang}">{errors}</strong><ul></ul></div>'
        f'<fieldset class="catalog-field-group" aria-labelledby="{section_id}-heading">'
        + "".join(parts)
        + '</fieldset>'
        + f'<p class="catalog-form-fallback" lang="{ui_lang}">{unavailable}</p>'
        f'<button class="catalog-button" type="submit" lang="{ui_lang}" disabled>{action}</button>'
        f'<p role="status" lang="{ui_lang}" data-form-outcome="success"></p></form>'
    )


def product_links(section, fields, location):
    """Validate the optional destination of each product row."""
    if "links" not in fields:
        return ()
    if section.kind != "products":
        raise ValueError(f"{location}.links are supported only for product sections.")
    links = fields["links"]
    if not isinstance(links, list) or len(links) != len(section.rows):
        raise ValueError(f"{location}.links must have one URL or null per product row.")
    return tuple(
        navigation_href(url, f"{location}.links[{index}]") if url is not None else None
        for index, url in enumerate(links)
    )


def _product_title(title, link):
    return f'<a class="catalog-product-link" {link}>{title}</a>' if link is not None else title


def _product_cards(rows, photos, links, attributes, alternates):
    items = []
    for (title, price, body), photo, link, attrs, alternate in zip(
        rows, photos, links or repeat(None), attributes, alternates or repeat(None),
    ):
        image = photo_markup(photo)
        if alternate:
            second = photo_markup(alternate).replace('<img ', '<img aria-hidden="true" ', 1)
            image = f'<div class="motion-product-photos" tabindex="0">{image}{second}</div>'
        items.append(
            f'<article class="catalog-card catalog-product-card"{attrs}>'
            f'{image}<div class="catalog-product-info"><h3>{_product_title(title, link)}</h3>'
            f'<p class="catalog-price">{price}</p><p>{body}</p></div></article>'
        )
    return '<div class="catalog-grid catalog-grid--products">' + "".join(items) + '</div>'


def _photo_gallery(rows, photos, section_id, rtl, *, product_media=False):
    if product_media:
        from template_motion_commerce import gallery_controls

        group, enlarge, language = gallery_controls(rtl)
    radio_group = product_media and sum(photo is not None for photo in photos) > 1
    first = True
    items = []
    for index, ((title, body), photo) in enumerate(zip(rows, photos), 1):
        caption = f'<h3>{title}</h3><p>{body}</p>'
        if photo is None:
            items.append(f'<article><div class="catalog-image-caption">{caption}</div></article>')
        elif product_media:
            image_id = f"{section_id}-image-{index}"
            checked = " checked" if first else ""
            select = (
                f'<input type="radio" name="{section_id}-views" data-motion-photo-choice{checked}>'
                if radio_group else ""
            )
            title_text = f'<label>{select}{title}</label>' if radio_group else title
            zoom = (f'<label class="motion-photo-zoom" lang="{language}"><input type="checkbox" '
                    f'aria-controls="{image_id}" aria-label="{enlarge} — {title}">{enlarge}</label>')
            items.append(
                f'<figure class="motion-product-figure"><div class="motion-photo-frame" id="{image_id}" '
                f'role="region" aria-label="{title}" tabindex="0">{photo_markup(photo)}</div>'
                f'<figcaption><h3>{title_text}</h3><p>{body}</p>{zoom}</figcaption></figure>'
            )
            first = False
        else:
            items.append(f'<figure>{photo_markup(photo)}<figcaption>{caption}</figcaption></figure>')
    attributes = f' role="group" aria-label="{group}"' if radio_group else ""
    return f'<div class="catalog-photo-gallery"{attributes}>' + "".join(items) + '</div>'


def _section_body(section, section_id, rtl, *, photos=(), alternates=(), links=(), record_attributes=None,
                  order_disclosure=False, product_media=False):
    kind = section.kind
    if kind == "markdown":
        return render_markdown(section.rows[0][0])
    rows = []
    for index, row in enumerate(section.rows):
        rendered = []
        for column, value in enumerate(row):
            if isinstance(value, str):
                rendered.append(escape(value))
                continue
            field = f"{section.title}.rows[{index}][{column}]"
            allowed = (("number", "money", "date", "timestamp") if kind == "table" and index and column
                       else _TYPED_COLUMNS.get((kind, column)))
            if not allowed:
                raise ValueError(f"{field} must be text.")
            rendered.append(missing_value_markup(rtl) if value is None else localized_markup(value, field, allowed))
        rows.append(rendered)
    if kind == "table":
        return _table(rows, section_id + "-heading", rtl, record_attributes=record_attributes)
    attributes = record_attributes if record_attributes is not None else repeat("")
    if kind == "form":
        return _form(rows, section_id, rtl)
    if kind == "stats":
        items = (f'<div class="catalog-stat"><dt>{label}</dt><dd>{value}</dd></div>' for value, label in rows)
        return '<dl class="catalog-grid">' + "".join(items) + '</dl>'
    if kind == "gallery" and any(photos):
        return _photo_gallery(rows, photos, section_id, rtl, product_media=product_media)
    if kind == "products" and any(photos):
        return _product_cards(rows, photos, links, attributes, alternates)
    if kind in _CARD_KINDS:
        cards = (f'<article class="catalog-card"><h3>{title}</h3><p>{body}</p></article>' for title, body in rows)
        return '<div class="catalog-grid">' + "".join(cards) + '</div>'
    if kind in {"pricing", "products"}:
        cards = (
            f'<article class="catalog-card"{attrs}><h3>{_product_title(title, link)}</h3>'
            f'<p class="catalog-price">{price}</p><p>{body}</p></article>'
            for (title, price, body), link, attrs in zip(rows, links or repeat(None), attributes)
        )
        return '<div class="catalog-grid">' + "".join(cards) + '</div>'
    if kind in {"facts", "order"}:
        disclosure = order_disclosure and len(rows) > 1
        entries = (f"<div><dt>{label}</dt><dd>{value}</dd></div>" for label, value in (rows[:-1] if disclosure else rows))
        details = f'<dl class="catalog-facts catalog-{kind}">' + "".join(entries) + '</dl>'
        if disclosure:
            from template_motion_commerce import checkout_order_details

            details = checkout_order_details(rows[-1], details, rtl)
        return details
    if kind == "timeline":
        items = (f"<li><p>{date}</p><h3>{title}</h3><p>{body}</p></li>" for date, title, body in rows)
        return '<ol class="catalog-timeline">' + "".join(items) + '</ol>'
    if kind == "faq":
        return "".join(f"<details><summary>{question}</summary><p>{answer}</p></details>" for question, answer in rows)
    if kind == "quote":
        return "".join(f"<figure><blockquote>{quote}</blockquote><figcaption>{author}</figcaption></figure>" for quote, author in rows)
    tag = "ol" if kind == "steps" else "ul"
    items = (f"<li{attrs}><strong>{title}</strong><p>{body}</p></li>"
             for (title, body), attrs in zip(rows, attributes))
    return f"<{tag}>" + "".join(items) + f"</{tag}>"


def catalog_specimen(key, *, rtl=False, content=None, include_scripts=True, include_navigation=True,
                     presentation=None, preset_sections=(), preset_image_bytes=0, collection_records=None):
    """Compose original sections with optional local navigation and inline behavior."""
    template = TEMPLATES[key]
    action_href = None
    if content is None:
        title, description, action = template.title, template.description, template.action
        sections = template.sections
        section_fields = [{}] * len(sections)
        language = "en"
    else:
        title, description, action = content["title"], content["description"], content["action"]
        if "action_url" in content:
            if key not in _ACTION_LINK_TEMPLATES:
                raise ValueError(f"content.action_url is unavailable for template {key!r}.")
            action_href = navigation_href(content["action_url"], "content.action_url")
        section_fields = content["sections"]
        sections = [Section(s["kind"], s["title"], s["rows"]) for s in section_fields]
        language = language_tag(rtl)
    if not sections:
        raise ValueError("Add at least one section")
    collection_records = collection_records or {}
    for section, fields in zip(sections, section_fields):
        _validate_section(section, allow_empty=fields.get("key") in collection_records)
    options = {} if presentation is None else presentation
    parts = []
    keys, html_ids = set(), set()
    image_bytes = preset_image_bytes
    for index, (section, fields) in enumerate(zip(sections, section_fields), 1):
        location = f"content.sections[{index - 1}]"
        if "key" in fields:
            section_key = fields["key"]
            _validate_section_key(section_key, f"{location}.key")
            section_id = f"template-section-{section_key}"
        else:
            section_key = f"section-{index}"
            section_id = f"template-section-{index}"
        if section_key in keys:
            raise ValueError(f"{location}.key duplicates section key {section_key!r}.")
        keys.add(section_key)

        identifiers = {section_id, f"{section_id}-heading"}
        if key == "shop-product" and section.kind == "gallery":
            identifiers.update(f"{section_id}-image-{row}" for row in range(1, len(section.rows) + 1))
        if section.kind == "form":
            for row in range(1, len(section.rows) + 1):
                field_id = f"{section_id}-field-{row}"
                identifiers.update((field_id, f"{field_id}-hint", f"{field_id}-error"))
        if identifiers & html_ids:
            raise ValueError(f"{location}.key creates a duplicate HTML ID for {section_key!r}.")
        html_ids.update(identifiers)

        photos = tuple(section_photos(key, section, fields, location))
        alternates = product_alternate_photos(section, fields, location)
        if any(alternate and not primary for primary, alternate in zip(photos or repeat(None), alternates)):
            raise ValueError(f"{location}.alternate_images requires a primary photo for each alternate.")
        for photo in (*photos, *alternates):
            if photo is not None:
                image_bytes += photo.byte_count
                if image_bytes > MAX_PAGE_IMAGE_BYTES:
                    raise ValueError("content.sections may contain at most 4 MiB of images per page")
        label = escape(section.title)
        links = product_links(section, fields, location)
        markup = (
            f'<section id="{section_id}" tabindex="-1" aria-labelledby="{section_id}-heading" '
            f'data-section-kind="{section.kind}"><h2 id="{section_id}-heading">{label}</h2>'
            + _section_body(section, section_id, rtl, photos=photos, alternates=alternates, links=links,
                            record_attributes=collection_records.get(section_key),
                            order_disclosure=key == "shop-checkout" and section.kind == "order",
                            product_media=key == "shop-product") + '</section>'
        )
        parts.append((section_key, section, section_id, markup))
    for item in preset_sections:
        preset_key, _, preset_id, _ = item
        if preset_key in keys or {preset_id, f"{preset_id}-heading"} & html_ids:
            raise ValueError(f"Preset key {preset_key!r} conflicts with a catalog section.")
        parts.append(item)
    breadcrumbs, parts, pagination = page_navigation_sections(arrange_sections(parts, options))
    if not parts:
        raise ValueError("Presentation must leave at least one content section visible.")
    direction = "rtl" if rtl else "ltr"
    ui_lang = ui_language(rtl)
    navigation = ""
    frame = f"catalog-page catalog-{template.layout}"
    if include_navigation:
        links = "".join(
            f'<a href="#{section_id}" lang="{language}">{escape(section.title)}</a>'
            for _, section, section_id, _ in parts
        )
        navigation = f'<nav class="catalog-nav" aria-label="{ui_copy(rtl, _LOCALE)[0]}" lang="{ui_lang}">{links}</nav>'
    else:
        frame += " catalog-page--no-nav"
    scripts = ""
    if include_scripts and any(section.kind == "form" for _, section, _, _ in parts):
        scripts = f"\n<script>{_FORM_BEHAVIOR}</script>\n"
    heading = {"title": escape(title), "description": escape(description), "action": escape(action)}
    if action_href is not None:
        heading["action_href"] = action_href
    workflow = ""
    design_track = ""
    if options.get("composition", "purpose") != "purpose":
        body = compose_sections(**heading, sections=parts, navigation=navigation)
    else:
        sections = [item[1:] for item in parts]
        variant = _SPECIALIZED.get(key)
        if variant:
            name, _ = variant
            frame += f" catalog-specialized catalog-{name}"
        else:
            profile, _ = _WORKFLOWS[key]
            frame += " catalog-workflow"
            workflow = f' data-template-workflow="{profile}"'
        track, module = _REDESIGNS[key]
        frame += f" catalog-redesign-{track}"
        design_track = f' data-redesign-track="{track}"'
        body = module.render(key, **heading, sections=sections, rtl=rtl, navigation=navigation)
    attributes = presentation_attributes(options)
    return f'''<main class="{frame}" data-template-key="{key}"{workflow}{design_track}{attributes}
      data-template-frame="{template.layout}" lang="{language}" dir="{direction}">
{breadcrumbs}{body}{pagination}
  {scripts}
</main>'''
