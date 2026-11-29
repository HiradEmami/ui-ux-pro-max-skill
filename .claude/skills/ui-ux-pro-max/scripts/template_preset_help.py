"""Render navigable help topics and an optional glossary."""

from template_locale import language_tag
from template_preset_locale import preset_copy, preset_ui_attributes
from template_preset_support import check_fields, text


CSS = """
.template-preset-help .help-intro,
.template-preset-help .help-copy {
  max-inline-size: 68ch;
  white-space: pre-wrap;
}
.template-preset-help .help-index {
  padding: .625rem;
  border: 1px solid var(--color-border);
  border-radius: .625rem;
}
.template-preset-help .help-index ul {
  display: flex;
  flex-wrap: wrap;
  gap: .25rem;
  margin: 0;
  padding: 0;
  list-style: none;
}
.template-preset-help .help-index li {
  max-inline-size: 100%;
  min-inline-size: 0;
}
.template-preset-help .help-index a {
  display: inline-flex;
  align-items: center;
  box-sizing: border-box;
  min-block-size: 44px;
  padding: .5rem .75rem;
  color: var(--color-card-foreground);
  text-underline-offset: .2em;
}
.template-preset-help :is(.help-topic, .help-glossary) {
  padding-block: .875rem;
  scroll-margin-block-start: 4rem;
}
.template-preset-help :is(.help-topic, .help-glossary):focus {
  outline: 3px solid var(--color-ring, currentColor);
  outline-offset: 2px;
}
.template-preset-help .help-topic + .help-topic,
.template-preset-help .help-glossary {
  border-block-start: 1px solid var(--color-border);
}
.template-preset-help :is(.help-topic, .help-glossary) h3 {
  margin-block: 0 .375rem;
}
.template-preset-help .help-copy,
.template-preset-help .help-glossary dl {
  margin-block: 0;
}
.template-preset-help .help-term + .help-term {
  margin-block-start: .75rem;
}
.template-preset-help .help-term dt {
  font-weight: 700;
}
.template-preset-help .help-term dd {
  margin: 0;
}
.motion-help-disclosure { margin-block: .65rem; }
.motion-help-disclosure summary { cursor: pointer; min-block-size: 44px; align-content: center; }
.motion-help-disclosure[open] p { margin-block: .2rem .65rem; }
"""


def render(data, section_id, rtl):
    """Keep help content readable and its topic links usable without JavaScript."""
    check_fields(data, ("topics",), ("intro", "glossary", "collapsible_glossary"), field="Help")
    topics = data["topics"]
    glossary = data.get("glossary", [])
    if not isinstance(topics, list) or not topics:
        raise ValueError("Help.topics must be a nonempty array.")
    if not isinstance(glossary, list):
        raise ValueError("Help.glossary must be an array.")
    collapsible = data.get("collapsible_glossary", False)
    if type(collapsible) is not bool:
        raise ValueError("Help.collapsible_glossary must be a boolean.")

    prefix = f"preset-help-{text(section_id, 'Help.section_id')}"
    index_label, glossary_label = preset_copy(rtl, "help", ("In this guide", "Glossary"),
                                               ("در این راهنما", "واژه‌نامه"))
    label_attributes = preset_ui_attributes(rtl)
    author_attributes = f' lang="{language_tag(rtl)}"' if label_attributes else ""
    links = []
    articles = []
    for index, item in enumerate(topics):
        field = f"Help.topics[{index}]"
        check_fields(item, ("title", "body"), ("tip",), field)
        title = text(item["title"], f"{field}.title")
        body = text(item["body"], f"{field}.body")
        target = f"{prefix}-topic-{index + 1}"
        links.append(f'<li><a href="#{target}"{author_attributes}>{title}</a></li>')
        tip = ""
        if "tip" in item:
            check_fields(item["tip"], ("label", "text"), field=f"{field}.tip")
            tip_label = text(item["tip"]["label"], f"{field}.tip.label")
            tip_body = text(item["tip"]["text"], f"{field}.tip.text")
            tip = f'<details class="motion-help-disclosure"><summary>{tip_label}</summary><p>{tip_body}</p></details>'
        articles.append(
            f'<article class="help-topic" id="{target}" tabindex="-1" aria-labelledby="{target}-heading">'
            f'<h3 id="{target}-heading">{title}</h3><p class="help-copy">{body}</p>{tip}</article>'
        )

    glossary_markup = ""
    if glossary:
        terms = []
        for index, item in enumerate(glossary):
            field = f"Help.glossary[{index}]"
            check_fields(item, ("term", "definition"), field=field)
            term = text(item["term"], f"{field}.term")
            definition = text(item["definition"], f"{field}.definition")
            if collapsible:
                terms.append(f'<details class="help-term motion-help-disclosure"><summary><dfn>{term}</dfn></summary>'
                             f'<p class="help-copy">{definition}</p></details>')
            else:
                terms.append(f'<div class="help-term"><dt>{term}</dt><dd class="help-copy">{definition}</dd></div>')
        target = f"{prefix}-glossary"
        links.append(f'<li><a href="#{target}"{label_attributes}>{glossary_label}</a></li>')
        group = "div" if collapsible else "dl"
        glossary_markup = (
            f'<div class="help-glossary" id="{target}" role="region" tabindex="-1" '
            f'aria-labelledby="{target}-heading"><h3 id="{target}-heading"{label_attributes}>{glossary_label}</h3>'
            f'<{group}>{"".join(terms)}</{group}></div>'
        )

    intro_markup = f'<p class="help-intro">{text(data["intro"], "Help.intro")}</p>' if "intro" in data else ""
    navigation = (
        f'<nav class="help-index" aria-label="{index_label}"{label_attributes}><ul>{"".join(links)}</ul></nav>'
        if len(links) > 1 else ""
    )
    return f'{intro_markup}{navigation}{"".join(articles)}{glossary_markup}'
