"""Typography presets for the offline HTML templates.

Templates are offline, so no font file is embedded or fetched: every face comes
from a font stack that names fonts already installed on Windows 10/11, macOS,
iOS, Android and common Linux desktops. The design comes from the stack order,
the type scale, weights, tracking, leading and the typographic details in
``typography_css``.

Two sources feed the same CSS:

* ``TYPE_PRESETS``: ten-odd hand-built systems with different personalities.
* ``design_typography_css``: the "from-design" mode. It reads the two Google
  Fonts the design library picked for a brief and maps each one to the
  installed fonts of the same class (``stack_for_font``), so the pairing shows
  even when the Google family itself is not installed.

``template_typography_roles`` maps the result onto template roles (eyebrows,
tables, figures, navigation...). This module sets the variables, the scale and
the base craft, then appends that role CSS.
"""

from dataclasses import dataclass
import re


# --- stacks ---------------------------------------------------------------

_GENERICS = frozenset({
    "serif", "sans-serif", "monospace", "cursive", "fantasy", "system-ui",
    "ui-serif", "ui-sans-serif", "ui-monospace", "ui-rounded", "-apple-system",
    "blinkmacsystemfont", "emoji", "math", "fangsong",
})
_FINAL_GENERICS = ("serif", "sans-serif", "monospace", "cursive")


def _name(font):
    """Quote a family name unless it is a keyword such as system-ui."""
    if font.lower() in _GENERICS:
        return font
    return '"%s"' % font


def _stack(fonts, generic):
    seen = set()
    parts = []
    for font in fonts:
        key = font.lower()
        if key in seen:
            continue
        seen.add(key)
        parts.append(_name(font))
    parts.append(generic)
    return ", ".join(parts)


# Installed-font lists per class, best match first. Names that a system lacks
# are skipped by the browser, so one list serves every platform. Written from
# what each operating system ships (Office adds several on Windows and macOS).
_CLASSES = {
    "neutral": ("sans-serif", (
        "system-ui", "-apple-system", "BlinkMacSystemFont", "Segoe UI Variable Text",
        "Segoe UI", "Roboto", "Helvetica Neue", "Noto Sans", "Ubuntu", "Cantarell", "Arial")),
    "humanist": ("sans-serif", (
        "Seravek", "Gill Sans Nova", "Segoe UI", "Calibri", "Candara", "Corbel", "Fira Sans",
        "Ubuntu", "Cantarell", "Noto Sans", "DejaVu Sans")),
    "geometric": ("sans-serif", (
        "Avenir Next", "Avenir", "Futura", "Century Gothic", "URW Gothic", "Segoe UI",
        "Roboto", "Helvetica Neue", "Arial")),
    "grotesk": ("sans-serif", (
        "Helvetica Neue", "Helvetica", "Arial Nova", "Arial", "Nimbus Sans",
        "Liberation Sans", "Roboto", "Noto Sans")),
    "rounded": ("sans-serif", (
        "ui-rounded", "SF Pro Rounded", "Nunito", "Varela Round", "Quicksand", "Trebuchet MS",
        "Segoe UI", "Ubuntu", "Cantarell", "Roboto", "Noto Sans")),
    "techno": ("sans-serif", (
        "Bahnschrift", "DIN Alternate", "Eurostile", "Segoe UI", "Roboto", "Helvetica Neue", "Arial")),
    "condensed": ("sans-serif", (
        "Bahnschrift SemiCondensed", "Avenir Next Condensed", "DIN Condensed", "Arial Narrow",
        "Roboto Condensed", "Liberation Sans Narrow", "Helvetica Neue")),
    "condensed_display": ("sans-serif", (
        "Impact", "Haettenschweiler", "Bahnschrift Condensed", "Avenir Next Condensed",
        "Arial Narrow", "Helvetica Neue")),
    "display": ("sans-serif", (
        "Avenir Next", "Futura", "Century Gothic", "Arial Rounded MT Bold", "Trebuchet MS",
        "Segoe UI", "Roboto", "Arial")),
    "mono": ("monospace", (
        "ui-monospace", "SF Mono", "SFMono-Regular", "Cascadia Code", "Cascadia Mono", "Menlo",
        "Consolas", "Roboto Mono", "DejaVu Sans Mono", "Liberation Mono", "Droid Sans Mono")),
    "didone": ("serif", (
        "Bodoni 72", "Bodoni MT", "Modern No. 20", "Didot", "Sitka Display", "Hoefler Text",
        "Times New Roman", "Liberation Serif", "Nimbus Roman")),
    "transitional": ("serif", (
        "Baskerville", "Sitka Text", "Georgia", "Cambria", "Noto Serif",
        "Liberation Serif", "DejaVu Serif")),
    "oldstyle": ("serif", (
        "Garamond", "Hoefler Text", "Iowan Old Style", "Palatino Linotype", "Palatino",
        "Book Antiqua", "Sitka Text", "Georgia", "Noto Serif", "DejaVu Serif")),
    "book": ("serif", (
        "Iowan Old Style", "Charter", "Bitstream Charter", "Sitka Text", "Cambria", "Georgia",
        "Noto Serif", "DejaVu Serif", "Liberation Serif")),
    "slab": ("serif", (
        "Rockwell", "Rockwell Nova", "Superclarendon", "Clarendon", "Bookman Old Style",
        "Cambria", "Georgia", "URW Bookman", "DejaVu Serif")),
    "display_serif": ("serif", (
        "Cooper Black", "Rockwell Extra Bold", "Hoefler Text", "Sitka Display", "Georgia",
        "Times New Roman", "Liberation Serif")),
    "roman_caps": ("serif", (
        "Trajan Pro", "Copperplate", "Copperplate Gothic Light", "Palatino Linotype", "Palatino",
        "Georgia", "Times New Roman")),
    "script": ("cursive", (
        "Snell Roundhand", "Apple Chancery", "Segoe Script", "Brush Script MT",
        "Lucida Handwriting", "URW Chancery L", "Z003")),
    "handwriting": ("cursive", (
        "Bradley Hand", "Ink Free", "Segoe Print", "Marker Felt", "Noteworthy", "Comic Sans MS",
        "Chalkboard SE", "Coming Soon")),
    # Non-Latin families keep their own script fonts first.
    "jp_sans": ("sans-serif", (
        "Hiragino Sans", "Hiragino Kaku Gothic ProN", "Yu Gothic UI", "Yu Gothic", "Meiryo",
        "Noto Sans CJK JP")),
    "jp_serif": ("serif", (
        "Hiragino Mincho ProN", "Yu Mincho", "MS PMincho", "Noto Serif CJK JP")),
    "sc_sans": ("sans-serif", (
        "PingFang SC", "Microsoft YaHei UI", "Microsoft YaHei", "Noto Sans CJK SC")),
    "sc_serif": ("serif", (
        "Songti SC", "STSong", "SimSun", "NSimSun", "Noto Serif CJK SC")),
    "kr_serif": ("serif", (
        "Apple Myungjo", "Batang", "Noto Serif CJK KR")),
    "tc_sans": ("sans-serif", (
        "PingFang TC", "Microsoft JhengHei UI", "Microsoft JhengHei", "Noto Sans CJK TC")),
    "tc_serif": ("serif", (
        "Songti TC", "PMingLiU", "MingLiU", "Noto Serif CJK TC")),
    "kr_sans": ("sans-serif", (
        "Apple SD Gothic Neo", "Malgun Gothic", "Noto Sans CJK KR")),
    "thai_sans": ("sans-serif", (
        "Thonburi", "Leelawadee UI", "Tahoma", "Noto Sans Thai")),
    "hebrew_sans": ("sans-serif", (
        "Segoe UI", "Arial Hebrew", "Arial", "Noto Sans Hebrew", "DejaVu Sans")),
    "arabic_sans": ("sans-serif", (
        "Segoe UI", "Tahoma", "Geeza Pro", "Noto Sans Arabic", "Noto Naskh Arabic", "DejaVu Sans")),
    "arabic_naskh": ("serif", (
        "Sakkal Majalla", "Traditional Arabic", "Geeza Pro", "Al Bayan", "Noto Naskh Arabic",
        "Segoe UI", "Tahoma", "Times New Roman", "DejaVu Serif")),
    "devanagari_sans": ("sans-serif", (
        "Nirmala UI", "Kohinoor Devanagari", "Devanagari Sangam MN", "Noto Sans Devanagari",
        "Mangal")),
}

