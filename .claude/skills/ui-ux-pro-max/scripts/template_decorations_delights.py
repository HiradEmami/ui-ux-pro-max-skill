"""Delights: small, charming decorations for design themes (see template_decorations).

This module holds the characters and the doodles. Every drawing is a mask painted
with a palette token, so it follows light and dark mode and any palette.
"""

import math

from template_decorations import Decoration


def _mask(svg):
    """Return a quoted ``url("data:image/svg+xml,...")`` for readable SVG markup.

    The SVG is only a shape used as a ``mask-image``; its own paint colour is
    never seen, so it is written in neutral black.
    """
    encoded = svg.strip().replace("<", "%3C").replace(">", "%3E").replace("#", "%23")
    return 'url("data:image/svg+xml,' + encoded + '")'


def _figure(width, height, body, hole="", line="", tint="", keep="", weight=1.6):
    """Return a mask for a character: a silhouette with its face etched into it.

    ``body`` is the silhouette. Inside it, ``tint`` is kept at half strength
    (cheeks, inner ears), ``hole`` is cut out, ``line`` is a cut stroke
    (mouths, folds) and ``keep`` is put back on top (a pupil in an eye hole).
    """
    etch = ""
    if tint:
        etch += f"<g fill='black' fill-opacity='.5'>{tint}</g>"
    if hole:
        etch += f"<g fill='black'>{hole}</g>"
    if line:
        etch += (f"<g fill='none' stroke='black' stroke-width='{weight}' stroke-linecap='round' "
                 f"stroke-linejoin='round'>{line}</g>")
    if keep:
        etch += f"<g fill='white'>{keep}</g>"
    return _mask(
        f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {width} {height}'>"
        f"<mask id='e' maskUnits='userSpaceOnUse'><rect width='{width}' height='{height}' fill='white'/>{etch}</mask>"
        f"<g mask='url(#e)'>{body}</g></svg>"
    )


def _drawing(width, height, body, weight=2.4):
    """Return a mask for a doodle: round-capped strokes, filled shapes marked ``fill='black'``."""
    return _mask(
        f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {width} {height}'>"
        f"<g fill='none' stroke='black' stroke-width='{weight}' stroke-linecap='round' stroke-linejoin='round'>"
        f"{body}</g></svg>"
    )


# ---------------------------------------------------------------------------
# Characters

# A cat's head and paws seen over the top edge of a card: ears, tinted inner ears, big eyes with pupils,
# a nose and a little w mouth, blushing cheeks and whiskers. Drawn 88 wide; the card edge is at y = 44.
_CAT = _figure(
    92, 48,
    "<g transform='translate(6)'>"
    "<path d='M5 44C4 34 6 25 12 19.5L11.5 7Q12 3 15.5 5L30 14.5C37 12.5 43 12.5 50 14.5L64.5 5Q68 3 68.5 7"
    "L68 19.5C74 25 76 34 75 44Z'/>"
    "<ellipse cx='25' cy='43' rx='7.5' ry='5'/><ellipse cx='55' cy='43' rx='7.5' ry='5'/></g>"
    "<path d='M11 33L2 30.5M11.5 37L2.5 38M85 33L90 30.5M84.5 37L90 38' fill='none' stroke='black' "
    "stroke-width='1.3' stroke-linecap='round'/>",
    hole="<g transform='translate(6)'><ellipse cx='27' cy='28' rx='5' ry='5.6'/><ellipse cx='53' cy='28' rx='5' ry='5.6'/>"
         "<path d='M37.5 32.2H42.5L40 35Z'/></g>",
    tint="<g transform='translate(6)'><path d='M16.5 9.5L26 15.5L16 18Z'/><path d='M63.5 9.5L54 15.5L64 18Z'/>"
         "<ellipse cx='18' cy='35.5' rx='4.2' ry='2.6'/><ellipse cx='62' cy='35.5' rx='4.2' ry='2.6'/></g>",
    line="<g transform='translate(6)'><path d='M40 35V37.2M40 37.2C38.6 39.4 35.8 39.2 35 37.4"
         "M40 37.2C41.4 39.4 44.2 39.2 45 37.4'/></g>",
    keep="<g transform='translate(6)'><circle cx='28' cy='29' r='3'/><circle cx='54' cy='29' r='3'/></g>",
    weight=1.5,
)
# The lids that close over the cat's eyes when it blinks (same place as the eye holes, a little larger).
_CAT_LIDS = _mask(
    "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 92 48'>"
    "<g transform='translate(6)'><ellipse cx='27' cy='28' rx='5.6' ry='6.2'/><ellipse cx='53' cy='28' rx='5.6' ry='6.2'/></g>"
    "</svg>"
)

_PEEK_CAT = """
%SEL% {
  position: relative;
  margin-block-start: var(--deco-headroom, 2rem);
}
%SEL%::before,
%SEL%::after {
  content: "";
  position: absolute;
  inset-block-end: calc(100% - 3px);
  inset-inline-end: 2.25rem;
  inline-size: 3.6rem;
  aspect-ratio: 92 / 48;
  background: %ACCENT%;
  mask-repeat: no-repeat;
  mask-size: 100% 100%;
  pointer-events: none;
}
%SEL%::before {
  mask-image: @CAT@;
}
%SEL%::after {
  mask-image: @LIDS@;
  transform-origin: 50% 46%;
  scale: 1 0;
}
%SEL%:is(:hover, :focus-within)::after {
  animation: deco-cat-blink .8s ease-in-out 1;
}
@keyframes deco-cat-blink {
  0%, 100% { scale: 1 0; }
  18%, 30% { scale: 1 1; }
  46%, 58% { scale: 1 0; }
  72%, 80% { scale: 1 1; }
}
@media (max-width: 40rem) {
  %SEL%::before,
  %SEL%::after { display: none; }
}
@media (prefers-reduced-motion: reduce) {
  %SEL%::after,
  %SEL%:is(:hover, :focus-within)::after { animation: none; }
}
""".replace("@CAT@", _CAT).replace("@LIDS@", _CAT_LIDS)


def _rays(cx, cy, inner, outer, count, start=-90, short=None):
    """Return the path of ``count`` short rays around a centre, as separate strokes.

    With ``short`` set, every second ray ends at that radius instead of ``outer``.
    """
    parts = []
    for index in range(count):
        angle = math.radians(start + 360 * index / count)
        reach = outer if short is None or index % 2 == 0 else short
        parts.append(
            f"M{cx + inner * math.cos(angle):.1f} {cy + inner * math.sin(angle):.1f}"
            f"L{cx + reach * math.cos(angle):.1f} {cy + reach * math.sin(angle):.1f}"
        )
    return "".join(parts)


# A snail in profile, facing the inline-end: a spiral shell, a foot, eye stalks and a small smile.
_SNAIL = _figure(
    72, 44,
    "<rect x='3' y='33' width='62' height='9' rx='4.5'/>"
    "<path d='M50 36C54 30 55 25 56 22L69 24C69 30 67 33 66 37Z'/><circle cx='62' cy='20' r='7.5'/>"
    "<circle cx='28' cy='21' r='17'/>"
    "<path d='M59 14L57 6M65 14.5L68 7' fill='none' stroke='black' stroke-width='2.4' stroke-linecap='round'/>"
    "<circle cx='57' cy='5.5' r='3.2'/><circle cx='68' cy='6.5' r='3.2'/>",
    tint="<ellipse cx='61.5' cy='24' rx='2.4' ry='1.6'/>",
    line="<circle cx='28' cy='21' r='18.4' stroke-width='1.3'/>"
         "<path d='M28 21a2.5 2.5 0 0 1 5 0a5 5 0 0 1 -10 0a7.5 7.5 0 0 1 15 0a10 10 0 0 1 -20 0a12.5 12.5 0 0 1 25 0' "
         "stroke-width='1.9'/>"
         "<path d='M63.5 23.4Q66 26 68.4 23.4' stroke-width='1.2'/>",
)

_EDGE_SNAIL = """
%SEL% {
  --deco-flip: 1;
}
%SEL%:dir(rtl) {
  --deco-flip: -1;
}
%SEL%::after {
  content: "";
  display: block;
  block-size: 2rem;
  margin-block-start: .6rem;
  background: %ACCENT%;
  mask-image: @SNAIL@, linear-gradient(color-mix(in srgb, currentColor 24%, transparent), color-mix(in srgb, currentColor 24%, transparent));
  mask-repeat: no-repeat;
  mask-size: auto 100%, 100% 2px;
  mask-position: 14% 0, 0 100%;
  scale: var(--deco-flip) 1;
  pointer-events: none;
  animation: deco-snail-crawl 240s linear -60s infinite;
}
@keyframes deco-snail-crawl {
  0% { mask-position: 3% 0, 0 100%; opacity: 0; }
  3% { opacity: 1; }
  96% { opacity: 1; }
  100% { mask-position: 97% 0, 0 100%; opacity: 0; }
}
@media (prefers-reduced-motion: reduce) {
  %SEL%::after { animation: none; }
}
""".replace("@SNAIL@", _SNAIL)


# A seed person pushing up through the soil with a short stem and two splayed leaves, a smile and rosy cheeks.
_SPROUT = _figure(
    44, 52,
    "<path d='M2 52C5 44 12 42 22 42C32 42 39 44 42 52Z'/><circle cx='22' cy='34' r='9.5'/>"
    "<path d='M22 26V18' fill='none' stroke='black' stroke-width='2.6' stroke-linecap='round'/>"
    "<path d='M21.5 19C13.5 20.5 6.5 16.5 4 8.5C12.5 6 20.5 11 21.5 19Z'/>"
    "<path d='M22.5 18.5C23.5 9.5 31 3.5 41 4.5C42 13.5 34 19 22.5 18.5Z'/>",
    hole="<circle cx='18.2' cy='33.5' r='1.7'/><circle cx='25.8' cy='33.5' r='1.7'/>",
    tint="<ellipse cx='14.8' cy='37.6' rx='2.4' ry='1.6'/><ellipse cx='29.2' cy='37.6' rx='2.4' ry='1.6'/>",
    line="<path d='M19.5 37.4Q22 40.2 24.5 37.4' stroke-width='1.4'/>"
         "<path d='M19.5 18C16 15.5 11.5 12.5 7.5 10.5M25 17C28 14 32.5 10 37 8' stroke-width='.9'/>",
)

_SPROUT_FOOTER = """
%SEL% {
  position: relative;
  margin-block-start: var(--deco-headroom, 2.9rem);
}
%SEL%::before {
  content: "";
  position: absolute;
  inset-block-end: calc(100% - 1px);
  inset-inline-start: clamp(1rem, 6%, 3rem);
  inline-size: 2.3rem;
  aspect-ratio: 44 / 52;
  background: %ACCENT%;
  mask-image: @SPROUT@;
  mask-repeat: no-repeat;
  mask-size: 100% 100%;
  transform-origin: 50% 100%;
  pointer-events: none;
  animation: deco-sprout-sway 6s ease-in-out infinite alternate, deco-sprout-grow 1.4s cubic-bezier(.3, 1.4, .5, 1) .2s backwards;
  transition: scale .45s cubic-bezier(.3, 1.6, .5, 1);
}
%SEL%:is(:hover, :focus-within)::before {
  scale: 1.08;
}
@keyframes deco-sprout-sway {
  from { rotate: -2.5deg; }
  to { rotate: 2.5deg; }
}
@keyframes deco-sprout-grow {
  from { scale: 1 0; }
}
@media (prefers-reduced-motion: reduce) {
  %SEL%::before { animation: none; transition: none; }
}
""".replace("@SPROUT@", _SPROUT)


# A ladybug: the shell is one layer (a centre seam), the head, spots, antennae and legs a second, darker one.
_LADYBUG_SHELL = _figure(
    44, 46,
    "<ellipse cx='22' cy='27' rx='15' ry='14'/>",
    line="<path d='M22 14.5V41'/>",
    weight=1.4,
)
_LADYBUG_HEAD = _figure(
    44, 46,
    "<circle cx='22' cy='10.5' r='7.2'/>"
    "<circle cx='14.5' cy='24' r='3.2'/><circle cx='29.5' cy='24' r='3.2'/>"
    "<circle cx='16' cy='34' r='2.6'/><circle cx='28' cy='34' r='2.6'/>"
    "<path d='M18.5 5Q16 1 12 2M25.5 5Q28 1 32 2M7.5 22L2 19.5M7 28.5L1.5 30M9 35.5L4.5 40.5"
    "M36.5 22L42 19.5M37 28.5L42.5 30M35 35.5L39.5 40.5' fill='none' stroke='black' stroke-width='1.6' "
    "stroke-linecap='round'/>",
    hole="<circle cx='19.4' cy='10' r='1.3'/><circle cx='24.6' cy='10' r='1.3'/>",
    line="<path d='M20 12.8Q22 14.8 24 12.8' stroke-width='1.1'/>",
)

_LADYBUG_CORNER = """
%SEL% {
  --deco-flip: 1;
  position: relative;
  margin-block-start: var(--deco-headroom, 1.6rem);
}
%SEL%:dir(rtl) {
  --deco-flip: -1;
}
%SEL%::before,
%SEL%::after {
  content: "";
  position: absolute;
  inset-block-start: -1rem;
  inset-inline-end: -.7rem;
  inline-size: 2.3rem;
  aspect-ratio: 44 / 46;
  mask-repeat: no-repeat;
  mask-size: 100% 100%;
  rotate: calc(34deg * var(--deco-flip));
  pointer-events: none;
}
%SEL%::before {
  background: %ACCENT%;
  mask-image: @SHELL@;
}
%SEL%::after {
  background: color-mix(in srgb, currentColor 78%, transparent);
  mask-image: @HEAD@;
}
%SEL%:is(:hover, :focus-within)::before,
%SEL%:is(:hover, :focus-within)::after {
  animation: deco-ladybug-wiggle .9s ease-in-out 1;
}
@keyframes deco-ladybug-wiggle {
  20% { rotate: calc(22deg * var(--deco-flip)); translate: -.15rem 0; }
  45% { rotate: calc(44deg * var(--deco-flip)); translate: .1rem 0; }
  70% { rotate: calc(28deg * var(--deco-flip)); }
}
@media (max-width: 40rem) {
  %SEL%::before,
  %SEL%::after { display: none; }
}
@media (prefers-reduced-motion: reduce) {
  %SEL%:is(:hover, :focus-within)::before,
  %SEL%:is(:hover, :focus-within)::after { animation: none; }
}
""".replace("@SHELL@", _LADYBUG_SHELL).replace("@HEAD@", _LADYBUG_HEAD)


# A sleepy crescent moon (one closed eye, a blush, a smile) with a few stars, and a pair of drifting Zs.
_MOON = _figure(
    64, 64,
    "<circle cx='32' cy='32' r='28'/>",
    hole="<circle cx='45' cy='25' r='23'/>",
    tint="<ellipse cx='14.5' cy='44' rx='3.4' ry='2.3'/>",
    line="<path d='M12.5 37Q16.5 41 20.5 37M20 46Q23 49.5 27 46' stroke-width='1.7'/>",
    keep="<path d='M46 33C46.5 37.5 48 39.5 52 40C48 40.5 46.5 42.5 46 47C45.5 42.5 44 40.5 40 40C44 39.5 45.5 37.5 46 33Z'/>"
         "<circle cx='55' cy='52' r='1.7'/><circle cx='38' cy='13' r='1.4'/>",
)
_MOON_ZZZ = _drawing(64, 64, "<path d='M42 18H49L42 26H49'/><path d='M50 5H59L50 15H59'/>", 2.2)

_SLEEPY_MOON = """
%SEL% {
  --deco-flip: 1;
  position: relative;
  margin-block-start: var(--deco-headroom, 3rem);
  isolation: isolate;
}
%SEL%:dir(rtl) {
  --deco-flip: -1;
}
%SEL%::before,
%SEL%::after {
  content: "";
  position: absolute;
  z-index: -1;
  inset-block-end: calc(100% - .9rem);
  inset-inline-end: clamp(.75rem, 4%, 3rem);
  inline-size: 3.5rem;
  aspect-ratio: 1;
  mask-repeat: no-repeat;
  mask-size: 100% 100%;
  scale: var(--deco-flip) 1;
  pointer-events: none;
}
%SEL%::before {
  background: light-dark(transparent, %ACCENT%);
  mask-image: @MOON@;
}
%SEL%::after {
  background: light-dark(transparent, color-mix(in srgb, currentColor 70%, transparent));
  mask-image: @ZZZ@;
  animation: deco-moon-zzz 5.5s ease-in-out infinite;
}
@keyframes deco-moon-zzz {
  0% { translate: 0 .3rem; opacity: 0; }
  25%, 65% { opacity: 1; }
  100% { translate: .3rem -.45rem; opacity: 0; }
}
@media (prefers-reduced-motion: reduce) {
  %SEL%::after { animation: none; }
}
""".replace("@MOON@", _MOON).replace("@ZZZ@", _MOON_ZZZ)


# A sun drawn in the lower half of a tall image, so a window onto it can show it rising over a horizon:
# closed happy eyes, a smile, rosy cheeks and eight rounded rays.
_SUN = _figure(
    64, 128,
    "<circle cx='32' cy='100' r='16'/>"
    "<path d='@RAYS@' fill='none' stroke='black' stroke-width='3.4' stroke-linecap='round'/>".replace(
        "@RAYS@", _rays(32, 100, 21, 27.5, 8)),
    tint="<ellipse cx='21.5' cy='104.5' rx='3' ry='2'/><ellipse cx='42.5' cy='104.5' rx='3' ry='2'/>",
    line="<path d='M23.5 99Q26.8 94.6 30 99M34 99Q37.2 94.6 40.5 99M27.5 105Q32 110 36.5 105'/>",
    weight=1.8,
)

_SUNRISE_HERO = """
%SEL% {
  position: relative;
  margin-block-start: var(--deco-headroom, 3.6rem);
}
%SEL%::before {
  content: "";
  position: absolute;
  inset-block-end: 100%;
  inset-inline-end: clamp(1rem, 6%, 4rem);
  inline-size: 3.6rem;
  aspect-ratio: 1;
  background: %ACCENT%;
  mask-image: @SUN@;
  mask-repeat: no-repeat;
  mask-size: 100% 200%;
  mask-position: 50% 60%;
  opacity: .9;
  pointer-events: none;
  transition: mask-position 1.2s cubic-bezier(.2, .8, .25, 1);
}
%SEL%:is(:hover, :focus-within)::before {
  mask-position: 50% 100%;
}
@media (prefers-reduced-motion: reduce) {
  %SEL%::before { transition: none; }
}
""".replace("@SUN@", _SUN)

def _spiky(cx, cy, rx, ry, start, end, count, depth=.8):
    """Return the ``L`` points of a zigzag of spikes along an elliptical arc (angles in degrees)."""
    points = []
    for index in range(count * 2 + 1):
        angle = math.radians(start + (end - start) * index / (count * 2))
        scale = 1 if index % 2 == 0 else depth
        points.append(f"{cx + rx * scale * math.cos(angle):.1f} {cy + ry * scale * math.sin(angle):.1f}")
    return "L".join(points)


# A paper boat with a two-tone sail and a smiling hull, and a soft band of waves it floats on.
_BOAT = _figure(
    84, 46,
    "<path d='M42 3V26H17Z'/><path d='M42 3L67 26H42Z'/>"
    "<path d='M8 27.5Q8 26 10.5 26H73.5Q76 26 76 27.5L66 41.5H18Z'/>",
    hole="<circle cx='33' cy='32' r='2.1'/><circle cx='51' cy='32' r='2.1'/>",
    tint="<path d='M42 3V26H17Z'/><ellipse cx='27.5' cy='36' rx='3.2' ry='2'/><ellipse cx='56.5' cy='36' rx='3.2' ry='2'/>",
    line="<path d='M37 35.6Q42 40.4 47 35.6' stroke-width='1.7'/>",
)
_WAVES = _mask(
    "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 40 14'>"
    "<defs><linearGradient id='f' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-opacity='.9'/>"
    "<stop offset='1' stop-opacity='.05'/></linearGradient></defs>"
    "<path fill='url(#f)' d='M-1 5Q10 -1 20 5T41 5V14H-1Z'/>"
    "<path fill='none' stroke='black' stroke-width='1.8' stroke-linecap='round' d='M-1 5Q10 -1 20 5T41 5'/></svg>"
)

_PAPER_BOAT = """
%SEL% {
  position: relative;
  margin-block-start: var(--deco-headroom, 2.3rem);
}
%SEL%::before,
%SEL%::after {
  content: "";
  position: absolute;
  inset-inline-end: clamp(1.5rem, 8%, 5rem);
  background: %ACCENT%;
  mask-repeat: no-repeat;
  pointer-events: none;
}
%SEL%::before {
  inset-block-end: calc(100% - .1rem);
  inline-size: 4rem;
  aspect-ratio: 84 / 46;
  margin-inline-end: 1.6rem;
  mask-image: @BOAT@;
  mask-size: 100% 100%;
  transform-origin: 50% 90%;
  animation: deco-boat-rock 4.6s ease-in-out infinite alternate;
}
%SEL%::after {
  inset-block-end: calc(100% - .6rem);
  inset-inline-end: calc(clamp(1.5rem, 8%, 5rem) - 1.6rem);
  inline-size: 8.4rem;
  block-size: 1.05rem;
  mask-image: @WAVES@, linear-gradient(to right, transparent, currentColor 22%, currentColor 78%, transparent);
  mask-repeat: repeat-x, no-repeat;
  mask-size: 2.4rem 100%, 100% 100%;
  mask-composite: intersect;
  animation: deco-boat-waves 5s linear infinite;
}
@keyframes deco-boat-rock {
  from { rotate: -2.5deg; translate: 0 .05rem; }
  to { rotate: 2.5deg; translate: 0 -.07rem; }
}
@keyframes deco-boat-waves {
  from { mask-position: 0 0, 0 0; }
  to { mask-position: 2.4rem 0, 0 0; }
}
@media (max-width: 40rem) {
  %SEL%::before,
  %SEL%::after { display: none; }
}
@media (prefers-reduced-motion: reduce) {
  %SEL%::before,
  %SEL%::after { animation: none; }
}
""".replace("@BOAT@", _BOAT).replace("@WAVES@", _WAVES)


