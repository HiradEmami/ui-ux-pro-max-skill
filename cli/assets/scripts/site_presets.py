"""Ready-to-render multi-page compositions from the page template catalog."""

from render_page import page_example
from site_layout import LAYOUT_DEFAULTS
from template_locale import resolve_locale


OPERATIONS_DASHBOARD = "operations-dashboard"
_OPERATIONS_PAGES = {
    "dashboard": ("overview", "Overview", "نمای کلی"),
    "dev-report-owner-weekly": ("weekly-report", "Weekly report", "گزارش هفتگی"),
    "delivery-risk-register": ("risks", "Risk register", "فهرست ریسک‌ها"),
    "delivery-dependency-board": ("dependencies", "Dependency board", "تابلوی وابستگی‌ها"),
    "delivery-receipt": ("deliveries", "Delivery handoff", "تحویل‌ها"),
    "finance-budget-review": ("costs", "Costs", "هزینه‌ها"),
}


def site_preset_catalog():
    return [{
        "key": OPERATIONS_DASHBOARD,
        "title": "Operations dashboard",
        "title_fa": "داشبورد عملیات",
        "description": "Review progress, risks, dependencies, deliveries and costs in one workspace.",
        "description_fa": "وضعیت کار، ریسک‌ها، وابستگی‌ها، تحویل‌ها و هزینه‌ها را در یک فضای کاری مرور کنید.",
        "templates": list(_OPERATIONS_PAGES),
    }]


def _section(kind, title, *rows):
    return {"kind": kind, "title": title, "rows": [list(row) for row in rows]}


def _data(field):
    return {"$data": f"delivery.{field}"}


def _costs(fa):
    shared = {
        "budget": "۲۰٬۰۰۰ دلار" if fa else "$20,000",
        "actual": "۱۲٬۴۰۰ دلار" if fa else "$12,400",
        "forecast": "۱۸٬۶۰۰ دلار" if fa else "$18,600",
    }
    budget = {"$data": "costs.budget"}
    actual = {"$data": "costs.actual"}
    forecast = {"$data": "costs.forecast"}
    if fa:
        content = {
            "description": "بودجهٔ مصوب، هزینهٔ ثبت‌شده و پیش‌بینی پایان دوره را مرور کنید.",
            "action": "مرور ردیف‌های هزینه",
            "sections": [
                _section("stats", "وضعیت بودجه", (budget, "بودجهٔ مصوب"), (actual, "هزینهٔ ثبت‌شده"),
                         (forecast, "پیش‌بینی پایان دوره")),
                _section("table", "هزینه به تفکیک حوزه", ("حوزه", "بودجه", "هزینهٔ ثبت‌شده"),
                         ("زیرساخت", "۳٬۵۰۰ دلار", "۳٬۱۰۰ دلار"),
                         ("آزمون", "۶٬۰۰۰ دلار", "۳٬۴۰۰ دلار"),
                         ("ابزار و دسترسی", "۱۰٬۵۰۰ دلار", "۵٬۹۰۰ دلار")),
                _section("list", "بررسی بعدی", ("زیرساخت", "صورتحساب آزمون بار را با برآورد تطبیق دهید.")),
            ],
        }
    else:
        content = {
            "description": "Review the approved budget, recorded spend and end-of-period forecast.",
            "action": "Review cost lines",
            "sections": [
                _section("stats", "Budget position", (budget, "Approved budget"), (actual, "Recorded spend"),
                         (forecast, "End-of-period forecast")),
                _section("table", "Spend by area", ("Area", "Budget", "Recorded spend"),
                         ("Infrastructure", "$3,500", "$3,100"), ("Testing", "$6,000", "$3,400"),
                         ("Tools and access", "$10,500", "$5,900")),
                _section("list", "Next review", ("Infrastructure", "Reconcile the load-test invoice.")),
            ],
        }
    return shared, content


