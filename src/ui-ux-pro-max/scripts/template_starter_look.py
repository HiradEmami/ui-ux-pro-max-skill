"""Colours, type and page layouts of the starter pages.

A starter page (see ``template_starter``) has a small, closed look: one of twelve reviewed colour sets or one
brand colour, one of four type voices, light or dark. Every colour that carries text is derived here so that it
keeps a contrast of at least 4.5:1, also for a brand colour nobody reviewed.

- ``COLORS``: the reviewed colour sets.
- ``VOICES``: the type voices, by name.
- ``resolve_color(value) -> ColorSet``: a named set, or a set derived from ``#rrggbb``.
- ``color_tokens(colors, mode) -> dict``: the CSS custom properties of one page.
- ``starter_css(layout, colors, voice, mode, language) -> str``: the whole style sheet of one page.
"""

from colorsys import hls_to_rgb, rgb_to_hls
import re
from typing import NamedTuple


class ColorSet(NamedTuple):
    main: str     # buttons, bands, bars: white text sits on it
    accent: str   # one small bright note per screen: dark text sits on it
    tint: str     # the background of alternate bands
    paper: str    # the page background
    ink: str      # text, and the one dark card


COLORS = {
    "forest": ColorSet("#1F6B3B", "#FFD95C", "#EDF6EC", "#FFFFFF", "#17301F"),
    "olive": ColorSet("#55611B", "#F2A65A", "#F3F4E3", "#FFFEF9", "#23280C"),
    "teal": ColorSet("#0F6B6B", "#FFB38A", "#E6F4F2", "#FFFFFF", "#0E2B2C"),
    "ocean": ColorSet("#1D5B8F", "#F7B84B", "#EAF2F9", "#FFFFFF", "#10283F"),
    "cobalt": ColorSet("#1D4ED8", "#FFC94D", "#EEF3FF", "#FFFFFF", "#131A33"),
    "violet": ColorSet("#5034B5", "#FFD166", "#F1EFFC", "#FFFFFF", "#1C1440"),
    "plum": ColorSet("#6B2C6F", "#F7B48A", "#F8EFF8", "#FFFDFE", "#2C1530"),
    "berry": ColorSet("#A62653", "#FFC9A3", "#FDEFF3", "#FFFDFC", "#35101F"),
    "brick": ColorSet("#A2401F", "#F3C15B", "#FBF0E8", "#FFFDFA", "#33190F"),
    "honey": ColorSet("#7A4B00", "#F5B82E", "#FFF5DA", "#FFFDF7", "#2E2108"),
    "slate": ColorSet("#334E68", "#8FD3FF", "#EFF3F7", "#FFFFFF", "#141D28"),
    "ink": ColorSet("#22211F", "#F0A28C", "#F4F1EA", "#FDFCF9", "#1A1917"),
}

MODES = ("light", "dark", "auto")

_HEX = re.compile(r"#?([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\Z")


def _rgb(value):
    return tuple(int(value[i:i + 2], 16) for i in (1, 3, 5))


def _hex(rgb):
    return "#" + "".join(f"{max(0, min(255, round(part))):02X}" for part in rgb)


def mix(first, second, share):
    """Return ``first`` with ``share`` (0 to 1) of ``second`` in it."""
    return _hex(a + (b - a) * share for a, b in zip(_rgb(first), _rgb(second)))


def luminance(value):
    parts = []
    for part in _rgb(value):
        part /= 255
        parts.append(part / 12.92 if part <= 0.04045 else ((part + 0.055) / 1.055) ** 2.4)
    return 0.2126 * parts[0] + 0.7152 * parts[1] + 0.0722 * parts[2]


def contrast(first, second):
    high, low = sorted((luminance(first), luminance(second)), reverse=True)
    return (high + 0.05) / (low + 0.05)


def _until(value, toward, backgrounds, ratio):
    """Move ``value`` toward black or white until it reads on every background."""
    for step in range(0, 101, 4):
        candidate = mix(value, toward, step / 100)
        if all(contrast(candidate, background) >= ratio for background in backgrounds):
            return candidate
    return toward


def _glow(value, backgrounds, ratio):
    """Lighten a colour for a dark page. It keeps its hue and gains strength, where white alone would grey it."""
    hue, light, strength = rgb_to_hls(*(part / 255 for part in _rgb(value)))
    if strength > 0.12:
        strength = max(strength, 0.42)
    for step in range(round(light * 100), 101, 2):
        candidate = _hex(part * 255 for part in hls_to_rgb(hue, step / 100, strength))
        if all(contrast(candidate, background) >= ratio for background in backgrounds):
            return candidate
    return "#FFFFFF"


def normalize_hex(value):
    """Return ``#RRGGBB`` for a three- or six-digit hex colour, or None."""
    match = _HEX.match(value.strip()) if isinstance(value, str) else None
    if not match:
        return None
    digits = match[1]
    if len(digits) == 3:
        digits = "".join(digit * 2 for digit in digits)
    return "#" + digits.upper()


def _from_brand(brand):
    """Derive a whole set from one colour: keep its hue, move its lightness only as far as reading needs."""
    main = _until(brand, "#000000", ("#FFFFFF",), 5.0)
    bright = contrast(brand, "#14120F") >= 6
    red, green, blue = _rgb(main)
    warm = red >= blue
    accent = brand if bright else ("#FFD27A" if not (warm and green > blue) else "#FFC9A3")
    return ColorSet(main, accent, mix("#FFFFFF", main, 0.07), "#FFFFFF", mix(main, "#0C0C0E", 0.72))


# Plain colour words, for authors who do not look up the names of the sets.
_COLOR_WORDS = {
    "red": "#B3261E", "green": "forest", "blue": "ocean", "navy": "#1F3A5F", "orange": "#B8500C", "yellow": "honey", "gold": "honey",
    "purple": "violet", "pink": "berry", "brown": "#6D4C33", "gray": "slate", "grey": "slate",
    "turquoise": "teal", "cyan": "teal", "maroon": "#7B1E28", "beige": "olive",
    "burgundy": "#7B1E28", "indigo": "cobalt", "lilac": "violet", "lavender": "violet", "mint": "teal", "lime": "forest", "rose": "berry", "magenta": "berry", "silver": "slate",
    "mustard": "honey", "amber": "honey", "coral": "#B4442F", "salmon": "#B4442F", "terracotta": "#A8482A", "autumn": "#A8482A", "autumnal": "#A8482A", "earthy": "#6D4C33",
}


# For whoever prints in black and white, or asks for it: no hue at all, also not in a warning.
_MONO = ColorSet("#1B1B1B", "#DCDCDC", "#F2F2F2", "#FFFFFF", "#111111")
_MONO_WORDS = re.compile(r"(?:black|white|mono(?:chrome)?|b ?w|black (?:and|on|&) white)")


def resolve_color(value):
    """Return the colour set for a name or a hex colour. Raises ValueError with the choices."""
    if isinstance(value, str):
        name = value.strip().lower()
        name = _COLOR_WORDS.get(re.sub(r"^(?:dark|light|deep|bright|pale|soft)[ -]+", "", name), name)
        if name in COLORS:
            return COLORS[name]
        if _MONO_WORDS.fullmatch(re.sub(r"[\s/_-]+", " ", name)):
            return _MONO
        brand = normalize_hex(name)
        if brand:
            return _from_brand(brand)
    raise ValueError(f"Colour {value!r} is not known. Use one of {', '.join(COLORS)}, or a hex colour such as #1F6B3B.")


# State colours keep one meaning on every page, whatever its colour set.
_STATES = {
    "light": {"good": ("#0B6B2E", "#E3F5E8"), "warn": ("#7A4B00", "#FFF1CC"), "bad": ("#A81B2B", "#FDE8EA")},
    "dark": {"good": ("#7FE0A0", "#12331F"), "warn": ("#FFD27A", "#3A2A08"), "bad": ("#FFA3AB", "#431A1F")},
}


def color_tokens(colors, mode):
    """Return the CSS custom properties for one mode, ``light`` or ``dark``."""
    main, accent, tint, paper, ink = colors
    on_accent = ink if contrast(ink, accent) >= 4.5 else "#14120F"
    if mode == "dark":
        page = mix(ink, "#000000", 0.35)
        panel, band = mix(page, "#FFFFFF", 0.07), mix(page, "#FFFFFF", 0.035)
        surfaces = (page, panel, band)
        text = mix("#FFFFFF", tint, 0.5)
        lead = _glow(main, surfaces, 5.6)
        solid, on = lead, _until(ink, "#000000", (lead,), 4.6)
        deep = mix(page, main, 0.42)
        values = {
            "bg": page, "panel": panel, "tint": band, "ink": text,
            "soft": _until(mix(text, page, 0.38), "#FFFFFF", surfaces, 4.8),
            "line": mix(page, "#FFFFFF", 0.17), "main": solid, "on-main": on, "lead": lead,
            "band": deep, "on-band": "#FFFFFF", "on-band-soft": _until(mix("#FFFFFF", deep, 0.2), "#FFFFFF", (deep,), 4.8),
            "deep": mix(page, "#FFFFFF", 0.13), "mute": mix(page, "#FFFFFF", 0.34), "wash": mix(page, main, 0.3),
        }
    else:
        surfaces = (paper, "#FFFFFF", tint)
        lead = _until(main, "#000000", surfaces, 4.8)
        values = {
            "bg": paper, "panel": "#FFFFFF", "tint": tint, "ink": ink,
            "soft": _until(mix(ink, paper, 0.28), "#000000", surfaces, 5.0),
            "line": mix(tint, ink, 0.13), "main": main, "on-main": "#FFFFFF", "lead": lead,
            "band": main, "on-band": "#FFFFFF", "on-band-soft": _until(mix("#FFFFFF", main, 0.16), "#FFFFFF", (main,), 4.6),
            "deep": ink, "mute": mix(tint, ink, 0.3), "wash": mix(tint, main, 0.12),
        }
        if colors == COLORS["honey"]:       # its main colour is a brown that reads well, but a whole band of it is heavy
            values.update({"band": accent, "on-band": ink, "on-band-soft": _until(mix(ink, accent, 0.14), "#000000", (accent,), 4.8), "band-btn": main, "on-band-btn": "#FFFFFF"})
    values["on-deep"] = "#FFFFFF"
    values["on-deep-soft"] = _until(mix("#FFFFFF", values["deep"], 0.2), "#FFFFFF", (values["deep"],), 4.8)
    values["accent"], values["on-accent"] = accent, on_accent
    values.setdefault("band-btn", accent)
    values.setdefault("on-band-btn", on_accent)
    values["focus"] = _until("#D8412F", "#000000" if mode == "light" else "#FFFFFF", surfaces, 3.2)
    states = _STATES[mode] if colors != _MONO else dict.fromkeys(_STATES[mode], (values["ink"], values["deep"] if mode == "dark" else "#EDEDED"))
    for name, (text_color, background) in states.items():
        values[name], values[f"{name}-bg"] = text_color, background
    # The pictures keep natural colours; only their light, land and one garment follow the page.
    values.update({
        "p-main": main, "p-accent": accent, "p-sky": mix("#CDE6F4", tint, 0.35), "p-wall": mix(tint, accent, 0.22),
        "p-floor": mix(tint, ink, 0.16), "p-soft": mix(tint, main, 0.24), "p-ink": ink,
    })
    return values


