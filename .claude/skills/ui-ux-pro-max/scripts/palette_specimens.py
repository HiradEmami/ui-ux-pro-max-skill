"""Original HTML specimens and shared layouts for previews and page rendering."""

from html import escape

from template_locale import language_tag, ui_copy, ui_language
from template_localized_value import localized_markup, missing_value_markup
from template_preset_navigation_support import navigation_href

DASHBOARD_STYLE = """
.m3-dashboard {
  display: grid;
  grid-template-columns: minmax(7rem, .65fr) minmax(0, 2.35fr);
  gap: 1rem;
  align-items: start;
  padding-block: 1.5rem 2rem;
  background: var(--color-background);
  color: var(--color-foreground);
}
.m3-dashboard .dashboard-nav,
.m3-dashboard .dashboard-kpi,
.m3-dashboard .dashboard-reports {
  background: var(--color-card);
  color: var(--color-card-foreground);
  border: 1px solid var(--color-border);
  border-radius: .75rem;
  padding: .75rem;
}
.m3-dashboard .dashboard-nav { display: flex; flex-direction: column; gap: .25rem; }
.m3-dashboard .dashboard-nav a {
  display: inline-flex;
  align-items: center;
  min-block-size: 44px;
  min-inline-size: 44px;
  color: inherit;
  padding: .4rem;
}
.m3-dashboard .dashboard-content { min-inline-size: 0; overflow-wrap: anywhere; }
.m3-dashboard .dashboard-heading p { margin-block: 0 .75rem; }
.m3-dashboard .dashboard-kpis {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 7rem), 1fr));
  gap: .75rem;
  margin-block: 1rem;
}
.m3-dashboard .dashboard-kpi { display: grid; gap: .2rem; }
.m3-dashboard .dashboard-kpi dt { font-size: .875rem; }
.m3-dashboard .dashboard-kpi dd {
  margin: 0; font-weight: 700; font-size: 1.5rem; font-variant-numeric: tabular-nums;
}
.m3-dashboard .metric-missing { font-size: .875rem; font-weight: 500; }
.m3-dashboard .dashboard-attention {
  display: grid; gap: var(--ui-space-3); margin-block-end: var(--ui-space-4);
  padding: var(--ui-space-4); border-inline-start: .25rem solid var(--ui-action);
}
.dashboard-attention h2, .dashboard-attention p { margin: 0; }
.dashboard-attention ul { display: grid; gap: var(--ui-space-3); margin: 0; padding: 0; list-style: none; }
.dashboard-attention li {
  display: grid; gap: var(--ui-space-1); grid-template-columns: minmax(0, 1fr);
}
.dashboard-attention a {
  display: inline-flex; align-items: center; min-block-size: 44px; justify-self: start;
  font-weight: 700; color: inherit; text-underline-offset: .2em;
}
.dashboard-attention .dashboard-status { font-size: .875rem; font-weight: 700; }
.m3-dashboard .dashboard-reports h2 { margin-block: 0 .5rem; }
.m3-dashboard .dashboard-table-container { container-type: inline-size; min-inline-size: 0; }
.m3-dashboard .dashboard-table-hint { display: none; margin-block: 0 .45rem; font-size: .9rem; }
.m3-dashboard .dashboard-table-region { max-inline-size: 100%; overflow-x: auto; }
@container (width < 24rem) {
  .m3-dashboard .dashboard-table-hint { display: block; }
}
.m3-dashboard .dashboard-table {
  inline-size: 100%;
  min-inline-size: 24rem;
  border-collapse: collapse;
}
.m3-dashboard .dashboard-table th,
.m3-dashboard .dashboard-table td {
  padding: .55rem .5rem;
  border-block-end: 1px solid var(--color-border);
  text-align: start;
}
.m3-dashboard .btn-primary {
  display: inline-block;
  max-inline-size: 100%;
  background: var(--color-primary);
  color: var(--color-on-primary);
  text-decoration: none;
}
.m3-dashboard :focus-visible { outline: 2px solid var(--color-ring, currentColor); outline-offset: 2px; }
.m3-dashboard .dashboard-table-region:focus-visible { outline-offset: -2px; }
@media (max-width: 33rem) {
  .m3-dashboard { grid-template-columns: minmax(0, 1fr); }
  .m3-dashboard .dashboard-nav { flex-direction: row; flex-wrap: wrap; }
}
"""

