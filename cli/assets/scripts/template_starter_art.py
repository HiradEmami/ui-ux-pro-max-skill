"""Drawings, icons and patterns of the starter pages, drawn for this project as inline SVG.

Someone with one sentence has no picture. These scenes give the first screen something to look at, offline and
without a licence question. Objects keep natural colours; sky, land, walls and one garment follow the colour set of
the page through the ``--p-*`` custom properties of ``template_starter_look``.

- ``ART``: name to description, in the order the command line prints.
- ``art_svg(name, label="")``: one scene. With no label it is hidden from screen readers.
- ``pattern_svg(seed)``: a geometric pattern, different for every seed.
- ``ICONS`` and ``icon_svg(name)``: 24-pixel line icons in the current text colour.
"""

from hashlib import sha256
from html import escape


MAIN, ACCENT, SKY, WALL, FLOOR, SOFT, INK = (
    f"var(--p-{name})" for name in ("main", "accent", "sky", "wall", "floor", "soft", "ink"))
WOOD, WOOD_D, WOOD_L, CREAM, WHITE, DARK = "#B5794A", "#8A5731", "#D9A878", "#FFF6E6", "#FFFFFF", "#22262B"
LEAF, LEAF_L, LEAF_D, RED, GOLD, PINK = "#3B8350", "#79BC74", "#2A6540", "#D8412F", "#F2B632", "#F2A0A8"
STEEL, GREY, WATER, WATER_L, BREAD, BREAD_D = "#8FA1B0", "#D5DCE2", "#2F7DB0", "#6DB3DC", "#DDA05A", "#B4732F"


def C(x, y, r, fill, more=""):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"{" " + more if more else ""}/>'


def E(x, y, rx, ry, fill, more=""):
    return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{fill}"{" " + more if more else ""}/>'


def R(x, y, w, h, fill, r=0, more=""):
    corner = f' rx="{r}"' if r else ""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}"{corner} fill="{fill}"{" " + more if more else ""}/>'


def P(d, fill, more=""):
    return f'<path d="{d}" fill="{fill}"{" " + more if more else ""}/>'


def L(d, stroke, width=6, more=""):
    return (f'<path d="{d}" fill="none" stroke="{stroke}" stroke-width="{width}" stroke-linecap="round" '
            f'stroke-linejoin="round"{" " + more if more else ""}/>')


def G(move, *parts):
    return f'<g transform="{move}">{"".join(parts)}</g>'


def _shade(x, y, rx, ry=10):
    return E(x, y, rx, ry, INK, 'opacity=".14"')


# Backdrops ---------------------------------------------------------------------------------------------------

def _sky(sun=True, sun_at=(520, 92)):
    return R(0, 0, 640, 440, SKY) + (C(*sun_at, 42, "#FFD95C") if sun else "")


def _cloud(x, y, size=1.0, fill=WHITE):
    return G(f"translate({x} {y}) scale({size})", P("M-62 22a24 24 0 0 1 6-47A34 34 0 0 1 8-40 28 28 0 0 1 52-24a24 24 0 0 1 8 46Z", fill))


def _tree(x, y, size=1.0, fill=LEAF_D):
    return G(f"translate({x} {y}) scale({size})", R(-7, -72, 14, 72, WOOD_D, 5), C(0, -102, 46, fill), C(-32, -78, 28, fill), C(32, -80, 30, fill))


def _hills():
    return (P("M0 270C120 200 220 236 330 246S540 190 640 232V440H0Z", LEAF_L) + P("M0 330C150 292 320 318 640 296V440H0Z", LEAF))


def _park(sun=True):
    return _sky(sun) + _hills() + _tree(93, 268, 1.0) + _tree(571, 254, 0.72, LEAF_D)


def _room(window=True, floor=330):
    parts = R(0, 0, 640, 440, WALL) + R(0, floor, 640, 440 - floor, FLOOR)
    if window:
        parts += R(56, 56, 150, 170, WHITE, 10) + R(66, 66, 130, 150, SKY, 4) + R(127, 66, 8, 150, WHITE) + R(66, 136, 130, 8, WHITE)
    return parts


def _table(y=330):
    return R(0, 0, 640, 440, WALL) + C(320, 210, 190, SOFT) + R(0, y, 640, 440 - y, WOOD_L) + R(0, y, 640, 9, WOOD, 0, 'opacity=".55"')


def _night():
    stars = "".join(C(x, y, r, CREAM, 'opacity=".9"') for x, y, r in (
        (60, 70, 3), (128, 138, 2), (190, 52, 2.5), (262, 104, 2), (396, 46, 3), (452, 130, 2), (580, 60, 2.5), (604, 188, 2), (36, 210, 2), (330, 30, 2), (520, 28, 2), (96, 262, 2)))
    return R(0, 0, 640, 440, "#1B2250") + stars


def _steam(x, y):
    return "".join(L(f"M{x + dx} {y}c-14-18 14-30 0-50s12-26 4-42", WHITE, 7, 'opacity=".8"') for dx in (-34, 0, 34))


def _bunting(y=30):
    fills = (MAIN, ACCENT, RED, WHITE)
    flags = "".join(P(f"M{x} {y + drop}l44 {slope}-22 46Z", fills[index % 4])
                    for index, (x, drop, slope) in enumerate(((22, 12, 12), (92, 30, 9), (164, 44, 6), (238, 52, 2), (312, 53, -1), (386, 50, -5), (458, 41, -8), (530, 28, -11))))
    return L(f"M-6 {y}Q320 {y + 108} 646 {y}", INK, 3, 'opacity=".55"') + flags


# Scenes ------------------------------------------------------------------------------------------------------

def _dog():
    return (_sky(True, (300, 84)) + _cloud(470, 84, 0.8) + _hills() + _tree(93, 268) + P("M0 392C180 356 420 366 640 350V440H0Z", "#F0DDB4") + _shade(318, 392, 140, 11)
            + L("M428 262C500 214 560 130 640 60", RED, 6)
            + '<g fill="#7B4A26"><rect x="232" y="312" width="24" height="80" rx="12" transform="rotate(9 244 312)"/><rect x="372" y="312" width="24" height="80" rx="12" transform="rotate(-9 384 312)"/></g>'
            + L("M214 262C176 246 160 214 172 180", "#9C6234", 20) + R(204, 234, 208, 100, "#9C6234", 50)
            + '<g fill="#9C6234"><rect x="262" y="310" width="26" height="84" rx="13" transform="rotate(-7 275 310)"/><rect x="342" y="310" width="26" height="84" rx="13" transform="rotate(7 355 310)"/></g>'
            + P("M236 318C290 336 340 336 388 314C372 332 340 336 312 336S256 334 236 318Z", "#F3E2C8")
            + P("M366 270L396 190L456 226L432 296Z", "#9C6234") + R(432, 190, 98, 50, "#F3E2C8", 25) + C(436, 200, 46, "#9C6234")
            + E(523, 203, 11, 9, "#1D1D1D") + L("M516 224Q500 232 486 226", "#1D1D1D", 3) + C(458, 194, 6.5, "#1D1D1D") + C(460, 192, 2, WHITE)
            + P("M412 166Q384 176 388 228Q394 250 412 242Q432 216 434 168Z", "#6A3D1D")
            + P("M386 238Q416 262 452 262L446 280Q408 280 380 256Z", RED) + C(420, 276, 9, "#FFD95C"))


def _cat():
    fur, light = "#5B5966", "#F3EDE4"
    return (_room() + _shade(330, 388, 150) + E(330, 376, 150, 26, MAIN) + E(330, 368, 150, 22, ACCENT)
            + L("M398 352C470 356 486 300 452 268", fur, 26)
            + P("M250 366C238 296 268 236 330 236S422 296 410 366Z", fur) + E(330, 326, 40, 48, light)
            + P("M268 172L262 98 316 136ZM392 172L398 98 344 136Z", fur) + P("M276 150L273 118 300 137ZM384 150L387 118 360 137Z", PINK)
            + E(330, 188, 72, 62, fur) + E(330, 214, 34, 24, light) + C(304, 182, 10, GOLD) + C(356, 182, 10, GOLD) + E(304, 182, 3.5, 8, DARK) + E(356, 182, 3.5, 8, DARK)
            + P("M322 202h16l-8 9Z", "#D9727B") + L("M330 211Q322 222 312 217M330 211Q338 222 348 217", DARK, 3)
            + L("M280 206L240 198M280 216L242 222M380 206L420 198M380 216L418 222", light, 2.5)
            + E(304, 364, 20, 12, light) + E(356, 364, 20, 12, light))


def _paws():
    def print_at(x, y, turn, size=1.0):
        return G(f"translate({x} {y}) rotate({turn}) scale({size})", P("M0-4C16-4 24 10 20 20 16 28 6 24 0 24S-16 28-20 20C-24 10-16-4 0-4Z", "#8A6A45"),
                 *(E(ex, ey, 6.5, 9, "#8A6A45", f'transform="rotate({lean} {ex} {ey})"') for ex, ey, lean in ((-22, -6, -24), (-9, -18, -8), (9, -18, 8), (22, -6, 24))))
    house = (R(400, 146, 170, 122, CREAM) + P("M380 152L485 66 590 152Z", MAIN) + R(540, 74, 22, 50, WOOD_D) + R(420, 172, 48, 42, "#FFE08A", 4) + L("M444 172V214M420 193H468", WHITE, 4)
             + R(500, 180, 48, 88, "#FFE08A", 4) + P("M500 180L476 190V278L500 268Z", WOOD_D))
    return (_sky(True, (120, 88)) + _cloud(270, 80, 0.75) + _hills() + _tree(330, 262, 0.8) + _tree(612, 262, 0.7) + house
            + P("M500 268H548C566 312 470 336 392 366 340 388 300 414 290 440H60C96 366 214 344 330 322 430 304 490 290 500 268Z", "#F0DDB4")
            + print_at(168, 404, 58, 1.15) + print_at(238, 366, 66, 1.0) + print_at(318, 362, 70, 0.86) + print_at(386, 332, 66, 0.74) + print_at(456, 320, 58, 0.62) + print_at(500, 294, 36, 0.52))


def _bread():
    cuts = "".join(P(f"M{x} 226q26-10 34 26q-26-2-34-26Z", CREAM, 'opacity=".85"') for x in (250, 306, 362))
    slice_ = lambda x, y: G(f"translate({x} {y})", P("M-42 44V-6a24 24 0 0 1 10-44h64a24 24 0 0 1 10 44v50Z", BREAD_D), P("M-34 36V-10a18 18 0 0 1 6-32h56a18 18 0 0 1 6 32v46Z", "#F6DDB2"))
    wheat = lambda x, y, turn: G(f"translate({x} {y}) rotate({turn})", L("M0 0V-120", GOLD, 5), *(E(side * 9, -60 - step * 17, 7, 12, GOLD, f'transform="rotate({side * 28} {side * 9} {-60 - step * 17})"') for step in range(4) for side in (-1, 1)))
    return (_table() + wheat(120, 330, -14) + wheat(150, 330, 6) + _shade(330, 350, 200)
            + R(150, 334, 360, 22, WOOD_D, 11) + P("M188 334C176 236 246 196 336 196S492 238 480 334Z", BREAD) + P("M188 334C184 306 188 284 198 266C236 300 420 306 474 276C482 294 482 314 480 334Z", BREAD_D, 'opacity=".45"')
            + cuts + slice_(520, 300) + slice_(560, 312))


