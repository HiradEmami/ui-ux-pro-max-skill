"""Motion profiles for exported pages and sites.

A motion profile is an opt-in layer over the template motion system
(``template_motion_core``). It is chosen like a design theme and adds
``data-motion-profile="<id>"`` on ``<html>``. With no profile, nothing here is
emitted. The reference is ``docs/templates/motion-profiles.md``; the design is
``docs/superpowers/specs/2026-12-01-motion-profiles-design.md``.

What a profile provides:

- Easing of our own. ``easing_linear`` builds CSS ``linear()`` curves (damped
  spring, bounce, elastic, anticipate, and smooth bezier families) in pure
  Python. Every curve starts at 0 and ends at exactly 1, and comes with a
  ``cubic-bezier()`` fallback that ``profile_css`` uses when ``linear()`` is
  missing.
- Tokens. The existing ``--motion-fast/base/slow/ease`` follow the profile, so
  the motion presets follow it too. New: ``--motion-enter``, ``--motion-exit``,
  ``--motion-spring``, ``--motion-distance``, ``--motion-stagger``.
- CSS-first motion: a hero entrance with ``@starting-style``, scroll reveals
  with ``animation-timeline: view()``, staggered card groups, a small hero
  parallax, press feedback, page transitions on sites, and
  ``content-visibility`` on long pages.
- A small runtime (``profile_script``) for what CSS cannot do: reveals where
  scroll timelines are missing, and numbers that count up.

Everything that moves sits inside ``@media (prefers-reduced-motion:
no-preference)`` and animates ``opacity``, ``translate`` or ``scale`` only.

This module is layer L3. ``template_themes`` is imported lazily, because it is
a sibling that imports ``preview``.
"""

from __future__ import annotations

import functools
import json
import math
import re
from dataclasses import dataclass


@dataclass(frozen=True)
class MotionProfile:
    """One motion profile."""

    id: str
    name: str
    summary: str
    fast: str
    base: str
    slow: str
    ease: str          # key into EASINGS, general interface motion (never overshoots)
    enter: str         # key into EASINGS, entrance travel
    exit: str          # key into EASINGS, exits and page-leave fades
    distance: str      # entrance travel
    reveal: bool       # scroll reveals of sections, cards and stats
    stagger: str       # step between grouped items, "0ms" for none
    count_up: bool
    parallax: bool     # hero only, small
    page_transitions: bool   # sites only
    lazy_sections: bool      # content-visibility on long pages


# ---------------------------------------------------------------------------
# Easing

def _fmt(value):
    """Format a curve value compactly: 3 decimals, no leading zero."""
    text = f"{value:.3f}".rstrip("0").rstrip(".")
    if text in ("", "-0", "-"):
        return "0"
    if text.startswith("0."):
        return text[1:]
    if text.startswith("-0."):
        return "-" + text[2:]
    return text


def _css_linear(values):
    """Join sampled values into a linear() string that starts at 0 and ends at 1."""
    values = list(values)
    values[0], values[-1] = 0.0, 1.0
    return "linear(" + ", ".join(_fmt(v) for v in values) + ")"


def _bezier_values(x1, y1, x2, y2, points):
    """Sample a CSS cubic-bezier curve at evenly spaced progress values."""

    def axis(a, b, t):
        return 3 * a * t * (1 - t) ** 2 + 3 * b * t * t * (1 - t) + t ** 3

    values = []
    for index in range(points):
        x = index / (points - 1)
        low, high = 0.0, 1.0
        for _ in range(40):
            mid = (low + high) / 2
            if axis(x1, x2, mid) < x:
                low = mid
            else:
                high = mid
        values.append(axis(y1, y2, (low + high) / 2))
    return values


