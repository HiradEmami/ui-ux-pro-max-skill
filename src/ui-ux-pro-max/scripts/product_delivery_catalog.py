"""Render a chaptered delivery catalog from editable JSON."""

import re
from html import escape

from template_locale import language_tag, ui_copy, ui_language
from template_preset_support import check_fields, photo, text, web_link


STYLE = """
body:has(.product-delivery-book) {
  background-color: var(--color-background);
  background-color: light-dark(color-mix(in srgb, var(--color-background) 76%, #f7f5ee), var(--color-background));
}
.product-delivery-book {
  --book-serif: Georgia, "Times New Roman", serif;
  --book-panel: var(--color-card);
  --book-trim: var(--color-border);
  --book-lime: var(--color-on-primary);
  inline-size: min(calc(100% - clamp(1.5rem, 6vw, 6rem)), 88rem);
  display: block;
  padding-block: .75rem 3rem;
  overflow-wrap: anywhere;
}
@supports (color: light-dark(white, black)) and (color: color-mix(in srgb, white, black)) {
  .product-delivery-book {
    --book-panel: light-dark(color-mix(in srgb, var(--color-card) 78%, #fff9e8), var(--color-card));
    --book-trim: light-dark(color-mix(in srgb, var(--color-border) 65%, #bec6ac), var(--color-border));
    --book-lime: light-dark(color-mix(in srgb, var(--color-on-primary) 65%, #e3f4ac), var(--color-on-primary));
  }
}
.product-delivery-book h1, .product-delivery-book h2, .product-delivery-book h3 {
  font-family: var(--book-serif);
  font-weight: 500;
}
.product-delivery-book:dir(rtl) { --book-serif: var(--font-heading); }
.product-delivery-book p { margin: 0; }
.product-delivery-book a, .product-delivery-book summary { color: inherit; }
.product-delivery-book a { text-underline-offset: .19em; }
.product-delivery-book a:focus-visible, .product-delivery-book summary:focus-visible,
.product-delivery-book .book-sheet:focus-visible {
  outline: 3px solid var(--color-ring);
  outline-offset: 2px;
}
.product-delivery-book summary {
  display: list-item;
  cursor: pointer;
  padding: .65rem .5rem;
  min-block-size: 44px;
  border-radius: .4rem;
}
.product-delivery-book .book-masthead {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: .25rem .75rem;
  border-block-end: 1px solid var(--color-border);
  margin-block-end: clamp(.85rem, 2.5vw, 1.75rem);
  padding-block: .2rem .45rem;
}
.product-delivery-book .book-brand {
  display: inline-flex;
  align-items: center;
  min-block-size: 44px;
  gap: .6rem;
  font-weight: 700;
  text-decoration: none;
}
.product-delivery-book .book-brand::before {
  content: "";
  inline-size: 1.35rem;
  block-size: 1.55rem;
  flex: 0 0 auto;
  background: var(--color-primary);
  border-inline-start: .28rem double var(--color-on-primary);
  border-radius: .15rem;
}
.product-delivery-book .book-brand.brand-identity::before { content: none; }
.product-delivery-book .book-masthead p { color: var(--color-muted-foreground); font-size: .875rem; }
.product-delivery-book .book-layout {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: clamp(1rem, 3vw, 2.5rem);
  align-items: start;
}
.product-delivery-book .book-side-index { display: none; }
.product-delivery-book .book-mobile-index {
  border-block: 1px solid var(--book-trim);
  background: var(--book-panel);
  color: var(--color-card-foreground);
  margin-block-end: 1rem;
  padding-inline: .4rem;
}
.product-delivery-book .book-index > h2 { font-size: 1.3rem; margin-block-end: .75rem; }
.product-delivery-book .book-index details { border-block-start: 1px solid var(--color-border); }
.product-delivery-book .book-index ul { margin: 0 0 .5rem; padding: 0; list-style: none; }
.product-delivery-book .book-index a {
  display: flex;
  align-items: center;
  font-size: .94rem;
  min-block-size: 44px;
  padding: .4rem .65rem;
  margin-inline-start: .45rem;
  border-inline-start: 2px solid var(--color-border);
  border-radius: .25rem;
}
.product-delivery-book .book-index a:hover,
.product-delivery-book summary:hover { background: var(--color-muted); color: var(--color-muted-foreground); }
.product-delivery-book .book-pages { min-inline-size: 0; }
.product-delivery-book .book-sheet {
  margin-block-end: 1.25rem;
  padding: 0;
  border: 1px solid var(--book-trim);
  border-radius: .22rem;
  background: var(--book-panel);
  box-shadow: 0 .55rem 1.7rem color-mix(in srgb, var(--color-foreground) 6%, transparent);
  color: var(--color-card-foreground);
  scroll-margin-block-start: 1rem;
}
@supports selector(:has(*)) {
  .product-delivery-book .book-pages:has(> .book-sheet:target, .book-evidence-rail:target)
    > .book-sheet:not(:target, :has(.book-evidence-rail:target)),
  .product-delivery-book .book-pages:not(:has(> .book-sheet:target, .book-evidence-rail:target))
    > .book-sheet:not(.book-cover-sheet) {
    display: none;
  }
}
.product-delivery-book .book-cover,
.product-delivery-book .book-opening,
.product-delivery-book .book-notes {
  padding: clamp(1.1rem, 4vw, 3.5rem);
}
.product-delivery-book .book-cover {
  display: block;
  background: var(--color-primary);
  color: var(--color-on-primary);
  border-inline-start: clamp(.35rem, .9vw, .85rem) double color-mix(in srgb, var(--color-on-primary) 35%, transparent);
  border-start-start-radius: .16rem;
  border-start-end-radius: .16rem;
}
.product-delivery-book .book-cover h1 {
  max-inline-size: 19ch;
  font-size: clamp(2.45rem, 5.8vw, 5.8rem);
  line-height: 1.02;
  margin-block: 0 1.1rem;
  text-wrap: balance;
}
.product-delivery-book .book-cover-image { margin: 1.25rem 0 0; }
.product-delivery-book .book-cover-image img {
  display: block;
  inline-size: 100%;
  block-size: auto;
}
.product-delivery-book .book-cover .book-meta { margin-block-end: .65rem; }
.product-delivery-book .book-cover p,
.product-delivery-book .book-opening p { max-inline-size: 58ch; }
.product-delivery-book .book-meta { font-size: .875rem; font-weight: 700; }
.product-delivery-book .book-command {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-block-size: 44px;
  text-decoration: none;
  font-weight: 700;
  border: 1px solid var(--color-border);
  border-radius: .2rem;
  padding: .55rem .9rem;
}
.product-delivery-book .book-cover .book-command {
  color: var(--color-primary);
  background: var(--book-lime);
  border-color: transparent;
  outline-color: var(--color-on-primary);
  margin-block-start: 1.2rem;
}
.product-delivery-book .book-stats {
  margin: 0;
  padding: clamp(.55rem, 1.4vw, 1rem) clamp(1.1rem, 4vw, 3.5rem);
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 5.5rem), 1fr));
  gap: .6rem 1rem;
  border-block-end: 1px solid var(--book-trim);
  background: var(--color-muted);
  color: var(--color-muted-foreground);
}
.product-delivery-book .book-stat {
  display: flex;
  flex-direction: column;
  padding: .4rem 0;
  padding-inline-start: .65rem;
  border-inline-start: 1px solid var(--book-trim);
}
.product-delivery-book .book-stat dt { order: 1; font-size: .875rem; margin-block-start: .2rem; }
.product-delivery-book .book-stat dd {
  margin: 0;
  color: inherit;
  font-family: var(--book-serif);
  font-size: clamp(1.35rem, 2.7vw, 2.15rem);
  line-height: 1.1;
}
.product-delivery-book .book-opening {
  border-block-start: .3rem solid var(--color-primary);
  border-block-end: 1px solid var(--book-trim);
  color: var(--color-card-foreground);
}
.product-delivery-book .book-opening h2 { font-size: clamp(2.1rem, 4.7vw, 4.25rem); line-height: 1.06; margin-block: .35rem .65rem; text-wrap: balance; }
.product-delivery-book .book-status {
  display: inline-block;
  margin-block-start: .7rem;
  padding: .2rem .55rem;
  border: 1px solid currentColor;
  border-radius: .4rem;
  font-size: .875rem;
}
.product-delivery-book :is(.book-pair, .book-article, .book-evidence-rail) {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 1.3rem;
  align-content: start;
}
.product-delivery-book .book-notes h3 { margin-block: 0 .4rem; }
.product-delivery-book .book-box {
  padding-block: .7rem 0;
  border-block-start: 1px solid var(--book-trim);
}
.product-delivery-book .book-takeaway {
  background: var(--color-muted);
  color: var(--color-muted-foreground);
  border-inline-start: .2rem solid var(--color-primary);
  padding: 1rem;
}
.product-delivery-book .book-notes { display: grid; gap: clamp(1.1rem, 3.5vw, 2.5rem); }
.product-delivery-book .book-article p,
.product-delivery-book .book-findings ul { max-inline-size: 66ch; }
.product-delivery-book .book-findings { border-block-start: .15rem solid var(--color-primary); padding-block-start: .85rem; }
.product-delivery-book :is(.book-findings, .book-sources, .book-artifacts) ul {
  padding-inline-start: 1.4rem;
  margin-block: .4rem 0;
}
.product-delivery-book .book-findings li + li { margin-block-start: .35rem; }
.product-delivery-book :is(.book-sources, .book-artifacts) { border-block-start: 1px solid var(--color-border); padding-block-start: .85rem; }
.product-delivery-book :is(.book-sources, .book-artifacts, .book-work) a { display: inline-flex; align-items: center; min-block-size: 44px; }
.product-delivery-book .book-work ul {
  display: grid;
  gap: var(--ui-space-2);
  margin: 0;
  padding: 0;
  list-style: none;
}
.product-delivery-book .book-work li {
  display: grid;
  gap: var(--ui-space-1);
  padding: var(--ui-space-2) 0;
  border-block-start: 1px solid var(--book-trim);
}
.product-delivery-book .book-work-label {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: var(--ui-space-2);
}
.product-delivery-book .book-work-label .book-status { margin-block-start: 0; }
.product-delivery-book .book-metrics { display: grid; gap: .7rem; margin-block: .7rem 0; }
.product-delivery-book .book-metric { display: grid; gap: .15rem; }
.product-delivery-book .book-metric dd { display: grid; gap: .1rem; margin: 0; }
.product-delivery-book meter { inline-size: 100%; block-size: .8rem; accent-color: var(--color-primary); }
.product-delivery-book meter::-webkit-meter-bar { background: var(--color-border); border: 0; }
.product-delivery-book meter::-webkit-meter-optimum-value { background: var(--color-primary); }
.product-delivery-book meter::-moz-meter-bar { background: var(--color-primary); }
.product-delivery-book .book-paging {
  display: flex;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: .4rem;
  padding: .6rem clamp(1.15rem, 4vw, 3rem);
  border-block-start: 1px solid var(--color-border);
}
.product-delivery-book .book-paging .book-next {
  margin-inline-start: auto;
  background: var(--color-primary);
  color: var(--color-on-primary);
}
.product-delivery-book .book-intro-sections { display: grid; gap: .75rem; align-content: start; min-inline-size: 0; }
.product-delivery-book .book-intro-sections h2 { margin: 0; }
.product-delivery-book .book-contents-row { padding-block: .7rem 0; border-block-start: 1px solid var(--book-trim); }
.product-delivery-book .book-contents-row h3 { margin-block: 0 .2rem; }
.product-delivery-book .book-contents-row ul { margin: 0; padding-inline-start: 1.1rem; }
.product-delivery-book .book-chapter-link {
  display: inline-flex;
  align-items: center;
  min-block-size: 44px;
  font-weight: 650;
}
@media (min-width: 52rem) {
  .product-delivery-book .book-layout { grid-template-columns: minmax(11rem, .9fr) minmax(0, 3.8fr); }
  .product-delivery-book .book-side-index {
    display: block;
    position: sticky;
    inset-block-start: 1rem;
    max-block-size: calc(100vh - 2rem);
    overflow: auto;
    padding: .5rem .4rem;
  }
  .product-delivery-book .book-mobile-index { display: none; }
  .product-delivery-book .book-cover-notes:has(> :nth-child(2)),
  .product-delivery-book .book-page-notes {
    grid-template-columns: minmax(0, 1.75fr) minmax(0, 1fr);
  }
  .product-delivery-book .book-evidence-rail { padding-inline-start: 1rem; border-inline-start: 1px solid var(--book-trim); }
}
@media (min-width: 70rem) {
  .product-delivery-book .book-pair { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
@media print {
  body:has(.product-delivery-book) { background: white; }
  .product-delivery-book { inline-size: 100%; padding: 0; }
  .product-delivery-book .book-layout { display: block; }
  .product-delivery-book .book-masthead,
  .product-delivery-book .book-index,
  .product-delivery-book .book-side-index,
  .product-delivery-book .book-mobile-index,
  .product-delivery-book .book-paging,
  .product-delivery-book .book-cover .book-command,
  .product-delivery-book .book-cover-image { display: none !important; }
  .product-delivery-book .book-pages > .book-sheet {
    display: block !important;
    margin: 0;
    border: 0;
    border-radius: 0;
    box-shadow: none;
    outline: 0;
    background: white;
    color: black;
  }
  .product-delivery-book .book-stat dd { color: black; }
  .product-delivery-book .book-sheet + .book-sheet { break-before: page; }
  .product-delivery-book .book-opening,
  .product-delivery-book .book-cover,
  .product-delivery-book .book-stat,
  .product-delivery-book .book-box,
  .product-delivery-book .book-takeaway { background: white; color: black; }
  .product-delivery-book .book-opening,
  .product-delivery-book .book-cover,
  .product-delivery-book .book-notes { padding: .5rem 0; }
  .product-delivery-book .book-notes { display: block; }
  .product-delivery-book .book-evidence-rail { padding: .75rem 0 0; border: 0; }
  .product-delivery-book .book-metric,
  .product-delivery-book .book-stat,
  .product-delivery-book .book-takeaway,
  .product-delivery-book .book-box { break-inside: avoid; }
  .product-delivery-book h2, .product-delivery-book h3 { break-after: avoid; }
}
"""


