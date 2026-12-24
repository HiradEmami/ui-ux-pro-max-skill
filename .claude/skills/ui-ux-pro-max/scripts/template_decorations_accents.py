"""Accents and highlights: decorations for design themes (see template_decorations)."""

from template_decorations import Decoration


def _mask(svg):
    """Return a quoted ``url("data:image/svg+xml,...")`` for readable SVG markup.

    The SVG is only a shape used as a ``mask-image``; its own paint colour is
    never seen, so it is written in neutral black.
    """
    encoded = svg.strip().replace("<", "%3C").replace(">", "%3E").replace("#", "%23")
    return 'url("data:image/svg+xml,' + encoded + '")'


# A tapered, hand-drawn brush stroke with a faint dry-brush line under it.
_BRUSH_UNDERLINE = _mask(
    "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 240 24' preserveAspectRatio='none'>"
    "<path fill='black' d='M3 15C40 8 88 14 140 10.5S212 6.5 237 10C212 13.5 168 16.5 126 16S46 18.5 3 15Z'/>"
    "<path fill='none' stroke='black' stroke-opacity='.5' stroke-width='2' stroke-linecap='round' "
    "d='M28 21.5C74 19.4 124 21.8 182 19.6'/>"
    "</svg>"
)

# A loose, hand-drawn loop with an overshoot, meant to circle one word.
_SCRIBBLE_LOOP = _mask(
    "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 220 80' preserveAspectRatio='none'>"
    "<path fill='none' stroke='black' stroke-width='2.5' stroke-linecap='round' stroke-linejoin='round' "
    "d='M34 15C90 6 160 5 196 11C214 14 216 30 214 44C212 62 198 69 176 71C130 75 80 75 36 71"
    "C14 69 7 56 8 40C9 22 20 14 44 12C76 8 118 8 156 12'/>"
    "</svg>"
)

# A four-point sparkle cluster; the smaller stars are fainter, so one paint colour reads as a tonal group.
_SPARKLES = _mask(
    "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 104 104'>"
    "<path fill='black' d='M68 8C69.5 22.5 75.5 28.5 90 30C75.5 31.5 69.5 37.5 68 52C66.5 37.5 60.5 31.5 46 30"
    "C60.5 28.5 66.5 22.5 68 8Z'/>"
    "<path fill='black' fill-opacity='.6' d='M28 49C28.8 56.3 31.7 59.2 39 60C31.7 60.8 28.8 63.7 28 71"
    "C27.2 63.7 24.3 60.8 17 60C24.3 59.2 27.2 56.3 28 49Z'/>"
    "<path fill='black' fill-opacity='.45' d='M90 61C90.5 65.6 92.4 67.5 97 68C92.4 68.5 90.5 70.4 90 75"
    "C89.5 70.4 87.6 68.5 83 68C87.6 67.5 89.5 65.6 90 61Z'/>"
    "<circle cx='14' cy='24' r='2.4' fill='black' fill-opacity='.5'/>"
    "<circle cx='40' cy='88' r='2' fill='black' fill-opacity='.4'/>"
    "<circle cx='100' cy='94' r='1.8' fill='black' fill-opacity='.35'/>"
    "</svg>"
)

# Rings, dots, a plus and a triangle outline, scattered with room to breathe.
_GEOMETRY = _mask(
    "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 160 120'>"
    "<circle cx='70' cy='70' r='22' fill='black' fill-opacity='.2'/>"
    "<g fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'>"
    "<circle cx='104' cy='44' r='26' stroke-opacity='.6'/>"
    "<path d='M30 36H46M38 28V44' stroke-opacity='.85'/>"
    "<path d='M142 76L150 90H134Z' stroke-opacity='.6'/>"
    "</g>"
    "<circle cx='128' cy='100' r='4.5' fill='black' fill-opacity='.9'/>"
    "<circle cx='16' cy='60' r='2.2' fill='black' fill-opacity='.5'/>"
    "<circle cx='84' cy='20' r='2.6' fill='black' fill-opacity='.5'/>"
    "</svg>"
)

# A relaxed hand-drawn arrow: it sweeps in, makes one small loop and ends in an open arrowhead on the left.
_ARROW = _mask(
    "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 120 44'>"
    "<g fill='none' stroke='black' stroke-width='2.4' stroke-linecap='round' stroke-linejoin='round'>"
    "<path d='M114 9C100 6 84 12 78 24C73 34 80 40 86 35C92 30 86 20 74 21C58 22 38 34 14 27'/>"
    "<path d='M14 27L21.6 34.9M14 27L24.7 24.4'/>"
    "</g>"
    "</svg>"
)

# A scalloped seal: a thin gap ring and a sparkle are cut out of the disc (even-odd fill).
_SEAL = _mask(
    "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'>"
    "<path fill='black' fill-rule='evenodd' d='"
    "M50 6.5A12.5 12.5 0 0 1 71.8 12.3A12.5 12.5 0 0 1 87.7 28.3A12.5 12.5 0 0 1 93.5 50"
    "A12.5 12.5 0 0 1 87.7 71.8A12.5 12.5 0 0 1 71.8 87.7A12.5 12.5 0 0 1 50 93.5"
    "A12.5 12.5 0 0 1 28.3 87.7A12.5 12.5 0 0 1 12.3 71.8A12.5 12.5 0 0 1 6.5 50"
    "A12.5 12.5 0 0 1 12.3 28.2A12.5 12.5 0 0 1 28.2 12.3A12.5 12.5 0 0 1 50 6.5Z"
    "M15 50a35 35 0 1 0 70 0a35 35 0 1 0 -70 0Z"
    "M17 50a33 33 0 1 0 66 0a33 33 0 1 0 -66 0Z"
    "M50 33C51.6 44 56 48.4 67 50C56 51.6 51.6 56 50 67C48.4 56 44 51.6 33 50C44 48.4 48.4 44 50 33Z'/>"
    "</svg>"
)


_HAND_UNDERLINE = """
%SEL% {
  position: relative;
  inline-size: fit-content;
  max-inline-size: 100%;
  text-decoration: none;
}
%SEL%::after {
  content: "";
  position: absolute;
  inset-inline-start: 0;
  inset-block-end: max(-.34em, -.6rem);
  inline-size: min(100%, 8em, 22rem);
  block-size: min(.5em, 1.05rem);
  background: %ACCENT%;
  mask-image: @BRUSH@;
  mask-repeat: no-repeat;
  mask-size: 100% 100%;
  opacity: .9;
  pointer-events: none;
}
""".replace("@BRUSH@", _BRUSH_UNDERLINE)

_CIRCLED_WORD = """
%SEL% {
  position: relative;
  isolation: isolate;
  inline-size: fit-content;
  max-inline-size: 100%;
}
%SEL%::after {
  content: "";
  position: absolute;
  inset-block: -.36em;
  inset-inline: -.7em;
  z-index: -1;
  background: %ACCENT%;
  mask-image: @LOOP@;
  mask-repeat: no-repeat;
  mask-size: 100% 100%;
  opacity: .8;
  pointer-events: none;
}
""".replace("@LOOP@", _SCRIBBLE_LOOP)

_SPARKLE_MARKS = """
%SEL% {
  position: relative;
  isolation: isolate;
}
%SEL%::before {
  content: "";
  position: absolute;
  inset-block-start: clamp(.5rem, 4%, 2rem);
  inset-inline-end: clamp(.75rem, 5%, 3rem);
  z-index: -1;
  inline-size: clamp(3.5rem, 20%, 6.5rem);
  aspect-ratio: 1;
  background: %ACCENT%;
  mask-image: @STARS@;
  mask-repeat: no-repeat;
  mask-size: contain;
  opacity: .85;
  pointer-events: none;
  animation: deco-sparkle-twinkle 5.5s ease-in-out infinite alternate;
}
@keyframes deco-sparkle-twinkle {
  from { opacity: .62; scale: .95; }
  to { opacity: .92; scale: 1.04; }
}
@media (prefers-reduced-motion: reduce) {
  %SEL%::before { animation: none; }
}
""".replace("@STARS@", _SPARKLES)

_GEOMETRY_CLUSTER = """
%SEL% {
  position: relative;
  isolation: isolate;
}
%SEL%::before {
  content: "";
  position: absolute;
  inset-block-end: clamp(.5rem, 5%, 1.5rem);
  inset-inline-end: clamp(.75rem, 5%, 3rem);
  z-index: -1;
  inline-size: clamp(5rem, 28%, 9.5rem);
  aspect-ratio: 160 / 120;
  background: %ACCENT%;
  mask-image: @SHAPES@;
  mask-repeat: no-repeat;
  mask-size: contain;
  opacity: .7;
  pointer-events: none;
  animation: deco-geometry-drift 10s ease-in-out infinite alternate;
}
@keyframes deco-geometry-drift {
  from { translate: 0 0; }
  to { translate: 0 -.45rem; }
}
@media (prefers-reduced-motion: reduce) {
  %SEL%::before { animation: none; }
}
""".replace("@SHAPES@", _GEOMETRY)