DASHBOARD_NO_SIDEBAR_STYLE = """
.m3-dashboard.m3-dashboard--no-sidebar { grid-template-columns: minmax(0, 1fr); }
"""

_DASHBOARD_COPY = {
    "en": {
        "title": "Operations dashboard",
        "description": "Review activity across the workspace.",
        "navigation": "Dashboard navigation",
        "overview": "Overview",
        "reports": "Reports",
        "table_scroll": "Scroll sideways to see all columns.",
        "action": "View reports",
        "metrics": ("Published", "In review", "Pending"),
        "columns": ("Report", "Owner", "Status"),
        "rows": (
            ("Weekly activity", "Alex Kim", "Published"),
            ("Queue summary", "Sam Rivera", "In review"),
            ("Workspace trends", "Jordan Lee", "Pending"),
        ),
        "empty": "No reports yet.",
    },
    "fa": {
        "title": "داشبورد عملیات",
        "description": "فعالیت‌های فضای کاری را مرور کنید.",
        "navigation": "ناوبری داشبورد",
        "overview": "نمای کلی",
        "reports": "گزارش‌ها",
        "table_scroll": "برای دیدن همهٔ ستون‌ها، جدول را افقی پیمایش کنید.",
        "action": "مشاهدهٔ گزارش‌ها",
        "metrics": ("منتشرشده", "در حال بازبینی", "در انتظار"),
        "columns": ("گزارش", "مسئول", "وضعیت"),
        "rows": (
            ("فعالیت هفتگی", "آرمان کریمی", "منتشرشده"),
            ("خلاصهٔ صف", "سارا رضایی", "در حال بازبینی"),
            ("روندهای فضای کاری", "مهسا احمدی", "در انتظار"),
        ),
        "empty": "هنوز گزارشی وجود ندارد.",
    },
}
_DASHBOARD_UI = {
    "es": ("Navegación del panel", "Resumen", "Informes", "Desplázate lateralmente para ver todas las columnas.",
           "Ver informes", "Todavía no hay informes.", ("Informe", "Responsable", "Estado")),
    "fr": ("Navigation du tableau de bord", "Vue d’ensemble", "Rapports",
           "Faites défiler horizontalement pour voir toutes les colonnes.", "Voir les rapports",
           "Aucun rapport pour le moment.", ("Rapport", "Responsable", "État")),
    "en": None,
    "fa": None,
    'ar': ('التنقل في لوحة المعلومات', 'نظرة عامة', 'التقارير', 'مرّر الجدول أفقيًا لرؤية جميع الأعمدة.', 'عرض التقارير', 'لا توجد تقارير بعد.', ('التقرير', 'المسؤول', 'الحالة')),
    'he': ('ניווט בלוח הבקרה', 'סקירה כללית', 'דוחות', 'יש לגלול הצידה כדי לראות את כל העמודות.', 'הצגת הדוחות', 'אין דוחות עדיין.', ('דוח', 'אחראי', 'מצב')),
    'zh': ('仪表板导航', '概览', '报告', '请横向滚动以查看所有列。', '查看报告', '暂无报告。', ('报告', '负责人', '状态')),
    'ja': ('ダッシュボードのナビゲーション', '概要', 'レポート', '横にスクロールしてすべての列を表示できます。', 'レポートを表示', 'レポートはまだありません。', ('レポート', '担当者', '状態')),
    'hi': ('डैशबोर्ड नेविगेशन', 'अवलोकन', 'रिपोर्ट', 'सभी कॉलम देखने के लिए आड़ा स्क्रॉल करें।', 'रिपोर्ट देखें', 'अभी कोई रिपोर्ट नहीं है।', ('रिपोर्ट', 'ज़िम्मेदार व्यक्ति', 'स्थिति')),
    'de': ('Dashboard-Navigation', 'Übersicht', 'Berichte', 'Scrollen Sie horizontal, um alle Spalten zu sehen.', 'Berichte ansehen', 'Noch keine Berichte.', ('Bericht', 'Verantwortlich', 'Status')),
}
_DASHBOARD_UI_KEYS = ('navigation', 'overview', 'reports', 'table_scroll', 'action', 'empty', 'columns')
_ATTENTION_COPY = {
    "en": "Needs attention", "fa": "نیازمند پیگیری", "ar": "يتطلب الاهتمام", "he": "דורש תשומת לב",
    "zh": "需要关注", "ja": "要対応", "hi": "ध्यान दें", "de": "Handlungsbedarf",
    "es": "Requiere atención", "fr": "À traiter",
}
_PERSIAN_DIGITS = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
_ARABIC_DIGITS = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")