def _spring_values(*, stiffness=None, damping=None, mass=1.0, bounce=None, points=32):
    """Sample a damped spring from rest at 0 to rest at 1.

    Time is normalised to the moment the spring settles (within .2%), so the
    CSS duration is the settle time and only the damping ratio shapes the
    curve. Give ``bounce`` (0 critically damped, toward 1 bouncier, negative
    overdamped) or physical ``stiffness``, ``damping`` and ``mass``.
    """
    if bounce is not None:
        if not -1 < bounce < 1:
            raise ValueError("A spring bounce must be between -1 and 1.")
        zeta = 1 - bounce if bounce >= 0 else 1 / (1 + bounce)
    else:
        stiffness = 170.0 if stiffness is None else stiffness
        damping = 20.0 if damping is None else damping
        if stiffness <= 0 or damping <= 0 or mass <= 0:
            raise ValueError("A spring needs positive stiffness, damping and mass.")
        zeta = damping / (2 * math.sqrt(stiffness * mass))
    if zeta <= 0:
        raise ValueError("A spring needs damping above zero.")

    def position(tau):
        if abs(zeta - 1) < 1e-9:
            return 1 - (1 + tau) * math.exp(-tau)
        if zeta < 1:
            wd = math.sqrt(1 - zeta * zeta)
            return 1 - math.exp(-zeta * tau) * (math.cos(wd * tau) + zeta / wd * math.sin(wd * tau))
        root = math.sqrt(zeta * zeta - 1)
        r1, r2 = -zeta + root, -zeta - root
        return 1 - (r2 * math.exp(r1 * tau) - r1 * math.exp(r2 * tau)) / (r2 - r1)

    rate = zeta if zeta < 1 else zeta - math.sqrt(zeta * zeta - 1)
    horizon = 14 / rate
    step = horizon / 4000
    settle = step
    for index in range(4001):
        if abs(position(index * step) - 1) > 0.002:
            settle = (index + 1) * step
    return [position(settle * index / (points - 1)) for index in range(points)]


def _bounce_values(points):
    def out(t):
        if t < 1 / 2.75:
            return 7.5625 * t * t
        if t < 2 / 2.75:
            t -= 1.5 / 2.75
            return 7.5625 * t * t + 0.75
        if t < 2.5 / 2.75:
            t -= 2.25 / 2.75
            return 7.5625 * t * t + 0.9375
        t -= 2.625 / 2.75
        return 7.5625 * t * t + 0.984375

    return [out(index / (points - 1)) for index in range(points)]


def _elastic_values(amplitude, period, points):
    amplitude = max(1.0, amplitude)
    shift = period / (2 * math.pi) * math.asin(1 / amplitude)
    values = []
    for index in range(points):
        t = index / (points - 1)
        values.append(0.0 if index == 0 else amplitude * 2 ** (-10 * t) * math.sin((t - shift) * 2 * math.pi / period) + 1)
    return values


def _anticipate_values(overshoot, points):
    """Pull back first, then go (the ease-in-back family)."""
    s = overshoot
    return [t * t * ((s + 1) * t - s) for t in (index / (points - 1) for index in range(points))]


_BEZIER_KINDS = {
    "standard": (0.2, 0.7, 0.25, 1.0),
    "smooth": (0.4, 0.0, 0.2, 1.0),
    "decelerate": (0.05, 0.7, 0.1, 1.0),
    "accelerate": (0.3, 0.0, 0.8, 0.15),
}
CURVE_KINDS = ("spring", "bounce", "elastic", "anticipate") + tuple(_BEZIER_KINDS)


def easing_linear(kind, **params):
    """Return a CSS linear() easing curve; deterministic, 0 at the start and exactly 1 at the end.

    kind: ``spring`` (bounce or stiffness/damping/mass, points), ``bounce``,
    ``elastic`` (amplitude, period), ``anticipate`` (overshoot), or the smooth
    families ``standard``, ``smooth``, ``decelerate`` and ``accelerate``.
    """
    if kind == "spring":
        return _css_linear(_spring_values(**{"points": 32, **params}))
    if kind == "bounce":
        return _css_linear(_bounce_values(params.get("points", 36)))
    if kind == "elastic":
        return _css_linear(_elastic_values(params.get("amplitude", 1.0), params.get("period", 0.35), params.get("points", 40)))
    if kind == "anticipate":
        return _css_linear(_anticipate_values(params.get("overshoot", 1.2), params.get("points", 18)))
    if kind in _BEZIER_KINDS:
        return _css_linear(_bezier_values(*_BEZIER_KINDS[kind], params.get("points", 16)))
    raise ValueError(f"Unknown easing kind {kind!r}. Known kinds: {', '.join(CURVE_KINDS)}.")