CLASS_GENERIC = {name: generic for name, (generic, _) in _CLASSES.items()}


def _class_stack(name, *first):
    generic, fonts = _CLASSES[name]
    return _stack(tuple(first) + tuple(fonts), generic)


def _font_stack(fonts, generic):
    return _stack(fonts, generic)


# --- font classification --------------------------------------------------

def _members(font_class, names):
    return {name.lower(): font_class for name in names.split("|")}


_FONT_CLASS = {}
for _cls, _names in (
    ("didone", "Playfair Display|Playfair Display SC|Bodoni Moda|Libre Bodoni|Abril Fatface|DM Serif Display|"
               "DM Serif Text|Gloock|Prata|Rozha One|Yeseva One|Bodoni Moda SC|Chonburi"),
    ("transitional", "Libre Baskerville|Baskervville|Libre Caslon Text|Libre Caslon Display|Cardo|Gelasio|"
                     "Old Standard TT|Rasa|Frank Ruhl Libre"),
    ("oldstyle", "EB Garamond|Cormorant|Cormorant Garamond|Cormorant Infant|Cormorant SC|Cormorant Upright|"
                 "Crimson Pro|Crimson Text|Alegreya|Vollkorn|Sorts Mill Goudy|Goudy Bookletter 1911|"
                 "Spectral|Bellefair|Marcellus"),
    ("book", "Lora|Newsreader|Merriweather|Literata|Source Serif 4|Source Serif Pro|PT Serif|Noto Serif|"
             "Charis SIL|Domine|Faustina|Petrona|Brygada 1918|Libre Caslon|Inknut Antiqua|Cambo|STIX Two Text"),
    ("slab", "Roboto Slab|Zilla Slab|Bitter|Arvo|Rokkitt|Crete Round|Slabo 27px|Aleo|"
             "Patua One|Noticia Text|Podkova|Sanchez|Enriqueta|Solway"),
    ("display_serif", "Calistoga|Fraunces|Alfa Slab One|Bevan|Ultra|Playfair Display Black"),
    ("roman_caps", "Cinzel|Cinzel Decorative|Marcellus SC|Forum|Trirong|Federo"),
    ("humanist", "Open Sans|Source Sans 3|Source Sans Pro|Lato|Fira Sans|Cabin|Noto Sans|Nunito Sans|Hind|Mulish|"
                 "PT Sans|Ubuntu|Oxygen|Merriweather Sans|Catamaran|Asap|Atkinson Hyperlegible|Alegreya Sans|"
                 "Signika|Droid Sans|Gudea|Istok Web|Sarabun|Noto Sans Display|Fira Sans Condensed|Carlito|"
                 "Candara|Corbel|Calibri|Segoe UI"),
    ("neutral", "Inter|Roboto|Public Sans|IBM Plex Sans|Karla|Barlow|Heebo|Rubik|Be Vietnam Pro|Titillium Web|"
                "Red Hat Text|Instrument Sans|Albert Sans|Overpass|Assistant|Geist|Onest|Arimo|Roboto Flex|"
                "Hanken Grotesk|Schibsted Grotesk|Libre Franklin|Work Sans|Archivo|Open Runde|Inter Tight|"
                "SF Pro|Helvetica|Arial"),
    ("geometric", "Poppins|Montserrat|Outfit|Jost|Josefin Sans|Raleway|Lexend|Lexend Mega|Lexend Deca|Urbanist|"
                  "Sora|Red Hat Display|Didact Gothic|Questrial|DM Sans|Manrope|Figtree|Plus Jakarta Sans|"
                  "Montserrat Alternates|Kumbh Sans|League Spartan|Poiret One|Prompt|Kanit|Mukta|Spartan"),
    ("grotesk", "Space Grotesk|Epilogue|Bricolage Grotesque|Familjen Grotesk|Darker Grotesque|Chivo|"
                "Host Grotesk|Funnel Display|Unbounded"),
    ("rounded", "Nunito|Quicksand|Varela Round|Baloo 2|Baloo Bhai 2|Fredoka|Fredoka One|Comfortaa|"
                "M PLUS Rounded 1c|Mali|Sniglet|Baloo|Dongle|Rounded Mplus 1c|Zen Maru Gothic"),
    ("condensed", "Barlow Condensed|Oswald|Roboto Condensed|Archivo Narrow|Fjalla One|Pathway Gothic One|"
                  "Saira Condensed|Sofia Sans Condensed|Big Shoulders Display|IBM Plex Sans Condensed|"
                  "Encode Sans Condensed|Teko|Barlow Semi Condensed|Khand|Pragati Narrow"),
    ("condensed_display", "Anton|Bebas Neue|League Gothic|Staatliches|Six Caps|Antonio|Alumni Sans|Squada One"),
    ("techno", "Orbitron|Exo|Exo 2|Chakra Petch|Syncopate|Russo One|Audiowide|Rajdhani|Saira|Michroma|Oxanium|"
               "Electrolize|Aldrich|Bai Jamjuree|Tektur|Jura|Quantico"),
    ("display", "Righteous|Syne|Lilita One|Titan One|Bungee|Monoton|Lobster Two|Paytone One|Concert One|"
                "Poller One|Gochi Hand Display|Shrikhand|Carter One|Luckiest Guy|Bangers|Chewy"),
    ("mono", "Fira Code|JetBrains Mono|Roboto Mono|Space Mono|Share Tech Mono|VT323|Press Start 2P|IBM Plex Mono|"
             "Source Code Pro|Inconsolata|DM Mono|Ubuntu Mono|Courier Prime|Anonymous Pro|Overpass Mono|Cousine|"
             "Major Mono Display|Nova Mono|Fira Mono|Cascadia Code|SF Mono|Red Hat Mono|Geist Mono|Azeret Mono"),
    ("script", "Great Vibes|Dancing Script|Pacifico|Lobster|Sacramento|Satisfy|Allura|Alex Brush|Parisienne|"
               "Tangerine|Playball|Yellowtail|Cookie|Pinyon Script|Italianno|Kaushan Script|Courgette|"
               "Marck Script|Rochester|Mr Dafoe"),
    ("handwriting", "Caveat|Kalam|Patrick Hand|Amatic SC|Comic Neue|Indie Flower|Shadows Into Light|"
                    "Permanent Marker|Gloria Hallelujah|Architects Daughter|Handlee|Reenie Beanie|"
                    "Covered By Your Grace|Rock Salt|Nanum Pen Script|Just Another Hand|Gaegu|Schoolbell|"
                    "Walter Turncoat|Short Stack|Neucha|Sue Ellen Francisco|Coming Soon"),
    ("jp_sans", "Noto Sans JP|M PLUS 1p|M PLUS 1|Zen Kaku Gothic New|Kosugi|Kosugi Maru|Sawarabi Gothic|BIZ UDPGothic"),
    ("jp_serif", "Noto Serif JP|Shippori Mincho|Zen Old Mincho|Sawarabi Mincho|Kaisei Decol|BIZ UDPMincho"),
    ("sc_sans", "Noto Sans SC|ZCOOL XiaoWei|ZCOOL QingKe HuangYou"),
    ("tc_sans", "Noto Sans TC|Noto Sans HK"),
    ("tc_serif", "Noto Serif TC|Noto Serif HK"),
    ("sc_serif", "Noto Serif SC|Ma Shan Zheng|Long Cang"),
    ("kr_serif", "Noto Serif KR|Nanum Myeongjo|Gowun Batang|Song Myung"),
    ("kr_sans", "Noto Sans KR|Nanum Gothic|Gothic A1|IBM Plex Sans KR|Do Hyeon|Black Han Sans"),
    ("thai_sans", "Noto Sans Thai|Noto Sans Thai Looped|Sarabun Thai|IBM Plex Sans Thai|Mitr|Pridi"),
    ("hebrew_sans", "Noto Sans Hebrew|Rubik Hebrew|Secular One|Varela Round Hebrew|Frank Ruhl Libre Hebrew"),
    ("arabic_sans", "Noto Sans Arabic|Cairo|Tajawal|IBM Plex Sans Arabic|Almarai|Changa|El Messiri|Harmattan|"
                    "Readex Pro|Vazirmatn|Lalezar|Mada"),
    ("arabic_naskh", "Noto Naskh Arabic|Amiri|Scheherazade New|Lateef|Markazi Text|Reem Kufi|Aref Ruqaa|"
                     "Noto Nastaliq Urdu|Katibeh"),
    ("devanagari_sans", "Noto Sans Devanagari|Poppins Devanagari|Hind Vadodara|Mukta Devanagari|Tiro Devanagari Hindi|"
                        "Yatra One"),
):
    _FONT_CLASS.update(_members(_cls, _names))