# A round little bird on a twig, facing the text it follows: tufted head, beak, blush, a leaf on the twig.
_BIRD = _figure(
    60, 42,
    "<circle cx='30' cy='23' r='13'/><circle cx='19' cy='14' r='9.2'/>"
    "<path d='M39 22L58 26.5L56.5 31L38 28Z'/><path d='M11 12L3 14.8L11 17.6Z'/>"
    "<path d='M19.5 6Q20 1.5 25.5 2.5M26 35V38.5M32 35V38.5M3 39.2H57' fill='none' stroke='black' stroke-width='1.9' "
    "stroke-linecap='round'/>"
    "<path d='M47 39Q51 32.5 57.5 35Q53.5 40.5 47 39Z'/>",
    hole="<circle cx='16.5' cy='12.4' r='1.9'/>",
    tint="<ellipse cx='25' cy='28' rx='8' ry='5.5'/><ellipse cx='14.4' cy='17.6' rx='2.7' ry='1.7'/>",
    line="<path d='M26 21Q33 17.5 40 23Q36 29.5 28 27.5' stroke-width='1.2'/>",
)

_HEADING_BIRD = """
%SEL% {
  --deco-flip: 1;
}
%SEL%:dir(rtl) {
  --deco-flip: -1;
}
%SEL%::after {
  content: "";
  display: inline-block;
  inline-size: clamp(2.6rem, 1.9em, 3.8rem);
  aspect-ratio: 60 / 42;
  margin-inline-start: .35em;
  vertical-align: -.1em;
  background: %ACCENT%;
  mask-image: @BIRD@;
  mask-repeat: no-repeat;
  mask-size: 100% 100%;
  scale: var(--deco-flip) 1;
  transform-origin: 50% 100%;
  pointer-events: none;
  animation: deco-bird-hop 7s ease-in-out infinite;
}
%SEL%:is(:hover, :focus-within)::after {
  animation: deco-bird-flutter .8s ease-in-out 1;
}
@keyframes deco-bird-hop {
  0%, 82%, 100% { translate: 0 0; rotate: 0deg; }
  86% { translate: 0 -.22rem; rotate: -3deg; }
  90% { translate: 0 0; rotate: 0deg; }
  94% { translate: 0 -.12rem; rotate: 3deg; }
}
@keyframes deco-bird-flutter {
  25% { translate: 0 -.4rem; rotate: -5deg; }
  50% { translate: 0 0; rotate: 0deg; }
  75% { translate: 0 -.3rem; rotate: 5deg; }
}
@media (prefers-reduced-motion: reduce) {
  %SEL%::after,
  %SEL%:is(:hover, :focus-within)::after { animation: none; }
}
""".replace("@BIRD@", _BIRD)


# A hedgehog in profile facing the inline-end: a dome of spikes, a pale pointed face with a dark nose and eye.
_HEDGEHOG_FACE = "M49 33C49 26 57 23 64 26.5C68 28.5 71 32 72.5 35.5C72.5 37.5 70.5 38.6 68.5 39C65 42.5 58 43.5 53 41.5C50.5 40.5 49 37 49 33Z"
_HEDGEHOG = _figure(
    76, 47,
    "<path d='M6 36L@SPIKES@L62 36C62 43 54 44 34 44C14 44 6 43 6 36Z' stroke='black' stroke-width='1.3' "
    "stroke-linejoin='round'/>".replace("@SPIKES@", _spiky(34, 36, 28, 25, 180, 360, 11)) +
    f"<path d='{_HEDGEHOG_FACE}'/><ellipse cx='20' cy='43.4' rx='5.6' ry='3.2'/><ellipse cx='46' cy='43.4' rx='5.6' ry='3.2'/>",
    tint=f"<path d='{_HEDGEHOG_FACE}'/>",
    line=f"<path d='{_HEDGEHOG_FACE}' stroke-width='1.2'/><path d='M60 39.6Q64.4 42.4 68.4 39.6' stroke-width='1.2'/>",
    keep="<circle cx='71.2' cy='35.4' r='2.4'/><circle cx='62' cy='31.6' r='1.9'/>",
)

_HEDGEHOG_CORNER = """
%SEL% {
  --deco-flip: 1;
  position: relative;
  margin-block-start: var(--deco-headroom, 2.7rem);
}
%SEL%:dir(rtl) {
  --deco-flip: -1;
}
%SEL%::before {
  content: "";
  position: absolute;
  inset-block-end: calc(100% - 1px);
  inset-inline-start: 1.25rem;
  inline-size: 3.7rem;
  aspect-ratio: 76 / 47;
  background: %ACCENT%;
  mask-image: @HEDGEHOG@;
  mask-repeat: no-repeat;
  mask-size: 100% 100%;
  scale: var(--deco-flip) 1;
  transform-origin: 50% 100%;
  pointer-events: none;
  transition: translate .4s cubic-bezier(.3, 1.8, .5, 1), rotate .4s cubic-bezier(.3, 1.8, .5, 1);
}
%SEL%:is(:hover, :focus-within)::before {
  translate: 0 -.3rem;
  rotate: calc(-3deg * var(--deco-flip));
}
@media (max-width: 40rem) {
  %SEL%::before { display: none; }
}
@media (prefers-reduced-motion: reduce) {
  %SEL%::before { transition: none; }
}
""".replace("@HEDGEHOG@", _HEDGEHOG)


# A cloud with a smile and blushing cheeks.
_CLOUD = _figure(
    84, 50,
    "<rect x='6' y='28' width='72' height='18' rx='9'/><circle cx='27' cy='28' r='13.5'/>"
    "<circle cx='46' cy='21' r='17'/><circle cx='64' cy='30' r='12'/>",
    hole="<circle cx='35.5' cy='32' r='2.1'/><circle cx='52.5' cy='32' r='2.1'/>",
    tint="<ellipse cx='29.5' cy='36.2' rx='3.8' ry='2.4'/><ellipse cx='58.5' cy='36.2' rx='3.8' ry='2.4'/>",
    line="<path d='M39.2 36Q44 41 48.8 36' stroke-width='1.9'/>",
)

_CLOUD_SMILE = """
%SEL% {
  --deco-flip: 1;
  position: relative;
  margin-block-start: var(--deco-headroom, 2rem);
  isolation: isolate;
}
%SEL%:dir(rtl) {
  --deco-flip: -1;
}
%SEL%::before {
  content: "";
  position: absolute;
  z-index: -1;
  inset-block-end: calc(100% - .8rem);
  inset-inline-end: clamp(2rem, 12%, 9rem);
  inline-size: 4.4rem;
  aspect-ratio: 84 / 50;
  background: %ACCENT%;
  mask-image: @CLOUD@;
  mask-repeat: no-repeat;
  mask-size: 100% 100%;
  opacity: .6;
  pointer-events: none;
  animation: deco-cloud-drift 12s ease-in-out infinite alternate;
}
@keyframes deco-cloud-drift {
  from { translate: calc(var(--deco-flip) * -.9rem) .15rem; }
  to { translate: calc(var(--deco-flip) * .9rem) -.15rem; }
}
@media (prefers-reduced-motion: reduce) {
  %SEL%::before { animation: none; }
}
""".replace("@CLOUD@", _CLOUD)


# A curious owl over the top edge of a card: ear tufts, big eyes (the pupils are a second layer that glances
# about), a raised brow, a beak and claws hooked over the edge. Drawn 64 wide; the card edge is at y = 40.
_OWL = _figure(
    64, 46,
    "<path d='M9 41C5 32 6 23 12 17L10 4L21 11C27 9 37 9 43 11L54 4L52 17C58 23 59 32 55 41Z'/>"
    "<path d='M15 40V44.6M19.5 40V45.4M24 40V44.6M40 40V44.6M44.5 40V45.4M49 40V44.6' fill='none' stroke='black' "
    "stroke-width='2.2' stroke-linecap='round'/>",
    hole="<circle cx='22.5' cy='24' r='8.2'/><circle cx='41.5' cy='24' r='8.2'/><path d='M29.6 28.4H34.4L32 34Z'/>",
    tint="<ellipse cx='32' cy='39' rx='9' ry='3.4'/>",
    line="<path d='M37.5 12.8Q43.5 9.6 49 12.4' stroke-width='1.5'/>",
)
_OWL_PUPILS = _figure(
    64, 46,
    "<circle cx='23.2' cy='24.6' r='4'/><circle cx='42.2' cy='24.6' r='4'/>",
    hole="<circle cx='21.9' cy='23.2' r='1.3'/><circle cx='40.9' cy='23.2' r='1.3'/>",
)

_CURIOUS_OWL = """
%SEL% {
  position: relative;
  margin-block-start: var(--deco-headroom, 2.4rem);
}
%SEL%::before,
%SEL%::after {
  content: "";
  position: absolute;
  inset-block-end: calc(100% - 4px);
  inset-inline-end: 2rem;
  inline-size: 3.5rem;
  aspect-ratio: 64 / 46;
  background: %ACCENT%;
  mask-repeat: no-repeat;
  mask-size: 100% 100%;
  pointer-events: none;
}
%SEL%::before {
  mask-image: @OWL@;
}
%SEL%::after {
  mask-image: @PUPILS@;
  animation: deco-owl-glance 9s ease-in-out infinite;
}
@keyframes deco-owl-glance {
  0%, 20%, 56%, 100% { translate: 0 0; }
  26%, 40% { translate: -4.2% 0; }
  46%, 52% { translate: 4.2% 0; }
}
@media (max-width: 40rem) {
  %SEL%::before,
  %SEL%::after { display: none; }
}
@media (prefers-reduced-motion: reduce) {
  %SEL%::after { animation: none; }
}
""".replace("@OWL@", _OWL).replace("@PUPILS@", _OWL_PUPILS)


# A potted plant: leaves in full tone, a smiling pot in a paler one, and a leaf vein or two.
_PLANT = _figure(
    48, 66,
    "<path d='M24 38C19.5 30 19.5 15 24 3C28.5 15 28.5 30 24 38Z'/>"
    "<path d='M22.5 38C14 37.5 7 31 5 20C14 20 21.5 27 22.5 38Z'/>"
    "<path d='M25.5 38C34 35.5 41 28 43 16C34 17 26.5 25 25.5 38Z'/>"
    "<path d='M21.5 38.5C14.5 41 8 39.5 3.5 34C10.5 31 17.5 32.5 21.5 38.5Z'/>"
    "<rect x='6.5' y='38' width='35' height='7' rx='2.2'/>"
    "<path d='M9.5 45H38.5L35.2 63.5Q34.8 65 33.3 65H14.7Q13.2 65 12.8 63.5Z'/>",
    hole="<circle cx='19' cy='52.5' r='1.7'/><circle cx='29' cy='52.5' r='1.7'/>",
    tint="<path d='M9.5 45H38.5L35.2 63.5Q34.8 65 33.3 65H14.7Q13.2 65 12.8 63.5Z'/>"
         "<ellipse cx='15.4' cy='57' rx='2.6' ry='1.7'/><ellipse cx='32.6' cy='57' rx='2.6' ry='1.7'/>",
    line="<path d='M21 56.6Q24 59.8 27 56.6' stroke-width='1.5'/>"
         "<path d='M24 35V10M22 35C18 31 13 26 8 22M26 34C30 29 36 23 41 19' stroke-width='.9'/>",
)

_HOUSEPLANT = """
%SEL%::after {
  content: "";
  display: block;
  block-size: 3.4rem;
  margin-block-start: .6rem;
  background: %ACCENT%;
  mask-image: @PLANT@;
  mask-repeat: no-repeat;
  mask-size: auto 100%;
  mask-position: 100% 100%;
  transform-origin: calc(100% - 1.25rem) 100%;
  pointer-events: none;
  animation: deco-plant-sway 7s ease-in-out infinite alternate;
}
%SEL%:dir(rtl)::after {
  mask-position: 0 100%;
  transform-origin: 1.25rem 100%;
}
@keyframes deco-plant-sway {
  from { transform: skewX(-1.8deg); }
  to { transform: skewX(1.8deg); }
}
@media (prefers-reduced-motion: reduce) {
  %SEL%::after { animation: none; }
}
""".replace("@PLANT@", _PLANT)


# A happy coffee cup on its saucer: a smile, blush and a handle (one layer), and three wisps of steam (another).
_CUP = _figure(
    54, 50,
    "<path d='M6 20H38V31C38 40 32 45 22 45C12 45 6 40 6 31Z'/><ellipse cx='22' cy='20' rx='16' ry='3.4'/>"
    "<ellipse cx='22' cy='46.2' rx='19.5' ry='2.8'/>"
    "<path d='M38 24H42.5C49.5 24 49.5 35.5 42 36H37.5' fill='none' stroke='black' stroke-width='3.2' "
    "stroke-linecap='round'/>",
    hole="<circle cx='15' cy='31.5' r='1.9'/><circle cx='29' cy='31.5' r='1.9'/>",
    tint="<ellipse cx='22' cy='20' rx='13.6' ry='2.3'/><ellipse cx='11.2' cy='35.6' rx='3' ry='2'/>"
         "<ellipse cx='32.8' cy='35.6' rx='3' ry='2'/>",
    line="<path d='M18.2 35.2Q22 39.2 25.8 35.2' stroke-width='1.7'/>"
         "<path d='M2.5 44.2Q22 47 41.5 44.2' stroke-width='1'/>",
)
_STEAM = _drawing(
    54, 50,
    "<path d='M13 15C9.5 12 16 9.5 12.5 5.5C11.5 4.2 11.5 3 12.5 1.6'/>"
    "<path d='M22 14C18.5 10.5 26 8 22 3.5'/>"
    "<path d='M31 15C27.5 12 34 9.5 30.5 5.5C29.5 4.2 29.5 3 30.5 1.6'/>",
    2.2,
)

_COFFEE_BREAK = """
%SEL% {
  --deco-flip: 1;
  position: relative;
  margin-block-start: var(--deco-headroom, 3rem);
}
%SEL%:dir(rtl) {
  --deco-flip: -1;
}
%SEL%::before,
%SEL%::after {
  content: "";
  position: absolute;
  inset-block-end: calc(100% - 3px);
  inset-inline-end: clamp(1.25rem, 6%, 4rem);
  inline-size: 3.1rem;
  aspect-ratio: 54 / 50;
  background: %ACCENT%;
  mask-repeat: no-repeat;
  mask-size: 100% 100%;
  scale: var(--deco-flip) 1;
  pointer-events: none;
}
%SEL%::before {
  mask-image: @CUP@;
}
%SEL%::after {
  mask-image: @STEAM@;
  animation: deco-cup-steam 4s ease-in-out infinite;
}
@keyframes deco-cup-steam {
  0% { translate: 0 .3rem; opacity: 0; }
  30%, 60% { opacity: .85; }
  100% { translate: 0 -.3rem; opacity: 0; }
}
@media (max-width: 40rem) {
  %SEL%::before,
  %SEL%::after { display: none; }
}
@media (prefers-reduced-motion: reduce) {
  %SEL%::after { animation: none; }
}
""".replace("@CUP@", _CUP).replace("@STEAM@", _STEAM)

# ---------------------------------------------------------------------------
# Doodles

# A one-stroke pentagram star, a lopsided heart and a little plus, drawn like a margin doodle.
_STAR_DOODLES = _drawing(
    64, 40,
    "<path d='M17 10L24.7 33.6L4.6 19L29.4 19L9.3 33.6Z'/>"
    "<g transform='rotate(10 46 16)'><path d='M46 25C46 25 37 20 37 13.5C37 9.5 40 7.5 43 8.5C44.8 9.1 45.7 10.5 "
    "46 12C46.5 10 48.5 8 51 8.5C54 9 55.5 12 54.5 15.5C53 20.5 46 25 46 25Z'/></g>"
    "<path d='M56 29V37M52 33H60'/><circle cx='39' cy='34' r='1.7' fill='black' stroke='none'/>",
    2.7,
)

_STAR_DOODLE_HEADING = """
%SEL%::after {
  content: "";
  display: inline-block;
  inline-size: clamp(3rem, 2.3em, 4.8rem);
  aspect-ratio: 64 / 40;
  margin-inline-start: .3em;
  vertical-align: -.12em;
  background: %ACCENT%;
  mask-image: @STARS@;
  mask-repeat: no-repeat;
  mask-size: 100% 100%;
  transform-origin: 25% 55%;
  pointer-events: none;
  animation: deco-stars-pop .8s cubic-bezier(.3, 1.6, .5, 1) .2s backwards;
}
%SEL%:is(:hover, :focus-within)::after {
  animation: deco-stars-wiggle .9s ease-in-out 1;
}
@keyframes deco-stars-pop {
  from { scale: .3; rotate: -30deg; opacity: 0; }
}
@keyframes deco-stars-wiggle {
  30% { rotate: -9deg; scale: 1.08; }
  65% { rotate: 7deg; }
}
@media (prefers-reduced-motion: reduce) {
  %SEL%::after,
  %SEL%:is(:hover, :focus-within)::after { animation: none; }
}
""".replace("@STARS@", _STAR_DOODLES)


# A "wow" burst: twelve rays of two lengths around a thick exclamation mark.
_WOW = _drawing(
    56, 56,
    f"<path d='{_rays(28, 28, 17.5, 26, 12, short=21.5)}'/>"
    "<path d='M28 14.5V29.5' stroke-width='4.6'/><circle cx='28' cy='37.5' r='2.9' fill='black' stroke='none'/>",
    3,
)

_WOW_BURST = """
%SEL% {
  position: relative;
  margin-block-start: var(--deco-headroom, 1.9rem);
}
%SEL%::before {
  content: "";
  position: absolute;
  inset-block-start: -1.5rem;
  inset-inline-start: -1.5rem;
  inline-size: 2.6rem;
  aspect-ratio: 1;
  background: %ACCENT%;
  mask-image: @WOW@;
  mask-repeat: no-repeat;
  mask-size: 100% 100%;
  pointer-events: none;
  animation: deco-wow-pop .7s cubic-bezier(.3, 1.7, .5, 1) .3s backwards;
}
%SEL%:is(:hover, :focus-within)::before {
  animation: deco-wow-pulse .6s cubic-bezier(.3, 1.7, .5, 1) 1;
}
@keyframes deco-wow-pop {
  from { scale: .2; rotate: -40deg; opacity: 0; }
}
@keyframes deco-wow-pulse {
  40% { scale: 1.22; rotate: 6deg; }
}
@media (max-width: 40rem) {
  %SEL%::before { display: none; }
}
@media (prefers-reduced-motion: reduce) {
  %SEL%::before,
  %SEL%:is(:hover, :focus-within)::before { animation: none; }
}
""".replace("@WOW@", _WOW)


# A swirly loop arrow that ends in a small open arrowhead pointing at the inline-end and down.
_SWIRL = _drawing(
    90, 50,
    "<path d='M8 8C14 2 30 2 36 14C42 26 30 34 22 28C14 22 24 10 38 14C52 18 60 34 82 40'/>"
    "<path d='M82 40L73.2 42M82 40L75.4 33.9'/>",
    2.5,
)

_SWIRL_ARROW = """
%SEL% {
  --deco-flip: -1;
  position: relative;
}
%SEL%:dir(rtl) {
  --deco-flip: 1;
}
%SEL%::before {
  content: "";
  position: absolute;
  inset-inline-start: calc(100% + .4rem);
  inset-block-end: 0;
  inline-size: 4.8rem;
  aspect-ratio: 90 / 50;
  background: %ACCENT%;
  mask-image: @SWIRL@;
  mask-repeat: no-repeat;
  mask-size: 100% 100%;
  scale: var(--deco-flip) 1;
  opacity: .9;
  pointer-events: none;
  animation: deco-swirl-draw 1.8s cubic-bezier(.5, 0, .3, 1) .3s backwards;
}
@keyframes deco-swirl-draw {
  from { clip-path: inset(0 100% 0 0); }
  to { clip-path: inset(0 0 0 0); }
}
@media (max-width: 48rem) {
  %SEL%::before { display: none; }
}
@media (prefers-reduced-motion: reduce) {
  %SEL%::before { animation: none; }
}
""".replace("@SWIRL@", _SWIRL)


# A doodled crown, leaning like a jaunty hat: hollow body with a faint tint, three dotted tips and jewels.
_CROWN = _drawing(
    56, 46,
    "<path d='M9 37L5.5 14L19.5 25L28 9L36.5 25L50.5 14L47 37Z' fill='black' fill-opacity='.2'/>"
    "<path d='M10 42H46'/>"
    "<circle cx='5.5' cy='10' r='2.6' fill='black' stroke='none'/><circle cx='28' cy='5' r='2.6' fill='black' stroke='none'/>"
    "<circle cx='50.5' cy='10' r='2.6' fill='black' stroke='none'/>"
    "<circle cx='28' cy='31' r='2.4' fill='black' stroke='none'/><circle cx='17' cy='33' r='1.5' fill='black' stroke='none'/>"
    "<circle cx='39' cy='33' r='1.5' fill='black' stroke='none'/>",
    2.5,
)

_DOODLE_CROWN = """
%SEL% {
  --deco-flip: 1;
  position: relative;
  margin-block-start: var(--deco-headroom, min(max(1.4rem, 1.25em), 2.9rem));
}
%SEL%:dir(rtl) {
  --deco-flip: -1;
}
%SEL%::before {
  content: "";
  position: absolute;
  inset-block-end: calc(100% - .1em);
  inset-inline-start: -.25em;
  inline-size: clamp(1.5rem, 1.4em, 3.4rem);
  aspect-ratio: 56 / 46;
  background: %ACCENT%;
  mask-image: @CROWN@;
  mask-repeat: no-repeat;
  mask-size: 100% 100%;
  rotate: calc(-16deg * var(--deco-flip));
  transform-origin: 50% 100%;
  pointer-events: none;
  transition: rotate .4s cubic-bezier(.3, 1.8, .5, 1), translate .4s cubic-bezier(.3, 1.8, .5, 1);
}
%SEL%:is(:hover, :focus-within)::before {
  rotate: calc(-5deg * var(--deco-flip));
  translate: 0 -.12em;
}
@media (prefers-reduced-motion: reduce) {
  %SEL%::before { transition: none; }
}
""".replace("@CROWN@", _CROWN)


