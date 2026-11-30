"""Verify chart points, localized summaries, and offline site assets."""

from copy import deepcopy
from html.parser import HTMLParser
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from render_page import render_page
from render_site import export_site_data


DEFINITIONS = {"presets": [{"preset": "chart", "key": "trend"}]}


def number(value):
    return {"type": "number", "value": value}


def chart(kind="line"):
    return {
        "title": "Weekly volume",
        "kind": kind,
        "unit": "requests",
        "points": [{"label": label, "value": None if value is None else number(value)}
                   for label, value in (("Mon", -1250), ("Tue", 0), ("Wed", None), ("Thu", 2370), ("Fri", 1200))],
    }


def page(data, language="en"):
    return render_page("operations dashboard", "dashboard", content={"presets": {"trend": data}},
                       presentation=DEFINITIONS, language=language)


class Markup(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.elements = []
        self.feed(source)
        self.close()

    def handle_starttag(self, tag, attrs):
        self.elements.append((tag, dict(attrs)))

    def attrs(self, tag, class_name=None):
        return [attrs for element, attrs in self.elements
                if element == tag and (class_name is None or attrs.get("class") == class_name)]


class ChartPresetTests(unittest.TestCase):
    def test_line_gaps_zero_signed_baseline_and_table_share_the_same_points(self):
        source = page(chart(), "fa")
        markup = Markup(source)
        self.assertIn('dir="rtl"', source)
        self.assertIn("دامنهٔ ثبت‌شده", source)
        self.assertIn("گزارش نشده", source)
        self.assertIn('<bdi class="chart-unit">requests</bdi>', source)
        self.assertEqual(2, len(markup.attrs("polyline", "chart-line")))
        points = markup.attrs("path", "chart-point")
        self.assertEqual(4, len(points))
        self.assertTrue(points[0]["d"].startswith("M270 "))
        self.assertTrue(points[1]["d"].startswith("M210 "))
        self.assertIn('data-raw-value="-1250"', source)
        self.assertIn('data-raw-value="0"', source)
        self.assertIn('data-raw-value="2370"', source)
        self.assertIn('<th scope="row"><bdi>Wed</bdi></th>', source)
        self.assertIn('template-section-trend-heading', [attrs.get("aria-labelledby") for attrs in markup.attrs("table")])

    def test_bars_mark_zero_without_fabricating_a_value_for_a_gap(self):
        source = page(chart("bar"))
        markup = Markup(source)
        zero, = markup.attrs("line", "chart-zero")
        zero_mark, = markup.attrs("line", "chart-zero-bar")
        self.assertEqual(zero["y1"], zero_mark["y1"])
        negative, positive, remainder = markup.attrs("rect", "chart-bar")
        self.assertEqual(float(zero["y1"]), float(negative["y"]))
        self.assertLess(float(positive["y"]), float(zero["y1"]))
        self.assertLess(float(remainder["y"]), float(zero["y1"]))
        self.assertIn("Recorded range", source)
        self.assertEqual(1, len([attrs for attrs in markup.attrs("span") if "data-metric-missing" in attrs]))

        empty = chart("bar")
        for point in empty["points"]:
            point["value"] = None
        source = page(empty)
        self.assertNotIn('class="chart-svg"', source)
        self.assertIn("No values were recorded.", source)
        self.assertEqual(5, len([attrs for attrs in Markup(source).attrs("span") if "data-metric-missing" in attrs]))

    def test_invalid_or_incomparable_measurements_are_rejected(self):
        for value in ("10", {"type": "number", "value": True}, {"type": "number", "value": float("inf")},
                      {"type": "date", "value": "2026-04-01"}):
            with self.subTest(value=value):
                series = chart()
                series["points"][0]["value"] = value
                with self.assertRaisesRegex(ValueError, r"Chart\.points"):
                    page(series)
        currency = chart()
        currency["points"] = [
            {"label": "Jan", "value": {"type": "money", "currency": "EUR", "value": "20.50"}},
            {"label": "Feb", "value": {"type": "money", "currency": "EUR", "value": "-2.75"}},
        ]
        self.assertIn('data-currency="EUR"', page(currency))
        currency["points"][1]["value"]["currency"] = "USD"
        with self.assertRaisesRegex(ValueError, "one value type and one currency"):
            page(currency)

    def test_site_uses_shared_records_and_only_the_existing_formatter(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            config = {
                "brief": "Operations dashboard",
                "pages": [
                    {"template": "dashboard", "slug": "measure", "language": "fa", "presentation": DEFINITIONS},
                    {"template": "dashboard", "slug": "plain"},
                ],
            }
            payload = deepcopy(chart())
            typed = payload["points"]
            payload["points"] = {"$data": "volume.points"}
            content = {"data": {"volume": {"points": typed}}, "pages": {"measure": {"presets": {"trend": payload}}}}
            inputs, output = root / "input", root / "site"
            inputs.mkdir()
            (inputs / "config.json").write_text(json.dumps(config), encoding="utf-8")
            (inputs / "content.json").write_text(json.dumps(content), encoding="utf-8")
            index = export_site_data(inputs, output)
            self.assertEqual((output / "index.html").resolve(), index)
            measure = Markup((output / "pages/measure/index.html").read_text(encoding="utf-8"))
            plain = Markup((output / "pages/plain/index.html").read_text(encoding="utf-8"))
            self.assertEqual(1, len(measure.attrs("svg", "chart-svg")))
            self.assertEqual([], plain.attrs("svg", "chart-svg"))
            self.assertEqual([], measure.attrs("style"))
            self.assertFalse(any("style" in attrs for _, attrs in measure.elements))
            self.assertEqual(["../../assets/localized-values.js"], [attrs["src"] for attrs in measure.attrs("script")])
            self.assertEqual([], plain.attrs("script"))


if __name__ == "__main__":
    unittest.main()