def _overview(fa, *, include_risks):
    overview = {
        "description": "وضعیت انتشار و کارهای در انتظار تصمیم را مرور کنید."
        if fa else "See release progress and work waiting for a decision.",
        "action": "مرور گزارش" if fa else "Review reports",
        "metrics": [
            {"label": "آمادهٔ تحویل" if fa else "Ready to deliver", "value": 5},
            {"label": "ریسک باز" if fa else "Open risks", "value": 2},
            {"label": "وابستگی معطل" if fa else "Waiting dependencies", "value": 1},
        ],
        "reports_title": "فعالیت اخیر" if fa else "Recent activity",
        "reports": [{"name": _data("name"), "owner": _data("owner"), "status": _data("status")}],
    }
    if include_risks:
        overview["attention"] = [{
            "title": "کندی خروجی در اوج مصرف" if fa else "Slow export at peak use",
            "status": "اثر زیاد" if fa else "High impact",
            "detail": "پیش از انتشار، آزمون بار را اجرا کنید." if fa else "Run the load rehearsal before release.",
            "url": "../risks/index.html",
        }]
    return overview


def _details(template, fa):
    if fa:
        return _persian_details(template)
    return _english_details(template)


def _english_details(template):
    if template == "dev-report-owner-weekly":
        return "Review the decision needed this week and the evidence behind it.", "Read the decision", [
            _section("callout", "Decision for the product owner",
                     ("Export failure copy", "Approve the retry message before release.")),
            _section("table", "Verified this week", ("Change", "Status", "Evidence"),
                     ("CSV export", "Ready", "Keyboard and mobile walkthrough"),
                     ("Retry message", "Awaiting approval", "Reviewed error screens")),
            _section("timeline", "Next checkpoint", (_data("deadline"), _data("name"), _data("owner"))),
        ]
    if template == "delivery-risk-register":
        return "Review the open risks and the next check for each one.", "Review open risks", [
            _section("table", "Open risks", ("Risk", "Likelihood", "Impact", "Owner", "Next check"),
                     ("Slow export at peak use", "Likely", "High", _data("owner"), "Load rehearsal"),
                     ("Missing example data", "Possible", "Medium", "Data team", _data("deadline"))),
            _section("facts", "Scope", ("Delivery", _data("name")), ("Status", _data("status"))),
        ]
    if template == "delivery-dependency-board":
        return "See which inputs are needed, who provides them, and when.", "Review dependencies", [
            _section("table", "Inputs", ("Dependency", "Provider", "Needed by", "State"),
                     ("Export schema sample", "Data team", _data("deadline"), "Waiting"),
                     ("Retry message", "Content team", "Wednesday", "Ready for review")),
            _section("steps", "Acceptance", ("Check the sample", "Run it through the CSV export."),
                     ("Record the result", "Add the evidence to the handoff.")),
        ]
    return "See what is ready to hand over and which follow-up stays open.", "Review handoff", [
        _section("facts", "Handoff summary", ("Delivery", _data("name")), ("Owner", _data("owner")),
                 ("Status", _data("status")), ("Next review", _data("deadline"))),
        _section("table", "Deliverables", ("Item", "Evidence", "Disposition"),
                 ("CSV export", "Reviewed walkthrough", "Ready"),
                 ("Retry message", "Snapshots of error states", "Awaiting approval")),
    ]