# A hand-drawn smiley sticker (wobbly outline, one eye, a smile; the other eye is its own layer so it can wink).
_SMILEY = _drawing(
    52, 52,
    "<circle cx='26' cy='26' r='20' fill='black' fill-opacity='.16' stroke='none'/>"
    "<path d='M26 5.5C37.5 5 46.5 14 46 26C45.5 37.5 36.5 46.5 25.5 46C14 45.5 5 36.5 5.5 25.5C6 14.5 15 6 27 6.5'/>"
    "<circle cx='18.5' cy='21' r='2.8' fill='black' stroke='none'/>"
    "<path d='M15.5 31C19 38 31 38.5 36.5 30.5'/>"
    "<path d='M44 5L47.5 1.5M47.5 12L51 10.8'/>",
    2.6,
)
_SMILEY_EYE = _drawing(52, 52, "<circle cx='33.5' cy='21' r='2.8' fill='black' stroke='none'/>")

_SMILEY_STICKER = """
%SEL% {
  --deco-flip: 1;
  position: relative;
  margin-block-end: var(--deco-headroom, 1.5rem);
}
%SEL%:dir(rtl) {
  --deco-flip: -1;
}
%SEL%::before,
%SEL%::after {
  content: "";
  position: absolute;
  inset-block-end: -1.25rem;
  inset-inline-start: -1rem;
  inline-size: 2.7rem;
  aspect-ratio: 1;
  background: %ACCENT%;
  mask-repeat: no-repeat;
  mask-size: 100% 100%;
  rotate: calc(-10deg * var(--deco-flip));
  pointer-events: none;
}
%SEL%::before {
  mask-image: @FACE@;
}
%SEL%::after {
  mask-image: @EYE@;
  transform-origin: 64% 40%;
}
%SEL%:is(:hover, :focus-within)::after {
  animation: deco-smiley-wink .7s ease-in-out 1;
}
@keyframes deco-smiley-wink {
  25%, 60% { scale: 1.3 .12; }
}
@media (max-width: 40rem) {
  %SEL%::before,
  %SEL%::after { display: none; }
}
@media (prefers-reduced-motion: reduce) {
  %SEL%:is(:hover, :focus-within)::after { animation: none; }
}
""".replace("@FACE@", _SMILEY).replace("@EYE@", _SMILEY_EYE)


# A hollow, sketched four-point sparkle with a few ticks, to flank a price or a short heading.
_SKETCH_SPARKLE = _drawing(
    34, 34,
    "<path d='M17 3C18 12 22 16 31 17C22 18 18 22 17 31C16 22 12 18 3 17C12 16 16 12 17 3Z'/>"
    "<path d='M27 4L29.6 1M30 9.6L33.2 8.6'/>",
    2.4,
)

_SPARKLE_PRICE = """
%SEL%::before,
%SEL%::after {
  content: "";
  display: inline-block;
  vertical-align: .38em;
  aspect-ratio: 1;
  background: %ACCENT%;
  mask-image: @SPARKLE@;
  mask-repeat: no-repeat;
  mask-size: 100% 100%;
  pointer-events: none;
  animation: deco-price-twinkle 3.6s ease-in-out infinite;
}
%SEL%::before {
  inline-size: clamp(1.2rem, .85em, 2.1rem);
  margin-inline-end: .3em;
  rotate: -14deg;
  animation-delay: -1.8s;
}
%SEL%::after {
  inline-size: clamp(1.6rem, 1.15em, 2.8rem);
  margin-inline-start: .3em;
}
@keyframes deco-price-twinkle {
  0%, 100% { scale: .92; }
  50% { scale: 1.1; }
}
@media (prefers-reduced-motion: reduce) {
  %SEL%::before,
  %SEL%::after { animation: none; }
}
""".replace("@SPARKLE@", _SKETCH_SPARKLE)

# A scribbled underline that ends in a loop-the-loop flourish, with a fainter dry line under it.
_FLOURISH = _mask(
    "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 260 20' preserveAspectRatio='none'>"
    "<g fill='none' stroke='black' stroke-linecap='round' stroke-linejoin='round'>"
    "<path stroke-width='3.6' d='M4 14C40 8.5 90 14.5 140 10C175 7 205 7.5 220 10.5C233 13 232 18 224 16.5C216 15 224 6 "
    "238 5.5C248 5.2 254 8.5 256 13'/>"
    "<path stroke-width='2.4' stroke-opacity='.5' d='M26 18.2C70 16.2 110 18.6 150 17.6'/></g></svg>"
)

_SCRIBBLE_FLOURISH = """
%SEL% {
  --deco-flip: 1;
}
%SEL%:dir(rtl) {
  --deco-flip: -1;
}
%SEL%::after {
  content: "";
  display: block;
  inline-size: min(100%, 9em, 24rem);
  aspect-ratio: 13 / 1;
  margin-block-start: .1em;
  background: %ACCENT%;
  mask-image: @FLOURISH@;
  mask-repeat: no-repeat;
  mask-size: 100% 100%;
  scale: var(--deco-flip) 1;
  pointer-events: none;
  animation: deco-flourish-draw 1.3s cubic-bezier(.5, 0, .3, 1) .3s backwards;
}
@keyframes deco-flourish-draw {
  from { clip-path: inset(0 100% 0 0); }
  to { clip-path: inset(0 0 0 0); }
}
@media (prefers-reduced-motion: reduce) {
  %SEL%::after { animation: none; }
}
""".replace("@FLOURISH@", _FLOURISH)


# A heart doodle: wobbly outline, a faint fill, a shine and three little motion ticks.
_HEART = _drawing(
    56, 52,
    "<path d='M28 44C28 44 8 33 8 19.5C8 12 13.5 8 19 8C23.5 8 27 10.5 28 15C29 10.5 32.5 8 37 8C42.5 8 48 12 48 "
    "19.5C48 33 28 44 28 44Z' fill='black' fill-opacity='.22'/>"
    "<path d='M14.5 18C15 14.6 17 13 19.8 13' stroke-width='2'/>"
    "<path d='M7 7L3.5 3.5M49 7L52.5 3.5M28 4.5V1'/>",
    2.7,
)

_BEATING_HEART = """
%SEL% {
  --deco-flip: 1;
  position: relative;
  margin-block-end: var(--deco-headroom, 1.5rem);
}
%SEL%:dir(rtl) {
  --deco-flip: -1;
}
%SEL%::before {
  content: "";
  position: absolute;
  inset-block-end: -1rem;
  inset-inline-end: -.8rem;
  inline-size: 2.7rem;
  aspect-ratio: 56 / 52;
  background: %ACCENT%;
  mask-image: @HEART@;
  mask-repeat: no-repeat;
  mask-size: 100% 100%;
  rotate: calc(10deg * var(--deco-flip));
  transform-origin: 50% 58%;
  pointer-events: none;
}
%SEL%:is(:hover, :focus-within)::before {
  animation: deco-heart-beat 1s ease-in-out 1;
}
@keyframes deco-heart-beat {
  14% { scale: 1.3; }
  28% { scale: 1; }
  42% { scale: 1.2; }
  70% { scale: 1; }
}
@media (max-width: 40rem) {
  %SEL%::before { display: none; }
}
@media (prefers-reduced-motion: reduce) {
  %SEL%:is(:hover, :focus-within)::before { animation: none; }
}
""".replace("@HEART@", _HEART)


# A speech bubble (its tail touches the card) and three dots that light up in turn, like "typing...".
_BUBBLE = _drawing(
    64, 42,
    "<path d='M14 4H50Q60 4 60 14V21Q60 31 50 31H29L19 40.5V31H14Q4 31 4 21V14Q4 4 14 4Z' fill='black' "
    "fill-opacity='.18'/>",
    2.6,
)
_BUBBLE_DOTS = _mask(
    "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 42'>"
    "<circle cx='22' cy='17.5' r='3.5'/><circle cx='32' cy='17.5' r='3.5'/><circle cx='42' cy='17.5' r='3.5'/></svg>"
)

_TYPING_BUBBLE = """
%SEL% {
  --deco-flip: 1;
  position: relative;
  margin-block-start: var(--deco-headroom, 2.4rem);
}
%SEL%:dir(rtl) {
  --deco-flip: -1;
}
%SEL%::before,
%SEL%::after {
  content: "";
  position: absolute;
  inset-block-end: calc(100% - 2px);
  inset-inline-start: 1.5rem;
  inline-size: 3.6rem;
  aspect-ratio: 64 / 42;
  background: %ACCENT%;
  mask-repeat: no-repeat;
  scale: var(--deco-flip) 1;
  pointer-events: none;
}
%SEL%::before {
  mask-image: @BUBBLE@;
  mask-size: 100% 100%;
}
%SEL%::after {
  mask-image: @DOTS@, linear-gradient(to right, color-mix(in srgb, currentColor 26%, transparent) 30%, currentColor 46%, currentColor 54%, color-mix(in srgb, currentColor 26%, transparent) 70%);
  mask-size: 100% 100%, 300% 100%;
  mask-position: 0 0, 85% 0;
  mask-composite: intersect;
  animation: deco-typing-dots 2.4s ease-in-out infinite;
}
@keyframes deco-typing-dots {
  from { mask-position: 0 0, 85% 0; }
  to { mask-position: 0 0, 15% 0; }
}
@media (max-width: 40rem) {
  %SEL%::before,
  %SEL%::after { display: none; }
}
@media (prefers-reduced-motion: reduce) {
  %SEL%::after {
    mask-image: @DOTS@;
    mask-size: 100% 100%;
    mask-position: 0 0;
    animation: none;
  }
}
""".replace("@BUBBLE@", _BUBBLE).replace("@DOTS@", _BUBBLE_DOTS)


# Two outlined eyes that sit on an edge, and their pupils (a second layer) that look around.
_EYES = _drawing(
    60, 24,
    "<circle cx='18' cy='12.5' r='9.6' fill='black' fill-opacity='.1'/><circle cx='42' cy='12.5' r='9.6' "
    "fill='black' fill-opacity='.1'/>"
    "<path d='M9 2.5Q14 .2 20 1.4M32 1.2Q37 -.4 42.5 .9' stroke-width='1.8'/>",
    2.6,
)
_EYE_PUPILS = _mask(
    "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 60 24'>"
    "<circle cx='18' cy='14.5' r='4.2'/><circle cx='42' cy='14.5' r='4.2'/></svg>"
)

_PEEK_EYES = """
%SEL% {
  position: relative;
  margin-block-start: var(--deco-headroom, 1.5rem);
}
%SEL%::before,
%SEL%::after {
  content: "";
  position: absolute;
  inset-block-end: calc(100% - 1px);
  inset-inline-start: 2.25rem;
  inline-size: 3.4rem;
  aspect-ratio: 60 / 24;
  background: %ACCENT%;
  mask-repeat: no-repeat;
  mask-size: 100% 100%;
  pointer-events: none;
}
%SEL%::before {
  mask-image: @EYES@;
}
%SEL%::after {
  mask-image: @PUPILS@;
  animation: deco-eyes-look 8s ease-in-out infinite;
}
@keyframes deco-eyes-look {
  0%, 16%, 64%, 100% { translate: 0 0; }
  22%, 38% { translate: -5% -9%; }
  44%, 58% { translate: 5% -9%; }
}
@media (max-width: 40rem) {
  %SEL%::before,
  %SEL%::after { display: none; }
}
@media (prefers-reduced-motion: reduce) {
  %SEL%::after { animation: none; }
}
""".replace("@EYES@", _EYES).replace("@PUPILS@", _EYE_PUPILS)


# A little rainbow between two cloud puffs that have faces; the bands fade in tone from the outside in.
_RAINBOW = _figure(
    100, 48,
    "<g fill='none' stroke='black' stroke-width='6'>"
    "<path d='M14 44A36 36 0 0 1 86 44'/><path d='M21 44A29 29 0 0 1 79 44' stroke-opacity='.62'/>"
    "<path d='M28 44A22 22 0 0 1 72 44' stroke-opacity='.34'/></g>"
    "<circle cx='9' cy='41' r='7'/><circle cx='17' cy='37.5' r='9'/><circle cx='25' cy='42' r='6.5'/>"
    "<rect x='4' y='41' width='26' height='7' rx='3.5'/>"
    "<circle cx='91' cy='41' r='7'/><circle cx='83' cy='37.5' r='9'/><circle cx='75' cy='42' r='6.5'/>"
    "<rect x='70' y='41' width='26' height='7' rx='3.5'/>",
    hole="<circle cx='13.2' cy='43.2' r='1.3'/><circle cx='20.8' cy='43.2' r='1.3'/>"
         "<circle cx='79.2' cy='43.2' r='1.3'/><circle cx='86.8' cy='43.2' r='1.3'/>",
    line="<path d='M15 45.6Q17 47.4 19 45.6M81 45.6Q83 47.4 85 45.6' stroke-width='1.1'/>",
)

_DOODLE_RAINBOW = """
%SEL% {
  position: relative;
  margin-block-start: var(--deco-headroom, 2.4rem);
}
%SEL%::before {
  content: "";
  position: absolute;
  inset-block-end: calc(100% - 2px);
  inset-inline-end: 1.5rem;
  inline-size: 4.4rem;
  aspect-ratio: 100 / 48;
  background: %ACCENT%;
  mask-image: @RAINBOW@;
  mask-repeat: no-repeat;
  mask-size: 100% 100%;
  transform-origin: 50% 100%;
  pointer-events: none;
  transition: scale .45s cubic-bezier(.3, 1.8, .5, 1);
}
%SEL%:is(:hover, :focus-within)::before {
  scale: 1.1;
}
@media (max-width: 40rem) {
  %SEL%::before { display: none; }
}
@media (prefers-reduced-motion: reduce) {
  %SEL%::before { transition: none; }
}
""".replace("@RAINBOW@", _RAINBOW)


# A paper plane that has looped the loop, leaving a dotted trail (one layer) and the plane itself (another).
_PLANE_TRAIL = _drawing(
    104, 52,
    "<path d='M5 44C19 51 35 43 31 30C27 17 12 21 16 34C20 47 46 47 70 31' stroke-dasharray='0.1 6.2' stroke-width='3.2'/>",
)
_PLANE = _figure(
    104, 52,
    "<path d='M101 6L65 24.5L81 29Z'/><path d='M101 6L81 29L87 43Z'/>",
    tint="<path d='M101 6L81 29L87 43Z'/>",
    line="<path d='M81 29L101 6' stroke-width='1.1'/>",
)

_PAPER_PLANE_LOOP = """
%SEL% {
  --deco-flip: 1;
  position: relative;
}
%SEL%:dir(rtl) {
  --deco-flip: -1;
}
%SEL%::before,
%SEL%::after {
  content: "";
  position: absolute;
  inset-inline-start: calc(100% + .5rem);
  inset-block-end: 0;
  inline-size: 4.6rem;
  aspect-ratio: 104 / 52;
  background: %ACCENT%;
  mask-repeat: no-repeat;
  mask-size: 100% 100%;
  scale: var(--deco-flip) 1;
  pointer-events: none;
}
%SEL%::before {
  mask-image: @TRAIL@;
  opacity: .8;
}
%SEL%::after {
  mask-image: @PLANE@;
  transition: translate .5s cubic-bezier(.3, 1.4, .5, 1), rotate .5s cubic-bezier(.3, 1.4, .5, 1);
}
%SEL%:is(:hover, :focus-visible)::after {
  translate: calc(var(--deco-flip) * .6rem) 0;
  rotate: calc(8deg * var(--deco-flip));
}
@media (max-width: 48rem) {
  %SEL%::before,
  %SEL%::after { display: none; }
}
@media (prefers-reduced-motion: reduce) {
  %SEL%::after { transition: none; }
}
""".replace("@TRAIL@", _PLANE_TRAIL).replace("@PLANE@", _PLANE)