def _coffee():
    return (_table() + _steam(310, 176) + _shade(320, 372, 170) + E(320, 362, 150, 22, WHITE) + E(320, 356, 104, 12, GREY)
            + L("M412 236C478 226 482 312 398 316", WHITE, 20) + P("M206 204H428C428 300 396 356 318 356S206 300 206 204Z", WHITE) + P("M210 262C218 324 252 356 318 356S412 324 424 262C360 284 270 284 210 262Z", MAIN)
            + E(317, 204, 111, 20, GREY) + E(317, 207, 98, 15, "#6B3F22") + P("M317 219c-20-9-24-18-12-19 6 0 10 3 12 6 2-3 6-6 12-6 12 1 8 10-12 19Z", "#E8C9A0")
            + G("translate(520 330) rotate(-8)", P("M-60 18C-52-34 52-34 60 18 40 4 24 6 0 6S-40 4-60 18Z", BREAD), L("M-30 6L-20-20M0 6V-22M30 6L20-20", BREAD_D, 5)))


def _meal():
    return (_table() + _steam(320, 188) + _shade(320, 390, 160) + P("M172 226H468C468 324 408 386 320 386S172 324 172 226Z", MAIN) + P("M184 280C200 346 250 386 320 386S440 346 456 280C380 306 260 306 184 280Z", INK, 'opacity=".18"')
            + E(320, 226, 148, 34, WHITE) + E(320, 229, 130, 26, "#E58A3A") + C(272, 226, 11, "#F6C15A") + C(346, 220, 13, "#F6C15A") + C(388, 233, 9, "#F6C15A")
            + P("M300 236c10-20 30-20 40-6-12 12-28 14-40 6Z", LEAF) + P("M236 236c6-14 22-16 32-6-10 10-22 12-32 6Z", LEAF_L)
            + L("M410 214L520 116", STEEL, 12) + E(530, 106, 24, 16, STEEL, 'transform="rotate(-42 530 106)"')
            + G("translate(116 350)", C(0, 0, 36, GOLD), C(0, 0, 28, "#FFF2B8"), L("M0-24V24M-24 0H24M-17-17L17 17M17-17L-17 17", GOLD, 3)) + P("M520 372c10-40 54-44 78-26-16 32-48 42-78 26Z", LEAF) + L("M522 372q34-10 60-22", LEAF_D, 3))


def _cake():
    berry = lambda x, y: C(x, y, 13, RED) + C(x - 4, y - 5, 3.5, WHITE, 'opacity=".6"') + P(f"M{x} {y - 11}q-4 -14 8 -16 6 8-8 16Z", LEAF)
    egg = lambda x, y, turn: E(x, y, 17, 22, CREAM, f'transform="rotate({turn} {x} {y})"')
    return (_table(336) + _shade(268, 398, 190) + _shade(520, 380, 96) + P("M428 232H612C608 306 578 344 520 344S432 306 428 232Z", MAIN) + E(520, 232, 92, 20, INK, 'opacity=".28"') + E(520, 229, 92, 18, "#F7E3B4")
            + L("M548 224L604 112", WOOD, 13) + R(478, 340, 84, 14, MAIN, 7) + egg(434, 366, -18) + egg(474, 374, 14)
            + P("M236 336H300L322 392H214Z", STEEL) + E(268, 394, 74, 13, STEEL) + E(268, 336, 176, 24, GREY) + E(268, 330, 176, 22, WHITE)
            + P("M128 216V312C128 332 190 346 268 346S408 332 408 312V216Z", BREAD) + P("M128 262Q268 298 408 262V284Q268 322 128 284Z", CREAM)
            + E(268, 216, 140, 32, WHITE) + P("M128 216v26q0 14 13 14t13-14q2-6 12-4v20q0 15 14 15t14-15q0-12 12-10v18q0 14 14 14t14-14q0-14 14-14t14 14v10q0 14 14 14t14-14v-16q2-12 14-10t13 10q0 12 13 12t13-14v-10q4-8 14-6t14-6q2 8 14 8t15-14V216Z", WHITE)
            + P("M128 226V312C128 330 176 342 236 345V250C176 246 128 238 128 226Z", INK, 'opacity=".05"') + "".join(berry(x, y) for x, y in ((186, 206), (238, 194), (298, 194), (350, 206), (212, 226), (268, 232), (324, 226))))


def _birthday():
    candles = "".join(R(x, 128, 12, 56, fill, 4) + P(f"M{x + 6} 96c14 18 8 30 0 30s-14-12 0-30Z", GOLD) for x, fill in ((262, MAIN), (314, RED), (366, MAIN)))
    drip = "M222 200h196v22q0 18-14 18t-14-16q0 34-18 34t-18-30q0 16-14 16t-14-18q0 40-18 40t-18-38q0 18-14 18t-14-20q0 24-15 24t-15-28Z"
    return (_table(346) + _bunting(18) + candles + _shade(320, 372, 170) + E(320, 366, 172, 20, WHITE) + R(182, 268, 276, 96, "#F7D9C4", 14) + R(182, 306, 276, 16, WHITE) + R(222, 182, 196, 90, ACCENT, 12)
            + P(drip, "#7A3B2A") + "".join(C(x, 268, 9, RED) for x in range(196, 460, 31))
            + G("translate(538 330)", R(-38, -46, 76, 64, MAIN, 6), R(-44, -58, 88, 18, INK, 5), R(-6, -58, 12, 76, ACCENT), L("M0-58c-30-34-38 4 0 0 30-34 38 4 0 0", ACCENT, 6)))


def _party():
    def balloon(x, y, fill, size=1.0):
        return G(f"translate({x} {y}) scale({size})", L("M0 78C-14 130 18 170-4 236", INK, 2.5, 'opacity=".5"'), E(0, 0, 58, 72, fill), P("M-9 82L0 68 9 82Z", fill), E(-20, -26, 11, 18, WHITE, 'opacity=".45" transform="rotate(24 -20 -26)"'))
    bits = "".join(R(x, y, 16, 8, fill, 3, f'transform="rotate({turn} {x} {y})"') for x, y, fill, turn in (
        (70, 330, RED, 30), (128, 386, MAIN, -20), (196, 344, GOLD, 60), (262, 402, RED, 10), (404, 392, MAIN, 40), (470, 348, GOLD, -35), (540, 396, RED, 15), (596, 330, MAIN, 70), (330, 366, ACCENT, 25), (40, 262, GOLD, 80), (606, 252, ACCENT, 12)))
    return (R(0, 0, 640, 440, WALL) + P("M0 360C160 330 470 330 640 360V440H0Z", FLOOR) + _bunting(10) + balloon(196, 210, RED, 0.9) + balloon(446, 214, GOLD, 0.92)
            + balloon(262, 176, ACCENT, 1.02) + balloon(386, 172, SOFT, 1.0) + balloon(322, 206, MAIN, 1.16) + bits)


def _wedding():
    leaf = lambda x, y, turn, fill=LEAF: P(f"M0 0C14-24 40-24 54 0 40 22 14 22 0 0Z", fill, f'transform="translate({x} {y}) rotate({turn})"')
    flower = lambda x, y, r, fill: G(f"translate({x} {y})", *(C(round(r * 0.75 * a), round(r * 0.75 * b), r * 0.62, fill) for a, b in ((0, -1), (.95, -.3), (.6, .8), (-.6, .8), (-.95, -.3))), C(0, 0, r * 0.42, GOLD))
    spray = "".join(leaf(x, y, turn, fill) for x, y, turn, fill in (
        (120, 330, -70, LEAF), (150, 344, -30, LEAF_L), (196, 360, 0, LEAF), (250, 372, 14, LEAF_L), (500, 330, -110, LEAF), (470, 344, -150, LEAF_L), (430, 360, 180, LEAF), (380, 372, 166, LEAF_L), (104, 286, -96, LEAF_L), (520, 286, -84, LEAF_L)))
    return (R(0, 0, 640, 440, WALL) + C(320, 210, 176, SOFT) + spray + flower(150, 330, 34, WHITE) + flower(208, 362, 26, PINK) + flower(490, 330, 34, WHITE) + flower(432, 362, 26, PINK) + flower(320, 378, 30, WHITE)
            + '<g fill="none" stroke-width="22"><circle cx="272" cy="220" r="74" stroke="#D99A1E"/><circle cx="368" cy="220" r="74" stroke="#F2B632"/><path d="M297.3 150.5A74 74 0 0 1 339.1 188.7" stroke="#D99A1E"/></g>'
            + P("M340 128l28-34 28 34-28 30Z", "#BFE3F5") + P("M340 128h56l-28 30Z", "#8CC5E3") + P("M352 128l16-34 16 34Z", WHITE, 'opacity=".75"'))


def _graduation():
    return (_sky(False) + _cloud(120, 96, 0.9) + _cloud(520, 132, 0.8) + P("M0 350C180 320 460 320 640 350V440H0Z", LEAF_L) + _shade(320, 384, 170)
            + P("M210 226V310C250 350 390 350 430 310V226Z", INK) + P("M320 120L540 206 320 292 100 206Z", MAIN) + P("M320 120L540 206 320 292 100 206Z", INK, 'opacity=".2"') + P("M320 134L506 206 320 278 134 206Z", MAIN)
            + C(320, 206, 9, ACCENT) + L("M320 206L492 236V300", ACCENT, 6) + P("M480 298h24l6 50h-36Z", ACCENT)
            + G("translate(196 372) rotate(-10)", R(-84, -20, 168, 40, CREAM, 20), C(76, 0, 20, "#EADBBE"), C(76, 0, 9, CREAM), R(-12, -20, 20, 40, RED), P("M-12 18l-12 32 20-10 6 14 6-36Z", RED)))


def _music():
    keys = "".join(R(214 + index * 24, 262, 22, 44, WHITE, 3) for index in range(9)) + "".join(R(230 + index * 24, 262, 13, 26, DARK, 2) for index in (0, 1, 3, 4, 5, 7))
    note = lambda x, y, fill: G(f"translate({x} {y})", E(0, 0, 15, 11, fill, 'transform="rotate(-18)"'), R(10, -62, 6, 62, fill, 3), P("M10-62c24 2 30 18 24 36-4-14-12-18-24-18Z", fill))
    return (_room() + _shade(322, 398, 190) + R(192, 118, 256, 132, INK, 10) + R(208, 134, 224, 84, MAIN, 6) + R(270, 146, 100, 68, CREAM, 3) + L("M282 164h76M282 178h76M282 192h50", GREY, 4)
            + P("M178 246H462V312H178Z", INK) + keys + R(178, 306, 284, 18, INK, 4) + R(198, 322, 22, 74, INK, 4) + R(420, 322, 22, 74, INK, 4)
            + R(270, 366, 100, 14, MAIN, 7) + L("M286 380V404M354 380V404", WOOD_D, 8) + note(500, 180, RED) + note(556, 124, MAIN) + note(490, 92, INK) + G("translate(548 300)", R(-26, 28, 52, 48, ACCENT, 8), P("M0 30C-40 10-34-30-12-34 0-20 2 6 0 30ZM0 30C40 6 34-28 14-40 2-22-2 6 0 30Z", LEAF)))