VOICES = {
    "friendly": "bold and round, for small businesses, schools and invitations",
    "plain": "neutral, for numbers, products and apps",
    "classic": "a serif with quiet weight, for reports, essays and food",
    "poster": "very heavy and tight, for events and launches",
}

_SANS = '"Segoe UI",system-ui,-apple-system,"Helvetica Neue",Roboto,"Noto Sans",Arial,sans-serif'
_VOICE_FONTS = {
    # heading stack, heading weight, heading tracking, body stack
    "friendly": ('"Avenir Next","Segoe UI Variable Display","Nunito","Segoe UI",system-ui,Roboto,"Noto Sans",sans-serif',
                 800, "-.025em", '"Avenir Next","Segoe UI Variable Text",' + _SANS),
    "plain": ('"Segoe UI Variable Display",' + _SANS, 700, "-.02em", '"Segoe UI Variable Text",' + _SANS),
    "classic": ('"Iowan Old Style","Palatino Linotype",Palatino,"Source Serif 4","Noto Serif",Georgia,serif',
                600, "-.012em", '"Segoe UI Variable Text",' + _SANS),
    "poster": ('"Avenir Next Condensed","Arial Black","Segoe UI Black","Roboto Black",Impact,"Noto Sans",sans-serif',
               900, "-.03em", '"Segoe UI Variable Text",' + _SANS),
}
# Scripts whose letters the stacks above do not hold, or hold badly: (heading, body, body line height).
_SCRIPT_FONTS = {
    "fa": ('Vazirmatn,"Segoe UI","Noto Sans Arabic",Tahoma,"Geeza Pro",sans-serif', 1.85),
    "ar": ('"Segoe UI","Noto Sans Arabic","SF Arabic","Geeza Pro",Tahoma,sans-serif', 1.8),
    "ur": ('"Noto Nastaliq Urdu","Urdu Typesetting","Segoe UI","Noto Sans Arabic",Tahoma,sans-serif', 2.05),
    "he": ('"Segoe UI","Noto Sans Hebrew","SF Hebrew","Arial Hebrew",Arial,sans-serif', 1.7),
    "hi": ('"Nirmala UI","Noto Sans Devanagari","Kohinoor Devanagari",Mangal,sans-serif', 1.75),
    "zh": ('"PingFang SC","Microsoft YaHei UI","Microsoft YaHei","Noto Sans SC","Noto Sans CJK SC",sans-serif', 1.8),
    "zh-Hant": ('"PingFang TC","Microsoft JhengHei UI","Microsoft JhengHei","Noto Sans TC","Noto Sans CJK TC",sans-serif', 1.8),
    "ja": ('"Hiragino Sans","Yu Gothic UI","Yu Gothic",Meiryo,"Noto Sans JP","Noto Sans CJK JP",sans-serif', 1.85),
    "ko": ('"Apple SD Gothic Neo","Malgun Gothic","Noto Sans KR","Noto Sans CJK KR",sans-serif', 1.8),
}


def _script(language):
    lowered = language.lower()
    if lowered.startswith("zh") and any(part in lowered for part in ("hant", "-tw", "-hk", "-mo")):
        return "zh-Hant"
    primary = lowered.split("-")[0]
    return {"ps": "ur", "ckb": "ar", "sd": "ar", "ug": "ar", "mr": "hi", "ne": "hi"}.get(primary, primary)


def type_tokens(voice, language):
    """Return the CSS custom properties for the type of one page."""
    head, weight, tracking, body = _VOICE_FONTS[voice]
    script = _SCRIPT_FONTS.get(_script(language))
    if script is None:
        return {"head": head, "body": body, "weight": str(weight), "track": tracking, "lead": "1.08", "leading": "1.6", "wide": "1.16" if voice == "poster" else "1.08"}
    stack, leading = script
    # Letter spacing breaks joined scripts, and tight lines cut their marks.
    return {"head": stack, "body": stack, "weight": str(min(weight, 800)), "track": "0", "lead": "1.35",
            "leading": str(leading), "wide": "1.08"}


LAYOUTS = ("wide", "board", "paper", "story", "card", "profile")

_BASE = """
*,*::before,*::after{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;scroll-behavior:smooth;scroll-padding-top:1rem}
body{margin:0;font:1.0625rem/var(--t-leading) var(--t-body);color:var(--ink);background:var(--bg);overflow-wrap:break-word}
h1,h2,h3,p,ul,ol,dl,dd,figure,blockquote,table,fieldset{margin:0;padding:0}
fieldset{border:0;min-width:0}
h1,h2,h3,.num,.logo{font-family:var(--t-head);font-weight:var(--t-weight);letter-spacing:var(--t-track);line-height:var(--t-lead);text-wrap:balance}
h1{font-size:calc(var(--fit,1)*clamp(2.35rem,1.35rem + 4.2vw,4.25rem))}
h2{font-size:clamp(1.65rem,1.25rem + 1.6vw,2.4rem)}
h3{font-size:1.2rem;letter-spacing:0;line-height:1.35}
p,li,dd,blockquote{text-wrap:pretty}
ul,ol{list-style:none}
a{color:inherit}
svg,img{display:block;max-width:100%}
.wrap{width:min(100% - 2.5rem,72rem);margin-inline:auto}
:focus-visible{outline:3px solid var(--focus);outline-offset:3px;border-radius:4px}
.skip{position:absolute;inset-inline-start:1rem;top:-6rem;z-index:9;background:var(--ink);color:var(--bg);padding:.75rem 1rem;border-radius:8px}
.skip:focus{top:1rem}
.hide{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap}
.soft{color:var(--soft)}
.todo{--mark:var(--warn-bg);background:var(--mark);box-shadow:0 0 0 .16em var(--mark),0 0 0 calc(.16em + 1px) #C98A0088;color:var(--warn);border-radius:.14em;margin-inline:.16em;font-weight:600;box-decoration-break:clone;-webkit-box-decoration-break:clone}
dt+dd:has(>.todo){margin-top:.3em}.num .todo{font-size:.52em;vertical-align:.22em;letter-spacing:0;line-height:1.5}
.btn.open,.links a.open{outline:2px dashed #C98A00;outline-offset:3px}.links a.open{outline-offset:1px}
h1 .todo,h2 .todo{background:linear-gradient(transparent 14%,var(--mark) 14% 88%,transparent 88%);box-shadow:none}
.long{--fit:.86}.longer{--fit:.74}
.fits{container-type:inline-size}.fits>span{display:block;font-size:min(1em,max(1rem,100cqi/var(--word)/var(--t-wide)))}
.btn{display:inline-flex;max-width:100%;overflow-wrap:anywhere;align-items:center;justify-content:center;min-height:48px;padding:.65rem 1.35rem;border-radius:var(--r-btn);font-weight:700;line-height:1.3;text-align:center;text-decoration:none;background:var(--main);color:var(--on-main);transition:background .15s,transform .15s}
.one{white-space:nowrap}
.btn:hover{background:color-mix(in srgb,var(--main) 86%,var(--ink))}
.btn:active{transform:translateY(1px)}
.btn.quiet{background:none;color:var(--ink);box-shadow:inset 0 0 0 2px var(--line)}
.btn.quiet:hover{box-shadow:inset 0 0 0 2px var(--soft)}
.actions{display:flex;flex-wrap:wrap;gap:.75rem;margin-top:1.75rem}.contact .actions:first-child{margin-top:0}
.eyebrow{font-weight:700;color:var(--lead);margin-bottom:.9rem}
.text>*+*{margin-top:1em}
.bullets{display:grid;gap:.6rem}.bullets li{display:grid;grid-template-columns:auto minmax(0,1fr);gap:.7rem;overflow-wrap:anywhere}
.bullets svg{margin-top:.28em;color:var(--lead)}.bullets i{width:.5rem;height:.5rem;border-radius:50%;background:var(--main);margin:.6em .25rem 0 .1rem}
.icon{width:1.5rem;height:1.5rem;flex:none}
.art{width:100%;height:auto;border-radius:var(--r-big)}
.photo{width:100%;height:auto;border-radius:var(--r-big);object-fit:cover;background:var(--tint)}
.cap{color:var(--soft);font-size:.95rem;margin-top:.7rem}
.chip{display:inline-flex;align-items:center;gap:.4em;border-radius:99px;padding:.16em .7em .16em .5em;font-size:.92em;font-weight:650;white-space:nowrap;background:var(--tint);color:var(--ink)}.chip:not(.good,.warn,.bad){box-shadow:inset 0 0 0 1px var(--mute)}
.chip svg{width:1em;height:1em}
.chip.good{background:var(--good-bg);color:var(--good)}.chip.warn{background:var(--warn-bg);color:var(--warn)}.chip.bad{background:var(--bad-bg);color:var(--bad)}
.tag{display:inline-block;background:var(--accent);color:var(--on-accent);border-radius:99px;padding:.14rem .75rem;font-weight:700;font-size:.88rem;line-height:1.5}
footer{color:var(--soft);font-size:.95rem;padding-block:1.75rem 2.25rem}
footer .wrap{display:flex;flex-wrap:wrap;gap:.35rem 1.5rem;justify-content:space-between}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}.btn{transition:none}}
@media(forced-colors:active){.chart i,.meter,.bullets i,.goal .bar,.linebox .dot{forced-color-adjust:none;background:CanvasText!important}.chart .quiet-fill i,.chart i.quiet-fill,.chart .calm-fill i,.goal .bar,.chart .parts i:nth-child(even),.chart .sharelist li:nth-child(even) i{background:GrayText!important}.goal .bar i{background:CanvasText!important}.linebox .line{stroke:CanvasText}.card,.btn,.numbers>div,.quiz label,.links a,.node,.note,.caution,.grid>.panel{border:1px solid}}
"""

