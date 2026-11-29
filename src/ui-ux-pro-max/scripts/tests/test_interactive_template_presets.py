"""Regression checks for real interactivity exposed through template presets."""

from html.parser import HTMLParser
from pathlib import Path
import sys
import tempfile
import unittest


SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))

from render_page import render_page
from render_site import export_site


class Markup(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.nodes = []
        self.feed(source)
        self.close()

    def handle_starttag(self, tag, attrs):
        self.nodes.append((tag, dict(attrs)))

    def find(self, tag, **attrs):
        return [fields for name, fields in self.nodes
                if tag == name and all(fields.get(key) == value for key, value in attrs.items())]


class InteractivePresetTests(unittest.TestCase):
    def test_timer_can_start_from_a_local_action_and_overlay(self):
        definitions = [
            {"preset": "cta", "key": "begin"},
            {"preset": "timer", "key": "break"},
            {"preset": "overlay-confirm", "key": "confirm"},
        ]
        content = {"presets": {
            "begin": {"title": "Take a break", "description": "Pause the work.",
                      "primary": {"label": "Start", "url": "#template-section-break"}},
            "break": {"title": "Break", "duration_seconds": 60, "start_on_overlay": "confirm"},
            "confirm": {"title": "Confirm", "description": "Confirm the change."},
        }}
        html = render_page("operations dashboard", "dashboard", content=content,
                           presentation={"presets": definitions})
        self.assertIn('data-timer-overlay="template-section-confirm"', html)
        self.assertIn('href="#template-section-break"', html)
        self.assertIn("uipro:timer-complete", html)
        self.assertIn("uipro:overlay-action", html)

    def test_site_sends_only_the_visible_timer_and_date_runtimes(self):
        timer = {"template": "content", "slug": "timer", "presentation": {
            "presets": [{"preset": "timer", "key": "break"}],
        }, "content": {"presets": {"break": {"title": "Break", "duration_seconds": 60}}}}
        date = {"template": "landing", "slug": "date", "presentation": {
            "presets": [{"preset": "date-picker", "key": "date"}],
        }, "content": {"presets": {"date": {"title": "Date", "value": "2028-02-29"}}}}
        with tempfile.TemporaryDirectory() as temporary:
            site = Path(temporary) / "site"
            export_site("operations dashboard", site, pages=[timer, date, {"template": "dashboard"}])
            for slug, expected in (("timer", ["../../assets/timer.js"]), ("date", ["../../assets/date-picker.js"]),
                                   ("dashboard", [])):
                with self.subTest(slug=slug):
                    page = site / "pages" / slug / "index.html"
                    markup = Markup(page.read_text(encoding="utf-8"))
                    self.assertEqual(expected, [attrs.get("src") for attrs in markup.find("script")])
                    self.assertTrue(all((page.parent / reference).is_file() for reference in expected))
            self.assertIn("uipro:timer-complete", (site / "assets/timer.js").read_text(encoding="utf-8"))
            self.assertIn("uipro:date-selected", (site / "assets/date-picker.js").read_text(encoding="utf-8"))

    def test_timer_rejects_a_source_overlay_without_an_action_before_site_is_written(self):
        page = {
            "template": "dashboard",
            "presentation": {"presets": [
                {"preset": "timer", "key": "wait"}, {"preset": "overlay-notice", "key": "info"},
            ]},
            "content": {"presets": {
                "wait": {"title": "Wait", "duration_seconds": 90, "start_on_overlay": "info"},
                "info": {"title": "Info", "message": "This overlay displays a note."},
            }},
        }
        with tempfile.TemporaryDirectory() as temporary:
            site = Path(temporary) / "site"
            with self.assertRaisesRegex(ValueError, "visible action overlay"):
                export_site("operations dashboard", site, pages=[page])
            self.assertFalse(site.exists())

    def test_native_date_uses_canonical_bounds_on_the_page_and_in_an_overlay(self):
        dates = {"min": "2028-01-01", "value": "2028-02-29", "max": "2028-03-31"}
        definitions = [{"preset": "date-picker", "key": "date"}, {"preset": "overlay-date", "key": "overlay"}]
        content = {"presets": {"date": {"title": "Date", **dates}, "overlay": {"title": "Other date", **dates}}}
        html = render_page("appointment website", "content", content=content,
                           presentation={"presets": definitions}, rtl=True)
        inputs = Markup(html).find("input", type="date")
        self.assertEqual(2, len(inputs))
        self.assertTrue(all(dates.items() <= field.items() for field in inputs))
        self.assertIn("uipro:date-selected", html)
        for key in ("date", "overlay"):
            with self.subTest(key=key):
                content["presets"][key]["value"] = "2028-04-01"
                with self.assertRaisesRegex(ValueError, "date range"):
                    render_page("appointment website", "content", content=content,
                                presentation={"presets": definitions})
                content["presets"][key]["value"] = dates["value"]

    def test_single_tab_keeps_readable_content_without_loading_a_script(self):
        html = render_page("operations dashboard", "content", content={"presets": {
            "views": {"title": "Views", "items": [{"label": "Overview", "body": "The order is ready."}]},
        }}, presentation={"presets": [{"preset": "tabs", "key": "views"}]})
        self.assertIn("The order is ready.", html)
        self.assertIn('data-tabs-redundant-heading>Overview', html)
        self.assertEqual([], Markup(html).find("script"))

    def test_date_picker_associates_its_native_bounds_and_feedback(self):
        markup = Markup(render_page(
            "appointment website", "content",
            presentation={"presets": [{"preset": "date-picker", "key": "date"}]},
            content={"presets": {"date": {
                "title": "Delivery", "description": "Choose a delivery date.",
                "min": "2028-02-01", "max": "2028-03-31", "value": "2028-02-29",
            }}},
        ))
        field, = markup.find("input", type="date")
        description_ids = set(field["aria-describedby"].split())
        self.assertIn(markup.find("p", **{"class": "date-picker-description"})[0]["id"], description_ids)
        self.assertIn(markup.find("p", **{"class": "date-picker-range"})[0]["id"], description_ids)
        self.assertIn(markup.find("p", **{"class": "date-picker-status"})[0]["id"], description_ids)
        self.assertEqual(["2028-02-01", "2028-03-31"],
                         [time["datetime"] for time in markup.find("time")])

    def test_appointments_group_dated_choices_and_keep_booking_links_native(self):
        def render(slots):
            return render_page(
                "appointment website", "content",
                presentation={"presets": [
                    {"preset": "appointment", "key": "appointments"},
                    {"preset": "appointment", "key": "walk-in"},
                ]},
                content={"presets": {
                    "appointments": {"title": "Appointments", "timezone": "Europe/Amsterdam", "slots": slots},
                    "walk-in": {"title": "Walk-in", "timezone": "UTC", "slots": [{"label": "09:00"}],
                                "booking_url": "https://example.test/book"},
                }},
            )

        slots = [
            {"label": "11:30", "date": "2028-03-04", "booking_url": "https://example.test/book/later"},
            {"label": "10:00", "date": "2028-02-29", "booking_url": "https://example.test/book/morning"},
            {"label": "14:00", "date": "2028-02-29", "available": False,
             "booking_url": "https://example.test/book/unavailable"},
        ]
        markup = Markup(render(slots))
        choices = markup.find("input", type="radio")
        self.assertEqual(["10:00", "11:30", "09:00"], [choice["value"] for choice in choices])
        self.assertEqual(choices[0]["name"], choices[1]["name"])
        self.assertNotEqual(choices[0]["name"], choices[2]["name"])
        all_ids = {attrs["id"] for _, attrs in markup.nodes if "id" in attrs}
        self.assertTrue(all(set(choice["aria-describedby"].split()) <= all_ids for choice in choices))
        day_links = [item["href"] for item in markup.find("a")
                     if item.get("href", "").startswith("#template-section-appointments-day-")]
        self.assertEqual(["#template-section-appointments-day-2028-02-29",
                          "#template-section-appointments-day-2028-03-04"], day_links)
        self.assertTrue(all(link[1:] in all_ids for link in day_links))
        links = {item["href"] for item in markup.find("a", **{"class": "appointment-booking"})}
        self.assertEqual({"https://example.test/book", "https://example.test/book/later",
                          "https://example.test/book/morning"}, links)
        self.assertEqual([], markup.find("script"))

        slots[1]["date"] = "2028-02-30"
        with self.assertRaisesRegex(ValueError, r"slots\[2\]\.date must use a valid YYYY-MM-DD"):
            render(slots)

    def test_collapsible_groups_use_native_details_and_separate_group_names(self):
        groups = {"title": "Sections", "exclusive": True, "items": [
            {"label": "One", "body": "First.", "open": True}, {"label": "Two", "body": "Second."},
        ]}
        html = render_page("operations dashboard", "content",
                           content={"presets": {"group-one": groups, "group-two": groups}},
                           presentation={"presets": [
                               {"preset": "collapsible", "key": "group-one"},
                               {"preset": "collapsible", "key": "group-two"},
                           ]})
        tags = Markup(html)
        details = tags.find("details")
        self.assertEqual(4, len(details))
        self.assertEqual(2, len({item["name"] for item in details}))
        self.assertEqual(2, sum("open" in item for item in details))
        self.assertEqual([], tags.find("script"))


if __name__ == "__main__":
    unittest.main()