def _local_number(number, ui_lang):
    digits = {"fa": _PERSIAN_DIGITS, "ar": _ARABIC_DIGITS}.get(ui_lang)
    return str(number).translate(digits) if digits else str(number)


def _language_attr(language, inherited):
    return f' lang="{language}"' if language != inherited else ""


def dashboard_specimen(*, rtl=False, empty=False, content=None, sidebar=True):
    """Render an operations dashboard with optional section navigation."""
    language, direction = language_tag(rtl), "rtl" if rtl else "ltr"
    ui_lang = ui_language(rtl)
    sample_language = "fa" if ui_lang == "fa" else "en"
    content_lang = _language_attr(sample_language, language) if content is None else ""
    ui_lang_attr = _language_attr(ui_lang, language)
    action_lang = _language_attr(ui_lang, sample_language) if content is None else ""
    row_control_lang = _language_attr(ui_lang, sample_language if content is None else language)
    reports_lang = ui_lang_attr
    attention = ""
    copy = dict(_DASHBOARD_COPY[sample_language])
    controls = ui_copy(rtl, _DASHBOARD_UI)
    if controls is not None:
        copy.update(zip(_DASHBOARD_UI_KEYS, controls))
    if content is None:
        counts = tuple(_local_number(count, ui_lang) for count in (24, 8, 3))
        metrics = list(zip(copy["metrics"], counts))
        report_rows = copy["rows"]
    else:
        for key in ("title", "description", "action"):
            copy[key] = content[key]
        metrics = [(item["label"], item["value"]) for item in content["metrics"]]
        report_rows = [(row["name"], row["owner"], row["status"]) for row in content["reports"]]
        if "reports_title" in content:
            copy["reports"] = escape(content["reports_title"])
            reports_lang = ""
        if content.get("attention"):
            issues = []
            for index, item in enumerate(content["attention"]):
                href = navigation_href(item["url"], f"Dashboard attention[{index}].url")
                issues.append(
                    f'<li><a {href}>{escape(item["title"])}</a>'
                    f'<p class="dashboard-status">{escape(item["status"])}</p><p>{escape(item["detail"])}</p></li>'
                )
            attention_title = ui_copy(rtl, _ATTENTION_COPY)
            attention = (
                f'<section class="dashboard-attention" aria-labelledby="dashboard-attention">'
                f'<h2 id="dashboard-attention"{ui_lang_attr}>{attention_title}</h2><ul role="list">'
                f'{"".join(issues)}</ul></section>'
            )
    if empty:
        zero = _local_number(0, ui_lang)
        metrics = [(label, zero) for label, _ in metrics]
        report_rows = ()
    kpis = []
    for index, (label, count) in enumerate(metrics):
        if count is None:
            value = missing_value_markup(rtl)
        elif isinstance(count, dict):
            value = localized_markup(count, f"Dashboard metrics[{index}].value", ("number", "money"))
        else:
            value = escape(str(count))
        kpis.append(f'<div class="dashboard-kpi" data-kpi><dt>{escape(label)}</dt><dd>{value}</dd></div>')
    columns = "".join(f'<th scope="col">{column}</th>' for column in copy["columns"])
    if report_rows:
        rows = "".join(
            f'<tr><th scope="row">{escape(name)}</th><td>{escape(owner)}</td><td>{escape(status)}</td></tr>'
            for name, owner, status in report_rows
        )
    else:
        rows = f'<tr><td colspan="3" data-empty-state{row_control_lang}>{copy["empty"]}</td></tr>'
    layout_class = "" if sidebar else " m3-dashboard--no-sidebar"
    navigation = ""
    if sidebar:
        navigation = f'''  <nav class="dashboard-nav" aria-label="{copy['navigation']}"{ui_lang_attr}>
    <a href="#dashboard-overview">{copy['overview']}</a>
    <a href="#dashboard-reports"{reports_lang}>{copy['reports']}</a>
  </nav>
'''
    return f'''<main class="m3-dashboard{layout_class}" data-specimen="dashboard" lang="{language}" dir="{direction}">
{navigation}  <div class="dashboard-content">
    <div class="dashboard-heading"{content_lang}>
      <h1 id="dashboard-overview" tabindex="-1">{escape(copy['title'])}</h1>
      <p>{escape(copy['description'])}</p>
      <a class="btn btn-primary" href="#dashboard-reports"{action_lang}>{escape(copy['action'])}</a>
    </div>
    <dl class="dashboard-kpis"{content_lang}>{"".join(kpis)}</dl>
    {attention}
    <section class="dashboard-reports" aria-labelledby="dashboard-reports">
      <h2 id="dashboard-reports" tabindex="-1"{reports_lang}>{copy['reports']}</h2>
      <div class="dashboard-table-container">
        <p class="dashboard-table-hint"{ui_lang_attr}>{copy['table_scroll']}</p>
        <div class="dashboard-table-region" role="region" tabindex="0" aria-labelledby="dashboard-reports" data-report-table>
          <table class="dashboard-table" aria-labelledby="dashboard-reports">
            <thead{ui_lang_attr}><tr>{columns}</tr></thead>
            <tbody{content_lang}>{rows}</tbody>
          </table>
        </div>
      </div>
    </section>
  </div>
</main>'''