_SECTIONS = """
:where(.cards,.numbers,.facts,.menu,.gallery,.people,.two,.side,.hero,.halves,.beside,.big,.note,.steps>li,.timeline>li,.node)>*{min-width:0}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,16rem),1fr));gap:1.25rem}
@media print,(min-width:46rem){.cards.n3{grid-template-columns:repeat(3,1fr)}.cards.n4{grid-template-columns:1fr 1fr}.numbers.n6{grid-template-columns:repeat(3,1fr)}}
.card{background:var(--panel);border-radius:var(--r-card);padding:1.6rem;display:flex;flex-direction:column;gap:.5rem;box-shadow:0 0 0 1px var(--line)}
.card>.icon{color:var(--lead);width:1.75rem;height:1.75rem;margin-bottom:.35rem}
.card p{color:var(--soft)}
.card .btn{margin-top:auto}
.card .art,.card .photo{border-radius:calc(var(--r-card) - .5rem);margin:-.6rem -.6rem .6rem;width:calc(100% + 1.2rem);max-width:none;aspect-ratio:16/11;object-fit:cover}
.price .num{font-size:2.5rem;line-height:1.1;display:flex;flex-wrap:wrap;align-items:baseline;gap:.15em .3em}
.price .num small{font:600 1rem/1.4 var(--t-body);letter-spacing:0;color:var(--soft)}
.price .tag{align-self:flex-start}
.price .bullets{margin-block:.5rem 1rem}
.price.strong{background:var(--deep);color:var(--on-deep);box-shadow:none}
.price.strong p,.price.strong .num small{color:var(--on-deep-soft)}
.price.strong>.icon,.price.strong .bullets svg{color:var(--accent)}
.price.strong .btn{background:var(--accent);color:var(--on-accent)}
.menu{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,21rem),1fr));gap:0 3.5rem}
.menu li{display:grid;grid-template-columns:1fr auto;gap:.1rem 1.25rem;padding-block:1rem;border-bottom:1px solid var(--line);align-content:start}
@media(min-width:46rem){.menu.even{grid-template-columns:1fr 1fr}}
.menu b{font-size:1.12rem;font-variant-numeric:tabular-nums lining-nums;max-width:min(24rem,58vw);text-align:end}.menu small{color:var(--soft);font-weight:600}.menu p{color:var(--soft);max-width:44ch}.menu .tag{margin-inline-start:.4rem;white-space:nowrap}
.links{display:grid;gap:.85rem}.links a{display:flex;align-items:center;gap:1rem;min-height:3.75rem;padding:.8rem 1.25rem;border-radius:var(--r-card);background:var(--panel);box-shadow:inset 0 0 0 1.5px var(--line);font-weight:700;text-decoration:none;text-align:start;transition:background .15s}
.links a:hover{background:var(--tint);box-shadow:inset 0 0 0 1.5px var(--soft)}.links span{flex:1;min-width:0;overflow-wrap:anywhere}.links small{display:block;font-size:.98rem;font-weight:400;color:var(--soft)}
.links .icon{color:var(--lead)}.links .icon:last-child{width:1.2rem;color:var(--soft)}[dir=rtl] .links .icon:last-child{transform:scaleX(-1)}
.steps>li{display:grid;grid-template-columns:3.1rem 1fr;padding-block:1.35rem;border-top:1px solid var(--line)}
.steps>li:first-child{border-top:0;padding-top:0}
.steps .n{font:var(--t-weight) 1.7rem/1.1 var(--t-head);color:var(--lead)}
.steps p{color:var(--soft);margin-top:.25rem}
.timeline>li{display:grid;grid-template-columns:minmax(6.5rem,.32fr) 1fr;gap:.25rem 2rem;padding-bottom:1.9rem;position:relative}
.timeline.bare>li,.timeline.bare>li:last-child{grid-template-columns:1fr;padding-inline-start:7px}.timeline.bare .when{display:none}
.timeline .when{font-weight:700;color:var(--lead);font-variant-numeric:tabular-nums}
.timeline .what{border-inline-start:2px solid var(--line);padding-inline-start:1.75rem;margin-bottom:-1.9rem;padding-bottom:1.9rem;position:relative}
.timeline .what::before{content:"";position:absolute;inset-inline-start:-7px;top:.45rem;width:12px;height:12px;border-radius:50%;background:var(--main);box-shadow:0 0 0 4px var(--here,var(--bg))}
.timeline>li:last-child .what{border-color:transparent;margin-bottom:0;padding-bottom:0}.timeline>li:last-child{padding-bottom:0}
.timeline p{color:var(--soft);margin-top:.2rem}.timeline .bullets{margin-top:.6rem;color:var(--soft)}
.keep{display:inline-block;max-width:100%}
.numbers{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,11.5rem),1fr));gap:1.25rem}
.numbers>div{background:var(--panel);border-radius:var(--r-card);padding:1.25rem 1.4rem;box-shadow:0 0 0 1px var(--line)}
.numbers dt{color:var(--soft);font-weight:600;font-size:1rem}
.numbers .num{font-size:clamp(1.9rem,1.5rem + 1.2vw,2.5rem);line-height:1.2;margin-block:.2rem .3rem;overflow-wrap:anywhere}
.numbers.mid .num{font-size:clamp(1.6rem,1.35rem + .8vw,2.05rem)}.numbers.long .num{font-size:clamp(1.25rem,1.15rem + .5vw,1.55rem)}
.numbers .change{font-weight:650;font-size:.98rem;display:flex;align-items:flex-start;gap:.35rem;color:var(--soft)}
.numbers .change svg{width:1.05em;height:1.05em;flex:none;margin-top:.24em}
.numbers .change.good{color:var(--good)}.numbers .change.bad{color:var(--bad)}
.tablewrap{overflow-x:auto}
table{border-collapse:collapse;width:100%;font-size:1rem}
th,td{text-align:start;padding:.8rem .75rem;border-bottom:1px solid var(--line);vertical-align:top}
th:first-child,td:first-child{padding-inline-start:0}th:last-child,td:last-child{padding-inline-end:0}
thead th{color:var(--soft);font-size:.94rem;font-weight:650;vertical-align:bottom;border-bottom-color:var(--soft)}
tfoot>tr>*{border-bottom:0;border-top:2px solid var(--ink);font-weight:700;font-size:1.15rem}
tfoot>.part>*,tfoot>.mid>*{font-weight:400;font-size:1rem;border-top:1px solid var(--line)}tfoot>.mid>*{font-weight:700;border-top-color:var(--soft)}.summed tbody th{font-weight:500}
.work{display:flex;justify-content:space-between;gap:0 1.5rem}.calc{color:var(--soft);font-weight:400;white-space:nowrap;font-variant-numeric:tabular-nums}@media(max-width:40rem){.work{display:block}.calc{display:block;white-space:normal}}
tbody th{font-weight:650}tbody .group th{padding-top:1.5rem;color:var(--soft)}tbody tr:last-child>*{border-bottom:0}
.r{text-align:end;font-variant-numeric:tabular-nums lining-nums}
td .meter{display:block;height:8px;border-radius:4px;background:var(--main);margin-top:.5rem;min-width:2px}
td.r .meter{margin-inline-start:auto}
.versus th,.versus td{text-align:center;padding-inline:.6rem;border-inline:0}.versus th:first-child{text-align:start}
.versus thead th{color:var(--ink);font-size:1.05rem}
.versus .pick{background:var(--wash)}.versus thead .pick{border-start-start-radius:var(--r-card);border-start-end-radius:var(--r-card)}
.versus tbody tr:last-child .pick{border-end-start-radius:var(--r-card);border-end-end-radius:var(--r-card)}
.versus .whole>*{font-weight:750;border-top:2px solid var(--soft)}
.versus .icon{margin-inline:auto}.versus .yes{color:var(--good)}.versus .no{color:var(--soft)}
.versus .tag{display:block;width:fit-content;margin:0 auto .35rem;white-space:nowrap}
.verdict{margin-top:1.4rem;font-size:1.1rem}
.quote{max-width:46rem}.quote blockquote{font:var(--t-weight) clamp(1.35rem,1.1rem + 1.2vw,1.95rem)/1.4 var(--t-head);letter-spacing:var(--t-track);text-wrap:balance}
.quote figcaption{margin-top:1.1rem;display:flex;align-items:center;gap:.85rem;color:var(--soft)}.quote figcaption b{color:var(--ink);display:block}
.face{width:3rem;height:3rem;border-radius:50%;display:grid;place-items:center;flex:none;background:var(--wash);color:var(--ink);font-weight:700;object-fit:cover}
.note{display:grid;grid-template-columns:auto 1fr;gap:1rem;border-radius:var(--r-card);padding:1.35rem 1.5rem;background:var(--tint)}
.note .icon{color:var(--lead);margin-top:.1rem}.note h2,.note h3{font-size:1.15rem;margin-bottom:.25rem;letter-spacing:0}
.note.good{background:var(--good-bg)}.note.warn{background:var(--warn-bg)}.note.bad{background:var(--bad-bg)}
.note.good .icon{color:var(--good)}.note.warn .icon{color:var(--warn)}.note.bad .icon{color:var(--bad)}
.big{display:grid;grid-template-columns:auto 1fr;gap:.5rem 1.75rem;align-items:center;background:var(--accent);color:var(--on-accent);border-radius:var(--r-big);padding:1.75rem 2rem}
.big .num{font-size:clamp(2.6rem,2rem + 3.2vw,4.4rem);line-height:1.1}.big p{font-size:1.15rem;max-width:44ch}
.faq details{border-bottom:1px solid var(--line)}
.faq summary{overflow-wrap:anywhere;cursor:pointer;font-weight:700;padding:1.05rem 0;list-style:none;display:flex;justify-content:space-between;gap:1rem;align-items:flex-start}
.faq summary::-webkit-details-marker{display:none}
.faq summary::after{content:"";width:.6rem;height:.6rem;flex:none;margin:.42em .3em 0;border:solid var(--lead);border-width:0 2.5px 2.5px 0;transform:rotate(45deg);transition:transform .15s}
.faq details[open] summary::after{transform:translateY(.25rem) rotate(225deg)}
.faq details>div{padding-bottom:1.25rem;color:var(--soft);max-width:62ch}
.quiz{display:grid;gap:1.25rem}.quiz fieldset{background:var(--panel);border-radius:var(--r-card);padding:1.5rem;box-shadow:0 0 0 1px var(--line)}
.quiz legend{float:left;width:100%;font-weight:700;font-size:1.12rem;margin-bottom:.9rem}.quiz .opts{clear:both;display:grid;gap:.55rem;grid-auto-columns:minmax(0,1fr)}.quiz label span{min-width:0;overflow-wrap:anywhere}
@media screen and (min-width:44rem){.quiz.short .opts{grid-auto-flow:column;grid-auto-columns:minmax(0,1fr)}.quiz.pairs .opts{grid-template-columns:repeat(2,minmax(0,1fr))}}
.quiz label{display:flex;gap:.7rem;align-items:center;min-height:48px;padding:.55rem .9rem;border-radius:calc(var(--r-card) - .4rem);box-shadow:inset 0 0 0 1.5px var(--line);cursor:pointer}
.quiz label:hover{box-shadow:inset 0 0 0 1.5px var(--soft)}
.quiz input,.checks input{accent-color:var(--main);width:1.2rem;height:1.2rem;flex:none;margin:0}
.quiz input{appearance:none;border:2px solid var(--soft);border-radius:50%;background:var(--panel)}.quiz input:checked{border-color:currentColor;background:radial-gradient(currentColor 0 45%,transparent 50%)}
.quiz .mark{margin-inline-start:auto;display:none;font-weight:700}.quiz .mark svg{width:1.3rem;height:1.3rem}
.quiz fieldset:has(input:checked) .ok{background:var(--good-bg);color:var(--good);box-shadow:inset 0 0 0 1.5px var(--good)}
.quiz label:not(.ok):has(input:checked){background:var(--bad-bg);color:var(--bad);box-shadow:inset 0 0 0 1.5px var(--bad)}
.quiz fieldset:has(input:checked) .ok .mark,.quiz label:has(input:checked) .mark{display:block}
.quiz .why{display:none;margin-top:1rem}.quiz fieldset:has(input:checked) .why{display:block}
.solved{display:none}@media print{.solved{display:grid;gap:.35rem;break-before:page;padding-top:1rem}}
.checks{display:grid;gap:.15rem}.checks label{overflow-wrap:anywhere;display:grid;grid-template-columns:auto minmax(0,1fr);gap:.85rem;align-items:start;padding:.6rem 0;cursor:pointer;border-bottom:1px solid var(--line)}
.checks li:last-child label{border-bottom:0}.checks input{margin-top:.24em}
.checks input:checked+span{color:var(--soft);text-decoration:line-through}
.checks small{display:block;font-size:.96rem;color:var(--soft)}
.facts{display:grid;gap:1rem 2rem;grid-template-columns:repeat(auto-fit,minmax(min(100%,13rem),1fr))}
.facts dt{color:var(--soft);font-size:.96rem;font-weight:600}.facts dd{font-weight:650;font-size:1.08rem}
.gallery{display:grid;gap:1.5rem 1.25rem;grid-template-columns:repeat(auto-fit,minmax(min(100%,17rem),1fr))}
.gallery .art,.gallery .photo{aspect-ratio:4/3;object-fit:cover;border-radius:var(--r-card)}
.gallery h3{margin-top:.85rem}.gallery p{color:var(--soft)}
.people{display:grid;gap:1.5rem;grid-template-columns:repeat(auto-fit,minmax(min(100%,15rem),1fr))}
.people li{overflow-wrap:anywhere;display:grid;grid-template-columns:auto minmax(0,1fr);gap:1rem;align-items:start}.people .face{width:3.5rem;height:3.5rem}
.people p{color:var(--soft)}
.tags{display:flex;flex-wrap:wrap;gap:.5rem}.tags li{background:var(--tint);border-radius:99px;padding:.3rem .95rem;font-weight:600;max-width:100%;overflow-wrap:anywhere}
.flow{display:grid;gap:1rem}
.node{background:var(--panel);border-radius:var(--r-card);padding:1.1rem 1.25rem;box-shadow:0 0 0 1px var(--line);display:grid;grid-template-columns:auto 1fr;gap:.2rem .85rem;align-items:center}
.node .n{width:2.1rem;height:2.1rem;border-radius:50%;background:var(--main);color:var(--on-main);display:grid;place-items:center;font-weight:700}
.node p{grid-column:1/-1;color:var(--soft);font-size:1rem;line-height:1.5}
.flow li{position:relative}
.flow li+li::before{content:"";position:absolute;inset-inline-start:2.05rem;top:-1rem;height:1rem;border-inline-start:3px solid var(--main)}
.cycle .arrows,.cycle .core,.cycle .arrows+li::before,.cycle .core+li::before{display:none}
.again p{color:var(--soft);font-weight:600;padding-inline-start:1.25rem}
.two{display:grid;grid-template-columns:1fr 1fr;gap:3rem;align-items:center}
.contact dl{display:grid;gap:1rem}.contact dt{font-weight:700}.contact dd{color:var(--on-band-soft)}
@media print,(min-width:56rem){
.flow.line{grid-auto-flow:column;grid-auto-columns:1fr;gap:2.25rem}
.flow.line .node{height:100%;align-content:start}
.flow.line li+li::before{inset-inline-start:-1.85rem;top:2.05rem;width:1.45rem;height:0;border:0;border-top:3px solid var(--main)}
.flow.line li+li::after{content:"";position:absolute;inset-inline-start:-.95rem;top:1.8rem;width:.65rem;height:.65rem;border:solid var(--main);border-width:3px 3px 0 0;transform:rotate(45deg)}
[dir=rtl] .flow.line li+li::after{transform:rotate(-135deg)}
.flow.cycle{display:block;position:relative;aspect-ratio:16/10}
.cycle li{position:absolute;width:min(19rem,34%);transform:translate(-50%,-50%);left:var(--x);top:var(--y)}
.cycle.six li[style]{width:30%}.cycle li::before{display:none}.flow.cycle .again{width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}
.cycle .arrows{display:block;position:absolute;inset:0;transform:none;width:100%;height:100%;color:var(--main)}
.cycle .core{display:block;position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);width:27%}
.cycle .core .art{border-radius:50%;aspect-ratio:1;object-fit:cover}
}
@media(max-width:40rem){
.stack .chip{justify-self:start}.stack tfoot{display:block;width:100%}.stack tfoot tr{display:flex;justify-content:space-between;gap:1rem}.stack tfoot tr{border-top:2px solid var(--ink)}.stack tfoot .part{border-top:1px solid var(--line)}.stack tfoot tr>*{border:0;padding:0}.stack td:empty{display:none}.stack tfoot td{display:block}.stack tfoot td::before{content:none}.stack thead{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}
.stack,.stack tbody,.stack tr,.stack th,.stack td{display:block}.stack tbody tr{display:flex;flex-direction:column}.stack tbody th{order:-1}
.stack tr{padding-block:.9rem;border-bottom:1px solid var(--line)}.stack tr:last-child{border-bottom:0}
.stack tbody th{padding:0 0 .35rem;border:0;font-size:1.1rem}
.stack td{display:grid;grid-template-columns:minmax(6rem,.7fr) 1fr;gap:1rem;padding:.2rem 0;border:0;text-align:start}
.stack td::before{content:attr(data-label);color:var(--soft)}
.stack td.r .meter{margin-inline-start:0}
.big{grid-template-columns:1fr;padding:1.5rem}
.two{grid-template-columns:1fr;gap:1.5rem}
.timeline>li,.timeline>li:last-child{grid-template-columns:1fr;gap:0;border-inline-start:2px solid var(--line);margin-inline-start:6px;padding:0 0 1.6rem;padding-inline-start:1.4rem}
.timeline>li:last-child{border-color:transparent;padding-bottom:0}
.timeline .what,.timeline>li:last-child .what{border:0;margin:0;padding:0}
.timeline .what::before{inset-inline-start:calc(-1.4rem - 7px);top:-1.25rem}
.timeline .when:empty+.what::before{top:.45rem}
.versus th,.versus td{padding-inline:.35rem;font-size:.95rem}.versus thead th{font-size:.9rem}
.versus th:first-child{padding-inline-start:0}.versus .tag{white-space:normal;padding-inline:.3rem;font-size:.84rem;line-height:1.25}
}
"""

