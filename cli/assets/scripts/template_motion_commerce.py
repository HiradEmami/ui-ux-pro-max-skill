"""Motion for product media, collection filters, and actual checkout states."""

from html import escape

from template_locale import ui_copy, ui_language


_CONTROLS = {
    "en": ("Show order breakdown", "Product views", "Enlarge photo"),
    "fa": ("نمایش جزئیات سفارش", "نماهای محصول", "بزرگ‌کردن تصویر"),
    "ar": ("عرض تفاصيل الطلب", "صور المنتج", "تكبير الصورة"),
    "he": ("הצגת פרטי ההזמנה", "תמונות המוצר", "הגדלת התמונה"),
    "zh": ("显示订单明细", "产品视图", "放大照片"),
    "ja": ("注文内訳を表示", "商品の画像", "写真を拡大"),
    "hi": ("ऑर्डर का विवरण दिखाएँ", "उत्पाद की तस्वीरें", "तस्वीर बड़ी करें"),
    "de": ("Bestelldetails anzeigen", "Produktansichten", "Foto vergrößern"),
    "es": ("Mostrar desglose del pedido", "Vistas del producto", "Ampliar la foto"),
    "fr": ("Afficher le détail de la commande", "Vues du produit", "Agrandir la photo"),
}


def gallery_controls(rtl):
    """Return localized copy for the keyboard-operable media controls."""
    _, group, enlarge = ui_copy(rtl, _CONTROLS)
    return escape(group), escape(enlarge), ui_language(rtl)


def checkout_order_details(total, details, rtl):
    """Use native disclosure while keeping the total outside the folding region."""
    title = escape(ui_copy(rtl, _CONTROLS)[0])
    label, value = total
    return (
        '<details class="motion-order-breakdown" open><summary>'
        f'<span lang="{ui_language(rtl)}">{title}</span>'
        f'<span class="motion-order-total"><span>{label}</span><strong>{value}</strong></span>'
        f'</summary>{details}</details>'
    )


MOTION_CSS = """
.catalog-product-card .motion-product-photos {
  display: grid; min-inline-size: 0; isolation: isolate; border-radius: .4rem;
}
.catalog-product-card .motion-product-photos > img { grid-area: 1 / 1; }
.catalog-product-card .motion-product-photos > img[aria-hidden] { opacity: 0; }
.catalog-product-card:focus-within .motion-product-photos > img[aria-hidden] { opacity: 1; }
@media (hover: hover) {
  .catalog-product-card:hover .motion-product-photos > img[aria-hidden] { opacity: 1; }
}
.catalog-product-card .motion-product-photos:focus-visible {
  outline: 3px solid var(--ui-focus, currentColor); outline-offset: 2px;
}
.motion-photo-frame { min-inline-size: 0; padding: 3px; overflow: auto; border-radius: var(--ui-control-radius); }
.motion-product-figure:has([data-motion-photo-choice]:checked) .motion-photo-frame {
  box-shadow: inset 0 0 0 3px var(--ui-action);
}
.motion-product-figure figcaption :is(h3 label, .motion-photo-zoom) {
  display: flex; align-items: center; min-block-size: 44px; gap: .4rem; cursor: pointer;
}
.motion-product-figure:has(.motion-photo-zoom input:checked) .motion-photo-frame {
  max-block-size: min(60vh, 32rem); border: 1px solid var(--ui-action);
}
.catalog-page .motion-product-figure:has(.motion-photo-zoom input:checked) .motion-photo-frame > img {
  inline-size: 160%; max-inline-size: none; aspect-ratio: auto; object-fit: contain;
}
.motion-photo-frame:focus-visible, .motion-order-breakdown > summary:focus-visible {
  outline: 3px solid var(--ui-focus, currentColor); outline-offset: 2px;
}
.motion-filter-chips:not([hidden]) {
  display: flex; gap: .3rem; flex-wrap: wrap; flex-basis: 100%; margin: 0; padding: 0; list-style: none;
}
.motion-filter-chips > li {
  padding: .2rem .6rem; border: 1px solid var(--ui-border); border-radius: 2rem;
  background: var(--ui-muted); color: var(--ui-muted-text); overflow-wrap: anywhere;
}
.motion-order-breakdown > summary {
  display: list-item; min-block-size: 44px; padding-block: .35rem; cursor: pointer; overflow-wrap: anywhere;
}
.motion-order-total { display: flex; justify-content: space-between; gap: .65rem; margin-block-start: .35rem; }
.motion-order-total > strong { text-align: end; font-variant-numeric: tabular-nums; }
.commerce-checkout-grid .motion-order-breakdown .catalog-order > div:last-child { font: inherit; }
.commerce-checkout-progress li[aria-current=step] {
  box-shadow: inset 0 -2px var(--ui-action); font-weight: 650;
}
@media (prefers-reduced-motion: no-preference) {
  .catalog-product-card .motion-product-photos > img[aria-hidden] {
    transition: opacity var(--motion-base, 180ms) var(--motion-ease, ease-out);
  }
  .motion-photo-frame, .commerce-checkout-progress li {
    transition: box-shadow var(--motion-fast, 120ms) var(--motion-ease, ease-out);
  }
  .motion-photo-frame > img { transition: inline-size var(--motion-base, 180ms) var(--motion-ease, ease-out); }
  .motion-filter-chips > li {
    animation: commerce-fade-in var(--motion-base, 180ms) var(--motion-ease, ease-out);
  }
  @supports selector(details::details-content) and (interpolate-size: allow-keywords) {
    .motion-order-breakdown::details-content {
      interpolate-size: allow-keywords; overflow: clip; block-size: 0;
      transition: block-size var(--motion-base, 180ms) var(--motion-ease, ease-out),
                  content-visibility var(--motion-base, 180ms) allow-discrete;
    }
    .motion-order-breakdown[open]::details-content { block-size: auto; }
  }
  @keyframes commerce-fade-in { from { opacity: .46; } to { opacity: 1; } }
}
"""