_ARROW_DOODLE = """
%SEL% {
  --deco-flip: 1;
  position: relative;
}
%SEL%:dir(rtl) {
  --deco-flip: -1;
}
%SEL%::after {
  content: "";
  position: absolute;
  inset-inline-start: calc(100% + .6rem);
  inset-block-start: 50%;
  inline-size: 6rem;
  aspect-ratio: 120 / 44;
  margin-block-start: -1.35rem;
  background: %ACCENT%;
  mask-image: @ARROW@;
  mask-repeat: no-repeat;
  mask-size: contain;
  scale: var(--deco-flip) 1;
  opacity: .85;
  pointer-events: none;
  transition: translate .3s ease;
}
%SEL%:is(:hover, :focus-visible)::after {
  translate: calc(var(--deco-flip) * -.4rem) 0;
}
@media (max-width: 48rem) {
  %SEL%::after { display: none; }
}
@media (prefers-reduced-motion: reduce) {
  %SEL%::after { transition: none; }
}
""".replace("@ARROW@", _ARROW)

_STICKER_BURST = """
%SEL% {
  position: relative;
}
%SEL%::after {
  content: "";
  position: absolute;
  inset-block-start: -.9rem;
  inset-inline-end: -.7rem;
  inline-size: 3.1rem;
  aspect-ratio: 1;
  background: %ACCENT%;
  mask-image: @SEAL@;
  mask-repeat: no-repeat;
  mask-size: contain;
  rotate: 12deg;
  pointer-events: none;
  transition: rotate .35s cubic-bezier(.3, 1.4, .5, 1);
}
%SEL%:is(:hover, :focus-within)::after {
  rotate: -4deg;
}
@media (prefers-reduced-motion: reduce) {
  %SEL%::after { transition: none; }
}
""".replace("@SEAL@", _SEAL)

_MARKER_HIGHLIGHT = """
%SEL% {
  inline-size: fit-content;
  max-inline-size: 100%;
  padding-inline: .2em;
  margin-inline: -.2em;
  border-radius: .12em;
  background-image: linear-gradient(to bottom, transparent 56%, color-mix(in srgb, %ACCENT% 32%, transparent) 56%, color-mix(in srgb, %ACCENT% 32%, transparent) 92%, transparent 92%);
  background-repeat: no-repeat;
  background-position: 0 100%;
  background-size: 100% min(100%, 1.3em);
  -webkit-box-decoration-break: clone;
  box-decoration-break: clone;
}
"""

_SQUIGGLE_LINK = """
%SEL% {
  text-decoration-line: underline;
  text-decoration-style: wavy;
  text-decoration-color: %ACCENT%;
  text-decoration-thickness: 1.5px;
  text-underline-offset: .28em;
  text-decoration-skip-ink: none;
}
%SEL%:is(:hover, :focus-visible) {
  text-decoration-style: solid;
  text-decoration-thickness: 2px;
}
"""

_GROW_UNDERLINE = """
%SEL% {
  text-decoration: none;
  background-image: linear-gradient(%ACCENT%, %ACCENT%), linear-gradient(color-mix(in srgb, %ACCENT% 38%, transparent), color-mix(in srgb, %ACCENT% 38%, transparent));
  background-repeat: no-repeat;
  background-position: 50% 100%, 50% 100%;
  background-size: 0% 2px, 100% 1px;
  padding-block-end: .1em;
  -webkit-box-decoration-break: clone;
  box-decoration-break: clone;
  transition: background-size .38s cubic-bezier(.2, .7, .2, 1);
}
%SEL%:is(:hover, :focus-visible, :has(:focus-visible)) {
  background-size: 100% 2px, 100% 1px;
}
@media (prefers-reduced-motion: reduce) {
  %SEL% { transition: none; }
}
"""

_HATCHED_HIGHLIGHT = """
%SEL% {
  inline-size: fit-content;
  max-inline-size: 100%;
  padding-inline: .18em;
  margin-inline: -.18em;
  background-image: repeating-linear-gradient(-58deg, color-mix(in srgb, %ACCENT% 46%, transparent) 0 2px, transparent 2px 6px);
  background-repeat: no-repeat;
  background-position: 0 88%;
  background-size: 100% min(46%, .6em);
  -webkit-box-decoration-break: clone;
  box-decoration-break: clone;
}
%SEL%:dir(rtl) {
  background-image: repeating-linear-gradient(58deg, color-mix(in srgb, %ACCENT% 46%, transparent) 0 2px, transparent 2px 6px);
}
"""

_PILL_TAG = """
%SEL% {
  inline-size: fit-content;
  max-inline-size: 100%;
  padding-block: .32em;
  padding-inline: .9em;
  border: 1px solid color-mix(in srgb, %ACCENT% 34%, transparent);
  border-radius: 999px;
  background: %SOFT%;
  line-height: 1.2;
}
%SEL%::before {
  content: "";
  display: inline-block;
  inline-size: .5em;
  block-size: .5em;
  margin-inline-end: .6em;
  border-radius: 50%;
  background: %ACCENT%;
  vertical-align: .06em;
}
"""

_HEADING_BRACKETS = """
%SEL% {
  inline-size: fit-content;
  max-inline-size: 100%;
  padding-block: .15em;
  padding-inline: .75em;
  background-image:
    linear-gradient(%ACCENT%, %ACCENT%), linear-gradient(%ACCENT%, %ACCENT%), linear-gradient(%ACCENT%, %ACCENT%),
    linear-gradient(%ACCENT%, %ACCENT%), linear-gradient(%ACCENT%, %ACCENT%), linear-gradient(%ACCENT%, %ACCENT%);
  background-repeat: no-repeat;
  background-size: 2px 100%, .4em 2px, .4em 2px, 2px 100%, .4em 2px, .4em 2px;
  background-position: 0 0, 0 0, 0 100%, 100% 0, 100% 0, 100% 100%;
}
"""

_FOCUS_GLOW = """
%SEL% {
  transition: box-shadow .25s ease, translate .25s ease;
}
%SEL%:hover {
  box-shadow: 0 .55rem 1.3rem -.45rem color-mix(in srgb, %ACCENT% 62%, transparent);
  translate: 0 -1px;
}
%SEL%:focus-visible {
  outline: 2px solid %ACCENT%;
  outline-offset: 3px;
  box-shadow: 0 0 0 .4rem %SOFT%, 0 .55rem 1.3rem -.45rem color-mix(in srgb, %ACCENT% 62%, transparent);
}
%SEL%:active {
  translate: 0 0;
  box-shadow: none;
}
@media (prefers-reduced-motion: reduce) {
  %SEL% { transition: none; }
  %SEL%:hover { translate: none; }
}
"""

_DOG_EAR = """
%SEL% {
  position: relative;
}
%SEL%::after {
  content: "";
  position: absolute;
  inset-block-start: -1px;
  inset-inline-end: -1px;
  inline-size: 1.9rem;
  aspect-ratio: 1;
  background: linear-gradient(to bottom left, %PAPER% 0 47%, color-mix(in srgb, currentColor 22%, transparent) 47% 50%, color-mix(in srgb, %ACCENT% 30%, %PAPER%) 50%, color-mix(in srgb, %ACCENT% 10%, %PAPER%) 100%);
  border-start-end-radius: inherit;
  pointer-events: none;
}
%SEL%:dir(rtl)::after {
  background: linear-gradient(to bottom right, %PAPER% 0 47%, color-mix(in srgb, currentColor 22%, transparent) 47% 50%, color-mix(in srgb, %ACCENT% 30%, %PAPER%) 50%, color-mix(in srgb, %ACCENT% 10%, %PAPER%) 100%);
}
"""

_GRADIENT_HAIRLINE = """
%SEL% {
  position: relative;
}
%SEL%::before {
  content: "";
  position: absolute;
  inset: -1px;
  padding: 1px;
  border-radius: inherit;
  background: linear-gradient(145deg, %ACCENT% 0%, color-mix(in srgb, %ACCENT% 28%, transparent) 28%, transparent 55%, color-mix(in srgb, %ACCENT% 38%, transparent) 100%);
  mask-image: linear-gradient(currentColor 0 0), linear-gradient(currentColor 0 0);
  mask-clip: content-box, border-box;
  mask-composite: exclude;
  pointer-events: none;
}
%SEL%:dir(rtl)::before {
  background: linear-gradient(215deg, %ACCENT% 0%, color-mix(in srgb, %ACCENT% 28%, transparent) 28%, transparent 55%, color-mix(in srgb, %ACCENT% 38%, transparent) 100%);
}
"""