def _guitar():
    body = (E(0, 92, 92, 84, WOOD_D) + E(0, -2, 68, 62, WOOD_D) + E(0, 92, 82, 74, "#E0A560") + E(0, -2, 58, 52, "#E0A560") + R(-46, 18, 92, 50, "#E0A560")
            + C(0, 36, 27, WOOD_D) + C(0, 36, 21, DARK) + R(-34, 112, 68, 13, WOOD_D, 5) + P("M34 50C66 58 62 100 40 108 48 86 44 66 30 60Z", MAIN)
            + R(-12, -196, 24, 214, WOOD_D, 3) + "".join(R(-12, y, 24, 3, GOLD) for y in range(-176, 4, 24))
            + P("M-15-250Q0-262 15-250L18-196H-18Z", DARK) + "".join(C(side * 22, y, 6, STEEL) for side in (-1, 1) for y in (-240, -224, -208))
            + L("M-6-206V116M-2-206V116M2-206V116M6-206V116", CREAM, 1.4))
    note = lambda x, y, fill: G(f"translate({x} {y})", E(0, 0, 15, 11, fill, 'transform="rotate(-18)"'), R(10, -62, 6, 62, fill, 3), P("M10-62c24 2 30 18 24 36-4-14-12-18-24-18Z", fill))
    return (_room() + E(330, 396, 262, 26, MAIN, 'opacity=".28"') + _shade(300, 394, 130)
            + R(438, 296, 128, 18, WOOD, 8) + L("M456 314L444 394M548 314L560 394", WOOD_D, 10) + R(466, 268, 74, 28, MAIN, 5) + R(474, 252, 62, 17, ACCENT, 4)
            + G("translate(292 232) rotate(14) scale(.88)", body) + note(446, 176, RED) + note(506, 116, MAIN) + note(566, 186, INK))


def _fitness():
    bell = G("translate(300 262) rotate(-14)", R(-128, -11, 256, 22, STEEL, 11), R(-150, -58, 34, 116, INK, 12), R(-118, -44, 24, 88, MAIN, 9), R(116, -58, 34, 116, INK, 12), R(94, -44, 24, 88, MAIN, 9))
    return (_room(False, 316) + C(320, 190, 150, SOFT) + E(320, 372, 262, 30, MAIN, 'opacity=".28"') + bell + _shade(330, 378, 200)
            + G("translate(500 300)", P("M-34-20C-44-84 44-84 34-20", "none", f'stroke="{INK}" stroke-width="16"'), C(0, 26, 54, INK), C(0, 26, 26, ACCENT))
            + G("translate(126 286)", R(-26, -44, 52, 118, WATER_L, 14), R(-26, 0, 52, 74, WATER, 14), R(-16, -66, 32, 24, INK, 6)))


def _football():
    ball = (C(320, 292, 86, WHITE) + P("M320 254l36 26-14 42h-44l-14-42Z", DARK) + P("M320 206l24 8-24 20-24-20ZM403 270l2 26-22 4-10-24ZM237 270l-2 26 22 4 10-24ZM368 364l-24 13-12-19 18-22ZM272 364l24 13 12-19-18-22Z", DARK)
            + L("M320 254V234M356 280L373 276M342 322L350 336M298 322L290 336M284 280L267 276", DARK, 4))
    net = "".join(f"M{x} 92V262" for x in range(150, 500, 34)) + "".join(f"M130 {y}H510" for y in range(120, 262, 28))
    return (_sky(True, (556, 74)) + P("M0 250C200 232 440 232 640 250V440H0Z", LEAF_L) + L(net, WHITE, 2.5, 'opacity=".75"') + L("M130 268V88H510V268", WHITE, 12) + R(0, 300, 640, 140, LEAF)
            + P("M0 300h640v34H0ZM0 372h640v34H0Z", LEAF_D, 'opacity=".35"') + L("M-10 420Q320 340 650 420", WHITE, 6, 'opacity=".8"') + _shade(330, 382, 92) + ball)


def _health():
    return (R(0, 0, 640, 440, WALL) + C(320, 220, 184, SOFT) + _shade(320, 396, 150) + R(196, 68, 248, 322, INK, 20) + R(212, 88, 216, 286, WHITE, 8) + R(268, 50, 104, 40, STEEL, 12) + C(320, 62, 9, WHITE)
            + P("M320 262C236 208 246 144 286 144c18 0 28 12 34 24 6-12 16-24 34-24 40 0 50 64-34 118Z", RED) + L("M244 206h40l14-28 20 54 16-38 10 12h52", WHITE, 7)
            + L("M240 300h20M282 300h118M240 330h20M282 330h92", GREY, 10) + C(250, 300, 9, MAIN) + C(250, 330, 9, MAIN)
            + G("translate(520 316)", R(-34, -40, 68, 104, ACCENT, 14), R(-24, -62, 48, 26, INK, 6), R(-22, -8, 44, 40, WHITE, 6), P("M-5 0h10v9h9v10h-9v9h-10v-9h-9V9h9Z", MAIN))
            + G("translate(122 338) rotate(-28)", R(-46, -18, 92, 36, WHITE, 18), P("M0-18h28a18 18 0 0 1 0 36H0Z", MAIN)))


def _scissors():
    blade = lambda sign: G(f"rotate({sign * 17})", P("M-7 24C-12-60-4-150 2-176 12-150 12-60 9 24Z", GREY), P("M2-176C12-150 12-60 9 24H1Z", STEEL), f'<ellipse cx="{sign * -10}" cy="66" rx="25" ry="36" fill="none" stroke="{MAIN}" stroke-width="15"/>')
    return (R(0, 0, 640, 440, WALL) + R(0, 348, 640, 92, FLOOR) + f'<ellipse cx="250" cy="186" rx="124" ry="146" fill="{INK}"/>' + E(250, 186, 108, 130, SKY) + P("M190 120q30-50 90-54M196 250q-10-20-10-50", "none", f'stroke="{WHITE}" stroke-width="9" stroke-linecap="round" opacity=".7"')
            + P("M206 326h88l18 26H188Z", INK) + G("translate(440 246) rotate(24)", blade(1), blade(-1), C(0, 10, 9, INK))
            + G("translate(118 372) rotate(-6)", R(-76, -16, 152, 18, INK, 6), "".join(R(-72 + index * 11, 0, 5, 30, INK, 2) for index in range(14)))
            + G("translate(566 330)", R(-26, -26, 52, 80, ACCENT, 10), R(-10, -52, 20, 28, INK, 4), R(-24, -62, 36, 12, INK, 5)))


def _clothes():
    hanger = lambda x: L(f"M{x} 108c0-14 14-10 12-22s-20-8-18 2M{x} 108l-44 26M{x} 108l44 26", STEEL, 5)
    return (_room(False, 352) + _shade(320, 396, 230) + L("M96 392V82M544 392V82M72 392h48M520 392h48", WOOD_D, 11) + L("M84 84H556", WOOD_D, 11) + hanger(188) + hanger(322) + hanger(454)
            + P("M144 132L188 118 232 132 262 172 234 190 230 178V286H146V178L142 190 114 172Z", MAIN) + P("M170 124q18 20 36 0", WALL)
            + P("M288 128l20-8q14 16 28 0l20 8-8 62 40 146H256l40-146Z", ACCENT) + R(292, 188, 60, 10, INK, 4)
            + P("M410 132L454 118 498 132 512 306H486L482 180V312H426V180L422 306H396Z", INK) + P("M454 126V312", "none", f'stroke="{WALL}" stroke-width="4"') + "".join(C(464, y, 4, ACCENT) for y in (170, 206, 242, 278)))


def _plant():
    pot = lambda x, y, w, h, fill: P(f"M{x - w / 2} {y - h}H{x + w / 2}L{x + w * .36} {y}H{x - w * .36}Z", fill) + R(x - w / 2 - 6, y - h - 10, w + 12, 20, fill, 6) + R(x - w / 2 - 6, y - h + 4, w + 12, 6, INK, 0, 'opacity=".14"')
    frond = lambda x, y, turn, size, fill: P("M0 0C-46-40-40-110 0-150 40-110 46-40 0 0Z", fill, f'transform="translate({x} {y}) rotate({turn}) scale({size})"') + L("M0-8V-120", LEAF_D, 3, f'transform="translate({x} {y}) rotate({turn}) scale({size})" opacity=".6"')
    return (_room(True, 346) + _shade(320, 388, 240)
            + "".join(frond(326, 262, turn, size, fill) for turn, size, fill in ((-62, .92, LEAF_L), (60, .95, LEAF_L), (-34, 1.12, LEAF), (32, 1.14, LEAF), (0, 1.28, LEAF_D))) + pot(326, 382, 128, 118, MAIN)
            + "".join(frond(498, 312, turn, .55, fill) for turn, fill in ((-48, LEAF), (0, LEAF_L), (46, LEAF))) + pot(498, 384, 82, 70, ACCENT)
            + L("M158 330V262", LEAF_D, 5) + "".join(C(158 + dx, 246 + dy, 13, RED) for dx, dy in ((0, -17), (16, -5), (10, 14), (-10, 14), (-16, -5))) + C(158, 246, 9, GOLD) + P("M158 306c-28-4-34-22-32-32 20 2 32 14 32 32Z", LEAF) + pot(158, 384, 70, 58, WOOD))


def _cleaning():
    bubbles = "".join(C(x, y, r, WHITE, 'opacity=".85"') + C(x - r * .3, y - r * .3, r * .22, SKY) for x, y, r in ((216, 214, 28), (262, 186, 36), (314, 206, 30), (180, 236, 20), (344, 232, 20), (286, 128, 16), (208, 150, 11), (338, 154, 10)))
    return (_room(True, 338) + _shade(320, 394, 220) + bubbles + P("M156 236H372L350 386H178Z", MAIN) + R(148, 226, 232, 22, INK, 9) + P("M156 232C164 124 364 124 372 232", "none", f'stroke="{STEEL}" stroke-width="7"')
            + G("translate(462 296)", P("M-38-30Q-38-52-16-58V-80H20V-58Q40-50 40-28V72a18 18 0 0 1-18 18H-20a18 18 0 0 1-18-18Z", ACCENT), P("M-22-80h52l22-24v-14h-74Z", INK), P("M-52-102h22v-14h-22Z", INK), R(-26, -8, 54, 54, WHITE, 6), P("M0 0l6 13 14 2-10 10 2 14-12-7-12 7 2-14-10-10 14-2Z", MAIN), L("M-68-118l-22-10M-68-108h-24M-68-98l-22 10", WHITE, 5))
            + G("translate(560 352) rotate(-6)", R(-44, -18, 88, 44, GOLD, 9), R(-44, -30, 88, 18, LEAF, 7)))


def _tools():
    return (_table(326) + _shade(320, 390, 220) + G("translate(236 196) rotate(-18)", R(-11, -30, 22, 170, WOOD, 9), P("M-62-66h96q34 0 44 24l-30 10H-62Z", STEEL), R(-66, -70, 26, 42, INK, 5))
            + G("translate(410 190) rotate(20)", P("M-15 130V-6A44 44 0 0 1-24-84V-44L0-32 24-44V-84A44 44 0 0 1 15-6V130a15 15 0 0 1-30 0Z", STEEL), C(0, 126, 7, WALL))
            + G("translate(322 206)", R(-8, -10, 16, 128, STEEL, 3), P("M-8-10L0-30 8-10Z", STEEL), R(-17, -120, 34, 104, ACCENT, 13), L("M-6-104V-34M6-104V-34", INK, 4, 'opacity=".3"'))
            + P("M156 262H484V384H156Z", RED) + R(144, 248, 352, 34, "#B22F20", 8) + R(156, 322, 328, 8, "#B22F20") + R(292, 300, 56, 34, GOLD, 6) + C(320, 317, 6, INK))


def _house():
    window = lambda x, y: R(x, y, 56, 56, WHITE, 5) + R(x + 6, y + 6, 44, 44, "#FFE7A6", 2) + R(x + 25, y + 6, 6, 44, WHITE) + R(x + 6, y + 25, 44, 6, WHITE)
    return (_sky() + _cloud(140, 90, .85) + _hills() + _tree(120, 330, 1.05) + _tree(544, 326, .9, LEAF_D) + P("M280 440C292 402 306 386 304 366H350C350 390 372 410 386 440Z", "#F0DDB4")
            + R(410, 120, 34, 74, WOOD_D) + R(196, 206, 256, 162, CREAM) + P("M166 222L324 98 482 222Z", MAIN) + P("M166 222L324 98 482 222 466 232 324 120 182 232Z", INK, 'opacity=".22"')
            + R(296, 278, 62, 90, WOOD, 5) + C(346, 326, 5, GOLD) + window(218, 256) + window(380, 256) + C(324, 178, 20, WHITE) + C(324, 178, 13, "#FFE7A6")
            + "".join(C(x, 368, 17, LEAF_D) for x in (212, 236, 262, 392, 416, 440)))


