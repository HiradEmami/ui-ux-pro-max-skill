"""Opt-in bookmark toggle, saved in the visitor's browser."""

from html import escape

from template_locale import ui_copy
from template_preset_support import check_fields, text


CSS = ""
_COPY = {
    "en": ("Save this page", "Remove bookmark"),
    "fa": ("ذخیرهٔ این صفحه", "حذف نشانک"),
    "ar": ("احفظ هذه الصفحة", "إزالة الإشارة المرجعية"),
    "he": ("שמירת הדף הזה", "הסרת סימנייה"),
    "de": ("Diese Seite speichern", "Lesezeichen entfernen"),
    "es": ("Guardar esta página", "Quitar marcador"),
    "fr": ("Enregistrer cette page", "Supprimer le marque-page"),
    "zh": ("收藏此页", "移除书签"),
    "ja": ("このページを保存", "ブックマークを削除"),
    "hi": ("यह पेज सहेजें", "बुकमार्क हटाएँ"),
}


def render(data, section_id, rtl):
    check_fields(data, (), ("save_label", "remove_label"), "Saved page")
    default_save, default_remove = ui_copy(rtl, _COPY)
    save = text(data.get("save_label", default_save), "Saved page.save_label")
    remove = text(data.get("remove_label", default_remove), "Saved page.remove_label")
    return (
        f'<button type="button" class="motion-bookmark" data-motion-bookmark="{escape(section_id, quote=True)}" '
        f'data-save-label="{save}" data-remove-label="{remove}" aria-pressed="false" hidden>'
        '<svg viewBox="0 0 24 24" aria-hidden="true" stroke="currentColor" stroke-width="2">'
        f'<path d="M6 3h12v18l-6-4-6 4V3Z"/></svg><span>{save}</span></button>'
    )
