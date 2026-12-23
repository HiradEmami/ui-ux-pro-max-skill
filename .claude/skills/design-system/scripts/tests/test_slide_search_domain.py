"""detect_domain must match keywords as whole words, not substrings."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from slide_search_core import detect_domain, search  # noqa: E402


def test_substring_does_not_trigger_domain():
    # "pas" is inside "passion" and "bar" inside "barrier"; neither is a keyword hit
    assert detect_domain("passion barrier") == "strategy"


def test_whole_word_still_matches():
    assert detect_domain("bar chart of revenue") == "chart"
    assert detect_domain("AIDA formula") == "copy"
    assert detect_domain("investor pitch") == "strategy"


def test_plural_forms_still_match():
    assert detect_domain("charts") == "chart"
    assert detect_domain("testimonials") == "copy"
    assert detect_domain("slides columns") == "layout"


def test_hyphenated_query_matches_its_parts():
    # The tokenizer keeps "bar-chart" as one token; its parts are still whole words
    assert detect_domain("bar-chart") == "chart"
    assert detect_domain("pie-chart") == "chart"
    assert detect_domain("line-chart of revenue") == "chart"
    assert detect_domain("pie-charts") == "chart"


def test_hyphenated_compound_keyword_still_matches():
    # Without the compound keyword "all-hands", "chart" alone would win
    assert detect_domain("all-hands chart") == "strategy"


def test_substring_inside_a_hyphenated_part_does_not_trigger_domain():
    # "bar" is only a substring of "barrier", and "pas" of "passion", in these parts
    assert detect_domain("barrier-free passion-led") == "strategy"


def test_hyphenated_chart_query_returns_chart_results():
    result = search("bar-chart")
    assert result["domain"] == "chart"
    assert result["count"] > 0