TITLE = "Product Delivery Catalog"
EXAMPLE = {
    "title": "The Northstar delivery book",
    "description": "Follow a release from discovery to a verified handoff. Each page records what changed, what the team observed, and what to carry forward.",
    "label": "Northstar delivery",
    "overview": [
        {
            "title": "What counts as ready",
            "description": "Check the release, its owners and the recovery instructions together.",
        },
        {
            "title": "How to read a report page",
            "description": "Start with the original situation, then use the findings and sources to inform the next delivery.",
        },
    ],
    "stats": [
        {"label": "Chapters", "value": 2},
        {"label": "Report pages", "value": 3},
        {"label": "Scope", "value": "Pilot"},
    ],
    "chapters": [
        {
            "title": "Discovery",
            "pages": [
                {
                    "key": "handoff-path",
                    "title": "A shorter handoff path",
                    "summary": "Put the release notes and support plan in one predictable place.",
                    "starting_point": "Reviewers had to ask who owned the release and where to find the latest decision.",
                    "what_changed": "A delivery overview linked to the decision log and the support handoff from one page.",
                    "findings": [
                        "Five of six reviewers reached the handoff without help.",
                        "One reviewer still expected the owner to appear beside the release date.",
                    ],
                    "takeaway": "Keep the owner next to the date and keep the handoff linked from the overview.",
                    "status": "Reviewed",
                    "metrics": [{"label": "Unaided handoffs", "value": 5, "max": 6}],
                    "sources": [{"label": "Release readiness notes", "url": "#book-page-readiness"}],
                },
            ],
        },
        {
            "title": "Delivery",
            "pages": [
                {
                    "key": "readiness",
                    "title": "Release readiness",
                    "summary": "Verify the release package and its recovery plan together.",
                    "starting_point": "The checklist covered deployment and left the recovery steps in a separate document.",
                    "what_changed": "The checklist gained a recovery rehearsal and a named owner for the first day.",
                    "findings": [
                        "Two reviewers found the correct recovery instructions.",
                        "The release archive included the build notes and recovery walkthrough.",
                    ],
                    "takeaway": "Review the recovery walkthrough with the release package.",
                    "status": "Ready",
                    "sources": [{"label": "Release checklist"}],
                },
                {
                    "key": "first-day",
                    "title": "First-day support",
                    "summary": "Give the support team specific answers for the first day.",
                    "starting_point": "Support had the release date and the feature list.",
                    "what_changed": "The handoff added two common scenarios and the location of the change log.",
                    "findings": ["The support team could answer both scenarios using the handoff."],
                    "takeaway": "Update the scenarios when new questions recur.",
                    "sources": [{"label": "Release readiness", "url": "#book-page-readiness"}],
                },
            ],
        },
    ],
}