# What only some pages hold, by the mark in the page that calls for its rules.
PARTS = {
    # A mail address becomes a little smaller before it takes two lines. --w is how wide it is, --room how wide its place.
    'class="mail"': """
.mail,.mail .keep{text-decoration:inherit}.mail{display:inline-block;max-width:100%;font-size:min(1em,max(.84em,(var(--room,100vw - 3rem))/var(--w)))}
.actions{container-type:inline-size}.btn .mail{--room:100cqi - 2.8rem}.halves aside :is(.contact dl,.facts){container-type:inline-size;--room:100cqi}
@media print{.btn .mail{--room:100cqi}}
""",
    # The warning that belongs to one step.
    'class="caution"': """
.caution{display:flex;gap:.6rem;margin-top:.75rem;padding:.65rem .9rem;border-radius:calc(var(--r-card) - .4rem);background:var(--warn-bg);line-height:1.5}
.caution .icon{color:var(--warn);width:1.25rem;height:1.25rem;margin-top:.12rem}.caution :is(p,li){color:var(--ink);font-size:1rem;margin:0}.node .caution{grid-column:1/-1;margin-top:.4rem}
""",
    # A line to write on by hand.
    'class="ruled"': """
.ruled{display:inline-block;width:min(100%,17rem);max-width:100%;height:2.1em;border-bottom:1.5px solid var(--soft)}.text .ruled{width:28rem}.text .ruled+br{display:none}
""",
    # The place of a photo that is still to come. Nobody wants to print an empty one, and on a CV a photo can be glued into it.
    'class="art frame"': """
.frame{display:grid;place-content:center;justify-items:center;gap:.3rem;padding:1rem;aspect-ratio:16/11;background:var(--tint);color:var(--soft);outline:2px dashed var(--mute);outline-offset:-.7rem;font:600 1rem/1.4 var(--t-body);text-align:center}
.frame .icon{width:2rem;height:2rem;stroke-width:1.5}.tinted .frame{background:var(--panel)}
.face .frame{width:100%;height:100%;aspect-ratio:1;padding:0;border-radius:50%;outline:0;background:none;color:inherit}.face .frame>span{display:none}html .hero .face .frame{font-size:1rem}html .hero .face .frame>span{display:block}
html .sheet .hero>figure .frame{width:min(100% - 3rem,21rem);margin:2.25rem auto 0;border-radius:var(--r-card)}
@media(max-width:40rem){html .hero>figure .frame{max-height:11rem}}
@media print{.frame{background:none!important}html .sheet .hero>figure:has(.frame){display:none}}
html .sheet .hero>.mast+figure .frame{margin:0 auto}@media screen{html .sheet .hero>.mast+figure .frame{width:min(100%,17rem)}}
""",
}
# Where a phone is too narrow for a comparison as a table, every row is a block: what is compared, and below it each option with its value.
_COMPARED = """
@media screen and (max-width:%.1frem){
.versus,.versus tbody,.versus tr,.versus tbody th{display:block}.versus thead{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%%)}
.tablewrap:has(>.versus){overflow:visible}.tablewrap[data-pick]::before{content:attr(data-pick);display:inline-block;background:var(--accent);color:var(--on-accent);border-radius:1rem;padding:.2rem .85rem;font-weight:700;font-size:.95rem;margin-bottom:.9rem}
.versus tbody tr{padding-block:.85rem;border-top:1px solid var(--line)}.versus tbody tr:first-child{border-top:0!important;padding-top:0}.versus tbody .whole{border-top:2px solid var(--soft)}.versus tbody .whole>*{border-top:0}
.versus tbody th{padding:0 0 .3rem;border:0;font-size:1.1rem}.versus tbody td{display:grid;grid-template-columns:minmax(0,.9fr) minmax(0,1fr);gap:1rem;margin-inline:-.65rem;padding:.3rem .65rem;border:0;font-size:1rem;text-align:start}
.versus td::before{content:attr(data-label);color:var(--soft)}.versus tbody tr .pick{border-radius:.6rem;font-weight:650}.versus .pick::before{color:var(--ink)}.versus .icon{margin-inline:0}
}
"""