_NAME_HINTS = (
    (re.compile(r"\b(mono|code|typewriter|courier|console)\b", re.I), "mono"),
    (re.compile(r"\b(script|calligraph|brush|vibes)\b", re.I), "script"),
    (re.compile(r"\b(hand|marker|pen|scribble|comic)\b", re.I), "handwriting"),
    (re.compile(r"\b(slab)\b", re.I), "slab"),
    (re.compile(r"\b(condensed|narrow|compressed)\b", re.I), "condensed"),
    (re.compile(r"\b(rounded|round)\b", re.I), "rounded"),
    (re.compile(r"\b(bodoni|didot|didone)\b", re.I), "didone"),
    (re.compile(r"\b(serif)\b(?!\s*$)?", re.I), "book"),
)


def _clean_family(family):
    """Keep only characters a family name can safely carry into a CSS font stack."""
    text = re.sub(r"[^\w .+-]", "", str(family or ""))
    return " ".join(text.split())


def font_class(family):
    """Classify a font family name. Unknown names fall back to name hints, then ``neutral``."""
    key = _clean_family(family)
    if not key:
        return "neutral"
    known = _FONT_CLASS.get(key.lower())
    if known:
        return known
    lowered = key.lower()
    if "sans" in lowered and "serif" in lowered:
        return "humanist"
    for pattern, name in _NAME_HINTS:
        if pattern.search(key):
            return name
    return "neutral"


