"""Render responsive pricing cards from plan details and optional actions."""

from template_localized_value import localized_markup
from template_preset_locale import preset_copy, preset_ui_attributes
from template_preset_support import action_link, check_fields, text


CSS = """
.template-preset-pricing .pricing-plans {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 16rem), 1fr));
  gap: 1rem;
  margin-block: 0;
  padding: 0;
  list-style: none;
}
.template-preset-pricing .pricing-plan {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: .8rem;
  min-inline-size: 0;
  padding: clamp(1rem, 3vw, 1.5rem);
  border: 1px solid var(--ui-border);
  border-radius: var(--ui-panel-radius);
  background: var(--ui-surface);
  color: var(--ui-surface-text);
  overflow-wrap: anywhere;
}
.template-preset-pricing .pricing-plan-featured {
  border-color: var(--color-primary);
  box-shadow: inset 0 0 0 1px var(--color-primary);
}
.template-preset-pricing[data-preset-variant="featured"] .pricing-plan-featured {
  border-block-start-width: .25rem;
  box-shadow: none;
  background: var(--ui-muted);
  color: var(--ui-muted-text);
}
.template-preset-pricing .pricing-name,
.template-preset-pricing .pricing-description,
.template-preset-pricing .pricing-features {
  margin-block: 0;
}
.template-preset-pricing .pricing-badge {
  padding: var(--ui-space-1) var(--ui-space-2);
  border-radius: var(--ui-control-radius);
  background: var(--ui-action);
  color: var(--ui-action-text);
  font-size: .85em;
  font-weight: 700;
}
.template-preset-pricing .pricing-cost {
  display: flex;
  flex-wrap: wrap;
  align-items: baseline;
  column-gap: .35rem;
  row-gap: .15rem;
  margin-block: 0;
}
.template-preset-pricing .pricing-value {
  font-size: clamp(1.35rem, 6vw, 2.25rem);
  line-height: 1.1;
}
.template-preset-pricing .pricing-period-choices {
  display: grid;
  max-inline-size: 100%;
  font-variant-numeric: tabular-nums;
}
.template-preset-pricing .motion-period-value {
  display: flex;
  flex-wrap: wrap;
  align-items: baseline;
  column-gap: .35rem;
  grid-area: 1 / 1;
  opacity: 0;
  visibility: hidden;
}
.template-preset-pricing:not(:has(.pricing-period-tabs input:checked)) .motion-period-value:first-child,
.template-preset-pricing:has(input[value="0"]:checked) .motion-period-value[data-pricing-period="0"],
.template-preset-pricing:has(input[value="1"]:checked) .motion-period-value[data-pricing-period="1"],
.template-preset-pricing:has(input[value="2"]:checked) .motion-period-value[data-pricing-period="2"],
.template-preset-pricing:has(input[value="3"]:checked) .motion-period-value[data-pricing-period="3"] {
  visibility: visible;
  opacity: 1;
}
.pricing-period-tabs { min-inline-size: 0; margin-block-end: 1rem; }
.pricing-period-tabs label {
  display: inline-flex;
  align-items: center;
  min-block-size: 44px;
  margin-inline-end: 1rem;
  gap: .4rem;
  cursor: pointer;
}
.pricing-period-tabs input { accent-color: var(--ui-action); }
.template-preset-pricing .pricing-description {
  white-space: pre-wrap;
}
.template-preset-pricing .pricing-features {
  padding-inline-start: 1.2em;
}
.template-preset-pricing .pricing-features li + li {
  margin-block-start: .35rem;
}
.template-preset-pricing .pricing-action {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-block-size: 44px;
  min-inline-size: 44px;
  max-inline-size: 100%;
  box-sizing: border-box;
  margin-block-start: auto;
  padding: .55rem .85rem;
  border: 1px solid var(--color-border);
  border-radius: .55rem;
  color: var(--color-card-foreground);
  font-weight: 700;
  text-align: center;
  text-decoration: underline;
  text-underline-offset: .15em;
}
.template-preset-pricing .pricing-plan-featured .pricing-action {
  border-color: var(--color-primary);
  background: var(--color-primary);
  color: var(--color-on-primary);
}
.template-preset-pricing .pricing-action:focus-visible {
  outline: 3px solid var(--color-ring, currentColor);
  outline-offset: 2px;
}
"""


def _action(value, field, plan_name):
    check_fields(value, ("label", "url"), field=field)
    label = text(value["label"], f"{field}.label")
    url = action_link(value["url"], f"{field}.url")
    return (
        f'<a class="pricing-action" href="{url}" data-preset-action '
        f'aria-label="{label} ({plan_name})"><bdi>{label}</bdi></a>'
    )