def _bezier_css(x1, y1, x2, y2):
    return "cubic-bezier(" + ", ".join(_fmt(v) for v in (x1, y1, x2, y2)) + ")"


def _build_easings():
    bez = {kind: _bezier_css(*args) for kind, args in _BEZIER_KINDS.items()}
    return {
        "standard": (easing_linear("standard"), bez["standard"]),
        "smooth": (easing_linear("smooth"), bez["smooth"]),
        "decelerate": (easing_linear("decelerate"), bez["decelerate"]),
        "accelerate": (easing_linear("accelerate"), bez["accelerate"]),
        "spring-settle": (easing_linear("spring", bounce=0.0, points=24), _bezier_css(0.2, 0.9, 0.2, 1)),
        "spring-soft": (easing_linear("spring", bounce=0.3, points=30), _bezier_css(0.3, 1.2, 0.5, 1)),
        "spring-bouncy": (easing_linear("spring", bounce=0.55, points=40), _bezier_css(0.3, 1.5, 0.55, 1)),
        "bounce": (easing_linear("bounce"), _bezier_css(0.3, 1.4, 0.6, 1)),
        "elastic": (easing_linear("elastic"), _bezier_css(0.3, 1.6, 0.5, 1)),
        "anticipate": (easing_linear("anticipate"), _bezier_css(0.6, -0.28, 0.735, 0.045)),
        "anticipate-soft": (easing_linear("anticipate", overshoot=0.7, points=16), _bezier_css(0.5, -0.15, 0.7, 0.2)),
    }


EASINGS = _build_easings()


# ---------------------------------------------------------------------------
# Profiles

PROFILES = {
    profile.id: profile
    for profile in (
        MotionProfile(
            "still", "Still",
            "Adds no motion and turns off the motion presets, except short cues in the commerce, chart and dashboard ones.",
            "0ms", "0ms", "0ms", "standard", "standard", "standard", "0rem",
            False, "0ms", False, False, False, False,
        ),
        MotionProfile(
            "calm", "Calm", "Short and quiet: gentle fades with a half-rem rise, no overshoot, soft page changes.",
            "120ms", "200ms", "320ms", "smooth", "decelerate", "accelerate", ".5rem",
            True, "40ms", False, False, True, True,
        ),
        MotionProfile(
            "lively", "Lively",
            "Noticeable reveals with a little spring, staggered cards, press feedback and numbers that count up.",
            "140ms", "240ms", "400ms", "standard", "spring-soft", "accelerate", ".75rem",
            True, "60ms", True, False, True, True,
        ),
        MotionProfile(
            "playful", "Playful",
            "Springy and bouncy: bigger travel, a visible bounce, count-up and a gentle hero parallax.",
            "160ms", "280ms", "520ms", "smooth", "spring-bouncy", "anticipate-soft", "1.1rem",
            True, "75ms", True, True, True, True,
        ),
    )
}

# The spring token: a curve that may overshoot, for scale and travel only.
_SPRING = {"still": "standard", "calm": "spring-settle", "lively": "spring-soft", "playful": "spring-bouncy"}
# Scale while a button is pressed.
_PRESS = {"lively": ".98", "playful": ".96"}
# Count-up duration in milliseconds.
_COUNT_MS = {"lively": 1100, "playful": 1300}
# Parallax travel of hero media and of the hero heading.
_DRIFT = {"playful": ("1.25rem", "-.6rem")}