def stack_for_font(family):
    """Return ``"<family>", <installed fonts of the same class>, <generic>``."""
    key = _clean_family(family)
    cls = font_class(key)
    generic, fonts = _CLASSES[cls]
    if not key:
        return _stack(fonts, generic)
    return _stack((key,) + tuple(fonts), generic)


# --- presets --------------------------------------------------------------

_REM = re.compile(r"^\d+(?:\.\d+)?rem$")
_EYEBROWS = ("smallcaps", "uppercase", "none")


@dataclass(frozen=True)
class TypePreset:
    id: str
    name: str
    summary: str
    heading: str
    body: str
    mono: str
    display: str
    base: str
    scale: float
    heading_weight: int
    body_weight: int
    heading_tracking: str
    heading_leading: float
    body_leading: float
    features: str
    numeric: str
    eyebrow: str

    def __post_init__(self):
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", self.id):
            raise ValueError("Type preset id must be kebab-case: %r" % (self.id,))
        if not _REM.match(self.base):
            raise ValueError("Type preset base must be a rem length such as 1.0625rem: %r" % (self.base,))
        if not 1.05 <= self.scale <= 1.7:
            raise ValueError("Type preset scale must lie between 1.05 and 1.7: %r" % (self.scale,))
        if self.eyebrow not in _EYEBROWS:
            raise ValueError("Type preset eyebrow must be one of %s" % ", ".join(_EYEBROWS))
        for weight in (self.heading_weight, self.body_weight):
            if not 100 <= weight <= 900:
                raise ValueError("Font weights must be between 100 and 900")
        for stack in (self.heading, self.body, self.mono, self.display):
            if not stack.rstrip().endswith(_FINAL_GENERICS):
                raise ValueError("Every font stack must end with a generic family")


_FEATURES = '"kern" 1, "liga" 1, "calt" 1'
_NUMERIC_UI = "lining-nums tabular-nums"
_MONO_UI = _class_stack("mono")
_MONO_TYPEWRITER = _font_stack(
    ("Courier New", "Courier", "Nimbus Mono PS", "Liberation Mono", "Cousine"), "monospace")

_TRANSITIONAL = _class_stack("transitional")
_PALATINO = _font_stack(
    ("Palatino Linotype", "Palatino", "Book Antiqua", "P052", "URW Palladio L", "Iowan Old Style",
     "Sitka Text", "Georgia", "Noto Serif", "DejaVu Serif"), "serif")


def _preset(**fields):
    return TypePreset(**fields)