DECORATIONS = (
    Decoration(
        id="peek-cat",
        family="delights",
        kind="character",
        name="Peeking cat",
        description=(
            "A cat peeks over the top edge of a card with its paws on the border: ears, big eyes, a w "
            "mouth and blushing cheeks. It blinks twice when the card is hovered or has keyboard "
            "focus inside. Reserves 2rem of headroom above the card (the --deco-headroom token sets "
            "it); the card must not clip its overflow. Hidden on narrow screens."
        ),
        css=_PEEK_CAT,
        uses=("::before", "::after"),
        targets=("card",),
        motion=True,
    ),
    Decoration(
        id="edge-snail",
        family="delights",
        kind="character",
        name="Edge snail",
        description=(
            "A snail with a spiral shell inches along a faint path in its own 2rem strip at the "
            "end of a block's content, below the text, so it never meets it. It takes four "
            "minutes to cross, fades out at the far end and starts again; with reduced motion it "
            "rests near the start. The strip is an in-flow block that adds about 2.6rem to the "
            "block's height."
        ),
        css=_EDGE_SNAIL,
        uses=("::after",),
        targets=("section", "footer", "card"),
        motion=True,
    ),
    Decoration(
        id="sprout-footer",
        family="delights",
        kind="character",
        name="Sprout friend",
        description=(
            "A little seed person with leaf hair pushes up through the top edge of a footer, sways "
            "gently and perks up when the footer is hovered or has keyboard focus inside. Reserves "
            "2.9rem of headroom above the footer (the --deco-headroom token sets it); the footer must "
            "not clip its overflow."
        ),
        css=_SPROUT_FOOTER,
        uses=("::before",),
        targets=("footer", "section"),
        motion=True,
    ),
    Decoration(
        id="ladybug-corner",
        family="delights",
        kind="character",
        name="Resting ladybug",
        description=(
            "A smiling ladybug rests on a card's top corner, tilted outward. It does a small wiggle "
            "when the card is hovered or has keyboard focus inside. Reserves 1.6rem of headroom above "
            "the card (the --deco-headroom token sets it); the card must not clip its overflow. "
            "Hidden on narrow screens."
        ),
        css=_LADYBUG_CORNER,
        uses=("::before", "::after"),
        targets=("card", "figure"),
        motion=True,
    ),
    Decoration(
        id="sleepy-moon",
        family="delights",
        kind="character",
        name="Sleepy moon",
        description=(
            "A crescent moon with a closed eye and a smile, a few stars and two drifting Zs hanging "
            "over the top edge of a block near its end corner. It is drawn only when the page is in "
            "dark mode and is invisible in light mode. Reserves 3rem of headroom above the block (the "
            "--deco-headroom token sets it); the block must not clip its overflow."
        ),
        css=_SLEEPY_MOON,
        uses=("::before", "::after"),
        targets=("hero", "section", "page"),
        motion=True,
    ),
    Decoration(
        id="sunrise-hero",
        family="delights",
        kind="character",
        name="Sunrise",
        description=(
            "A smiling sun peeks over the top edge of a hero, with closed eyes just showing, as if "
            "the edge were the horizon. On hover or keyboard focus inside it rises into full view. "
            "Reserves 3.6rem of headroom above the hero (the --deco-headroom token sets it); the hero "
            "must not clip its overflow."
        ),
        css=_SUNRISE_HERO,
        uses=("::before",),
        targets=("hero", "section"),
        motion=True,
    ),
    Decoration(
        id="paper-boat",
        family="delights",
        kind="character",
        name="Paper boat",
        description=(
            "A smiling paper boat floats on a band of drifting waves straddling the top edge of a "
            "footer or section, rocking gently. Reserves 2.3rem of headroom above the block (the "
            "--deco-headroom token sets it); the block must not clip its overflow. Hidden on narrow "
            "screens."
        ),
        css=_PAPER_BOAT,
        uses=("::before", "::after"),
        targets=("footer", "section", "card"),
        motion=True,
    ),
    Decoration(
        id="heading-bird",
        family="delights",
        kind="character",
        name="Perched bird",
        description=(
            "A round little bird perched on a twig after the last word of a heading, facing the "
            "words as if reading them. It hops now and then and flutters on hover or keyboard "
            "focus inside. It sits in the text flow, so a wrapped heading carries it on the last "
            "line."
        ),
        css=_HEADING_BIRD,
        uses=("::after",),
        targets=("heading",),
        motion=True,
    ),
    Decoration(
        id="hedgehog-corner",
        family="delights",
        kind="character",
        name="Hedgehog",
        description=(
            "A hedgehog curled into a spiky dome sits on the top edge of a card or section near its "
            "start corner, face peeking out. It hops up a little on hover or keyboard focus inside. "
            "Reserves 2.7rem of headroom above the block (the --deco-headroom token sets it); the "
            "block must not clip its overflow. Hidden on narrow screens."
        ),
        css=_HEDGEHOG_CORNER,
        uses=("::before",),
        targets=("card", "section", "footer"),
        motion=True,
    ),
    Decoration(
        id="cloud-smile",
        family="delights",
        kind="character",
        name="Smiling cloud",
        description=(
            "A soft little cloud with a smile and rosy cheeks drifts slowly side to side over the top "
            "edge of a hero or section, near its end corner. Reserves 2rem of headroom above the "
            "block (the --deco-headroom token sets it); the block must not clip its overflow."
        ),
        css=_CLOUD_SMILE,
        uses=("::before",),
        targets=("hero", "section", "page"),
        motion=True,
    ),
    Decoration(
        id="curious-owl",
        family="delights",
        kind="character",
        name="Curious owl",
        description=(
            "An owl with a raised brow peers over the top edge of a card, claws hooked on the border, "
            "and glances left and right now and then. Reserves 2.4rem of headroom above the card (the "
            "--deco-headroom token sets it); the card must not clip its overflow. Hidden on narrow "
            "screens."
        ),
        css=_CURIOUS_OWL,
        uses=("::before", "::after"),
        targets=("card", "section"),
        motion=True,
    ),
    Decoration(
        id="houseplant-corner",
        family="delights",
        kind="character",
        name="Houseplant",
        description=(
            "A smiling potted plant sits in the end corner of a block, under its text, its leaves "
            "leaning gently from side to side. It lives in its own 3.4rem strip at the end of the "
            "block's content, an in-flow block that adds about 4rem to the block's height, so it "
            "never meets the text; good for empty states."
        ),
        css=_HOUSEPLANT,
        uses=("::after",),
        targets=("card", "section"),
        motion=True,
    ),
    Decoration(
        id="coffee-break",
        family="delights",
        kind="character",
        name="Coffee break",
        description=(
            "A happy coffee cup on its saucer stands on the top edge of a footer or section, steam "
            "curling up from it. Reserves 3rem of headroom above the block (the --deco-headroom token "
            "sets it); the block must not clip its overflow. Hidden on narrow screens."
        ),
        css=_COFFEE_BREAK,
        uses=("::before", "::after"),
        targets=("footer", "section", "card"),
        motion=True,
    ),
    Decoration(
        id="star-doodles",
        family="delights",
        kind="doodle",
        name="Star doodles",
        description=(
            "A hand-drawn star, a lopsided heart and a little plus trailing the last word of a "
            "heading like a margin doodle. They pop in once on load and wiggle on hover or "
            "keyboard focus inside. They sit in the text flow, so a wrapped heading carries them "
            "on its last line."
        ),
        css=_STAR_DOODLE_HEADING,
        uses=("::after",),
        targets=("heading",),
        motion=True,
    ),
    Decoration(
        id="wow-burst",
        family="delights",
        kind="doodle",
        name="Wow burst",
        description=(
            "A scribbled burst of rays around a bold exclamation mark, stuck on a card's start "
            "corner. It pops in once on load and pulses on hover or keyboard focus inside. Reserves "
            "1.9rem of headroom above the card (the --deco-headroom token sets it); the card must not "
            "clip its overflow. Hidden on narrow screens."
        ),
        css=_WOW_BURST,
        uses=("::before",),
        targets=("card", "hero", "figure"),
        motion=True,
    ),
    Decoration(
        id="swirl-arrow",
        family="delights",
        kind="doodle",
        name="Swirly arrow",
        description=(
            "A big swirly loop arrow beside a call-to-action, on its end side, that loops once and "
            "points back at the button; it draws itself once on load. Hidden on narrow screens."
            " The block must not clip its overflow."
        ),
        css=_SWIRL_ARROW,
        uses=("::before",),
        targets=("button",),
        motion=True,
    ),
    Decoration(
        id="doodle-crown",
        family="delights",
        kind="doodle",
        name="Doodled crown",
        description=(
            "A hand-drawn crown perched like a jaunty hat on the first letter of a heading. It "
            "straightens up and hops a little on hover or keyboard focus inside. Reserves a little "
            "over one heading line of headroom above the heading (1.4rem to 2.9rem, the "
            "--deco-headroom token sets it); the heading must not clip its overflow."
        ),
        css=_DOODLE_CROWN,
        uses=("::before",),
        targets=("heading",),
        motion=True,
    ),
    Decoration(
        id="smiley-sticker",
        family="delights",
        kind="doodle",
        name="Smiley sticker",
        description=(
            "A hand-drawn smiley stuck on a card's bottom start corner, tilted a little. It winks on "
            "hover or keyboard focus inside. Reserves 1.5rem of space below the card (the "
            "--deco-headroom token sets it); the card must not clip its overflow. Hidden on narrow "
            "screens."
        ),
        css=_SMILEY_STICKER,
        uses=("::before", "::after"),
        targets=("card", "figure", "quote"),
        motion=True,
    ),
    Decoration(
        id="sparkle-price",
        family="delights",
        kind="doodle",
        name="Sketched sparkles",
        description=(
            "Two sketched sparkles flank a short heading, such as a price, raised a little and "
            "twinkling out of step with each other. They sit in the text flow."
        ),
        css=_SPARKLE_PRICE,
        uses=("::before", "::after"),
        targets=("heading",),
        motion=True,
    ),
    Decoration(
        id="scribble-flourish",
        family="delights",
        kind="doodle",
        name="Scribbled flourish",
        description=(
            "A scribbled underline that ends in a loop-the-loop, with a fainter dry line under it, "
            "drawing itself once on load. It is a block under the heading, taking about 0.8em of "
            "height, and starts at the heading's start edge."
        ),
        css=_SCRIBBLE_FLOURISH,
        uses=("::after",),
        targets=("heading",),
        motion=True,
    ),
    Decoration(
        id="beating-heart",
        family="delights",
        kind="doodle",
        name="Beating heart",
        description=(
            "A hand-drawn heart with a shine and three motion ticks, stuck on a card's bottom end "
            "corner. It beats twice on hover or keyboard focus inside. Reserves 1.5rem of space below "
            "the card (the --deco-headroom token sets it); the card must not clip its overflow. "
            "Hidden on narrow screens."
        ),
        css=_BEATING_HEART,
        uses=("::before",),
        targets=("card", "figure", "quote"),
        motion=True,
    ),
    Decoration(
        id="typing-bubble",
        family="delights",
        kind="doodle",
        name="Typing bubble",
        description=(
            "A doodled speech bubble whose tail rests on the top edge of a card, with three dots that "
            "light up in turn like someone typing. With reduced motion the three dots stay lit. "
            "Reserves 2.4rem of headroom above the card (the --deco-headroom token sets it); the card "
            "must not clip its overflow. Hidden on narrow screens."
        ),
        css=_TYPING_BUBBLE,
        uses=("::before", "::after"),
        targets=("card", "quote", "figure"),
        motion=True,
    ),
    Decoration(
        id="peek-eyes",
        family="delights",
        kind="doodle",
        name="Peeking eyes",
        description=(
            "Two outlined eyes sit on the top edge of a card, figure or list and glance up to the "
            "sides now and then, as if reading what is inside. Reserves 1.5rem of headroom above the "
            "block (the --deco-headroom token sets it); the block must not clip its overflow. Hidden "
            "on narrow screens."
        ),
        css=_PEEK_EYES,
        uses=("::before", "::after"),
        targets=("card", "figure", "list", "section"),
        motion=True,
    ),
    Decoration(
        id="doodle-rainbow",
        family="delights",
        kind="doodle",
        name="Doodle rainbow",
        description=(
            "A little rainbow between two smiling cloud puffs, standing on the top edge of a card or "
            "hero near its end corner. It grows a touch on hover or keyboard focus inside. Reserves "
            "2.4rem of headroom above the block (the --deco-headroom token sets it); the block must "
            "not clip its overflow. Hidden on narrow screens."
        ),
        css=_DOODLE_RAINBOW,
        uses=("::before",),
        targets=("card", "hero", "section"),
        motion=True,
    ),
    Decoration(
        id="paper-plane-loop",
        family="delights",
        kind="doodle",
        name="Paper plane loop",
        description=(
            "A paper plane that has looped the loop, with a dotted trail, beside a "
            "call-to-action. The plane takes off a little on hover or keyboard focus. Hidden on "
            "narrow screens."
            " The block must not clip its overflow."
        ),
        css=_PAPER_PLANE_LOOP,
        uses=("::before", "::after"),
        targets=("button",),
        motion=True,
    ),
    # Celebrations (12), then interactions (13).
    Decoration(
        id='confetti-sprinkle',
        family='delights',
        kind='celebration',
        name='Confetti sprinkle',
        description='Two layers of confetti in three related hues fall into a strip above a hero when the page loads, overshoot a little and settle there, where they stay. Reserves 5rem of headroom above its target (the --deco-headroom token sets it); the target must not clip its overflow. Reduced motion shows the settled sprinkle.',
        css=(
            '%SEL% {\n'
            '  position: relative;\n'
            '  isolation: isolate;\n'
            '  margin-block-start: var(--deco-headroom, 5rem);\n'
            '  --dlb-a: var(--ui-action, %ACCENT%);\n'
            '  --dlb-b: var(--deco-accent-2, color-mix(in srgb, var(--ui-action, %ACCENT%) 58%, currentColor));\n'
            '  --dlb-c: color-mix(in srgb, var(--ui-action, %ACCENT%) 52%, %PAPER%);\n'
            '}\n'
            '@supports (color: color(from currentColor srgb g b r)) {\n'
            '  %SEL% {\n'
            '    --dlb-b: var(--deco-accent-2, color-mix(in srgb, color(from var(--ui-action, %ACCENT%) srgb g b r) 70%, var(--ui-action, %ACCENT%)));\n'
            '    --dlb-c: color-mix(in srgb, color(from var(--ui-action, %ACCENT%) srgb b r g) 70%, var(--ui-action, %ACCENT%));\n'
            '  }\n'
            '}\n'
            '%SEL%::before,\n'
            '%SEL%::after {\n'
            '  content: "";\n'
            '  position: absolute;\n'
            '  inset-block-start: calc(-1 * var(--deco-headroom, 5rem));\n'
            '  inset-inline: 0;\n'
            '  block-size: calc(var(--deco-headroom, 5rem) - .5rem);\n'
            '  min-block-size: 0;\n'
            '  border: 0;\n'
            '  border-radius: 0;\n'
            '  z-index: -1;\n'
            '  background: linear-gradient(90deg, var(--dlb-a) 0% 11%, var(--dlb-c) 11% 23%, var(--dlb-b) 23% 34%, var(--dlb-a) 34% 46%, var(--dlb-c) 46% 54%, var(--dlb-b) 54% 68%, var(--dlb-a) 68% 77%, var(--dlb-b) 77% 89%, var(--dlb-c) 89% 100%);\n'
            '  background-size: 560px 100%;\n'
            '  background-repeat: repeat-x;\n'
            '  mask-image: url("data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 560 52\'%3E%3Crect x=\'-9.2\' y=\'-5.5\' width=\'18.5\' height=\'11.1\' rx=\'1\' transform=\'translate(275.6 24.8) rotate(83.8)\'/%3E%3Cpath fill=\'none\' stroke=\'black\' stroke-width=\'3.3\' stroke-linecap=\'round\' transform=\'translate(50.2 33) rotate(142.7)\' d=\'M-9 0q4.4 -9 9 0t9 0\'/%3E%3Ccircle cx=\'229.8\' cy=\'39.7\' r=\'6.8\'/%3E%3Cpath stroke=\'black\' stroke-width=\'1.2\' stroke-linejoin=\'round\' transform=\'translate(297.9 25.8) rotate(2.7)\' d=\'M0 -5.5L5.2 4.2H-5.2Z\'/%3E%3Crect x=\'-6.7\' y=\'-4\' width=\'13.3\' height=\'8\' rx=\'1\' transform=\'translate(413.4 33.4) rotate(43.5)\'/%3E%3Ccircle fill=\'none\' stroke=\'black\' stroke-width=\'2.7\' cx=\'77.4\' cy=\'42.2\' r=\'5.3\'/%3E%3Cpath fill=\'none\' stroke=\'black\' stroke-width=\'3.8\' stroke-linecap=\'round\' transform=\'translate(537.3 14.3) rotate(179.2)\' d=\'M-7.6 0H7.6\'/%3E%3Crect x=\'-7.1\' y=\'-4.3\' width=\'14.2\' height=\'8.5\' rx=\'1\' transform=\'translate(93.2 22.3) rotate(41.3)\'/%3E%3Cpath fill=\'none\' stroke=\'black\' stroke-width=\'3.5\' stroke-linecap=\'round\' transform=\'translate(465.8 21.9) rotate(72.1)\' d=\'M-9.6 0q4.7 -9.6 9.6 0t9.6 0\'/%3E%3Ccircle cx=\'21.7\' cy=\'31.1\' r=\'6.7\'/%3E%3Cpath stroke=\'black\' stroke-width=\'1.2\' stroke-linejoin=\'round\' transform=\'translate(321 37.7) rotate(113.3)\' d=\'M0 -5.3L5 4H-5Z\'/%3E%3Crect x=\'-6.4\' y=\'-3.8\' width=\'12.8\' height=\'7.7\' rx=\'1\' transform=\'translate(362.9 32) rotate(44.3)\'/%3E%3Ccircle fill=\'none\' stroke=\'black\' stroke-width=\'2.7\' cx=\'171.5\' cy=\'27.6\' r=\'5.4\'/%3E%3Cpath fill=\'none\' stroke=\'black\' stroke-width=\'3.8\' stroke-linecap=\'round\' transform=\'translate(501.3 24.1) rotate(144.6)\' d=\'M-7.5 0H7.5\'/%3E%3Crect x=\'-6.7\' y=\'-4\' width=\'13.5\' height=\'8.1\' rx=\'1\' transform=\'translate(246 21.8) rotate(71)\'/%3E%3C/svg%3E"), linear-gradient(to bottom, currentColor 0 60%, transparent 100%);\n'
            '  mask-size: 560px 52px, 100% 52px;\n'
            '  mask-repeat: repeat-x, no-repeat;\n'
            '  mask-composite: intersect;\n'
            '  opacity: .85;\n'
            '  pointer-events: none;\n'
            '  animation: deco-confetti-fall 1.3s linear 1 backwards;\n'
            '}\n'
            '%SEL%::after {\n'
            '  background-size: 380px 100%;\n'
            '  mask-image: url("data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 380 52\'%3E%3Ccircle cx=\'210.8\' cy=\'22.6\' r=\'3.7\'/%3E%3Crect x=\'-3.7\' y=\'-2.2\' width=\'7.4\' height=\'4.4\' rx=\'1\' transform=\'translate(47.7 17.7) rotate(80)\'/%3E%3Ccircle cx=\'233.7\' cy=\'29.5\' r=\'4\'/%3E%3Cpath stroke=\'black\' stroke-width=\'1.2\' stroke-linejoin=\'round\' transform=\'translate(13.9 39.9) rotate(78.1)\' d=\'M0 -3.2L3.1 2.5H-3.1Z\'/%3E%3Cpath fill=\'none\' stroke=\'black\' stroke-width=\'1.9\' stroke-linecap=\'round\' transform=\'translate(353.5 21.5) rotate(35.4)\' d=\'M-3.7 0H3.7\'/%3E%3Ccircle cx=\'370.3\' cy=\'37\' r=\'3.3\'/%3E%3Crect x=\'-5\' y=\'-3\' width=\'10\' height=\'6\' rx=\'1\' transform=\'translate(126.8 35.3) rotate(105.7)\'/%3E%3Ccircle cx=\'187.8\' cy=\'17.7\' r=\'2.7\'/%3E%3Cpath stroke=\'black\' stroke-width=\'1.2\' stroke-linejoin=\'round\' transform=\'translate(73.4 34.8) rotate(61.3)\' d=\'M0 -3.2L3 2.4H-3Z\'/%3E%3Cpath fill=\'none\' stroke=\'black\' stroke-width=\'2.2\' stroke-linecap=\'round\' transform=\'translate(51.4 38.7) rotate(132.2)\' d=\'M-4.3 0H4.3\'/%3E%3Ccircle cx=\'200.5\' cy=\'26.8\' r=\'2.9\'/%3E%3Crect x=\'-4.9\' y=\'-3\' width=\'9.9\' height=\'5.9\' rx=\'1\' transform=\'translate(108.6 29.2) rotate(136.8)\'/%3E%3Ccircle cx=\'42\' cy=\'39.9\' r=\'3.4\'/%3E%3Cpath stroke=\'black\' stroke-width=\'1.2\' stroke-linejoin=\'round\' transform=\'translate(200 14.2) rotate(31.4)\' d=\'M0 -3L2.8 2.3H-2.8Z\'/%3E%3Cpath fill=\'none\' stroke=\'black\' stroke-width=\'1.6\' stroke-linecap=\'round\' transform=\'translate(236.1 14.7) rotate(34.7)\' d=\'M-2.8 0H2.8\'/%3E%3Ccircle cx=\'274.2\' cy=\'26\' r=\'3.4\'/%3E%3Crect x=\'-4.1\' y=\'-2.4\' width=\'8.2\' height=\'4.9\' rx=\'1\' transform=\'translate(191.7 42.1) rotate(121.3)\'/%3E%3C/svg%3E"), linear-gradient(to bottom, currentColor 0 60%, transparent 100%);\n'
            '  mask-size: 380px 52px, 100% 52px;\n'
            '  opacity: .75;\n'
            '  animation-duration: 1.4s;\n'
            '  animation-delay: .15s;\n'
            '}\n'
            '@keyframes deco-confetti-fall {\n'
            '  0% { translate: -.5rem -3rem; rotate: -3deg; opacity: 0; animation-timing-function: cubic-bezier(.35, .45, .5, 1); }\n'
            '  20% { opacity: 1; }\n'
            '  58% { translate: .6rem .45rem; rotate: 1deg; animation-timing-function: ease-in-out; }\n'
            '  80% { translate: -.2rem -.12rem; rotate: -.4deg; animation-timing-function: ease-in-out; }\n'
            '  100% { translate: 0 0; rotate: 0deg; }\n'
            '}\n'
            '@media (prefers-reduced-motion: reduce) {\n'
            '  %SEL%::before,\n'
            '  %SEL%::after { animation: none; }\n'
            '}'
        ),
        uses=('::before', '::after'),
        targets=('hero', 'section', 'page'),
        motion=True,
    ),
    Decoration(
        id='balloon-bunch',
        family='delights',
        kind='celebration',
        name='Balloon bunch',
        description=(
            "Three glossy balloons in related hues tied to a string, floating beside a heading and "
            "bobbing very slowly on their strings. The heading shrinks to its text and keeps room for "
            "them at its end (the balloons are 2.3em wide, at most 2.9rem). Reserves 2rem of headroom "
            "above the heading (the --deco-headroom token sets it); the heading must not clip its "
            "overflow."
        ),
        css=(
            '%SEL% {\n'
            '  position: relative;\n'
            '  margin-block-start: var(--deco-headroom, 2rem);\n'
            '  inline-size: fit-content;\n'
            '  max-inline-size: 100%;\n'
            '  --dlb-bw: min(2.3em, 2.9rem);\n'
            '  padding-inline-end: calc(var(--dlb-bw) + .4em);\n'
            '  --dlb-a: %ACCENT%;\n'
            '  --dlb-b: var(--deco-accent-2, color-mix(in srgb, %ACCENT% 58%, currentColor));\n'
            '  --dlb-c: color-mix(in srgb, %ACCENT% 52%, %PAPER%);\n'
            '}\n'
            '@supports (color: color(from currentColor srgb g b r)) {\n'
            '  %SEL% {\n'
            '    --dlb-b: var(--deco-accent-2, color-mix(in srgb, color(from %ACCENT% srgb g b r) 70%, %ACCENT%));\n'
            '    --dlb-c: color-mix(in srgb, color(from %ACCENT% srgb b r g) 70%, %ACCENT%);\n'
            '  }\n'
            '}\n'
            '%SEL%::before,\n'
            '%SEL%::after {\n'
            '  content: "";\n'
            '  position: absolute;\n'
            '  inset-inline-end: 0;\n'
            '  inset-block-end: -.2em;\n'
            '  inline-size: var(--dlb-bw);\n'
            '  aspect-ratio: 96 / 120;\n'
            '  pointer-events: none;\n'
            '  mask-repeat: no-repeat;\n'
            '  mask-size: contain;\n'
            '  transform-origin: 50% 98%;\n'
            '  animation: deco-balloon-bob 5.4s ease-in-out infinite alternate;\n'
            '}\n'
            '%SEL%::before {\n'
            '  background: color-mix(in srgb, currentColor 50%, transparent);\n'
            '  mask-image: url("data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 96 120\'%3E%3Cg fill=\'none\' stroke=\'black\' stroke-width=\'1.3\' stroke-linecap=\'round\'%3E%3Cpath d=\'M20 80C20 100 44 100 48 117\'/%3E%3Cpath d=\'M50 59C50 84 47 98 48 117\'/%3E%3Cpath d=\'M80 76C80 98 53 100 48 117\'/%3E%3C/g%3E%3Cpath d=\'M44 116.5L52 116.5L48 111Z\' stroke=\'black\' stroke-width=\'1.6\' stroke-linejoin=\'round\'/%3E%3C/svg%3E");\n'
            '}\n'
            '%SEL%::after {\n'
            '  background: linear-gradient(90deg, var(--dlb-a) 0% 35.4%, var(--dlb-b) 35.4% 67.7%, var(--dlb-c) 67.7% 100%);\n'
            '  mask-image: url("data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 96 120\'%3E%3Cpath fill-rule=\'evenodd\' d=\'M20 37C28 37 34.5 44.2 34.5 54.1C34.5 65.5 25.1 73.1 21.8 75L24.4 79.8H15.6L18.2 75C14.9 73.1 5.5 65.5 5.5 54.1C5.5 44.2 12 37 20 37ZM13.9 44.9C17 44.9 17 54.1 13.9 54.1C10.9 54.1 10.9 44.9 13.9 44.9Z\'/%3E%3Cpath fill-rule=\'evenodd\' d=\'M50 12C58.5 12 65.5 20 65.5 30.9C65.5 43.5 55.4 51.9 51.8 54L54.4 58.8H45.6L48.2 54C44.6 51.9 34.5 43.5 34.5 30.9C34.5 20 41.5 12 50 12ZM43.5 21.3C46.5 21.3 46.5 30.5 43.5 30.5C40.4 30.5 40.4 21.3 43.5 21.3Z\'/%3E%3Cpath fill-rule=\'evenodd\' d=\'M80 33C88 33 94.5 40.2 94.5 50.1C94.5 61.5 85.1 69.1 81.8 71L84.4 75.8H75.6L78.2 71C74.9 69.1 65.5 61.5 65.5 50.1C65.5 40.2 72 33 80 33ZM73.9 40.9C77 40.9 77 50.1 73.9 50.1C70.9 50.1 70.9 40.9 73.9 40.9Z\'/%3E%3C/svg%3E");\n'
            '}\n'
            '@keyframes deco-balloon-bob {\n'
            '  from { rotate: -2.4deg; translate: 0 .08em; }\n'
            '  to { rotate: 2.4deg; translate: 0 -.12em; }\n'
            '}\n'
            '@media (prefers-reduced-motion: reduce) {\n'
            '  %SEL%::before,\n'
            '  %SEL%::after { animation: none; }\n'
            '}'
        ),
        uses=('::before', '::after'),
        targets=('heading',),
        motion=True,
    ),
    Decoration(
        id='party-popper',
        family='delights',
        kind='celebration',
        name='Party popper',
        description=(
            "A striped party popper stands on the top edge of a card and fires a fan of streamers and "
            "confetti up and away from it. On hover or focus the burst opens up with a springy "
            "overshoot. Reserves 3.3rem of headroom above the card (the --deco-headroom token sets "
            "it); the card must not clip its overflow."
        ),
        css=(
            '%SEL% {\n'
            '  position: relative;\n'
            '  margin-block-start: var(--deco-headroom, 3.3rem);\n'
            '  --dlb-a: %ACCENT%;\n'
            '  --dlb-b: var(--deco-accent-2, color-mix(in srgb, %ACCENT% 58%, currentColor));\n'
            '  --dlb-c: color-mix(in srgb, %ACCENT% 52%, %PAPER%);\n'
            '  --dlb-flip: 1;\n'
            '}\n'
            '%SEL%:dir(rtl) {\n'
            '  --dlb-flip: -1;\n'
            '}\n'
            '@supports (color: color(from currentColor srgb g b r)) {\n'
            '  %SEL% {\n'
            '    --dlb-b: var(--deco-accent-2, color-mix(in srgb, color(from %ACCENT% srgb g b r) 70%, %ACCENT%));\n'
            '    --dlb-c: color-mix(in srgb, color(from %ACCENT% srgb b r g) 70%, %ACCENT%);\n'
            '  }\n'
            '}\n'
            '%SEL%::before,\n'
            '%SEL%::after {\n'
            '  content: "";\n'
            '  position: absolute;\n'
            '  inset-inline-end: .6rem;\n'
            '  inset-block-end: calc(100% - .4rem);\n'
            '  inline-size: 3.2rem;\n'
            '  aspect-ratio: 1;\n'
            '  pointer-events: none;\n'
            '  mask-repeat: no-repeat;\n'
            '  mask-size: contain;\n'
            '  transform: scaleX(var(--dlb-flip, 1));\n'
            '  transition: scale .55s cubic-bezier(.3, 1.9, .5, 1), rotate .5s cubic-bezier(.3, 1.9, .5, 1);\n'
            '}\n'
            '%SEL%::before {\n'
            '  background: var(--dlb-b);\n'
            '  mask-image: url("data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 100 100\'%3E%3Cpath fill-rule=\'evenodd\' stroke=\'black\' stroke-width=\'2\' stroke-linejoin=\'round\' d=\'M12 92L49.5 72.9A13 4.6 45 0 0 31.1 54.5ZM33.2 56.6A10 3.1 45 1 0 47.4 70.8A10 3.1 45 1 0 33.2 56.6ZM20.1 78.9L25.1 83.9L29.8 81.5L22.5 74.2ZM25.8 67.6L36.4 78.2L41.1 75.8L28.2 62.9Z\'/%3E%3C/svg%3E");\n'
            '  transform-origin: 12% 92%;\n'
            '}\n'
            '%SEL%::after {\n'
            '  background: conic-gradient(from -20deg at 40% 64%, var(--dlb-a) 0 25deg, var(--dlb-b) 25deg 42deg, var(--dlb-c) 42deg 58deg, var(--dlb-a) 58deg 72deg, var(--dlb-b) 72deg 88deg, var(--dlb-c) 88deg 100deg, var(--dlb-a) 100deg);\n'
            '  mask-image: url("data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 100 100\'%3E%3Crect x=\'-4\' y=\'-2.4\' width=\'8\' height=\'4.8\' rx=\'1\' transform=\'translate(37.1 32.9) rotate(40)\'/%3E%3Ccircle cx=\'35.6\' cy=\'18.9\' r=\'2.5\'/%3E%3Cpath fill=\'none\' stroke=\'black\' stroke-width=\'2.3\' stroke-linecap=\'round\' stroke-linejoin=\'round\' d=\'M42.5 55L44.3 52.4L45.8 49.7L46.3 46.9L45.9 43.7L45 40.5L44.6 37.4L45.1 34.5L46.8 31.9L49.3 29.5L51.8 27.1L53.2 24.4L53.2 21.4L52 18.1L50.5 14.7\'/%3E%3Cpath stroke=\'black\' stroke-width=\'1.2\' stroke-linejoin=\'round\' transform=\'translate(56.2 32.5) rotate(20)\' d=\'M0 -3.8L3.6 2.9H-3.6Z\'/%3E%3Ccircle cx=\'51.6\' cy=\'44.8\' r=\'2.2\'/%3E%3Cpath fill=\'none\' stroke=\'black\' stroke-width=\'2.3\' stroke-linecap=\'round\' stroke-linejoin=\'round\' d=\'M46.6 57.2L49.8 55.7L52.7 53.8L54.9 51.2L56.3 48L57.4 44.4L58.8 41.1L61 38.5L64.2 36.9L67.9 35.9L71.6 34.8L74.5 32.9L76.3 29.9L77.1 26L77.7 21.9\'/%3E%3Crect x=\'-4\' y=\'-2.4\' width=\'8\' height=\'4.8\' rx=\'1\' transform=\'translate(71.3 43.5) rotate(70)\'/%3E%3Ccircle fill=\'none\' stroke=\'black\' stroke-width=\'1.5\' cx=\'60.6\' cy=\'52.9\' r=\'3.1\'/%3E%3Cpath fill=\'none\' stroke=\'black\' stroke-width=\'2.3\' stroke-linecap=\'round\' stroke-linejoin=\'round\' d=\'M49.9 60.9L52.8 61.3L55.5 61.2L58 60.3L60.2 58.6L62.4 56.4L64.6 54.6L67.1 53.7L69.9 53.9L72.9 54.8L75.9 55.7L78.6 55.7L81 54.3L83 51.7L85 48.9\'/%3E%3Ccircle cx=\'76.3\' cy=\'62.4\' r=\'2.5\'/%3E%3Crect x=\'-4\' y=\'-2.4\' width=\'8\' height=\'4.8\' rx=\'1\' transform=\'translate(69 67.7) rotate(110)\'/%3E%3Cpath d=\'M91 53.4C91.5 56.7 92.7 57.9 96 58.4C92.7 58.9 91.5 60.1 91 63.3C90.5 60.1 89.3 58.9 86.1 58.4C89.3 57.9 90.5 56.7 91 53.4Z\'/%3E%3C/svg%3E");\n'
            '  transform-origin: 40% 64%;\n'
            '  scale: .78;\n'
            '}\n'
            '%SEL%:is(:hover, :focus-within)::before {\n'
            '  rotate: -5deg;\n'
            '}\n'
            '%SEL%:is(:hover, :focus-within)::after {\n'
            '  scale: 1.16;\n'
            '}\n'
            '@media (prefers-reduced-motion: reduce) {\n'
            '  %SEL%::before,\n'
            '  %SEL%::after { transition: none; }\n'
            '  %SEL%:is(:hover, :focus-within)::before { rotate: none; }\n'
            '  %SEL%:is(:hover, :focus-within)::after { scale: .78; }\n'
            '}'
        ),
        uses=('::before', '::after'),
        targets=('card',),
        motion=True,
    ),
    Decoration(
        id='streamer-curls',
        family='delights',
        kind='celebration',
        name='Streamer curls',
        description='Eight crepe-paper streamers in three related hues hang about 2.5rem from the top edge of a section, each ending in a curl, thinning out behind the middle where the heading sits. Best with 2rem or more of padding above the content. When the pointer enters or focus moves inside, they sway once, hinged at the top.',
        css=(
            '%SEL% {\n'
            '  position: relative;\n'
            '  isolation: isolate;\n'
            '  --dlb-a: %ACCENT%;\n'
            '  --dlb-b: var(--deco-accent-2, color-mix(in srgb, %ACCENT% 58%, currentColor));\n'
            '  --dlb-c: color-mix(in srgb, %ACCENT% 52%, %PAPER%);\n'
            '}\n'
            '@supports (color: color(from currentColor srgb g b r)) {\n'
            '  %SEL% {\n'
            '    --dlb-b: var(--deco-accent-2, color-mix(in srgb, color(from %ACCENT% srgb g b r) 70%, %ACCENT%));\n'
            '    --dlb-c: color-mix(in srgb, color(from %ACCENT% srgb b r g) 70%, %ACCENT%);\n'
            '  }\n'
            '}\n'
            '%SEL%::before {\n'
            '  content: "";\n'
            '  position: absolute;\n'
            '  inset-block-start: 0;\n'
            '  inset-inline: 0;\n'
            '  block-size: 46px;\n'
            '  z-index: -1;\n'
            '  background: linear-gradient(90deg, var(--dlb-a) 0% 12.5%, var(--dlb-b) 12.5% 25%, var(--dlb-c) 25% 37.5%, var(--dlb-a) 37.5% 50%, var(--dlb-b) 50% 62.5%, var(--dlb-c) 62.5% 75%, var(--dlb-a) 75% 87.5%, var(--dlb-b) 87.5% 100%);\n'
            '  background-size: 240px 100%;\n'
            '  background-repeat: repeat-x;\n'
            '  mask-image: url("data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 240 46\'%3E%3Cg fill=\'none\' stroke=\'black\' stroke-width=\'3.8\' stroke-linecap=\'round\' stroke-linejoin=\'round\'%3E%3Cpath d=\'M15 -2C18 5.1 12 10.5 15 17C15 23 23 25 23 19C23 14 17 15 17.5 18.5\'/%3E%3Cpath d=\'M45 -2C42 8.4 48 17.4 45 28C45 34 53 36 53 30C53 25 47 26 47.5 29.5\'/%3E%3Cpath d=\'M75 -2C78 3.9 72 8.1 75 13C75 19 83 21 83 15C83 10 77 11 77.5 14.5\'/%3E%3Cpath d=\'M105 -2C102 9.6 108 19.8 105 32C105 38 113 40 113 34C113 29 107 30 107.5 33.5\'/%3E%3Cpath d=\'M135 -2C138 6.3 132 13 135 21C135 27 143 29 143 23C143 18 137 19 137.5 22.5\'/%3E%3Cpath d=\'M165 -2C162 4.5 168 9.3 165 15C165 21 173 23 173 17C173 12 167 13 167.5 16.5\'/%3E%3Cpath d=\'M195 -2C198 9 192 18.6 195 30C195 36 203 38 203 32C203 27 197 28 197.5 31.5\'/%3E%3Cpath d=\'M225 -2C222 5.7 228 11.8 225 19C225 25 233 27 233 21C233 16 227 17 227.5 20.5\'/%3E%3C/g%3E%3C/svg%3E"), linear-gradient(90deg, currentColor 0, color-mix(in srgb, currentColor 22%, transparent) 36% 64%, currentColor 100%);\n'
            '  mask-size: 240px 46px, 100% 100%;\n'
            '  mask-repeat: repeat-x, no-repeat;\n'
            '  mask-composite: intersect;\n'
            '  opacity: .8;\n'
            '  pointer-events: none;\n'
            '  transform-origin: 50% 0;\n'
            '}\n'
            '%SEL%:is(:hover, :focus-within)::before {\n'
            '  animation: deco-streamer-sway 1.3s ease-in-out 1;\n'
            '}\n'
            '@keyframes deco-streamer-sway {\n'
            '  0%, 100% { transform: skewX(0) scaleY(1); }\n'
            '  22% { transform: skewX(-3deg) scaleY(1.08); }\n'
            '  50% { transform: skewX(2.4deg) scaleY(.97); }\n'
            '  76% { transform: skewX(-1deg) scaleY(1.02); }\n'
            '}\n'
            '@media (prefers-reduced-motion: reduce) {\n'
            '  %SEL%:is(:hover, :focus-within)::before { animation: none; }\n'
            '}'
        ),
        uses=('::before',),
        targets=('section', 'hero', 'footer'),
        motion=True,
    ),
    Decoration(
        id='firework-bloom',
        family='delights',
        kind='celebration',
        name='Firework bloom',
        description=(
            "A sunburst of fine rays in three related hues frames a short heading or figure, such as "
            "a price, and fades out toward its rim; four sparkles sit at the corners. The rays stay "
            "in a ring around the text, never across it, and sit behind it. They are faint at rest; "
            "on hover or focus they brighten and bloom outward with a springy overshoot. The heading "
            "shrinks to its text; the small inline padding that makes room for the rays is cancelled "
            "by a negative margin, so the text does not move. The rays reach about 1.5rem to each "
            "side, so keep that clear of the page edge; they are pulled in on narrow screens."
        ),
        css=(
            '%SEL% {\n'
            '  --dlb-px: min(.6em, 1rem);\n'
            '  --dlb-rx: min(1em, 1.5rem);\n'
            '  --dlb-ry: min(.6em, .75rem);\n'
            '  position: relative;\n'
            '  isolation: isolate;\n'
            '  inline-size: fit-content;\n'
            '  max-inline-size: 100%;\n'
            '  padding-inline: var(--dlb-px);\n'
            '  margin-inline: calc(-1 * var(--dlb-px));\n'
            '  --dlb-a: %ACCENT%;\n'
            '  --dlb-b: var(--deco-accent-2, color-mix(in srgb, %ACCENT% 58%, currentColor));\n'
            '  --dlb-c: color-mix(in srgb, %ACCENT% 52%, %PAPER%);\n'
            '}\n'
            '@supports (color: color(from currentColor srgb g b r)) {\n'
            '  %SEL% {\n'
            '    --dlb-b: var(--deco-accent-2, color-mix(in srgb, color(from %ACCENT% srgb g b r) 70%, %ACCENT%));\n'
            '    --dlb-c: color-mix(in srgb, color(from %ACCENT% srgb b r g) 70%, %ACCENT%);\n'
            '  }\n'
            '}\n'
            '%SEL%::before,\n'
            '%SEL%::after {\n'
            '  content: "";\n'
            '  position: absolute;\n'
            '  inset-block: calc(-1 * var(--dlb-ry));\n'
            '  inset-inline: calc(-1 * var(--dlb-rx));\n'
            '  z-index: -1;\n'
            '  pointer-events: none;\n'
            '  transition: scale .6s cubic-bezier(.2, 1.6, .4, 1), opacity .4s ease;\n'
            '}\n'
            '%SEL%::after {\n'
            '  box-sizing: border-box;\n'
            '  padding-block: var(--dlb-ry);\n'
            '  padding-inline: calc(var(--dlb-rx) + var(--dlb-px));\n'
            '  border-radius: 2em;\n'
            '  background: repeating-conic-gradient(from -2deg, var(--dlb-a) 0 3deg, transparent 3deg 8deg, var(--dlb-b) 8deg 11deg, transparent 11deg 16deg, var(--dlb-c) 16deg 19deg, transparent 19deg 24deg);\n'
            '  mask-image: radial-gradient(closest-side, currentColor 62%, transparent 100%), linear-gradient(currentColor 0 0), linear-gradient(currentColor 0 0);\n'
            '  mask-clip: border-box, border-box, content-box;\n'
            '  mask-composite: intersect, exclude, add;\n'
            '  opacity: .3;\n'
            '  scale: .92;\n'
            '}\n'
            '%SEL%::before {\n'
            '  inset-block: calc(-1.3 * var(--dlb-ry));\n'
            '  inset-inline: calc(-1.1 * var(--dlb-rx));\n'
            '  background: conic-gradient(var(--dlb-b) 0 90deg, var(--dlb-a) 90deg 180deg, var(--dlb-c) 180deg 270deg, var(--dlb-a) 270deg);\n'
            '  mask-image: url("data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 24 24\'%3E%3Cpath d=\'M12 1C13.1 8 16 10.9 23 12C16 13.1 13.1 16 12 23C10.9 16 8 13.1 1 12C8 10.9 10.9 8 12 1Z\'/%3E%3C/svg%3E"), url("data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 24 24\'%3E%3Cpath d=\'M12 3.5C13 8.9 15.1 11 20.5 12C15.1 13 13 15.1 12 20.5C11 15.1 8.9 13 3.5 12C8.9 11 11 8.9 12 3.5Z\'/%3E%3Ccircle cx=\'20\' cy=\'4\' r=\'2.2\'/%3E%3C/svg%3E"), url("data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 24 24\'%3E%3Cpath d=\'M12 1C13.1 8 16 10.9 23 12C16 13.1 13.1 16 12 23C10.9 16 8 13.1 1 12C8 10.9 10.9 8 12 1Z\'/%3E%3C/svg%3E"), url("data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 24 24\'%3E%3Cpath d=\'M12 3.5C13 8.9 15.1 11 20.5 12C15.1 13 13 15.1 12 20.5C11 15.1 8.9 13 3.5 12C8.9 11 11 8.9 12 3.5Z\'/%3E%3Ccircle cx=\'20\' cy=\'4\' r=\'2.2\'/%3E%3C/svg%3E");\n'
            '  mask-size: min(1.15em, 1.15rem) min(1.15em, 1.15rem), min(.85em, .85rem) min(.85em, .85rem), min(.85em, .85rem) min(.85em, .85rem), min(1.15em, 1.15rem) min(1.15em, 1.15rem);\n'
            '  mask-position: 100% 0, 0 0, 0 100%, 100% 100%;\n'
            '  mask-repeat: no-repeat;\n'
            '  opacity: .4;\n'
            '  scale: .88;\n'
            '}\n'
            '%SEL%:is(:hover, :focus-within)::after {\n'
            '  opacity: .95;\n'
            '  scale: 1.07;\n'
            '}\n'
            '%SEL%:is(:hover, :focus-within)::before {\n'
            '  opacity: 1;\n'
            '  scale: 1.1;\n'
            '}\n'
            '@media (max-width: 40rem) {\n'
            '  %SEL% {\n'
            '    --dlb-px: min(.3em, .4rem);\n'
            '    --dlb-rx: min(.45em, .5rem);\n'
            '  }\n'
            '  %SEL%:is(:hover, :focus-within)::before { scale: .88; }\n'
            '  %SEL%:is(:hover, :focus-within)::after { scale: .92; }\n'
            '}\n'
            '@media (prefers-reduced-motion: reduce) {\n'
            '  %SEL%::before,\n'
            '  %SEL%::after { transition: none; }\n'
            '}'
        ),
        uses=('::before', '::after'),
        targets=('heading', 'card'),
        motion=True,
    ),
    Decoration(
        id='award-rosette',
        family='delights',
        kind='celebration',
        name='Award rosette',
        description=(
            "A pleated prize rosette with a star at its heart and two swallowtail ribbons, pinned "
            "over the top edge of a card near its end corner, for completed or winning states. It "
            "pops in with a wobble when the page loads and tips over on hover or focus. Reserves "
            "2.8rem of headroom above the card (the --deco-headroom token sets it); the card must not "
            "clip its overflow."
        ),
        css=(
            '%SEL% {\n'
            '  position: relative;\n'
            '  margin-block-start: var(--deco-headroom, 2.8rem);\n'
            '  --dlb-a: %ACCENT%;\n'
            '  --dlb-b: var(--deco-accent-2, color-mix(in srgb, %ACCENT% 58%, currentColor));\n'
            '  --dlb-c: color-mix(in srgb, %ACCENT% 52%, %PAPER%);\n'
            '  --dlb-flip: 1;\n'
            '}\n'
            '%SEL%:dir(rtl) {\n'
            '  --dlb-flip: -1;\n'
            '}\n'
            '@supports (color: color(from currentColor srgb g b r)) {\n'
            '  %SEL% {\n'
            '    --dlb-b: var(--deco-accent-2, color-mix(in srgb, color(from %ACCENT% srgb g b r) 70%, %ACCENT%));\n'
            '    --dlb-c: color-mix(in srgb, color(from %ACCENT% srgb b r g) 70%, %ACCENT%);\n'
            '  }\n'
            '}\n'
            '%SEL%::before,\n'
            '%SEL%::after {\n'
            '  content: "";\n'
            '  position: absolute;\n'
            '  inset-block-start: -2.6rem;\n'
            '  inset-inline-end: 1rem;\n'
            '  inline-size: 3rem;\n'
            '  aspect-ratio: 80 / 96;\n'
            '  pointer-events: none;\n'
            '  mask-repeat: no-repeat;\n'
            '  mask-size: contain;\n'
            '  transform: scaleX(var(--dlb-flip, 1));\n'
            '  transform-origin: 50% 9%;\n'
            '  transition: rotate .55s cubic-bezier(.3, 1.9, .5, 1);\n'
            '  animation: deco-rosette-pop 1.2s cubic-bezier(.3, 1.5, .5, 1) 1 backwards;\n'
            '}\n'
            '%SEL%::before {\n'
            '  background: var(--dlb-b);\n'
            '  mask-image: url("data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 80 96\'%3E%3Cpath stroke=\'black\' stroke-width=\'2\' stroke-linejoin=\'round\' d=\'M40 3L44.1 8.1L49.6 4.5L51.9 10.7L58.2 8.9L58.5 15.5L65.1 15.8L63.3 22.1L69.5 24.4L65.9 29.9L71 34L65.9 38.1L69.5 43.6L63.3 45.9L65.1 52.2L58.5 52.5L58.2 59.1L51.9 57.3L49.6 63.5L44.1 59.9L40 65L35.9 59.9L30.4 63.5L28.1 57.3L21.8 59.1L21.5 52.5L14.9 52.2L16.7 45.9L10.5 43.6L14.1 38.1L9 34L14.1 29.9L10.5 24.4L16.7 22.1L14.9 15.8L21.5 15.5L21.8 8.9L28.1 10.7L30.4 4.5L35.9 8.1Z\'/%3E%3Cpath stroke=\'black\' stroke-width=\'1.6\' stroke-linejoin=\'round\' d=\'M27 54L45 60L37 95L29 87L20 93ZM53 54L35 60L43 95L51 87L60 93Z\'/%3E%3C/svg%3E");\n'
            '  animation-delay: .08s;\n'
            '}\n'
            '%SEL%::after {\n'
            '  background: var(--dlb-a);\n'
            '  mask-image: url("data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 80 96\'%3E%3Cpath fill-rule=\'evenodd\' d=\'M18.4 34a21.6 21.6 0 1 0 43.2 0a21.6 21.6 0 1 0 -43.2 0ZM22.6 34a17.4 17.4 0 1 0 34.8 0a17.4 17.4 0 1 0 -34.8 0ZM24.1 34a15.9 15.9 0 1 0 31.8 0a15.9 15.9 0 1 0 -31.8 0ZM40 23.8L42.5 30.5L49.7 30.8L44.1 35.3L46 42.3L40 38.3L34 42.3L35.9 35.3L30.3 30.8L37.5 30.5Z\'/%3E%3C/svg%3E");\n'
            '}\n'
            '%SEL%:is(:hover, :focus-within)::before {\n'
            '  rotate: calc(var(--dlb-flip, 1) * -7deg);\n'
            '}\n'
            '%SEL%:is(:hover, :focus-within)::after {\n'
            '  rotate: calc(var(--dlb-flip, 1) * -5deg);\n'
            '}\n'
            '@keyframes deco-rosette-pop {\n'
            '  from { scale: .4; rotate: -24deg; opacity: 0; }\n'
            '  45% { scale: 1.12; opacity: 1; }\n'
            '  70% { rotate: 6deg; }\n'
            '}\n'
            '@media (prefers-reduced-motion: reduce) {\n'
            '  %SEL%::before,\n'
            '  %SEL%::after { animation: none; transition: none; }\n'
            '  %SEL%:is(:hover, :focus-within)::before,\n'
            '  %SEL%:is(:hover, :focus-within)::after { rotate: none; }\n'
            '}'
        ),
        uses=('::before', '::after'),
        targets=('card',),
        motion=True,
    ),
    Decoration(
        id='floating-hearts',
        family='delights',
        kind='celebration',
        name='Floating hearts',
        description=(
            "Three little hearts nestle on the top edge of a button, like a favourite tag. On hover "
            "or keyboard focus they drift upward, tilting and fading, and come back when the pointer "
            "leaves. Reserves 2.4rem of headroom above the button (the --deco-headroom token sets "
            "it); the button must not clip its overflow. The hearts drift up through that space and "
            "fade."
        ),
        css=(
            '%SEL% {\n'
            '  position: relative;\n'
            '  margin-block-start: var(--deco-headroom, 2.4rem);\n'
            '  --dlb-a: %ACCENT%;\n'
            '  --dlb-b: var(--deco-accent-2, color-mix(in srgb, %ACCENT% 58%, currentColor));\n'
            '  --dlb-c: color-mix(in srgb, %ACCENT% 52%, %PAPER%);\n'
            '}\n'
            '@supports (color: color(from currentColor srgb g b r)) {\n'
            '  %SEL% {\n'
            '    --dlb-b: var(--deco-accent-2, color-mix(in srgb, color(from %ACCENT% srgb g b r) 70%, %ACCENT%));\n'
            '    --dlb-c: color-mix(in srgb, color(from %ACCENT% srgb b r g) 70%, %ACCENT%);\n'
            '  }\n'
            '}\n'
            '%SEL%::before,\n'
            '%SEL%::after {\n'
            '  content: "";\n'
            '  position: absolute;\n'
            '  inset-block-end: calc(100% - .45rem);\n'
            '  pointer-events: none;\n'
            '  mask-repeat: no-repeat;\n'
            '  mask-size: contain;\n'
            '  animation: deco-hearts-in .6s cubic-bezier(.3, 1.6, .5, 1) 1 backwards;\n'
            '}\n'
            '%SEL%::before {\n'
            '  inset-inline-end: -.2rem;\n'
            '  inline-size: 3.1rem;\n'
            '  aspect-ratio: 60 / 40;\n'
            '  background: linear-gradient(90deg, var(--dlb-a) 0 46%, var(--dlb-b) 46%);\n'
            '  mask-image: url("data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 60 40\'%3E%3Cpath transform=\'translate(15 27) rotate(-14) scale(8.5)\' d=\'M0 .9C-.5 .5-1.05 .15-1.05-.38C-1.05-.78-.75-1-.45-1C-.2-1-.05-.85 0-.7C.05-.85.2-1 .45-1C.75-1 1.05-.78 1.05-.38C1.05 .15 .5 .5 0 .9Z\'/%3E%3Cpath transform=\'translate(38 16) rotate(10) scale(11)\' d=\'M0 .9C-.5 .5-1.05 .15-1.05-.38C-1.05-.78-.75-1-.45-1C-.2-1-.05-.85 0-.7C.05-.85.2-1 .45-1C.75-1 1.05-.78 1.05-.38C1.05 .15 .5 .5 0 .9Z\'/%3E%3C/svg%3E");\n'
            '}\n'
            '%SEL%::after {\n'
            '  inset-inline-start: .15rem;\n'
            '  inline-size: 1.55rem;\n'
            '  aspect-ratio: 1;\n'
            '  background: var(--dlb-c);\n'
            '  mask-image: url("data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 30 30\'%3E%3Cpath transform=\'translate(15 15) rotate(-8) scale(11)\' d=\'M0 .9C-.5 .5-1.05 .15-1.05-.38C-1.05-.78-.75-1-.45-1C-.2-1-.05-.85 0-.7C.05-.85.2-1 .45-1C.75-1 1.05-.78 1.05-.38C1.05 .15 .5 .5 0 .9Z\'/%3E%3C/svg%3E");\n'
            '  animation-delay: .12s;\n'
            '}\n'
            '%SEL%:is(:hover, :focus-visible)::before {\n'
            '  animation: deco-hearts-rise 1.5s ease-out 1 forwards;\n'
            '}\n'
            '%SEL%:is(:hover, :focus-visible)::after {\n'
            '  animation: deco-hearts-rise 1.3s ease-out .12s 1 forwards;\n'
            '}\n'
            '@keyframes deco-hearts-in {\n'
            '  from { translate: 0 .5rem; scale: .4; opacity: 0; }\n'
            '}\n'
            '@keyframes deco-hearts-rise {\n'
            '  0% { translate: 0 0; scale: 1; opacity: 1; }\n'
            '  16% { translate: .05rem -.3rem; scale: 1.2; }\n'
            '  100% { translate: .4rem -1.2rem; scale: .85; rotate: 14deg; opacity: 0; }\n'
            '}\n'
            '@media (prefers-reduced-motion: reduce) {\n'
            '  %SEL%::before,\n'
            '  %SEL%::after,\n'
            '  %SEL%:is(:hover, :focus-visible)::before,\n'
            '  %SEL%:is(:hover, :focus-visible)::after { animation: none; }\n'
            '}'
        ),
        uses=('::before', '::after'),
        targets=('button',),
        motion=True,
    ),
    Decoration(
        id='star-rain',
        family='delights',
        kind='celebration',
        name='Star rain',
        description='A gentle rain of tiny stars, rings and dots falls in two layers at different slow speeds behind the content of a hero, fading in and out at its top and bottom. Best on dark heroes. Reduced motion freezes the rain as a starry scatter.',
        css=(
            '%SEL% {\n'
            '  position: relative;\n'
            '  isolation: isolate;\n'
            '  --dlb-a: %ACCENT%;\n'
            '  --dlb-b: var(--deco-accent-2, color-mix(in srgb, %ACCENT% 58%, currentColor));\n'
            '  --dlb-c: color-mix(in srgb, %ACCENT% 52%, %PAPER%);\n'
            '}\n'
            '@supports (color: color(from currentColor srgb g b r)) {\n'
            '  %SEL% {\n'
            '    --dlb-b: var(--deco-accent-2, color-mix(in srgb, color(from %ACCENT% srgb g b r) 70%, %ACCENT%));\n'
            '    --dlb-c: color-mix(in srgb, color(from %ACCENT% srgb b r g) 70%, %ACCENT%);\n'
            '  }\n'
            '}\n'
            '%SEL%::before,\n'
            '%SEL%::after {\n'
            '  content: "";\n'
            '  position: absolute;\n'
            '  inset: 0;\n'
            '  z-index: -1;\n'
            '  background: linear-gradient(90deg, var(--dlb-c) 0% 14%, var(--dlb-a) 14% 26%, var(--dlb-b) 26% 39%, var(--dlb-c) 39% 50%, var(--dlb-a) 50% 64%, var(--dlb-b) 64% 76%, var(--dlb-c) 76% 88%, var(--dlb-a) 88% 100%);\n'
            '  mask-image: url("data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 240 240\'%3E%3Cpath d=\'M145.6 161.6C146.4 167.3 148.5 169.4 154.2 170.3C148.5 171.2 146.4 173.2 145.6 179C144.7 173.2 142.6 171.2 136.9 170.3C142.6 169.4 144.7 167.3 145.6 161.6Z\'/%3E%3Ccircle cx=\'22\' cy=\'112.8\' r=\'6\'/%3E%3Cpath d=\'M203.4 31.9C204.1 37 206 38.8 211 39.5C206 40.3 204.1 42.1 203.4 47.1C202.6 42.1 200.8 40.3 195.8 39.5C200.8 38.8 202.6 37 203.4 31.9Z\'/%3E%3Cpath d=\'M74.1 198C75 203.7 77 205.7 82.7 206.6C77 207.5 75 209.5 74.1 215.2C73.3 209.5 71.2 207.5 65.6 206.6C71.2 205.7 73.3 203.7 74.1 198Z\'/%3E%3Ccircle cx=\'59.6\' cy=\'60.8\' r=\'6.1\'/%3E%3Cpath d=\'M186.3 108.9C187 113.6 188.7 115.3 193.3 116C188.7 116.7 187 118.4 186.3 123.1C185.5 118.4 183.8 116.7 179.2 116C183.8 115.3 185.5 113.6 186.3 108.9Z\'/%3E%3Ccircle cx=\'209.4\' cy=\'211.9\' r=\'4.7\'/%3E%3Cpath d=\'M129.4 73.9C130.1 78.6 131.8 80.3 136.5 81C131.8 81.7 130.1 83.4 129.4 88.1C128.7 83.4 127 81.7 122.3 81C127 80.3 128.7 78.6 129.4 73.9Z\'/%3E%3C/svg%3E"), linear-gradient(to bottom, transparent, currentColor 24%, currentColor 76%, transparent);\n'
            '  mask-size: 240px 240px, 100% 100%;\n'
            '  mask-repeat: repeat, no-repeat;\n'
            '  mask-composite: intersect;\n'
            '  opacity: .7;\n'
            '  pointer-events: none;\n'
            '  animation: deco-star-rain-a 24s linear infinite;\n'
            '}\n'
            '%SEL%::after {\n'
            '  mask-image: url("data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 180 180\'%3E%3Ccircle cx=\'93.5\' cy=\'139.1\' r=\'3.5\'/%3E%3Cpath d=\'M115.8 24.3C116.2 26.5 117 27.3 119.2 27.6C117 28 116.2 28.8 115.8 31C115.5 28.8 114.7 28 112.5 27.6C114.7 27.3 115.5 26.5 115.8 24.3Z\'/%3E%3Ccircle cx=\'145.4\' cy=\'161.2\' r=\'2.7\'/%3E%3Ccircle cx=\'20\' cy=\'140\' r=\'3.4\'/%3E%3Ccircle cx=\'122.9\' cy=\'99.4\' r=\'3.5\'/%3E%3Cpath d=\'M12.9 66.1C13.2 68.4 14 69.2 16.3 69.6C14 69.9 13.2 70.7 12.9 73C12.5 70.7 11.7 69.9 9.4 69.6C11.7 69.2 12.5 68.4 12.9 66.1Z\'/%3E%3Ccircle cx=\'156.6\' cy=\'61\' r=\'2.6\'/%3E%3Ccircle cx=\'65.7\' cy=\'84.7\' r=\'2.6\'/%3E%3Ccircle cx=\'50.2\' cy=\'34.1\' r=\'2.3\'/%3E%3C/svg%3E"), linear-gradient(to bottom, transparent, currentColor 24%, currentColor 76%, transparent);\n'
            '  mask-size: 180px 180px, 100% 100%;\n'
            '  opacity: .5;\n'
            '  animation-name: deco-star-rain-b;\n'
            '  animation-duration: 32s;\n'
            '}\n'
            '@keyframes deco-star-rain-a {\n'
            '  from { mask-position: 0 0, 0 0; }\n'
            '  to { mask-position: 0 240px, 0 0; }\n'
            '}\n'
            '@keyframes deco-star-rain-b {\n'
            '  from { mask-position: 0 0, 0 0; }\n'
            '  to { mask-position: 0 180px, 0 0; }\n'
            '}\n'
            '@media (prefers-reduced-motion: reduce) {\n'
            '  %SEL%::before,\n'
            '  %SEL%::after { animation: none; }\n'
            '}'
        ),
        uses=('::before', '::after'),
        targets=('hero', 'page', 'section'),
        motion=True,
    ),
    Decoration(
        id='bunting-flags',
        family='delights',
        kind='celebration',
        name='Bunting flags',
        description=(
            "A string of rounded pennants in three related hues, swagged just above the top edge of a "
            "footer or section. When the pointer enters or focus moves inside, the flags flutter "
            "once, hinged at the string. Reserves 1.9rem of headroom above the block (the "
            "--deco-headroom token sets it); the block must not clip its overflow."
        ),
        css=(
            '%SEL% {\n'
            '  position: relative;\n'
            '  margin-block-start: var(--deco-headroom, 1.9rem);\n'
            '  --dlb-a: %ACCENT%;\n'
            '  --dlb-b: var(--deco-accent-2, color-mix(in srgb, %ACCENT% 58%, currentColor));\n'
            '  --dlb-c: color-mix(in srgb, %ACCENT% 52%, %PAPER%);\n'
            '}\n'
            '@supports (color: color(from currentColor srgb g b r)) {\n'
            '  %SEL% {\n'
            '    --dlb-b: var(--deco-accent-2, color-mix(in srgb, color(from %ACCENT% srgb g b r) 70%, %ACCENT%));\n'
            '    --dlb-c: color-mix(in srgb, color(from %ACCENT% srgb b r g) 70%, %ACCENT%);\n'
            '  }\n'
            '}\n'
            '%SEL%::before,\n'
            '%SEL%::after {\n'
            '  content: "";\n'
            '  position: absolute;\n'
            '  inset-block-end: calc(100% - .2rem);\n'
            '  inset-inline: 0;\n'
            '  block-size: 1.75rem;\n'
            '  pointer-events: none;\n'
            '  mask-repeat: repeat-x;\n'
            '  mask-size: 108px 28px;\n'
            '  mask-position: 0 0;\n'
            '  transform-origin: 50% 0;\n'
            '}\n'
            '%SEL%::before {\n'
            '  background: linear-gradient(90deg, var(--dlb-a) 0% 20%, var(--dlb-c) 20% 40%, var(--dlb-b) 40% 60%, var(--dlb-a) 60% 80%, var(--dlb-c) 80% 100%);\n'
            '  background-size: 108px 100%;\n'
            '  background-repeat: repeat-x;\n'
            '  mask-image: url("data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 168 44\'%3E%3Cpath stroke=\'black\' stroke-width=\'3\' stroke-linejoin=\'round\' d=\'M5.8 6.2L27.8 6.2L17.8 32.2Z\'/%3E%3Cpath stroke=\'black\' stroke-width=\'3\' stroke-linejoin=\'round\' d=\'M39.4 10.6L61.4 10.6L51.4 36.6Z\'/%3E%3Cpath stroke=\'black\' stroke-width=\'3\' stroke-linejoin=\'round\' d=\'M73 12L95 12L85 38Z\'/%3E%3Cpath stroke=\'black\' stroke-width=\'3\' stroke-linejoin=\'round\' d=\'M106.6 10.6L128.6 10.6L118.6 36.6Z\'/%3E%3Cpath stroke=\'black\' stroke-width=\'3\' stroke-linejoin=\'round\' d=\'M140.2 6.2L162.2 6.2L152.2 32.2Z\'/%3E%3C/svg%3E");\n'
            '}\n'
            '%SEL%::after {\n'
            '  background: color-mix(in srgb, currentColor 55%, transparent);\n'
            '  mask-image: url("data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 168 44\'%3E%3Cpath fill=\'none\' stroke=\'black\' stroke-width=\'2\' stroke-linecap=\'round\' d=\'M-2 3.6Q84 22.4 170 3.6\'/%3E%3C/svg%3E");\n'
            '}\n'
            '%SEL%:is(:hover, :focus-within)::before {\n'
            '  animation: deco-bunting-flutter 1.3s ease-in-out 1;\n'
            '}\n'
            '@keyframes deco-bunting-flutter {\n'
            '  0%, 100% { transform: skewX(0) scaleY(1); }\n'
            '  20% { transform: skewX(4deg) scaleY(1.05); }\n'
            '  45% { transform: skewX(-3.5deg) scaleY(.96); }\n'
            '  70% { transform: skewX(2deg) scaleY(1.02); }\n'
            '}\n'
            '@media (prefers-reduced-motion: reduce) {\n'
            '  %SEL%:is(:hover, :focus-within)::before { animation: none; }\n'
            '}'
        ),
        uses=('::before', '::after'),
        targets=('footer', 'section', 'hero'),
        motion=True,
    ),
    Decoration(
        id='cake-candles',
        family='delights',
        kind='celebration',
        name='Cake and candles',
        description=(
            "A little two-tier cake with three candles stands on the top edge of a card, for "
            "birthdays and anniversaries. The flames sway and flicker very slowly. Reserves 3.3rem of "
            "headroom above the card (the --deco-headroom token sets it); the card must not clip its "
            "overflow."
        ),
        css=(
            '%SEL% {\n'
            '  position: relative;\n'
            '  margin-block-start: var(--deco-headroom, 3.3rem);\n'
            '  --dlb-a: %ACCENT%;\n'
            '  --dlb-b: var(--deco-accent-2, color-mix(in srgb, %ACCENT% 58%, currentColor));\n'
            '  --dlb-c: color-mix(in srgb, %ACCENT% 52%, %PAPER%);\n'
            '}\n'
            '@supports (color: color(from currentColor srgb g b r)) {\n'
            '  %SEL% {\n'
            '    --dlb-b: var(--deco-accent-2, color-mix(in srgb, color(from %ACCENT% srgb g b r) 70%, %ACCENT%));\n'
            '    --dlb-c: color-mix(in srgb, color(from %ACCENT% srgb b r g) 70%, %ACCENT%);\n'
            '  }\n'
            '}\n'
            '%SEL%::before,\n'
            '%SEL%::after {\n'
            '  content: "";\n'
            '  position: absolute;\n'
            '  inset-inline-start: 1.25rem;\n'
            '  inset-block-end: calc(100% - .3rem);\n'
            '  inline-size: 3rem;\n'
            '  aspect-ratio: 80 / 92;\n'
            '  pointer-events: none;\n'
            '  mask-repeat: no-repeat;\n'
            '  mask-size: contain;\n'
            '}\n'
            '%SEL%::before {\n'
            '  background: linear-gradient(to bottom, var(--dlb-c) 0 44%, var(--dlb-b) 44% 62%, var(--dlb-a) 62%);\n'
            '  mask-image: url("data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 80 92\'%3E%3Cpath fill-rule=\'evenodd\' d=\'M8 64Q8 58 14 58H20V46Q20 40 26 40H54Q60 40 60 46V58H66Q72 58 72 64V84Q72 90 66 90H14Q8 90 8 84ZM14 69L15.5 70.6L17 70.6L18.5 69L20 67.4L21.5 67.4L23 69L24.5 70.6L26 70.6L27.5 69L29 67.4L30.5 67.4L32 69L33.5 70.6L35 70.6L36.5 69L38 67.4L39.5 67.4L41 69L42.5 70.6L44 70.6L45.5 69L47 67.4L48.5 67.4L50 69L51.5 70.6L53 70.6L54.5 69L56 67.4L57.5 67.4L59 69L60.5 70.6L62 70.6L63.5 69L65 67.4L66.5 67.4L68 69L68 71.8L66.5 70.2L65 70.2L63.5 71.8L62 73.4L60.5 73.4L59 71.8L57.5 70.2L56 70.2L54.5 71.8L53 73.4L51.5 73.4L50 71.8L48.5 70.2L47 70.2L45.5 71.8L44 73.4L42.5 73.4L41 71.8L39.5 70.2L38 70.2L36.5 71.8L35 73.4L33.5 73.4L32 71.8L30.5 70.2L29 70.2L27.5 71.8L26 73.4L24.5 73.4L23 71.8L21.5 70.2L20 70.2L18.5 71.8L17 73.4L15.5 73.4L14 71.8ZM29.5 50a1.5 1.5 0 1 0 3 0a1.5 1.5 0 1 0 -3 0ZM38.5 53a1.5 1.5 0 1 0 3 0a1.5 1.5 0 1 0 -3 0ZM47.5 50a1.5 1.5 0 1 0 3 0a1.5 1.5 0 1 0 -3 0Z\'/%3E%3Crect x=\'26.2\' y=\'24\' width=\'4.6\' height=\'17\' rx=\'1.6\'/%3E%3Crect x=\'37.8\' y=\'24\' width=\'4.6\' height=\'17\' rx=\'1.6\'/%3E%3Crect x=\'49.4\' y=\'24\' width=\'4.6\' height=\'17\' rx=\'1.6\'/%3E%3C/svg%3E");\n'
            '}\n'
            '%SEL%::after {\n'
            '  background: var(--dlb-a);\n'
            '  mask-image: url("data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 80 92\'%3E%3Cpath fill-rule=\'evenodd\' d=\'M28.5 9C33.1 15 33.3 20.5 28.5 22C23.7 20.5 23.9 15 28.5 9ZM28.5 15.6C30.4 18 30.4 19.6 28.5 20.4C26.6 19.6 26.6 18 28.5 15.6ZM40.1 5.5C44.7 11.5 44.9 17 40.1 18.5C35.3 17 35.5 11.5 40.1 5.5ZM40.1 12.1C42 14.5 42 16.1 40.1 16.9C38.2 16.1 38.2 14.5 40.1 12.1ZM51.7 9C56.3 15 56.5 20.5 51.7 22C46.9 20.5 47.1 15 51.7 9ZM51.7 15.6C53.6 18 53.6 19.6 51.7 20.4C49.8 19.6 49.8 18 51.7 15.6Z\'/%3E%3C/svg%3E");\n'
            '  transform-origin: 50% 82%;\n'
            '  animation: deco-cake-flicker 2.6s ease-in-out infinite alternate;\n'
            '}\n'
            '@keyframes deco-cake-flicker {\n'
            '  from { scale: 1 .94; rotate: -2.5deg; }\n'
            '  to { scale: 1.04 1.1; rotate: 2.5deg; }\n'
            '}\n'
            '@media (prefers-reduced-motion: reduce) {\n'
            '  %SEL%::after { animation: none; }\n'
            '}'
        ),
        uses=('::before', '::after'),
        targets=('card',),
        motion=True,
    ),
    Decoration(
        id='gift-bow',
        family='delights',
        kind='celebration',
        name='Gift bow',
        description=(
            "A ribbon bow with two tails sits on the top edge of a card, as if the card were a "
            "present. On hover or focus it tips and settles with a springy wobble. Reserves 2.2rem of "
            "headroom above the card (the --deco-headroom token sets it); the card must not clip its "
            "overflow."
        ),
        css=(
            '%SEL% {\n'
            '  position: relative;\n'
            '  margin-block-start: var(--deco-headroom, 2.2rem);\n'
            '  --dlb-a: %ACCENT%;\n'
            '  --dlb-b: var(--deco-accent-2, color-mix(in srgb, %ACCENT% 58%, currentColor));\n'
            '  --dlb-c: color-mix(in srgb, %ACCENT% 52%, %PAPER%);\n'
            '}\n'
            '@supports (color: color(from currentColor srgb g b r)) {\n'
            '  %SEL% {\n'
            '    --dlb-b: var(--deco-accent-2, color-mix(in srgb, color(from %ACCENT% srgb g b r) 70%, %ACCENT%));\n'
            '    --dlb-c: color-mix(in srgb, color(from %ACCENT% srgb b r g) 70%, %ACCENT%);\n'
            '  }\n'
            '}\n'
            '%SEL%::before,\n'
            '%SEL%::after {\n'
            '  content: "";\n'
            '  position: absolute;\n'
            '  inset-inline: 0;\n'
            '  inset-block-end: calc(100% - .5rem);\n'
            '  inline-size: 4.2rem;\n'
            '  aspect-ratio: 100 / 56;\n'
            '  margin-inline: auto;\n'
            '  pointer-events: none;\n'
            '  mask-repeat: no-repeat;\n'
            '  mask-size: contain;\n'
            '  transform-origin: 50% 85%;\n'
            '  transition: rotate .6s cubic-bezier(.3, 2, .5, 1), scale .6s cubic-bezier(.3, 2, .5, 1);\n'
            '}\n'
            '%SEL%::before {\n'
            '  background: var(--dlb-a);\n'
            '  mask-image: url("data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 100 56\'%3E%3Cpath fill-rule=\'evenodd\' stroke=\'black\' stroke-width=\'1.6\' stroke-linejoin=\'round\' d=\'M50 36C34 6 5 8 9 28C12 45 38 44 50 38ZM45 36C36 17 19 18 20 28C21 38 36 39 45 37Z\'/%3E%3Cpath fill-rule=\'evenodd\' stroke=\'black\' stroke-width=\'1.6\' stroke-linejoin=\'round\' d=\'M50 36C66 6 95 8 91 28C88 45 62 44 50 38ZM55 36C64 17 81 18 80 28C79 38 64 39 55 37Z\'/%3E%3Cpath stroke=\'black\' stroke-width=\'1.4\' stroke-linejoin=\'round\' d=\'M46 40L33 54L42 55L50 46ZM54 40L67 54L58 55L50 46Z\'/%3E%3C/svg%3E");\n'
            '}\n'
            '%SEL%::after {\n'
            '  background: var(--dlb-b);\n'
            '  mask-image: url("data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 100 56\'%3E%3Crect x=\'42.5\' y=\'29\' width=\'15\' height=\'17\' rx=\'5.5\'/%3E%3C/svg%3E");\n'
            '}\n'
            '%SEL%:is(:hover, :focus-within)::before,\n'
            '%SEL%:is(:hover, :focus-within)::after {\n'
            '  rotate: -6deg;\n'
            '  scale: 1.07;\n'
            '}\n'
            '@media (prefers-reduced-motion: reduce) {\n'
            '  %SEL%::before,\n'
            '  %SEL%::after { transition: none; }\n'
            '  %SEL%:is(:hover, :focus-within)::before,\n'
            '  %SEL%:is(:hover, :focus-within)::after { rotate: none; scale: none; }\n'
            '}'
        ),
        uses=('::before', '::after'),
        targets=('card', 'figure'),
        motion=True,
    ),
    Decoration(
        id='shooting-star',
        family='delights',
        kind='celebration',
        name='Shooting star',
        description='A four-point star with a fading tail streaks across the top corner of a hero once when the page loads, slows and parks there, then three stardust sparkles pop in behind it. The target clips what leaves its sides, so the flight does not widen the page; it stops clipping while something in it shows a focus ring. Reduced motion shows the parked star and its dust.',
        css=(
            '%SEL% {\n'
            '  position: relative;\n'
            '  isolation: isolate;\n'
            '  --dlb-a: %ACCENT%;\n'
            '  --dlb-b: var(--deco-accent-2, color-mix(in srgb, %ACCENT% 58%, currentColor));\n'
            '  --dlb-c: color-mix(in srgb, %ACCENT% 52%, %PAPER%);\n'
            '  --dlb-flip: 1;\n'
            '}\n'
            '%SEL%:not(:has(:focus-visible)) { overflow-x: clip; }\n'
            '%SEL%:dir(rtl) {\n'
            '  --dlb-flip: -1;\n'
            '}\n'
            '@supports (color: color(from currentColor srgb g b r)) {\n'
            '  %SEL% {\n'
            '    --dlb-b: var(--deco-accent-2, color-mix(in srgb, color(from %ACCENT% srgb g b r) 70%, %ACCENT%));\n'
            '    --dlb-c: color-mix(in srgb, color(from %ACCENT% srgb b r g) 70%, %ACCENT%);\n'
            '  }\n'
            '}\n'
            '%SEL%::before,\n'
            '%SEL%::after {\n'
            '  content: "";\n'
            '  position: absolute;\n'
            '  inset-block-start: .5rem;\n'
            '  inset-inline-end: 1.5rem;\n'
            '  z-index: -1;\n'
            '  inline-size: 6.4rem;\n'
            '  aspect-ratio: 120 / 64;\n'
            '  pointer-events: none;\n'
            '  mask-repeat: no-repeat;\n'
            '  mask-size: contain;\n'
            '  transform: scaleX(var(--dlb-flip, 1));\n'
            '}\n'
            '%SEL%::before {\n'
            '  background: linear-gradient(90deg, var(--dlb-a), var(--dlb-b));\n'
            '  mask-image: url("data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 120 64\'%3E%3Cdefs%3E%3ClinearGradient id=\'t\' gradientUnits=\'userSpaceOnUse\' x1=\'22\' y1=\'44\' x2=\'118\' y2=\'6\'%3E%3Cstop offset=\'0\'/%3E%3Cstop offset=\'1\' stop-opacity=\'0\'/%3E%3C/linearGradient%3E%3C/defs%3E%3Cpath fill=\'url(%23t)\' d=\'M22 40.5L118 6L24 48Z\'/%3E%3Cpath fill=\'url(%23t)\' fill-opacity=\'.55\' d=\'M22 47.5L100 26L22 51Z\'/%3E%3Cpath d=\'M20 28C22.1 38.2 25.8 41.9 36 44C25.8 46.1 22.1 49.8 20 60C17.9 49.8 14.2 46.1 4 44C14.2 41.9 17.9 38.2 20 28Z\'/%3E%3C/svg%3E");\n'
            '  transform-origin: 17% 69%;\n'
            '  transform: translateX(calc((1 - var(--dlb-flip, 1)) * 33%)) scaleX(var(--dlb-flip, 1));\n'
            '  opacity: .9;\n'
            '  animation: deco-star-streak 1.35s cubic-bezier(.1, .75, .25, 1) .12s 1 backwards;\n'
            '}\n'
            '%SEL%::after {\n'
            '  background: var(--dlb-c);\n'
            '  mask-image: url("data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 120 64\'%3E%3Cpath d=\'M60 48.5C60.5 51.5 61.5 52.5 64.5 53C61.5 53.5 60.5 54.5 60 57.5C59.5 54.5 58.5 53.5 55.5 53C58.5 52.5 59.5 51.5 60 48.5Z\'/%3E%3Cpath d=\'M84 39.6C84.3 41.8 85.2 42.7 87.4 43C85.2 43.3 84.3 44.2 84 46.4C83.7 44.2 82.8 43.3 80.6 43C82.8 42.7 83.7 41.8 84 39.6Z\'/%3E%3Cpath d=\'M46 20.2C46.4 22.7 47.3 23.6 49.8 24C47.3 24.4 46.4 25.3 46 27.8C45.6 25.3 44.7 24.4 42.2 24C44.7 23.6 45.6 22.7 46 20.2Z\'/%3E%3Ccircle cx=\'100\' cy=\'54\' r=\'1.8\'/%3E%3Ccircle cx=\'70\' cy=\'30\' r=\'1.4\'/%3E%3C/svg%3E");\n'
            '  opacity: .9;\n'
            '  animation: deco-star-dust .65s ease-out .9s 1 backwards;\n'
            '}\n'
            '@keyframes deco-star-streak {\n'
            '  from { translate: calc(var(--dlb-flip, 1) * 15rem) -5rem; scale: 1.6 1; opacity: 0; }\n'
            '  18% { opacity: 1; }\n'
            '}\n'
            '@keyframes deco-star-dust {\n'
            '  from { scale: .4; opacity: 0; }\n'
            '  60% { scale: 1.15; opacity: 1; }\n'
            '}\n'
            '@media (prefers-reduced-motion: reduce) {\n'
            '  %SEL%::before,\n'
            '  %SEL%::after { animation: none; }\n'
            '}'
        ),
        uses=('::before', '::after'),
        targets=('hero', 'section'),
        motion=True,
    ),
    Decoration(
        id='jelly-press',
        family='delights',
        kind='interaction',
        name='Jelly press',
        description='A button that looks like a gummy sweet, with a glossy highlight along its top and a soft coloured shadow underneath. It wobbles once when the pointer arrives and squashes flat under a press, then springs back past its size and settles. The scale change is small and does not move the layout.',
        css=(
            '%SEL% {\n'
            '  position: relative;\n'
            '  box-shadow: 0 .26rem 0 -.05rem color-mix(in srgb, %ACCENT% 38%, transparent), inset 0 .1em .2em -.05em color-mix(in srgb, currentColor 34%, transparent);\n'
            '  transition: scale .6s cubic-bezier(.3, 2.2, .45, 1), translate .6s cubic-bezier(.3, 2.2, .45, 1), box-shadow .3s ease;\n'
            '}\n'
            '%SEL%::before {\n'
            '  content: "";\n'
            '  position: absolute;\n'
            '  inset-block-start: .22em;\n'
            '  inset-inline: 16%;\n'
            '  block-size: .3em;\n'
            '  border-radius: 999px;\n'
            '  background: color-mix(in srgb, currentColor 30%, transparent);\n'
            '  pointer-events: none;\n'
            '}\n'
            '%SEL%:is(:hover, :focus-visible) {\n'
            '  animation: deco-jelly-wobble .75s ease-out 1;\n'
            '}\n'
            '%SEL%:is(:hover, :focus-visible):active {\n'
            '  animation: none;\n'
            '  scale: 1.07 .88;\n'
            '  translate: 0 .1rem;\n'
            '  box-shadow: 0 .05rem 0 -.05rem color-mix(in srgb, %ACCENT% 38%, transparent), inset 0 .1em .2em -.05em color-mix(in srgb, currentColor 34%, transparent);\n'
            '}\n'
            '@keyframes deco-jelly-wobble {\n'
            '  0%, 100% { scale: 1; }\n'
            '  22% { scale: 1.07 .93; }\n'
            '  45% { scale: .96 1.05; }\n'
            '  68% { scale: 1.02 .99; }\n'
            '}\n'
            '@media (prefers-reduced-motion: reduce) {\n'
            '  %SEL% { transition: none; }\n'
            '  %SEL%:is(:hover, :focus-visible) { animation: none; }\n'
            '  %SEL%:is(:hover, :focus-visible):active { scale: none; translate: none; }\n'
            '}'
        ),
        uses=('::before', 'box-shadow'),
        targets=('button',),
        motion=True,
    ),
    Decoration(
        id='hop-arrow',
        family='delights',
        kind='interaction',
        name='Hop arrow',
        description="A hand-drawn arrow after the label of a call to action, in the label's own colour. On hover or keyboard focus it hops forward in one small bounce, squashes as it lands and stays nudged. It points the way text runs, so it mirrors for right-to-left.",
        css=(
            '%SEL% {\n'
            '  --dlb-flip: 1;\n'
            '}\n'
            '%SEL%:dir(rtl) {\n'
            '  --dlb-flip: -1;\n'
            '}\n'
            '%SEL%::after {\n'
            '  content: "";\n'
            '  display: inline-block;\n'
            '  flex: none;\n'
            '  inline-size: 1.1em;\n'
            '  block-size: .8em;\n'
            '  margin-inline-start: .45em;\n'
            '  vertical-align: -.08em;\n'
            '  background: currentColor;\n'
            '  mask-image: url("data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 28 20\'%3E%3Cg fill=\'none\' stroke=\'black\' stroke-width=\'2.6\' stroke-linecap=\'round\' stroke-linejoin=\'round\'%3E%3Cpath d=\'M2.5 11.2C7.5 8.4 14.5 9.4 23 10.2\'/%3E%3Cpath d=\'M17.4 4.2L24 10.2L17.6 16.4\'/%3E%3C/g%3E%3C/svg%3E");\n'
            '  mask-repeat: no-repeat;\n'
            '  mask-size: contain;\n'
            '  transform: scaleX(var(--dlb-flip, 1));\n'
            '  pointer-events: none;\n'
            '}\n'
            '%SEL%:is(:hover, :focus-visible)::after {\n'
            '  animation: deco-arrow-hop .8s cubic-bezier(.3, .7, .4, 1) 1 forwards;\n'
            '}\n'
            '@keyframes deco-arrow-hop {\n'
            '  0% { translate: 0 0; }\n'
            '  28% { translate: calc(var(--dlb-flip, 1) * .12em) -.45em; rotate: calc(var(--dlb-flip, 1) * -14deg); }\n'
            '  58% { translate: calc(var(--dlb-flip, 1) * .42em) 0; rotate: 0deg; scale: 1.18 .82; }\n'
            '  78% { translate: calc(var(--dlb-flip, 1) * .3em) -.1em; scale: 1; }\n'
            '  100% { translate: calc(var(--dlb-flip, 1) * .3em) 0; }\n'
            '}\n'
            '@media (prefers-reduced-motion: reduce) {\n'
            '  %SEL%:is(:hover, :focus-visible)::after { animation: none; translate: calc(var(--dlb-flip, 1) * .3em) 0; }\n'
            '}'
        ),
        uses=('::after',),
        targets=('button', 'link'),
        motion=True,
    ),
    Decoration(
        id='wiggle-link',
        family='delights',
        kind='interaction',
        name='Wiggle link',
        description='A wavy accent underline under a short link. When the pointer arrives or the link takes keyboard focus the wave ripples along the link twice, like a friendly wave hello, and then rests. For links that stay on one line.',
        css=(
            '%SEL% {\n'
            '  position: relative;\n'
            '  text-decoration: none;\n'
            '}\n'
            '%SEL%::after {\n'
            '  content: "";\n'
            '  position: absolute;\n'
            '  inset-inline: 0;\n'
            '  inset-block-end: -.3em;\n'
            '  block-size: .36em;\n'
            '  background: %ACCENT%;\n'
            '  mask-image: url("data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 12 6\'%3E%3Cpath fill=\'none\' stroke=\'black\' stroke-width=\'1.9\' stroke-linecap=\'round\' d=\'M-6 3Q-3 6 0 3T6 3T12 3T18 3\'/%3E%3C/svg%3E");\n'
            '  mask-repeat: repeat-x;\n'
            '  mask-size: .72em .36em;\n'
            '  mask-position: 0 50%;\n'
            '  pointer-events: none;\n'
            '}\n'
            '%SEL%:is(:hover, :focus-visible)::after {\n'
            '  animation: deco-link-wave .7s linear 2;\n'
            '}\n'
            '@keyframes deco-link-wave {\n'
            '  from { mask-position: 0 50%; }\n'
            '  to { mask-position: .72em 50%; }\n'
            '}\n'
            '@media (prefers-reduced-motion: reduce) {\n'
            '  %SEL%:is(:hover, :focus-visible)::after { animation: none; }\n'
            '}'
        ),
        uses=('::after', 'text-decoration'),
        targets=('link', 'nav'),
        motion=True,
    ),
    Decoration(
        id='tilt-shadow-card',
        family='delights',
        kind='interaction',
        name='Tilt and shadow',
        description="A card with a hard, playful offset shadow like a cut-out sticker. On hover or focus inside it lifts a little, tips by under a degree and its shadow stretches into two stacked layers, with a springy settle. The shadow mirrors for right-to-left. It replaces the card's own box-shadow.",
        css=(
            '%SEL% {\n'
            '  --dlb-flip: 1;\n'
            '  box-shadow: calc(var(--dlb-flip, 1) * .3rem) .3rem 0 -.04rem color-mix(in srgb, %ACCENT% 28%, transparent);\n'
            '  transition: rotate .55s cubic-bezier(.3, 1.9, .5, 1), translate .55s cubic-bezier(.3, 1.9, .5, 1), box-shadow .4s ease;\n'
            '}\n'
            '%SEL%:dir(rtl) {\n'
            '  --dlb-flip: -1;\n'
            '}\n'
            '%SEL%:is(:hover, :focus-within) {\n'
            '  rotate: calc(var(--dlb-flip, 1) * -.8deg);\n'
            '  translate: 0 -.2rem;\n'
            '  box-shadow: calc(var(--dlb-flip, 1) * .5rem) .6rem 0 -.08rem color-mix(in srgb, %ACCENT% 56%, transparent), calc(var(--dlb-flip, 1) * .95rem) 1.1rem 0 -.2rem color-mix(in srgb, %ACCENT% 22%, transparent);\n'
            '}\n'
            '%SEL%:is(:hover, :focus-within):active {\n'
            '  rotate: 0deg;\n'
            '  translate: 0 0;\n'
            '  box-shadow: calc(var(--dlb-flip, 1) * .15rem) .15rem 0 -.04rem color-mix(in srgb, %ACCENT% 40%, transparent);\n'
            '}\n'
            '@media (prefers-reduced-motion: reduce) {\n'
            '  %SEL% { transition: none; }\n'
            '  %SEL%:is(:hover, :focus-within) { rotate: none; translate: none; }\n'
            '}'
        ),
        uses=('box-shadow',),
        targets=('card', 'figure'),
        motion=True,
    ),
    Decoration(
        id='tick-draw-list',
        family='delights',
        kind='interaction',
        name='Self-ticking checklist',
        description='A list that checks itself off. Each item gets a soft box with a hand-drawn tick; when the page loads the boxes pop in one after another and every tick draws itself with a flick. Hovering or focusing an item tips its box. Replaces the bullets of a ul and indents its items; the boxes float beside the first line of each item, so padded items keep them aligned. Browsers without float: inline-start keep their ordinary bullets.',
        css=(
            '@supports (float: inline-start) {\n'
            '%SEL% {\n'
            '  list-style: none;\n'
            '  padding-inline-start: 0;\n'
            '}\n'
            '%SEL% > li {\n'
            '  padding-inline-start: 2.05em;\n'
            '}\n'
            '%SEL% > li::before {\n'
            '  content: "";\n'
            '  float: inline-start;\n'
            '  box-sizing: border-box;\n'
            '  inline-size: 1.32em;\n'
            '  block-size: 1.32em;\n'
            '  margin-block-start: .12em;\n'
            '  margin-inline: -2.05em .73em;\n'
            '  background: %ACCENT%;\n'
            '  mask-image: url("data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 20 20\'%3E%3Crect x=\'2.6\' y=\'2.6\' width=\'14.8\' height=\'14.8\' rx=\'4\' fill-opacity=\'.14\'/%3E%3Cpath fill-rule=\'evenodd\' d=\'M6.5 1h7A5.5 5.5 0 0 1 19 6.5v7a5.5 5.5 0 0 1-5.5 5.5h-7A5.5 5.5 0 0 1 1 13.5v-7A5.5 5.5 0 0 1 6.5 1ZM6.9 2.7A4.2 4.2 0 0 0 2.7 6.9v6.2a4.2 4.2 0 0 0 4.2 4.2h6.2a4.2 4.2 0 0 0 4.2-4.2V6.9a4.2 4.2 0 0 0-4.2-4.2Z\'/%3E%3C/svg%3E"), url("data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 20 20\'%3E%3Cpath fill=\'none\' stroke=\'black\' stroke-width=\'3\' stroke-linecap=\'round\' stroke-linejoin=\'round\' d=\'M4.4 10.6C6.2 11.8 7.7 13.4 8.7 15.2C10.6 11.4 13.2 7.8 16.2 5\'/%3E%3C/svg%3E"), linear-gradient(currentColor, currentColor);\n'
            '  mask-size: 100% 100%, 100% 100%, 100% 100%;\n'
            '  mask-repeat: no-repeat;\n'
            '  mask-composite: add, intersect, add;\n'
            '  pointer-events: none;\n'
            '  transition: scale .45s cubic-bezier(.3, 1.9, .5, 1), rotate .45s cubic-bezier(.3, 1.9, .5, 1);\n'
            '  animation: deco-tick-box .5s cubic-bezier(.3, 1.8, .5, 1) 1 backwards, deco-tick-draw .42s ease-out .12s 1 backwards;\n'
            '}\n'
            '%SEL% > li:nth-child(2)::before { animation-delay: 0.2s, 0.32s; }\n'
            '%SEL% > li:nth-child(3)::before { animation-delay: 0.4s, 0.52s; }\n'
            '%SEL% > li:nth-child(4)::before { animation-delay: 0.6s, 0.72s; }\n'
            '%SEL% > li:nth-child(5)::before { animation-delay: 0.8s, 0.92s; }\n'
            '%SEL% > li:nth-child(6)::before { animation-delay: 1.0s, 1.12s; }\n'
            '%SEL% > li:nth-child(n + 7)::before { animation-delay: 1s, 1.12s; }\n'
            '%SEL% > li:is(:hover, :focus-within)::before {\n'
            '  scale: 1.16;\n'
            '  rotate: -7deg;\n'
            '}\n'
            '}\n'
            '@keyframes deco-tick-box {\n'
            '  from { scale: .3; opacity: 0; }\n'
            '  60% { scale: 1.15; opacity: 1; }\n'
            '}\n'
            '@keyframes deco-tick-draw {\n'
            '  from { mask-size: 100% 100%, 100% 100%, 0% 100%; }\n'
            '}\n'
            '@media (prefers-reduced-motion: reduce) {\n'
            '  %SEL% > li::before { animation: none; transition: none; }\n'
            '  %SEL% > li:is(:hover, :focus-within)::before { scale: none; rotate: none; }\n'
            '}'
        ),
        uses=('::before',),
        targets=('list',),
        motion=True,
    ),
    Decoration(
        id='wink-dot-nav',
        family='delights',
        kind='interaction',
        name='Winking dot',
        description="A row of tiny, faint dots under a navigation bar's links. The dot under the link the pointer or keyboard focus is on grows to full size and gives a quick wink. The link marked aria-current keeps a full dot and winks by itself every few seconds.",
        css=(
            '%SEL% a {\n'
            '  position: relative;\n'
            '}\n'
            '%SEL% a::after {\n'
            '  content: "";\n'
            '  position: absolute;\n'
            '  inset-inline-start: calc(50% - .19em);\n'
            '  inset-block-end: -.48em;\n'
            '  inline-size: .38em;\n'
            '  block-size: .38em;\n'
            '  border-radius: 50%;\n'
            '  background: %ACCENT%;\n'
            '  opacity: .32;\n'
            '  scale: .62;\n'
            '  pointer-events: none;\n'
            '}\n'
            '%SEL% a[aria-current]::after {\n'
            '  opacity: 1;\n'
            '  scale: 1;\n'
            '  animation: deco-wink-idle 7s ease-in-out infinite;\n'
            '}\n'
            '%SEL% a:is(:hover, :focus-visible)::after {\n'
            '  opacity: 1;\n'
            '  scale: 1;\n'
            '  animation: deco-wink-hello .9s cubic-bezier(.3, 1.6, .5, 1) 1 backwards;\n'
            '}\n'
            '@keyframes deco-wink-hello {\n'
            '  from { opacity: .3; scale: .2; translate: 0 .35em; }\n'
            '  45% { scale: 1.25; translate: 0 -.15em; }\n'
            '  62% { scale: 1.3 .18; translate: 0 0; }\n'
            '  82% { scale: 1; }\n'
            '}\n'
            '@keyframes deco-wink-idle {\n'
            '  0%, 90%, 100% { scale: 1; }\n'
            '  93% { scale: 1.3 .16; }\n'
            '  96% { scale: 1; }\n'
            '}\n'
            '@media (prefers-reduced-motion: reduce) {\n'
            '  %SEL% a::after,\n'
            '  %SEL% a[aria-current]::after,\n'
            '  %SEL% a:is(:hover, :focus-visible)::after { animation: none; }\n'
            '}'
        ),
        uses=('::after',),
        targets=('nav',),
        motion=True,
    ),
    Decoration(
        id='boop-ripple',
        family='delights',
        kind='interaction',
        name='Boop ripple',
        description=(
            "A button wearing a faint ring, like a halo. When the pointer arrives or keyboard focus "
            "lands, a ripple spreads out from the button, no further than 0.5rem, and fades; pressing "
            "sends a second, quicker ring after it. Wants about 0.5rem of room around the button."
        ),
        css=(
            '%SEL% {\n'
            '  position: relative;\n'
            '}\n'
            '%SEL%::before,\n'
            '%SEL%::after {\n'
            '  content: "";\n'
            '  position: absolute;\n'
            '  inset: -.28rem;\n'
            '  box-sizing: border-box;\n'
            '  border: 2px solid %ACCENT%;\n'
            '  border-radius: inherit;\n'
            '  pointer-events: none;\n'
            '}\n'
            '%SEL%::before {\n'
            '  border-width: 1.5px;\n'
            '  opacity: .32;\n'
            '}\n'
            '%SEL%::after {\n'
            '  opacity: 0;\n'
            '}\n'
            '%SEL%:is(:hover, :focus-visible)::after {\n'
            '  animation: deco-boop-ring .9s cubic-bezier(.2, .7, .3, 1) 1;\n'
            '}\n'
            '%SEL%:is(:hover, :focus-visible):active::before {\n'
            '  animation: deco-boop-ring-press .55s ease-out 1;\n'
            '}\n'
            '@keyframes deco-boop-ring {\n'
            '  from { inset: -.1rem; opacity: .8; }\n'
            '  to { inset: -.5rem; opacity: 0; border-width: 1px; }\n'
            '}\n'
            '@keyframes deco-boop-ring-press {\n'
            '  from { inset: -.2rem; opacity: .9; }\n'
            '  to { inset: -.5rem; opacity: 0; }\n'
            '}\n'
            '@media (prefers-reduced-motion: reduce) {\n'
            '  %SEL%:is(:hover, :focus-visible)::after,\n'
            '  %SEL%:is(:hover, :focus-visible):active::before { animation: none; }\n'
            '}'
        ),
        uses=('::before', '::after'),
        targets=('button',),
        motion=True,
    ),
    Decoration(
        id='comet-trail',
        family='delights',
        kind='interaction',
        name='Comet trail',
        description='A thin track along the bottom of a link or button with a small comet parked at its start. On hover or keyboard focus the comet streaks to the far end, leaving a glowing trail, and stays there until the pointer leaves. It runs the other way for right-to-left. Uses the text colour, so it shows on filled and plain controls alike.',
        css=(
            '%SEL% {\n'
            '  text-decoration: none;\n'
            '  background-image:\n'
            '    radial-gradient(closest-side, currentColor 0 50%, color-mix(in srgb, currentColor 38%, transparent) 72%, transparent 100%),\n'
            '    linear-gradient(to right, transparent, currentColor),\n'
            '    linear-gradient(color-mix(in srgb, currentColor 26%, transparent), color-mix(in srgb, currentColor 26%, transparent));\n'
            '  background-repeat: no-repeat;\n'
            '  background-size: .8em .8em, 3.6em .14em, 100% 1.5px;\n'
            '  background-position: .15em 100%, -3.15em 100%, 0 100%;\n'
            '  transition: background-position .3s ease;\n'
            '}\n'
            '%SEL%:dir(rtl) {\n'
            '  background-image:\n'
            '    radial-gradient(closest-side, currentColor 0 50%, color-mix(in srgb, currentColor 38%, transparent) 72%, transparent 100%),\n'
            '    linear-gradient(to left, transparent, currentColor),\n'
            '    linear-gradient(color-mix(in srgb, currentColor 26%, transparent), color-mix(in srgb, currentColor 26%, transparent));\n'
            '  background-position: calc(100% - .95em) 100%, calc(100% - .55em) 100%, 0 100%;\n'
            '}\n'
            '%SEL%:is(:hover, :focus-visible) {\n'
            '  background-position: calc(100% - .95em) 100%, calc(100% - 4.15em) 100%, 0 100%;\n'
            '  transition: background-position .85s cubic-bezier(.5, 0, .2, 1);\n'
            '}\n'
            '%SEL%:dir(rtl):is(:hover, :focus-visible) {\n'
            '  background-position: .15em 100%, .55em 100%, 0 100%;\n'
            '}\n'
            '@media (prefers-reduced-motion: reduce) {\n'
            '  %SEL%,\n'
            '  %SEL%:is(:hover, :focus-visible) { transition: none; }\n'
            '}'
        ),
        uses=('background', 'text-decoration'),
        targets=('link', 'button', 'nav'),
        motion=True,
    ),
    Decoration(
        id='bounce-bullet',
        family='delights',
        kind='interaction',
        name='Bouncing bullets',
        description='Glossy gumdrop bullets in three related hues replace the markers of a list. Hover or focus an item and its bullet jumps, stretching on the way up and squashing as it lands, then settles. Replaces the bullets of a ul and indents its items; the bullets float beside the first line of each item, so padded items keep them aligned. Browsers without float: inline-start keep their ordinary bullets.',
        css=(
            '%SEL% {\n'
            '  --dlb-a: %ACCENT%;\n'
            '  --dlb-b: var(--deco-accent-2, color-mix(in srgb, %ACCENT% 58%, currentColor));\n'
            '  --dlb-c: color-mix(in srgb, %ACCENT% 52%, %PAPER%);\n'
            '}\n'
            '@supports (color: color(from currentColor srgb g b r)) {\n'
            '  %SEL% {\n'
            '    --dlb-b: var(--deco-accent-2, color-mix(in srgb, color(from %ACCENT% srgb g b r) 70%, %ACCENT%));\n'
            '    --dlb-c: color-mix(in srgb, color(from %ACCENT% srgb b r g) 70%, %ACCENT%);\n'
            '  }\n'
            '}\n'
            '@supports (float: inline-start) {\n'
            '%SEL% {\n'
            '  list-style: none;\n'
            '  padding-inline-start: 0;\n'
            '}\n'
            '%SEL% > li {\n'
            '  padding-inline-start: 1.7em;\n'
            '}\n'
            '%SEL% > li::before {\n'
            '  content: "";\n'
            '  float: inline-start;\n'
            '  inline-size: .92em;\n'
            '  block-size: .92em;\n'
            '  margin-block-start: .3em;\n'
            '  margin-inline: -1.6em .68em;\n'
            '  background: var(--dlb-a);\n'
            '  mask-image: url("data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 16 16\'%3E%3Cpath fill-rule=\'evenodd\' d=\'M8 1.4C11.8 1.2 14.8 4 14.6 8C14.4 12 11.6 14.8 8 14.6C4 14.5 1.4 11.8 1.5 8C1.6 4.4 4.2 1.6 8 1.4ZM5.4 3.3C6.1 3.3 6.7 4 6.7 5.2C6.7 6.4 6.1 7.1 5.4 7.1C4.7 7.1 4.1 6.4 4.1 5.2C4.1 4 4.7 3.3 5.4 3.3Z\'/%3E%3C/svg%3E");\n'
            '  mask-repeat: no-repeat;\n'
            '  mask-size: contain;\n'
            '  transform-origin: 50% 100%;\n'
            '  pointer-events: none;\n'
            '}\n'
            '%SEL% > li:nth-child(3n + 2)::before {\n'
            '  background: var(--dlb-b);\n'
            '}\n'
            '%SEL% > li:nth-child(3n)::before {\n'
            '  background: var(--dlb-c);\n'
            '}\n'
            '%SEL% > li:is(:hover, :focus-within)::before {\n'
            '  animation: deco-bullet-bounce .85s cubic-bezier(.3, .6, .4, 1) 1;\n'
            '}\n'
            '}\n'
            '@keyframes deco-bullet-bounce {\n'
            '  0%, 100% { translate: 0 0; scale: 1; }\n'
            '  12% { scale: 1.2 .78; }\n'
            '  38% { translate: 0 -.6em; scale: .9 1.15; }\n'
            '  62% { translate: 0 0; scale: 1.22 .78; }\n'
            '  80% { translate: 0 -.14em; scale: .96 1.05; }\n'
            '}\n'
            '@media (prefers-reduced-motion: reduce) {\n'
            '  %SEL% > li:is(:hover, :focus-within)::before { animation: none; }\n'
            '}'
        ),
        uses=('::before',),
        targets=('list',),
        motion=True,
    ),
    Decoration(
        id='sparkle-focus',
        family='delights',
        kind='interaction',
        name='Heading sparkle',
        description='A small cluster of sparkles after the last word of a heading, shy at rest. When the pointer is over the heading or focus is inside it (a linked heading, say) the sparkle twirls up to full size with a springy pop and stays bright until the pointer leaves.',
        css=(
            '%SEL%::after {\n'
            '  content: "";\n'
            '  display: inline-block;\n'
            '  inline-size: .7em;\n'
            '  block-size: .65em;\n'
            '  margin-inline-start: .22em;\n'
            '  vertical-align: .38em;\n'
            '  background: %ACCENT%;\n'
            '  mask-image: url("data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 28 26\'%3E%3Cpath d=\'M11 6C12 12.6 14.4 15 21 16C14.4 17 12 19.4 11 26C10 19.4 7.6 17 1 16C7.6 15 10 12.6 11 6Z\'/%3E%3Cpath d=\'M22 1.4C22.5 4.4 23.6 5.5 26.6 6C23.6 6.5 22.5 7.6 22 10.6C21.5 7.6 20.4 6.5 17.4 6C20.4 5.5 21.5 4.4 22 1.4Z\'/%3E%3Ccircle cx=\'24.5\' cy=\'19\' r=\'1.5\'/%3E%3C/svg%3E");\n'
            '  mask-repeat: no-repeat;\n'
            '  mask-size: contain;\n'
            '  opacity: .75;\n'
            '  scale: .85;\n'
            '  pointer-events: none;\n'
            '  transition: scale .3s ease, opacity .3s ease, rotate .3s ease;\n'
            '}\n'
            '%SEL%:is(:hover, :focus-within)::after {\n'
            '  opacity: 1;\n'
            '  scale: 1.12;\n'
            '  animation: deco-sparkle-pop .85s cubic-bezier(.2, 1.5, .4, 1) 1 backwards;\n'
            '}\n'
            '@keyframes deco-sparkle-pop {\n'
            '  from { scale: .5; rotate: -30deg; opacity: .3; }\n'
            '  55% { scale: 1.35; rotate: 12deg; opacity: 1; }\n'
            '}\n'
            '@media (prefers-reduced-motion: reduce) {\n'
            '  %SEL%::after { transition: none; }\n'
            '  %SEL%:is(:hover, :focus-within)::after { animation: none; }\n'
            '}'
        ),
        uses=('::after',),
        targets=('heading',),
        motion=True,
    ),
    Decoration(
        id='row-pointer',
        family='delights',
        kind='interaction',
        name='Row pointer',
        description=(
            "Table rows that notice you. Each row carries a quiet dot before its first cell; the row "
            "under the pointer, or holding focus, tints softly and the dot turns into a little "
            "pointer that hops in from the side. Gives each table's first column 1.7rem of start "
            "padding for the pointer, header included, so the columns stay aligned."
        ),
        css=(
            '%SEL% :is(th, td):first-child {\n'
            '  padding-inline-start: 1.7rem;\n'
            '}\n'
            '%SEL% tbody tr {\n'
            '  transition: background-color .25s ease;\n'
            '}\n'
            '%SEL% tbody tr:is(:hover, :focus-within) {\n'
            '  background-color: %SOFT%;\n'
            '}\n'
            '%SEL% {\n'
            '  --dlb-flip: 1;\n'
            '}\n'
            '%SEL%:dir(rtl) {\n'
            '  --dlb-flip: -1;\n'
            '}\n'
            '%SEL% tbody tr > :first-child {\n'
            '  position: relative;\n'
            '}\n'
            '%SEL% tbody tr > :first-child::before,\n'
            '%SEL% tbody tr > :first-child::after {\n'
            '  content: "";\n'
            '  position: absolute;\n'
            '  inset-inline-start: .4rem;\n'
            '  pointer-events: none;\n'
            '}\n'
            '%SEL% tbody tr > :first-child::before {\n'
            '  inset-block-start: calc(50% - .17rem);\n'
            '  inline-size: .34rem;\n'
            '  block-size: .34rem;\n'
            '  border-radius: 50%;\n'
            '  background: color-mix(in srgb, %ACCENT% 38%, transparent);\n'
            '  transition: opacity .2s ease;\n'
            '}\n'
            '%SEL% tbody tr > :first-child::after {\n'
            '  inset-block-start: calc(50% - .42rem);\n'
            '  inline-size: .84rem;\n'
            '  block-size: .84rem;\n'
            '  background: %ACCENT%;\n'
            '  mask-image: url("data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 16 16\'%3E%3Cpath stroke=\'black\' stroke-width=\'2.4\' stroke-linejoin=\'round\' d=\'M4 2.8L13 8L4 13.2Z\'/%3E%3C/svg%3E");\n'
            '  mask-repeat: no-repeat;\n'
            '  mask-size: contain;\n'
            '  transform: scaleX(var(--dlb-flip, 1));\n'
            '  opacity: 0;\n'
            '}\n'
            '%SEL% tbody tr:is(:hover, :focus-within) > :first-child::before {\n'
            '  opacity: 0;\n'
            '}\n'
            '%SEL% tbody tr:is(:hover, :focus-within) > :first-child::after {\n'
            '  opacity: 1;\n'
            '  animation: deco-row-hop .7s cubic-bezier(.3, 1.8, .5, 1) 1 backwards;\n'
            '}\n'
            '@keyframes deco-row-hop {\n'
            '  from { translate: calc(var(--dlb-flip, 1) * -.9rem) 0; opacity: 0; }\n'
            '  55% { translate: calc(var(--dlb-flip, 1) * .22rem) 0; }\n'
            '}\n'
            '@media (prefers-reduced-motion: reduce) {\n'
            '  %SEL% tbody tr,\n'
            '  %SEL% tbody tr > :first-child::before { transition: none; }\n'
            '  %SEL% tbody tr:is(:hover, :focus-within) > :first-child::after { animation: none; }\n'
            '}'
        ),
        uses=('background@rows', '::before@first-cell', '::after@first-cell'),
        targets=('table',),
        motion=True,
    ),
    Decoration(
        id='toggle-knob',
        family='delights',
        kind='interaction',
        name='Toggle knob',
        description="A tiny toggle switch before the label of a call to action, drawn in the label's colour and switched off at rest. When the pointer arrives or keyboard focus lands, the knob springs across and the track fills, as if the action were switching on. Adds about 2.5em to the control's width, and the knob runs the other way for right-to-left.",
        css=(
            '%SEL%::before {\n'
            '  content: "";\n'
            '  display: inline-block;\n'
            '  flex: none;\n'
            '  inline-size: 1.9em;\n'
            '  block-size: 1.05em;\n'
            '  margin-inline-end: .6em;\n'
            '  vertical-align: -.2em;\n'
            '  border-radius: 999px;\n'
            '  background-color: color-mix(in srgb, currentColor 26%, transparent);\n'
            '  background-image: radial-gradient(closest-side, currentColor 0 94%, transparent 100%);\n'
            '  background-repeat: no-repeat;\n'
            '  background-size: .81em .81em;\n'
            '  background-position: .12em 50%;\n'
            '  box-shadow: inset 0 0 0 .08em color-mix(in srgb, currentColor 40%, transparent);\n'
            '  transition: background-position .5s cubic-bezier(.3, 1.8, .5, 1), background-color .3s ease;\n'
            '  pointer-events: none;\n'
            '}\n'
            '%SEL%:dir(rtl)::before {\n'
            '  background-position: calc(100% - .12em) 50%;\n'
            '}\n'
            '%SEL%:is(:hover, :focus-visible)::before {\n'
            '  background-color: color-mix(in srgb, currentColor 58%, transparent);\n'
            '  background-position: calc(100% - .12em) 50%;\n'
            '}\n'
            '%SEL%:dir(rtl):is(:hover, :focus-visible)::before {\n'
            '  background-position: .12em 50%;\n'
            '}\n'
            '@media (prefers-reduced-motion: reduce) {\n'
            '  %SEL%::before { transition: none; }\n'
            '}'
        ),
        uses=('::before',),
        targets=('button', 'link'),
        motion=True,
    ),
    Decoration(
        id='speech-wag',
        family='delights',
        kind='interaction',
        name='Speech bubble',
        description="A quotation turned into a soft speech bubble with a small tail. When the pointer rests on it or focus is inside, the bubble puffs up a hair and the tail wags once with a springy swing. The tail mirrors for right-to-left. Sets the quote's padding and background; the quote must not clip overflow.",
        css=(
            '%SEL% {\n'
            '  position: relative;\n'
            '  margin-block-end: 1.3rem;\n'
            '  padding: 1rem 1.25rem;\n'
            '  border-radius: 1.1rem;\n'
            '  background: %SOFT%;\n'
            '  transition: scale .45s cubic-bezier(.3, 1.9, .5, 1);\n'
            '}\n'
            '%SEL%::after {\n'
            '  content: "";\n'
            '  position: absolute;\n'
            '  inset-inline-start: 1.7rem;\n'
            '  inset-block-start: calc(100% - 1px);\n'
            '  inline-size: 1.15rem;\n'
            '  block-size: .95rem;\n'
            '  background: %SOFT%;\n'
            '  clip-path: polygon(0 0, 100% 0, 0 100%);\n'
            '  transform-origin: 50% 0;\n'
            '  transition: transform .5s cubic-bezier(.3, 2.2, .5, 1);\n'
            '  pointer-events: none;\n'
            '}\n'
            '%SEL%:dir(rtl)::after {\n'
            '  clip-path: polygon(0 0, 100% 0, 100% 100%);\n'
            '}\n'
            '%SEL%:is(:hover, :focus-within) {\n'
            '  scale: 1.012;\n'
            '}\n'
            '%SEL%:is(:hover, :focus-within)::after {\n'
            '  transform: skewX(-26deg) scaleY(1.12);\n'
            '}\n'
            '%SEL%:dir(rtl):is(:hover, :focus-within)::after {\n'
            '  transform: skewX(26deg) scaleY(1.12);\n'
            '}\n'
            '@media (prefers-reduced-motion: reduce) {\n'
            '  %SEL%,\n'
            '  %SEL%::after { transition: none; }\n'
            '  %SEL%:is(:hover, :focus-within) { scale: none; }\n'
            '  %SEL%:is(:hover, :focus-within)::after,\n'
            '  %SEL%:dir(rtl):is(:hover, :focus-within)::after { transform: none; }\n'
            '}'
        ),
        uses=('background', '::after'),
        targets=('quote',),
        motion=True,
    ),
)
