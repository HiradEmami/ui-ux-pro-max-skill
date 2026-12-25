"""Charts of the starter pages: plain HTML and CSS, no script, readable on a phone and on paper.

``render_chart(section, ctx)`` takes one ``chart`` section and returns its markup. Labels are HTML text, never
text inside a scaled drawing, so they keep their size on a phone. One strong colour marks the point the page is
about; comparison series stay grey. Columns and lines also carry their numbers as a table; every other chart writes
each number beside its mark.
"""

from html import escape
from math import floor
import re
from unicodedata import category, east_asian_width

from template_starter_figures import CURRENCY, decimal_sign, ends_in_its_sum, in_pairs, is_percent, own_decimals, plain_digits, show_number, totals_among, units, write_like
from template_starter_times import is_time


KINDS = ("columns", "bars", "line", "share", "before-after", "progress")
_ALIASES = {
    "column": "columns", "bar": "columns", "vertical": "columns", "horizontal": "bars", "hbar": "bars", "ranking": "bars",
    "area": "line", "trend": "line", "pie": "share", "donut": "share", "doughnut": "share", "stacked": "share",
    "before after": "before-after", "before_after": "before-after", "compare": "before-after", "pair": "before-after",
    "progress bar": "progress", "goal": "progress", "meter": "progress",
}
MAX_POINTS = 60

STYLE = """
.sums{display:flex;flex-wrap:wrap;gap:.35rem 2rem;margin-top:1rem;padding-top:.9rem;border-top:1px solid var(--line)}.sums div{display:flex;gap:.5rem;align-items:baseline}.sums dt{color:var(--soft)}.sums dd{font-weight:700;font-variant-numeric:tabular-nums lining-nums}
.chart{--gap:2px;position:relative;container-type:inline-size}
.chart .legend{display:flex;flex-wrap:wrap;gap:.3rem 1.25rem;margin-bottom:1rem;font-size:.97rem;color:var(--soft)}
.chart .legend li{display:flex;align-items:center;gap:.5rem}.chart .legend b{color:var(--ink);font-variant-numeric:tabular-nums}
.chart .legend i{width:.8rem;height:.8rem;border-radius:3px;background:var(--fill,var(--main));flex:none}
.chart .val{font-weight:700;font-size:1rem;line-height:1.3;white-space:nowrap;font-variant-numeric:lining-nums}
.chart .name{color:var(--soft);font-size:.97rem;line-height:1.3}
.cols{display:grid;grid-template-columns:auto minmax(0,1fr);gap:0 .75rem}
.cols .plot{height:15rem;position:relative;display:flex;grid-column:2;margin-top:1.6rem}
.cols .ticks{grid-column:1;position:relative;height:15rem;margin-top:1.6rem;color:var(--soft);font-size:.92rem;font-variant-numeric:tabular-nums;display:grid}
.cols .ticks span{grid-area:1/1;align-self:end;justify-self:end;position:relative;bottom:var(--at);transform:translateY(50%)}
.cols .rule{position:absolute;inset-inline:0;bottom:var(--at);border-top:1px solid var(--line)}
.cols .rule.zero{border-color:var(--soft)}
.cols .slot{flex:1;position:relative;min-width:0;display:flex;justify-content:center;gap:var(--gap)}
.cols .slot b{position:relative;flex:0 1 var(--thick,2.6rem);max-width:78%}
.cols .slot i{position:absolute;inset-inline:0;bottom:var(--from);height:max(var(--size),2px);background:var(--fill,var(--main));border-radius:5px 5px 0 0}
.cols .slot i.down{border-radius:0 0 5px 5px}
.cols .slot .val{position:absolute;left:50%;transform:translateX(-50%);bottom:calc(var(--from) + var(--size) + .3rem)}
.cols .slot .val.down{bottom:auto;top:calc(100% - var(--from) + .3rem)}
.cols .plot>.val{position:absolute;left:clamp(var(--w)/2 - var(--before,0rem),var(--x),100% + var(--after,0rem) - var(--w)/2);transform:translateX(-50%);bottom:calc(var(--y,var(--at)) + .3rem)}
.cols .plot>.val.down{bottom:auto;top:calc(100% - var(--y,var(--at)) + .3rem)}
.names{grid-column:2;display:var(--lay,flex);margin-top:.55rem}
.names .name{flex:1;min-width:0;text-align:center;overflow-wrap:anywhere;padding-inline:2px;grid-area:1/1;justify-self:left;position:var(--place,static);transform:var(--move,none);--half:min(var(--w,0em)/2,50%);left:clamp(var(--half) - var(--out,0rem),var(--x,0%),100% + var(--out,0rem) - var(--half))}
.cut .name{hyphens:auto;padding-inline:0}.cols .name.on,.rows .name.on{color:var(--ink);font-weight:700}
.quiet-fill{--fill:var(--mute)}.calm-fill{--fill:color-mix(in srgb,var(--main) 42%,var(--here,var(--bg)))}
.rows{display:grid;gap:.95rem}
.rows li{display:grid;grid-template-columns:minmax(5.5rem,.42fr) minmax(0,1fr);gap:.2rem 1.1rem;align-items:center}
.rows .name{color:var(--ink);overflow-wrap:anywhere}
.rows .track{display:grid;gap:var(--gap)}
.rows .track>span{display:flex;align-items:center;gap:.6rem}.rows .val{min-width:0;white-space:normal;overflow-wrap:break-word}
.rows .track i{display:block;height:1.15rem;flex:0 0 auto;width:calc((100% - min(var(--room,5.5rem),65%))*var(--part));min-width:2px;border-radius:0 5px 5px 0;background:var(--fill,var(--main))}
[dir=rtl] .rows .track i{border-radius:5px 0 0 5px}
.pairs{display:grid;gap:1.75rem 3rem;grid-template-columns:repeat(auto-fit,minmax(min(100%,18rem),1fr))}
.pairs h3{margin:0 0 .6rem;font:700 1.02rem/1.4 var(--t-body)}
.pairs .rows{gap:.4rem}.pairs .rows .name{color:var(--soft)}
.linebox{display:grid;grid-template-columns:auto minmax(0,1fr);gap:0 .75rem;--before:.1rem;--after:.75rem;--lay:grid;--place:relative;--move:translateX(-50%);--most:0%}
.linebox .plot{position:relative;height:15rem;grid-column:2;margin-top:1.6rem;margin-inline-end:1rem}
.linebox svg{position:absolute;inset:0;width:100%;height:100%;overflow:visible}
.linebox .line{fill:none;stroke:var(--fill,var(--main));stroke-width:2.5;stroke-linejoin:round;stroke-linecap:round;vector-effect:non-scaling-stroke}
.linebox .wash{fill:var(--main);opacity:.1}
.linebox .dot{position:absolute;width:12px;height:12px;border-radius:50%;background:var(--fill,var(--main));box-shadow:0 0 0 3px var(--here,var(--bg));transform:translate(-50%,50%);left:var(--x);bottom:var(--at)}
.linebox .val{position:absolute;left:clamp(var(--w)/2 - var(--before),var(--x),100% + var(--after) - var(--w)/2);bottom:calc(var(--at) + .85rem);transform:translateX(-50%)}
[dir=rtl] .linebox{--before:.75rem;--after:.1rem}
.linebox .val.low{bottom:auto;top:calc(100% - var(--at) + .7rem)}
.linebox [data-dash="1"]{stroke-dasharray:7 5}.linebox [data-dash="2"]{stroke-dasharray:2 5}.linebox [data-dash="3"]{stroke-dasharray:11 4 2 4}
.chart .legend [data-dash="1"] i,.chart .legend [data-dash="2"] i,.chart .legend [data-dash="3"] i{height:0;width:1.4rem;border-radius:0;background:none;border-top:3px dashed var(--fill,var(--main))}
.chart .legend [data-dash="2"] i{border-top-style:dotted}
.linebox .end{position:absolute;inset-inline-start:calc(100% + .7rem);bottom:var(--at);transform:translateY(50%);font-size:.95rem;line-height:1.2;white-space:nowrap;color:var(--soft);display:none}.linebox .end.on{color:var(--ink);font-weight:700}
.linebox .ticks{grid-column:1;position:relative;height:15rem;margin-top:1.6rem;color:var(--soft);font-size:.92rem;font-variant-numeric:tabular-nums;display:grid}
.linebox .ticks span{grid-area:1/1;align-self:end;justify-self:end;position:relative;bottom:var(--at);transform:translateY(50%)}
.linebox .rule{position:absolute;inset-inline:0;bottom:var(--at);border-top:1px solid var(--line)}
.linebox .names{margin:.65rem 0 0;margin-inline-end:1rem;--out:.75rem}
.names a::after{content:none!important}
.names .first{left:-.75rem;transform:none;text-align:left}.names .last{left:calc(100% + .75rem);transform:translateX(-100%);text-align:right}
.parts{display:flex;gap:var(--gap);height:2.25rem;margin-bottom:1.15rem}
.parts i{background:var(--fill);flex:var(--part) 1 0;min-width:3px;border-radius:5px}
.sharelist{display:grid;gap:.5rem}.sharelist li{display:grid;grid-template-columns:auto 1fr auto auto;gap:.7rem;align-items:center}
.sharelist i{width:.95rem;height:.95rem;border-radius:4px;background:var(--fill)}.sharelist .pct{font-weight:700;min-width:3.2rem;text-align:end}
.goal{display:grid;gap:1.35rem}.goal .head{display:flex;flex-wrap:wrap;justify-content:space-between;gap:.2rem 1rem;margin-bottom:.45rem}
.goal .bar{height:1rem;border-radius:99px;background:var(--wash);overflow:hidden}.goal .bar i{display:block;height:100%;width:var(--part);background:var(--main);border-radius:99px;min-width:3px}
.goal .soft{font-size:.97rem}
.data{margin-top:1.1rem;font-size:.97rem;overflow-x:auto}.data summary{cursor:pointer;color:var(--soft);font-weight:600;padding-block:.35rem;width:max-content}
.data table{max-width:32rem;margin-top:.4rem}.data th,.data td{padding-block:.4rem}
/* Only where the chart is wide enough the lines carry their names, and then need no legend. */
@container(width>=28rem){.linebox .end{display:block}.linebox.named .plot,.linebox.named .names{margin-inline-end:var(--room)}.linebox.named{--after:0rem}[dir=rtl] .linebox.named{--before:0rem;--after:.1rem}.chart .legend.phone{display:none}}
@media(max-width:40rem){.cols .plot,.cols .ticks,.linebox .plot,.linebox .ticks{height:12.5rem}
.rows li{grid-template-columns:minmax(0,1fr)}.pairs .rows li{grid-template-columns:minmax(var(--label),.42fr) minmax(0,1fr)}.sharelist li{gap:.5rem}}
/* In a narrow chart a long name takes two lines, and where that makes room for more of them also in a wider one. */
@container(width<28rem){.names .name{font-size:.9rem}}
@container(width<35rem){.names .name{--half:min(var(--two,var(--w,0em))/2,50%);max-width:max(var(--most,100%),min(var(--two,100%),100%))}}
@container(width<50rem){.fold50 .name{--half:min(var(--two,var(--w,0em))/2,50%);max-width:max(var(--most,100%),min(var(--two,100%),100%))}}
.fold .name{--half:min(var(--two,var(--w,0em))/2,50%);max-width:max(var(--most,100%),min(var(--two,100%),100%))}
@container(max-width:27rem){.rows li{grid-template-columns:minmax(0,1fr)}}
@container(width<28rem){.cols:not(.few) .val.on{--y:var(--over)}}
@supports selector(::details-content){.data:not([open])::details-content{content-visibility:var(--shown,hidden)}.data:not([open])>summary{list-style-type:var(--sign,disclosure-closed);pointer-events:var(--press,auto)}}
@media print{.data{display:var(--paper,none)}.data.printed{--paper:block;--shown:visible;--sign:none}.few.cols{--lay:flex;--place:static;--move:none;--most:100%}.few .names .name{display:block!important;font-size:.82rem;hyphens:auto}
.grid>.w5:has(.few.t2,.few.v4),.grid>.w7:has(+.w5 .few.t2,+.w5 .few.v4),.grid>.w6:has(.few.t4,.few.v5){grid-column:span 12}}
"""
# From these widths on, in rem, a chart is laid out anew. They stand just under the widths that charts really have on
# phones, in half a page, on paper and on a full page. A name that finds no room at one of these steps carries its
# number and is hidden there. The names under a line always stand under their own point, and those at an end move
# inwards as far as the card asks. Under columns every name has the width of its column and may take several lines;
# only where a word is wider than that the chart has the class of the step, and its names stand as those under a line.
# Up to eight names that need more room stand on two (z) or three lines (y) in turn, so that a phone shows them all. On
# paper up to eight columns show all their names, and where their values find no room (v) the table is printed, for
# nobody can open it there.
_STEPS = (12, 14.4, 15.3, 17.4, 19.6, 21.8, 25, 27.4, 28, 31.2, 35, 39, 42, 45.5, 50, 58, 68.7)
_AT_WIDTH = tuple(
    f"@container{'(width<14.4rem)' if step == 1 else f'({low}rem<=width<{high}rem)' if high else f'(width>={low}rem)'}"
    f"{{.x{step},.v{step} .slot .val{{display:none}}.v{step} .val.on{{--y:var(--over)}}.v{step}~.data{{--paper:block;--shown:visible;--sign:none;--press:none}}.t{step}{{--lay:grid;--place:relative;--move:translateX(-50%);--most:0%}}"
    + (f".z{step} .name:nth-child(2n),.y{step} .name:nth-child(3n+2){{grid-row:2}}.y{step} .name:nth-child(3n){{grid-row:3}}" if low < 50 else "") + "}\n"
    for step, (low, high) in enumerate(zip(_STEPS, (*_STEPS[1:], None)), 1))