PROFILE_ATTRIBUTE = "data-motion-profile"
JS_CLASS = "uipro-mp-js"
START_OPACITY = ".2"           # reveals never start below .15
LAZY_SIZE = "36rem"
LAZY_CLIP_MARGIN = "1rem"      # room for focus rings and soft shadows at the edge of a lazy section
LAZY_BLOCKERS = frozenset({"section", "card", "heading"})
# Existing cues with a fixed duration, which the zero duration tokens of "still" cannot reach.
FIXED_CUES = ('.breadcrumb-items [aria-current="page"], main :is(section, article)[id]:target > :is(h2, h3), '
              "[data-motion-emphasis]")


def get_profile(profile_id):
    """Return a profile by id; raise ValueError naming the known ids."""
    if not isinstance(profile_id, str) or profile_id not in PROFILES:
        raise ValueError(f"Unknown motion profile {profile_id!r}. Known profiles: {', '.join(PROFILES)}.")
    return PROFILES[profile_id]


def list_profiles():
    """Return every profile in listing order."""
    return list(PROFILES.values())


def normalize_profile_id(value, *, field="motion_profile"):
    """Return a known profile id, or None for no profile (None, "" and "none")."""
    if value is None or value == "" or value == "none":
        return None
    if not isinstance(value, str):
        raise ValueError(f"{field} must be a motion profile id, one of: {', '.join(PROFILES)}.")
    try:
        return get_profile(value).id
    except ValueError as error:
        raise ValueError(f"{field}: {error}") from None


# ---------------------------------------------------------------------------
# Selectors

# Reveal targets as templates: @C@ card, @S@ stat, @H@ hero. A target never sits inside another
# target, so opacity never compounds. The runtime builds the same selectors from the same templates.
# A section that holds a floating link stays out: travel would make the section, not the viewport,
# the containing block of that fixed link.
_FLOATING = "[data-motion-back-top]"
_TARGETS = (
    f"main section:not(:has(@C@, @S@, section, {_FLOATING})):not(@C@ *, @H@ *, @H@)",
    "main @C@:not(@C@ *, @H@ *, @H@)",
    "main @S@:not(@C@ *, @S@ *, @H@ *, @H@):not(:has(@C@))",
)


def _fill(template, card, stat, hero):
    return template.replace("@C@", card).replace("@S@", stat).replace("@H@", hero)


@functools.lru_cache(maxsize=1)
def _selectors():
    """Targets built from the design-theme slots, so both systems agree on what a card is."""
    from template_themes import THEME_SLOTS as slots

    def inner(name):
        text = slots[name]
        return text[5:] if text.startswith("main ") else text

    card, stat = inner("card"), inner("stat")
    hero = ":is(" + slots["hero"] + ")"
    section, card_sel, stat_sel = (_fill(template, card, stat, hero) for template in _TARGETS)
    plain = ('a, button, input, select, textarea, [class*="-button"], [class$="-action"], '
             '[class$="-cta"], .btn')
    return {
        "section": section,
        "card": card_sel,
        "stat": stat_sel,
        "stat_container": f"main {stat}",
        "hero": hero,
        "parts": (card, stat, hero),
        "hero_child": f"{hero} > :not({plain})",
        "hero_action": f"{hero} > :is({plain})",
        "hero_media": f"{hero} :is(figure, picture, img):not(:is(figure, picture) *)",
        "hero_heading": f"{hero} h1",
        "button": slots["button"],
        "reveal": ", ".join((section, card_sel, stat_sel)),
    }


def _scoped(profile, *selectors):
    scope = f'[{PROFILE_ATTRIBUTE}="{profile.id}"]'
    return ",\n".join(f"{scope} {selector}" for selector in selectors)


# ---------------------------------------------------------------------------
# CSS

_RESERVED_NOTE = "/* motion profile: {id} */\n"