_TAPE_STRIP = """
%SEL% {
  position: relative;
}
%SEL%::before {
  content: "";
  position: absolute;
  inset-block-start: -.75rem;
  inset-inline-start: 50%;
  inline-size: 5.5rem;
  block-size: 1.55rem;
  margin-inline-start: -2.75rem;
  rotate: -3deg;
  z-index: 1;
  background-color: color-mix(in srgb, %ACCENT% 30%, transparent);
  background-image: repeating-linear-gradient(-45deg, color-mix(in srgb, %PAPER% 38%, transparent) 0 .28rem, transparent .28rem .56rem);
  clip-path: polygon(0 0, 100% 0, 97% 12%, 100% 25%, 97% 37%, 100% 50%, 97% 62%, 100% 75%, 97% 87%, 100% 100%, 0 100%, 3% 87%, 0 75%, 3% 62%, 0 50%, 3% 37%, 0 25%, 3% 12%);
  pointer-events: none;
}
%SEL%:dir(rtl)::before {
  rotate: 3deg;
  background-image: repeating-linear-gradient(45deg, color-mix(in srgb, %PAPER% 38%, transparent) 0 .28rem, transparent .28rem .56rem);
}
"""

_SPOTLIGHT = """
%SEL% {
  --deco-spot-x: 26%;
  position: relative;
  isolation: isolate;
}
%SEL%:dir(rtl) {
  --deco-spot-x: 74%;
}
%SEL%::before {
  content: "";
  position: absolute;
  inset-block: 0;
  inset-inline: 0;
  z-index: -1;
  border-radius: inherit;
  background:
    radial-gradient(ellipse 34% 62% at var(--deco-spot-x) 0%, color-mix(in srgb, %ACCENT% 22%, transparent), transparent 100%),
    radial-gradient(ellipse 70% 95% at var(--deco-spot-x) 0%, color-mix(in srgb, %ACCENT% 12%, transparent), transparent 100%);
  mask-image: linear-gradient(to bottom, currentColor 20%, transparent 100%), linear-gradient(to right, transparent 0, currentColor 22%, currentColor 78%, transparent 100%);
  mask-composite: intersect;
  pointer-events: none;
}
"""

_CORNER_DOTS = """
%SEL% {
  position: relative;
  isolation: isolate;
}
%SEL%::before {
  content: "";
  position: absolute;
  inset-block-start: .6rem;
  inset-inline-end: .6rem;
  z-index: -1;
  inline-size: 5.75rem;
  block-size: 3.75rem;
  background-image: radial-gradient(circle, %ACCENT% 1.3px, transparent 1.9px);
  background-size: calc(%SIZE% * .6) calc(%SIZE% * .6);
  opacity: .5;
  mask-image: radial-gradient(circle at 100% 0, currentColor 18%, transparent 82%);
  pointer-events: none;
}
%SEL%:dir(rtl)::before {
  mask-image: radial-gradient(circle at 0 0, currentColor 18%, transparent 82%);
}
"""

_ORBIT_RINGS = """
%SEL% {
  position: relative;
  isolation: isolate;
}
%SEL%::before {
  content: "";
  position: absolute;
  inset-block-start: 0;
  inset-inline-end: 0;
  z-index: -1;
  inline-size: min(62%, 26rem);
  aspect-ratio: 1;
  background:
    radial-gradient(circle at calc(100% - 3.4rem) 3.4rem, %ACCENT% 0 .32rem, transparent .36rem),
    repeating-radial-gradient(circle at 100% 0, transparent 0 calc(2.4rem - 1px), color-mix(in srgb, %ACCENT% 36%, transparent) calc(2.4rem - 1px) 2.4rem);
  mask-image: radial-gradient(circle at 100% 0, currentColor 12%, transparent 72%);
  pointer-events: none;
}
%SEL%:dir(rtl)::before {
  background:
    radial-gradient(circle at 3.4rem 3.4rem, %ACCENT% 0 .32rem, transparent .36rem),
    repeating-radial-gradient(circle at 0 0, transparent 0 calc(2.4rem - 1px), color-mix(in srgb, %ACCENT% 36%, transparent) calc(2.4rem - 1px) 2.4rem);
  mask-image: radial-gradient(circle at 0 0, currentColor 12%, transparent 72%);
}
"""

_BLOB_GLOW = """
%SEL% {
  position: relative;
  isolation: isolate;
}
%SEL%::before {
  content: "";
  position: absolute;
  inset-block-start: 8%;
  inset-inline-end: 6%;
  z-index: -1;
  inline-size: min(44%, 24rem);
  aspect-ratio: 1.15;
  border-start-start-radius: 58% 48%;
  border-start-end-radius: 42% 58%;
  border-end-end-radius: 55% 42%;
  border-end-start-radius: 45% 52%;
  background:
    radial-gradient(circle at 32% 30%, color-mix(in srgb, %ACCENT% 70%, transparent), transparent 62%),
    radial-gradient(circle at 74% 72%, %INK%, transparent 66%),
    color-mix(in srgb, %ACCENT% 38%, transparent);
  filter: blur(2.6rem);
  opacity: .5;
  pointer-events: none;
}
%SEL%:dir(rtl)::before {
  background:
    radial-gradient(circle at 68% 30%, color-mix(in srgb, %ACCENT% 70%, transparent), transparent 62%),
    radial-gradient(circle at 26% 72%, %INK%, transparent 66%),
    color-mix(in srgb, %ACCENT% 38%, transparent);
}
"""

# A right-pointing arrow with a long shaft and an open head.
_ARROW_RIGHT = _mask(
    "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 16'>"
    "<path fill='none' stroke='black' stroke-width='2.2' stroke-linecap='round' stroke-linejoin='round' "
    "d='M2 8H21M14.5 1.8L21.2 8L14.5 14.2'/>"
    "</svg>"
)

# A ragged-edged ink wash with a soft bleed and three stray drops; the edge is blurred a little inside the SVG.
_INK_WASH = _mask(
    "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 240 44' preserveAspectRatio='none'>"
    "<filter id='b' filterUnits='userSpaceOnUse' x='-8' y='-8' width='256' height='60'>"
    "<feGaussianBlur stdDeviation='.9'/></filter>"
    "<g filter='url(#b)' fill='black'>"
    "<path d='M4 27C5 19 15 16 27 17C41 18 51 13 67 15C85 17 97 12 117 14C137 16 151 12 171 15"
    "C191 18 207 13 223 16C235 18 239 24 237 30C236 36 228 39 214 38C196 37 184 41 164 39"
    "C146 37 132 41 112 39C92 37 80 41 60 38C44 36 30 40 16 38C7 37 3 33 4 27Z'/>"
    "<path fill-opacity='.5' d='M20 40C60 44 120 43 196 41C170 36 120 39 70 38C48 37 30 38 20 40Z'/>"
    "<circle cx='9' cy='8' r='2.2'/><circle cx='230' cy='6' r='1.7'/><circle cx='237' cy='12' r='1.1'/>"
    "</g>"
    "</svg>"
)

# A tiny rising trend line with a faint area under it and a dot at its peak.
_SPARKLINE = _mask(
    "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 90 32'>"
    "<path fill='black' fill-opacity='.18' d='M3 26L16 20L28 23L42 12L56 16L70 7L84 5V30H3Z'/>"
    "<path fill='none' stroke='black' stroke-width='2.4' stroke-linecap='round' stroke-linejoin='round' "
    "d='M3 26L16 20L28 23L42 12L56 16L70 7L84 5'/>"
    "<circle cx='84' cy='5' r='3.2' fill='black'/>"
    "</svg>"
)


_GRADIENT_TEXT = """
@supports ((-webkit-background-clip: text) or (background-clip: text)) {
  %SEL% {
    inline-size: fit-content;
    max-inline-size: 100%;
    background-image: linear-gradient(100deg, %ACCENT% 0%, color-mix(in srgb, %ACCENT% 46%, currentColor) 52%, currentColor 100%);
    -webkit-background-clip: text;
    background-clip: text;
    -webkit-text-fill-color: transparent;
    -webkit-box-decoration-break: clone;
    box-decoration-break: clone;
  }
  %SEL%:dir(rtl) {
    background-image: linear-gradient(260deg, %ACCENT% 0%, color-mix(in srgb, %ACCENT% 46%, currentColor) 52%, currentColor 100%);
  }
}
@media (forced-colors: active) {
  %SEL%, %SEL%:dir(rtl) {
    background-image: none;
    -webkit-text-fill-color: currentColor;
  }
}
"""

_INK_WASH_CSS = """
%SEL% {
  position: relative;
  isolation: isolate;
  inline-size: fit-content;
  max-inline-size: 100%;
}
%SEL%::after {
  content: "";
  position: absolute;
  inset-inline: -.3em;
  inset-block-end: -.2em;
  block-size: .95em;
  z-index: -1;
  background: %ACCENT%;
  mask-image: @WASH@;
  mask-repeat: no-repeat;
  mask-size: 100% 100%;
  opacity: .42;
  pointer-events: none;
}
""".replace("@WASH@", _INK_WASH)