# Browsers from before 2023 know no such widths, so on a phone they show what fits one of 390 pixels.
_BEFORE_WIDTHS = ("@supports not (container-type:inline-size){.linebox .x1{display:none}@media(max-width:40rem){"
          f".cols.v{_STEPS.index(21.8) + 1} .slot .val{{display:none}}}}"
          f"@media(min-width:40.01rem){{.grid .cols.v{_STEPS.index(25) + 1} .slot .val{{display:none}}}}}}\n")


def chart_style(html):
    """The rules for the charts of a page, with those widths only where something changes on it."""
    steps = {int(step) for step in re.findall(r"(?<=[ \"'])[tvxyz](\d+)(?=[ \"'])", html)}
    return STYLE + "".join(rules for step, rules in enumerate(_AT_WIDTH, 1) if step in steps) + _BEFORE_WIDTHS


def _nice_step(span, count=4):
    """Return a round step that covers ``span`` in about ``count`` steps."""
    if span <= 0:
        return 1
    raw = span / count
    size = 1.0
    while size * 10 <= raw:
        size *= 10
    while size > raw:
        size /= 10
    for factor in (1, 2, 2.5, 5, 10):
        if raw <= factor * size * 1.0001:
            return factor * size
    return 10 * size


def _scale(values, zero=True, lines=None):
    """Return (low, high, ticks) with round ticks that enclose every value. ``lines`` are the values of each line."""
    low, high = min(values), max(values)
    wide = any(max(line) - min(line) > 0.35 * abs(max(line)) for line in lines or [values])
    # 36.6 and 36.60000000000001 are one value: no step fits between them.
    if zero or (high - low) <= 1e-9 * max(abs(low), abs(high)) or wide:
        low, high = min(low, 0), max(high, 0)
    if high == low:
        high = low + 1
    step = _nice_step(high - low)
    start = int(low / step) - (1 if low < 0 and low % step else 0)
    if low > 0:
        start = int(low // step)
    ticks = [start * step]
    while ticks[-1] < high - step * 1e-6 and len(ticks) < 40:
        ticks.append((start + len(ticks)) * step)
    return ticks[0], ticks[-1], ticks


def _percent(part):
    return f"{part * 100:.2f}%"


_OF = re.compile(r"\s*([^\s/].*?)\s*(?:/|\b(?:out of|of|von|sur|de|daripada|dari|из)\b|(?<!\w)(?:از|من|में से)(?!\w))\s*([^\s/].*)", re.IGNORECASE)


def _points(section, ctx, progress=False):
    """Read points in the forms people write them: pairs, objects or one mapping."""
    raw = section.get("points", section.get("data", section.get("items")))
    if isinstance(raw, dict):
        raw = [[name, value] for name, value in raw.items()]
    if not isinstance(raw, list) or not raw:
        raise ctx.problem('needs "points", such as [["Mon", 480], ["Tue", 520]]')
    if len(raw) > MAX_POINTS:
        raise ctx.problem(f'has {len(raw)} points; use at most {MAX_POINTS}')
    rows = []
    for index, point in enumerate(raw):
        if isinstance(point, dict):
            name = next((point[key] for key in ("label", "name", "title", "x", "when") if key in point), "")
            values = point.get("values")
            if not isinstance(values, list):
                known = ("value", "y", "amount", "before", "after", "of", "goal", "target", *(("total", "max") if progress else ()))
                values = [point[key] for key in known if key in point]
                lost = [str(key) for key, value in point.items() if isinstance(value, (int, float)) and not isinstance(value, bool)
                        and key not in ("label", "name", "title", "x", "when", *known)]
                if lost:
                    ctx.warn(f'point {index + 1} has "{lost[0]}", which is not drawn; write ["name", first, second] and "series"')
        elif isinstance(point, (list, tuple)) and len(point) >= 2:
            name, values = point[0], list(point[1:])
        else:
            raise ctx.problem(f'point {index + 1} must be a pair such as ["Mon", 480]')
        if isinstance(name, (dict, list, bool)) or not values:
            raise ctx.problem(f'point {index + 1} must be a pair such as ["Mon", 480]')
        if any(isinstance(value, (dict, list, tuple, bool)) for value in values):
            raise ctx.problem(f'point {index + 1} ("{ctx.words(name)}") needs a number, such as ["Mon", 480]')
        if progress and len(values) == 1 and isinstance(values[0], str):       # "8 of 10" is a value and its goal
            pair = _OF.fullmatch(values[0])
            if pair and all(re.search(r"\d", part) for part in pair.groups()):
                values = list(pair.groups())
        rows.append(("" if name is None else str(name), values))
    return rows


def _is_money(unit):
    unit = unit.strip()
    return bool(unit) and (unit in CURRENCY or unit in ("RM", "Rp", "R$", "US$", "S$"))


class _Values:
    """Numbers of one chart with the way they are written."""

    def __init__(self, section, ctx, rows=()):
        self.ctx = ctx
        unit = section.get("unit", "")
        self.unit = "" if not isinstance(unit, str) else ("٪" if ctx.native else "%") if is_percent(unit) else unit
        self.percent = is_percent(self.unit) or bool(rows) and all(is_percent(cells[0]) for _, cells in rows)
        self.decimal = decimal_sign([cell for _, cells in rows for cell in cells], ctx.language, self.unit)
        self.pairs = in_pairs([cell for _, cells in rows for cell in cells])
        self.step = 1
        # Money with cents keeps two decimals everywhere, so that $902.30 does not stand next to $6,834.5.
        numbers = [self.number(value) for _, cells in rows for value in cells]
        self.cents = _is_money(self.unit) and any(number is not None and number != int(number) for number in numbers)

    def number(self, value):
        return self.ctx.read(value, self.decimal)

    def show(self, value):
        """Write a value: the author's own text when it is text, else the number with the unit."""
        if value is None or value == "":
            return self.ctx.label("none")
        unit = self.unit.strip()
        if isinstance(value, str):
            number = value.strip()
            if not unit or not re.search(r"\d", number) or any(char.isalpha() or char in CURRENCY or char in "%٪" for char in number):
                return number       # it has its own unit, or it is a dash or another sign that stands for "no figure"
            if re.fullmatch(r"[-+−‑]?[\d.,٬٫'’\s]+", number) and self.number(number) is not None:
                value = self.number(number)
        if not isinstance(value, str):      # a range such as 3-5 stays as it is and gets the unit
            places = max(2, own_decimals(value)) if self.cents else own_decimals(value)
            number = show_number(value, self.ctx.language, self.ctx.native, places if places > 2 or self.cents else None, pairs=self.pairs)
        if not unit:
            return number
        if _is_money(unit):
            joined = unit + (" " if unit in ("Rp",) else "") + number.lstrip("−")
            return "−" + joined if number.startswith("−") else joined
        if unit in ("%", "٪"):
            return number + ("٪" if self.ctx.native else unit)
        return f"{number} {unit}"

    def tick(self, value):
        """Write a number on the axis. A unit that is a word stands on the marked value, not on every line."""
        unit = self.unit.strip()
        value = round(value, own_decimals(self.step) or None) if self.step >= 1e-6 else value
        if len(unit) < 3 and (not unit or not unit[-1].isalpha()):
            cents, self.cents = self.cents, False
            shown, self.cents = self.show(value), cents
            return shown
        return self.ctx.given(value)


def _kind(section, rows, ctx):
    asked = section.get("kind")
    if asked:
        name = str(asked).strip().lower()
        name = _ALIASES.get(name, name)
        if name in KINDS:
            if name == "columns" and (len(rows) > 16 or max(len(row[0]) for row in rows) > 14 and len(rows) > 3):
                return "line" if len(rows) > 16 else "bars"
            return name
        ctx.warn(f'chart kind "{asked}" is not known; the page shows columns. Use one of {", ".join(KINDS)}.')
    if len(rows) > 14:
        return "line"
    return "bars" if max(len(row[0]) for row in rows) > 12 else "columns"


_CLOCK = re.compile(r"\d\s*:\s*\d\d|\d\s*h\w*\s*\d", re.I)


def _unread(rows, values):
    """Say how to write a value with figures that is not one number, such as 7:30 or 3-5."""
    given = [value for _, cells in rows for value in cells if isinstance(value, str) and re.search(r"\d", value) and values.number(value) is None]
    timed = next((value for value in given if _CLOCK.search(value)), "")
    if timed:
        return f'. "{timed}" is a time: write 7.5 for seven and a half hours, and add "unit": "hours"'
    return f'. "{given[0][:40]}" is not one plain number; write one, such as 12' if given else ""


def _gaps(rows, numbers, values, ctx):
    """Name the points without a number, so that a gap in the drawing is no surprise."""
    empty = [name for (name, _), cells in zip(rows, numbers) if any(number is None for number in cells)]
    if empty:
        shown = ", ".join(f'"{name}"' for name in empty[:4]) + (f" and {len(empty) - 4} more" if len(empty) > 4 else "")
        unread = _unread(rows, values)
        ctx.warn(f"no number for {shown}, so the chart has a gap there" + unread, hint=not unread)


def _series_names(section, rows, ctx):
    names = section.get("series")
    count = max(len(values) for _, values in rows)
    if isinstance(names, list):
        names = [ctx.words(name) for name in names[:count]]
    else:
        names = []
    if count > 1 and len(names) < count:
        ctx.warn('a chart with two values per point needs "series", such as ["Last year", "This year"]')
        names += [f"{index + 1}" for index in range(len(names), count)]
    if count > 4:
        ctx.warn(f"{count} values per point are hard to tell apart; keep the four that matter, or make two charts")
    return names


def _highlight(section, rows, numbers, ctx):
    """Return the index of the point to mark: the one the author named, else the largest."""
    asked = section.get("highlight")
    if asked is False or asked == "":
        return None
    if isinstance(asked, (str, int, float)) and asked is not True:
        names = [plain_digits(name).strip().casefold() for name, _ in rows]
        wanted = plain_digits(str(asked)).strip().casefold()
        if wanted in names:
            return names.index(wanted)
        ctx.warn(f'"highlight" is "{asked}", which is not one of the points {", ".join(name for name, _ in rows[:12])}, so no point is marked')
        return None
    known = [(number, -index) for index, number in enumerate(numbers) if number is not None]
    if len(known) < 3:
        return None
    return -max(known)[1]


def _sums(section, rows, values, ctx):
    """With "total": true, return (total, average, share of every point), worked out here so that no author has to."""
    if not section.get("total"):
        return None
    numbers = [values.number(cells[0]) for _, cells in rows]
    if any(len(cells) != 1 for _, cells in rows) or None in numbers or not any(numbers):
        ctx.warn('"total" needs one amount for every point, so it is left out')
        return None
    if min(numbers) < 0:
        ctx.warn('shares of amounts below zero say nothing, so "total" is left out')
        return None
    if values.percent or any(is_percent(cells[0]) for _, cells in rows):
        ctx.warn('percentages do not add up to a total, so "total" is left out')
        return None
    if re.search(r"°|/|\bper\b|\b(?:bpm|km/h|mph)\b", " ".join([values.unit, *(cells[0] for _, cells in rows if isinstance(cells[0], str))])):
        ctx.warn('temperatures, speeds and prices for one have no sum, so "total" is left out', hint=True)
        return None
    sums = totals_among([name for name, _ in rows], numbers)
    named = rows[sums[0]][0] if sums else rows[-1][0] if ends_in_its_sum(numbers) and len(numbers) > 3 else None
    if named is None and ends_in_its_sum(numbers):
        ctx.warn(f'"{rows[-1][0]}" is as much as the others together. If it is their total, remove that point', hint=True)
    if named is not None:
        ctx.warn(f'"{named}" is itself a total of the others; remove that point, and "total" adds the others up')
        return None
    total = sum(numbers)
    cells = [cells[0] for _, cells in rows]
    if not values.unit.strip() and any(isinstance(cell, str) for cell in cells):      # with the $ and the M of its values
        shown = [write_like(value, cells, ctx.language, ctx.native, average=turn) for turn, value in enumerate((total, total / len(numbers)))]
    else:
        average, cents, money = total / len(numbers), values.cents, _is_money(values.unit)
        whole = all(number == int(number) for number in numbers)
        average = round(average) if whole and average >= 200 else round(average, 2 if money or not whole else 1) if average >= 0.1 else average
        shown = [values.show(round(total, 6))]
        values.cents = cents or money and average != int(average)
        shown.append(values.show(average))
        values.cents = cents
    return shown[0], shown[1], [number / total for number in numbers]


def _sums_line(section, rows, values, ctx, kind):
    """The total, the average and the share of the point that "highlight" names, under the drawing. The share of the largest says nothing by itself."""
    sums = _sums(section, rows, values, ctx)
    if sums is None:
        return ""
    total, average, shares = sums
    if kind == "share":       # there every share is written already
        return f'<dl class="sums"><div><dt>{ctx.text(ctx.label("total"))}</dt><dd>{ctx.text(total)}</dd></div></dl>'
    parts = [(ctx.label("total"), total)]
    if all(is_time(ctx.plain(name)) for name, _ in rows):       # what a day brings on average, but not what rent and food cost on average
        parts.append((ctx.label("average"), average))
    mark = _highlight(section, rows, [values.number(cells[0]) for _, cells in rows], ctx) if section.get("highlight") not in (None, False, True, "") else None
    if mark is not None:
        parts.append((f'{ctx.plain(rows[mark][0])} / {ctx.label("total")}', f'{ctx.show(_half_up(shares[mark] * 100))}{"٪" if ctx.native else "%"}'))
    return '<dl class="sums">' + "".join(f"<div><dt>{ctx.text(name)}</dt><dd>{ctx.text(value)}</dd></div>" for name, value in parts) + "</dl>"


def _table(section, rows, series, values, ctx, paper=False):
    """The numbers of a chart as a table that opens on a click. ``paper``: it is printed too, because the drawing leaves some out."""
    shown = section.get("open") is True       # "open": true shows the numbers from the start
    paper = paper or shown
    heads = series or [ctx.text(section.get("measure") or section.get("unit") or "")]
    body = "".join(
        f'<tr><th scope="row">{ctx.text(name)}</th>'
        + "".join(f'<td class="r">{ctx.text(values.show(value))}</td>' for value in cells) + "</tr>"
        for name, cells in rows
    )
    head = "".join(f'<th scope="col" class="r">{ctx.text(name) if series else name}</th>' for name in heads)
    return (f'<details class="data{" printed" if paper else ""}"{" open" if shown else ""}><summary>{escape(ctx.label("numbers"))}</summary>'
            '<table>' + (f'<thead><tr><td></td>{head}</tr></thead>' if any(heads) else "") + f'<tbody>{body}</tbody></table></details>')


def _fill(index, count):
    """Return the attributes that colour one series: the last one is the strong one, the others lead up to it."""
    if index == count - 1:
        return "", ""
    if index == 0:
        return "quiet-fill", ""
    if count == 3:
        return "calm-fill", ""
    return "", f"--fill:color-mix(in srgb,var(--main) {round(30 + 45 * (index - 1) / max(1, count - 3))}%,var(--here,var(--bg)))"


def _legend(series, dashes=False):
    items = []
    for index, name in enumerate(series):
        css, style = _fill(index, len(series))
        dash = f' data-dash="{index % 4}"' if dashes and index < len(series) - 1 else ""
        look = (f' class="{css}"' if css else "") + (f' style="{style}"' if style else "")
        items.append(f"<li{look}{dash}><i></i>{name}</li>")
    return "".join(items)


def _half_up(number):
    return floor(number + 0.5)


def _summary(section, rows, values):
    """One sentence for people who cannot see the drawing."""
    parts = [f"{name}: {', '.join(values.show(value) for value in cells)}" for name, cells in rows[:12]]
    title = section.get("title") if isinstance(section.get("title"), str) else ""
    return escape((title + ". " if title else "") + "; ".join(parts), quote=True)


# How wide the letters of common fonts are, in parts of the font size. Each is a little wider than in most fonts, for
# the font of the reader is not known.
_WIDTHS = {char: size for size, chars in (
    (0.29, " \u00a0\u202f.,٬٫:;'|!iljıİI·’"), (0.37, "()[]/-frt\u200c"), (0.9, "mMwWш%@&Щщ"), (0.82, "жюыф"),
    (0.98, "سشصض"), (0.78, "طظ"), (0.3, "اأإآل"), (0.44, "رزژدذو"), (0.4, "يئبتثنپیى")) for char in chars}
_SCRIPT_WIDTHS = ((0x0530, 0x058F, 0.7), (0x0900, 0x097F, 0.62), (0x0980, 0x0B7F, 0.75), (0x0B80, 0x0BFF, 0.95), (0x0C00, 0x0DFF, 0.9),
                  (0x1000, 0x109F, 0.9), (0x10A0, 0x10FF, 0.7), (0x1200, 0x137F, 0.85), (0x1780, 0x17FF, 0.8))
_WIDER_AT_THE_END = re.compile("[يبتثنپیىقغعحخجچلفسشصض](?![ء-ۓ])")


def _ems(text):
    """Return about how wide a text is, in parts of its font size, without having its font."""
    width = 0.3 * len(_WIDER_AT_THE_END.findall(text))
    for char in text:
        code = ord(char)
        if category(char) in ("Mn", "Me", "Cf"):
            continue
        if char in _WIDTHS:
            width += _WIDTHS[char]
        elif east_asian_width(char) in "WF":
            width += 1
        elif char.isupper():
            width += 0.73
        else:
            width += next((size for first, last, size in _SCRIPT_WIDTHS if first <= code <= last), 0.58 if code < 0x0E00 else 0.62)
    return width


def longest_word(text):
    """The part of a name that no line may break. Chinese and Japanese break after every sign."""
    return max((min(_ems(word), 2) if any(east_asian_width(char) in "WF" for char in word) else _ems(word)
                for word in re.split(r"[ \t\n\u200b]+|(?<=-)", text)), default=0)


def _in_two_lines(text):
    """Return how wide a name is when it takes two lines: "22 to 28 Jan." is as wide as "28 Jan."."""
    words = text.split()
    return min((max(_ems(" ".join(words[:turn])), _ems(" ".join(words[turn:]))) for turn in range(1, len(words))), default=_ems(text))


def _size(low):
    """The font size of a name in rem, in a chart from this width on."""
    return 0.9 if low < 28 else 0.97


def _beside(sizes, places, room, out, keep):
    """Return where the names that have room beside each other start and end, by their number.

    Those in ``keep`` come first; around them stands every name, or every second, every third and so on.
    """
    spans, chosen, count = [], [], len(sizes)
    for place, size in zip(places, sizes):
        size = min(size, room)
        start = min(max(-out, place * room - size / 2), room + out - size)
        spans.append((start, start + size))

    def apart(one, other):
        return spans[one][0] >= spans[other][1] + 0.55 or spans[one][1] + 0.55 <= spans[other][0]

    def add(index):
        if index not in chosen and all(apart(index, other) for other in chosen):
            chosen.append(index)

    for index in keep:
        add(index)
    order = sorted(range(count), key=places.__getitem__)
    every = next(every for every in range(max(1, count // 16), count + 1) if every == count or (
        len(row := [index for index in order if (index - keep[0]) % every == 0]) <= 16 and all(map(apart, row, row[1:]))))
    for index in order:
        if (index - keep[0]) % every == 0:
            add(index)
    for index in (0, count - 1):       # the names at the ends too, unless they would break the rhythm
        if all(2 * abs(index - other) > every for other in chosen):
            add(index)
    return {index: spans[index] for index in chosen}


def _names(rows, places, layouts, keep, ctx, line=False, bold=None):
    """Return the names under a chart, each with the steps that hide it and the place where it stands.

    ``layouts`` holds for every step the room in rem, or None where each name has the width of its own column.
    """
    out = 0.75 if line else 0       # how far a name may stand beyond either end of the drawing
    plain, count = [ctx.plain(name) for name, _ in rows], len(rows)
    long = [_ems(name) * (1.08 if index == bold else 1) + 0.1 for index, name in enumerate(plain)]
    short = [_in_two_lines(name) * 1.08 + 0.3 for name in plain]
    short = [half if width > 5 and half < 0.8 * width else width for half, width in zip(short, long)]       # a second line has to save a good deal
    hidden, moved, seen, folded, turns = [""] * count, set(), set(), 35, ""
    for low, room in zip(_STEPS, layouts):
        if room is not None and low >= 35 and len(_beside([_size(low) * width for width in long], places, room, out, keep)) < min(count, 16):
            folded = 50 if low < 50 else 999
    for step, (low, room) in enumerate(zip(_STEPS, layouts), 1):
        if room is None:
            continue
        sizes = [_size(low) * width for width in (short if low < folded else long)]
        chosen = _beside(sizes, places, room, out, keep)
        for lines in (2, 3) if not line and count <= 8 and low < 50 else ():
            if len(chosen) < count:
                spans = {}
                for turn in range(lines):
                    part = range(turn, count, lines)
                    spans |= {part[index]: span for index, span in _beside([sizes[index] for index in part], [places[index] for index in part], room, out, [0]).items()}
                if len(spans) == count:
                    chosen = spans
                    turns += f" {'zy'[lines - 2]}{step}"
        seen.update(chosen)
        for index in range(count):
            if index not in chosen:
                hidden[index] += f" x{step}"
            elif not (line and index in (0, count - 1)) and abs(places[index] * room - sum(chosen[index]) / 2) > 0.01:
                moved.add(index)
    items = []
    for index, (name, _) in enumerate(rows):
        if line and index not in seen:
            continue
        style = [f"--x:{_percent(places[index])}"] if index in seen else []
        if index in moved:
            style.append(f"--w:{long[index]:.1f}em")
        if index in seen and short[index] < long[index]:
            style.append(f"--two:{short[index]:.1f}em")
        style = f' style="{";".join(style)}"' if style else ""
        css = " on" if index == bold else ""
        if line and long[index] * 0.97 > 2 * out and index in (0, count - 1):       # it starts or ends exactly at the edge
            css = " first" if places[index] < 0.5 else " last"
        items.append(f'<span class="name{css}{hidden[index]}"{style}>{ctx.text(name)}</span>')
    fold = {35: "", 50: " fold50", 999: " fold"}[folded] if any("--two" in item for item in items) else ""
    return f'<div class="names{fold}{turns}" aria-hidden="true">{"".join(items)}</div>'


def _apart(columns, room):
    """Say whether the values of columns side by side have room, each column given as (start, end, below zero, width of its value).

    Two values touch only at the same height, and a low one must not stand in the taller column beside it.
    """
    slot = room / len(columns)
    thick, tall = min(2.6, 0.78 * slot), 12.5       # the height of the drawing on a phone, in rem
    drawn = []
    for start, end, down, width in columns:
        edge = start * tall - 1.6 if down else end * tall + 0.3
        drawn.append((start * tall, end * tall, edge, edge + 1.3, width))

    def needs(one, other):
        level = one[2] < other[3] + 0.05 and other[2] < one[3] + 0.05
        hits = max((value[4] for value, column in ((one, other), (other, one)) if value[2] < column[1] and column[0] < value[3]), default=None)
        return max((one[4] + other[4]) / 2 + 0.25 if level else 0, (hits + thick) / 2 + 0.1 if hits else 0)
    # A profit beside a loss needs no room, but the values of two profits with one loss between them stand side by side.
    beside = all(needs(one, other) <= slot * (place - index) for index, one in enumerate(drawn) for place, other in enumerate(drawn) if index < place)
    return beside and all(width <= slot + 1.2 for *_, width in (drawn[0], drawn[-1]))        # and none may leave the card


_ABBREVIATED = re.compile(r"[^\W\d_]{4,}")


def _short_months(rows):
    """The months of a year as "Jan, Feb, Mar" below their columns, or they show only every second one. Two that begin alike keep four letters: "juin, juil"."""
    names = [name for name, _ in rows]
    if len(names) < 9 or not all(is_time(name) and _ABBREVIATED.fullmatch(name) or len(name) < 4 for name in names) or any(ord(char) > 0x52F for name in names for char in name) or not all(map(is_time, names)):
        return rows
    short = [name[:3] for name in names]
    short = [name[:4] if short.count(name[:3]) > 1 else name[:3] for name in names]
    return [(name, cells) for name, (_, cells) in zip(short, rows)] if len(set(short)) == len(set(names)) else rows


def _columns(section, rows, values, ctx, table=True):
    series = _series_names(section, rows, ctx)
    numbers = [[values.number(value) for value in cells] for _, cells in rows]
    known = [number for cells in numbers for number in cells if number is not None]
    if not known:
        raise ctx.problem("has no numbers to draw" + _unread(rows, values))
    _gaps(rows, numbers, values, ctx)
    low, high, ticks = _scale(known)
    values.step = ticks[1] - ticks[0]
    single = len(series) < 2
    mark = _highlight(section, rows, [cells[0] for cells in numbers], ctx) if single else None
    # With a value on every column the axis only repeats them.
    direct = single and len(rows) <= 12
    if direct and low < 0:      # room for the value under the lowest column, above the names
        low -= 0.12 * (high - low)
    span = high - low
    zero = (0 - low) / span
    slots, marked = [], ""
    for index, cells in enumerate(numbers):
        columns = []
        for part, number in enumerate(cells):
            if number is None:
                columns.append("<b></b>")
                continue
            start, end = sorted((zero, (number - low) / span))
            down = " down" if number < 0 else ""
            fill, tone = _fill(part, len(series)) if not single else ("" if mark in (None, index) else "calm-fill", "")
            shown = values.show(rows[index][1][part])
            tip = escape(f"{rows[index][0]}: {shown}", quote=True)
            note = ""
            if index == mark:       # the value of the marked column stands above all others and stays inside the card
                place, half = (index + 0.5) / len(rows), 0.52 * _ems(ctx.plain(shown))
                near = [((other - low) / span) for turn, (other, *_) in enumerate(numbers) if other is not None and (abs(turn - index) - 0.5) * 17 / len(rows) < half]
                over = min(near) if number < 0 else max(near)       # where it is wider than its column, it stands above the ones beside it
                over = f"--over:{_percent(over)};" if abs(over - (start if number < 0 else end)) > 1e-9 else ""
                marked = (f'<span class="val{down} on" style="--x:{_percent(1 - place if ctx.rtl else place)};--at:{_percent(start if number < 0 else end)};{over}'
                          f'--w:{2 * half:.1f}rem">{ctx.text(shown)}</span>')
            elif direct:
                note = f'<span class="val{down}">{ctx.text(shown)}</span>'
            columns.append(f'<b class="{fill}" style="--from:{_percent(start)};--size:{_percent(end - start)};{tone}" title="{tip}">'
                           f'<i class="{down.strip()}"></i>{note}</b>')
        slots.append(f'<div class="slot">{"".join(columns)}</div>')
    rules = "" if direct else "".join(
        f'<span class="rule{" zero" if abs(tick) < span * 1e-9 else ""}" style="--at:{_percent((tick - low) / span)}"></span>'
        for tick in ticks)
    if direct:
        rules = f'<span class="rule zero" style="--at:{_percent(zero)}"></span>'
    axis = "" if direct else '<div class="ticks" aria-hidden="true">' + "".join(
        f'<span style="--at:{_percent((tick - low) / span)}">{ctx.text(values.tick(tick))}</span>' for tick in ticks) + "</div>"
    legend = "" if single else f'<ul class="legend">{_legend([ctx.text(name) for name in series])}</ul>'
    # On a phone each column is some 40 pixels wide, so long labels show only every second or third time, and values that
    # would touch each other only on the marked column.
    many = " few" if len(rows) <= 8 else ""
    if direct and len(rows) > 1:
        drawn = []
        for (_, cells), (number, *_) in zip(rows, numbers):
            start, end = sorted((zero, zero if number is None else (number - low) / span))
            drawn.append((start, end, (number or 0) < 0, 0 if number is None else 1.04 * _ems(ctx.plain(values.show(cells[0])))))
        many += "".join(f" v{step}" for step, low_end in enumerate(_STEPS, 1) if not _apart(drawn, low_end - 0.75))
    table = table or " v" in many
    below = _short_months(rows)
    word = max(longest_word(ctx.plain(name)) * (1.08 if index == mark else 1) for index, (name, _) in enumerate(below)) + 0.32
    aside = 0.75 + (0 if direct else 0.92 * max(_ems(values.tick(tick)) for tick in ticks))
    layouts = [None if len(rows) < 4 or _size(low_end) * word * len(rows) <= low_end - aside else low_end - aside for low_end in _STEPS]
    left_out = any(room is not None for low_end, room in zip(_STEPS, layouts) if 45 < low_end < 58)       # a sheet of paper is that wide, and nobody can open the table there
    many += " cut" if len(rows) < 4 and 0.9 * word * len(rows) > _STEPS[0] - aside else ""     # up to three names always stay, if need be with a word on two lines
    many += "".join(f" t{step}" for step, room in enumerate(layouts, 1) if room is not None)
    places = [(index + 0.5) / len(rows) for index in range(len(rows))]
    names = _names(below, [1 - place for place in places] if ctx.rtl else places, layouts, [mark or 0], ctx, bold=mark)
    thick = ' style="--before:.6rem;--after:.6rem"' if direct else "" if single else ' style="--thick:1.4rem"'
    return (f'{legend}<div class="cols{many}"{thick}>{axis}<div class="plot" role="img" aria-label="{_summary(section, rows, values)}">'
            f'{rules}{"".join(slots)}{marked}</div>{names}</div>'
            + (_table(section, rows, series, values, ctx, len(rows) <= 31 and (not direct or left_out)) if table else ""))


def _rows(section, rows, values, ctx):
    series = _series_names(section, rows, ctx)
    numbers = [[values.number(value) for value in cells] for _, cells in rows]
    known = [abs(number) for cells in numbers for number in cells if number is not None]
    if not known:
        raise ctx.problem("has no numbers to draw" + _unread(rows, values))
    if any(number is not None and number < 0 for cells in numbers for number in cells):
        return _columns(section, rows, values, ctx)     # only columns have a zero line with a side for each sign
    _gaps(rows, numbers, values, ctx)
    top = max(known) or 1
    single = len(series) < 2
    asked = section.get("highlight")
    mark = _highlight(section, rows, [cells[0] for cells in numbers], ctx) if single and asked not in (None, False) else None
    items = []
    for index, (name, cells) in enumerate(rows):
        bars = []
        for part, value in enumerate(cells):
            number = numbers[index][part]
            fill, tone = _fill(part, len(series)) if not single else ("" if mark in (None, index) else "calm-fill", "")
            width = 0 if number is None else abs(number) / top
            bars.append(f'<span class="{fill}" style="--part:{width:.4f};{tone}"><i></i><span class="val">{ctx.text(values.show(value))}</span></span>')
        items.append(f'<li><span class="name{" on" if index == mark else ""}">{ctx.text(name)}</span>'
                     f'<span class="track">{"".join(bars)}</span></li>')
    legend = "" if single else f'<ul class="legend">{_legend([ctx.text(name) for name in series])}</ul>'
    return f'{legend}<ul class="rows"{_room(values.show(value) for _, cells in rows for value in cells)}>{"".join(items)}</ul>'


def _room(texts):
    """The longest bar leaves room for its value, such as "22,500 people"."""
    longest = 0.62 * max(map(len, texts), default=0) + 1.2
    return f' style="--room:{longest:.1f}rem"' if longest > 5.5 else ""


def _crossed(numbers, places, index, height, low, span):
    """Say whether a line runs through the room above a marked point, and through the room below it."""
    def crossed(bottom, top):
        for part in range(len(numbers[index])):
            for other in (index - 1, index, index + 1):
                if not 0 <= other < len(numbers) or numbers[other][part] is None or (other == index and part == len(numbers[index]) - 1):
                    continue
                # A neighbour counts at the edge of the label, which is some eight hundredths of the width away.
                near, far = numbers[index][part], (numbers[other][part] - low) / span
                here = far if near is None else (near - low) / span
                gap = abs(places[other] - places[index])
                spot = here + (far - here) * (min(1, 0.05 / gap) if gap else 0)
                if bottom <= spot <= top:
                    return True
        return False

    return crossed(height + 0.03, height + 0.17), height <= 0.165 or crossed(height - 0.17, height - 0.03)


def _end_names(series, numbers, low, span):
    """Return (height, number, name) for the name of every line, next to its last point. They move apart when they would touch.

    Where a name would stand beside the end of another line there are none, and a legend shows which line is which.
    """
    room = 0.1
    names = []
    for part, name in enumerate(series):
        tail = [cells[part] for cells in numbers if cells[part] is not None]
        if tail and numbers[-1][part] is not None:
            names.append([(tail[-1] - low) / span, part, name])
    if len(names) != len(series) or max(map(len, series)) > 14 or room * len(names) > 0.9:
        return []
    names.sort()
    ends = [end for end, *_ in names]
    if any(above - under < 0.012 for under, above in zip(ends, ends[1:])):
        return []
    groups = []       # each holds names that touch, and stands around the middle of its lines
    for index, end in enumerate(ends):
        groups.append([end - index * room])
        while len(groups) > 1 and sum(groups[-2]) / len(groups[-2]) > sum(groups[-1]) / len(groups[-1]):
            groups[-2:] = [groups[-2] + groups[-1]]
    places = [sum(group) / len(group) for group in groups for _ in group]
    for index, name in enumerate(names):
        name[0] = min(max(places[index], 0.0), 1 - (len(names) - 1) * room) + index * room
    return names if all(abs(name[0] - end) <= 0.052 for name, end in zip(names, ends)) else []


def _touch(one, other, room, before=0.1, after=0.75):
    """Say whether two values beside a line touch, each given as (place, width, height above the axis).

    ``before`` and ``after`` say how far a value may stand beyond the drawing on the left and on the right.
    """
    middles = [min(max(place * room, width / 2 - before), room + after - width / 2) for place, width, _ in (one, other)]
    return abs(middles[0] - middles[1]) < (one[1] + other[1]) / 2 + 0.3 and abs(one[2] - other[2]) < 1.3


def _line(section, rows, values, ctx):
    series = _series_names(section, rows, ctx)
    count = max(len(values_) for _, values_ in rows)
    if len(rows) < 2:
        return _columns(section, rows, values, ctx)
    numbers = [[values.number(cells[part]) if part < len(cells) else None for part in range(count)] for _, cells in rows]
    known = [number for cells in numbers for number in cells if number is not None]
    if not known:
        raise ctx.problem("has no numbers to draw" + _unread(rows, values))
    _gaps(rows, numbers, values, ctx)
    low, high, ticks = _scale(known, zero=False, lines=[line for line in ([number for number in column if number is not None] for column in zip(*numbers)) if line])
    values.step = ticks[1] - ticks[0]
    span = high - low
    places = [index / (len(rows) - 1) for index in range(len(rows))]
    if ctx.rtl:
        places = [1 - place for place in places]
    drawing, alone = [], []
    for part in range(count):
        runs, run = [], []
        for place, cells in zip(places, numbers):
            if cells[part] is None:
                runs.append(run)
                run = []
            else:
                run.append((place * 100, 100 - (cells[part] - low) / span * 100))
        runs.append(run)
        for run in filter(None, runs):
            path = "M" + "L".join(f"{x:.2f} {y:.2f}" for x, y in run)
            if part == count - 1 and len(run) > 1 and low == 0:       # a filled area says how much, so it has to start at zero
                drawing.append(f'<path class="wash" d="{path}L{run[-1][0]:.2f} 100L{run[0][0]:.2f} 100Z"/>')
            css, tone = _fill(part, count)
            if len(run) == 1:       # a value between two gaps has no line, so it gets a dot
                alone.append(f'<span class="dot {css}" style="--x:{run[0][0]:.2f}%;--at:{100 - run[0][1]:.2f}%;{tone}"></span>')
            dash = f' data-dash="{part % 4}"' if part < count - 1 else ""
            drawing.append(f'<path class="line {css}"{dash} style="{tone}" d="{path}"/>')
    last = count - 1
    column = [cells[last] for cells in numbers]
    asked = _highlight(section, rows, column, ctx)
    marks = {asked} if asked is not None and column[asked] is not None else set()
    drawn = [index for index, number in enumerate(column) if number is not None]
    if not drawn:
        raise ctx.problem(f'has no number for "{series[last] if series else rows[0][0]}"')
    marks.add(drawn[-1])
    if len(marks) == 2 and abs(max(marks) - min(marks)) < max(1, len(rows) * 0.12):
        marks = {asked}
    full = 28       # from this width on the names stand beside the lines
    for ends in (_end_names(series, numbers, low, span) if count > 1 else [], []):
        names, spots = {part: ctx.plain(name) for _, part, name in ends}, []
        for index in sorted(marks, key=lambda index: index != asked):
            height, shown = (column[index] - low) / span, values.show(rows[index][1][last])
            above, under = _crossed(numbers, places, index, height, low, span)
            # A value at the end must not stand beside the name of another line: "71 North" says something wrong.
            close = 26 * (len(rows) - 1 - index) / (len(rows) - 1) < _ems(ctx.plain(shown)) / 2 + 0.8
            beside = [close and any(part != last and abs(15 * (at - height) - middle) < 1.15 for at, part, _ in ends) for middle in (1.5, -1.35)]
            below = (above or beside[0]) and not (under or beside[1])
            spots.append((index, height, shown, below, beside[below]))
        # Then it stands behind the name of its own line. Where that is too long, or would read "Class 9 68", all names go above the chart.
        at_end, behind = next(((index == len(rows) - 1, ctx.plain(shown)) for index, _, shown, _, elsewhere in spots if elsewhere), (True, ""))
        if not behind or at_end and len(names[last] + behind) < 18 and not (names[last][-1:].isdigit() and re.match(r"\W*\d", behind)):
            break
    if behind:
        names[last] += f" {behind}"
    side = 0.7 + 1.03 * max(map(_ems, names.values())) if ends else 1
    axis = 0.75 + 0.92 * max(_ems(values.tick(tick)) for tick in ticks)
    rooms = [start - axis - (side if start >= full else 1) for start in _STEPS]
    named = f' named" style="--room:{side:.1f}rem' if ends else ""
    names_beside = "".join(f'<span class="end{" on" if part == last else ""}" style="--at:{_percent(at)}" aria-hidden="true">{ctx.text(names[part])}</span>' for at, part, _ in ends)
    notes, labels = [], []
    for index, height, shown, below, elsewhere in spots:
        width = 1.08 * _ems(ctx.plain(shown)) + 0.2
        # Where two values would touch, only the marked one is written, and the other one has its dot.
        labels.append((places[index], width, 12.5 * height + (-1.35 if below else 1.5)))
        hidden = ""
        for step, (start, room) in enumerate(zip(_STEPS, rooms), 1):
            # On the side of the axis a value keeps away from its numbers, and on the other side from the names of the lines.
            margins = (0.1, 0 if named and start >= full else 0.75)[::-1 if ctx.rtl else 1]
            if elsewhere and start >= full or len(labels) > 1 and _touch(*labels, room, *margins):
                hidden += f" x{step}"
        style = f"--x:{_percent(places[index])};--at:{_percent(height)}"
        notes.append(f'<span class="dot" style="{style}"></span>'
                     f'<span class="val{" low" if below else ""}{hidden}" style="{style};--w:{width:.1f}rem">{ctx.text(shown)}</span>')
    # Every name stands under its own point. The marked point and the last one come first, for their values are written.
    names = _names(rows, places, rooms, [index for index in (asked, len(rows) - 1) if index is not None], ctx, line=True)
    rules = "".join(f'<span class="rule" style="--at:{_percent((tick - low) / span)}"></span>' for tick in ticks)
    axis = "".join(f'<span style="--at:{_percent((tick - low) / span)}">{ctx.text(values.tick(tick))}</span>' for tick in ticks)
    legend = "" if count < 2 else f'<ul class="legend{" phone" if ends else ""}">{_legend([ctx.text(name) for name in series], True)}</ul>'
    return (f'{legend}<div class="linebox{named}"><div class="ticks" aria-hidden="true">{axis}</div>'
            f'<div class="plot" role="img" aria-label="{_summary(section, rows, values)}">{rules}'
            f'<svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">{"".join(drawing)}</svg>{"".join(alone)}{"".join(notes)}{names_beside}</div>'
            f'{names}</div>' + _table(section, rows, series, values, ctx))


def _whole_percents(shares):
    """Round shares to whole percents that add up to 100."""
    whole = [int(share * 100) for share in shares]
    for index in sorted(range(len(shares)), key=lambda index: whole[index] - shares[index] * 100)[:100 - sum(whole)]:
        whole[index] += 1
    return whole


def _share(section, rows, values, ctx):
    whole = totals_among([name for name, _ in rows], [values.number(cells[0]) for _, cells in rows])
    if whole and len(rows) - len(whole) > 1:
        ctx.warn(f'"{rows[whole[0]][0]}" is the whole and not a part of it, so it is not drawn', hint=True)
        rows = [row for index, row in enumerate(rows) if index not in whole]
    if any(len(cells) > 1 for _, cells in rows):
        ctx.warn('a share chart shows one value per point, so only the first is drawn; use "kind": "columns" for more')
    parts = [(name, cells[0], values.number(cells[0])) for name, cells in rows]
    if any(number is not None and number < 0 for _, _, number in parts):
        raise ctx.problem('has an amount below zero, which is no part of a whole; use "kind": "columns"')
    if any(number is None for _, _, number in parts) and any(number for _, _, number in parts):
        missing = ", ".join(f'"{name}"' for name, _, number in parts if number is None)
        ctx.warn(f"no number for {missing}, so the shares are those of the others" + _unread(rows, values))
        parts = [part for part in parts if part[2] is not None]
    total = sum(number or 0 for _, _, number in parts)
    if not total:
        raise ctx.problem("has no numbers to draw" + _unread(rows, values))
    already = values.percent
    if already and abs(sum(number for _, _, number in parts) - 100) > max(1, len(parts) / 2):
        ctx.warn("these percentages do not add up to 100, so they are not parts of one whole; the page shows bars")
        return _rows(section, rows, values, ctx)
    if len(parts) > 7:
        ctx.warn("a share chart with more than 7 parts is hard to read; join the small ones")
    steps = [max(30, 100 - index * (70 / max(1, len(parts) - 1))) for index in range(len(parts))]
    fills = [f"color-mix(in srgb,var(--main) {step:.0f}%,var(--here,var(--bg)))" for step in steps]
    bar = "".join(f'<i style="--part:{max(number, 0) / total:.4f};--fill:{fill}" title="{escape(name, quote=True)}"></i>'
                  for (name, _, number), fill in zip(parts, fills))
    percent = "٪" if ctx.native else "%"
    whole = _whole_percents([max(number, 0) / total for _, _, number in parts])
    items = "".join(
        f'<li style="--fill:{fill}"><i></i><span>{ctx.text(name)}</span>'
        + ('<span></span>' if already else f'<span class="soft">{ctx.text(values.show(value))}</span>')
        + f'<span class="pct">{ctx.text(values.show(value) if already else ctx.show(share) + percent)}</span></li>'
        for (name, value, _), fill, share in zip(parts, fills, whole))
    return f'<div class="parts" aria-hidden="true">{bar}</div><ul class="sharelist">{items}</ul>'


def _pairs(section, rows, values, ctx):
    series = section.get("series")
    if not isinstance(series, list) or len(series) < 2:
        ctx.warn('a before-after chart needs "series", such as ["Last quarter", "This quarter"]')
        series = ["1", "2"]
    below = any((values.number(value) or 0) < 0 for _, cells in rows for value in cells)
    blocks = []
    for name, cells in rows:
        numbers = [values.number(value) for value in cells[:2]]
        if len(cells) < 2:
            raise ctx.problem(f'"{name}" needs two values, before and after')
        if len(cells) > 2:
            raise ctx.problem(f'"{name}" has {len(cells)} values; a before-after chart shows two. Use "kind": "columns"')
        if below:       # each pair keeps its own scale, with room under the zero line
            pair = [(str(series[index]), [cells[index]]) for index in (0, 1)]
            drawn = _columns({"title": name, "highlight": pair[1][0]}, pair, values, ctx, table=False) if any(number is not None for number in numbers) else ""
            blocks.append(f"<div><h3>{ctx.text(name)}</h3>{drawn}</div>")
            continue
        top = max([abs(number) for number in numbers if number is not None] or [1]) or 1
        bars = "".join(
            f'<li class="{fill}"><span class="name">{ctx.text(series[index])}</span><span class="track">'
            f'<span style="--part:{abs(numbers[index] or 0) / top:.4f}"><i></i><span class="val">{ctx.text(values.show(cells[index]))}</span></span></span></li>'
            for index, fill in enumerate(("quiet-fill", "")))
        blocks.append(f'<div><h3>{ctx.text(name)}</h3><ul class="rows"{_room(values.show(value) for value in cells)}>{bars}</ul></div>')
    label = min(5.5, max(_ems(ctx.plain(name)) for name in series[:2]) + 0.4)
    return f'<div class="pairs" style="--label:{label:.1f}rem">{"".join(blocks)}</div>'


def _progress(section, rows, values, ctx):
    blocks = []
    for name, cells in rows:
        done = values.number(cells[0])
        plain = isinstance(cells[0], (int, float)) or bool(re.fullmatch(r"[\d.,٫\s]+", str(cells[0])))
        percentage = len(cells) == 1 and done is not None and (plain and 0 <= done <= 100 and not values.unit.strip() or is_percent(values.unit) or is_percent(cells[0]))
        goal = values.number(cells[1]) if len(cells) > 1 else 100 if percentage else None
        if done is None or not goal:
            raise ctx.problem(f'"{name}" needs a value and a goal, such as ["Raised", 3400, 5000]')
        part = max(0.0, min(1.0, done / goal))
        whole = _half_up(done / goal * 100)       # 99.8 % is not there yet
        percent = f'{ctx.show(done if percentage else 99 if whole == 100 and done < goal else whole)}{"٪" if ctx.native else "%"}'
        amount = ctx.of(values.show(cells[0]), values.show(cells[1])) if len(cells) > 1 else ""
        blocks.append(
            f'<div><div class="head"><b>{ctx.text(name)}</b><b>{ctx.text(percent)}</b></div>'
            f'<div class="bar" role="img" aria-label="{escape(f"{name}: {percent}", quote=True)}"><i style="--part:{_percent(part)}"></i></div>'
            + (f'<p class="soft">{ctx.text(amount)}</p>' if amount else "") + "</div>")
    return f'<div class="goal">{"".join(blocks)}</div>'


_DRAW = {"columns": _columns, "bars": _rows, "line": _line, "share": _share, "before-after": _pairs, "progress": _progress}


def render_chart(section, ctx):
    """Return the markup of one chart section, without its heading."""
    rows = _points(section, ctx, _ALIASES.get(str(section.get("kind")).strip().lower(), section.get("kind")) == "progress")
    values = _Values(section, ctx, rows)
    kind = _kind(section, rows, ctx)
    if kind in ("columns", "bars"):       # a missing second value stays missing and does not take the place of the first series
        width = max(len(cells) for _, cells in rows)
        rows = [(name, cells + [None] * (width - len(cells))) for name, cells in rows]
    groups = [cells for _, cells in rows] if kind in ("before-after", "progress") else [[cell for _, cells in rows for cell in cells]]
    if any(units(group)[0] for group in groups):
        raise ctx.problem("mixes units or sizes, such as $1.2M and $850K, which cannot be drawn to one scale; write every value in the same unit")
    note = ctx.words(section.get("note"))
    foot = f'<figcaption class="cap">{ctx.text(note)}</figcaption>' if note else ""
    # The name of a single series has no legend. It says what is measured, unless the title or the text does so already.
    named = section.get("series")
    named = ctx.plain(named[0] if isinstance(named, list) and len(named) == 1 else named if isinstance(named, str) else "")
    said = " ".join(ctx.plain(section.get(key)) for key in ("title", "text", "unit", "measure", "note")).casefold()
    head = f'<p class="cap">{ctx.text(named)}</p>' if named and kind != "before-after" and named.casefold() not in said else ""
    sums = _sums_line(section, rows, values, ctx, kind) if kind in ("columns", "bars", "line", "share") else ""
    return f'<figure class="chart">{head}{_DRAW[kind](section, rows, values, ctx)}{sums}{foot}</figure>'