def _tokens(profile):
    scope = f'[{PROFILE_ATTRIBUTE}="{profile.id}"]'
    names = (("ease", profile.ease), ("enter", profile.enter), ("exit", profile.exit),
             ("spring", _SPRING[profile.id]))
    base = [
        f"--motion-fast: {profile.fast}", f"--motion-base: {profile.base}", f"--motion-slow: {profile.slow}",
        f"--motion-distance: {profile.distance}", f"--motion-stagger: {profile.stagger}",
    ]
    fallback = [f"--motion-{name}: {EASINGS[key][1]}" for name, key in names]
    css = f"{scope} {{\n  " + ";\n  ".join(base + fallback) + ";\n"
    if profile.reveal:
        css += ("  --mp-x: calc(var(--motion-from-start, -.65rem) * .45);\n}\n"
                f'{scope}[dir="rtl"] {{ --mp-x: calc(var(--motion-from-start, .65rem) * .45); }}\n')
    else:
        css += "}\n"
    if profile.id != "still":
        linear = [f"--motion-{name}: {EASINGS[key][0]}" for name, key in names]
        css += ("@supports (transition-timing-function: linear(0, 1)) {\n"
                f"  {scope} {{\n    " + ";\n    ".join(linear) + ";\n  }\n}\n")
    return css


def _hero_css(profile, sel):
    scope = f'[{PROFILE_ATTRIBUTE}="{profile.id}"]'
    rules = [
        f"@keyframes uipro-mp-fade {{ from {{ opacity: {START_OPACITY}; }} }}",
        "@keyframes uipro-mp-rise { from { translate: 0 var(--motion-distance); } }",
        "@keyframes uipro-mp-rise-in { from { translate: var(--mp-x) var(--motion-distance); } }",
        # Hero entrance: transitions from @starting-style. Interactive children are left alone so a
        # button keeps its own transitions.
        _scoped(profile, sel["hero_child"]) + " {\n"
        "  transition: opacity var(--motion-slow) var(--motion-ease), translate var(--motion-slow) var(--motion-enter);\n"
        "  transition-delay: calc(var(--mp-i, 0) * var(--motion-stagger));\n}",
        # Direct links and buttons get an animation instead, which never replaces their transitions.
        _scoped(profile, sel["hero_action"]) + " {\n"
        "  animation: uipro-mp-fade var(--motion-slow) var(--motion-ease) backwards,\n"
        "    uipro-mp-rise var(--motion-slow) var(--motion-enter) backwards;\n"
        "  animation-delay: calc(var(--mp-i, 0) * var(--motion-stagger));\n}",
        "@starting-style {\n" + _scoped(profile, sel["hero_child"]) + " {\n"
        f"  opacity: {START_OPACITY};\n  translate: 0 var(--motion-distance);\n}}\n}}",
    ]
    for index in range(2, 5):
        rules.append(f"{scope} {sel['hero']} > :nth-child({index}) {{ --mp-i: {index - 1}; }}")
    return "\n".join(rules)


def _reveal_css(profile, sel):
    scope = f'[{PROFILE_ATTRIBUTE}="{profile.id}"]'
    shared = ("  animation-fill-mode: backwards;\n  animation-timeline: view();\n"
              "  animation-range: entry calc(var(--mp-i, 0) * 7%) entry calc(55% + var(--mp-i, 0) * 7%);\n")
    native = [
        _scoped(profile, sel["section"], sel["stat"]) + " {\n"
        "  animation-name: uipro-mp-fade, uipro-mp-rise;\n"
        "  animation-timing-function: var(--motion-ease), var(--motion-enter);\n" + shared + "}",
        _scoped(profile, sel["card"]) + " {\n"
        "  animation-name: uipro-mp-fade, uipro-mp-rise-in;\n"
        "  animation-timing-function: var(--motion-ease), var(--motion-enter);\n" + shared + "}",
    ]
    for offset, rank in ((2, 1), (3, 2), (4, 3)):
        native.append(f"{scope} {sel['card']}:nth-child(4n + {offset}) {{ --mp-i: {rank}; }}")
    css = "@supports (animation-timeline: view()) {\n" + "\n".join(native) + "\n}\n"
    # Without scroll timelines the runtime marks targets and reveals them with transitions. These
    # states only exist once the script has run, so with JavaScript off nothing is held back.
    js = f"{scope}.{JS_CLASS}"
    css += ("@supports not (animation-timeline: view()) {\n"
            f"  {js} [data-mp] {{ will-change: opacity, translate; }}\n"
            f'  {js} [data-mp="wait"] {{ opacity: {START_OPACITY}; translate: 0 var(--motion-distance); }}\n'
            f'  {js} [data-mp="in"] {{\n'
            "    transition: opacity var(--motion-slow) var(--motion-ease), translate var(--motion-slow) var(--motion-enter);\n"
            "  }\n}\n")
    return css


