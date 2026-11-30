"""Integration regressions for overlay interactions and reusable content blocks."""

from base64 import b64encode
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from test_template_presets import PHOTO, PageMarkup, definitions, export_site_data, render_page


OVERLAY_EVENTS = {
    "overlay-confirm": {"decision"},
    "overlay-typed-confirm": {"decision", "confirmation"},
    "overlay-select": {"selection"},
    "overlay-multi-select": {"selection"},
    "overlay-vote": {"choice"},
    "overlay-rating": {"rating"},
    "overlay-feedback": {"feedback"},
    "overlay-report-issue": {"category", "summary", "details"},
    "overlay-preferences": {"preferences"},
    "overlay-date": {"date"},
    "acknowledge": {"acknowledged"},
}
OVERLAY_RUNTIME = 'document.querySelectorAll("[data-template-overlay]")'


def preset_content(image_url, target="#template-section-help"):
    choices = [{"label": "First", "value": "first"}, {"label": "Second", "value": "second"}]
    action = {"label": "Read guide", "url": target}
    image = {"src": image_url, "alt": "A desk pad"}
    fields = {
        "overlay-confirm": {"description": "Review the local action."},
        "overlay-typed-confirm": {"description": "Type to confirm.", "confirmation": "CONFIRM"},
        "overlay-select": {"prompt": "Choose a plan.", "options": choices},
        "overlay-multi-select": {"prompt": "Choose topics.", "options": choices},
        "overlay-vote": {"prompt": "Vote for a topic.", "options": choices},
        "overlay-rating": {},
        "overlay-feedback": {},
        "overlay-report-issue": {"categories": choices},
        "overlay-preferences": {"options": choices},
        "overlay-date": {"min": "2026-11-01", "max": "2026-11-30", "value": "2026-11-24"},
        "overlay-notice": {"message": "Read the latest notice.", "action": action},
        "overlay-welcome": {"intro": "Welcome to the guide.", "features": ["Printed notes"]},
        "overlay-shortcuts": {"shortcuts": [{"label": "Go back", "keys": ["Alt", "Left"]}]},
        "overlay-image-preview": {"image": image, "caption": "Desk pad"},
        "overlay-share": {"url": "https://example.com/share"},
        "overlay-code": {"code": "<literal>\nprint('hello')", "language": "Python"},
        "overlay-acknowledge": {"message": "Read this notice."},
        "overlay-download": {"file": {"label": "Guide", "url": "https://example.com/guide.pdf"}},
        "overlay-quick-actions": {"actions": [action]},
        "overlay-detail-drawer": {
            "description": "Read product details.", "details": [{"label": "Size", "value": "Large"}],
        },
        "faq": {"items": [{"question": "When does it ship?", "answer": "On Tuesday."}]},
        "pricing": {"plans": [{"name": "Standard", "price": "$12", "featured": True, "action": action}]},
        "testimonials": {"items": [{"quote": "This was useful.", "name": "Rowan", "image": image}]},
        "tabs": {"items": [{"label": "Overview", "body": "Start here."}, {"label": "Details", "body": "Read more."}]},
        "cta": {"description": "Read the guide.", "primary": action},
        "newsletter": {"action": "https://example.com/subscribe", "email_field": "subscriber"},
        "steps": {"items": [{"title": "Start", "description": "Open your notes."}]},
        "help": {
            "topics": [{"title": "Find supplies", "body": "Check your kit."}],
            "glossary": [{"term": "Kit", "definition": "Required supplies."}],
        },
        "back-to-top": {},
    }
    return {kind: {"title": kind, **payload} for kind, payload in fields.items()}


class PresetMarkup(PageMarkup):
    def __init__(self, source):
        self.forms = []
        self._form = None
        self._in_label = False
        self.nested_forms = False
        super().__init__(source)

    def handle_starttag(self, tag, attributes):
        super().handle_starttag(tag, attributes)
        attrs = dict(attributes)
        if tag == "form":
            self.nested_forms |= self._form is not None
            self._form = {"attrs": attrs, "controls": [], "labels": set(), "disabled": False, "fallback": False}
            self.forms.append(self._form)
        elif self._form is not None:
            if tag == "label":
                self._in_label = True
                if "for" in attrs:
                    self._form["labels"].add(attrs["for"])
            elif tag in {"input", "select", "textarea"}:
                self._form["controls"].append((attrs, self._in_label))
            elif tag == "fieldset" and "disabled" in attrs and "data-overlay-enable" in attrs:
                self._form["disabled"] = True
            elif tag == "noscript":
                self._form["fallback"] = True

    def handle_endtag(self, tag):
        if tag == "label":
            self._in_label = False
        elif tag == "form":
            self._form = None


