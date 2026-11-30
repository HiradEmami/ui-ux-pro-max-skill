"""Render independently expandable questions with native HTML disclosure."""

from template_preset_support import check_fields, text


CSS = """
.template-preset-faq .faq-item {
  min-inline-size: 0;
  --faq-padding: clamp(.75rem, 3vw, 1.25rem);
  border: 1px solid var(--ui-border);
  border-radius: var(--ui-control-radius);
  overflow-wrap: anywhere;
}
.template-preset-faq .faq-item + .faq-item {
  margin-block-start: .625rem;
}
.template-preset-faq .faq-item[open] {
  border-color: var(--ui-action);
}
.template-preset-faq .faq-question {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: .75rem;
  min-block-size: 44px;
  box-sizing: border-box;
  padding: .65rem var(--faq-padding);
  border-radius: inherit;
  list-style: none;
  color: var(--color-card-foreground);
  font-weight: 700;
  cursor: pointer;
}
.template-preset-faq .faq-question::-webkit-details-marker {
  display: none;
}
.template-preset-faq .faq-item[open] > .faq-question {
  border-end-start-radius: 0;
  border-end-end-radius: 0;
  background: var(--ui-muted);
  color: var(--ui-muted-text);
}
.template-preset-faq .faq-indicator {
  box-sizing: border-box;
  flex: 0 0 .55rem;
  block-size: .55rem;
  margin-inline: .15rem;
  border-right: 2px solid currentColor;
  border-bottom: 2px solid currentColor;
  rotate: 45deg;
}
.template-preset-faq .faq-item[open] .faq-indicator {
  rotate: 225deg;
}
.template-preset-faq .faq-question:focus-visible {
  outline: 3px solid var(--ui-focus, currentColor);
  outline-offset: -3px;
}
.template-preset-faq .faq-answer {
  margin: 0;
  padding: .625rem var(--faq-padding) 1rem;
  border-block-start: 1px solid var(--color-border);
  color: var(--color-card-foreground);
  white-space: pre-wrap;
}
"""


def render(data, section_id, rtl):
    """Render questions in their authored order with no runtime dependency."""
    check_fields(data, ("items",), field="FAQ")
    items = data["items"]
    if not isinstance(items, list) or not items:
        raise ValueError("FAQ.items must be a nonempty array.")

    disclosures = []
    for index, item in enumerate(items):
        field = f"FAQ.items[{index}]"
        check_fields(item, ("question", "answer"), field=field)
        question = text(item["question"], f"{field}.question")
        answer = text(item["answer"], f"{field}.answer")
        disclosures.append(
            '<details class="faq-item"><summary class="faq-question">'
            f'<span>{question}</span><span class="faq-indicator" aria-hidden="true"></span>'
            f'</summary><p class="faq-answer">{answer}</p></details>'
        )

    return "".join(disclosures)