_TEAR_OFF_STUB = """
%SEL% {
  --deco-flip: 1;
  --deco-stub: 2.6rem;
  position: relative;
  padding-inline-end: calc(var(--deco-stub) + .9rem);
  background-image: linear-gradient(color-mix(in srgb, currentColor 11%, transparent), color-mix(in srgb, currentColor 11%, transparent));
  background-repeat: no-repeat;
  background-size: var(--deco-stub) 100%;
  background-position: 100% 0;
  mask-image:
    radial-gradient(circle at calc(100% - var(--deco-stub)) 0, transparent 0 .42rem, currentColor calc(.42rem + .75px)),
    radial-gradient(circle at calc(100% - var(--deco-stub)) 100%, transparent 0 .42rem, currentColor calc(.42rem + .75px));
  mask-composite: intersect;
}
%SEL%:dir(rtl) {
  --deco-flip: -1;
  background-position: 0 0;
  mask-image:
    radial-gradient(circle at var(--deco-stub) 0, transparent 0 .42rem, currentColor calc(.42rem + .75px)),
    radial-gradient(circle at var(--deco-stub) 100%, transparent 0 .42rem, currentColor calc(.42rem + .75px));
}
%SEL%::before {
  content: "";
  position: absolute;
  inset-block: 0;
  inset-inline-end: calc((var(--deco-stub) - 1rem) / 2);
  inline-size: 1rem;
  block-size: .7rem;
  margin-block: auto;
  background: currentColor;
  mask-image: @ARROW@;
  mask-repeat: no-repeat;
  mask-size: contain;
  mask-position: center;
  opacity: .85;
  scale: var(--deco-flip) 1;
  pointer-events: none;
  transition: translate .26s cubic-bezier(.2, .7, .2, 1);
}
%SEL%::after {
  content: "";
  position: absolute;
  inset-block: .62rem;
  inset-inline-end: calc(var(--deco-stub) - .75px);
  inline-size: 1.5px;
  background: repeating-linear-gradient(to bottom, currentColor 0 3px, transparent 3px 7px);
  opacity: .5;
  pointer-events: none;
}
%SEL%:is(:hover, :focus-visible)::before {
  translate: calc(var(--deco-flip) * .24rem) 0;
}
%SEL%:focus-visible {
  outline: 2px solid currentColor;
  outline-offset: -5px;
}
@media (prefers-reduced-motion: reduce) {
  %SEL%::before { transition: none; }
}
""".replace("@ARROW@", _ARROW_RIGHT)

_BORDER_GLINT = """
%SEL% {
  position: relative;
}
%SEL%::before {
  content: "";
  position: absolute;
  inset: -1px;
  padding: 1.5px;
  border-radius: inherit;
  background-image:
    linear-gradient(105deg, transparent 0 34%, color-mix(in srgb, %ACCENT% 45%, currentColor) 50%, transparent 66% 100%),
    linear-gradient(color-mix(in srgb, %ACCENT% 20%, transparent), color-mix(in srgb, %ACCENT% 20%, transparent));
  background-repeat: no-repeat;
  background-size: 300% 100%, 100% 100%;
  background-position: 100% 0, 0 0;
  mask-image: linear-gradient(currentColor 0 0), linear-gradient(currentColor 0 0);
  mask-clip: content-box, border-box;
  mask-composite: exclude;
  pointer-events: none;
}
%SEL%:dir(rtl)::before {
  background-image:
    linear-gradient(255deg, transparent 0 34%, color-mix(in srgb, %ACCENT% 45%, currentColor) 50%, transparent 66% 100%),
    linear-gradient(color-mix(in srgb, %ACCENT% 20%, transparent), color-mix(in srgb, %ACCENT% 20%, transparent));
}
%SEL%:is(:hover, :focus-visible, :focus-within)::before {
  animation: deco-border-glint 2.8s ease-in-out infinite;
}
%SEL%:dir(rtl):is(:hover, :focus-visible, :focus-within)::before {
  animation-direction: reverse;
}
@keyframes deco-border-glint {
  from { background-position: 100% 0, 0 0; }
  to { background-position: 0 0, 0 0; }
}
@media (prefers-reduced-motion: reduce) {
  %SEL%:is(:hover, :focus-visible, :focus-within)::before { animation: none; background-position: 50% 0, 0 0; }
}
"""

_SCROLL_PROGRESS = """
%SEL%::before {
  content: "";
  position: fixed;
  inset-block-start: 0;
  inset-inline: 0;
  block-size: 3px;
  z-index: 100;
  background: %ACCENT%;
  box-shadow: 0 0 .5rem color-mix(in srgb, %ACCENT% 55%, transparent);
  transform-origin: 0 50%;
  scale: 0 1;
  pointer-events: none;
  animation: deco-scroll-progress linear both;
  animation-timeline: scroll(root block);
}
%SEL%:dir(rtl)::before {
  transform-origin: 100% 50%;
}
@keyframes deco-scroll-progress {
  to { scale: 1 1; }
}
@supports not (animation-timeline: scroll()) {
  %SEL%::before { display: none; }
}
@media (prefers-reduced-motion: reduce) {
  %SEL%::before { animation: none; display: none; }
}
"""

_STEP_MARKERS = """
%SEL% {
  list-style: none;
  margin-inline: 0;
  padding-inline: 0;
  counter-reset: deco-step;
}
%SEL% > li {
  position: relative;
  counter-increment: deco-step;
  min-block-size: 2rem;
  padding-inline-start: 3rem;
  padding-block-end: 1.5rem;
}
%SEL% > li:last-child {
  padding-block-end: 0;
}
%SEL% > li::before {
  content: counter(deco-step) / "";
  position: absolute;
  inset-block-start: 0;
  inset-inline-start: 0;
  display: grid;
  place-items: center;
  inline-size: 2rem;
  block-size: 2rem;
  border: 1.5px solid color-mix(in srgb, %ACCENT% 70%, transparent);
  border-radius: 50%;
  background: %SOFT%;
  color: %ACCENT%;
  font-size: .85rem;
  font-weight: 600;
  line-height: 1;
  font-variant-numeric: tabular-nums;
  pointer-events: none;
}
%SEL% > li:not(:last-child)::after {
  content: "";
  position: absolute;
  inset-inline-start: calc(1rem - .5px);
  inset-block: 2.45rem .45rem;
  inline-size: 1px;
  background: linear-gradient(to bottom, color-mix(in srgb, %ACCENT% 50%, transparent), %INK%);
  pointer-events: none;
}
"""

_STAT_SPARKLINE = """
%SEL%::after {
  content: "";
  display: inline-block;
  inline-size: 2.6em;
  block-size: .9em;
  margin-inline-start: .55em;
  vertical-align: -.06em;
  background: %ACCENT%;
  mask-image: @SPARK@;
  mask-repeat: no-repeat;
  mask-size: contain;
  mask-position: center;
  opacity: .85;
}
""".replace("@SPARK@", _SPARKLINE)

_GHOST_NUMERAL = """
%SEL% {
  position: relative;
  isolation: isolate;
  counter-increment: deco-ghost;
}
%SEL%::before {
  content: counter(deco-ghost, decimal-leading-zero) / "";
  position: absolute;
  inset-block: 0;
  inset-inline-end: .75rem;
  z-index: -1;
  overflow: hidden;
  font-size: clamp(4.5rem, 11vw, 8rem);
  font-weight: 800;
  line-height: .8;
  letter-spacing: -.04em;
  font-variant-numeric: lining-nums tabular-nums;
  color: %SOFT%;
  -webkit-text-stroke: 1px color-mix(in srgb, %ACCENT% 20%, transparent);
  pointer-events: none;
}
"""

_CORNER_RIBBON = """
%SEL% {
  position: relative;
}
%SEL%::after {
  content: "";
  position: absolute;
  inset-block-start: -1px;
  inset-inline-end: -1px;
  inline-size: 4.25rem;
  aspect-ratio: 1;
  border-start-end-radius: inherit;
  background: linear-gradient(to bottom left, transparent 0 18%, %ACCENT% 18% 21%, color-mix(in srgb, %ACCENT% 62%, %PAPER%) 21% 25.5%, %ACCENT% 25.5% 35%, transparent 35%);
  filter: drop-shadow(0 .08rem .1rem color-mix(in srgb, currentColor 22%, transparent));
  pointer-events: none;
}
%SEL%:dir(rtl)::after {
  background: linear-gradient(to bottom right, transparent 0 18%, %ACCENT% 18% 21%, color-mix(in srgb, %ACCENT% 62%, %PAPER%) 21% 25.5%, %ACCENT% 25.5% 35%, transparent 35%);
}
"""