LANDING_STYLE = """
.landing-specimen { gap: 2rem; padding-block: 1.75rem 2rem; }
.landing-specimen > section {
  min-inline-size: 0;
  padding: 0;
  border: 0;
  border-radius: 0;
  background: var(--color-background);
  color: var(--color-foreground);
  overflow-wrap: anywhere;
}
.landing-specimen .landing-hero { padding-block: clamp(1rem, 4vw, 2rem); }
.landing-specimen h1 { max-inline-size: 22ch; font-size: clamp(1.85rem, 6vw, 3.25rem); }
.landing-specimen .landing-intro { max-inline-size: 48ch; }
.landing-cta {
  display: inline-block;
  box-sizing: border-box;
  max-inline-size: 100%;
  padding: .7rem 1rem;
  border-radius: .6rem;
  background: var(--color-primary);
  color: var(--color-on-primary);
  font-weight: 700;
  text-decoration: none;
}
.landing-cta:focus-visible {
  outline: 3px solid var(--color-ring, var(--color-primary));
  outline-offset: 3px;
}
.landing-features {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 11rem), 1fr));
  gap: .75rem;
  margin-block-start: .75rem;
}
.landing-card {
  min-inline-size: 0;
  padding: 1rem;
  border: 1px solid var(--color-border);
  border-radius: .75rem;
  background: var(--color-card);
  color: var(--color-card-foreground);
}
.landing-card p { margin-block-end: 0; }
"""


