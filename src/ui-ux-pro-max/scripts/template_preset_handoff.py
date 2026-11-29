"""Render a reusable review request and its verification evidence."""

from template_locale import ui_copy
from template_preset_locale import preset_ui_attributes
from template_preset_navigation_support import navigation_href
from template_preset_support import check_fields, text


CSS = """
.template-preset-handoff .handoff-facts {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 12rem), 1fr));
  gap: var(--ui-space-2);
  margin: 0;
}
.template-preset-handoff .handoff-facts > div,
.template-preset-handoff .handoff-verification li {
  padding: var(--ui-space-2) var(--ui-space-3);
  border: 1px solid var(--ui-border);
  border-radius: var(--ui-control-radius);
}
.template-preset-handoff dt { color: var(--ui-muted-text); }
.template-preset-handoff dd { margin: 0; font-weight: 650; }
.template-preset-handoff .handoff-decision {
  margin-block-start: var(--ui-space-3);
  padding: var(--ui-space-3);
  border-inline-start: 3px solid var(--ui-action);
  background: var(--ui-muted);
  color: var(--ui-muted-text);
}
.template-preset-handoff .handoff-decision p { margin: 0; }
.template-preset-handoff :is(.handoff-verification, .handoff-artifacts) { margin-block-start: var(--ui-space-4); }
.template-preset-handoff .handoff-verification ul {
  display: grid;
  gap: var(--ui-space-2);
  margin: 0;
  padding: 0;
  list-style: none;
}
.template-preset-handoff .handoff-check {
  display: flex;
  flex-wrap: wrap;
  align-items: baseline;
  justify-content: space-between;
  gap: var(--ui-space-2);
}
.template-preset-handoff .handoff-result {
  padding: .1rem .4rem;
  border: 1px solid var(--ui-border);
  border-radius: var(--ui-control-radius);
}
.template-preset-handoff .handoff-artifacts ul { margin: 0; padding-inline-start: 1.3rem; }
.template-preset-handoff a {
  display: inline-flex;
  align-items: center;
  min-block-size: 44px;
  max-inline-size: 100%;
  text-underline-offset: .2em;
}
"""


_LABELS = {
    False: ("Owner", "Status", "Dependency", "Decision requested", "Verification", "Artifacts"),
    True: ("مسئول", "وضعیت", "وابستگی", "درخواست تصمیم", "راستی‌آزمایی", "مستندات تحویل"),
    "ar": ("المسؤول", "الحالة", "الاعتماد", "القرار المطلوب", "التحقق", "مستندات التسليم"),
    "he": ("אחריות", "מצב", "תלות", "החלטה נדרשת", "אימות", "תוצרי מסירה"),
    "zh": ("负责人", "状态", "依赖项", "待定事项", "验证", "交付物"),
    "ja": ("担当者", "状態", "依存項目", "判断のお願い", "検証", "成果物"),
    "hi": ("ज़िम्मेदार व्यक्ति", "स्थिति", "निर्भरता", "अपेक्षित निर्णय", "सत्यापन", "सुपुर्दगी सामग्री"),
    "de": ("Verantwortlich", "Status", "Abhängigkeit", "Erbetene Entscheidung", "Überprüfung", "Lieferartefakte"),
    "es": ("Responsable", "Estado", "Dependencia", "Decisión solicitada", "Verificación", "Entregables"),
    "fr": ("Responsable", "État", "Dépendance", "Décision attendue", "Vérification", "Livrables"),
}


def _items(value, field):
    if not isinstance(value, list):
        raise ValueError(f"{field} must be an array.")
    return enumerate(value)


def _evidence_link(item, field):
    check_fields(item, ("label", "url"), field=field)
    label = text(item["label"], f"{field}.label")
    href = navigation_href(item["url"], f"{field}.url")
    return f'<a {href}><bdi>{label}</bdi></a>'


def _verification_rows(items):
    rows = []
    for index, item in _items(items, "Handoff.verification"):
        field = f"Handoff.verification[{index}]"
        check_fields(item, ("label", "result"), ("evidence",), field)
        label = text(item["label"], f"{field}.label")
        result = text(item["result"], f"{field}.result")
        link = _evidence_link(item["evidence"], f"{field}.evidence") if "evidence" in item else ""
        rows.append(f'<li><div class="handoff-check"><strong><bdi>{label}</bdi></strong>'
                    f'<span class="handoff-result"><bdi>{result}</bdi></span></div>{link}</li>')
    return "".join(rows)


def render(data, section_id, rtl):
    """Keep the review decision, current state, and supporting links together."""
    check_fields(data, ("owner", "status", "decision_request"),
                 ("dependency", "objective", "verification", "artifacts"), "Handoff")
    owner, status, dependency, decision, verification, artifacts = ui_copy(rtl, _LABELS)
    attrs = preset_ui_attributes(rtl)
    facts = "".join(f'<div><dt{attrs}>{label}</dt><dd><bdi>{text(data[field], f"Handoff.{field}")}</bdi></dd></div>'
                    for field, label in (("owner", owner), ("status", status), ("dependency", dependency)) if field in data)
    objective = f'<p dir="auto">{text(data["objective"], "Handoff.objective")}</p>' if "objective" in data else ""
    request = text(data["decision_request"], "Handoff.decision_request")
    checks = _verification_rows(data.get("verification", []))
    resources = "".join(f'<li>{_evidence_link(item, f"Handoff.artifacts[{index}]")}</li>'
                        for index, item in _items(data.get("artifacts", []), "Handoff.artifacts"))
    review = f'<div class="handoff-verification"><h3{attrs}>{verification}</h3><ul>{checks}</ul></div>' if checks else ""
    links = f'<div class="handoff-artifacts"><h3{attrs}>{artifacts}</h3><ul>{resources}</ul></div>' if resources else ""
    return (f'{objective}<dl class="handoff-facts">{facts}</dl>'
            f'<div class="handoff-decision"><h3{attrs}>{decision}</h3><p dir="auto">{request}</p></div>'
            f'{review}{links}')
