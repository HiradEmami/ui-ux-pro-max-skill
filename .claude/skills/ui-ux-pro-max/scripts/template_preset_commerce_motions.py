"""Render opt-in product controls and a local, editable cart preview."""

from base64 import b64decode
from binascii import Error as Base64Error
from html import escape
import json
import re

from template_locale import ui_copy, ui_language
from template_preset_support import check_fields, photo, text, web_link


_KEY = re.compile(r"[a-z][a-z0-9-]{0,63}\Z")
_CURRENCY = re.compile(r"[A-Z]{3}\Z")
_SWATCH = re.compile(r"#[a-fA-F0-9]{6}\Z")
_PROMO = re.compile(r"[A-Za-z0-9_-]{1,32}\Z")
VIDEO_TYPES = {".mp4": "mp4", ".webm": "webm"}
MAX_VIDEO_BYTES = 2 * 1024 * 1024
MAX_PAGE_VIDEO_BYTES = 4 * 1024 * 1024
_VIDEO_DATA = re.compile(r"data:video/(mp4|webm);base64,([A-Za-z0-9+/]+={0,2})\Z")
_CURRENCY_DIGITS = dict.fromkeys("BIF CLP DJF GNF ISK JPY KMF KRW PYG RWF UGX UYI VND VUV XAF XOF XPF".split(), 0)
_CURRENCY_DIGITS.update(dict.fromkeys("BHD IQD JOD KWD LYD OMR TND".split(), 3))
_CURRENCY_DIGITS.update(dict.fromkeys(("CLF", "UYW"), 4))
_LABEL_KEYS = (
    "choices", "add", "added", "wishlist", "compare", "cart", "close", "empty", "quantity", "remove",
    "undo", "subtotal", "discount", "total", "promo", "apply", "invalid", "shipping", "unavailable", "preview",
)
_COPY = {
    "en": ("Product options", "Add to cart", "Added", "Save to wishlist", "Compare", "Cart", "Close cart",
           "Your cart is empty.", "Quantity", "Remove", "Undo", "Subtotal", "Discount", "Estimated total",
           "Promo code", "Apply", "This code is unavailable.", "Shipping", "Unavailable",
           "Edit the cart and see an estimate here."),
    "fa": ("گزینه‌های محصول", "افزودن به سبد", "اضافه شد", "ذخیره در علاقه‌مندی‌ها", "مقایسه", "سبد خرید", "بستن سبد خرید",
           "سبد خرید خالی است.", "تعداد", "حذف", "برگرداندن", "جمع اقلام", "تخفیف", "جمع تخمینی",
           "کد تخفیف", "اعمال", "این کد در دسترس نیست.", "ارسال", "ناموجود", "سبد خرید و قیمت تخمینی را اینجا بررسی کنید."),
    "ar": ("خيارات المنتج", "إضافة إلى السلة", "تمت الإضافة", "حفظ في المفضلة", "مقارنة", "السلة", "إغلاق السلة",
           "سلة التسوق فارغة.", "الكمية", "إزالة", "تراجع", "المجموع الفرعي", "الخصم", "الإجمالي التقديري",
           "رمز الخصم", "تطبيق", "هذا الرمز غير متاح.", "الشحن", "غير متاح", "عدّل السلة وراجع التقدير هنا."),
    "he": ("אפשרויות מוצר", "הוספה לסל", "נוסף", "שמירה ברשימת המשאלות", "השוואה", "סל", "סגירת הסל",
           "הסל ריק.", "כמות", "הסרה", "ביטול", "סכום ביניים", "הנחה", "סך משוער",
           "קוד קופון", "החלה", "הקוד אינו זמין.", "משלוח", "לא זמין", "כאן אפשר לערוך את הסל ולראות אומדן."),
    "zh": ("商品选项", "加入购物车", "已加入", "收藏", "对比", "购物车", "关闭购物车", "购物车为空。", "数量",
           "移除", "撤销", "小计", "折扣", "预计总额", "优惠码", "应用", "此优惠码不可用。", "配送", "缺货", "可在这里编辑购物车并查看估算。"),
    "ja": ("商品オプション", "カートに追加", "追加済み", "お気に入りに保存", "比較", "カート", "カートを閉じる",
           "カートに商品がありません。", "数量", "削除", "元に戻す", "小計", "値引き", "合計の目安", "クーポンコード",
           "適用", "このコードは使えません。", "配送", "在庫なし", "カートを編集し、合計の目安を確認できます。"),
    "hi": ("उत्पाद विकल्प", "कार्ट में जोड़ें", "जोड़ा गया", "पसंद की सूची में रखें", "तुलना", "कार्ट", "कार्ट बंद करें",
           "कार्ट खाली है।", "मात्रा", "हटाएँ", "पहले जैसा करें", "उप-योग", "छूट", "अनुमानित कुल", "प्रोमो कोड",
           "लागू करें", "यह कोड उपलब्ध नहीं है।", "शिपिंग", "उपलब्ध नहीं", "यहाँ कार्ट बदलें और अनुमानित कुल देखें।"),
    "de": ("Produktoptionen", "In den Warenkorb", "Hinzugefügt", "Auf die Merkliste", "Vergleichen", "Warenkorb",
           "Warenkorb schließen", "Der Warenkorb ist leer.", "Menge", "Entfernen", "Rückgängig", "Zwischensumme", "Rabatt",
           "Voraussichtliche Gesamtsumme", "Gutscheincode", "Anwenden", "Dieser Code ist nicht verfügbar.", "Versand",
           "Nicht verfügbar", "Hier können Sie den Warenkorb ändern und die voraussichtliche Summe prüfen."),
    "es": ("Opciones del producto", "Añadir al carrito", "Añadido", "Guardar en la lista de deseos", "Comparar", "Carrito",
           "Cerrar el carrito", "El carrito está vacío.", "Cantidad", "Quitar", "Deshacer", "Subtotal", "Descuento",
           "Total estimado", "Código promocional", "Aplicar", "Este código no está disponible.", "Envío", "No disponible",
           "Edita el carrito y consulta el importe estimado aquí."),
    "fr": ("Options du produit", "Ajouter au panier", "Ajouté", "Enregistrer dans les favoris", "Comparer", "Panier",
           "Fermer le panier", "Le panier est vide.", "Quantité", "Retirer", "Annuler", "Sous-total", "Réduction", "Total estimé",
           "Code promotionnel", "Appliquer", "Ce code est indisponible.", "Livraison", "Indisponible",
           "Modifiez le panier et consultez une estimation ici."),
}