_SHEEN_SWEEP = """
%SEL% {
  background-image: linear-gradient(105deg, transparent 45%, color-mix(in srgb, %ACCENT% 9%, transparent) 48%, color-mix(in srgb, %ACCENT% 20%, transparent) 50%, color-mix(in srgb, %ACCENT% 9%, transparent) 52%, transparent 55%);
  background-repeat: no-repeat;
  background-size: 220% 100%;
  background-position: 100% 0;
}
%SEL%:is(:hover, :focus-within) {
  background-position: 0 0;
  transition: background-position 1.2s cubic-bezier(.4, .1, .3, 1);
}
%SEL%:dir(rtl) {
  background-image: linear-gradient(255deg, transparent 45%, color-mix(in srgb, %ACCENT% 9%, transparent) 48%, color-mix(in srgb, %ACCENT% 20%, transparent) 50%, color-mix(in srgb, %ACCENT% 9%, transparent) 52%, transparent 55%);
  background-position: 0 0;
}
%SEL%:dir(rtl):is(:hover, :focus-within) {
  background-position: 100% 0;
}
@media (prefers-reduced-motion: reduce) {
  %SEL%:is(:hover, :focus-within) { transition: none; background-position: 100% 0; }
  %SEL%:dir(rtl):is(:hover, :focus-within) { transition: none; background-position: 0 0; }
}
"""


# A six-spoke asterisk drawn with round strokes.
_STAR = _mask(
    "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'>"
    "<path fill='none' stroke='black' stroke-width='3' stroke-linecap='round' "
    "d='M12 2.5V21.5M3.8 7.25L20.2 16.75M3.8 16.75L20.2 7.25'/>"
    "</svg>"
)

_DOUBLE_UNDERLINE = """
%SEL% {
  text-decoration: none;
  inline-size: fit-content;
  max-inline-size: 100%;
  padding-block-end: .34em;
  background-image:
    linear-gradient(%ACCENT%, %ACCENT%),
    linear-gradient(color-mix(in srgb, %ACCENT% 55%, transparent), color-mix(in srgb, %ACCENT% 55%, transparent));
  background-repeat: no-repeat;
  background-size: 100% max(1.5px, .06em), 100% max(1px, .04em);
  background-position: 0 100%, 0 calc(100% - .17em);
  -webkit-box-decoration-break: clone;
  box-decoration-break: clone;
}
"""

_FULL_STOP_DOT = """
%SEL%::after {
  content: "";
  display: inline-block;
  inline-size: .2em;
  block-size: .2em;
  margin-inline-start: .07em;
  border-radius: .04em;
  background: %ACCENT%;
}
"""

_KEYLINE_SELECTION = """
%SEL% {
  text-decoration: none;
  inline-size: fit-content;
  max-inline-size: 100%;
  padding-block: .06em;
  padding-inline: .2em;
  margin-inline: -.2em;
  border-radius: .1em;
  box-shadow: 0 0 0 1px color-mix(in srgb, %ACCENT% 60%, transparent);
  background-image:
    linear-gradient(%ACCENT%, %ACCENT%), linear-gradient(%ACCENT%, %ACCENT%),
    linear-gradient(%ACCENT%, %ACCENT%), linear-gradient(%ACCENT%, %ACCENT%);
  background-repeat: no-repeat;
  background-size: .2em .2em;
  background-position: 0 0, 100% 0, 0 100%, 100% 100%;
  -webkit-box-decoration-break: clone;
  box-decoration-break: clone;
}
"""

_DIAGONAL_STRIKE = """
%SEL% {
  text-decoration: none;
  inline-size: fit-content;
  max-inline-size: 100%;
  padding-inline: .14em;
  margin-inline: -.14em;
  background-image: linear-gradient(to bottom right, transparent calc(50% - .8px), %ACCENT% calc(50% - .8px), %ACCENT% calc(50% + .8px), transparent calc(50% + .8px));
  background-repeat: no-repeat;
  -webkit-box-decoration-break: clone;
  box-decoration-break: clone;
}
%SEL%:dir(rtl) {
  background-image: linear-gradient(to bottom left, transparent calc(50% - .8px), %ACCENT% calc(50% - .8px), %ACCENT% calc(50% + .8px), transparent calc(50% + .8px));
}
"""

_LABEL_TAB = """
%SEL% {
  inline-size: fit-content;
  max-inline-size: 100%;
  padding-block: .42em .34em;
  padding-inline: .95em;
  border-start-start-radius: .5em;
  border-start-end-radius: .5em;
  border-block-end: 2px solid %ACCENT%;
  background: linear-gradient(to bottom, transparent, %SOFT%);
  font-size: .8em;
  font-weight: 600;
  letter-spacing: .14em;
  line-height: 1.2;
  text-transform: uppercase;
}
%SEL%:is(:lang(ar), :lang(fa), :lang(ur), :lang(ps), :lang(ckb)) {
  letter-spacing: 0;
  text-transform: none;
}
"""

_HEADING_STAR = """
%SEL%::after {
  content: "";
  display: inline-block;
  inline-size: .48em;
  block-size: .48em;
  margin-inline-start: .08em;
  vertical-align: .3em;
  background: %ACCENT%;
  mask-image: @STAR@;
  mask-repeat: no-repeat;
  mask-size: contain;
  mask-position: center;
}
""".replace("@STAR@", _STAR)

_SLANT_BARS = """
%SEL%::before {
  content: "";
  display: inline-block;
  inline-size: .78em;
  block-size: .78em;
  margin-inline-end: .42em;
  vertical-align: -.04em;
  background:
    linear-gradient(color-mix(in srgb, %ACCENT% 45%, transparent), color-mix(in srgb, %ACCENT% 45%, transparent)) 0 0 / .26em 100% no-repeat,
    linear-gradient(%ACCENT%, %ACCENT%) .52em 0 / .26em 100% no-repeat;
  transform: skewX(-18deg);
}
%SEL%:dir(rtl)::before {
  background-position: 100% 0, calc(100% - .52em) 0;
  transform: skewX(18deg);
}
"""

_TINT_WIPE_LINK = """
%SEL% {
  text-decoration: none;
  padding-inline: .14em;
  margin-inline: -.14em;
  border-radius: .2em;
  background-image:
    linear-gradient(color-mix(in srgb, %ACCENT% 16%, transparent), color-mix(in srgb, %ACCENT% 16%, transparent)),
    linear-gradient(color-mix(in srgb, %ACCENT% 55%, transparent), color-mix(in srgb, %ACCENT% 55%, transparent));
  background-repeat: no-repeat;
  background-size: 0% 100%, 100% 1px;
  background-position: 100% 0, 0 100%;
  -webkit-box-decoration-break: clone;
  box-decoration-break: clone;
  transition: background-size .4s cubic-bezier(.2, .7, .2, 1);
}
%SEL%:is(:hover, :focus-visible) {
  background-size: 100% 100%, 100% 1px;
  background-position: 0 0, 0 100%;
}
%SEL%:dir(rtl) {
  background-position: 0 0, 0 100%;
}
%SEL%:dir(rtl):is(:hover, :focus-visible) {
  background-position: 100% 0, 0 100%;
}
@media (prefers-reduced-motion: reduce) {
  %SEL% { transition: none; }
}
"""

_LINK_ARROW = """
%SEL% {
  --deco-flip: 1;
}
%SEL%:dir(rtl) {
  --deco-flip: -1;
}
%SEL%::after {
  content: "";
  display: inline-block;
  inline-size: 1em;
  block-size: .7em;
  margin-inline-start: .35em;
  vertical-align: -.02em;
  background: currentColor;
  mask-image: @ARROW_RIGHT@;
  mask-repeat: no-repeat;
  mask-size: contain;
  mask-position: center;
  scale: var(--deco-flip) 1;
  transition: translate .28s cubic-bezier(.2, .7, .2, 1);
}
%SEL%:is(:hover, :focus-visible)::after {
  translate: calc(var(--deco-flip) * .32em) 0;
}
@media (prefers-reduced-motion: reduce) {
  %SEL%::after { transition: none; }
}
""".replace("@ARROW_RIGHT@", _ARROW_RIGHT)

_TWO_TONE_FOCUS = """
%SEL%:focus-visible,
%SEL% :focus-visible {
  outline: 2px solid %ACCENT%;
  outline-offset: 2px;
  box-shadow: 0 0 0 2px %PAPER%;
}
"""

_INNER_KEYLINE_BUTTON = """
%SEL% {
  outline: 1px solid color-mix(in srgb, currentColor 40%, transparent);
  outline-offset: -4px;
  transition: outline-color .25s ease, outline-offset .25s ease;
}
%SEL%:hover {
  outline-color: color-mix(in srgb, currentColor 72%, transparent);
  outline-offset: -3px;
}
%SEL%:focus-visible {
  outline: 2px solid %ACCENT%;
  outline-offset: 3px;
}
@media (prefers-reduced-motion: reduce) {
  %SEL% { transition: none; }
}
"""