_LANDING_UI = {
    "es": ("Explorar funciones", "Funciones", "Todavía no hay funciones."),
    "fr": ("Découvrir les fonctionnalités", "Fonctionnalités", "Aucune fonctionnalité pour le moment."),
    "en": ("Explore features", "Features", "No features yet."),
    "fa": ("با قابلیت‌های گزارش‌گیری آشنا شوید", "قابلیت‌ها", "هنوز قابلیتی اضافه نشده است."),
    'ar': ('استكشاف الميزات', 'الميزات', 'لا توجد ميزات بعد.'),
    'he': ('להכיר את התכונות', 'תכונות', 'אין תכונות עדיין.'),
    'zh': ('了解功能', '功能', '暂无功能。'),
    'ja': ('機能を見る', '機能', '機能はまだありません。'),
    'hi': ('सुविधाएँ देखें', 'सुविधाएँ', 'अभी कोई सुविधा नहीं है।'),
    'de': ('Funktionen entdecken', 'Funktionen', 'Noch keine Funktionen.'),
}


def landing_specimen(*, rtl=False, content=None):
    """Render the product landing with fixed, localized content."""
    action_href = 'href="#landing-features"'
    lang, direction = language_tag(rtl), "rtl" if rtl else "ltr"
    ui_lang = ui_language(rtl)
    sample_language = "fa" if ui_lang == "fa" else "en"
    content_lang = _language_attr(sample_language, lang) if content is None else ""
    ui_lang_attr = _language_attr(ui_lang, lang)
    action_lang = _language_attr(ui_lang, sample_language) if content is None else ""
    cta, features_title, empty_features = ui_copy(rtl, _LANDING_UI)
    if sample_language == "fa":
        title = "فعالیت‌های تیم را به گزارش تبدیل کنید"
        intro = "کارهای روزانه و نتیجهٔ بازبینی‌ها را مرور کنید و گزارش قابل اشتراک بسازید."
        features = (
            ("مرور فعالیت‌ها", "فعالیت‌های اخیر تیم و تغییرات گزارش‌ها را در یک صفحه مرور کنید."),
            ("صف بازبینی", "بدانید کدام گزارش‌ها در انتظار بازبینی‌اند و کدام کارها به پیگیری نیاز دارند."),
            ("خروجی گزارش‌ها", "گزارش‌های آمادهٔ انتشار را برای استفاده در جلسه‌ها و مستندات تیم صادر کنید."),
        )
    else:
        title = "Turn activity into reports"
        intro = "Review daily work and feedback in one place, then create reports your team can share."
        features = (
            ("Activity summaries", "Review recent team activity and changes to your reports."),
            ("Review queues", "See which reports are waiting for review and what needs follow-up."),
            ("Report exports", "Share ready-to-publish reports in team meetings and documents."),
        )
    if content is not None:
        title, intro, cta = content["title"], content["description"], content["action"]
        features = [(item["title"], item["description"]) for item in content["features"]]
        if "action_url" in content:
            action_href = navigation_href(content["action_url"], "content.action_url")
    cards = "".join(
        f'<article class="landing-card"><h3>{escape(heading)}</h3><p>{escape(description)}</p></article>'
        for heading, description in features
    )
    feature_content = (
        f'<div class="landing-features"{content_lang}>{cards}</div>'
        if features else f'<p data-empty-state{ui_lang_attr}>{empty_features}</p>'
    )
    return f'''<main class="landing-specimen" data-preview-layout="landing" lang="{lang}" dir="{direction}">
  <section class="landing-hero" aria-labelledby="landing-title"{content_lang}>
    <h1 id="landing-title">{escape(title)}</h1>
    <p class="landing-intro">{escape(intro)}</p>
    <a class="landing-cta" {action_href}{action_lang}>{escape(cta)}</a>
  </section>
  <section id="landing-features" aria-labelledby="landing-features-title" tabindex="-1">
    <h2 id="landing-features-title"{ui_lang_attr}>{features_title}</h2>
    {feature_content}
  </section>
</main>'''