def compare_css(width):
    """The rules for a comparison that needs a screen of ``width`` rem to be a table."""
    return _COMPARED % min(width, 40)


# Every layout sets its own first screen, width and rhythm. The section markup stays the same.
_LAYOUT = {
    "wide": """
:root{--r-btn:99px;--r-card:18px;--r-big:26px}
.top{display:flex;align-items:center;gap:1rem 1.75rem;padding-block:1.1rem}
.logo{font-size:1.25rem;text-decoration:none;margin-inline-end:auto}
.top nav{display:flex;gap:1.6rem}.top nav a{text-decoration:none;font-weight:600;padding-block:.7rem}.top nav a:hover{text-decoration:underline;text-underline-offset:.3em}
.hero{display:grid;grid-template-columns:1fr 1.08fr;gap:3.5rem;align-items:center;padding-block:2.25rem 4.5rem}
.hero.bare{grid-template-columns:minmax(0,46rem);padding-block:4rem}
.hero .lede{font-size:1.2rem;color:var(--soft);margin-top:1.25rem;max-width:36ch}.hero.bare .lede{max-width:52ch}
.fine{margin-top:1.1rem;color:var(--soft);font-size:.98rem}
section{padding-block:4.5rem}section+section:not(.tinted,.contact){padding-top:0}.tinted+section{padding-top:4.5rem!important}
.tinted{background:var(--tint);--here:var(--tint)}.tinted .tags li,.tinted .note:not(.good,.warn,.bad),.tinted .chip:not(.good,.warn,.bad){background:var(--panel)}.contact .bullets i{background:currentColor}.tinted+.tinted{padding-top:0}
.sec-head{margin-bottom:2rem;max-width:46rem}.sec-head p{color:var(--soft);margin-top:.6rem;font-size:1.1rem}
.side{display:grid;grid-template-columns:1fr 1.5fr;gap:3.5rem}.side .sec-head{margin:0}
.contact{background:var(--band);color:var(--on-band)}
.contact .wrap{display:grid;grid-template-columns:1.4fr 1fr;gap:3rem;align-items:center}
.contact .sec-head{margin:0}.contact .sec-head p{color:var(--on-band-soft);margin-top:.75rem}
.contact .btn{background:var(--band-btn);color:var(--on-band-btn)}.contact .btn:hover{background:color-mix(in srgb,var(--band-btn) 88%,#fff)}
.contact :focus-visible{outline-color:var(--on-band)}.contact .todo{--mark:#FFF1CC;color:#7A4B00}
@media screen and (max-width:56rem){.top{flex-wrap:wrap}.top nav{order:3;width:100%;flex-wrap:wrap;gap:0 1.4rem}.top nav a{padding-block:.4rem}.hero,.side,.contact .wrap{grid-template-columns:minmax(0,1fr);gap:1.75rem}
.hero{padding-block:.5rem 3rem}.hero>figure{order:-1}.hero .art{max-height:17rem;object-fit:cover}section{padding-block:3rem}.tinted+section{padding-top:3rem!important}.hero .lede{max-width:none}}
""",
    "board": """
:root{--r-btn:10px;--r-card:14px;--r-big:16px}
body{background:var(--tint)}h1{font-size:calc(var(--fit,1)*clamp(1.9rem,1.45rem + 1.7vw,2.75rem))}h2{font-size:1.2rem;letter-spacing:0}
.top{background:var(--panel);border-bottom:1px solid var(--line)}.top .wrap{display:flex;flex-wrap:wrap;align-items:center;gap:.4rem 1rem;padding-block:.95rem}
.logo{font-size:1.08rem;text-decoration:none;margin-inline-end:auto;display:flex;align-items:center;gap:.65rem}
.logo i{width:1.9rem;height:1.9rem;border-radius:9px;background:var(--main);color:var(--on-main);display:grid;place-items:center;font-style:normal}
.period{color:var(--soft);font-weight:600}
.hero{padding-block:2.5rem 1.75rem}.hero>div{max-width:52rem}.hero .lede{font-size:1.12rem;color:var(--soft);margin-top:.7rem}
.grid{display:grid;grid-template-columns:repeat(12,minmax(0,1fr));gap:1.25rem;align-items:stretch}
.grid>section{grid-column:span 12}.grid>.w7{grid-column:span 7}.grid>.w5{grid-column:span 5}.grid>.w6{grid-column:span 6}
.grid>.panel{background:var(--panel);border-radius:var(--r-card);padding:1.5rem 1.6rem;box-shadow:0 0 0 1px var(--line);--here:var(--panel)}
@media(min-width:52rem){.grid>.w5:has(>.tablewrap),.grid>.w7:has(>.tablewrap),.grid>.w6:has(>.tablewrap){display:flex;flex-direction:column}.grid>section>.tablewrap{flex:1}.grid>section>.tablewrap>table{height:100%}}
.sec-head{margin-bottom:1.1rem}.sec-head p{color:var(--soft);margin-top:.15rem;font-size:1rem}
.grid .cards .card:not(.strong),.grid .quiz fieldset{background:var(--tint);box-shadow:none}
.grid .contact dd{color:var(--soft)}.grid .note:not(.good,.warn,.bad){background:var(--panel)}.grid tbody :is(th,td):has(.meter),.grid tbody tr:has(.meter)>*{vertical-align:middle}
.steps>li{padding-block:.9rem;grid-template-columns:2.4rem 1fr}.steps .n{font-size:1.25rem}
main{padding-bottom:3rem}
@media screen and (max-width:56rem){.grid>.w7,.grid>.w5,.grid>.w6{grid-column:span 12}.hero{padding-block:1.75rem 1.35rem}}
@media(max-width:40rem){.numbers{grid-template-columns:1fr 1fr;gap:.75rem}.numbers>div:last-child:nth-child(odd){grid-column:1/-1}.numbers>div{padding:1rem}.numbers .num{font-size:1.6rem}.numbers.mid .num{font-size:1.4rem}.numbers.long{grid-template-columns:1fr}.numbers.long .num{font-size:1.4rem}.grid{gap:1rem}.grid>.panel{padding:1.25rem 1.1rem}}
""",
    "paper": """
:root{--r-btn:8px;--r-card:12px;--r-big:12px}
.wrap{width:min(100% - 2.5rem,50rem)}
body::before{content:"";display:block;height:8px;background:var(--main)}
h1{font-size:calc(var(--fit,1)*clamp(2.1rem,1.45rem + 2.7vw,3.2rem));line-height:max(var(--t-lead),1.14)}h2{font-size:clamp(1.4rem,1.2rem + .7vw,1.7rem)}
.top{display:flex;flex-wrap:wrap;gap:.3rem 1.25rem;padding-block:2.75rem 0;font-weight:600}.logo{font:inherit;font-weight:700;letter-spacing:0;text-decoration:none}.period{color:var(--soft)}
.hero{padding-block:1.35rem 2.5rem}.hero .lede{font-size:1.2rem;color:var(--soft);margin-top:1rem;max-width:58ch}.hero figure{margin-top:2rem}
section{padding-block:0 3rem}.sec-head{margin-bottom:1.1rem}.sec-head p{color:var(--soft);margin-top:.4rem;max-width:62ch}
.numbers{gap:0;border-block:1px solid var(--line)}.numbers>div{background:none;box-shadow:none;border-radius:0;padding:1.25rem 1.35rem;border-inline-start:1px solid var(--line)}
.numbers>div:first-child{border-inline-start:0;padding-inline-start:0}
.contact dd{color:var(--soft)}.contact>.wrap{background:var(--tint);border-radius:var(--r-big);padding:2rem 2.25rem;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,16rem),1fr));gap:1.75rem 3rem;align-items:center}.contact .sec-head{margin:0}
footer{border-top:1px solid var(--line);margin-top:.5rem}footer .wrap{padding-top:1.25rem}
@media(max-width:40rem){.top{padding-top:1.5rem}.numbers>div,.numbers>div:first-child{padding:1rem 0;border-inline-start:0}.numbers>div+div{border-top:1px solid var(--line)}}
""",
    "story": """
:root{--r-btn:99px;--r-card:18px;--r-big:26px}
.wrap{width:min(100% - 2.5rem,60rem)}
body{font-size:1.125rem}
.top{display:flex;flex-wrap:wrap;gap:.25rem 1.25rem;padding-block:2.25rem 0;font-weight:650;color:var(--soft)}.logo{font:inherit;letter-spacing:0;font-weight:700;color:var(--lead);text-decoration:none}
.hero{padding-block:1.75rem 3.5rem;display:grid;grid-template-columns:1fr 1.06fr;gap:3rem;align-items:center}.hero h1{font-size:calc(var(--fit,1)*clamp(2.2rem,1.4rem + 2.6vw,3.35rem))}
.hero.bare{grid-template-columns:minmax(0,46rem);padding-block:1.1rem 2.75rem}.hero.bare h1{font-size:calc(var(--fit,1)*clamp(2.35rem,1.35rem + 4.2vw,4.25rem))}
.hero .lede{font-size:1.22rem;color:var(--soft);margin-top:1.1rem;max-width:56ch}
section{padding-block:0 3.75rem}.sec-head{margin-bottom:1.6rem;max-width:46rem}.sec-head p{color:var(--soft);margin-top:.5rem}
.text{max-width:62ch}.contact dd{color:var(--soft)}
.contact>.wrap{background:var(--tint);border-radius:var(--r-big);padding:2rem 2.25rem;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,16rem),1fr));gap:1.75rem 3rem;align-items:center}.contact .sec-head{margin:0}
footer{border-top:1px solid var(--line)}
@media screen and (max-width:52rem){.hero{grid-template-columns:minmax(0,1fr);gap:1.75rem}}
@media(max-width:40rem){.top{padding-top:1.4rem}.hero{padding-block:1rem 2.25rem}.hero .lede{font-size:1.15rem}section{padding-bottom:2.75rem}}
""",
    "card": """
:root{--r-btn:99px;--r-card:16px;--r-big:28px}
body{background:var(--band);min-height:100vh;display:grid;place-items:center;padding:clamp(0rem,4vw,3.5rem) 0}
.sheet p,.sheet dd,.sheet .what{text-wrap:balance}.sheet{background:var(--bg);width:min(100%,43rem);text-align:center;overflow:hidden;box-shadow:0 30px 80px -30px rgb(0 0 0/.5)}
.wrap{width:min(100% - 3rem,34rem)}
.hero{padding-block:0 2rem}.hero>figure .art,.hero>figure .photo{border-radius:0;width:100%}
.hero>.wrap{padding-top:2.25rem}.eyebrow{margin-bottom:.75rem;font-size:1.3rem;line-height:1.35}h1{font-size:calc(var(--fit,1)*clamp(2.5rem,1.8rem + 4vw,4.2rem))}
.hero .lede{font-size:1.2rem;color:var(--soft);margin-top:1rem}.hero .actions{justify-content:center}.hero .btn{font-size:1.3rem}@media print{html .sheet .contact .btn[data-to]{font-size:1.5rem;line-height:1.5}html .sheet .hero .btn[data-to]{font-size:2.1rem;line-height:1.3;text-align:center}html .sheet .contact dl :is(dt,dd){font-size:1.15rem;color:var(--ink)!important}}
section{padding-block:0 2.25rem}.sec-head{margin-bottom:1rem}h2{font-size:1.5rem}.sec-head p{color:var(--soft);margin-top:.35rem}
.facts{display:block;border-block:1px solid var(--line);text-align:center}.facts>div{padding-block:.95rem}.facts>div+div{border-top:1px solid var(--line)}.facts dd{font:var(--t-weight) 1.4rem/1.35 var(--t-head)}
.timeline,.steps,.faq,.bullets,.checks,.note,.gallery,.cards,.chart,.people,.quiz,.menu{text-align:start}.timeline,.bullets{width:max-content;max-width:100%;margin-inline:auto}.note .bullets{margin-inline:0}
@media(min-width:40.01rem){.timeline>li{grid-template-columns:minmax(3.5rem,auto) 1fr;gap:.25rem 1.5rem}
@supports(grid-template-columns:subgrid){.timeline{display:grid;grid-template-columns:auto auto;column-gap:1.5rem}.timeline>li,.timeline>li:last-child{grid-column:1/-1;grid-template-columns:subgrid}}}
.facts.pair{display:grid;grid-template-columns:1fr 1fr;gap:0}.facts.pair>div{padding-inline:.5rem}.facts.pair>div:nth-child(2){border-top:0}.facts.pair>div:last-child:nth-child(odd){grid-column:1/-1}.facts.pair dd{font-size:1.2rem}
@media print{.facts.later{display:grid;grid-template-columns:1fr 1fr;gap:0}.facts.later>div{padding-inline:.5rem}.facts.later>div:nth-child(2){border-top:0}.facts.later>div:last-child:nth-child(odd){grid-column:1/-1}.wrap{width:min(100%,43rem)}}
.big{grid-template-columns:1fr;justify-items:center;gap:.35rem}
.contact dl{gap:.75rem}.contact .actions+dl,.contact div+dl{margin-top:1.4rem}.contact dd{color:var(--soft)}.contact .actions,.quote figcaption{justify-content:center}.quote figcaption{text-align:start}
footer .wrap{justify-content:center}.sheet p a[href^="tel:"]{font-size:1.25em;font-weight:700;white-space:nowrap}
@media(min-width:43rem){.sheet{border-radius:var(--r-big)}}
""",
    "profile": """
:root{--r-btn:10px;--r-card:14px;--r-big:18px}
.wrap{width:min(100% - 2.5rem,64rem)}h2{font-size:1.45rem}h1{font-size:calc(var(--fit,1)*clamp(2.2rem,1.6rem + 2.6vw,3.4rem))}
.top{display:none}
.hero{display:grid;grid-template-columns:auto 1fr;gap:2.25rem;align-items:center;padding-block:3.25rem 2.5rem}.hero>div:only-child{grid-column:1/-1}
.hero .face,.hero .photo,.hero .art{width:9.5rem;height:9.5rem;border-radius:50%;object-fit:cover;font-size:3.1rem}
.hero .role{font-size:1.25rem;font-weight:650;color:var(--lead);margin-top:.35rem}.hero .lede{color:var(--soft);margin-top:.8rem;max-width:58ch;font-size:1.12rem}.hero .actions{margin-top:1.25rem}
.reach{display:flex;flex-wrap:wrap;gap:.7rem 2.25rem;margin-top:1.3rem}.reach dt{font-size:.94rem;color:var(--soft)}.reach dd{font-weight:650;overflow-wrap:anywhere}.reach dd{padding-block:.2rem}.reach a{display:inline-block;color:inherit}
.halves{display:grid;grid-template-columns:1fr 19rem;gap:3.5rem;padding-top:2.75rem;align-items:start}
.halves.sole{display:block}.sole section{display:grid;grid-template-columns:13rem minmax(0,1fr);gap:1rem 2.5rem;padding-block:1.9rem!important}.sole section+section{border-top:1px solid var(--line)}.sole section:first-child{padding-top:0!important}.sole .sec-head{margin:0}.sole h2{font-size:1.2rem}.sole .facts{grid-template-columns:repeat(auto-fill,minmax(min(100%,17rem),1fr))}
.facts dt{color:var(--ink);font-weight:700;font-size:1.05rem}.facts dd{font-weight:400;font-size:1.05rem;color:var(--soft)}
.halves aside{display:grid;gap:2rem}section{padding-bottom:2.5rem}.halves aside section{padding:0}.halves aside h2{font-size:1.15rem;letter-spacing:0}
.sec-head{margin-bottom:1.15rem}.sec-head p{color:var(--soft);margin-top:.25rem}
.halves aside .contact div+dl{margin-top:1.1rem}.halves aside .facts{grid-template-columns:1fr;gap:.8rem}.contact dl{gap:.8rem}.contact dd{color:var(--soft);overflow-wrap:anywhere}
main{padding-bottom:2rem}
@supports(grid-template-columns:subgrid){@media(min-width:40.01rem){.sole{--years:11.5rem}.timeline:not(.bare){display:grid;grid-template-columns:var(--years,8.5rem) minmax(0,1fr);column-gap:clamp(.9rem,3%,1.75rem)}.timeline:not(.bare)>li,.timeline:not(.bare)>li:last-child{grid-column:1/-1;grid-template-columns:subgrid}}}
@media print{html .halves:not(:has(>aside)){grid-template-columns:minmax(0,1fr)}.timeline:not(.bare) .what{padding-inline-start:1.2rem}.hero:has(>span.face:not(:has(.frame))){grid-template-columns:1fr}.hero>span.face:not(:has(.frame)){display:none}}
@media screen{.hero{--ink:var(--on-band);--soft:var(--on-band-soft);--lead:var(--on-band);color:var(--ink);background:var(--band);box-shadow:0 0 0 100vmax var(--band);clip-path:inset(0 -100vmax);padding-block:3rem}
.hero .face{background:var(--band-btn);color:var(--on-band-btn)}.hero .btn{background:var(--band-btn);color:var(--on-band-btn)}.hero .btn.quiet{background:none;color:var(--ink);box-shadow:inset 0 0 0 2px var(--soft)}
.hero .todo{--mark:#FFF1CC;color:#7A4B00}.hero :focus-visible{outline-color:var(--ink)}
.halves aside{background:var(--tint);border-radius:var(--r-big);padding:1.75rem;--here:var(--tint)}.halves aside .tags li{background:var(--panel)}}
@media print{.hero{border-bottom:3px solid var(--main);padding-bottom:1rem!important}.sole section{grid-template-columns:8.5rem minmax(0,1fr);gap:.5rem 1.2rem;padding-block:1rem!important}.sole .facts{grid-template-columns:1fr 1fr}.halves h2{color:var(--lead)}}
@media screen and (max-width:52rem){.sole section{grid-template-columns:minmax(0,1fr)}.sole section>:empty{display:none}.hero>.face:not(:has(.frame,img,svg)){display:none}.halves{grid-template-columns:minmax(0,1fr);gap:1rem}.hero{grid-template-columns:1fr;gap:1.25rem;padding-block:2rem 1.75rem}.hero .face,.hero .photo,.hero .art{width:7rem;height:7rem;font-size:2.3rem}}
""",
}