_TACTILE_PRESS = """
%SEL% {
  box-shadow:
    inset 0 1px 0 color-mix(in srgb, currentColor 18%, transparent),
    0 1px 2px color-mix(in srgb, var(--ui-text, CanvasText) 22%, transparent),
    0 .5rem .9rem -.6rem color-mix(in srgb, var(--ui-text, CanvasText) 38%, transparent);
  transition: translate .16s ease, box-shadow .16s ease;
}
%SEL%:is(:hover, :focus-visible) {
  translate: 0 -1px;
  box-shadow:
    inset 0 1px 0 color-mix(in srgb, currentColor 24%, transparent),
    0 2px 3px color-mix(in srgb, var(--ui-text, CanvasText) 22%, transparent),
    0 .8rem 1.2rem -.7rem color-mix(in srgb, var(--ui-text, CanvasText) 44%, transparent);
}
%SEL%:focus-visible {
  outline: 2px solid %ACCENT%;
  outline-offset: 3px;
}
%SEL%:active {
  translate: 0 1px;
  box-shadow: inset 0 .2rem .45rem color-mix(in srgb, var(--ui-text, CanvasText) 32%, transparent);
}
@media (prefers-reduced-motion: reduce) {
  %SEL% { transition: none; }
  %SEL%:is(:hover, :focus-visible), %SEL%:active { translate: none; }
}
"""

_LIFT_SHADOW = """
%SEL% {
  box-shadow:
    0 1px 2px color-mix(in srgb, var(--ui-text, CanvasText) 8%, transparent),
    0 .3rem .8rem -.5rem color-mix(in srgb, var(--ui-text, CanvasText) 16%, transparent);
  transition: translate .3s cubic-bezier(.2, .7, .2, 1), box-shadow .3s ease;
}
%SEL%:is(:hover, :focus-within) {
  translate: 0 -.25rem;
  box-shadow:
    0 2px 4px color-mix(in srgb, var(--ui-text, CanvasText) 7%, transparent),
    0 .9rem 1.4rem -.7rem color-mix(in srgb, var(--ui-text, CanvasText) 22%, transparent),
    0 1.8rem 2.8rem -1.1rem color-mix(in srgb, %ACCENT% 30%, transparent);
}
@media (prefers-reduced-motion: reduce) {
  %SEL% { transition: none; }
  %SEL%:is(:hover, :focus-within) { translate: none; }
}
"""

_START_STRIPE = """
%SEL% {
  position: relative;
}
%SEL%::before {
  content: "";
  position: absolute;
  inset-inline-start: 0;
  inset-block: 1.1rem;
  inline-size: 3px;
  border-start-end-radius: 3px;
  border-end-end-radius: 3px;
  background: %ACCENT%;
  pointer-events: none;
  transition: inset-block .3s cubic-bezier(.2, .7, .2, 1);
}
%SEL%:is(:hover, :focus-within)::before {
  inset-block: .6rem;
}
@media (prefers-reduced-motion: reduce) {
  %SEL%::before { transition: none; }
}
"""

_CARD_INDEX = """
%SEL% {
  position: relative;
  counter-increment: deco-card;
}
%SEL%::before {
  content: counter(deco-card, decimal-leading-zero) / "";
  position: absolute;
  inset-block-start: .8rem;
  inset-inline-end: 1rem;
  font: 600 .72rem/1 ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  font-variant-numeric: tabular-nums;
  letter-spacing: .1em;
  color: %ACCENT%;
  opacity: .85;
  pointer-events: none;
}
"""

_EDGE_LIGHT = """
%SEL% {
  position: relative;
  isolation: isolate;
}
%SEL%::before {
  content: "";
  position: absolute;
  inset-block-start: 0;
  inset-inline: 0;
  block-size: min(100%, 9rem);
  z-index: -1;
  border-radius: inherit;
  background:
    linear-gradient(90deg, transparent 0, %ACCENT% 32%, transparent 82%) 0 0 / 100% 1px no-repeat,
    radial-gradient(ellipse 58% 100% at 32% 0, color-mix(in srgb, %ACCENT% 20%, transparent), transparent 72%);
  pointer-events: none;
}
%SEL%:dir(rtl)::before {
  background:
    linear-gradient(270deg, transparent 0, %ACCENT% 32%, transparent 82%) 0 0 / 100% 1px no-repeat,
    radial-gradient(ellipse 58% 100% at 68% 0, color-mix(in srgb, %ACCENT% 20%, transparent), transparent 72%);
}
"""

_ROW_MARKER = """
%SEL% tbody tr > * {
  transition: background-color .2s ease;
}
%SEL% tbody tr:is(:hover, :focus-within) > * {
  background-color: %SOFT%;
}
%SEL% tbody tr:is(:hover, :focus-within) > :first-child {
  box-shadow: inset 3px 0 0 %ACCENT%;
}
%SEL%:dir(rtl) tbody tr:is(:hover, :focus-within) > :first-child {
  box-shadow: inset -3px 0 0 %ACCENT%;
}
@media (prefers-reduced-motion: reduce) {
  %SEL% tbody tr > * { transition: none; }
}
"""

_PROGRESS_HAIRLINE = """
%SEL% {
  inline-size: fit-content;
  min-inline-size: 7rem;
  max-inline-size: 100%;
  padding-block-end: .55em;
  background-image:
    radial-gradient(circle at calc(100% - 3px) 50%, %ACCENT% 0 2.5px, transparent 3px),
    linear-gradient(%ACCENT%, %ACCENT%),
    linear-gradient(%INK%, %INK%);
  background-repeat: no-repeat;
  background-size: var(--deco-progress, 64%) 6px, var(--deco-progress, 64%) 2px, 100% 1px;
  background-position: 0 100%, 0 calc(100% - 2px), 0 100%;
}
%SEL%:dir(rtl) {
  background-image:
    radial-gradient(circle at 3px 50%, %ACCENT% 0 2.5px, transparent 3px),
    linear-gradient(%ACCENT%, %ACCENT%),
    linear-gradient(%INK%, %INK%);
  background-position: 100% 100%, 100% calc(100% - 2px), 0 100%;
}
"""

_GUIDE_LINES = """
%SEL% {
  position: relative;
  isolation: isolate;
}
%SEL%::before {
  content: "";
  position: absolute;
  inset-block: 0;
  inset-inline: 0;
  inline-size: min(100% - 2rem, var(--deco-measure, 72rem));
  margin-inline: auto;
  z-index: -1;
  border-inline: 1px solid color-mix(in srgb, currentColor 22%, transparent);
  mask-image: linear-gradient(to bottom, transparent, currentColor 16%, currentColor 84%, transparent);
  pointer-events: none;
}
%SEL%::after {
  content: "";
  position: absolute;
  inset-block: 0;
  inset-inline: 0;
  inline-size: calc(min(100% - 2rem, var(--deco-measure, 72rem)) + 10px);
  margin-inline: auto;
  z-index: -1;
  background:
    linear-gradient(%ACCENT%, %ACCENT%) left 0 top calc(1.4rem + 5px) / 11px 1px no-repeat,
    linear-gradient(%ACCENT%, %ACCENT%) left 5px top 1.4rem / 1px 11px no-repeat,
    linear-gradient(%ACCENT%, %ACCENT%) right 0 top calc(1.4rem + 5px) / 11px 1px no-repeat,
    linear-gradient(%ACCENT%, %ACCENT%) right 5px top 1.4rem / 1px 11px no-repeat,
    linear-gradient(%ACCENT%, %ACCENT%) left 0 bottom calc(1.4rem + 5px) / 11px 1px no-repeat,
    linear-gradient(%ACCENT%, %ACCENT%) left 5px bottom 1.4rem / 1px 11px no-repeat,
    linear-gradient(%ACCENT%, %ACCENT%) right 0 bottom calc(1.4rem + 5px) / 11px 1px no-repeat,
    linear-gradient(%ACCENT%, %ACCENT%) right 5px bottom 1.4rem / 1px 11px no-repeat;
  opacity: .6;
  pointer-events: none;
}
"""

_HORIZON_HALO = """
%SEL% {
  position: relative;
  isolation: isolate;
}
%SEL%::before {
  content: "";
  position: absolute;
  inset-block-start: 0;
  inset-inline: 0;
  inline-size: min(100%, 64rem);
  block-size: min(100%, 30rem);
  margin-inline: auto;
  z-index: -1;
  background:
    radial-gradient(ellipse 46% 74% at 50% 0, transparent 0 63%, color-mix(in srgb, %ACCENT% 30%, transparent) 64%, color-mix(in srgb, %ACCENT% 9%, transparent) 70%, transparent 82%),
    radial-gradient(ellipse 62% 100% at 50% 0, color-mix(in srgb, %ACCENT% 12%, transparent), transparent 72%);
  mask-image: linear-gradient(to bottom, currentColor 55%, transparent 100%);
  pointer-events: none;
}
"""