CONTENT_STYLE = """
.content-specimen { gap: 1.5rem; padding-block: 1.5rem 2rem; overflow-wrap: anywhere; }
.content-specimen > header { width: 100%; padding: 0; border: 0; }
.content-specimen .content-index,
.content-specimen .content-group {
  min-inline-size: 0;
  padding: 0;
  border: 0;
  background: var(--color-background);
  color: var(--color-foreground);
}
.content-featured,
.content-card {
  min-inline-size: 0;
  padding: 1rem;
  border: 1px solid var(--color-border);
  border-radius: .75rem;
  background: var(--color-card);
  color: var(--color-card-foreground);
}
.content-featured { padding: 1.25rem; }
.content-featured p, .content-card p { margin-block-end: 0; }
.content-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 13rem), 1fr));
  gap: .75rem;
  margin-block: .75rem;
}
.content-cta {
  display: inline-flex;
  align-items: center;
  min-block-size: 44px;
  min-inline-size: 44px;
  max-inline-size: 100%;
  padding: .6rem .95rem;
  border-radius: .5rem;
  background: var(--color-primary);
  color: var(--color-on-primary);
  text-decoration: none;
  font-weight: 700;
}
.content-group-links { display: flex; flex-wrap: wrap; gap: .25rem .75rem; }
.content-group-links a {
  display: inline-flex;
  align-items: center;
  min-block-size: 44px;
  min-inline-size: 44px;
  color: inherit;
  padding: .35rem;
}
.content-specimen :focus-visible { outline: 2px solid var(--color-ring, currentColor); outline-offset: 2px; }
"""

_CONTENT_COPY = {
    "en": {
        "labels": ("Featured article", "Browse articles", "Articles", "Article groups", "Group", "No articles yet."),
        "fixture": {
            "title": "Reporting guides",
            "description": "Practical guides for making workspace reports easier to use.",
            "featured": {
                "title": "Start with a clear weekly report",
                "description": "Choose the metrics your team needs and put the next decision up front.",
            },
            "articles": (
                {"title": "Write a useful summary", "description": "Explain the outcome and the next action in a few lines."},
                {"title": "Organize review queues", "description": "Make ownership and review status easy to find."},
                {"title": "Present progress over time", "description": "Pair each trend with its time period and context."},
                {"title": "Prepare reports for sharing", "description": "Check that headings and values are clear before exporting."},
            ),
        },
    },
    "fa": {
        "labels": ("مقالهٔ ویژه", "مرور مقاله‌ها", "مقاله‌ها", "گروه‌های مقاله", "گروه", "هنوز مقاله‌ای وجود ندارد."),
        "fixture": {
            "title": "راهنماهای گزارش‌گیری",
            "description": "راهنماهای کاربردی برای ساده‌تر کردن گزارش‌گیری در فضای کاری.",
            "featured": {
                "title": "از یک گزارش هفتگی روشن شروع کنید",
                "description": "شاخص‌های لازم برای تیم را انتخاب کنید و تصمیم بعدی را در ابتدای گزارش بیاورید.",
            },
            "articles": (
                {"title": "خلاصهٔ کاربردی بنویسید", "description": "نتیجه و اقدام بعدی را در چند خط توضیح دهید."},
                {"title": "صف‌های بازبینی را مرتب کنید", "description": "مسئول هر گزارش و وضعیت بازبینی را مشخص کنید."},
                {"title": "پیشرفت را در طول زمان نشان دهید", "description": "بازهٔ زمانی و زمینهٔ تغییر را کنار هر روند بیاورید."},
                {"title": "گزارش‌ها را برای اشتراک آماده کنید", "description": "پیش از خروجی گرفتن، عنوان‌ها و مقادیر را مرور کنید."},
            ),
        },
    },
}