def _records(value, field, limit=24):
    if not isinstance(value, list) or not 1 <= len(value) <= limit:
        raise ValueError(f"{field} must contain between 1 and {limit} items.")
    return value


def _key(value, seen, field):
    if not isinstance(value, str) or not _KEY.fullmatch(value) or value in seen:
        raise ValueError(f"{field} must be a unique lowercase hyphenated key.")
    seen.add(value)
    return value


def _price(value, field):
    if type(value) is not int or not 0 <= value <= 1_000_000_000:
        raise ValueError(f"{field} must be an integer from 0 to 1000000000 in minor currency units.")
    return value


def validate_video(mime, data, field):
    """Validate a bounded local video container before rendering or embedding it."""
    hint = (data.startswith(b"\x1a\x45\xdf\xa3") if mime == "webm" else data[4:8] == b"ftyp")
    if len(data) < 16 or not hint:
        raise ValueError(f"{field} must reference a valid {mime.upper()} video container.")
    if len(data) > MAX_VIDEO_BYTES:
        raise ValueError(f"{field} exceeds the {MAX_VIDEO_BYTES // 1024} KiB video limit.")
    return len(data)


def video_source(value, field):
    """Return a safe media attribute and the byte count of inline video."""
    if not isinstance(value, str):
        raise ValueError(f"{field} must be a local video file or a valid HTTPS URL.")
    if not value.startswith("data:"):
        return web_link(value, field), 0
    max_encoded_chars = ((MAX_VIDEO_BYTES + 2) // 3) * 4 + 32
    match = _VIDEO_DATA.fullmatch(value) if len(value) <= max_encoded_chars else None
    if not match:
        raise ValueError(f"{field} must be a bounded MP4 or WebM data URL.")
    mime, payload = match.groups()
    try:
        data = b64decode(payload, validate=True)
    except Base64Error as error:
        raise ValueError(f"{field} contains invalid base64 video data.") from error
    return value, validate_video(mime, data, field)


def _button(action, label, *, pressed=False):
    state = ' aria-pressed="false"' if pressed else ""
    return f'<button type="button" data-commerce-action="{action}"{state}>{escape(label)}</button>'


def _product(item, field, scope, keys, labels, currency):
    check_fields(item, ("key", "label", "price_minor"), ("image", "description", "variants", "availability", "video_url"), field)
    key = _key(item["key"], keys, field + ".key")
    label = text(item["label"], field + ".label")
    price = _price(item["price_minor"], field + ".price_minor")
    digits = _CURRENCY_DIGITS.get(currency, 2)
    fallback_price = f"{price / 10 ** digits:.{digits}f} {currency}"
    raw_stock = item.get("availability", "")
    stock = text(raw_stock, field + ".availability") if "availability" in item else ""
    media = photo(item["image"], field + ".image") if "image" in item else ""
    media = f'<div data-commerce-photo="base">{media}</div>' if media else ""
    description = f'<p>{text(item["description"], field + ".description")}</p>' if "description" in item else ""
    video = ""
    video_size = 0
    if "video_url" in item:
        source, video_size = video_source(item["video_url"], field + ".video_url")
        poster = f' poster="{escape(item["image"]["src"])}"' if media else ""
        video = f'<video controls playsinline preload="none" src="{source}"{poster} aria-label="{label}"></video>'
    options = []
    seen_variants = set()
    for index, variant in enumerate(_records(item["variants"], field + ".variants") if "variants" in item else ()):
        slot = f"{field}.variants[{index}]"
        check_fields(variant, ("key", "label"), ("color", "availability", "available", "image"), slot)
        variant_key = _key(variant["key"], seen_variants, slot + ".key")
        title = text(variant["label"], slot + ".label")
        available = variant.get("available", True)
        if type(available) is not bool:
            raise ValueError(f"{slot}.available must be a boolean.")
        availability = variant.get("availability", raw_stock if available else labels["unavailable"])
        variant_stock = text(availability, slot + ".availability") if availability or "availability" in variant else ""
        swatch = ""
        if "color" in variant:
            color = variant["color"]
            if not isinstance(color, str) or not _SWATCH.fullmatch(color):
                raise ValueError(f"{slot}.color must be a six-digit hex color.")
            swatch = f'<i aria-hidden="true" style="--commerce-swatch:{color}"></i>'
        if "image" in variant:
            image = photo(variant["image"], slot + ".image")
            media += f'<div data-commerce-photo="{variant_key}" hidden>{image}</div>'
        checked = " checked" if index == 0 else ""
        options.append(
            f'<label><input type="radio" name="{scope}-{key}" value="{variant_key}" '
            f'data-commerce-available="{str(available).lower()}" data-commerce-stock="{variant_stock}"{checked}>'
            f'<span>{swatch}{title}</span></label>'
        )
    variants = (
        f'<fieldset data-commerce-variants hidden><legend>{escape(labels["choices"])}</legend>'
        + "".join(options) + '</fieldset>' if options else ""
    )
    buttons = _button("add", labels["add"]) + _button("wishlist", labels["wishlist"], pressed=True)
    buttons += _button("compare", labels["compare"], pressed=True)
    return (
        f'<article data-commerce-product="{key}" data-commerce-price="{price}">'
        f'{media}<h3>{label}</h3>{description}<p data-commerce-item-price><bdi>{fallback_price}</bdi></p>{video}{variants}'
        f'<p data-commerce-stock-status role="status" dir="auto">{stock}</p>'
        f'<div class="motion-commerce-actions" data-commerce-actions hidden>{buttons}</div></article>', video_size,
    )


def render(data, section_id, rtl):
    """Render product media, author-supplied shipping estimates, and optional order evidence."""
    check_fields(data, ("items", "currency"), ("shipping", "promos", "confirmation", "labels"), "Commerce motions")
    currency = data["currency"]
    if not isinstance(currency, str) or not _CURRENCY.fullmatch(currency):
        raise ValueError("Commerce motions.currency must be a three-letter uppercase currency code.")
    labels = dict(zip(_LABEL_KEYS, ui_copy(rtl, _COPY)))
    supplied = data.get("labels", {})
    check_fields(supplied, (), labels, "Commerce motions.labels")
    for name, value in supplied.items():
        text(value, "Commerce motions.labels." + name)
        labels[name] = value
    locale = ui_language(rtl)
    keys = set()
    rendered = [_product(item, f"Commerce motions.items[{index}]", section_id, keys, labels, currency)
                for index, item in enumerate(_records(data["items"], "Commerce motions.items"))]
    if sum(size for _, size in rendered) > MAX_PAGE_VIDEO_BYTES:
        raise ValueError(f"Commerce motions may contain at most {MAX_PAGE_VIDEO_BYTES // 1024} KiB of video.")
    products = "".join(markup for markup, _ in rendered)
    shipping = []
    keys.clear()
    for index, item in enumerate(_records(data["shipping"], "Commerce motions.shipping") if "shipping" in data else ()):
        field = f"Commerce motions.shipping[{index}]"
        check_fields(item, ("key", "label", "price_minor", "arrival"), field=field)
        key = _key(item["key"], keys, field + ".key")
        label = text(item["label"], field + ".label")
        price = _price(item["price_minor"], field + ".price_minor")
        arrival = text(item["arrival"], field + ".arrival")
        shipping.append(
            f'<label><input type="radio" name="{section_id}-shipping" value="{key}" '
            f'data-price="{price}" data-arrival="{arrival}"{" checked" if index == 0 else ""}>'
            f'<span>{label}</span></label>'
        )
    promos = {}
    for index, item in enumerate(_records(data["promos"], "Commerce motions.promos") if "promos" in data else ()):
        field = f"Commerce motions.promos[{index}]"
        check_fields(item, ("code", "discount_minor"), field=field)
        code = item["code"]
        if not isinstance(code, str) or not _PROMO.fullmatch(code) or code.upper() in promos:
            raise ValueError(f"{field}.code must be unique and use 1–32 ASCII letters, numbers, hyphens, or underscores.")
        promos[code.upper()] = _price(item["discount_minor"], field + ".discount_minor")
    confirmation = ""
    if "confirmation" in data:
        item = data["confirmation"]
        check_fields(item, ("label", "number"), field="Commerce motions.confirmation")
        label = text(item["label"], "Commerce motions.confirmation.label")
        number = text(item["number"], "Commerce motions.confirmation.number")
        confirmation = (
            '<p class="motion-order-confirmed"><svg aria-hidden="true" width="20" height="20" viewBox="0 0 20 20">'
            '<path pathLength="1" d="m4 10 4 4 8-8" fill="none" stroke="currentColor" stroke-width="2" '
            f'stroke-linecap="round" stroke-linejoin="round"/></svg><span>{label} <bdi>{number}</bdi></span></p>'
        )
    promo_form = ""
    if promos:
        promo_form = (
            f'<form data-commerce-promo><label>{escape(labels["promo"])}'
            f'<input autocomplete="off" maxlength="32"></label><button>{escape(labels["apply"])}</button>'
            '<p role="status" data-commerce-promo-status></p></form>'
        )
    shipping_forms = (
        f'<fieldset data-commerce-shipping><legend>{escape(labels["shipping"])}</legend>'
        + "".join(shipping) + '<p data-commerce-arrival role="status"></p></fieldset>' if shipping else ""
    )
    amounts = "".join(f'<div><dt>{escape(labels[key])}</dt><dd data-commerce-amount="{key}"></dd></div>'
                      for key in ("subtotal", "discount", "shipping", "total"))
    settings = escape(json.dumps({"currency": currency, "promos": promos, "labels": labels}, ensure_ascii=False))
    return (
        f'<div data-commerce-shop="{settings}" data-commerce-locale="{locale}">'
        f'{confirmation}<div data-commerce-toolbar hidden><p>{escape(labels["preview"])}</p>'
        f'<button type="button" data-commerce-open aria-haspopup="dialog">{escape(labels["cart"])} '
        '<span data-commerce-count>0</span></button>'
        f'<span data-commerce-comparison role="status">{escape(labels["compare"])} '
        '<strong>0</strong></span></div><ul data-commerce-compared hidden></ul>'
        f'<div class="motion-commerce-products">{products}</div>'
        f'<dialog data-commerce-cart aria-labelledby="{section_id}-cart-title">'
        f'<h3 id="{section_id}-cart-title">{escape(labels["cart"])}</h3>'
        f'<button type="button" data-commerce-close autofocus>{escape(labels["close"])}</button>'
        f'<p data-commerce-empty>{escape(labels["empty"])}</p><ul data-commerce-lines></ul>'
        f'{promo_form}{shipping_forms}<dl aria-live="polite">{amounts}</dl></dialog></div>'
    )


CSS = """
[data-commerce-shop] { min-inline-size: 0; }
[data-commerce-shop] [hidden], [data-commerce-shop] [data-commerce-cart]:not([open]) { display: none !important; }
.motion-commerce-products {
  display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 15rem), 1fr));
  gap: .85rem; margin-block: .75rem;
}
[data-commerce-product] { padding: .75rem; border: 1px solid var(--ui-border); border-radius: var(--ui-panel-radius); }
[data-commerce-product] :is(img, video) { display: block; block-size: auto; max-inline-size: 100%; }
[data-commerce-product] h3 { margin-block: .6rem .25rem; }
[data-commerce-shop] :is([data-commerce-toolbar], .motion-commerce-actions) {
  display: flex; flex-wrap: wrap; align-items: center; gap: .55rem;
}
[data-commerce-shop] [data-commerce-toolbar] > p { flex: 1 1 15rem; margin: 0; }
[data-commerce-shop] button {
  cursor: pointer; min-block-size: 44px; padding: .45rem .7rem; font: inherit; overflow-wrap: anywhere;
  background: var(--ui-canvas); color: var(--ui-text);
  border: 1px solid var(--ui-border); border-radius: var(--ui-control-radius);
}
[data-commerce-shop] button:disabled { cursor: not-allowed; }
[data-commerce-shop] :is(button[aria-pressed=true], button[data-commerce-added=true]) {
  background: var(--ui-muted); color: var(--ui-muted-text); border-color: var(--ui-action);
}
[data-commerce-heart], [data-commerce-comparison] strong { display: inline-block; }
[data-commerce-heart] { margin-inline-end: .3rem; font-size: 1.1em; }
[data-commerce-shop] [data-commerce-action=wishlist][aria-pressed=true] [data-commerce-heart] { color: var(--ui-action); }
[data-commerce-shop] fieldset { margin-block: .45rem; min-inline-size: 0; padding: .35rem .5rem .5rem; border: 1px solid var(--ui-border); }
[data-commerce-shop] fieldset legend { max-inline-size: 100%; overflow-wrap: anywhere; }
[data-commerce-shop] fieldset label { display: inline-flex; align-items: center; margin: .2rem; gap: .35rem; }
[data-commerce-shop] fieldset label > span {
  display: inline-flex; align-items: center; min-block-size: 34px; padding: .13rem .43rem;
  border: 1px solid var(--ui-border); border-radius: var(--ui-control-radius);
}
[data-commerce-shop] fieldset input:checked + span { box-shadow: inset 0 0 0 1px var(--ui-action); border-color: var(--ui-action); }
[data-commerce-variants] i {
  display: inline-block; flex: 0 0 .85rem; block-size: .85rem; margin-inline-end: .3rem;
  background: var(--commerce-swatch); border: 1px solid var(--ui-border); border-radius: 50%;
}
[data-commerce-shop] [data-commerce-cart] {
  margin: 0; box-sizing: border-box; inset: 0; margin-inline-start: auto; padding: clamp(.8rem, 4vw, 1.5rem);
  inline-size: min(100%, 34rem); max-inline-size: 100%; block-size: 100%; max-block-size: 100%;
  overflow: auto; background: var(--ui-canvas); color: var(--ui-text); border: 1px solid var(--ui-border);
}
[data-commerce-shop] [data-commerce-cart]::backdrop { background: #102027ba; }
[data-commerce-shop] [data-commerce-cart] h3 { margin-block: 0 .5rem; }
[data-commerce-shop] [data-commerce-cart] ul { display: grid; gap: .45rem; list-style: none; padding: 0; }
[data-commerce-lines] li { padding: .6rem; border-block-end: 1px solid var(--ui-border); }
[data-commerce-lines] .motion-commerce-line { display: flex; gap: .35rem; align-items: center; flex-wrap: wrap; }
.motion-commerce-line > strong { flex: 1 0 100%; min-inline-size: 0; overflow-wrap: anywhere; }
.motion-commerce-line > bdi { margin-inline-start: auto; }
.motion-commerce-stepper { display: flex; align-items: center; gap: .35rem; }
.motion-commerce-stepper output { min-inline-size: 2.25ch; text-align: center; }
[data-commerce-lines] li button { min-inline-size: 44px; }
[data-commerce-shop] [data-commerce-cart] dt, [data-commerce-shop] [data-commerce-cart] dd { margin: 0; }
[data-commerce-shop] [data-commerce-cart] dl > div { display: flex; justify-content: space-between; gap: .5rem; }
[data-commerce-shop] :is([data-commerce-item-price], [data-commerce-amount], [data-commerce-count], [data-commerce-comparison], [data-commerce-quantity]) {
  font-variant-numeric: tabular-nums;
}
[data-commerce-promo] { display: flex; flex-wrap: wrap; gap: .5rem; align-items: end; }
[data-commerce-promo] label { display: grid; gap: .25rem; }
[data-commerce-promo] input {
  box-sizing: border-box; max-inline-size: 100%; block-size: 44px; padding: .35rem;
  border: 1px solid var(--ui-border); border-radius: var(--ui-control-radius); background: var(--ui-canvas); color: var(--ui-text);
}
[data-commerce-promo-status]:empty, [data-commerce-stock-status]:empty { margin: 0; }
.motion-order-confirmed { display: flex; gap: .45rem; align-items: center; color: var(--ui-text); }
.motion-order-confirmed svg { color: var(--ui-action); flex-shrink: 0; }
@media (prefers-reduced-motion: no-preference) {
  [data-commerce-shop] fieldset label > span { transition: box-shadow var(--motion-fast, 120ms) var(--motion-ease, ease-out); }
  [data-commerce-photo]:not([hidden]), [data-video-playing=true], [data-commerce-promo-status]:not(:empty) {
    animation: commerce-value-in var(--motion-base, 180ms) var(--motion-ease, ease-out);
  }
  [data-commerce-shop] [data-commerce-cart][open] {
    animation: commerce-drawer-from-end var(--motion-slow, 240ms) var(--motion-ease, ease-out);
  }
  [data-commerce-shop]:dir(rtl) [data-commerce-cart][open] { animation-name: commerce-drawer-from-start; }
  .motion-order-confirmed path { animation: commerce-confirm var(--motion-slow, 240ms) var(--motion-ease, ease-out); }
  @keyframes commerce-value-in { from { opacity: .48; } to { opacity: 1; } }
  @keyframes commerce-drawer-from-end { from { transform: translateX(100%); } }
  @keyframes commerce-drawer-from-start { from { transform: translateX(-100%); } }
  @keyframes commerce-confirm { from { stroke-dasharray: 1; stroke-dashoffset: 1; } to { stroke-dasharray: 1; stroke-dashoffset: 0; } }
}
"""


SCRIPT = r"""
(() => {
  const prefersMotion = matchMedia('(prefers-reduced-motion: no-preference)');
  const highlight = [{backgroundColor: 'var(--ui-muted)'}, {backgroundColor: 'transparent'}];
  const pulse = [{scale: 1}, {scale: 1.13}, {scale: 1}];

  function cue(node, frames, token = '--motion-base') {
    if (!prefersMotion.matches || !node?.animate) return;
    const duration = parseFloat(getComputedStyle(node).getPropertyValue(token)) || 180;
    node.animate(frames, {duration, easing: 'ease-out'});
  }

  for (const shop of document.querySelectorAll('[data-commerce-shop]')) {
    const dialog = shop.querySelector('[data-commerce-cart]');
    if (typeof dialog.showModal !== 'function') continue;
    const {currency, labels, promos} = JSON.parse(shop.dataset.commerceShop);
    const locale = shop.dataset.commerceLocale;
    const format = new Intl.NumberFormat(locale, {style: 'currency', currency});
    const minor = 10 ** format.resolvedOptions().maximumFractionDigits;
    const number = new Intl.NumberFormat(locale);
    const money = amount => format.format(amount / minor);
    const toolbar = shop.querySelector('[data-commerce-toolbar]');
    const opener = toolbar.querySelector('[data-commerce-open]');
    const cartCount = toolbar.querySelector('[data-commerce-count]');
    const comparison = toolbar.querySelector('[data-commerce-comparison] strong');
    const compared = shop.querySelector('[data-commerce-compared]');
    const list = dialog.querySelector('[data-commerce-lines]');
    const empty = dialog.querySelector('[data-commerce-empty]');
    const options = dialog.querySelector('[data-commerce-shipping]');
    const arrival = options?.querySelector('[data-commerce-arrival]');
    const promo = dialog.querySelector('[data-commerce-promo]');
    const promoStatus = promo?.querySelector('[data-commerce-promo-status]');
    const amounts = Object.fromEntries(Array.from(dialog.querySelectorAll('[data-commerce-amount]'),
      cell => [cell.dataset.commerceAmount, cell]));
    const rows = new Map();
    const selection = new Map();
    const wishlistKey = `uipro-commerce-wishlist:${location.pathname}#${shop.parentElement.id}`;
    const savedProducts = new Set();
    try {
      const previous = JSON.parse(localStorage.getItem(wishlistKey) || '[]');
      if (Array.isArray(previous)) previous.filter(key => typeof key === 'string').forEach(key => savedProducts.add(key));
    } catch { /* Sandboxed previews keep the current selection in memory. */ }
    let discount = 0;

    function updateAmounts() {
      const items = [...rows.values()].filter(row => row.quantity > 0);
      const count = items.reduce((sum, row) => sum + row.quantity, 0);
      const subtotal = items.reduce((sum, row) => sum + row.price * row.quantity, 0);
      const method = options?.querySelector('input:checked');
      const shipping = count ? Number(method?.dataset.price || 0) : 0;
      const applied = Math.min(discount, subtotal);
      cartCount.textContent = number.format(count);
      empty.hidden = Boolean(count);
      amounts.subtotal.textContent = money(subtotal);
      amounts.discount.textContent = money(-applied || 0);
      amounts.discount.parentElement.hidden = !applied;
      amounts.shipping.textContent = money(shipping);
      amounts.total.textContent = money(subtotal - applied + shipping);
      if (arrival && method) {
        const summary = `${method.dataset.arrival} · ${money(Number(method.dataset.price))}`;
        if (arrival.textContent !== summary) {
          arrival.textContent = summary;
          cue(arrival, highlight);
        }
      }
      return applied;
    }

    function button(label, name = label) {
      const control = document.createElement('button');
      control.type = 'button';
      control.textContent = label;
      if (label !== name) control.setAttribute('aria-label', name);
      return control;
    }

    function makeRow(key, label, price) {
      const row = document.createElement('li');
      const line = document.createElement('div');
      line.className = 'motion-commerce-line';
      const title = document.createElement('strong');
      const quantity = document.createElement('output');
      const stepper = document.createElement('div');
      stepper.className = 'motion-commerce-stepper';
      const lineSubtotal = document.createElement('bdi');
      const minus = button('−', `${labels.quantity} − ${label}`);
      const plus = button('+', `${labels.quantity} + ${label}`);
      const remove = button(labels.remove, `${labels.remove} ${label}`);
      const undo = button(labels.undo, `${labels.undo} ${label}`);
      quantity.dataset.commerceQuantity = '';
      quantity.setAttribute('aria-label', `${labels.quantity} ${label}`);
      title.textContent = label;
      title.dir = 'auto';
      stepper.append(minus, quantity, plus);
      line.append(title, stepper, lineSubtotal, remove);
      row.append(line, undo);
      list.append(row);
      const record = {price, quantity: 0, last: 0};
      record.set = (value, {removal = false, restore = false} = {}) => {
        if (removal) record.last = record.quantity;
        const closingSize = removal && prefersMotion.matches ? row.offsetHeight : 0;
        const added = !record.quantity && value;
        record.quantity = value;
        quantity.textContent = number.format(value);
        minus.disabled = value <= 1;
        plus.disabled = value >= 99;
        lineSubtotal.textContent = money(value * price);
        line.hidden = !value;
        undo.hidden = Boolean(value);
        if (removal) {
          if (closingSize) cue(row, [
            {blockSize: `${closingSize}px`, overflow: 'clip'},
            {blockSize: `${row.offsetHeight}px`, overflow: 'clip'},
          ]);
          cue(undo, [{opacity: .45, transform: 'translateY(-.2rem)'}, {opacity: 1, transform: 'none'}]);
          undo.focus();
        }
        if (added) cue(row, highlight);
        if (!added && value) cue(lineSubtotal, highlight, '--motion-fast');
        if (restore) remove.focus();
        updateAmounts();
      };
      minus.addEventListener('click', () => record.set(Math.max(1, record.quantity - 1)));
      plus.addEventListener('click', () => record.set(Math.min(99, record.quantity + 1)));
      remove.addEventListener('click', () => record.set(0, {removal: true}));
      undo.addEventListener('click', () => record.set(record.last, {restore: true}));
      rows.set(key, record);
      return record;
    }

    for (const product of shop.querySelectorAll('[data-commerce-product]')) {
      const key = product.dataset.commerceProduct;
      const label = product.querySelector('h3').textContent;
      const price = Number(product.dataset.commercePrice);
      const variants = product.querySelector('[data-commerce-variants]');
      const stock = product.querySelector('[data-commerce-stock-status]');
      const photos = Array.from(product.querySelectorAll('[data-commerce-photo]'));
      const [add, wishlist, compare] = product.querySelectorAll('[data-commerce-action]');
      const heart = document.createElement('span');
      heart.dataset.commerceHeart = '';
      heart.setAttribute('aria-hidden', 'true');
      function showWishlist(saved) {
        wishlist.setAttribute('aria-pressed', String(saved));
        heart.textContent = saved ? '♥' : '♡';
      }
      showWishlist(savedProducts.has(key));
      wishlist.prepend(heart);
      product.querySelector('[data-commerce-item-price] bdi').textContent = money(price);
      const video = product.querySelector('video');
      video?.addEventListener('play', () => { video.dataset.videoPlaying = 'true'; }, {once: true});
      let active = null;
      let resetAdd;

      function changeVariant() {
        active = variants?.querySelector('input:checked');
        if (!active) return;
        if (resetAdd) {
          clearTimeout(resetAdd);
          add.textContent = labels.add;
          delete add.dataset.commerceAdded;
        }
        add.disabled = active.dataset.commerceAvailable !== 'true';
        const selectedPhoto = photos.find(node => node.dataset.commercePhoto === active.value)
          || photos.find(node => node.dataset.commercePhoto === 'base');
        for (const image of photos) image.hidden = image !== selectedPhoto;
        const nextStock = active.dataset.commerceStock;
        if (stock.textContent !== nextStock) {
          stock.textContent = nextStock;
          cue(stock, highlight);
        }
      }

      variants?.addEventListener('change', changeVariant);
      if (variants) variants.hidden = false;
      changeVariant();
      add.addEventListener('click', () => {
        const id = `${key}/${active?.value || ''}`;
        const variant = active?.closest('label').querySelector('span').textContent.trim();
        const name = variant ? `${label} – ${variant}` : label;
        const item = rows.get(id) || makeRow(id, name, price);
        if (item.quantity >= 99) return;
        item.set(item.quantity + 1);
        const check = document.createElement('span');
        check.textContent = '✓ ';
        check.setAttribute('aria-hidden', 'true');
        add.replaceChildren(check, labels.added);
        add.dataset.commerceAdded = 'true';
        clearTimeout(resetAdd);
        resetAdd = setTimeout(() => {
          add.textContent = labels.add;
          delete add.dataset.commerceAdded;
        }, 1300);
      });
      wishlist.addEventListener('click', () => {
        const saved = !savedProducts.has(key);
        if (saved) savedProducts.add(key);
        else savedProducts.delete(key);
        try { localStorage.setItem(wishlistKey, JSON.stringify([...savedProducts])); } catch { /* Optional persistence. */ }
        showWishlist(saved);
        if (saved) cue(heart, pulse, '--motion-fast');
      });
      compare.addEventListener('click', () => {
        const adding = !selection.has(key);
        if (adding) selection.set(key, [label, price]);
        else selection.delete(key);
        compare.setAttribute('aria-pressed', String(adding));
        comparison.textContent = number.format(selection.size);
        compared.replaceChildren(...Array.from(selection.values(), ([name, value]) => {
          const child = document.createElement('li');
          child.dir = 'auto';
          child.textContent = `${name} · ${money(value)}`;
          return child;
        }));
        compared.hidden = !selection.size;
        if (adding) cue(comparison, pulse, '--motion-fast');
      });
      product.querySelector('[data-commerce-actions]').hidden = false;
    }

    opener.addEventListener('click', () => dialog.showModal());
    dialog.querySelector('[data-commerce-close]').addEventListener('click', () => dialog.close());
    dialog.addEventListener('close', () => opener.focus());
    options?.addEventListener('change', updateAmounts);
    promo?.addEventListener('submit', event => {
      event.preventDefault();
      const value = promo.querySelector('input').value.trim().toUpperCase();
      const match = Object.hasOwn(promos, value);
      discount = match ? promos[value] : 0;
      const applied = updateAmounts();
      promoStatus.textContent = match ? `${labels.discount}: ${money(applied)}` : labels.invalid;
      cue(promoStatus, highlight);
    });
    updateAmounts();
    toolbar.hidden = false;
  }
})();
"""