_LABELS = {
    "es": (
        "Catálogo de entrega del producto", "Leer el catálogo", "Índice", "Resumen", "Punto de partida",
        "Qué cambió", "Hallazgos", "Conclusión", "Fuentes", "Página anterior", "Página siguiente",
        "Explorar los capítulos", "Navegación entre páginas", "Acerca del catálogo", "Páginas del informe",
    ),
    "fr": (
        "Catalogue de livraison du produit", "Lire le catalogue", "Sommaire", "Vue d’ensemble", "Point de départ",
        "Changements", "Constats", "À retenir", "Sources", "Page précédente", "Page suivante",
        "Parcourir les chapitres", "Navigation entre les pages", "À propos du catalogue", "Pages du rapport",
    ),
    False: (
        TITLE, "Read the catalog", "Contents", "Overview", "Starting point", "What changed",
        "Findings", "Takeaway", "Sources", "Previous page", "Next page", "Explore the chapters", "Page navigation",
        "About this catalog", "Report pages",
    ),
    True: (
        "کاتالوگ تحویل محصول", "خواندن کاتالوگ", "فهرست فصل‌ها", "نمای کلی", "نقطهٔ شروع", "چه چیزی تغییر کرد",
        "یافته‌ها", "جمع‌بندی", "منابع", "صفحهٔ قبل", "صفحهٔ بعد", "مرور فصل‌ها", "ناوبری صفحات",
        "دربارهٔ کاتالوگ", "صفحهٔ گزارش",
    ),
    "ar": (
        "كتالوج تسليم المنتج", "اقرأ الكتالوج", "المحتويات", "نظرة عامة", "نقطة البداية", "ما الذي تغيّر",
        "النتائج", "الخلاصة", "المصادر", "الصفحة السابقة", "الصفحة التالية", "تصفّح الفصول", "التنقل بين الصفحات",
        "حول هذا الكتالوج", "صفحات التقرير",
    ),
    "he": (
        "קטלוג מסירת המוצר", "לקריאת הקטלוג", "תוכן העניינים", "סקירה כללית", "נקודת ההתחלה", "מה השתנה",
        "ממצאים", "מסקנה", "מקורות", "העמוד הקודם", "העמוד הבא", "עיון בפרקים", "ניווט בין עמודים",
        "על הקטלוג", "עמודי הדוח",
    ),
    "zh": (
        "产品交付目录", "阅读目录", "目录", "概览", "起点", "变更内容",
        "发现", "总结", "来源", "上一页", "下一页", "浏览各章", "页面导航",
        "关于此目录", "报告页数",
    ),
    "ja": (
        "製品引き渡しカタログ", "カタログを読む", "目次", "概要", "出発点", "変更点",
        "調査結果", "要点", "出典", "前のページ", "次のページ", "各章を見る", "ページナビゲーション",
        "このカタログについて", "レポートページ数",
    ),
    "hi": (
        "उत्पाद सुपुर्दगी कैटलॉग", "कैटलॉग पढ़ें", "विषय-सूची", "अवलोकन", "शुरुआती स्थिति", "क्या बदला",
        "निष्कर्ष", "मुख्य सीख", "स्रोत", "पिछला पृष्ठ", "अगला पृष्ठ", "अध्याय देखें", "पृष्ठ नेविगेशन",
        "इस कैटलॉग के बारे में", "रिपोर्ट के पृष्ठ",
    ),
    "de": (
        "Produktübergabekatalog", "Katalog lesen", "Inhalt", "Übersicht", "Ausgangspunkt", "Was sich geändert hat",
        "Ergebnisse", "Fazit", "Quellen", "Vorherige Seite", "Nächste Seite", "Kapitel ansehen", "Seitennavigation",
        "Über diesen Katalog", "Berichtsseiten",
    ),
}
_BLOCK_LABELS = {
    False: ("Milestones", "Acceptance results", "Artifacts"),
    True: ("نقاط عطف", "نتایج پذیرش", "مستندات تحویل"),
    "ar": ("المراحل الرئيسية", "نتائج القبول", "مستندات التسليم"),
    "he": ("אבני דרך", "תוצאות קבלה", "תוצרי מסירה"),
    "zh": ("里程碑", "验收结果", "交付物"),
    "ja": ("マイルストーン", "受け入れ結果", "成果物"),
    "hi": ("पड़ाव", "स्वीकृति परिणाम", "सुपुर्दगी सामग्री"),
    "de": ("Meilensteine", "Abnahmeergebnisse", "Lieferartefakte"),
    "es": ("Hitos", "Resultados de aceptación", "Entregables"),
    "fr": ("Jalons", "Résultats de recette", "Livrables"),
}
_RUNTIME_LABELS = {
    "es": ("Buscar en este informe", "No se encontraron páginas del informe.", "Imprimir todas las páginas", "Posición de lectura"),
    "fr": ("Rechercher dans ce rapport", "Aucune page du rapport trouvée.", "Imprimer toutes les pages", "Position de lecture"),
    False: ("Search this report", "No report pages found.", "Print all pages", "Reading position"),
    True: ("جست‌وجو در گزارش", "صفحه‌ای پیدا نشد.", "چاپ همهٔ صفحه‌ها", "موقعیت در گزارش"),
    "ar": ("ابحث في هذا التقرير", "لم يتم العثور على صفحات.", "اطبع جميع الصفحات", "موضع القراءة"),
    "he": ("חיפוש בדוח", "לא נמצאו עמודים בדוח.", "הדפסת כל העמודים", "מיקום הקריאה"),
    "zh": ("搜索此报告", "未找到报告页面。", "打印所有页面", "阅读进度"),
    "ja": ("レポート内を検索", "該当するページがありません。", "すべてのページを印刷", "閲覧位置"),
    "hi": ("इस रिपोर्ट में खोजें", "रिपोर्ट का कोई पृष्ठ नहीं मिला।", "सभी पृष्ठ प्रिंट करें", "पढ़ने की स्थिति"),
    "de": ("Diesen Bericht durchsuchen", "Keine Berichtsseiten gefunden.", "Alle Seiten drucken", "Leseposition"),
}
_PAGE_KEY = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