_PRESET_LIST = (
    _preset(
        id="system-neutral", name="System neutral",
        summary="The platform's own UI face with disciplined scale, tight headings and tabular figures. "
                "Close to today's look, only better set.",
        heading=_class_stack("neutral"), body=_class_stack("neutral"), mono=_MONO_UI,
        display=_class_stack("neutral"),
        base="1rem", scale=1.2, heading_weight=650, body_weight=400, heading_tracking="-0.02em",
        heading_leading=1.15, body_leading=1.6, features=_FEATURES, numeric=_NUMERIC_UI, eyebrow="uppercase"),
    _preset(
        id="editorial-serif", name="Editorial serif",
        summary="A book-grade old-style body under high-contrast transitional headlines; magazine and "
                "newsroom pages.",
        heading=_font_stack(("Baskerville", "Sitka Heading", "Sitka Text", "Georgia", "Cambria",
                             "Noto Serif", "Liberation Serif", "DejaVu Serif"), "serif"),
        body=_class_stack("book"), mono=_MONO_UI,
        display=_font_stack(("Baskerville", "Sitka Display", "Iowan Old Style", "Georgia", "Noto Serif",
                             "DejaVu Serif"), "serif"),
        base="1.125rem", scale=1.25, heading_weight=600, body_weight=400, heading_tracking="-0.018em",
        heading_leading=1.1, body_leading=1.62, features=_FEATURES, numeric=_NUMERIC_UI, eyebrow="smallcaps"),
    _preset(
        id="humanist-sans", name="Humanist sans",
        summary="Warm, open sans with flared headings and generous leading; health, education, "
                "community and service pages.",
        heading=_font_stack(("Optima", "Candara", "Gill Sans Nova", "Segoe UI", "Ubuntu", "Cantarell",
                             "Noto Sans", "DejaVu Sans"), "sans-serif"),
        body=_class_stack("humanist"), mono=_MONO_UI,
        display=_font_stack(("Optima", "Candara", "Gill Sans Nova", "Segoe UI", "Ubuntu", "Cantarell",
                             "Noto Sans", "DejaVu Sans"), "sans-serif"),
        base="1.0625rem", scale=1.2, heading_weight=700, body_weight=400, heading_tracking="-0.008em",
        heading_leading=1.2, body_leading=1.65, features=_FEATURES, numeric=_NUMERIC_UI, eyebrow="uppercase"),
    _preset(
        id="geometric-sans", name="Geometric sans",
        summary="Circular, even-stroked sans with tightened display sizes; modern product and startup pages.",
        heading=_class_stack("geometric"),
        body=_font_stack(("Avenir Next", "Avenir", "Segoe UI", "Roboto", "Helvetica Neue", "Arial"),
                         "sans-serif"),
        mono=_MONO_UI,
        display=_class_stack("geometric"),
        base="1rem", scale=1.25, heading_weight=600, body_weight=400, heading_tracking="-0.014em",
        heading_leading=1.08, body_leading=1.6, features=_FEATURES, numeric=_NUMERIC_UI, eyebrow="uppercase"),
    _preset(
        id="grotesk-display", name="Grotesk display",
        summary="Heavy, tightly tracked grotesk headlines over a plain text face; poster-like and "
                "confident.",
        heading=_class_stack("grotesk"), body=_class_stack("neutral"), mono=_MONO_UI,
        display=_class_stack("grotesk"),
        base="1rem", scale=1.333, heading_weight=800, body_weight=400, heading_tracking="-0.045em",
        heading_leading=1.0, body_leading=1.55, features=_FEATURES, numeric=_NUMERIC_UI, eyebrow="uppercase"),
    _preset(
        id="slab-industrial", name="Slab industrial",
        summary="Sturdy slab serif headings with a no-nonsense sans body; tools, logistics, "
                "workshops and hardware.",
        heading=_class_stack("slab"),
        body=_class_stack("neutral"),
        mono=_MONO_UI, display=_class_stack("slab"),
        base="1rem", scale=1.25, heading_weight=700, body_weight=400, heading_tracking="-0.005em",
        heading_leading=1.12, body_leading=1.58, features=_FEATURES, numeric=_NUMERIC_UI, eyebrow="uppercase"),
    _preset(
        id="technical-mono", name="Technical mono",
        summary="DIN-style headings and a neutral body, with monospace for code and figures; "
                "developer and data pages.",
        heading=_class_stack("techno"), body=_class_stack("neutral"), mono=_MONO_UI,
        display=_class_stack("techno"),
        base="1rem", scale=1.2, heading_weight=600, body_weight=400, heading_tracking="-0.01em",
        heading_leading=1.14, body_leading=1.58, features='"kern" 1, "liga" 0, "calt" 1',
        numeric="tabular-nums slashed-zero lining-nums", eyebrow="uppercase"),
    _preset(
        id="classic-book", name="Classic book",
        summary="Palatino-style old-style serif throughout, slightly larger and airy; long reading, "
                "documentation and essays.",
        heading=_PALATINO, body=_PALATINO, mono=_MONO_TYPEWRITER, display=_PALATINO,
        base="1.1875rem", scale=1.2, heading_weight=700, body_weight=400, heading_tracking="-0.005em",
        heading_leading=1.15, body_leading=1.7, features='"kern" 1, "liga" 1, "calt" 1, "onum" 1',
        numeric=_NUMERIC_UI, eyebrow="smallcaps"),
    _preset(
        id="rounded-friendly", name="Rounded friendly",
        summary="Soft, rounded terminals and a relaxed rhythm; children, community and consumer apps.",
        heading=_font_stack(("ui-rounded", "SF Pro Rounded", "Arial Rounded MT Bold", "Nunito",
                             "Varela Round", "Quicksand", "Trebuchet MS", "Segoe UI", "Ubuntu",
                             "Cantarell", "Roboto", "Noto Sans"), "sans-serif"),
        body=_class_stack("rounded"), mono=_MONO_UI,
        display=_font_stack(("ui-rounded", "SF Pro Rounded", "Arial Rounded MT Bold", "Nunito",
                             "Varela Round", "Quicksand", "Trebuchet MS", "Segoe UI", "Ubuntu",
                             "Cantarell", "Roboto", "Noto Sans"), "sans-serif"),
        base="1.0625rem", scale=1.25, heading_weight=700, body_weight=400, heading_tracking="-0.012em",
        heading_leading=1.15, body_leading=1.65, features=_FEATURES, numeric=_NUMERIC_UI, eyebrow="none"),
    _preset(
        id="luxury-didone", name="Luxury didone",
        summary="Hairline-contrast Didone display over a light geometric text face with wide leading; "
                "fashion, beauty and fine goods.",
        heading=_class_stack("didone"),
        body=_font_stack(("Avenir Next", "Avenir", "Gill Sans", "Gill Sans MT", "Segoe UI", "Roboto",
                          "Helvetica Neue", "Arial"), "sans-serif"),
        mono=_MONO_UI, display=_class_stack("didone"),
        base="1.0625rem", scale=1.333, heading_weight=400, body_weight=400, heading_tracking="-0.012em",
        heading_leading=1.05, body_leading=1.75, features=_FEATURES, numeric=_NUMERIC_UI, eyebrow="uppercase"),
    _preset(
        id="condensed-poster", name="Condensed poster",
        summary="Tall condensed headlines on a plain sans body; events, sport, music and announcements.",
        heading=_class_stack("condensed"), body=_class_stack("neutral"), mono=_MONO_UI,
        display=_class_stack("condensed"),
        base="1rem", scale=1.333, heading_weight=700, body_weight=400, heading_tracking="0.004em",
        heading_leading=1.02, body_leading=1.55, features=_FEATURES, numeric=_NUMERIC_UI, eyebrow="uppercase"),
)

TYPE_PRESETS = {preset.id: preset for preset in _PRESET_LIST}


# --- scale ----------------------------------------------------------------

_STEPS = tuple(range(-2, 7))
_VIEWPORT_MIN, _VIEWPORT_MAX = 320, 1240
_PROSE_CONTAINERS = ("article", ".prose", "[data-prose]")


def _num(value):
    text = ("%.4f" % value).rstrip("0").rstrip(".")
    return text or "0"


def _fluid(base_rem, ratio, step):
    """A clamp() that grows from 320px to 1240px with a smaller ratio on small screens."""
    low_base = base_rem * 0.9375
    low_ratio = 1 + (ratio - 1) * 0.78
    low = low_base * low_ratio ** step
    high = base_rem * ratio ** step
    span = _VIEWPORT_MAX - _VIEWPORT_MIN
    vw = 16 * (high - low) * 100 / span
    intercept = low - _VIEWPORT_MIN * (high - low) / span
    floor, ceiling = min(low, high), max(low, high)
    sign = "+" if vw >= 0 else "-"
    return "clamp(%srem, %srem %s %svw, %srem)" % (
        _num(floor), _num(intercept), sign, _num(abs(vw)), _num(ceiling))