# Kinds that open in a form of their own. The rules stand before the layout, hence the longer selectors.
_BAND = "--ink:var(--on-band);--soft:var(--on-band-soft);--lead:var(--on-band);color:var(--ink);background:var(--band)"
FORMS = {
    # A quiz opens on a strong colour over the whole width, with a round picture.
    "quiz": f"""
@media screen{{html .top,html .hero{{{_BAND};box-shadow:0 0 0 100vmax var(--band);clip-path:inset(0 -100vmax)}}
html .top{{padding-top:1.75rem}}html .top .logo,html .top .period{{color:var(--on-band-soft)}}
html .hero{{grid-template-columns:1fr minmax(0,21rem);padding-block:1.25rem 3rem;margin:-1px auto 3rem}}html .hero.bare{{grid-template-columns:minmax(0,46rem);padding-block:1.25rem 3rem}}html .hero.low{{padding-bottom:5.75rem;margin-bottom:0}}
html .hero h1{{font-size:calc(var(--fit,1)*clamp(2.4rem,1.5rem + 3.4vw,4rem))}}
html .hero figure .art,html .hero figure .photo{{aspect-ratio:1;border-radius:50%;object-fit:cover;box-shadow:0 0 0 .6rem color-mix(in srgb,var(--on-band) 16%,transparent)}}
html .hero figure .frame{{background:none;max-height:none}}html .hero .btn{{background:var(--band-btn);color:var(--on-band-btn)}}html .top .todo,html .hero .todo{{--mark:#FFF1CC;color:#7A4B00}}html .hero :focus-visible{{outline-color:var(--ink)}}
html .over{{margin-top:-3.25rem;position:relative}}
html .quiz fieldset{{padding:1.75rem;box-shadow:0 0 0 1px var(--line),0 14px 30px -26px rgb(0 0 0/.6)}}html .quiz legend{{font-family:var(--t-head);font-size:1.3rem;line-height:1.35}}}}
@media screen and (max-width:52rem){{html .hero{{grid-template-columns:minmax(0,1fr)}}html .hero figure{{order:-1;width:min(60%,14rem);padding:.6rem}}}}
@media print{{html .top{{padding-top:0!important}}html .hero{{padding-top:0!important}}html .quiz{{gap:.7rem}}html .quiz fieldset{{padding:.7rem 1rem}}html .quiz label{{min-height:0;padding:.3rem .8rem}}}}
""",
    # A menu is a printed card: the name on top, everything in the middle, dots that lead to the price.
    # A notice is read from some steps away: no pale words, and a warning that is as large as the rest.
    "notice": """
html .hero .lede{color:var(--ink);font-size:1.3rem;line-height:1.45}html .note{font-size:1.15rem}html .note p,html .note li{font-weight:600}html .bullets{font-size:1.15rem}html .bullets p{color:var(--ink)}
html section:not(.contact) .wrap>p,html section:not(.contact) .wrap>div>p{font-size:1.2rem;color:var(--ink)}html .steps p,html .steps h3{font-size:1.15rem;color:var(--ink)}html .sheet .contact dt{color:var(--ink)}
@media print{html body .sheet .hero .btn[data-to]{font-size:2.5rem}}
""",
    # What counts on a page of links is the links, so the picture is a strip.
    "links": """
html .hero figure .art{aspect-ratio:2/1}
""",
    "menu": """
@media screen{html body{background:var(--wash);padding-block:clamp(0rem,3.5vw,3rem)}
html .carte{background:var(--bg);width:min(100%,54rem);margin-inline:auto;position:relative;padding:3.25rem clamp(0rem,3vw,2.25rem) 1.5rem;box-shadow:0 0 0 1px var(--line),0 24px 60px -40px rgb(0 0 0/.45)}
html .carte::after{content:"";position:absolute;inset:.9rem;border:1.5px solid var(--lead);outline:1px solid var(--lead);outline-offset:-5px;opacity:.4;pointer-events:none}}
html .carte .wrap{width:min(100% - 3.5rem,42rem)}
html .carte .top{flex-direction:column;align-items:center;gap:.15rem;padding-top:0;text-align:center}html .carte .logo{font:var(--t-weight) 1.6rem/1.3 var(--t-head)}
html .carte .top:has(.todo){gap:.8rem}html .carte .hero{grid-template-columns:minmax(0,1fr);gap:1.5rem;justify-items:center;text-align:center;padding-block:1.5rem 2.5rem}
html .carte .hero>div{width:100%}html .carte .hero h1{margin-inline:auto;font-size:calc(var(--fit,1)*clamp(2.1rem,1.5rem + 2.4vw,3.2rem));max-width:16em}html .carte .hero .lede{margin-inline:auto;max-width:44ch}html .carte .actions{justify-content:center}
html .carte .hero figure{order:-1;width:min(74%,21rem)}html .carte .hero .art,html .carte .hero .photo{border-radius:50%;aspect-ratio:16/10;object-fit:cover}
html .carte section{padding-bottom:2.6rem}html .carte .sec-head{margin:0 auto 1rem;text-align:center;max-width:36rem}
html .carte .sec-head h2{display:flex;align-items:center;gap:1.1rem;font-size:1.75rem}html .carte .sec-head h2::before,html .carte .sec-head h2::after{content:"";flex:1;border-top:1px solid var(--mute)}
html .carte .menu,html .carte .menu.even{grid-template-columns:minmax(0,1fr)}
html .carte .facts{display:block;text-align:center}html .carte .facts>div{padding-block:.6rem}html .carte .facts dt{font:var(--t-weight) 1.2rem/1.35 var(--t-head);color:var(--ink)}html .carte .facts dd{font-weight:400;font-size:1.0625rem;color:var(--soft)}
html .carte .menu li{grid-template-columns:fit-content(78%) minmax(1.2rem,1fr) auto;gap:.1rem .6rem;border:0;padding-block:.65rem}
html .carte .menu li::before{content:"";order:1;border-bottom:2px dotted var(--mute);align-self:end;margin-bottom:.45em}html .carte .menu b{order:2;align-self:end}html .carte .menu p{order:3;grid-column:1/-1;max-width:none}
html .carte .free li{display:block;text-align:center}html .carte .free li::before{display:none}
html .carte .sec-head h2.fits{display:block}html .carte h2.fits::before,html .carte h2.fits::after{display:none}html .carte .contact>.wrap{text-align:center;grid-template-columns:minmax(0,1fr);justify-items:center;padding:1.75rem}html .carte .contact>.wrap>div{width:100%}html .carte .contact .sec-head{display:block}html .carte .contact .sec-head h2{display:block}html .carte .contact .actions{margin-top:1rem}
html .carte .contact dl{display:flex;flex-wrap:wrap;justify-content:center;gap:.5rem 2.75rem}html .carte footer{border:0;padding-block:0 1.5rem}html .carte footer .wrap{justify-content:center}
@media screen and (max-width:40rem){html .carte{padding:2.25rem 0 1rem}html .carte::after{inset:.5rem}html .carte .wrap{width:calc(100% - 3rem)}html .carte .sec-head h2{gap:.7rem}}
@media print{html .carte{padding:0}html .carte .top{padding-block:.4rem 0!important}html .carte .hero{padding-block:.4rem .9rem;gap:.7rem}html .carte .hero figure{width:48mm}html .carte .menu li{padding-block:.28rem}html .carte .sec-head{margin-bottom:.2rem}html .carte section:not(.panel){padding-bottom:.8rem!important}html .carte .contact>.wrap{padding:.9rem;gap:.6rem}html .carte footer{padding:0!important}}
""",
    # A trip opens as a ticket: the coloured part with the picture, a line to tear along, and the facts below it.
    "trip": f"""
html .ticket{{position:relative;border-radius:var(--r-big);overflow:hidden;margin-block:1.5rem 3.5rem;background:var(--tint)}}
html .ticket .wrap{{width:auto;margin:0}}html .ticket .hero{{{_BAND};padding:0;gap:0;grid-template-columns:1.08fr 1fr;align-items:stretch}}html .ticket .hero.bare{{grid-template-columns:minmax(0,1fr)}}
html .ticket .hero>div{{padding:clamp(1.75rem,4vw,3.25rem);align-self:center}}html .ticket .hero figure{{display:grid;min-height:21rem}}html .ticket .hero figcaption{{display:none}}
html .ticket .hero .art,html .ticket .hero .photo{{height:100%;border-radius:0;object-fit:cover}}html .ticket .hero .frame{{background:none}}
html .ticket .hero .btn{{background:var(--band-btn);color:var(--on-band-btn)}}html .ticket .hero .todo{{--mark:#FFF1CC;color:#7A4B00}}
html .ticket section{{--here:var(--tint);padding:0;position:relative}}html .ticket section>.wrap{{padding:1.6rem clamp(1.75rem,4vw,3.25rem) 1.75rem;border-top:3px dashed color-mix(in srgb,var(--ink) 34%,transparent)}}
html .ticket section::before,html .ticket section::after{{content:"";position:absolute;top:-.8rem;width:1.7rem;height:1.7rem;border-radius:50%;background:var(--bg);inset-inline-start:-.85rem;z-index:1}}html .ticket section::after{{inset-inline:auto -.85rem}}
html .ticket .facts dt{{letter-spacing:.01em}}html .ticket .facts dd{{font-size:1.2rem}}
@media screen and (max-width:52rem){{html .ticket .hero{{grid-template-columns:minmax(0,1fr)}}html .ticket .hero figure{{order:-1;min-height:0;height:13rem}}}}
@media print{{html .ticket{{margin-block:0 1rem;break-inside:avoid;border:1px solid var(--line)}}html .ticket .hero figure{{min-height:0;height:50mm}}html .ticket .hero>div{{padding:1rem 1.5rem}}html .ticket section>.wrap{{padding:.7rem 1.5rem .8rem}}html .top{{padding-block:0 .6rem!important}}
html .ticket~section .checks{{grid-template-columns:1fr 1fr;gap:0 2rem}}html .ticket~section .checks label{{padding:.2rem 0}}html .timeline>li{{padding-bottom:.9rem}}html .timeline .what{{margin-bottom:-.9rem;padding-bottom:.9rem}}}}
""",
    # A plan or an invoice begins with a tinted head, and the figure that matters most stands in it.
    "head": """
html .head{background:var(--tint);--here:var(--tint);margin-bottom:2.5rem;border-bottom:1px solid var(--line)}html .head .top{padding-top:2.25rem}html .head .hero{padding-block:1.1rem 2.25rem}
html .head .hero.with{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:1.5rem 3rem;align-items:end}
html .sumup{background:var(--main);color:var(--on-main);border-radius:var(--r-card);padding:1.15rem 1.6rem 1.25rem;min-width:13rem}html .sumup dt{font-weight:650;opacity:.92}html .head .lede+.fine{margin-top:.7rem}html .sumup .fine{margin-top:.35rem;color:inherit;opacity:.92;width:0;min-width:100%}html .sumup:has(.fine){min-width:17rem}html .sumup .todo{--mark:#FFF1CC;color:#7A4B00}
html .sumup .num{font-size:clamp(2.2rem,1.7rem + 1.8vw,3.1rem);line-height:1.15;white-space:nowrap}html .sumup span.num{display:inline-block}html .sumup .num.long{font-size:clamp(1.5rem,1.3rem + 1vw,2.1rem)}
html .sumup .bar{display:block;height:10px;border-radius:5px;margin-top:.7rem;background:color-mix(in srgb,var(--on-main) 28%,transparent)}html .sumup .bar i{display:block;height:100%;border-radius:5px;background:var(--on-main);width:var(--part)}
@media screen and (max-width:40rem){html .head .top{padding-top:1.4rem}html .head .hero.with{grid-template-columns:minmax(0,1fr)}html .sumup,html .sumup:has(.fine){min-width:0}}
@media print{html .head{margin-bottom:1rem;padding:1rem 0;border-radius:var(--r-card);border:0}html .head .top,html .head .hero{padding-block:0 .4rem!important}html .sumup{padding:.8rem 1.2rem}}
""",
}