def _lang_attribute(language, parent_language):
    return f' lang="{language}"' if language != parent_language else ""


def _items(value, field, *, required=False):
    if not isinstance(value, list) or (required and not value):
        expectation = "a nonempty array" if required else "an array"
        raise ValueError(f"{field} must be {expectation}.")
    return enumerate(value)


def _number(value, field):
    if type(value) not in (int, float) or not 0 <= value <= 1_000_000_000_000:
        raise ValueError(f"{field} must be a number between 0 and 1000000000000.")
    return value


def _metric_markup(metrics, field):
    entries = []
    for index, metric in _items(metrics, field):
        location = f"{field}[{index}]"
        check_fields(metric, ("label", "value", "max"), field=location)
        label = text(metric["label"], f"{location}.label")
        value = _number(metric["value"], f"{location}.value")
        maximum = _number(metric["max"], f"{location}.max")
        if not 0 < maximum >= value:
            raise ValueError(f"{location}.max must be positive and at least the value.")
        entries.append(
            f'<div class="book-metric"><dt>{label}</dt><dd>'
            f'<meter max="{maximum}" value="{value}" aria-label="{label}"></meter>'
            f'<bdi>{value} / {maximum}</bdi></dd></div>'
        )
    return f'<dl class="book-metrics">{"".join(entries)}</dl>' if entries else ""