def _parallax_css(profile, sel):
    media, heading = _DRIFT[profile.id]
    return ("@supports (animation-timeline: scroll()) {\n"
            f"@keyframes uipro-mp-drift-down {{ to {{ translate: 0 {media}; }} }}\n"
            f"@keyframes uipro-mp-drift-up {{ to {{ translate: 0 {heading}; }} }}\n"
            + _scoped(profile, sel["hero_media"]) + " {\n"
            "  animation: uipro-mp-drift-down linear both;\n  animation-timeline: scroll(root block);\n"
            "  animation-range: 0 70vh;\n}\n"
            + _scoped(profile, sel["hero_heading"]) + " {\n"
            "  animation: uipro-mp-drift-up linear both;\n  animation-timeline: scroll(root block);\n"
            "  animation-range: 0 70vh;\n}\n}\n")


def _transitions_css(profile):
    scope = f'[{PROFILE_ATTRIBUTE}="{profile.id}"]'
    return ("@view-transition { navigation: auto; }\n"
            f"{scope} body > :is(header, .site-topbar, .storefront-site-header):first-of-type "
            "{ view-transition-name: uipro-mp-header; }\n"
            f"{scope} main h1:first-of-type {{ view-transition-name: uipro-mp-title; }}\n"
            f"{scope}::view-transition-group(root) {{ animation-duration: var(--motion-slow); "
            "animation-timing-function: var(--motion-ease); }\n"
            f"{scope}::view-transition-old(root) {{ animation-duration: var(--motion-base); "
            "animation-timing-function: var(--motion-exit); }\n"
            f"{scope}::view-transition-new(root) {{ animation-duration: var(--motion-slow); "
            "animation-timing-function: var(--motion-ease); }\n"
            f"{scope}::view-transition-group(uipro-mp-header), "
            f"{scope}::view-transition-group(uipro-mp-title) {{ animation-duration: var(--motion-slow); "
            "animation-timing-function: var(--motion-enter); }\n")


def profile_css(profile_id, *, site=False, decorated_slots=frozenset()):
    """Return the CSS of a profile. Every rule is scoped under [data-motion-profile="<id>"].

    ``site`` allows page transitions. ``decorated_slots`` are the slots the
    active design theme decorates; ``content-visibility`` is emitted only when
    none of section, card or heading is decorated, because paint containment
    would clip a decoration that hangs outside its box.
    """
    profile = get_profile(profile_id)
    scope = f'[{PROFILE_ATTRIBUTE}="{profile.id}"]'
    css = _RESERVED_NOTE.format(id=profile.id) + _tokens(profile)
    if profile.id == "still":
        return css + f"{scope} :is({FIXED_CUES}) {{ animation: none; }}\n"
    sel = _selectors()
    motion = [_hero_css(profile, sel)]
    if profile.reveal:
        motion.append(_reveal_css(profile, sel))
    if profile.parallax:
        motion.append(_parallax_css(profile, sel))
    if profile.id in _PRESS:
        motion.append(f"{_scoped(profile, sel['button'])}:is(:active):not(:disabled) {{\n"
                      f"  scale: {_PRESS[profile.id]};\n"
                      "  transition: scale var(--motion-fast) var(--motion-spring);\n}")
    if site and profile.page_transitions:
        motion.append(_transitions_css(profile))
    css += "@media (prefers-reduced-motion: no-preference) {\n" + "\n".join(motion) + "\n}\n"
    if profile.lazy_sections and not (frozenset(decorated_slots) & LAZY_BLOCKERS):
        # A browser that cannot widen the paint clip renders these sections normally.
        css += (f"@supports (overflow-clip-margin: {LAZY_CLIP_MARGIN}) {{\n"
                f"{scope} main section:nth-of-type(n + 3):not(:has({_FLOATING})) {{\n  content-visibility: auto;\n"
                f"  contain-intrinsic-block-size: auto {LAZY_SIZE};\n"
                f"  overflow-clip-margin: {LAZY_CLIP_MARGIN};\n}}\n}}\n")
    if profile.reveal or profile.parallax:
        targets = [sel["section"], sel["card"], sel["stat"], sel["hero_child"], sel["hero_action"]]
        if profile.parallax:
            targets += [sel["hero_media"], sel["hero_heading"]]
        css += ("@media print {\n" + _scoped(profile, *targets) + " {\n"
                "  animation: none !important;\n  transition: none !important;\n  translate: none !important;\n"
                "  content-visibility: visible !important;\n}\n"
                f"{scope} [data-mp] {{ opacity: 1 !important; translate: none !important; }}\n}}\n")
    return css