DECORATIONS = (
    Decoration(
        id="marker-highlight",
        family="accents",
        kind="highlight",
        name="Marker highlight",
        description=(
            "A soft highlighter band behind the lower part of heading text. On an inline word "
            "inside a heading (em, mark) it repeats on every wrapped line; on a block heading "
            "it sits behind the last line."
        ),
        css=_MARKER_HIGHLIGHT,
        uses=("background",),
        targets=("heading",),
    ),
    Decoration(
        id="squiggle-link",
        family="accents",
        kind="accent",
        name="Squiggle link",
        description="A wavy accent underline under links that straightens on hover and focus.",
        css=_SQUIGGLE_LINK,
        uses=("text-decoration",),
        targets=("link",),
    ),
    Decoration(
        id="grow-underline",
        family="accents",
        kind="accent",
        name="Growing underline",
        description=(
            "A hairline underline whose accent line grows from the centre on hover and keyboard "
            "focus. On a nav bar it runs under the whole bar and grows when a link inside has "
            "keyboard focus."
        ),
        css=_GROW_UNDERLINE,
        uses=("background",),
        targets=("link", "nav"),
        motion=True,
    ),
    Decoration(
        id="hand-underline",
        family="accents",
        kind="highlight",
        name="Hand-drawn underline",
        description=(
            "A tapered brush stroke under a heading, with a faint dry-brush line beneath it; "
            "the heading shrinks to its text."
        ),
        css=_HAND_UNDERLINE,
        uses=("::after", "text-decoration"),
        targets=("heading",),
    ),
    Decoration(
        id="hatched-highlight",
        family="accents",
        kind="highlight",
        name="Hatched highlight",
        description=(
            "Fine diagonal hatching behind the lower part of text, like a pencil-shaded "
            "highlight."
        ),
        css=_HATCHED_HIGHLIGHT,
        uses=("background",),
        targets=("heading", "link"),
    ),
    Decoration(
        id="pill-tag",
        family="accents",
        kind="accent",
        name="Pill tag",
        description="An eyebrow or kicker turned into a tinted pill with a small accent dot.",
        css=_PILL_TAG,
        uses=("background", "border", "::before"),
        targets=("heading",),
    ),
    Decoration(
        id="heading-brackets",
        family="accents",
        kind="accent",
        name="Heading brackets",
        description=(
            "Square brackets drawn in accent around a heading, built from background lines "
            "only; adds a little padding inside the brackets."
        ),
        css=_HEADING_BRACKETS,
        uses=("background",),
        targets=("heading",),
    ),
    Decoration(
        id="focus-glow",
        family="accents",
        kind="accent",
        name="Focus glow",
        description="A soft accent glow on button hover and a clear accent ring on keyboard focus.",
        css=_FOCUS_GLOW,
        uses=("box-shadow", "outline"),
        targets=("button",),
        motion=True,
    ),
    Decoration(
        id="circled-word",
        family="accents",
        kind="highlight",
        name="Circled word",
        description=(
            "A loose hand-drawn loop around one short word or heading; use it on a single line, "
            "not on wrapped text."
        ),
        css=_CIRCLED_WORD,
        uses=("::after",),
        targets=("heading",),
    ),
    Decoration(
        id="dog-ear",
        family="accents",
        kind="accent",
        name="Dog-eared corner",
        description=(
            "A folded paper corner at a card's top corner, with the corner cut away. Assumes "
            "the card sits on the page surface (the --deco-paper token) and has a border of 1px "
            "or less."
        ),
        css=_DOG_EAR,
        uses=("::after",),
        targets=("card",),
    ),
    Decoration(
        id="gradient-hairline",
        family="accents",
        kind="accent",
        name="Gradient hairline",
        description=(
            "A 1px border that glows in the accent colour at one corner and fades along the "
            "card edge."
        ),
        css=_GRADIENT_HAIRLINE,
        uses=("::before",),
        targets=("card",),
    ),
    Decoration(
        id="tape-strip",
        family="accents",
        kind="accent",
        name="Washi tape",
        description=(
            "A strip of translucent washi tape across a figure's top edge; a figure with "
            "overflow hidden clips the overhang."
        ),
        css=_TAPE_STRIP,
        uses=("::before",),
        targets=("figure",),
    ),
    Decoration(
        id="spotlight",
        family="accents",
        kind="accent",
        name="Hero spotlight",
        description="A soft cone of accent light falling from the top of a hero, behind the heading.",
        css=_SPOTLIGHT,
        uses=("::before",),
        targets=("hero",),
    ),
    Decoration(
        id="corner-dots",
        family="accents",
        kind="accent",
        name="Corner dot patch",
        description=(
            "A small patch of fine dots in a card or hero corner that fades out toward the "
            "content."
        ),
        css=_CORNER_DOTS,
        uses=("::before",),
        targets=("card", "hero"),
    ),
    Decoration(
        id="orbit-rings",
        family="accents",
        kind="accent",
        name="Orbit rings",
        description=(
            "Concentric hairline rings radiating from a hero's top corner, with one small "
            "planet dot."
        ),
        css=_ORBIT_RINGS,
        uses=("::before",),
        targets=("hero",),
    ),
    Decoration(
        id="sparkle-marks",
        family="accents",
        kind="accent",
        name="Sparkle marks",
        description="Three four-point sparkles in a hero's top corner that twinkle very slowly.",
        css=_SPARKLE_MARKS,
        uses=("::before",),
        targets=("hero",),
        motion=True,
    ),
    Decoration(
        id="geometry-cluster",
        family="accents",
        kind="accent",
        name="Floating geometry",
        description=(
            "A loose cluster of rings, dots, a plus and a triangle outline that drifts in a "
            "hero's lower corner."
        ),
        css=_GEOMETRY_CLUSTER,
        uses=("::before",),
        targets=("hero",),
        motion=True,
    ),
    Decoration(
        id="blob-glow",
        family="accents",
        kind="accent",
        name="Blob glow",
        description=(
            "A large soft organic blob of accent light behind a hero's visual side, heavily "
            "blurred."
        ),
        css=_BLOB_GLOW,
        uses=("::before",),
        targets=("hero",),
    ),
    Decoration(
        id="arrow-doodle",
        family="accents",
        kind="accent",
        name="Arrow doodle",
        description="A relaxed hand-drawn arrow beside a call-to-action that points back at the button.",
        css=_ARROW_DOODLE,
        uses=("::after",),
        targets=("button",),
        motion=True,
    ),
    Decoration(
        id="sticker-burst",
        family="accents",
        kind="accent",
        name="Sticker seal",
        description=(
            "A scalloped seal with a sparkle cut-out stuck on a card's top corner; it turns a "
            "little on hover."
        ),
        css=_STICKER_BURST,
        uses=("::after",),
        targets=("card",),
        motion=True,
    ),
    Decoration(
        id="double-underline",
        family="accents",
        kind="highlight",
        name="Double underline",
        description=(
            "Two fine accent lines under text, a classic editorial emphasis; inline words repeat it "
            "on every wrapped line. A block heading shrinks to its text."
        ),
        css=_DOUBLE_UNDERLINE,
        uses=("background", "text-decoration"),
        targets=("heading", "link"),
    ),
    Decoration(
        id="full-stop-dot",
        family="accents",
        kind="accent",
        name="Accent full stop",
        description=(
            "A small accent square after the last word of a heading, like a coloured full stop; use "
            "it on headings that end without punctuation."
        ),
        css=_FULL_STOP_DOT,
        uses=("::after",),
        targets=("heading",),
    ),
    Decoration(
        id="gradient-text",
        family="accents",
        kind="highlight",
        name="Gradient text",
        description=(
            "Heading text filled with a gradient that starts in the accent and settles into the "
            "text colour, so contrast never drops below the accent's own. Browsers without "
            "background-clip: text keep the plain text colour, and forced-colors mode drops the "
            "fill. Best on an inline word (em, span) or a heading that fits its text."
        ),
        css=_GRADIENT_TEXT,
        uses=("background",),
        targets=("heading",),
    ),
    Decoration(
        id="keyline-selection",
        family="accents",
        kind="highlight",
        name="Selection keyline",
        description=(
            "A hairline box around a word with four small corner squares, like a selection in a "
            "design tool."
        ),
        css=_KEYLINE_SELECTION,
        uses=("box-shadow", "background", "text-decoration"),
        targets=("heading", "link"),
    ),
    Decoration(
        id="ink-wash",
        family="accents",
        kind="highlight",
        name="Ink wash",
        description=(
            "A translucent wash of ink bleeding behind the lower half of a heading, with a ragged "
            "soft edge and a few stray drops; the heading shrinks to its text. Use it on a single "
            "line, not on wrapped text."
        ),
        css=_INK_WASH_CSS,
        uses=("::after", "mask"),
        targets=("heading",),
    ),
    Decoration(
        id="diagonal-strike",
        family="accents",
        kind="highlight",
        name="Diagonal strike",
        description=(
            "A fine accent slash through a short value such as a superseded price; it deliberately "
            "crosses the text, so keep it to values that are no longer true."
        ),
        css=_DIAGONAL_STRIKE,
        uses=("background", "text-decoration"),
        targets=("heading", "link"),
    ),
    Decoration(
        id="label-tab",
        family="accents",
        kind="accent",
        name="Label tab",
        description=(
            "An eyebrow or kicker set as a small-caps tab that sits on an accent rule, like a folder "
            "tab."
        ),
        css=_LABEL_TAB,
        uses=("background", "border"),
        targets=("heading",),
    ),
    Decoration(
        id="heading-star",
        family="accents",
        kind="accent",
        name="Heading asterisk",
        description=(
            "A small six-spoke asterisk raised after the last word of a heading, like a footnote "
            "mark."
        ),
        css=_HEADING_STAR,
        uses=("::after", "mask"),
        targets=("heading",),
    ),
    Decoration(
        id="slant-bars",
        family="accents",
        kind="accent",
        name="Slanted bars",
        description=(
            "Two slanted accent bars before a heading, one solid and one faint, like a speed stripe; "
            "mirrored for right-to-left."
        ),
        css=_SLANT_BARS,
        uses=("::before",),
        targets=("heading",),
    ),
    Decoration(
        id="tint-wipe-link",
        family="accents",
        kind="accent",
        name="Tint wipe link",
        description=(
            "A soft accent tint that wipes across a link from its start to its end on hover and "
            "keyboard focus, and leaves toward the end."
        ),
        css=_TINT_WIPE_LINK,
        uses=("background", "text-decoration"),
        targets=("link",),
        motion=True,
    ),
    Decoration(
        id="link-arrow",
        family="accents",
        kind="accent",
        name="Link arrow",
        description=(
            "A clean arrow after a link or button that slides toward the end on hover and keyboard "
            "focus. The arrow takes the text colour, so it shows on a filled button; flipped for "
            "right-to-left."
        ),
        css=_LINK_ARROW,
        uses=("::after", "mask"),
        targets=("link", "button"),
        motion=True,
    ),
    Decoration(
        id="two-tone-focus",
        family="accents",
        kind="accent",
        name="Two-tone focus ring",
        description=(
            "A keyboard focus ring in two tones, an accent line with a paper-coloured gap inside it, "
            "so it stays visible on any background."
        ),
        css=_TWO_TONE_FOCUS,
        uses=("outline", "box-shadow"),
        targets=("link", "button", "nav"),
    ),
    Decoration(
        id="inner-keyline-button",
        family="accents",
        kind="accent",
        name="Inner keyline button",
        description=(
            "A hairline ring set inside a button, like stitching, that tightens on hover; keyboard "
            "focus gets a clear accent ring outside."
        ),
        css=_INNER_KEYLINE_BUTTON,
        uses=("outline",),
        targets=("button",),
        motion=True,
    ),
    Decoration(
        id="tactile-press",
        family="accents",
        kind="accent",
        name="Tactile press",
        description=(
            "A button with a faint top highlight and soft contact shadow that lifts on hover or "
            "keyboard focus, draws an accent ring on focus, and sinks with an inset shadow when "
            "pressed."
        ),
        css=_TACTILE_PRESS,
        uses=("box-shadow", "outline"),
        targets=("button",),
        motion=True,
    ),
    Decoration(
        id="tear-off-stub",
        family="accents",
        kind="accent",
        name="Tear-off stub",
        description=(
            "A ticket-stub button: a perforated dashed line and two half-round bites set a tinted "
            "stub with an arrow at the button's end edge, and the arrow nudges on hover. Adds end "
            "padding for the stub. Masks the button, so keyboard focus is drawn as an inner ring."
        ),
        css=_TEAR_OFF_STUB,
        uses=("mask", "background", "::before", "::after", "outline"),
        targets=("button",),
        motion=True,
    ),
    Decoration(
        id="border-glint",
        family="accents",
        kind="accent",
        name="Border glint",
        description=(
            "A faint accent hairline around a button or card; on hover and focus a glint of light "
            "travels around its edge, from the start side to the end side."
        ),
        css=_BORDER_GLINT,
        uses=("::before", "mask"),
        targets=("card", "button"),
        motion=True,
    ),
    Decoration(
        id="lift-shadow",
        family="accents",
        kind="accent",
        name="Lifted card",
        description=(
            "A card that rises a quarter rem on hover or when something inside has focus, with a "
            "layered shadow that gains a tint of the accent."
        ),
        css=_LIFT_SHADOW,
        uses=("box-shadow",),
        targets=("card",),
        motion=True,
    ),
    Decoration(
        id="start-stripe",
        family="accents",
        kind="accent",
        name="Start stripe",
        description=(
            "A rounded accent stripe set inside the start edge of a card, quote or section that "
            "lengthens on hover and focus. On a quote that already has a start border the stripe sits "
            "just inside that border, so leave the border off such a quote."
        ),
        css=_START_STRIPE,
        uses=("::before",),
        targets=("card", "quote", "section"),
        motion=True,
    ),
    Decoration(
        id="card-index",
        family="accents",
        kind="accent",
        name="Card index",
        description=(
            "A small running number (01, 02, 03 ...) in the top end corner of each card, counted over "
            "sibling cards in the same parent; cards in separate wrappers each show 01."
        ),
        css=_CARD_INDEX,
        uses=("::before",),
        targets=("card",),
    ),
    Decoration(
        id="sheen-sweep",
        family="accents",
        kind="accent",
        name="Sheen sweep",
        description=(
            "A soft slanted band of accent light that glides across a card from its start edge to "
            "its end edge once on hover or when something inside has focus. Painted as a "
            "background image under the content; under reduced motion it does not appear."
        ),
        css=_SHEEN_SWEEP,
        uses=("background",),
        targets=("card",),
        motion=True,
    ),
    Decoration(
        id="corner-ribbon",
        family="accents",
        kind="accent",
        name="Corner ribbon",
        description=(
            "A satin sash across a card's top end corner with a lighter centre stripe and a "
            "faint shadow, clipped to the card's corner radius. Keep 1.25rem of padding so a "
            "title does not run under it."
        ),
        css=_CORNER_RIBBON,
        uses=("::after",),
        targets=("card",),
    ),
    Decoration(
        id="edge-light",
        family="accents",
        kind="accent",
        name="Edge light",
        description=(
            "A hairline of accent light along the top edge that brightens toward the start side, with "
            "a soft glow falling under it."
        ),
        css=_EDGE_LIGHT,
        uses=("::before",),
        targets=("hero", "card", "section"),
    ),
    Decoration(
        id="row-marker",
        family="accents",
        kind="accent",
        name="Row marker",
        description=(
            "Table body rows tint on hover or keyboard focus and show an accent marker on the start "
            "edge of the row."
        ),
        css=_ROW_MARKER,
        uses=("background@rows", "box-shadow@first-cell"),
        targets=("table",),
        motion=True,
    ),
    Decoration(
        id="progress-hairline",
        family="accents",
        kind="accent",
        name="Progress hairline",
        description=(
            "A hairline progress bar under a stat, capped with a dot; the filled share follows "
            "--deco-progress and defaults to 64%."
        ),
        css=_PROGRESS_HAIRLINE,
        uses=("background",),
        targets=("heading",),
    ),
    Decoration(
        id="stat-sparkline",
        family="accents",
        kind="accent",
        name="Stat sparkline",
        description=(
            "A tiny rising trend line with a faint area and an end dot after a stat heading, in "
            "the accent colour. Purely decorative: it says nothing about the figure it follows."
        ),
        css=_STAT_SPARKLINE,
        uses=("::after", "mask"),
        targets=("heading",),
    ),
    Decoration(
        id="step-markers",
        family="accents",
        kind="accent",
        name="Step markers",
        description=(
            "A list turned into numbered steps: a tinted ring with the step number beside each "
            "item and a hairline running down to the next one. Sets list-style: none and indents "
            "the items; use it on lists of a few short steps."
        ),
        css=_STEP_MARKERS,
        uses=("::before", "::after"),
        targets=("list",),
    ),
    Decoration(
        id="scroll-progress",
        family="accents",
        kind="accent",
        name="Scroll progress",
        description=(
            "A 3px accent line fixed to the top of the viewport that fills as the page scrolls. "
            "Uses a scroll-driven animation, so browsers without support show nothing; hidden "
            "under reduced motion. Place it on the page (body) selector."
        ),
        css=_SCROLL_PROGRESS,
        uses=("::before",),
        targets=("page",),
        motion=True,
    ),
    Decoration(
        id="guide-lines",
        family="accents",
        kind="accent",
        name="Guide lines",
        description=(
            "Two vertical hairlines at the edges of the content measure that fade out at both ends, "
            "with a small accent plus mark at each of the four corners, like layout guides. The "
            "measure follows --deco-measure (72rem by default)."
        ),
        css=_GUIDE_LINES,
        uses=("::before", "::after", "mask"),
        targets=("hero", "section", "page"),
    ),
    Decoration(
        id="ghost-numeral",
        family="accents",
        kind="accent",
        name="Ghost numeral",
        description=(
            "An oversized outlined numeral (01, 02, ...) in the top end corner behind a section "
            "or card, counted over sibling elements and cropped by the element's own height."
        ),
        css=_GHOST_NUMERAL,
        uses=("::before",),
        targets=("section", "card"),
    ),
    Decoration(
        id="horizon-halo",
        family="accents",
        kind="accent",
        name="Horizon halo",
        description=(
            "A thin glowing arc and soft inner glow rising from the top centre of a hero, like a sun "
            "just above the horizon."
        ),
        css=_HORIZON_HALO,
        uses=("::before", "mask"),
        targets=("hero",),
    ),
)