def _book_link(url, field):
    if isinstance(url, str) and re.fullmatch(r"#book-(?:cover|(?:page|evidence)-[a-z0-9]+(?:-[a-z0-9]+)*)", url):
        return f'href="{url}" data-preset-action'
    return f'href="{web_link(url, field)}"'


def _resources_markup(sources, field, heading, heading_lang, *, artifacts=False):
    entries = []
    required, optional = (("label", "url"), ()) if artifacts else (("label",), ("url",))
    for index, source in _items(sources, field):
        location = f"{field}[{index}]"
        check_fields(source, required, optional, field=location)
        label = text(source["label"], f"{location}.label")
        if "url" in source:
            label = f'<a {_book_link(source["url"], f"{location}.url")}>{label}</a>'
        entries.append(f"<li>{label}</li>")
    kind = "book-artifacts" if artifacts else "book-sources"
    return f'<div class="{kind}"><h3{heading_lang}>{heading}</h3><ul>{"".join(entries)}</ul></div>' if entries else ""


def _work_markup(rows, field, heading, heading_lang):
    entries = []
    for index, row in _items(rows, field):
        location = f"{field}[{index}]"
        check_fields(row, ("label", "status"), ("detail", "url"), field=location)
        label = text(row["label"], f"{location}.label")
        status = text(row["status"], f"{location}.status")
        name = f'<bdi>{label}</bdi>'
        if "url" in row:
            name = f'<a {_book_link(row["url"], f"{location}.url")}>{name}</a>'
        detail = f'<p dir="auto">{text(row["detail"], f"{location}.detail")}</p>' if "detail" in row else ""
        entries.append(
            f'<li><div class="book-work-label"><strong>{name}</strong>'
            f'<span class="book-status"><bdi>{status}</bdi></span></div>{detail}</li>'
        )
    return f'<div class="book-work"><h3{heading_lang}>{heading}</h3><ul>{"".join(entries)}</ul></div>' if entries else ""


