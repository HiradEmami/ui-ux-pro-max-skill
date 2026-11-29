"""Purpose-built commerce, account and reservation page compositions."""

from html import escape

from template_redesign_commerce_style import CSS


class Page:
    """Place prepared semantic sections once and retain all additional sections."""

    def __init__(self, title, description, action, sections, navigation, action_href):
        self.title = title
        self.description = description
        self.action = action
        self.sections = list(sections)
        self.first = self.sections[0]
        self.navigation = navigation
        self.action_href = action_href

    def take(self, kind):
        for index, section in enumerate(self.sections):
            if section[0].kind == kind:
                return self.sections.pop(index)
        return None

    def controls_for(self, section):
        if not section:
            return ""
        target = f'<form data-collection-controls aria-controls="{section[1]}"'
        controls = [
            item for item in self.sections
            if item[0].kind == "preset-collection-controls" and target in item[2]
        ]
        for item in controls:
            self.sections.remove(item)
        return "".join(item[2] for item in controls)

    def action_link(self, target=None, *, secondary=False):
        href = self.action_href or f'href="#{(target or self.first)[1]}"'
        treatment = ' data-action-kind="secondary"' if secondary else ""
        return f'<a class="catalog-button"{treatment} {href}>{self.action}</a>'

    def heading(self, target=None, *, link=True, secondary=False):
        action = self.action_link(target, secondary=secondary) if link else ""
        return (
            f'<header class="commerce-heading"><h1>{self.title}</h1>'
            f'<p>{self.description}</p>{action}</header>'
        )

    def remaining(self):
        return "".join(section[2] for section in self.sections)


def _markup(section):
    return section[2] if section else ""


def _region(name, *content):
    markup = "".join(content)
    return f'<div class="commerce-{name}">{markup}</div>' if markup else ""


def _storefront(page):
    products = page.take("products")
    selection = _region("store-products", page.controls_for(products), _markup(products))
    stage = _region("storefront", page.heading(products), selection)
    return page.navigation + stage + _region("extras", page.remaining())


def _product(page):
    gallery = page.take("gallery")
    specs = page.take("facts")
    # Keep the summary first for reading and tab order. The gallery fills the
    # adjacent space at widths that can support image inspection beside it.
    summary = (
        '<div class="discovery-product-summary">'
        + page.heading(gallery) + _markup(specs) + '</div>'
    )
    stage = _region("product-stage", summary, _markup(gallery))
    return page.navigation + stage + _region("extras", page.remaining())


def _collections(page):
    products = page.take("products")
    workflows = page.take("cards")
    return (
        _region("collection-heading", page.heading(workflows or products), page.navigation)
        + page.controls_for(products) + _region("collection-spread", _markup(products))
        + _region("collection-guide", _markup(workflows), page.remaining())
    )


def _cart(page):
    items = page.take("table")
    total = page.take("order")
    return (
        page.heading(items, secondary=True)
        + _region("cart-review", _markup(items), _markup(total))
        + page.navigation + _region("extras", page.remaining())
    )


def _checkout(page):
    progress = page.take("steps")
    form = page.take("form")
    order = page.take("order")
    summary_link = ""
    if order:
        label = escape(order[0].title)
        summary_link = f'<a class="checkout-summary-link" href="#{order[1]}">{label}</a>'
    heading = _region("checkout-heading", page.heading(form, secondary=True), summary_link)
    progress_markup = _markup(progress).replace('<li>', '<li aria-current="step">', 1)
    return (
        heading + _region("checkout-progress", progress_markup)
        + _region("checkout-grid", _markup(form), _markup(order))
        + page.navigation + _region("extras", page.remaining())
    )


def _order_status(page):
    itinerary = page.take("timeline")
    details = page.take("facts")
    return (
        _region("tracking-cover", page.heading(itinerary), _markup(details))
        + _region("tracking-log", _markup(itinerary), page.remaining())
        + page.navigation
    )


def _returns(page):
    steps = page.take("steps")
    form = page.take("form")
    return (
        _region("return-guide", page.heading(steps), _markup(steps))
        + _region("return-desk", _markup(form), _region("return-help", page.remaining(), page.navigation))
    )


def _signin(page):
    form = page.take("form")
    return (
        _region("signin", page.heading(form, secondary=True), _markup(form))
        + _region("signin-help", page.remaining(), page.navigation)
    )


def _signup(page):
    form = page.take("form")
    benefits = page.take("cards")
    steps = page.take("steps")
    introduction = _region("signup-intro", page.heading(form, secondary=True), _markup(benefits))
    return (
        _region("signup-spread", introduction, _markup(form))
        + _region("signup-next", _markup(steps), page.remaining()) + page.navigation
    )


def _recovery(page):
    form = page.take("form")
    steps = page.take("steps")
    return (
        _region("recovery-start", page.heading(steps, secondary=True), _markup(form))
        + _region("recovery-guide", _markup(steps), page.remaining()) + page.navigation
    )


def _settings(page):
    form = page.take("form")
    categories = page.take("navigation")
    membership = page.take("facts")
    rail = _region("settings-rail", page.navigation, _markup(categories), _markup(membership))
    content = _region("settings-content", page.heading(form), _markup(form), page.remaining())
    return _region("settings-grid", content, rail)


def _invite(page):
    form = page.take("form")
    access = page.take("table")
    roles = page.take("list")
    return (
        page.heading(form) + _region("access-table", _markup(access))
        + _region("invitation-desk", _markup(form), _markup(roles))
        + _region("extras", page.remaining()) + page.navigation
    )


def _workshop(page):
    form = page.take("form")
    facts = page.take("facts")
    ticket = _region("ticket", page.heading(form, secondary=True), _markup(facts))
    return _region("workshop-desk", ticket, _markup(form)) + _region("extras", page.remaining()) + page.navigation