def _step_variables(preset):
    base = float(preset.base[:-3])
    return "\n".join(
        "  --step-%s: %s;" % (step, _fluid(base, preset.scale, step)) for step in _STEPS)


# --- per-script rules -----------------------------------------------------

def _split_stack(stack):
    return [part.strip() for part in stack.split(",") if part.strip()]


def _with_tail(stack, tail):
    """Insert script fallback fonts before the final generic family of a stack."""
    parts = _split_stack(stack)
    generic = parts.pop() if parts and parts[-1].lower() in _FINAL_GENERICS else "sans-serif"
    have = {part.strip('"').lower() for part in parts}
    extra = [_name(font) for font in tail if font.lower() not in have]
    return ", ".join(parts + extra + [generic])


def _is_serif(stack):
    return _split_stack(stack)[-1].lower() == "serif"


_LANG_GROUPS = (
    # (langs, sans tail, serif tail)
    (("fa", "ar", "ur", "ps", "ckb", "sd", "ug"), "arabic_sans", "arabic_naskh"),
    (("he", "yi"), "hebrew_sans", "hebrew_sans"),
    (("ja",), "jp_sans", "jp_serif"),
    (("zh",), "sc_sans", "sc_serif"),
    (("zh-Hant", "zh-TW", "zh-HK"), "tc_sans", "tc_serif"),
    (("ko",), "kr_sans", "kr_serif"),
    (("hi", "mr", "ne"), "devanagari_sans", "devanagari_sans"),
    (("th",), "thai_sans", "thai_sans"),
)
_CYRILLIC_GREEK = ("ru", "uk", "bg", "sr", "mk", "be", "kk", "el")
_CYRILLIC_SANS = ("Segoe UI", "Roboto", "Helvetica Neue", "Arial", "Noto Sans", "DejaVu Sans")
_CYRILLIC_SERIF = ("Georgia", "Times New Roman", "Noto Serif", "DejaVu Serif")

# Scripts that must never be letter-spaced, uppercased or small-capped.
_NO_CASE_LANGS = (
    "fa", "ar", "ur", "ps", "ckb", "sd", "ug", "he", "yi", "hi", "mr", "ne", "th", "ja", "zh", "ko",
)
_ARABIC_SCRIPT = ("fa", "ar", "ur", "ps", "ckb", "sd", "ug")
_NO_ITALIC_LANGS = _ARABIC_SCRIPT + ("he", "yi")


def _lang(langs):
    return ", ".join(":lang(%s)" % code for code in langs)


def _lang_variables(preset, scope):
    """Per-script font variables: the preset's Latin faces first, script fonts as fallback."""
    stacks = {
        "--font-heading": preset.heading, "--font-body": preset.body, "--font-display": preset.display,
    }
    blocks = []

    def emit(langs, sans, serif):
        lines = []
        for var, stack in stacks.items():
            tail = serif if _is_serif(stack) else sans
            lines.append("  %s: %s;" % (var, _with_tail(stack, tail)))
        blocks.append(":is(%s, %s *):is(%s) {\n%s\n}" % (scope, scope, _lang(langs), "\n".join(lines)))

    for langs, sans_class, serif_class in _LANG_GROUPS:
        emit(langs, _CLASSES[sans_class][1], _CLASSES[serif_class][1])
    emit(_CYRILLIC_GREEK, _CYRILLIC_SANS, _CYRILLIC_SERIF)
    return "\n".join(blocks)


def _soften_tracking(tracking):
    match = re.fullmatch(r"(-?\d*\.?\d+)em", tracking.strip())
    if not match:
        return tracking
    return "%sem" % _num(float(match.group(1)) * 0.5)


def _script_safety(preset, scope):
    """Rules that must win over role and theme CSS for non-Latin scripts."""
    body_leading = preset.body_leading
    heading_leading = preset.heading_leading
    arabic_body = max(body_leading, 1.8)
    arabic_head = max(heading_leading, 1.4)
    cjk_body = max(body_leading, 1.75)
    cjk_head = max(heading_leading, 1.3)
    indic_body = max(body_leading, 1.7)
    indic_head = max(heading_leading, 1.3)
    hebrew_body = max(body_leading, 1.65)
    strong = ":not(#uipro-script)"
    every = ":is(%s, %s *)" % (scope, scope)
    parts = [
        "/* Scripts that are not cased or letter-spaced: never track, uppercase or small-cap them. */",
        "%s:is(%s)%s {\n  letter-spacing: 0;\n  word-spacing: normal;\n  text-transform: none;\n"
        "  font-variant-caps: normal;\n  hyphens: manual;\n}" % (every, _lang(_NO_CASE_LANGS), strong),
        "%s:is(%s)%s :is(em, i, cite, dfn, address, blockquote, q) {\n  font-style: normal;\n}" % (
            every, _lang(_NO_ITALIC_LANGS), strong),
    ]

    def leading(langs, body, head):
        selector = _lang(langs)
        parts.append(
            "%s :is(%s):is(p, li, dd, blockquote, figcaption)%s {\n  line-height: %s;\n}\n"
            "%s :is(%s):is(h1, h2, h3, h4, h5, h6)%s {\n  line-height: %s;\n}" % (
                scope, selector, strong, _num(body), scope, selector, strong, _num(head)))

    leading(_ARABIC_SCRIPT, arabic_body, arabic_head)
    leading(("he", "yi"), hebrew_body, max(heading_leading, 1.25))
    leading(("ja", "zh", "ko"), cjk_body, cjk_head)
    leading(("hi", "mr", "ne", "th"), indic_body, indic_head)
    parts.append(
        "/* Cyrillic and Greek capitals are wider: halve the heading tracking. */\n"
        "%s :is(h1, h2, h3, h4, h5, h6):is(%s)%s {\n  letter-spacing: %s;\n}" % (
            scope, _lang(_CYRILLIC_GREEK), strong, _soften_tracking(preset.heading_tracking)))
    parts.append(
        "%s :is(:lang(ja), :lang(zh)):is(p, li, dd, blockquote, h1, h2, h3, h4, h5, h6) {\n"
        "  line-break: strict;\n}\n"
        "%s :lang(ja):is(p, li, dd, blockquote, h1, h2, h3, h4, h5, h6) {\n  word-break: auto-phrase;\n}" % (
            scope, scope))
    return "\n".join(parts)