_CALL = """
html .call{flex-direction:column;gap:.1rem;padding:.75rem 1.75rem .85rem;border-radius:var(--r-card)}.call small{font-size:1rem;font-weight:600;line-height:1.35}
.call b{font-size:min(var(--large,1.75rem),(100cqi - 3.75rem)/var(--long)/.6);line-height:1.2;white-space:nowrap;font-variant-numeric:tabular-nums}.call.post{--large:1.35rem}
html .contact dd{color:var(--ink);font-size:1.15rem}
@media print{html .sheet .call[data-to]{display:inline-flex;border:.16rem solid var(--main);padding:.45rem 1.75rem .55rem;font-size:1rem;color:var(--ink);text-align:center;line-height:1.3}html .sheet .call small{font-size:1.1rem}html .sheet .call.quiet{box-shadow:none}
.rest{display:contents}html .sheet{width:100%;display:flex;flex-direction:column;min-height:calc(100vh - 3px)}html .sheet main{flex:1;display:flex;flex-direction:column}html .sheet main section{margin-block:auto}html .sheet .hero:last-child{flex:1;display:flex;flex-direction:column;justify-content:space-evenly;margin:0!important;background:none;color:var(--ink)}html .sheet .hero:last-child :is(.eyebrow,.lede){color:var(--ink)}}
"""
# Cards that somebody prints and hangs up or hands over. On paper each fills its sheet.
SHEETS = {
    "notice": _CALL + """
@media screen{html body{background:var(--tint)}html .sheet{box-shadow:0 0 0 1px var(--line),0 24px 60px -36px rgb(0 0 0/.45)}}
.mast{background:var(--main);color:var(--on-main);padding-block:2rem 2.1rem;--here:var(--main)}.mast .eyebrow{color:inherit;font-size:1.2rem}html .hero .mast .todo{color:#7A4B00}
.shout{display:block;container-type:inline-size;margin:-.35rem 0 .2rem}.shout>span{display:block;font-size:min(7.4rem,100cqi/var(--word)/var(--t-wide));line-height:1.12;text-transform:uppercase;letter-spacing:0;white-space:nowrap}
.then{display:block;font-size:max(.62em,1.9rem);line-height:1.2}.then::first-letter{text-transform:uppercase}
html .hero>.wrap{padding-top:1.75rem}html .hero>figure{padding:1.75rem 1.5rem 0}html .hero>figure :is(.photo,svg.art){width:auto;max-width:100%;max-height:26rem;margin-inline:auto;border-radius:var(--r-card)}
@media(max-width:40rem){html .hero>figure svg.art{max-height:11rem}}
html .hero .lede{font-size:1.35rem}.call{width:100%;--large:3.5rem}html .sheet .call.post{--large:2rem}html .sheet .contact .call.quiet{box-shadow:inset 0 0 0 3px var(--main)}
html .contact>.wrap{background:var(--tint);border-radius:var(--r-card);padding:1.5rem 1.6rem 1.6rem}html .contact .sec-head p{color:var(--ink);font-size:1.25rem}html section:not(.contact) .wrap>p,html section:not(.contact) .wrap>div>p{font-size:1.25rem}
@media(max-width:43rem){html .sheet .contact>.wrap{width:min(100% - 1.5rem,34rem)}}
@media print{html .sheet{border:.22rem solid var(--main);overflow:clip}.mast{padding-block:1.3rem 1.4rem}html .sheet .wrap{width:min(100% - 3rem,40rem)}html .sheet .hero>.wrap{padding-top:1.1rem}html .hero>figure{padding-top:1.2rem}html .sheet .hero .photo{margin-inline:auto}html .sheet .hero{display:contents}html .hero>:not(.mast){margin-block:auto}html .sheet .contact .sec-head p{color:var(--ink)!important}html .sheet .call{width:auto;min-width:min(100%,26rem)}
html .sheet footer{padding-bottom:.7rem!important}html .contact>.wrap{background:none;padding:0}}
""",
    "invitation": _CALL + """
html .note{display:block;background:none;padding:0;text-align:center;font-weight:650}.note>.icon{display:none}html .sheet footer{border:0;margin:0}html .sheet footer .wrap{padding-top:0;font:var(--t-weight) 1.3rem/1.4 var(--t-head);color:var(--ink)}html .hero .lede{color:var(--ink);font-size:1.3rem;line-height:1.45}html .contact .sec-head p{color:var(--ink);font-size:1.1rem}
@media print{html .sheet{background:var(--tint)!important;border-radius:1.4rem;overflow:clip}html .sheet .hero{background:var(--band);color:var(--on-band);padding-bottom:1.4rem;margin-bottom:1.35rem}html .sheet .hero :is(.eyebrow,.lede){color:inherit}html .sheet .hero>figure{padding-top:1.4rem}html .sheet .wrap{width:min(100% - 4rem,40rem)}html .sheet .call[data-to]{background:var(--panel)}
html .sheet footer{padding-bottom:1rem!important}}
""",
    "memorial": _CALL + """
html .bullets{list-style:none;padding:0;margin-inline:auto;text-align:center}html .bullets li{display:block}html .bullets li>:is(i,svg){display:none}
html .hero .eyebrow{font-weight:500}.also{display:block;font-size:.55em;font-weight:500;line-height:1.5}html .sheet .call b{font-family:var(--t-head);font-weight:600;font-size:min(1.45rem,(100cqi - 3.75rem)/var(--long)/.6)}
html .quote,html .quote blockquote{text-align:center;margin-inline:auto}
html .sheet .call{text-decoration:none}.call b{text-decoration:underline;text-underline-offset:.2em}
@media print{.call b{text-decoration:none}html .sheet{border:3px double var(--mute);padding:1.6rem 0 1.4rem}html .sheet .call[data-to]{border:0;padding:0}}
""",
}