def _camera():
    photo = lambda x, y, turn, inner: G(f"translate({x} {y}) rotate({turn})", R(-64, -72, 128, 150, WHITE, 4), R(-54, -62, 108, 106, SKY), inner)
    return (R(0, 0, 640, 440, WALL) + R(0, 330, 640, 110, WOOD_L) + photo(140, 218, -12, C(26, -34, 13, GOLD) + P("M-54 44V8L-20-22 8 10 26-4 54 22V44Z", LEAF)) + photo(508, 208, 10, P("M-54 44V14H54V44Z", WATER) + P("M-12-40V8H-44ZM-4-26V8H26Z", WHITE) + P("M-50 14H34L22 28H-36Z", RED))
            + _shade(324, 388, 190) + R(272, 142, 104, 50, INK, 12) + R(172, 172, 304, 206, INK, 26) + R(172, 214, 304, 108, MAIN) + R(196, 152, 48, 24, STEEL, 7)
            + C(324, 274, 88, DARK) + C(324, 274, 74, STEEL) + C(324, 274, 62, DARK) + C(324, 274, 40, "#2C4A7C") + C(324, 274, 20, "#16233D") + C(304, 252, 12, WHITE, 'opacity=".75"') + R(424, 188, 34, 18, ACCENT, 5))


def _paint():
    return (_room(False, 344) + _shade(300, 398, 220) + L("M214 60L150 402M322 60L386 402M268 300V404", WOOD_D, 11) + R(150, 78, 236, 214, WHITE, 4) + R(162, 90, 212, 190, SKY)
            + C(328, 130, 22, GOLD) + P("M162 280V220C200 180 240 200 276 214S346 190 374 206V280Z", LEAF_L) + P("M162 280V248C220 226 300 238 374 232V280Z", MAIN) + R(138, 290, 260, 16, WOOD, 5)
            + G("translate(500 304)", P("M-78 6C-82-52-22-78 28-66 84-54 92 6 58 22 34 30 28 12 12 22-4 34 12 52-10 62-46 70-76 44-78 6Z", WOOD_L), C(-38, -8, 14, RED), C(-10, -36, 14, GOLD), C(28, -36, 14, MAIN), C(52, -6, 13, LEAF), C(-36, 28, 12, INK))
            + G("translate(452 196) rotate(34)", R(-6, -20, 12, 120, WOOD, 5), R(-8, -44, 16, 28, STEEL, 3), P("M-9-44C-12-66 0-74 2-86 10-70 10-60 9-44Z", RED)))


def _books():
    book = lambda x, y, w, h, fill, band=CREAM: R(x, y, w, h, fill, 6) + R(x + 18, y, 8, h, band, 0, 'opacity=".75"') + R(x + w - 26, y, 8, h, band, 0, 'opacity=".75"')
    return (_room(True, 346) + _shade(326, 390, 210) + book(172, 340, 300, 44, MAIN) + book(196, 298, 262, 42, RED) + book(182, 254, 272, 44, INK) + book(214, 214, 226, 40, GOLD, WOOD_D)
            + G("translate(326 186)", P("M0 24C-34-4-92-4-122 6V-74C-92-84-34-84 0-56 34-84 92-84 122-74V6C92-4 34-4 0 24Z", WHITE), P("M0 24V-56", "none", f'stroke="{GREY}" stroke-width="5"'), L("M-98-48q42-8 78 10M-98-26q42-8 78 10M98-48q-42-8-78 10M98-26q-42-8-78 10", GREY, 5))
            + G("translate(540 344)", C(-13, 6, 26, RED), C(13, 6, 26, RED), L("M0-14c0-16 6-22 14-26", WOOD_D, 5), P("M4-28c10-16 26-14 32-8-8 12-22 14-32 8Z", LEAF)))


def _science():
    bubbles = "".join(C(x, y, r, WHITE, 'opacity=".6"') for x, y, r in ((300, 296, 9), (334, 316, 12), (318, 262, 6), (352, 286, 7), (286, 326, 6)))
    tube = lambda x, fill, level: R(x, 222, 34, 134, WHITE, 17, 'opacity=".9"') + P(f"M{x} {level}h34V339a17 17 0 0 1-34 0Z", fill) + R(x - 5, 214, 44, 12, GREY, 5)
    return (_table(362) + _shade(320, 390, 230) + P("M294 96H350V196L418 340Q428 374 396 374H248Q216 374 226 340L294 196Z", WHITE, 'opacity=".92"') + P("M262 268H382L412 342Q418 364 396 364H248Q226 364 232 342Z", MAIN) + bubbles + R(282, 82, 80, 20, STEEL, 8)
            + L("M368 220l20 42", WHITE, 7, 'opacity=".7"') + "".join(C(x, y, r, MAIN, f'opacity="{o}"') for x, y, r, o in ((322, 60, 10, .8), (346, 36, 7, .6), (304, 30, 5, .5)))
            + tube(108, RED, 284) + tube(158, GOLD, 258) + R(90, 300, 122, 16, WOOD, 5) + R(90, 354, 122, 20, WOOD_D, 5)
            + G("translate(500 232)", '<g fill="none" stroke-width="7"><ellipse rx="84" ry="30" stroke="var(--p-ink)"/><ellipse rx="84" ry="30" stroke="var(--p-ink)" transform="rotate(60)"/><ellipse rx="84" ry="30" stroke="var(--p-ink)" transform="rotate(120)"/></g>', C(0, 0, 16, RED), C(84, 0, 10, ACCENT), C(-42, 73, 10, ACCENT), C(-42, -73, 10, ACCENT)))


def _school():
    return (_room(False, 344) + R(112, 52, 360, 214, WOOD, 10) + R(126, 66, 332, 186, "#2C5A46", 4) + L("M156 112h56M184 84v56M240 112h44", WHITE, 7) + L("M318 84q34-6 30 20t-34 30h40", WHITE, 7)
            + L("M156 208L196 168 236 208ZM280 214a24 24 0 1 0 .1 0M352 172h48v42h-48Z", WHITE, 5, 'opacity=".85"') + R(212, 258, 60, 10, WHITE, 3) + _shade(330, 392, 240)
            + R(60, 366, 520, 18, WOOD_D, 6) + R(178, 326, 150, 20, MAIN, 4) + R(168, 346, 172, 20, RED, 4)
            + G("translate(486 276)", L("M-52-34A62 62 0 1 0 44 44", WOOD_D, 8), C(0, 0, 52, WATER_L), P("M-30-40C-6-52 4-34-8-22S-30-10-44-6C-50-24-40-34-30-40ZM10-6C34-16 48-4 44 14S20 44 10 30 0 0 10-6ZM-24 14c14-2 18 12 8 24-14-2-20-14-8-24Z", LEAF), R(-5, 60, 10, 24, WOOD_D), R(-36, 80, 72, 12, WOOD_D, 6))
            + G("translate(118 300) rotate(8)", R(-10, -92, 20, 130, GOLD, 2), P("M-10-92L0-118 10-92Z", CREAM), P("M-4-108L0-118 4-108Z", DARK), R(-10, 30, 20, 16, PINK, 4)))


def _mountain():
    return (_sky(True, (142, 104)) + _cloud(470, 86, .9) + P("M-20 340L150 170 262 276 402 104 660 350V440H-20Z", "#7E93A8") + P("M402 104L462 162 428 178 404 158 372 184 348 170ZM150 170L190 208 164 220 146 206 122 220 110 210Z", WHITE)
            + P("M0 330C140 280 300 316 420 304S580 290 640 306V440H0Z", LEAF) + P("M0 384C200 350 420 372 640 356V440H0Z", LEAF_D)
            + _tree(68, 366, .75, "#1F4D32") + _tree(566, 356, .9, "#1F4D32") + _tree(616, 372, .7, LEAF_D) + P("M150 392C190 352 420 346 486 384 520 412 420 440 300 440S120 424 150 392Z", WATER_L) + L("M214 392q16-9 32 0M330 408q16-9 32 0M402 386q14-8 28 0", WHITE, 5, 'opacity=".8"')
            + _tree(118, 372, .85, "#1F4D32"))


def _sea():
    wave = lambda y, fill: P(f"M0 {y}" + "".join(f"q20-14 40 0t40 0" for _ in range(8)) + "V440H0Z", fill)
    return (_sky(True, (500, 96)) + _cloud(130, 92, .95) + P("M470 268C500 214 596 208 660 268Z", LEAF) + wave(268, WATER_L) + L("M308 84V296", WOOD_D, 9)
            + P("M320 92C420 140 440 210 436 262H320Z", WHITE) + P("M296 116C232 160 206 214 200 262H296Z", ACCENT) + P("M312 84l44 14-44 14Z", RED) + P("M176 284H452C442 332 420 350 392 350H236C206 350 184 326 176 284Z", MAIN) + R(176, 284, 276, 14, CREAM, 4)
            + wave(336, WATER) + L("M60 384q18-10 36 0M250 402q18-10 36 0M470 380q18-10 36 0", WHITE, 5, 'opacity=".6"') + L("M88 176q14-14 26 0 12-14 26 0M176 138q10-10 20 0 10-10 20 0", INK, 4))


def _plane():
    return (_sky(True, (548, 82)) + _cloud(118, 330, 1.35) + _cloud(520, 352, 1.5) + _cloud(330, 402, 1.7) + _cloud(196, 92, .7)
            + L("M20 268C130 250 176 214 214 238", WHITE, 6, 'stroke-dasharray="2 18"')
            + G("translate(352 210) rotate(-14)", P("M-128-6L-168-66H-136L-86-14Z", MAIN), P("M-150-8H96C140-8 168 8 168 20S136 40 96 40H-96C-128 40-150 20-150-8Z", WHITE), P("M-150-8H-120L-96 40C-128 40-150 20-150-8Z", MAIN), P("M112-6H140L124 8H112Z", INK), P("M-22 18H38L-46 116H-84Z", INK, 'opacity=".9"'), P("M-22 18H38L-46 116H-84Z", MAIN), P("M10-8H46L-2-74H-28Z", MAIN), "".join(C(x, 8, 7, WATER_L) for x in range(-70, 100, 26))))


