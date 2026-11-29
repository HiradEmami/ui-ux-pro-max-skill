"""Resolve language and direction for one local render."""

from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass
import re


UI_LANGUAGES = ("en", "fa", "ar", "he", "zh", "ja", "hi", "de", "es", "fr")
_RTL_LANGUAGES = frozenset({
    "ar", "arc", "bal", "bqi", "ckb", "dv", "fa", "he", "iw", "khw", "ks", "lrc",
    "mzn", "nqo", "pnb", "ps", "sd", "skr", "syr", "ug", "ur", "yi",
})
_RTL_SCRIPTS = frozenset({
    "Adlm", "Arab", "Armi", "Avst", "Chrs", "Elym", "Hatr", "Hebr", "Hung",
    "Khar", "Lydi", "Mand", "Mani", "Mend", "Merc", "Mero", "Narb", "Nbat",
    "Nkoo", "Orkh", "Ougr", "Palm", "Phli", "Phlp", "Phnx", "Prti", "Rohg",
    "Samr", "Sarb", "Sogd", "Sogo", "Syrc", "Thaa", "Yezi",
})
_GRANDFATHERED = {
    tag.lower(): tag
    for tag in (
        "art-lojban", "cel-gaulish", "en-GB-oed", "i-ami", "i-bnn", "i-default",
        "i-enochian", "i-hak", "i-klingon", "i-lux", "i-mingo", "i-navajo",
        "i-pwn", "i-tao", "i-tay", "i-tsu", "no-bok", "no-nyn", "sgn-BE-FR",
        "sgn-BE-NL", "sgn-CH-DE", "zh-guoyu", "zh-hakka", "zh-min", "zh-min-nan", "zh-xiang",
    )
}
_LANGUAGE_TAG = re.compile(
    r"(?P<language>[a-z]{2,3}(?:-[a-z]{3}){0,3}|[a-z]{4,8})"
    r"(?:-(?P<script>[a-z]{4}))?"
    r"(?:-(?P<region>[a-z]{2}|[0-9]{3}))?"
    r"(?P<variants>(?:-(?:[a-z0-9]{5,8}|[0-9][a-z0-9]{3}))*)"
    r"(?P<extensions>(?:-[0-9a-wy-z](?:-[a-z0-9]{2,8})+)*)"
    r"(?P<private>-x(?:-[a-z0-9]{1,8})+)?"
)
_PRIVATE_TAG = re.compile(r"x(?:-[a-z0-9]{1,8})+")
_ACTIVE = ContextVar("template_render_locale", default=None)


@dataclass(frozen=True)
class RenderLocale:
    language: str
    rtl: bool
    explicit: bool


def _canonical_language(language):
    error = "Language must be a well-formed language tag such as en, ar-EG or zh-Hans."
    if not isinstance(language, str) or not 1 <= len(language) <= 255 or not language.isascii():
        raise ValueError(error)
    normalized = language.lower()
    if normalized in _GRANDFATHERED:
        return _GRANDFATHERED[normalized], None
    if _PRIVATE_TAG.fullmatch(normalized):
        return normalized, None
    match = _LANGUAGE_TAG.fullmatch(normalized)
    if not match:
        raise ValueError(error)
    variants = match["variants"].split("-")[1:]
    singletons = [part for part in match["extensions"].split("-") if len(part) == 1]
    if len(variants) != len(set(variants)) or len(singletons) != len(set(singletons)):
        raise ValueError(error)
    script = match["script"].title() if match["script"] else None
    region = match["region"].upper() if match["region"] else None
    tag = "-".join(part for part in (match["language"], script, region) if part)
    return tag + match["variants"] + match["extensions"] + (match["private"] or ""), script


def resolve_locale(language=None, rtl=None):
    """Resolve an authored tag and an optional explicit direction."""
    if rtl is not None and type(rtl) is not bool:
        raise ValueError("RTL must be true or false.")
    if language is None:
        return RenderLocale("fa" if rtl else "en", bool(rtl), False)
    tag, script = _canonical_language(language)
    if rtl is None:
        rtl = script in _RTL_SCRIPTS if script else tag.split("-", 1)[0] in _RTL_LANGUAGES
    return RenderLocale(tag, rtl, True)


@contextmanager
def use_locale(locale):
    """Keep a render's locale local to the current call and its helpers."""
    token = _ACTIVE.set(locale)
    try:
        yield locale
    finally:
        _ACTIVE.reset(token)


def language_tag(rtl=False):
    locale = _ACTIVE.get()
    return locale.language if locale is not None else ("fa" if rtl else "en")


def ui_language(rtl=False):
    tag = language_tag(rtl)
    primary = tag.split("-", 1)[0]
    if primary == "iw":
        primary = "he"
    if primary == "zh" and any(part in {"Hant", "TW", "HK", "MO"} for part in tag.split("-")[1:]):
        return "en"
    return primary if primary in UI_LANGUAGES else "en"


def ui_copy(rtl, mapping):
    """Select translated UI text, with English fallback and legacy en/fa keys."""
    language = ui_language(rtl)
    if language in mapping:
        return mapping[language]
    if language == "fa" and True in mapping:
        return mapping[True]
    return mapping["en"] if "en" in mapping else mapping[False]