# --- CSS ------------------------------------------------------------------

_SERIF_VARIABLES = (
    "--report-serif", "--editorial-serif", "--edition-serif", "--commerce-serif", "--public-serif",
    "--fieldwork-reading-face", "--book-serif",
)
_MONO_VARIABLES = ("--report-mono", "--workspace-mono")

_HEADING_LEADING_ADD = {"h1": -0.04, "h2": 0.0, "h3": 0.04, "h4": 0.1, "h5": 0.12, "h6": 0.12}


def _clean_css(text):
    return "\n".join(line.rstrip() for line in text.strip("\n").splitlines()) + "\n"


def _preset_css(preset, scope):
    steps = _step_variables(preset)
    leading_rules = "\n".join(
        "%s %s {\n  line-height: %s;\n}" % (
            scope, tag, _num(max(0.95, preset.heading_leading + _HEADING_LEADING_ADD[tag])))
        for tag in ("h1", "h2", "h3", "h4", "h5", "h6"))
    serif_vars = "\n".join("  %s: var(--font-display);" % name for name in _SERIF_VARIABLES)
    mono_vars = "\n".join("  %s: var(--font-mono);" % name for name in _MONO_VARIABLES)
    display_tracking = _num(float(preset.heading_tracking[:-2]) * 1.15) + "em" \
        if re.fullmatch(r"-?\d*\.?\d+em", preset.heading_tracking.strip()) else preset.heading_tracking
    hyphen_lang = ":lang(en), :lang(de), :lang(fr), :lang(es)"
    hyphen_selector = ", ".join(
        "%s :where(%s p):is(%s)" % (scope, container, hyphen_lang) for container in ("article", ".prose", "[data-prose]"))
    measure_selector = ", ".join(
        "%s :where(%s > p, %s > ul, %s > ol, %s > dl, %s > blockquote)" % ((scope,) + (container,) * 5)
        for container in ("article", ".prose", "[data-prose]"))
    return """/* Typography preset: %(name)s (%(id)s). System fonts only; nothing is embedded or fetched. */
%(scope)s {
  --font-heading: %(heading)s;
  --font-body: %(body)s;
  --font-mono: %(mono)s;
  --font-display: %(display)s;
  --type-base: %(base)s;
  --type-ratio: %(ratio)s;
  --type-weight-heading: %(hw)s;
  --type-weight-body: %(bw)s;
  --type-tracking-heading: %(tracking)s;
  --type-tracking-display: %(display_tracking)s;
  --type-leading-heading: %(hl)s;
  --type-leading-body: %(bl)s;
  --type-features: %(features)s;
  --type-numeric: %(numeric)s;
  --measure: 66ch;
  --measure-wide: 78ch;
%(steps)s
}
/* Template serif and mono variables are declared on inner elements by the templates, so they are set on
   every descendant here; the theme layer beats those declarations regardless of specificity. */
%(scope)s, %(scope)s * {
%(serif_vars)s
%(mono_vars)s
}
%(lang_variables)s
%(scope)s :where(body) {
  font-family: var(--font-body);
  font-size: var(--step-0);
  font-weight: var(--type-weight-body);
  line-height: var(--type-leading-body);
  font-feature-settings: var(--type-features);
  font-kerning: normal;
  font-optical-sizing: auto;
  text-rendering: optimizeLegibility;
  -webkit-text-size-adjust: 100%%;
}
%(scope)s :where([lang]):where(:lang(fa), :lang(ar), :lang(ur), :lang(he), :lang(ja), :lang(zh), :lang(ko), :lang(hi), :lang(th)) {
  font-family: var(--font-body);
}
%(scope)s :where(h1, h2, h3, h4, h5, h6) {
  font-family: var(--font-heading);
  font-weight: var(--type-weight-heading);
  letter-spacing: var(--type-tracking-heading);
  font-feature-settings: "kern" 1, "liga" 1, "calt" 1, "lnum" 1;
  font-variant-numeric: lining-nums;
  text-wrap: balance;
  hyphens: manual;
}
%(scope)s :where(h1) {
  font-family: var(--font-display);
  letter-spacing: var(--type-tracking-display);
}
%(leading_rules)s
%(scope)s :where(h1 + p, h2 + p) {
  margin-block-start: 0.4em;
}
%(scope)s :where(p, li, dd, blockquote, figcaption) {
  text-wrap: pretty;
}
%(scope)s :where(p, blockquote) {
  line-height: var(--type-leading-body);
}
%(scope)s :where(table, th, td, output, data, meter, [data-numeric]) {
  font-feature-settings: normal;
  font-variant-numeric: var(--type-numeric);
}
%(scope)s :where(code, kbd, samp, pre) {
  font-family: var(--font-mono);
  font-variant-ligatures: none;
  font-feature-settings: normal;
}
%(scope)s :where(a) {
  text-decoration-thickness: from-font;
  text-underline-offset: 0.16em;
}
%(scope)s :where(sup, sub) {
  font-size: 0.72em;
  line-height: 0;
}
%(measure_selector)s {
  max-inline-size: var(--measure);
}
%(hyphen_selector)s {
  hyphens: auto;
  hyphenate-limit-chars: 6 3 3;
}
@supports (hanging-punctuation: first) {
  %(scope)s :where(blockquote, q) {
    hanging-punctuation: first allow-end;
  }
}
""" % {
        "name": preset.name, "id": preset.id, "scope": scope, "heading": preset.heading,
        "body": preset.body, "mono": preset.mono, "display": preset.display, "base": preset.base,
        "ratio": _num(preset.scale), "hw": preset.heading_weight, "bw": preset.body_weight,
        "tracking": preset.heading_tracking, "display_tracking": display_tracking,
        "hl": _num(preset.heading_leading), "bl": _num(preset.body_leading),
        "features": preset.features, "numeric": preset.numeric, "steps": steps,
        "serif_vars": serif_vars, "mono_vars": mono_vars,
        "lang_variables": _lang_variables(preset, scope), "leading_rules": leading_rules,
        "measure_selector": measure_selector, "hyphen_selector": hyphen_selector,
    }