def _city():
    def tower(x, y, w, fill, lit=ACCENT):
        windows = "".join(R(x + 12 + column * 22, y + 16 + row * 28, 11, 15, lit if (row * 3 + column * 5 + x) % 4 else fill, 2, 'opacity=".9"')
                          for row in range(int((330 - y) // 28)) for column in range(int((w - 14) // 22)))
        return R(x, y, w, 352 - y, fill, 4) + windows
    return (_sky(True, (102, 92)) + _cloud(500, 78, .9) + "".join(R(x, y, w, 340 - y, SOFT) for x, y, w in ((20, 200, 70), (250, 150, 64), (430, 180, 80), (560, 210, 70)))
            + tower(70, 176, 86, MAIN) + tower(168, 116, 76, INK) + tower(256, 208, 96, RED, CREAM) + tower(364, 92, 84, MAIN) + tower(460, 164, 92, INK) + L("M406 92V52", STEEL, 5)
            + R(0, 348, 640, 92, "#5C6670") + L("M20 396H620", WHITE, 6, 'stroke-dasharray="34 26"') + R(0, 340, 640, 14, GREY)
            + G("translate(196 372)", R(-62, -38, 124, 46, GOLD, 12), P("M-36-38L-22-66H32L46-38Z", GOLD), P("M-26-40L-16-60H4V-40ZM10-40V-60H28L36-40Z", SKY), C(-34, 8, 14, DARK), C(34, 8, 14, DARK), C(-34, 8, 6, GREY), C(34, 8, 6, GREY)) + _tree(590, 344, .6, LEAF))


def _bridge():
    arch = lambda x, top, w, foot, fill: P(f"M{x} {foot}V{top + w * .62:.0f}C{x} {top + w * .3:.0f} {x + w * .3:.0f} {top + 4} {x + w / 2} {top}C{x + w * .7:.0f} {top + 4} {x + w} {top + w * .3:.0f} {x + w} {top + w * .62:.0f}V{foot}Z", fill)
    minaret = lambda x: R(x - 7, 96, 14, 142, CREAM) + R(x - 11, 90, 22, 9, MAIN, 3) + P(f"M{x - 8} 90C{x - 8} 78 {x - 3} 74 {x} 62C{x + 3} 74 {x + 8} 78 {x + 8} 90Z", MAIN)
    return (_sky(True, (524, 88)) + _cloud(118, 74, .8) + P("M0 236C90 150 160 176 236 214C330 128 420 150 480 196C540 160 600 176 640 200V290H0Z", SOFT)
            + minaret(238) + minaret(402) + R(254, 176, 132, 62, CREAM) + R(292, 150, 56, 28, WALL) + P("M282 154C262 116 300 96 320 70C340 96 378 116 358 154Z", MAIN) + L("M320 70V54", ACCENT, 5) + arch(300, 184, 40, 238, INK)
            + R(0, 330, 640, 110, WATER) + R(0, 232, 640, 14, WOOD_L) + R(0, 244, 640, 112, BREAD)
            + "".join(arch(x, 252, 24, 284, BREAD_D) for x in range(12, 640, 40)) + "".join(arch(x, 292, 54, 356, WATER) + arch(x + 7, 300, 40, 344, INK) for x in range(13, 640, 80))
            + "".join(P(f"M{x} 356H{x + 26}L{x + 20} 366H{x + 6}Z", WOOD_D) for x in range(-13, 640, 80)) + L("M60 392h90M232 408h120M446 388h84M540 418h60M20 424h70", WATER_L, 6))


def _bike():
    wheel = lambda x: f'<circle cx="{x}" cy="306" r="74" fill="none" stroke="{DARK}" stroke-width="11"/><g stroke="{STEEL}" stroke-width="3"><path d="M{x} 236V376M{x - 70} 306H{x + 70}M{x - 49} 257L{x + 49} 355M{x + 49} 257L{x - 49} 355"/></g>' + C(x, 306, 11, DARK)
    return (_park() + P("M0 374C200 356 440 360 640 348V440H0Z", "#F0DDB4") + _shade(320, 388, 190) + wheel(208) + wheel(436)
            + L("M208 306L268 206H396L318 306ZM268 206L318 306M396 206L436 306", MAIN, 14) + L("M268 206L256 168M396 206L386 158Q412 134 436 158", DARK, 11) + R(224, 154, 68, 18, WOOD_D, 9) + C(318, 306, 21, DARK) + L("M318 306L344 338M330 342h30", DARK, 8)
            + P("M404 176h76l-9 58h-58Z", WOOD) + L("M410 196h66M414 214h58", WOOD_D, 4) + C(424, 166, 14, RED) + C(444, 158, 15, GOLD) + C(464, 168, 13, PINK) + P("M428 176q14-18 32 0Z", LEAF))


def _car():
    return (_sky(True, (92, 86)) + _cloud(270, 84, .9) + _cloud(540, 104, .75) + P("M0 270C160 226 420 236 640 262V440H0Z", LEAF_L) + _tree(600, 330, .8) + R(0, 330, 640, 110, "#5C6670") + L("M16 398H624", WHITE, 7, 'stroke-dasharray="44 32"') + _shade(330, 366, 210)
            + R(144, 158, 236, 192, CREAM, 14) + P("M372 206H452C470 206 482 216 490 232L516 284C524 290 530 298 530 310V350H372Z", MAIN) + R(144, 312, 386, 38, MAIN, 8) + P("M394 226H448C458 226 464 232 468 240L488 282H394Z", SKY) + R(404, 298, 26, 8, INK, 4) + R(512, 306, 18, 18, GOLD, 5)
            + G("translate(262 232)", R(-44, -34, 88, 68, WOOD, 5), R(-9, -34, 18, 68, WOOD_L), L("M14 14h18", WOOD_D, 5)) + "".join(C(x, 350, 35, DARK) + C(x, 350, 16, GREY) for x in (214, 452)) + L("M96 250H54M108 288H34M100 212H72", WHITE, 7, 'opacity=".85"'))


def _energy():
    def mill(x, y, size, turn):
        blades = "".join(P("M-6 0C-14-40-6-96 0-118 8-90 10-40 6 0Z", WHITE, f'transform="rotate({turn + 120 * index})"') for index in range(3))
        return G(f"translate({x} {y}) scale({size})", P("M-6 0H6L11 210H-11Z", GREY), blades, C(0, 0, 10, STEEL))
    cells = "".join(L(f"M{-108 + index * 36} -46L{-130 + index * 40} 46", SKY, 3) for index in range(1, 6)) + L("M-117-16H100M-124 16H108", SKY, 3)
    return (_sky(True, (92, 92)) + _cloud(330, 66, .7) + _hills() + mill(454, 146, 1.0, 14) + mill(566, 186, .66, 48) + _shade(206, 392, 150)
            + L("M150 330V390M262 330V390", STEEL, 10) + G("translate(212 300)", P("M-108-46H86L118 46H-130Z", "#1E3F75"), cells, P("M-108-46H86L118 46H-130Z", "none", f'stroke="{WHITE}" stroke-width="7" stroke-linejoin="round"'))
            + G("translate(388 388)", *(P("M0 0C-22-16-20-40 0-54 20-40 22-16 0 0Z", LEAF_D, f'transform="rotate({turn})"') for turn in (-42, 0, 42))))


def _people():
    def person(x, y, size, skin, cloth, hair):
        return G(f"translate({x} {y}) scale({size})", hair[0], P("M-84 170C-84 92-46 66 0 66S84 92 84 170Z", cloth), R(-17, 34, 34, 48, skin, 14), E(0, 0, 44, 50, skin), hair[1], C(-16, 2, 4.5, DARK), C(16, 2, 4.5, DARK), L("M-12 22Q0 32 12 22", DARK, 4), *hair[2:])
    short = ("", P("M-46-4C-52-62 52-66 46-4 36-26 16-30-6-28S-38-22-46-4Z", "#2B2320"))
    scarf = (P("M-62 74C-66-20-52-66 0-68S66-20 62 74C40 92-40 92-62 74Z", RED), P("M-46 0C-46-52-24-62 0-62S46-52 46 0C36-26 20-38 0-38S-36-26-46 0ZM-46 0C-44 40-22 56 0 58 22 56 44 40 46 0 60 40 40 78 0 78S-60 40-46 0Z", RED),
             P("M-58 44C-40 72 40 72 58 44L70 92C44 122 16 116 6 104L18 150-14 156-10 108C-30 116-54 108-70 92Z", RED), L("M-44 78C-20 94 24 92 46 74", "#B22F20", 4))
    curls = ("".join(C(x, y, 24, "#5A3420") for x, y in ((-42, -14), (-30, -42), (0, -54), (30, -42), (42, -14), (-46, 14), (46, 14))), P("M-42-10C-38-46 38-46 42-10 24-30-24-30-42-10Z", "#5A3420"))
    return (R(0, 0, 640, 440, WALL) + C(320, 226, 200, SOFT) + person(170, 246, 1.06, "#C98A5E", INK, short) + person(470, 246, 1.06, "#8D5A3B", ACCENT, curls) + person(320, 226, 1.28, "#E8B48A", MAIN, scarf)
            + G("translate(506 92)", P("M-50-34H50a16 16 0 0 1 16 16V14A16 16 0 0 1 50 30H-10L-34 52V30H-50A16 16 0 0 1-66 14V-18A16 16 0 0 1-50-34Z", WHITE), C(-28, -2, 7, MAIN), C(0, -2, 7, MAIN), C(28, -2, 7, MAIN)))


def _shop():
    awning = "".join(P(f"M{136 + index * 46} 150h46v54a23 23 0 0 1-46 0Z", MAIN if index % 2 else WHITE) for index in range(8))
    return (_sky(True, (70, 78)) + _cloud(540, 74, .8) + R(0, 366, 640, 74, GREY) + _shade(320, 384, 220) + R(142, 92, 356, 284, CREAM, 6) + R(128, 74, 384, 34, INK, 6) + R(236, 112, 168, 32, WHITE, 6) + L("M262 128h116", MAIN, 8)
            + R(162, 222, 180, 116, SKY, 4) + R(162, 338, 180, 12, WOOD_D) + R(370, 222, 100, 154, WOOD, 4) + R(384, 236, 72, 78, SKY, 3) + C(454, 334, 6, GOLD)
            + G("translate(208 338)", P("M-22 0L-18-46H18L22 0Z", RED), L("M-9-46c0-20 18-20 18 0", INK, 4)) + G("translate(258 338)", R(-16, -62, 32, 62, GOLD, 8), R(-8, -78, 16, 18, GOLD, 3)) + G("translate(306 338)", R(-20, -36, 40, 36, LEAF, 4), R(-4, -36, 8, 36, WHITE), L("M0-36c-16-18-20 2 0 0 16-18 20 2 0 0", WHITE, 4))
            + awning + R(136, 142, 368, 14, INK, 3) + G("translate(556 372)", R(-26, -46, 52, 46, WOOD_D, 6), C(0, -74, 34, LEAF), C(-20, -58, 20, LEAF_D), C(20, -58, 20, LEAF_D)) + G("translate(88 372)", R(-24, -40, 48, 40, WOOD_D, 6), C(0, -62, 28, LEAF), C(-10, -66, 6, RED), C(12, -56, 6, RED), C(4, -78, 6, RED)))


def _laptop():
    bars = "".join(R(x, 232 - h, 20, h, fill, 4) for x, h, fill in ((216, 34, SOFT), (244, 52, SOFT), (272, 44, SOFT), (300, 78, MAIN)))
    return (_table(334) + _shade(320, 372, 230) + R(150, 84, 340, 230, INK, 18) + R(164, 98, 312, 202, WHITE, 6) + R(164, 98, 312, 28, SOFT, 6) + C(180, 112, 5, RED) + C(196, 112, 5, GOLD) + C(212, 112, 5, LEAF)
            + L("M206 152h62", INK, 8) + L("M206 172h40", GREY, 6) + bars + R(346, 142, 112, 62, MAIN, 8) + L("M360 162h50M360 182h76", WHITE, 7) + L("M350 270L376 246 400 258 452 220", ACCENT, 7) + C(452, 220, 8, ACCENT) + L("M206 256h100M206 276h72", GREY, 7)
            + P("M112 314H528L556 346Q556 356 540 356H100Q84 356 84 346Z", STEEL) + P("M270 314h100l-6 12h-88Z", INK, 'opacity=".35"')
            + G("translate(582 316)", R(-28, -34, 48, 58, ACCENT, 8), L("M20-22c24-4 24 30 0 28", ACCENT, 8)) + G("translate(62 334)", R(-22, -30, 44, 34, MAIN, 6), P("M0-28C-26-46-22-76-6-82 4-66 6-46 0-28ZM0-28C24-48 24-68 14-82 2-68-4-48 0-28Z", LEAF)))


def _phone():
    line = lambda x, y, width, stroke: L(f"M{x} {y}h{width}", stroke, 7)

    def row(y, fill, width, ticked):       # a plain list, because it suits nearly every app
        box = C(378, y, 11, MAIN) + L(f"M373 {y}l4 4 7-8", WHITE, 3.5) if ticked else L(f"M389 {y}a11 11 0 1 1-22 0a11 11 0 1 1 22 0Z", STEEL, 3)
        return R(250, y - 24, 140, 48, WALL if ticked else GREY, 13) + R(258, y - 15, 30, 30, fill, 9) + line(300, y - 6, width, INK) + line(300, y + 9, width * .6, STEEL) + box
    screen = (R(226, 40, 188, 356, INK, 30) + R(238, 54, 164, 328, WHITE, 20) + R(238, 54, 164, 62, MAIN, 20) + R(238, 92, 164, 24, MAIN)
              + C(264, 86, 13, SOFT) + line(288, 80, 66, WHITE) + line(288, 95, 38, SOFT)
              + row(150, ACCENT, 48, True) + row(206, SKY, 40, True) + row(262, PINK, 52, False) + row(318, WATER_L, 36, False) + R(286, 358, 68, 9, STEEL, 4.5))
    return (R(0, 0, 640, 440, WALL) + C(320, 226, 172, SKY) + _shade(326, 404, 150, 12) + G("rotate(-6 320 220)", screen)
            + G("translate(118 150)", R(-64, -42, 128, 84, ACCENT, 22), P("M14 34l34 34-2-40Z", ACCENT), P("M-24 14c9-8 7-18 8-26a16 16 0 0 1 32 0c1 8-1 18 8 26Z", INK), C(0, 21, 6, INK), C(0, -29, 4, INK))
            + G("translate(530 268)", R(-58, -38, 116, 74, MAIN, 20), P("M-14 30l-32 32 2-40Z", MAIN),
                C(0, 0, 25, WHITE) + L("M0-15V1L11 8", INK, 5.5)))


def _chart():
    bars = "".join(R(x, 304 - h, 36, h, fill, 5) for x, h, fill in ((224, 56, SOFT), (270, 88, SOFT), (316, 72, SOFT), (362, 132, MAIN)))
    return (R(0, 0, 640, 440, WOOD_L) + P("M0 0H640V440H0Z", WALL, 'opacity=".55"') + G("rotate(-5 320 220)", R(186, 54, 268, 344, INK, 8, 'opacity=".14" transform="translate(10 12)"'), R(186, 54, 268, 344, WHITE, 8), R(214, 84, 128, 16, INK, 5), R(214, 112, 196, 9, GREY, 4), R(214, 130, 150, 9, GREY, 4), bars, R(212, 304, 200, 6, INK, 3), R(214, 332, 196, 9, GREY, 4), R(214, 350, 168, 9, GREY, 4), R(214, 368, 110, 9, GREY, 4))
            + G("translate(520 232) rotate(24)", R(-12, -120, 24, 196, GOLD, 3), R(-12, -120, 8, 196, "#D99A1E", 2), P("M-12 76L0 108 12 76Z", CREAM), P("M-5 94L0 108 5 94Z", DARK), R(-12, -138, 24, 22, PINK, 5))
            + G("translate(106 128)", E(4, 8, 62, 60, INK, 'opacity=".14"'), C(0, 0, 58, WHITE), C(0, 0, 42, "#6B3F22"), L("M52-18c34-8 34 44-2 40", WHITE, 13)) + G("translate(98 336) rotate(-12)", R(-50, -62, 100, 124, INK, 10), R(-40, -50, 80, 28, "#CFE6D4", 4), "".join(C(-28 + column * 28, 0 + row * 24, 8, ACCENT if row == 2 and column == 2 else GREY) for row in range(3) for column in range(3))))


def _water():
    rain = "".join(L(f"M{x} {y}l-9 22", WATER, 6) for x, y in ((420, 170), (448, 182), (476, 168), (504, 184), (434, 208), (490, 214)))
    return (R(0, 0, 640, 440, SKY) + C(98, 92, 44, "#FFD95C") + "".join(L("M0-58V-72", "#FFD95C", 6, f'transform="translate(98 92) rotate({turn})"') for turn in range(0, 360, 45))
            + P("M300 340L470 176 548 252 640 190V440H300Z", "#7E93A8") + P("M470 176L508 213 486 224 466 210 446 224 432 213Z", WHITE) + _cloud(290, 92, 1.15) + _cloud(464, 128, 1.35, "#B4C2CF") + rain
            + P("M250 440C330 330 470 316 640 312V440Z", LEAF) + P("M596 312C520 330 560 356 470 366S380 390 330 412L372 420C420 396 500 398 540 374S566 336 640 326V312Z", WATER_L)
            + P("M0 334q26-16 52 0t52 0 52 0 52 0 52 0C330 356 360 392 400 440H0Z", WATER) + L("M40 376q16-9 32 0M140 392q16-9 32 0M232 380q16-9 32 0", WHITE, 5, 'opacity=".6"')
            + L("M120 306C112 252 134 196 186 152", WHITE, 9) + P("M172 142L202 138 196 168Z", WHITE) + L("M340 70Q372 58 400 72", WHITE, 8) + P("M394 58L416 80 388 86Z", WHITE))


def _volcano():
    return (R(0, 0, 640, 440, SKY) + "".join(C(x, y, r, fill) for x, y, r, fill in ((322, 78, 50, "#6E6A72"), (270, 58, 40, "#827D87"), (382, 52, 46, "#827D87"), (236, 28, 32, "#9A95A0"), (430, 22, 36, "#9A95A0"), (326, 26, 44, "#9A95A0")))
            + P("M320 60C300 100 290 130 286 164H356C352 130 342 100 320 60Z", GOLD) + P("M320 96C308 122 304 142 302 164H338C336 142 332 122 320 96Z", RED) + "".join(C(x, y, 7, RED) for x, y in ((258, 118), (384, 112), (240, 156), (404, 150)))
            + P("M66 380C190 340 238 210 276 156H366C402 210 452 340 576 380Z", "#5A4038") + P("M366 156C402 210 452 340 576 380H410C370 300 360 220 340 156Z", INK, 'opacity=".22"')
            + P("M276 156H366C360 176 372 200 366 226S384 286 372 306 350 296 346 262 336 226 330 250 330 330 312 340 298 300 304 262 296 208 290 196 280 172 276 156Z", RED) + P("M300 160H346C342 180 346 200 338 214S322 270 316 280 318 220 310 200 304 176 300 160Z", GOLD)
            + P("M0 366C160 340 480 344 640 366V440H0Z", LEAF_D) + _tree(66, 392, .6, LEAF) + _tree(110, 400, .5, LEAF_L) + _tree(560, 394, .62, LEAF) + _tree(520, 402, .46, LEAF_L))


def _planets():     # the inner ones stand close enough together for a round picture
    orbit = lambda rx, ry: f'<ellipse cx="96" cy="222" rx="{rx}" ry="{ry}" fill="none" stroke="#fff" stroke-width="2.5" opacity=".28"/>'
    return (_night() + orbit(190, 120) + orbit(270, 170) + orbit(345, 222) + orbit(500, 318) + C(40, 222, 118, "#F29A2E") + C(40, 222, 98, "#FFC94D") + C(236, 140, 17, "#C9A58A") + C(276, 262, 25, "#E8A65A")
            + G("translate(-73 -56)", C(388, 176, 38, WATER) + P("M362 162C378 146 396 154 392 168S370 178 360 184ZM400 184c14-6 24 0 22 10s-14 14-20 6-6-14-2-16Z", LEAF_L) + C(440, 144, 10, GREY)) + C(262, 358, 23, "#D9583B") + E(256, 352, 8, 5, "#B23F26")
            + G("translate(428 252) rotate(-18) scale(.84)", C(0, 0, 50, "#E8C58C"), P("M-49-10H49V6H-49ZM-44 20H44V30H-40Z", "#CFA163"), '<path d="M-49 8C-96 16-92 34 0 22S96-10 49-9" fill="none" stroke="#F3E2C8" stroke-width="10" stroke-linecap="round"/>') + C(566, 114, 26, "#7FB7D9") + C(559, 107, 7, WHITE, 'opacity=".4"') + C(556, 346, 19, "#9CC6C0"))

def _rocket():
    return (_night() + C(112, 104, 38, "#F3E8CC") + C(100, 94, 8, "#DDCDA6") + C(124, 118, 6, "#DDCDA6") + G("translate(536 120) rotate(-16)", C(0, 0, 34, MAIN), '<ellipse rx="58" ry="13" fill="none" stroke="var(--p-accent)" stroke-width="7"/>')
            + "".join(C(x, y, r, WHITE, f'opacity="{o}"') for x, y, r, o in ((216, 420, 50, .95), (284, 436, 56, 1), (362, 432, 58, 1), (436, 420, 50, .95), (150, 446, 44, .8), (506, 446, 46, .8)))
            + G("translate(322 226)", P("M-26 118C-34 160-12 190 0 216 12 190 34 160 26 118Z", GOLD), P("M-14 118C-18 146-6 164 0 180 6 164 18 146 14 118Z", RED), P("M-56 60L-104 128V160L-40 122ZM56 60L104 128V160L40 122Z", RED), P("M0-176C62-116 74-30 48 122H-48C-74-30-62-116 0-176Z", WHITE), P("M0-176C26-151 43-121 52-88H-52C-43-121-26-151 0-176Z", MAIN), P("M-52 96H52L48 122H-48Z", INK), C(0, -28, 31, INK), C(0, -28, 22, WATER_L), P("M-14-38A18 18 0 0 1 2-46", "none", f'stroke="{WHITE}" stroke-width="5" stroke-linecap="round"'), P("M-7 40H7V130H-7Z", RED)))


def _nowruz():
    sprouts = "".join(L(f"M{x} 250q{bend} -36 {bend * 1.4:.0f} -{72 + (x * 7) % 22}", LEAF if x % 3 else LEAF_L, 6) for x, bend in zip(range(118, 236, 8), (-10, -8, -6, -5, -3, -2, 0, 1, 2, 3, 5, 6, 8, 9, 10)))
    egg = lambda x, y, fill, band: G(f"translate({x} {y})", E(0, 0, 19, 25, fill), P("M-18-6Q0 4 18-6V4Q0 14-18 4Z", band))
    return (_table(336) + _shade(330, 388, 270) + P("M0 352H640V440H0Z", MAIN) + P("M0 352H640V366H0Z", ACCENT) + "".join(P(f"M{x} 366l20 22 20-22Z", ACCENT) for x in range(0, 640, 40))
            + sprouts + R(108, 244, 138, 16, RED, 3) + P("M100 250H252C246 292 226 314 176 314S106 292 100 250Z", CREAM) + R(150, 312, 52, 24, CREAM, 6)
            + P("M286 190H414C412 208 440 226 440 262 440 306 402 336 350 336S260 306 260 262C260 226 288 208 286 190Z", WHITE, 'opacity=".55"') + P("M264 246H436C442 300 404 332 350 332S258 300 264 246Z", WATER_L, 'opacity=".85"') + R(278, 180, 144, 14, WHITE, 7)
            + G("translate(338 282)", P("M30 0L58-18V18Z", "#F07A2B"), E(0, 0, 34, 19, "#F58B3C"), P("M-6-18Q10-32 20-14Z", "#F07A2B"), C(-18, -4, 4, DARK)) + G("translate(382 304) scale(-.55 .55)", P("M30 0L58-18V18Z", RED), E(0, 0, 34, 19, RED), C(-18, -4, 4, WHITE))
            + G("translate(502 302)", C(-14, 0, 32, RED), C(14, 0, 32, RED), L("M0-24c0-18 6-26 16-30", WOOD_D, 6), P("M6-42c10-16 28-14 34-8-8 12-24 14-34 8Z", LEAF)) + egg(566, 312, GOLD, RED) + egg(600, 318, MAIN, WHITE) + egg(66, 314, PINK, WHITE)
            + G("translate(576 236)", L("M0 40V-20M0 10C-10 0-22-2-28-14M0 0C10-10 20-10 26-24", LEAF_D, 5), *(C(x, y, 9, fill) for x, y, fill in ((0, -34, PINK), (-13, -24, PINK), (13, -26, PINK), (-30, -22, "#B58AD6"), (28, -34, "#B58AD6"), (0, -20, "#B58AD6")))))


def _ramadan():
    def lamp(x, y, size, fill):
        return G(f"translate({x} {y}) scale({size})", L("M0-400V-118", GOLD, 4), f'<circle cy="-112" r="12" fill="none" stroke="{GOLD}" stroke-width="6"/>', P("M-34-66C-30-92-12-98 0-104 12-98 30-92 34-66Z", GOLD), R(-44, -68, 88, 14, GOLD, 5), P("M-40-54H40L58 20 40 88H-40L-58 20Z", fill), P("M-22-42H22L34 20 22 76H-22L-34 20Z", "#FFE7A6"), L("M0-54V88M-58 20H58", GOLD, 6), P("M0-10C14 8 10 26 0 26S-14 8 0-10Z", "#F58B3C"), R(-48, 86, 96, 14, GOLD, 5), P("M-26 100H26L14 122H-14Z", GOLD), L("M0 122V146", GOLD, 4))
    skyline = P("M0 440V352H40V318L52 292 64 318V352H120V330C120 296 150 276 172 258 194 276 224 296 224 330V352H262V244L276 212 290 244V352H350V318C350 270 392 240 424 214 456 240 498 270 498 318V352H556V300L568 274 580 300V352H640V440Z", "#0F1433")
    windows = "".join(P(f"M{x} 408v-24q9-15 18 0v24Z", GOLD, 'opacity=".9"') for x in (84, 164, 212, 316, 384, 416, 448, 530, 596))
    return (_night() + P("M520 60A66 66 0 1 0 574 162 54 54 0 1 1 520 60Z", "#FFE7A6") + skyline + windows + lamp(170, 196, .8, RED) + lamp(330, 226, 1.0, MAIN) + lamp(462, 170, .62, "#2E8C8C"))


def _flowers():
    """A vase with flowers below a garland of marigolds: a naming day, a mother, a shop for flowers."""
    leaf = lambda x, y, turn, size=1.0, fill=LEAF: P("M0 0C20-20 62-20 84 0 62 18 20 18 0 0Z", fill, f'transform="translate({x} {y}) rotate({turn}) scale({size})"')
    ring = lambda count, far, r, fill: "".join(C(0, -far, r, fill, f'transform="rotate({360 * index / count:g})"') for index in range(count))
    bloom = lambda x, y, size, fill, inner, heart: G(f"translate({x} {y}) scale({size})", ring(10, 34, 14, fill), ring(7, 18, 13, inner), C(0, 0, 11, heart))
    marigold = lambda x, y, fill, inner: G(f"translate({x} {y})", ring(8, 13, 7.5, fill), C(0, 0, 12, inner))
    garland = "".join(marigold(round(16 + 32 * index), round(26 + 46 * (1 - ((index % 10) / 5 - 1) ** 2)), *(("#F08A24", "#F6A93B") if index % 2 else (GOLD, "#F9D46B"))) for index in range(20))
    stems = "".join(L(f"M{x} {y}Q{(x + 320) / 2:g} {(y + 330) / 2 + 20:g} 320 330", LEAF_D, 6) for x, y in ((226, 214), (276, 172), (326, 150), (384, 176), (424, 222)))
    return (R(0, 0, 640, 440, WALL) + R(0, 366, 640, 74, WOOD_L) + R(0, 366, 640, 8, WOOD, 0, 'opacity=".5"') + C(320, 236, 158, SOFT) + _shade(320, 400, 104) + garland + stems
            + leaf(300, 300, -160, 1.1, LEAF_L) + leaf(342, 300, -22, 1.1, LEAF_L) + leaf(304, 280, -134, .9) + leaf(338, 280, -48, .9)
            + bloom(214, 214, .95, "#F08A24", "#F6A93B", RED) + bloom(430, 220, .95, GOLD, "#F9D46B", "#C8741A") + bloom(268, 164, 1.0, PINK, "#F9CFD4", GOLD) + bloom(384, 168, 1.0, WHITE, CREAM, GOLD) + bloom(326, 206, 1.16, RED, "#E9705E", GOLD)
            + P("M268 288H372C366 312 386 338 386 362 386 390 362 402 320 402S254 390 254 362C254 338 274 312 268 288Z", MAIN) + R(262, 280, 116, 16, MAIN, 8) + P("M276 330c-8 14-10 32 0 46", "none", f'stroke="{WHITE}" stroke-width="7" stroke-linecap="round" opacity=".45"'))


def _bonfire():
    """A fire in autumn, between trees with yellow leaves."""
    tree = lambda x, y, size, fill, light: G(f"translate({x} {y}) scale({size})", R(-9, -70, 18, 90, WOOD_D), C(0, -118, 58, fill), C(-40, -84, 38, fill), C(40, -84, 38, fill), C(-16, -130, 24, light), C(24, -98, 20, light))
    fallen = "".join(P("M0 0C6-9 18-9 24 0 18 9 6 9 0 0Z", fill, f'transform="translate({x} {y}) rotate({turn})"') for x, y, turn, fill in (
        (70, 392, 20, "#E07B26"), (132, 412, -30, GOLD), (196, 396, 50, RED), (446, 408, 10, GOLD), (512, 392, -24, "#E07B26"), (578, 410, 36, RED), (236, 120, 40, GOLD), (410, 96, -20, "#E07B26"), (470, 176, 60, RED), (164, 196, -46, "#E07B26")))
    sparks = "".join(C(x, y, r, GOLD) for x, y, r in ((270, 118, 5), (356, 96, 4), (318, 72, 5), (388, 142, 4), (250, 162, 4)))
    return (R(0, 0, 640, 440, "#F8E3BE") + C(320, 244, 190, "#FBEFD2") + P("M0 330C150 296 250 316 330 312S540 292 640 326V440H0Z", "#C9A35A") + tree(92, 336, 1.12, "#E07B26", "#F2A24A") + tree(560, 334, 1.18, GOLD, "#F9D46B") + tree(478, 326, .74, "#C9512F", "#DE7350")
            + P("M0 366C160 344 480 346 640 368V440H0Z", "#A9BC62") + _shade(320, 396, 128, 14) + fallen + sparks
            + P("M320 134C338 178 398 214 398 290 398 346 364 380 320 380S242 346 242 290C242 252 262 238 270 206 286 218 290 230 290 244 308 212 322 176 320 134Z", "#E8562A")
            + P("M326 200C336 232 372 258 372 306 372 350 348 376 320 376S270 352 270 310C270 286 282 276 286 256 298 264 302 276 302 284 316 262 326 232 326 200Z", "#F6952C") + P("M322 268C328 290 350 304 350 332 350 358 338 374 320 374S292 358 292 334C292 312 316 298 322 268Z", "#FFDF7A")
            + G("translate(320 384) rotate(14)", R(-104, -13, 208, 26, WOOD_D, 13), C(-98, 0, 12, WOOD_L)) + G("translate(320 384) rotate(-14)", R(-104, -13, 208, 26, WOOD, 13), C(98, 0, 12, WOOD_L)))


def _candle():
    """A candle with an olive twig, and no flowers: many families ask for none."""
    leaf = lambda x, y, turn, size=1.0, fill=LEAF: P("M0 0C18-15 50-15 72 0 50 13 18 13 0 0Z", fill, f'transform="translate({x} {y}) rotate({turn}) scale({size})"')
    twig = L("M112 372C176 372 236 360 296 330", LEAF_D, 5)
    leaves = "".join(leaf(x, y, turn, size, fill) for x, y, turn, size, fill in (
        (128, 371, -52, .8, LEAF), (142, 372, 34, .8, LEAF_L), (172, 369, -56, .95, LEAF_L), (188, 368, 30, .9, LEAF), (218, 362, -62, .95, LEAF), (232, 358, 22, .9, LEAF_L), (258, 347, -66, .85, LEAF_L), (270, 343, 12, .8, LEAF), (292, 332, -34, .8, LEAF)))
    return (R(0, 0, 640, 440, SOFT) + C(400, 176, 260, WALL) + C(400, 172, 172, WHITE, 'opacity=".45"') + C(400, 164, 94, "#FFF1C9", 'opacity=".9"')
            + R(0, 352, 640, 88, WOOD_L) + R(0, 352, 640, 8, WOOD, 0, 'opacity=".5"') + _shade(400, 392, 116) + _shade(206, 388, 116, 8)
            + E(400, 382, 96, 16, STEEL) + E(400, 376, 78, 11, GREY) + R(356, 226, 88, 152, CREAM, 10) + E(400, 230, 44, 12, "#F1E2C4") + P("M356 236q0 40 14 40t10-34Z", WHITE, 'opacity=".8"')
            + L("M400 230V206", DARK, 4) + P("M400 122C426 158 424 208 400 208S374 158 400 122Z", GOLD) + P("M400 156C412 176 412 202 400 202S388 176 400 156Z", "#FFF6D8") + twig + leaves)


def _stopped(sign):
    """A round sign with something crossed out: there is none of it now."""
    return C(516, 116, 66, WHITE) + sign + L("M476 156L556 76", RED, 12) + '<circle cx="516" cy="116" r="60" fill="none" stroke="' + RED + '" stroke-width="12"/>'


def _tap(stopped=True):
    tiles = "".join(L(f"M{x} 0V352", WHITE, 4, 'opacity=".7"') for x in range(80, 640, 80)) + "".join(L(f"M0 {y}H640", WHITE, 4, 'opacity=".7"') for y in range(72, 352, 80))
    return (R(0, 0, 640, 440, SKY) + tiles + R(0, 352, 640, 88, WALL) + R(0, 352, 640, 10, GREY) + _shade(196, 360, 76, 7) + _shade(352, 392, 62, 8)
            + L("M196 326V166C196 104 236 84 276 84S352 104 352 164V176", STEEL, 42) + L("M186 330V166C186 116 216 92 252 84", WHITE, 7, 'opacity=".5"') + R(326, 172, 52, 27, GREY, 6) + R(150, 326, 92, 30, GREY, 10)
            + R(96, 214, 84, 20, GREY, 10) + C(92, 224, 26, RED) + C(92, 224, 11, WHITE, 'opacity=".55"')
            + P("M352 214C366 236 372 246 372 256A20 20 0 0 1 332 256C332 246 338 236 352 214Z", WATER)
            + P("M306 300H398L386 390H318Z", WHITE, 'opacity=".8"') + L("M306 300H398L386 390H318Z", GREY, 5)
            + ("" if not stopped else _stopped(P("M516 74C538 106 548 120 548 136A32 32 0 0 1 484 136C484 120 494 106 516 74Z", WATER))))


def _plug(stopped=True):
    return (R(0, 0, 640, 440, WALL) + R(0, 372, 640, 68, FLOOR) + R(0, 362, 640, 12, WHITE)
            + R(66, 118, 168, 168, INK, 26, 'opacity=".12"') + R(60, 110, 168, 168, WHITE, 26) + C(144, 194, 58, GREY) + C(144, 194, 50, "#EDE7DA") + C(122, 194, 9, DARK) + C(166, 194, 9, DARK)
            + L("M396 232C470 236 486 300 440 330S330 352 330 402", INK, 14) + G("translate(330 226) rotate(4)", R(-66, -24, 34, 10, STEEL, 4), R(-66, 14, 34, 10, STEEL, 4), P("M-36-46H20Q66-40 70 0 66 40 20 46H-36Z", MAIN), R(-44, -50, 18, 100, INK, 7))
            + ("" if not stopped else _stopped(P("M524 70L488 124H512L504 164 546 106H520Z", GOLD))))


ART = {
    "bike": "a bicycle in a park", "birthday": "a birthday cake with candles", "bonfire": "a bonfire among autumn trees", "bridge": "an old bridge with arches and a dome", "books": "a pile of books", "bread": "a loaf on a board", "cake": "a cake with berries and a mixing bowl",
    "camera": "a camera and two photos", "candle": "a candle and an olive twig", "car": "a delivery van on a road", "cat": "a cat on a cushion", "chart": "a report on a desk",
    "city": "a street with tall buildings", "cleaning": "a bucket with soap bubbles", "clothes": "clothes on a rail", "coffee": "a cup of coffee",
    "dog": "a brown dog on a lead", "energy": "a solar panel and wind turbines", "fitness": "weights and a water bottle", "flowers": "a vase of flowers below a garland of marigolds", "guitar": "a guitar and notes", "football": "a football in front of a goal",
    "graduation": "a graduation cap and a diploma", "health": "a clipboard with a heart", "house": "a house with a garden", "ramadan": "a Ramadan night with lanterns, a crescent and minarets",
    "laptop": "a laptop that shows a chart", "meal": "a bowl of hot soup", "mountain": "snowy mountains above a lake", "music": "a piano and notes",
    "nowruz": "a Nowruz table with sprouts and a goldfish", "paint": "a painting on an easel", "party": "balloons and paper flags", "paws": "paw prints that lead to a house", "people": "three people talking", "phone": "a phone with a list and a reminder",
    "plane": "a plane above the clouds", "planets": "the planets around the Sun", "plant": "plants in pots", "plug": "a plug beside its socket and a crossed-out flash", "rocket": "a rocket taking off",
    "school": "a blackboard, books and a globe", "science": "a flask, test tubes and an atom", "scissors": "scissors, a comb and a mirror", "sea": "a sailing boat at sea",
    "shop": "a small shop with an awning", "tap": "a water tap above an empty glass and a crossed-out drop", "tools": "a toolbox with a hammer and a wrench", "volcano": "an erupting volcano",
    "water": "sea, clouds, rain and a river", "wedding": "two rings with flowers",
}


def art_svg(name, label="", stopped=True):
    """Return one scene as inline SVG. Without ``stopped`` a tap or a plug has no sign that crosses it out."""
    scene = globals()[f"_{name}"] if name in ART else None
    if scene is None:
        raise ValueError(f"There is no drawing named {name!r}")
    about = f'role="img" aria-label="{escape(label, quote=True)}"' if label else 'aria-hidden="true"'
    return f'<svg class="art" viewBox="0 0 640 440" preserveAspectRatio="xMidYMid slice" {about}>{scene() if stopped or name not in ("tap", "plug") else scene(False)}</svg>'


def pattern_svg(seed, columns=8, rows=5):
    """Return a geometric pattern that depends only on ``seed``."""
    noise = sha256(str(seed).encode("utf-8")).digest() * 4
    fills, grounds = (MAIN, ACCENT, INK, SKY, MAIN, SOFT), (SOFT, WALL, SKY, SOFT, MAIN, ACCENT)
    parts = []
    for index in range(columns * rows):
        x, y = index % columns * 80, index // columns * 80
        one, two = noise[index], noise[(index * 7 + 13) % len(noise)]
        ground, fill = grounds[one % 6], fills[two % 6]
        if ground == fill:
            fill = WHITE
        parts.append(R(x, y, 80, 80, ground))
        turn = f'transform="rotate({two % 4 * 90} {x + 40} {y + 40})"'
        shape = one // 6 % 7
        if shape in (0, 1):
            parts.append(P(f"M{x} {y}h80a80 80 0 0 1-80 80Z", fill, turn))
        elif shape == 2:
            parts.append(P(f"M{x} {y + 80}a40 40 0 0 1 80 0Z", fill, turn))
        elif shape == 3:
            parts.append(C(x + 40, y + 40, 26, fill))
        elif shape == 4:
            parts.append(P(f"M{x} {y}a80 80 0 0 1 80 80A80 80 0 0 1 {x} {y}Z", fill, turn))
        elif shape == 5:
            parts.append(P(f"M{x} {y}h80l-80 80Z", fill, turn))
    return f'<svg class="art" viewBox="0 0 640 400" preserveAspectRatio="xMidYMid slice" aria-hidden="true">{"".join(parts)}</svg>'


ICONS = {
    "alert": "M12 4 2.8 20h18.4zM12 10v4.500M12 17.300v.1", "arrow-down": "M12 5v14M6 13l6 6 6-6", "arrow-right": "M5 12h14M13 6l6 6-6 6",
    "arrow-up": "M12 19V5M6 11l6-6 6 6", "bolt": "M13 3 5 13.500h6L10 21l8-10.500h-6z", "book": "M12 6.500C10 5 6.500 4.500 3.500 5v13.500c3-.5 6.500 0 8.500 1.500 2-1.500 5.500-2 8.500-1.500V5c-3-.5-6.500 0-8.500 1.500zM12 6.500V20",
    "bulb": "M9 18h6M10 21h4M8.500 15C6.500 13.700 5.500 11.800 5.500 9.500a6.500 6.500 0 0 1 13 0c0 2.300-1 4.200-3 5.500z", "calendar": "M4 6h16v14H4zM4 10.500h16M8 3.500V7M16 3.500V7",
    "camera": "M4 8h3.500L9 5.500h6L16.500 8H20v11H4zM12 16.500a3.300 3.300 0 1 0 0-6.600 3.300 3.300 0 0 0 0 6.600z", "car": "M3.500 16.500v-4L6 7h12l2.500 5.500v4zM3.500 12.500h17M7.500 19a1.700 1.700 0 1 0 0-3.400 1.700 1.700 0 0 0 0 3.400zM16.500 19a1.700 1.700 0 1 0 0-3.400 1.700 1.700 0 0 0 0 3.400z",
    "cart": "M3 4h2.500l2.200 11h10l2-7.500H6.300M9 20v.1M16.500 20v.1", "chart": "M4 20h16M7 16.500v-5M12 16.500V6M17 16.500V9.500", "chat": "M4 5h16v11.500h-8.500L7 20.500v-4H4z", "check": "M4.500 12.500 10 18 19.500 7", "clock": "M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18zM12 7v5l3.300 2",
    "cross": "M6 6l12 12M18 6 6 18", "cup": "M5 8h11.500v6.500a5 5 0 0 1-5 5h-1.500a5 5 0 0 1-5-5zM16.500 9.500H18a2.500 2.500 0 0 1 0 5h-1.500M8.500 5V3.500M12.500 5V3.500", "download": "M12 4v11M7 11l5 5 5-5M4.500 20h15",
    "gift": "M4 10h16v10H4zM3 7h18v3H3zM12 7v13M12 7C7 7 7 2.500 9.500 3S12 7 12 7s0-3.500 2.500-4S17 7 12 7z", "globe": "M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18zM3 12h18M12 3c3 2.700 3.800 5.800 3.800 9S15 18.300 12 21c-3-2.700-3.800-5.800-3.800-9S9 5.700 12 3z",
    "heart": "M12 20C5 15.500 3.500 11.500 3.500 9A4.500 4.500 0 0 1 12 7a4.500 4.500 0 0 1 8.500 2c0 2.500-1.500 6.500-8.500 11z", "home": "M4 20V10l8-6.500 8 6.500v10h-5.500v-6h-5v6z", "info": "M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18zM12 11v5.500M12 7.700v.1",
    "key": "M8 16.500a4.500 4.500 0 1 0 0-9 4.500 4.500 0 0 0 0 9zM12.500 12H21v3.500M17.500 12v2.500", "leaf": "M5 19C4 10 9 4.500 20 4.500 20 15 14.500 20 7 17.500M5 19C7 14.500 10 11.500 14 10", "lock": "M5.500 11h13v9.500h-13zM8.500 11V8a3.500 3.500 0 0 1 7 0v3",
    "mail": "M3.500 6h17v12.500h-17zM4 6.500l8 6.500 8-6.500", "money": "M3 7h18v11H3zM12 15.200a2.700 2.700 0 1 0 0-5.400 2.700 2.700 0 0 0 0 5.400zM6.500 12.500v.1M17.500 12.500v.1", "music": "M9 18V5.500l10-2V16M6.500 20.500a2.500 2.500 0 1 0 0-5 2.500 2.500 0 0 0 0 5zM16.500 18.500a2.500 2.500 0 1 0 0-5 2.500 2.500 0 0 0 0 5z",
    "people": "M9 11.500a3.500 3.500 0 1 0 0-7 3.500 3.500 0 0 0 0 7zM2.500 20c0-4 2.800-6 6.500-6s6.500 2 6.500 6M16 11.300a3.300 3.300 0 1 0-1.500-6.300M17.500 14.200c2.500.5 4 2.500 4 5.800", "person": "M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8zM4.500 20.500c0-4.500 3.300-6.500 7.500-6.500s7.500 2 7.500 6.500",
    "phone": "M6.500 3.500 9.500 4l1.500 4.500-2 1.500c1 2.300 2.700 4 5 5l1.500-2 4.500 1.500.5 3c0 1.700-1.300 3-3 3C10 20.500 3.500 14 3.500 6.500c0-1.700 1.300-3 3-3z", "pin": "M12 21c-4.500-5-7-8.300-7-11.500a7 7 0 0 1 14 0c0 3.200-2.500 6.500-7 11.500zM12 12a2.500 2.500 0 1 0 0-5 2.500 2.500 0 0 0 0 5z",
    "school": "M12 4.500 2.500 9.500l9.500 5 9.500-5zM6.500 12v4.500c3 2.500 8 2.500 11 0V12M21.500 9.500V15", "search": "M10.500 17a6.500 6.500 0 1 0 0-13 6.500 6.500 0 0 0 0 13zM15.500 15.500 20.500 20.500", "shield": "M12 3.500 5 6v5.500c0 4.500 3 7.500 7 9 4-1.500 7-4.500 7-9V6zM8.500 12l2.500 2.500 4.500-5",
    "star": "M12 3.500l2.600 5.500 6 .8-4.400 4.200 1.100 6-5.300-2.900L6.700 20l1.100-6-4.400-4.200 6-.8z", "sun": "M12 16.500a4.500 4.500 0 1 0 0-9 4.500 4.500 0 0 0 0 9zM12 2.500V4.500M12 19.500v2M2.500 12h2M19.500 12h2M5.300 5.300l1.400 1.400M17.300 17.300l1.400 1.400M18.700 5.300l-1.400 1.400M6.700 17.300l-1.400 1.400",
    "tag": "M4 4h8l8.500 8.500-8 8L4 12zM8 8v.1", "tool": "M14.500 6.500a4 4 0 0 0-5.300 5L3.500 17.200l3.300 3.300 5.700-5.700a4 4 0 0 0 5-5.300l-2.700 2.700-2.500-.5-.5-2.500z", "truck": "M2.500 6h11.500v10.500H2.500zM14 10h4l3.500 3.500v3H14zM7 19a1.800 1.800 0 1 0 0-3.600A1.800 1.800 0 0 0 7 19zM17.500 19a1.800 1.800 0 1 0 0-3.600 1.800 1.800 0 0 0 0 3.600z",
}


def icon_svg(name):
    return (f'<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
            f'stroke-linejoin="round" aria-hidden="true"><path d="{ICONS[name]}"/></svg>')