def _waitlist(page):
    form = page.take("form")
    notice = page.take("callout")
    return (
        _region("waitlist-header", page.heading(form, secondary=True), _markup(notice))
        + _region("waitlist-form", _markup(form))
        + _region("waiting-options", page.remaining()) + page.navigation
    )


def _stay(page):
    form = page.take("form")
    price = page.take("order")
    arrival = page.take("facts")
    estimate = _region("stay-estimate", _markup(price), _markup(arrival))
    return (
        _region("stay-heading", page.heading(form), page.navigation)
        + _region("stay-desk", _markup(form), estimate) + _region("extras", page.remaining())
    )


def _donation(page):
    form = page.take("form")
    impact = page.take("callout")
    allocation = page.take("order")
    appeal = _region("donation-appeal", page.heading(form), _markup(impact))
    return (
        _region("donation-top", appeal, _markup(form))
        + _region("donation-account", _markup(allocation), page.remaining()) + page.navigation
    )


def _membership(page):
    pricing = page.take("pricing")
    form = page.take("form")
    quote = page.take("quote")
    return (
        _region("membership-heading", page.heading(pricing or form))
        + _region("membership-plans", _markup(pricing))
        + _region("membership-contact", _markup(form), _markup(quote))
        + _region("extras", page.remaining()) + page.navigation
    )


def _orientation(page):
    form = page.take("form")
    timeline = page.take("timeline")
    return (
        _region("orientation-top", page.heading(form), _markup(timeline))
        + _region("orientation-desk", _markup(form), _region("orientation-note", page.remaining()))
        + page.navigation
    )


def _viewing(page):
    form = page.take("form")
    facts = page.take("facts")
    flow = page.take("timeline")
    return (
        _region("property-brief", page.heading(form, secondary=True), _markup(facts))
        + _region("viewing-appointment", _markup(form), _markup(flow))
        + _region("extras", page.remaining()) + page.navigation
    )


def _archive(page):
    slots = page.take("table")
    rules = page.take("facts")
    prep = page.take("steps")
    form = page.take("form")
    reading = _region("reading-column", _markup(rules), _markup(prep))
    return (
        page.heading(slots, secondary=True) + page.navigation
        + _region("reading-spread", _markup(slots), reading)
        + _region("archive-desk", _markup(form), page.remaining())
    )


def _permit(page):
    requirements = page.take("steps")
    form = page.take("form")
    estimate = page.take("order")
    return (
        _region("permit-heading", page.heading(requirements, secondary=True))
        + _region("permit-preflight", _markup(requirements), _markup(estimate))
        + _region("permit-desk", _markup(form), page.remaining()) + page.navigation
    )


def _library(page):
    facts = page.take("facts")
    steps = page.take("steps")
    services = page.take("cards")
    return (
        _region("library-cover", page.heading(facts), _markup(facts))
        + _region("library-guide", _markup(steps), _markup(services))
        + _region("extras", page.remaining()) + page.navigation
    )


def _recreation(page):
    schedule = page.take("table")
    form = page.take("form")
    supplies = page.take("facts")
    return (
        _region("recreation-banner", page.heading(schedule), page.navigation)
        + _region("recreation-agenda", _markup(schedule))
        + _region("recreation-desk", _markup(form), _markup(supplies))
        + _region("extras", page.remaining())
    )


def _careers(page):
    form = page.take("form")
    details = page.take("facts")
    steps = page.take("steps")
    return (
        _region("application-cover", page.heading(form), _markup(details))
        + _region("application-desk", _markup(form), _region("application-guide", _markup(steps), page.remaining()))
        + page.navigation
    )


def _gear(page):
    gear = page.take("cards")
    form = page.take("form")
    handoff = page.take("steps")
    return (
        _region("gear-inventory", page.heading(gear, secondary=True), _markup(gear))
        + _region("gear-desk", _markup(form), _markup(handoff))
        + _region("extras", page.remaining()) + page.navigation
    )


def _logistics(page):
    schedule = page.take("table")
    location = page.take("facts")
    form = page.take("form")
    steps = page.take("steps")
    return (
        _region("dock-head", page.heading(schedule, secondary=True), _markup(location))
        + _region("dock-schedule", _markup(schedule)) + page.navigation
        + _region("dock-desk", _markup(form), _region("dock-notes", _markup(steps), page.remaining()))
    )


_RENDERERS = {
    "shop-catalog": _storefront,
    "shop-product": _product,
    "shop-cart": _cart,
    "shop-checkout": _checkout,
    "shop-order-status": _order_status,
    "shop-returns": _returns,
    "shop-collections": _collections,
    "account-sign-in": _signin,
    "account-sign-up": _signup,
    "account-recovery": _recovery,
    "account-settings": _settings,
    "account-team-invite": _invite,
    "event-workshop-registration": _workshop,
    "event-waitlist": _waitlist,
    "stay-reservation-request": _stay,
    "nonprofit-donation": _donation,
    "nonprofit-membership": _membership,
    "wellness-session-request": _orientation,
    "property-viewing-request": _viewing,
    "archive-reading-room-booking": _archive,
    "public-permit-application": _permit,
    "public-library-membership": _library,
    "public-recreation-registration": _recreation,
    "careers-application": _careers,
    "recreation-equipment-reserve": _gear,
    "logistics-inbound-appointments": _logistics,
}

KEYS = frozenset(_RENDERERS)


def render(key, *, title, description, action, sections, rtl, navigation, action_href=None, legacy=None,
           ordered=False):
    """Compose prevalidated catalog sections and native controls."""
    page = Page(title, description, action, sections, navigation, action_href)
    if ordered:
        return page.heading() + page.navigation + _region("ordered", page.remaining())
    return _RENDERERS[key](page)