def _price(value, field):
    return localized_markup(value, field, ("money",)) if isinstance(value, dict) else f'<bdi>{text(value, field)}</bdi>'


def _period(value, field):
    return f'<bdi class="pricing-period">{text(value, field)}</bdi>'


def _plan(plan, field, recommended, label_attributes, alternate_count):
    check_fields(
        plan,
        ("name", "price"),
        ("period", "description", "features", "featured", "action", "period_prices"),
        field,
    )
    name = text(plan["name"], f"{field}.name")
    price = _price(plan["price"], f"{field}.price")
    featured = plan.get("featured", False)
    if not isinstance(featured, bool):
        raise ValueError(f"{field}.featured must be a boolean.")

    classes = "pricing-plan pricing-plan-featured" if featured else "pricing-plan"
    badge = f'<span class="pricing-badge"{label_attributes}>{recommended}</span>' if featured else ""
    period = ""
    if "period" in plan:
        period = _period(plan["period"], f"{field}.period")
    base_price = f'<strong class="pricing-value">{price}</strong>{period}'
    alternates = plan.get("period_prices", [])
    if not isinstance(alternates, list) or len(alternates) != alternate_count:
        raise ValueError(f"{field}.period_prices must include one price for each alternative billing period.")
    costs = f'<p class="pricing-cost">{base_price}</p>'
    if alternates:
        values = [base_price]
        for index, rate in enumerate(alternates):
            location = f"{field}.period_prices[{index}]"
            check_fields(rate, ("price",), ("period",), location)
            copy = _price(rate["price"], location + ".price")
            unit = _period(rate["period"], location + ".period") if "period" in rate else ""
            values.append(f'<strong class="pricing-value">{copy}</strong>{unit}')
        alternatives = "".join(
            f'<span class="motion-period-value" data-pricing-period="{index}">{value}</span>'
            for index, value in enumerate(values)
        )
        costs = f'<p class="pricing-cost pricing-period-choices">{alternatives}</p>'
    description = ""
    if "description" in plan:
        value = text(plan["description"], f"{field}.description")
        description = f'<p class="pricing-description">{value}</p>'

    features = plan.get("features", [])
    if not isinstance(features, list):
        raise ValueError(f"{field}.features must be a list.")
    items = "".join(
        f'<li>{text(feature, f"{field}.features[{index}]")}</li>'
        for index, feature in enumerate(features)
    )
    feature_list = f'<ul class="pricing-features">{items}</ul>' if items else ""
    action = _action(plan["action"], f"{field}.action", name) if "action" in plan else ""
    return (
        f'<li class="{classes}"><h3 class="pricing-name"><bdi>{name}</bdi></h3>{badge}'
        f'{costs}'
        f'{description}{feature_list}{action}</li>'
    )


def render(data, section_id, rtl):
    """Render self-contained offers without inventing actions or terms."""
    check_fields(data, ("plans",), ("billing_periods",), field="Pricing")
    plans = data["plans"]
    if not isinstance(plans, list) or not plans:
        raise ValueError("Pricing.plans must be a nonempty list.")

    recommended = preset_copy(rtl, "recommended", "Recommended", "پیشنهادی")
    label_attributes = preset_ui_attributes(rtl)
    alternate_count = 0
    controls = ""
    if "billing_periods" in data:
        billing = data["billing_periods"]
        check_fields(billing, ("label", "options"), field="Pricing.billing_periods")
        periods = billing["options"]
        if not isinstance(periods, list) or not 2 <= len(periods) <= 4:
            raise ValueError("Pricing.billing_periods.options needs between two and four labels.")
        alternate_count = len(periods) - 1
        label = text(billing["label"], "Pricing.billing_periods.label")
        options = []
        for index, value in enumerate(periods):
            copy = text(value, f"Pricing.billing_periods.options[{index}]")
            checked = " checked" if index == 0 else ""
            options.append(
                f'<label><input type="radio" name="period-{section_id}" value="{index}"{checked}> {copy}</label>'
            )
        controls = f'<fieldset class="pricing-period-tabs"><legend>{label}</legend>{"".join(options)}</fieldset>'
    cards = "".join(_plan(plan, f"Pricing.plans[{index}]", recommended, label_attributes, alternate_count)
                    for index, plan in enumerate(plans))
    return f'{controls}<ul class="pricing-plans" role="list">{cards}</ul>'