def _stat_markup(stats):
    entries = []
    for index, stat in _items(stats, "content.stats"):
        field = f"content.stats[{index}]"
        check_fields(stat, ("label", "value"), field=field)
        label = text(stat["label"], f"{field}.label")
        value = stat["value"]
        value = text(value, f"{field}.value") if isinstance(value, str) else _number(value, f"{field}.value")
        entries.append(f'<div class="book-stat"><dt>{label}</dt><dd><bdi>{value}</bdi></dd></div>')
    return f'<dl class="book-stats">{"".join(entries)}</dl>' if entries else ""


def _overview_markup(overview, heading, heading_lang):
    entries = []
    for index, item in _items(overview, "content.overview"):
        field = f"content.overview[{index}]"
        check_fields(item, ("title", "description"), field=field)
        title = text(item["title"], f"{field}.title")
        description = text(item["description"], f"{field}.description")
        entries.append(f'<div class="book-box"><h3 dir="auto">{title}</h3><p dir="auto">{description}</p></div>')
    return f'<div class="book-intro-sections"><h2{heading_lang}>{heading}</h2>{"".join(entries)}</div>' if entries else ""


def _page_content(page, field, labels, block_labels, control_lang):
    check_fields(
        page, ("key", "title", "summary", "starting_point", "what_changed", "findings", "takeaway"),
        ("status", "metrics", "sources", "milestones", "acceptance_results", "artifacts", "footnotes", "evidence_label"), field,
    )
    key = page["key"]
    if not isinstance(key, str) or not _PAGE_KEY.fullmatch(key):
        raise ValueError(f"{field}.key must use lowercase letters, numbers, and single hyphens.")
    values = {
        name: text(page[name], f"{field}.{name}")
        for name in ("title", "summary", "starting_point", "what_changed", "takeaway")
    }
    findings = "".join(
        f"<li>{text(value, f'{field}.findings[{index}]')}</li>"
        for index, value in _items(page["findings"], f"{field}.findings", required=True)
    )
    status = ""
    if "status" in page:
        status = f'<p class="book-status">{text(page["status"], f"{field}.status")}</p>'
    work = "".join(
        _work_markup(page.get(name, []), f"{field}.{name}", heading, control_lang)
        for name, heading in zip(("milestones", "acceptance_results"), block_labels[:2])
    )
    artifacts = _resources_markup(page.get("artifacts", []), f"{field}.artifacts", block_labels[2], control_lang,
                                  artifacts=True)
    metrics = _metric_markup(page.get("metrics", []), f"{field}.metrics")
    sources = _resources_markup(
        page.get("sources", []), f"{field}.sources", labels[8], control_lang,
    )
    footnotes = []
    for index, note in _items(page.get("footnotes", []), f"{field}.footnotes"):
        location = f"{field}.footnotes[{index}]"
        check_fields(note, ("label", "text"), field=location)
        label = text(note["label"], location + ".label")
        copy = text(note["text"], location + ".text")
        footnotes.append(f'<details class="book-footnote"><summary>{label}</summary><p>{copy}</p></details>')
    evidence = text(page["evidence_label"], f"{field}.evidence_label") if "evidence_label" in page else ""
    return key, values, findings, status, metrics, work, artifacts, sources, "".join(footnotes), evidence


