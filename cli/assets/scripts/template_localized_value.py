"""Validate opt-in numeric and calendar values and emit readable offline HTML."""

from datetime import date, datetime
from functools import lru_cache
from html import escape
from math import isfinite
import re
from shutil import which
from subprocess import DEVNULL, TimeoutExpired, run
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from template_locale import language_tag, ui_copy, ui_language
from template_preset_support import check_fields


_CURRENCY = re.compile(r"[A-Z]{3}")
_AMOUNT = re.compile(r"-?(?:0|[1-9][0-9]{0,63})(?:\.[0-9]{1,20})?")
_DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
_TIMESTAMP = re.compile(
    r"[0-9]{4}-[0-9]{2}-[0-9]{2}T(?:[01][0-9]|2[0-3]):[0-5][0-9]:[0-5][0-9]"
    r"(?:\.[0-9]{1,3})?(?:Z|[+-](?:[01][0-9]|2[0-3]):[0-5][0-9])"
)
_TIME_ZONE = re.compile(r"[A-Za-z][A-Za-z0-9_+-]*(?:/[A-Za-z][A-Za-z0-9_+-]*)+")
_FORMAT_FIELDS = {"number": (), "money": ("currency",), "date": (), "timestamp": ("time_zone",)}

_MISSING_COPY = {
    "en": "Not reported", "fa": "گزارش نشده", "ar": "غير مبلّغ عنه", "he": "לא דווח",
    "zh": "未报告", "ja": "未報告", "hi": "रिपोर्ट नहीं किया गया", "de": "Nicht gemeldet",
    "es": "Sin datos", "fr": "Non renseigné",
}


def missing_value_markup(locale):
    language = ui_language(locale)
    lang = f' lang="{language}"' if language != language_tag(locale) else ""
    return f'<span class="metric-missing" data-metric-missing{lang}>{ui_copy(locale, _MISSING_COPY)}</span>'

SCRIPT = """
(() => {
  let locale;
  try {
    locale = Intl.getCanonicalLocales(document.documentElement.lang)[0] || 'en';
  } catch (_) {
    locale = 'en';
  }
  const numberOptions = {maximumFractionDigits: 20};
  const minimumDecimal = 10 ** -numberOptions.maximumFractionDigits;
  const scientificOptions = {notation: 'scientific', maximumSignificantDigits: 21};
  const dateOptions = {calendar: 'gregory', year: 'numeric', month: 'short', day: 'numeric'};
  const formatters = new Map();
  function formatter(key, Formatter, options) {
    if (!formatters.has(key)) formatters.set(key, new Formatter(locale, options));
    return formatters.get(key);
  }
  for (const element of document.querySelectorAll('[data-uipro-value]')) {
    try {
      const {uiproValue: type, rawValue: value, currency, timeZone} = element.dataset;
      if (type === 'number') {
        const decimal = formatter(type, Intl.NumberFormat, numberOptions);
        const unsigned = value.replace(/^-/, '');
        const magnitude = Number(unsigned);
        // Preserve Intl's rounding at the decimal precision boundary.
        const roundsToZero = magnitude > 0 && magnitude < minimumDecimal && decimal.format(unsigned) === decimal.format(0);
        const display = roundsToZero ? formatter('scientific-number', Intl.NumberFormat, scientificOptions) : decimal;
        element.textContent = display.format(value);
      } else if (type === 'money') {
        element.textContent = formatter(type + currency, Intl.NumberFormat, {style: 'currency', currency}).format(value);
      } else if (type === 'date') {
        element.textContent = formatter(type, Intl.DateTimeFormat, {...dateOptions, timeZone: 'UTC'})
          .format(new Date(value + 'T00:00:00Z'));
      } else if (type === 'timestamp') {
        element.textContent = formatter(type + timeZone, Intl.DateTimeFormat, {
          ...dateOptions, hour: 'numeric', minute: '2-digit', timeZone, timeZoneName: 'short',
        }).format(new Date(value));
      }
    } catch (_) {
      // Keep the original fallback if this runtime lacks the requested formatter.
    }
  }
})();
"""


@lru_cache(maxsize=128)
def _known_zone(zone):
    try:
        ZoneInfo(zone)
        return True
    except ZoneInfoNotFoundError:
        # Windows Python usually lacks the IANA database. The installed CLI
        # runtime has its own. Pass only the identifier as data.
        node = which("node")
        if node is None:
            return False
        try:
            checked = run(
                [node, "-e", "new Intl.DateTimeFormat('en', {timeZone: process.argv[1]})", zone],
                stdin=DEVNULL, stdout=DEVNULL, stderr=DEVNULL, timeout=3, check=False,
            )
        except (OSError, TimeoutExpired):
            return False
        return checked.returncode == 0


def _parts(spec, field, allowed):
    kind = spec.get("type")
    if not isinstance(kind, str) or kind not in allowed:
        raise ValueError(f"{field}.type must be one of {', '.join(allowed)}.")
    check_fields(spec, ("type", "value", *_FORMAT_FIELDS[kind]), field=field)
    value = spec["value"]
    if kind == "number":
        if not (type(value) is int or (type(value) is float and isfinite(value))):
            raise ValueError(f"{field}.value must be a finite number.")
        return kind, str(value), "", str(value)
    if kind == "money":
        currency = spec["currency"]
        if not isinstance(currency, str) or not _CURRENCY.fullmatch(currency):
            raise ValueError(f"{field}.currency must be a three-letter uppercase currency code.")
        if not isinstance(value, str) or not _AMOUNT.fullmatch(value):
            raise ValueError(f"{field}.value must be a decimal amount string.")
        return kind, value, f' data-currency="{currency}"', f"{value} {currency}"
    if kind == "date":
        try:
            if isinstance(value, str) and _DATE.fullmatch(value):
                date.fromisoformat(value)
                return kind, value, "", value
        except ValueError:
            pass
        raise ValueError(f"{field}.value must be a valid YYYY-MM-DD date.")
    try:
        if not isinstance(value, str) or not _TIMESTAMP.fullmatch(value):
            raise ValueError
        datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as error:
        raise ValueError(f"{field}.value must be an ISO timestamp with seconds and an offset.") from error
    zone = spec["time_zone"]
    if zone != "UTC" and (
        not isinstance(zone, str) or len(zone) > 100 or not _TIME_ZONE.fullmatch(zone) or not _known_zone(zone)
    ):
        raise ValueError(f"{field}.time_zone must be UTC or a recognized IANA area/location time zone.")
    return kind, value, f' data-time-zone="{zone}"', f"{value} ({zone})"


def localized_markup(spec, field, allowed=tuple(_FORMAT_FIELDS)):
    """Keep the formatter input and original readable value in the generated HTML."""
    kind, raw, attributes, fallback = _parts(spec, field, allowed)
    tag = "time" if kind in {"date", "timestamp"} else "bdi"
    if tag == "time":
        attributes += f' dir="auto" datetime="{raw}"'
    return f'<{tag} data-uipro-value="{kind}" data-raw-value="{raw}"{attributes}>{escape(fallback)}</{tag}>'


def localized_fallback(spec, field):
    """Use the same textual representation for opt-in collection search."""
    return _parts(spec, field, tuple(_FORMAT_FIELDS))[3]