class TemplateOverlayPresetTests(unittest.TestCase):
    def assert_valid_page_targets(self, markup):
        ids = [attrs["id"] for _, attrs in markup.tags if "id" in attrs]
        self.assertEqual(len(ids), len(set(ids)))
        targets = set(ids)
        for tag, attrs in markup.tags:
            for name in ("aria-labelledby", "aria-describedby", "aria-controls", "for", "data-overlay-title",
                         "popovertarget", "data-native-overlay"):
                if name in attrs:
                    self.assertTrue(set(attrs[name].split()).issubset(targets), attrs)
            if tag == "a" and attrs.get("href", "").startswith("#"):
                self.assertIn(attrs["href"][1:], targets)
        return targets

    def test_cta_site_links_are_verified_and_do_not_require_scripts(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            folder = root / "data"
            folder.mkdir()
            config = {"brief": "operations dashboard", "pages": [
                {"template": "dashboard", "slug": "help", "presentation": {"presets": definitions("cta")}},
                {"template": "dashboard", "slug": "operations"},
            ]}
            content = {"pages": {"help": {"presets": {"cta": {
                "title": "Order support",
                "description": "Open the latest shipping summary.",
                "primary": {"label": "Shipping status", "url": "../operations/index.html"},
                "secondary": {"label": "Overview", "url": "#dashboard-overview"},
            }}}}}
            (folder / "config.json").write_text(json.dumps(config), encoding="utf-8")
            (folder / "content.json").write_text(json.dumps(content), encoding="utf-8")
            exported = root / "site"
            export_site_data(folder, exported)
            markup = PresetMarkup((exported / "pages/help/index.html").read_text(encoding="utf-8"))
            primary, secondary = (link for link in markup.attrs("a") if "cta-action" in link.get("class", "").split())
            self.assertIn("data-preset-nav-link", primary)
            self.assertNotIn("data-preset-action", primary)
            self.assertTrue((exported / "pages/help" / primary["href"]).resolve().is_file())
            self.assertEqual("#dashboard-overview", secondary["href"])
            self.assertIn("data-preset-action", secondary)
            self.assertNotIn("data-preset-nav-link", secondary)
            self.assertFalse(markup.attrs("script"))

            config["pages"].pop()
            (folder / "config.json").write_text(json.dumps(config), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "missing site pages"):
                export_site_data(folder, root / "incomplete")
            self.assertFalse((root / "incomplete").exists())

    def test_export_all_overlays_and_blocks_as_one_standalone_page(self):
        inline = "data:image/jpeg;base64," + b64encode(PHOTO.read_bytes()).decode("ascii")
        content = preset_content(inline)
        source = render_page("operations dashboard", "dashboard", rtl=True, content={"presets": content},
                             presentation={"presets": definitions(*content)})
        markup = PresetMarkup(source)
        self.assertEqual(list(content), [attrs["data-preset"] for attrs in markup.presets()])
        self.assertEqual((20, 9), (sum(kind.startswith("overlay-") for kind in content),
                                  sum(not kind.startswith("overlay-") for kind in content)))
        self.assertEqual("dashboard-overview", markup.attrs("h1")[0]["id"])
        self.assertEqual(1, source.count(OVERLAY_RUNTIME))
        self.assertEqual(1, source.count('new FormData(form).entries()'))
        self.assertIn("uipro:overlay-action", source)
        self.assertIn("&lt;literal&gt;", source)
        self.assertTrue(any(attrs.get("src") == inline for attrs in markup.attrs("img")))
        targets = self.assert_valid_page_targets(markup)

        overlays = [attrs for attrs in markup.attrs("div") if "data-template-overlay" in attrs]
        native = [attrs for attrs in markup.attrs("div") if "data-native-overlay" in attrs]
        self.assertEqual((13, 7), (len(overlays), len(native)))
        self.assertTrue(all(attrs["dir"] == "rtl" for attrs in (*overlays, *native)))
        details = [attrs for attrs in markup.attrs("details")
                   if "template-overlay-fallback" in attrs.get("class", "").split()]
        self.assertEqual(20, len(details))
        panels = [attrs for attrs in details if "popover" in attrs]
        self.assertEqual(len(native), len(panels))
        self.assertEqual(1, sum(attrs["data-placement"] == "drawer" for attrs in panels))
        for panel in panels:
            controls = [attrs for attrs in markup.attrs("button") if attrs.get("popovertarget") == panel["id"]]
            self.assertEqual(["toggle", "hide"], [attrs.get("popovertargetaction", "toggle") for attrs in controls])
        self.assertFalse(markup.nested_forms)

        local = {form["attrs"]["data-overlay-event"]: form for form in markup.forms
                 if "data-overlay-form" in form["attrs"]}
        self.assertEqual(set(OVERLAY_EVENTS), set(local))
        for event, form in local.items():
            with self.subTest(event=event):
                self.assertEqual("dialog", form["attrs"]["method"])
                self.assertNotIn("action", form["attrs"])
                self.assertTrue(form["disabled"])
                self.assertTrue(form["fallback"])
                self.assertEqual(OVERLAY_EVENTS[event], {attrs["name"] for attrs, _ in form["controls"]})
                for attrs, nested_label in form["controls"]:
                    if attrs.get("type") != "hidden":
                        self.assertTrue(nested_label or attrs.get("id") in form["labels"], attrs)

        newsletter, = [form for form in markup.forms if "data-overlay-form" not in form["attrs"]]
        self.assertEqual("post", newsletter["attrs"]["method"])
        self.assertEqual("https://example.com/subscribe", newsletter["attrs"]["action"])
        self.assertEqual(["subscriber"], [attrs["name"] for attrs, _ in newsletter["controls"]])
        self.assertIn("template-page-top", targets)
        hrefs = {attrs["href"] for attrs in markup.attrs("a") if "href" in attrs}
        self.assertIn("#template-page-top", hrefs)
        primary, = [attrs for attrs in markup.attrs("a") if "cta-primary" in attrs.get("class", "").split()]
        self.assertIn("data-preset-action", primary)
        self.assertEqual("#template-section-help", primary["href"])
        self.assertTrue(any(href.startswith("#preset-help-") for href in hrefs))

    def test_site_exports_local_image_and_a_single_shared_overlay_runtime(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            data = root / "data"
            data.mkdir()
            (data / "desk.jpg").write_bytes(PHOTO.read_bytes())
            content = preset_content("desk.jpg", target="#template-section-1")
            content["cta"]["primary"] = {"label": "Show image", "url": "#template-section-overlay-image-preview"}
            shop = ("overlay-image-preview", "overlay-notice", "cta", "back-to-top")
            landing = ("overlay-confirm", "overlay-code")
            passive = ("overlay-welcome", "overlay-shortcuts")
            (data / "config.json").write_text(json.dumps({
                "brief": "stationery products", "pages": [
                    {"template": "shop-catalog", "slug": "shop", "presentation": {"presets": definitions(*shop)}},
                    {"template": "landing", "slug": "landing", "presentation": {"presets": definitions(*landing)}},
                    {"template": "content", "slug": "passive", "presentation": {"presets": definitions(*passive)}},
                ],
            }), encoding="utf-8")
            (data / "content.json").write_text(json.dumps({
                "pages": {
                    "shop": {"presets": {kind: content[kind] for kind in shop}},
                    "landing": {"presets": {kind: content[kind] for kind in landing}},
                    "passive": {"presets": {kind: content[kind] for kind in passive}},
                },
            }), encoding="utf-8")
            output = root / "site"
            export_site_data(data, output)

            runtime = output / "assets/overlays.js"
            self.assertEqual([runtime], list(output.rglob("overlays.js")))
            self.assertEqual(1, runtime.read_text(encoding="utf-8").count(OVERLAY_RUNTIME))
            for slug, expected, needs_runtime in (("shop", shop, True), ("landing", landing, True),
                                                  ("passive", passive, False)):
                path = output / f"pages/{slug}/index.html"
                source = path.read_text(encoding="utf-8")
                markup = PresetMarkup(source)
                self.assert_valid_page_targets(markup)
                self.assertEqual(list(expected), [attrs["data-preset"] for attrs in markup.presets()])
                self.assertNotIn(OVERLAY_RUNTIME, source)
                scripts = [attrs.get("src") for attrs in markup.attrs("script")]
                self.assertEqual(["../../assets/overlays.js"] if needs_runtime else [], scripts, slug)
                if slug == "shop":
                    assets = [attrs["src"] for attrs in markup.attrs("img")]
                    self.assertTrue(assets)
                    self.assertTrue(all(src.startswith("data:image/jpeg;base64,") for src in assets))

    def test_passive_overlay_opens_declaratively_without_standalone_script(self):
        source = render_page("operations dashboard", "dashboard", content={"presets": {
            "notice": {"title": "Notice", "message": "Read the latest notice."},
        }}, presentation={"presets": [{"preset": "overlay-notice", "key": "notice"}]})
        markup = PresetMarkup(source)
        self.assert_valid_page_targets(markup)
        panel, = [attrs for attrs in markup.attrs("details") if "popover" in attrs]
        self.assertEqual([], markup.attrs("script"))
        self.assertIn("Read the latest notice.", source)
        opener, = [attrs for attrs in markup.attrs("button")
                   if attrs.get("popovertarget") == panel["id"] and attrs.get("popovertargetaction") != "hide"]
        self.assertEqual("button", opener["type"])

    def test_confirmation_cancel_and_visible_titles_share_rendered_markup(self):
        source = render_page(
            "operations dashboard", "dashboard", language="es", content={"presets": {
                "confirm": {"title": "Draft & review", "description": "Review the change."},
                "notice": {"title": "Service & status", "message": "Read the service notice."},
            }}, presentation={"presets": [
                {"preset": "overlay-confirm", "key": "confirm"},
                {"preset": "overlay-notice", "key": "notice"},
            ]},
        )
        markup = PresetMarkup(source)
        self.assert_valid_page_targets(markup)
        cancel, = [attrs for attrs in markup.attrs("button") if "data-overlay-cancel" in attrs]
        self.assertEqual("button", cancel["type"])
        self.assertIn("hidden", cancel)
        self.assertIn(">Cancelar</button>", source)
        self.assertIn('id="overlay-title-template-section-confirm" dir="auto">Draft &amp; review</h3>', source)
        self.assertIn('id="overlay-title-template-section-notice" dir="auto">Service &amp; status</h3>', source)
        self.assertIn('role="dialog" aria-labelledby="overlay-title-template-section-notice"', source)

    def test_default_does_not_gain_overlay_runtime_or_top_marker(self):
        source = render_page("operations dashboard", "dashboard")
        self.assertNotIn(OVERLAY_RUNTIME, source)
        self.assertNotIn('id="template-page-top"', source)
        self.assertEqual([], PresetMarkup(source).presets())

    def test_rejects_invalid_overlay_inputs_and_preset_actions(self):
        content = preset_content("unused")
        invalid_payloads = (
            ("overlay-select", {"options": [{"label": "Only", "value": "first"}]}),
            ("overlay-date", {"min": "2026-12-01"}),
            ("overlay-typed-confirm", {"confirmation": " CONFIRM"}),
            ("cta", {"primary": {"label": "Missing", "url": "#missing-anchor"}}),
            ("cta", {"primary": {"label": "Unsafe", "url": "javascript:alert(1)"}}),
            ("newsletter", {"action": "http://example.com/subscribe"}),
            ("help", {"topics": []}),
        )
        for kind, overrides in invalid_payloads:
            with self.subTest(kind=kind, overrides=overrides), self.assertRaises(ValueError):
                render_page("operations dashboard", "dashboard",
                            content={"presets": {kind: {**content[kind], **overrides}}},
                            presentation={"presets": definitions(kind)})


if __name__ == "__main__":
    unittest.main()