def _paging(previous, following, labels, control_lang):
    links = []
    if previous:
        links.append(f'<a class="book-command" href="#{previous}">{labels[9]}</a>')
    if following:
        links.append(f'<a class="book-command book-next" href="#{following}">{labels[10]}</a>')
    return f'<nav class="book-paging" aria-label="{labels[12]}"{control_lang}>{"".join(links)}</nav>'


def _subpage(chapter, record, previous, following, labels, control_lang):
    key, values, findings, status, metrics, work, artifacts, sources, footnotes, evidence = record
    evidence_link = f'<a class="book-evidence-link" href="#book-evidence-{key}">{evidence}</a>' if evidence else ""
    return (
        f'<section class="book-sheet" id="book-page-{key}" tabindex="-1" aria-labelledby="book-heading-{key}">'
        f'<div class="book-opening"><p class="book-meta">{chapter}</p>'
        f'<h2 id="book-heading-{key}" dir="auto">{values["title"]}</h2>'
        f'<p dir="auto">{values["summary"]}</p>{status}{evidence_link}</div>'
        f'<div class="book-notes book-page-notes"><div class="book-article">'
        f'<div class="book-findings"><h3{control_lang}>{labels[6]}</h3><ul>{findings}</ul>{metrics}</div>'
        f'<div class="book-pair">'
        f'<div class="book-box"><h3{control_lang}>{labels[4]}</h3><p dir="auto">{values["starting_point"]}</p></div>'
        f'<div class="book-box"><h3{control_lang}>{labels[5]}</h3><p dir="auto">{values["what_changed"]}</p></div></div>'
        f'{work}{footnotes}</div><div class="book-evidence-rail" id="book-evidence-{key}" tabindex="-1">'
        f'<div class="book-takeaway"><h3{control_lang}>{labels[7]}</h3><p dir="auto">{values["takeaway"]}</p></div>'
        f'{artifacts}{sources}</div></div>'
        f'{_paging(previous, following, labels, control_lang)}</section>'
    )