# ---------------------------------------------------------------------------
# Runtime

_JS_HEAD = r"""
(()=>{
const R=document.documentElement,K=__CLASS__;
if(R.classList.contains(K)||R.dataset.motionProfile!==__ID__||matchMedia("(prefers-reduced-motion: reduce)").matches)return;
R.classList.add(K);
if(!("IntersectionObserver" in window))return;
const Q=s=>[...document.querySelectorAll(s)];
"""

_JS_REVEAL = r"""
if(!(window.CSS&&CSS.supports&&CSS.supports("animation-timeline: view()"))){
const o=new IntersectionObserver(es=>{
let i=0;
for(const e of es){
if(!e.isIntersecting)continue;
const t=e.target,d=Math.min(i++,5)*__STAGGER__,done=()=>{t.removeAttribute("data-mp");t.style.transitionDelay=""};
o.unobserve(t);
t.style.transitionDelay=d+"ms";
t.dataset.mp="in";
t.addEventListener("transitionend",v=>{if(v.target===t&&v.propertyName==="opacity")done()});
setTimeout(done,d+__SLOW__+250);
}
},{threshold:0,rootMargin:"0px 0px -6% 0px"});
const C=__C__,S=__S__,H=__H__;
for(const t of Q(__REVEAL__)){t.dataset.mp="wait";o.observe(t)}
}
"""