_EDITORIAL_UI = {
    "es": ("Artículo destacado", "Ver artículos", "Artículos", "Grupos de artículos", "Grupo", "Todavía no hay artículos."),
    "fr": ("Article à la une", "Parcourir les articles", "Articles", "Groupes d’articles", "Groupe", "Aucun article pour le moment."),
    "en": _CONTENT_COPY["en"]["labels"],
    "fa": _CONTENT_COPY["fa"]["labels"],
    'ar': ('المقال المميز', 'تصفح المقالات', 'المقالات', 'مجموعات المقالات', 'المجموعة', 'لا توجد مقالات بعد.'),
    'he': ('מאמר מומלץ', 'עיון במאמרים', 'מאמרים', 'קבוצות מאמרים', 'קבוצה', 'אין מאמרים עדיין.'),
    'zh': ('精选文章', '浏览文章', '文章', '文章分组', '分组', '暂无文章。'),
    'ja': ('注目の記事', '記事を見る', '記事', '記事のグループ', 'グループ', '記事はまだありません。'),
    'hi': ('चुनिंदा लेख', 'लेख देखें', 'लेख', 'लेखों के समूह', 'समूह', 'अभी कोई लेख नहीं है।'),
    'de': ('Empfohlener Artikel', 'Artikel ansehen', 'Artikel', 'Artikelgruppen', 'Gruppe', 'Noch keine Artikel.'),
}


def content_specimen(*, rtl=False, content=None):
    """Render a resource index with a featured article and local section links."""
    language, direction = language_tag(rtl), "rtl" if rtl else "ltr"
    ui_lang = ui_language(rtl)
    sample_language = "fa" if ui_lang == "fa" else "en"
    text_lang = sample_language if content is None else language
    content_lang = _language_attr(text_lang, language)
    ui_lang_attr = _language_attr(ui_lang, language)
    card_lang = _language_attr(text_lang, ui_lang)
    featured_label, action, articles_label, groups_label, group_label, empty_label = ui_copy(rtl, _EDITORIAL_UI)
    if content is None:
        content = _CONTENT_COPY[sample_language]["fixture"]
    featured = content["featured"]
    articles = content["articles"]
    groups = [articles[start:start + 3] for start in range(0, len(articles), 3)]
    links, sections = [], []
    if len(groups) < 2:
        card_lang = content_lang
    for index, articles_group in enumerate(groups, 1):
        number = _local_number(index, ui_lang)
        label = f"{group_label} {number}"
        group_id = f"content-group-{index}"
        cards = "".join(
            f'<article class="content-card"{card_lang}><h3>{escape(article["title"])}</h3>'
            f'<p>{escape(article["description"])}</p></article>'
            for article in articles_group
        )
        if len(groups) > 1:
            links.append(f'<a href="#{group_id}">{label}</a>')
            sections.append(
                f'<section class="content-group" id="{group_id}" aria-label="{label}" tabindex="-1"{ui_lang_attr}>'
                f'<div class="content-grid">{cards}</div></section>'
            )
        else:
            sections.append(f'<div class="content-grid">{cards}</div>')
    navigation = (
        f'<nav class="content-group-links" aria-label="{groups_label}"{ui_lang_attr}>{"".join(links)}</nav>' if links else ""
    )
    results = "".join(sections) if sections else f'<p data-content-empty{ui_lang_attr}>{empty_label}</p>'
    return f'''<main class="content-specimen" data-preview-layout="content" lang="{language}" dir="{direction}">
  <header>
    <h1{content_lang}>{escape(content['title'])}</h1>
    <p{content_lang}>{escape(content['description'])}</p>
    <a class="content-cta" href="#content-articles"{ui_lang_attr}>{action}</a>
  </header>
  <article class="content-featured" aria-labelledby="content-featured-title">
    <p{ui_lang_attr}>{featured_label}</p>
    <h2 id="content-featured-title"{content_lang}>{escape(featured['title'])}</h2>
    <p{content_lang}>{escape(featured['description'])}</p>
  </article>
  <section class="content-index" aria-labelledby="content-articles">
    <h2 id="content-articles" tabindex="-1"{ui_lang_attr}>{articles_label}</h2>
    {navigation}{results}
  </section>
</main>'''