_PRINT = """
@media print{
@page{margin:12mm}
:root{font-size:78%}html:root{--soft:color-mix(in srgb,var(--ink) 84%,#fff)}.again{display:none}
*,*::before,*::after{-webkit-print-color-adjust:exact;print-color-adjust:exact}
body,.sheet{background:#fff!important;box-shadow:none}body{display:block!important;min-height:0!important;padding:0!important}.sheet{margin-inline:auto;overflow:visible}body::before,.top nav,.skip,.top .btn,.btn:not([data-to]){display:none!important}
.actions{margin-top:.6rem}.btn[data-to],.contact .btn[data-to]{display:block;min-height:0;padding:0;background:none;box-shadow:none;outline:0;color:var(--ink);text-align:inherit}.btn[data-to]::after{content:": \\2066" attr(data-to) "\\2069"!important;font-weight:400}.btn[data-to=""]::after{content:none!important}
.hero,.hero>.wrap{padding-block:0 1.25rem}.sheet .hero>.wrap{padding-top:1rem}section:not(.panel),.halves{padding-block:0 1.25rem!important}.beside>section:first-child{padding:1rem 1.2rem!important}
.hero,.beside,.halves,.side,.two{gap:2rem}.halves{grid-template-columns:minmax(0,1fr) 13rem;padding-top:1.25rem!important}.halves section{padding-bottom:1.6rem!important}.halves .sec-head{margin-bottom:.65rem}.hero .face,.hero .face .art{width:7rem;height:7rem;font-size:2.3rem}
.steps>li{padding-block:.8rem}.timeline>li{padding-bottom:1.1rem}.timeline .what{margin-bottom:-1.1rem;padding-bottom:1.1rem}.checks label{padding:.35rem 0}
.quiz{grid-template-columns:1fr 1fr}.sheet .hero .art{width:auto;height:var(--art,42mm);aspect-ratio:3/2;margin-inline:auto;border-radius:var(--r-card)}.sheet .hero .photo{width:auto;max-width:100%;height:var(--photo,62mm);object-fit:contain;margin-inline:auto}.sheet .big{padding:1.1rem 1.5rem;gap:.1rem}.sheet .big .num{font-size:3.1rem}.sheet section{padding-bottom:1.35rem!important}.sheet .sec-head{margin-bottom:.55rem}.sheet .steps>li{padding-block:.5rem}.sheet .facts>div{padding-block:.55rem}.faq summary{padding:.55rem 0}.faq details>div{padding-bottom:.6rem}main{padding-bottom:0!important}footer{padding-block:.6rem 0!important}footer .wrap{padding:0}
.sheet .contact dl{display:flex;flex-wrap:wrap;justify-content:center;gap:.4rem 2.5rem}.sheet .contact .actions{margin-top:.3rem}.sheet .timeline>li:last-child{padding-bottom:0}.sheet .timeline>li{padding-bottom:.85rem}.sheet .timeline .what{margin-bottom:-.85rem;padding-bottom:.85rem}.sheet .faq{display:grid;grid-template-columns:1fr 1fr;gap:0 2rem}.sheet .faq details{border:0}[dir=rtl] body{line-height:1.62}
details::details-content{content-visibility:visible;block-size:auto}summary::after{display:none!important}
.tinted,section.contact{background:none!important;color:var(--ink)}.contact dd,.contact .sec-head p{color:var(--soft)!important}.contact .todo{--mark:var(--warn-bg)!important}
.card,.numbers>div,figure,tr,li,.note,.big,section.contact,details,.versus,.quiz fieldset{break-inside:avoid}h2,h3{break-after:avoid}.side h2{break-after:auto}
a[href^=http]::after{content:" (\\2066" attr(href) "\\2069)";font-weight:400;overflow-wrap:anywhere}a[data-at]::after{content:" (\\2066" attr(data-at) "\\2069)";font-weight:400}.links a{flex-wrap:wrap}.links a .icon:last-child{display:none}.links a[href^=http]::after{content:"\\2066" attr(href) "\\2069";flex-basis:100%}.links a[data-at]::after{content:"\\2066" attr(data-at) "\\2069";flex-basis:100%}a[data-at=""]::after{content:none!important}
}
"""


def _rule(selector, tokens, prefix=""):
    return selector + "{" + "".join(f"--{prefix}{name}:{value};" for name, value in tokens.items()) + "}"


def starter_css(layout, colors, voice, mode, language, extra=""):
    """Return the style sheet for one starter page."""
    if layout not in _LAYOUT:
        raise ValueError(f"Unknown starter layout {layout!r}")
    # Paper is white in every mode, so a dark page holds the light colours too and prints with them.
    dark = _rule(":root", color_tokens(colors, "dark")) + ":root{color-scheme:dark}"
    parts = [_rule(":root", color_tokens(colors, "light")), ":root{color-scheme:light}"]
    if mode != "light":
        parts.append("@media screen" + (" and (prefers-color-scheme:dark)" if mode == "auto" else "") + "{" + dark + "}")
    parts.append(_rule(":root", type_tokens(voice, language), "t-"))
    parts += [_BASE, _SECTIONS, extra, _LAYOUT[layout], _PRINT]
    return "\n".join(part.strip() for part in parts if part.strip())