def _persian_details(template):
    if template == "dev-report-owner-weekly":
        return "تصمیم این هفته و شواهد مربوط به آن را مرور کنید.", "خواندن تصمیم", [
            _section("callout", "تصمیم صاحب محصول",
                     ("پیام خطای خروجی", "متن تلاش مجدد را پیش از انتشار تأیید کنید.")),
            _section("table", "بررسی‌های این هفته", ("تغییر", "وضعیت", "شواهد"),
                     ("خروجی CSV", "آماده", "بازبینی با کیبورد و موبایل"),
                     ("پیام تلاش مجدد", "در انتظار تأیید", "نماهای بررسی‌شدهٔ خطا")),
            _section("timeline", "بررسی بعدی", (_data("deadline"), _data("name"), _data("owner"))),
        ]
    if template == "delivery-risk-register":
        return "ریسک‌های باز و اقدام بعدی برای هر کدام را مرور کنید.", "مرور ریسک‌ها", [
            _section("table", "ریسک‌های باز", ("ریسک", "احتمال", "اثر", "مسئول", "بررسی بعدی"),
                     ("کندی خروجی در اوج مصرف", "زیاد", "زیاد", _data("owner"), "آزمون بار"),
                     ("کمبود دادهٔ نمونه", "متوسط", "متوسط", "تیم داده", _data("deadline"))),
            _section("facts", "دامنه", ("تحویل", _data("name")), ("وضعیت", _data("status"))),
        ]
    if template == "delivery-dependency-board":
        return "ورودی‌های لازم، تأمین‌کننده و موعد هر مورد را ببینید.", "مرور وابستگی‌ها", [
            _section("table", "ورودی‌های موردنیاز", ("وابستگی", "تأمین‌کننده", "موعد", "وضعیت"),
                     ("نمونهٔ ساختار داده", "تیم داده", _data("deadline"), "در انتظار"),
                     ("پیام تلاش مجدد", "تیم محتوا", "چهارشنبه", "آمادهٔ مرور")),
            _section("steps", "پذیرش ورودی", ("آزمون نمونه", "نمونه را از مسیر خروجی CSV اجرا کنید."),
                     ("ثبت نتیجه", "شواهد را به پروندهٔ تحویل اضافه کنید.")),
        ]
    return "اقلام آمادهٔ تحویل و موارد باز را یک‌جا مرور کنید.", "مرور تحویل", [
        _section("facts", "خلاصهٔ تحویل", ("تحویل", _data("name")), ("مسئول", _data("owner")),
                 ("وضعیت", _data("status")), ("بررسی بعدی", _data("deadline"))),
        _section("table", "اقلام تحویل", ("قلم", "شواهد", "وضعیت"),
                 ("خروجی CSV", "بازبینی مسیر", "آماده"),
                 ("پیام تلاش مجدد", "نماهای حالت خطا", "در انتظار تأیید")),
    ]


def site_preset_options(key, *, language=None, templates=None):
    """Return fresh site options with distinct pages and a shared delivery record."""
    if key != OPERATIONS_DASHBOARD:
        raise ValueError("Choose a site preset from the catalog.")
    fa = resolve_locale(language).language.split("-", 1)[0] == "fa"
    shared = {"name": "انتشار خروجی CSV", "owner": "تیم گزارش", "status": "در حال بررسی",
              "deadline": "پنج‌شنبه ساعت ۱۴"} if fa else {
                  "name": "CSV export release", "owner": "Reporting team", "status": "In review",
                  "deadline": "Thursday at 14:00",
              }
    pages = []
    data = {"delivery": shared}
    selected = tuple(_OPERATIONS_PAGES if templates is None else templates)
    for template in selected:
        if template not in _OPERATIONS_PAGES:
            pages.append({"template": template, "slug": template, "content": page_example(template)})
            continue
        slug, en, persian = _OPERATIONS_PAGES[template]
        title = persian if fa else en
        if template == "dashboard":
            content = {"title": title, **_overview(fa, include_risks="delivery-risk-register" in selected)}
        elif template == "finance-budget-review":
            data["costs"], content = _costs(fa)
            content["title"] = title
        else:
            description, action, sections = _details(template, fa)
            content = {"title": title, "description": description, "action": action, "sections": sections}
        page = {"template": template, "slug": slug, "content": content}
        if template == "dev-report-owner-weekly":
            page["presentation"] = {"width": "reading"}
        elif template == "delivery-receipt":
            page["presentation"] = {"width": "standard"}
        pages.append(page)
    return {
        "pages": pages,
        "layout": {**LAYOUT_DEFAULTS, "left_panel": "collapsible"},
        "presentation": {"width": "wide", "density": "comfortable"},
        "themes": {"default": "system"},
        "data": data,
    }