def product_delivery_specimen(*, rtl=False, content=None, brand=None, brand_src=None):
    """Render an addressable multi-page book with a native chapter index."""
    labels = ui_copy(rtl, _LABELS)
    block_labels = ui_copy(rtl, _BLOCK_LABELS)
    language = language_tag(rtl)
    ui_lang = ui_language(rtl)
    text_lang = "en" if content is None else language
    control_lang = _lang_attribute(ui_lang, text_lang)
    main_control_lang = _lang_attribute(ui_lang, language)
    indexed_text_lang = _lang_attribute(text_lang, ui_lang)
    catalog_text_lang = _lang_attribute(text_lang, language)
    direction = "rtl" if rtl else "ltr"
    search, empty, print_all, progress = (escape(value, quote=True) for value in ui_copy(rtl, _RUNTIME_LABELS))
    content = EXAMPLE if content is None else content
    check_fields(content, ("title", "description", "chapters"), ("label", "action", "stats", "overview", "cover_image"), "content")
    title = text(content["title"], "content.title")
    description = text(content["description"], "content.description")
    label = text(content.get("label", labels[0]), "content.label")
    action = text(content.get("action", labels[1]), "content.action")
    label_lang = _lang_attribute(text_lang if "label" in content else ui_lang, language)
    meta_lang = _lang_attribute(ui_lang, text_lang) if "label" not in content else ""
    action_lang = _lang_attribute(ui_lang, text_lang) if "action" not in content else ""
    stats = _stat_markup(content.get("stats", []))
    overview = _overview_markup(content.get("overview", []), labels[13], control_lang)
    cover_brand = ""
    cover_label = ""
    masthead_brand = f'<a class="book-brand" href="#book-cover"{label_lang}>{label}</a>'
    if brand is not None:
        from template_brand import brand_details, brand_mark

        cover_brand = brand_details(brand)
        cover_label = f'<p class="book-meta"{meta_lang}>{label}</p>'
        masthead_brand = (
            '<a class="book-brand brand-identity" href="#book-cover">'
            f'{brand_mark(brand, src=brand_src)}<bdi>{escape(brand.name)}</bdi></a>'
        )

    records, index_groups, overview_groups, keys = [], [], [], set()
    for chapter_index, chapter in _items(content["chapters"], "content.chapters", required=True):
        field = f"content.chapters[{chapter_index}]"
        check_fields(chapter, ("title", "pages"), field=field)
        chapter_title = text(chapter["title"], f"{field}.title")
        links, cover_links = [], []
        for page_index, page in _items(chapter["pages"], f"{field}.pages", required=True):
            record = _page_content(page, f"{field}.pages[{page_index}]", labels, block_labels, control_lang)
            key, values = record[0:2]
            if key in keys:
                raise ValueError(f"Duplicate page key {key!r}.")
            keys.add(key)
            records.append((chapter_title, record))
            links.append(f'<li><a href="#book-page-{key}" dir="auto">{values["title"]}</a></li>')
            cover_links.append(
                f'<li><a class="book-chapter-link" href="#book-page-{key}" dir="auto">{values["title"]}</a></li>'
            )
        page_links = f'<ul>{"".join(links)}</ul>'
        opened = " open" if not index_groups else ""
        index_groups.append(f'<details{opened}{indexed_text_lang}><summary>{chapter_title}</summary>{page_links}</details>')
        overview_groups.append(
            f'<div class="book-contents-row"><h3 dir="auto">{chapter_title}</h3>'
            f'<ul>{"".join(cover_links)}</ul></div>'
        )

    index = (
        f'<nav class="book-index" aria-label="{labels[2]}"{main_control_lang}>'
        f'<ul><li><a href="#book-cover">{labels[3]}</a></li></ul>{"".join(index_groups)}</nav>'
    )
    first = f'book-page-{records[0][1][0]}'
    cover_text = (
        f'{cover_label}<h1 id="book-title" dir="auto">{title}</h1>'
        f'<p dir="auto">{description}</p>{cover_brand}'
        f'<a class="book-command" href="#{first}"{action_lang}>{action}</a>'
    )
    if content.get("cover_image") is not None:
        cover_image = photo(content["cover_image"], "content.cover_image")
        cover_text = (
            f'<div class="book-cover-copy">{cover_text}</div>'
            f'<figure class="book-cover-image">{cover_image}</figure>'
        )
    cover = (
        f'<section class="book-sheet book-cover-sheet" id="book-cover" tabindex="-1" aria-labelledby="book-title">'
        f'<div class="book-cover">{cover_text}</div>{stats}'
        f'<div class="book-notes book-cover-notes"><div class="book-intro-sections"><h2{control_lang}>{labels[11]}</h2>'
        f'{"".join(overview_groups)}</div>{overview}</div></section>'
    )
    addresses = ["book-cover", *(f"book-page-{record[0]}" for _, record in records), None]
    pages = "".join(
        _subpage(chapter, record, addresses[index], addresses[index + 2], labels, control_lang)
        for index, (chapter, record) in enumerate(records)
    )
    return (
        f'<main class="product-delivery-book" data-specimen="product-delivery-catalog" lang="{language}" dir="{direction}"'
        f' data-redesign-track="reports"'
        f' data-book-ui-language="{ui_lang}" data-book-search="{search}" data-book-empty="{empty}"'
        f' data-book-print="{print_all}" data-book-progress="{progress}">'
        f'<div class="book-masthead">{masthead_brand}'
        f'<p{main_control_lang}><bdi>{len(records)}</bdi> · {labels[14]}</p></div>'
        f'<details class="book-mobile-index"><summary{main_control_lang}>{labels[2]}</summary>{index}</details>'
        f'<div class="book-layout" data-redesign-layout="delivery-book"><aside class="book-side-index" aria-label="{labels[2]}"{main_control_lang}>'
        f'{index}</aside>'
        f'<div class="book-pages"{catalog_text_lang}>{cover}{pages}</div></div></main>'
    )