_JS_COUNT = r"""
{
const NUM=/^([\p{Sc}+\-\u2212~<>\u2248]{0,2}\s?)(\d+(?:[,. \u202f\u00a0]\d{3})*(?:[.,]\d+)?)(\s?(?:[%+\u00d7]|[kKmMbB]\+?|x|ms|s|min|h|GB|MB|TB)?)$/u;
const items=new Map();
const dec=el=>{try{return new Intl.NumberFormat((el.closest("[lang]")||R).lang||"en").formatToParts(1.5).find(p=>p.type==="decimal").value}catch(e){return "."}};
const prep=el=>{
if(el.childElementCount||el.isContentEditable||el.closest("form,input,textarea,select,a,button,[contenteditable],[aria-live],output,[role=status],[role=alert],[role=log],[role=timer],address,kbd,.overlay-utility-details,[class*='-facts']"))return;
const text=el.textContent,m=NUM.exec(text.trim());
if(!m)return;
const f=/^(\d{1,3}([,. \u202f\u00a0])\d{3}(?:\2\d{3})*|\d+)(?:([.,])(\d+))?$/.exec(m[2]);
if(!f)return;
let ip=f[1],g=f[2]||"",ds=f[3]||"",fr=f[4]||"";
if(g&&!fr&&ip.length<8&&g===dec(el)){[ip,fr]=ip.split(g);ds=g;g=""}
if(g&&/^0\D/.test(ip))return;
const dc=fr.length,v=parseFloat(ip.replace(/\D/g,"")+(dc?"."+fr:""));
if(!(v>0)||v>1e12)return;
if(!m[1]&&!m[3]&&!g&&!dc&&ip.length===4&&v>=1900&&v<=2100)return;
const lead=text.slice(0,text.indexOf(m[0])),
fmt=n=>{let[a,b]=n.toFixed(dc).split(".");if(g)a=a.replace(/\B(?=(\d{3})+(?!\d))/g,g);return lead+m[1]+a+(b?ds+b:"")+m[3]};
items.set(el,{text,v,fmt});
};
for(const s of Q(__COUNTSEL__))for(const el of[s,...s.querySelectorAll("*")])prep(el);
const run=(el,c)=>{
const css=el.getAttribute("style"),t0=performance.now();
if(!el.getBoundingClientRect().width||el.contains(document.activeElement))return;
if(getComputedStyle(el).display==="inline")el.style.display="inline-block";
const n=getComputedStyle(el).fontVariantNumeric;
if(!n.includes("tabular-nums"))el.style.fontVariantNumeric=(n==="normal"?"":n+" ")+"tabular-nums";
const b=el.getBoundingClientRect(),r=document.createRange();
r.selectNodeContents(el);
if(r.getClientRects().length>1)el.style.minBlockSize=b.height+"px";
el.style.inlineSize=b.width+"px";el.style.boxSizing="border-box";
const step=now=>{
const p=Math.max(0,Math.min(1,(now-t0)/__COUNTMS__));
if(p<1&&!el.contains(document.activeElement)){el.textContent=c.fmt(c.v*(1-Math.pow(1-p,4)));requestAnimationFrame(step)}
else{el.textContent=c.text;css===null?el.removeAttribute("style"):el.setAttribute("style",css)}
};
requestAnimationFrame(step);
};
if(items.size){
const o=new IntersectionObserver(es=>{for(const e of es)if(e.isIntersecting){o.unobserve(e.target);run(e.target,items.get(e.target))}},{threshold:.6});
for(const el of items.keys())o.observe(el);
}
}
"""

_JS_TAIL = "\n})();"

_NEEDS_REVEAL = re.compile(r'<(?:section|article)\b|class="[^"]*-card')
_NEEDS_COUNT = re.compile(r'<dl\b|class="[^"]*-(?:kpi|stat|metrics)(?:\s|")')


def _js_value(value):
    return json.dumps(value).replace("</", "<\\/")


def _js_template(template):
    return template.replace("@C@", "${C}").replace("@S@", "${S}").replace("@H@", "${H}")


def _squeeze(source):
    return "\n".join(line.strip() for line in source.strip().splitlines() if line.strip())


def profile_script(profile_id):
    """Return the profile's runtime as plain JavaScript safe to inline, or "" when it needs none."""
    profile = get_profile(profile_id)
    if not (profile.reveal or profile.count_up):
        return ""
    sel = _selectors()
    parts = [_JS_HEAD.replace("__CLASS__", _js_value(JS_CLASS)).replace("__ID__", _js_value(profile.id))]
    if profile.reveal:
        parts.append(_JS_REVEAL.replace("__STAGGER__", str(int(profile.stagger.removesuffix("ms"))))
                     .replace("__SLOW__", str(int(profile.slow.removesuffix("ms"))))
                     .replace("__C__", _js_value(sel["parts"][0])).replace("__S__", _js_value(sel["parts"][1]))
                     .replace("__H__", _js_value(sel["parts"][2]))
                     .replace("__REVEAL__", "`" + ",".join(_js_template(x) for x in _TARGETS) + "`"))
    if profile.count_up:
        parts.append(_JS_COUNT.replace("__COUNTSEL__", _js_value(sel["stat_container"]))
                     .replace("__COUNTMS__", str(_COUNT_MS[profile.id])))
    parts.append(_JS_TAIL)
    return _squeeze("".join(parts))


def page_needs_script(profile_id, body):
    """True when this page has markup the profile's runtime acts on."""
    profile = get_profile(profile_id)
    if not profile_script(profile.id):
        return False
    text = body or ""
    if profile.reveal and _NEEDS_REVEAL.search(text):
        return True
    return bool(profile.count_up and _NEEDS_COUNT.search(text))