def _assemble(preset, scope):
    from template_typography_roles import role_css

    css = _preset_css(preset, scope)
    roles = role_css(preset, scope=scope) or ""
    parts = [css.rstrip("\n")]
    if roles.strip():
        parts.append(roles.strip("\n"))
    parts.append(_script_safety(preset, scope))
    return _clean_css("\n".join(parts))


def typography_css(preset_id, *, scope=":root", design=None):
    """Return the CSS for a preset. ``"from-design"`` needs ``design=`` (see design_typography_css)."""
    if preset_id == "from-design":
        if design is None:
            raise ValueError("The from-design typography needs a generated design: pass design=...")
        return design_typography_css(design, scope=scope)
    preset = TYPE_PRESETS.get(preset_id)
    if preset is None:
        raise ValueError("Unknown type preset %r. Known presets: %s, from-design" % (
            preset_id, ", ".join(TYPE_PRESETS)))
    return _assemble(preset, scope)


# --- from-design ----------------------------------------------------------

# class -> (weight, tracking, leading, ratio)
_HEADING_CRAFT = {
    "didone": (400, "-0.012em", 1.06, 1.333),
    "transitional": (600, "-0.016em", 1.12, 1.25),
    "oldstyle": (500, "-0.01em", 1.12, 1.25),
    "book": (600, "-0.015em", 1.12, 1.25),
    "slab": (700, "-0.005em", 1.12, 1.25),
    "display_serif": (700, "-0.01em", 1.06, 1.333),
    "roman_caps": (600, "0.02em", 1.15, 1.25),
    "neutral": (650, "-0.02em", 1.15, 1.2),
    "humanist": (650, "-0.01em", 1.18, 1.2),
    "geometric": (600, "-0.026em", 1.08, 1.25),
    "grotesk": (700, "-0.035em", 1.04, 1.333),
    "rounded": (700, "-0.012em", 1.15, 1.25),
    "techno": (600, "0.005em", 1.12, 1.25),
    "condensed": (700, "0.004em", 1.03, 1.333),
    "condensed_display": (400, "0.01em", 1.0, 1.333),
    "display": (700, "-0.02em", 1.08, 1.333),
    "mono": (600, "-0.02em", 1.15, 1.2),
    "script": (400, "0em", 1.2, 1.25),
    "handwriting": (400, "0em", 1.2, 1.25),
}
_NON_LATIN_CLASSES = frozenset({
    "jp_sans", "jp_serif", "sc_sans", "tc_sans", "tc_serif", "kr_sans", "thai_sans", "hebrew_sans",
    "arabic_sans", "arabic_naskh", "devanagari_sans",
})
_SERIF_CLASSES = frozenset({
    "didone", "transitional", "oldstyle", "book", "slab", "display_serif", "roman_caps",
    "jp_serif", "tc_serif", "arabic_naskh",
})


def _body_craft(cls):
    if cls in _SERIF_CLASSES:
        return "1.125rem", 1.65
    if cls in ("script", "handwriting"):
        return "1.1875rem", 1.7
    if cls in ("humanist", "rounded", "condensed", "geometric"):
        return "1.0625rem", 1.62
    if cls in _NON_LATIN_CLASSES:
        return "1.0625rem", 1.75
    return "1rem", 1.6


def _design_fonts(design):
    typography = (design or {}).get("typography") or {}
    heading = str(typography.get("heading") or "").strip()
    body = str(typography.get("body") or "").strip()
    if not heading and not body:
        raise ValueError("The design has no typography.heading or typography.body font")
    return heading or body, body or heading


def design_preset(design):
    """Build a TypePreset from the heading and body fonts a generated design picked."""
    heading_font, body_font = _design_fonts(design)
    heading_class = font_class(heading_font)
    body_class = font_class(body_font)
    weight, tracking, leading, ratio = _HEADING_CRAFT.get(heading_class, (650, "-0.015em", 1.15, 1.2))
    if heading_class in _NON_LATIN_CLASSES:
        weight, tracking, leading, ratio = 700, "0em", 1.3, 1.2
    base, body_leading = _body_craft(body_class)
    heading_stack = stack_for_font(heading_font)
    body_stack = stack_for_font(body_font)
    mono_font = next((font for font, cls in ((heading_font, heading_class), (body_font, body_class))
                      if cls == "mono"), None)
    mono = stack_for_font(mono_font) if mono_font else _MONO_UI
    if body_class == "mono":
        numeric = "tabular-nums slashed-zero lining-nums"
    else:
        numeric = _NUMERIC_UI
    if heading_class in _SERIF_CLASSES and heading_class not in ("slab", "display_serif"):
        eyebrow = "smallcaps"
    elif heading_class in ("script", "handwriting"):
        eyebrow = "none"
    else:
        eyebrow = "uppercase"
    body_weight = 400
    return TypePreset(
        id="from-design", name="From design: %s / %s" % (heading_font, body_font),
        summary="Installed-font stacks matching the design's %s heading and %s body fonts." % (
            heading_font, body_font),
        heading=heading_stack, body=body_stack, mono=mono, display=heading_stack,
        base=base, scale=ratio, heading_weight=weight, body_weight=body_weight,
        heading_tracking=tracking, heading_leading=leading, body_leading=body_leading,
        features=_FEATURES, numeric=numeric, eyebrow=eyebrow)


def design_typography_css(design, *, scope=":root"):
    """CSS equivalent to ``typography_css`` for the fonts a generated design picked."""
    return _assemble(design_preset(design), scope)
