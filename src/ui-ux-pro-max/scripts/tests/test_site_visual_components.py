"""Regressions for the visual editor's optional components and site exports."""

from copy import deepcopy
from base64 import b64encode
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))

from render_site import export_site_data
from site_visual_components import VISUAL_COMPONENT_KINDS, apply_element_changes, component_defaults, list_elements
from template_presentation import presentation_options
from template_presets import PRESET_KINDS, render_preset_sections


def config(presentation=None):
    page = {"template": "dashboard", "slug": "operations"}
    if presentation is not None:
        page["presentation"] = presentation
    return {"brief": "Operations at a glance", "pages": [page, {"template": "landing"}]}


def edit(name, **fields):
    return {"op": name, "page": "operations", **fields}


class VisualComponentTests(unittest.TestCase):
    def test_starter_coverage_and_widths(self):
        starters = [kind for kind in PRESET_KINDS if component_defaults(kind) is not None]
        self.assertGreaterEqual(len(starters), 30)
        self.assertIsNone(component_defaults("gallery"))
        default = component_defaults("overlay-select")
        default["options"][0]["label"] = "Changed"
        self.assertNotEqual(component_defaults("overlay-select"), default)
        for kind in starters:
            with self.subTest(kind=kind):
                specs = presentation_options({
                    "presets": [{"preset": kind, "key": "test-block", "width": "half"}],
                }, "Test")["presets"]
                rendered, _ = render_preset_sections(specs, {"test-block": component_defaults(kind)}, False)
                self.assertIn('id="template-section-test-block"', rendered[0][3])
                self.assertIn('data-preset-width="half"', rendered[0][3])

    def test_registry_kinds_without_starters_accept_explicit_payloads(self):
        photo = (SCRIPTS / "template_media/desk-pad.jpg").read_bytes()
        image = {"src": "data:image/jpeg;base64," + b64encode(photo).decode("ascii"), "alt": "A desk pad"}
        item = {"image": image, "caption": "Detail"}
        explicit = {
            "contact": {"email": "hello@example.com"},
            "appointment": {"timezone": "Europe/Amsterdam", "slots": [
                {"label": "10:00", "booking_url": "https://example.com/book"},
            ]},
            "image": {"image": image},
            "slideshow": {"items": [item, item]},
            "gallery": {"items": [item]},
            "before-after": {"label": "Compare photos", "items": [
                {"image": image, "label": "Before"}, {"image": image, "label": "After"},
            ]},
            "audio-chapters": {"source": "https://example.com/audio", "label": "Audio reference",
                               "chapters": [{"title": "Introduction", "seconds": 0}]},
            "newsletter": {"action": "https://example.com/subscribe"},
            "overlay-image-preview": {"image": image},
            "overlay-share": {"url": "https://example.com/share"},
            "overlay-download": {"file": {"label": "Guide", "url": "https://example.com/guide.pdf"}},
            "overlay-quick-actions": {"actions": [{"label": "Guide", "url": "https://example.com/guide"}]},
        }
        self.assertEqual(set(explicit), {kind for kind in VISUAL_COMPONENT_KINDS if component_defaults(kind) is None})
        for kind, fields in explicit.items():
            with self.subTest(kind=kind):
                settings, body = apply_element_changes(config(), {"pages": {}}, [
                    edit("add", preset=kind, key="test-block", width="third",
                         content={"title": "Test block", **fields}),
                ])
                definitions = settings["pages"][0]["presentation"]["presets"]
                rendered, _ = render_preset_sections(definitions, body["pages"]["operations"]["presets"], True)
                self.assertIn('data-preset-width="third"', rendered[0][3])

    def test_collection_controls_require_a_data_bundle_target(self):
        self.assertIn("collection-controls", PRESET_KINDS)
        self.assertNotIn("collection-controls", VISUAL_COMPONENT_KINDS)
        with self.assertRaisesRegex(ValueError, "target in the page's data bundle"):
            apply_element_changes(config(), {"pages": {}}, [edit("add", preset="collection-controls")])

    def test_sequential_edits_keep_keys_and_do_not_change_active_documents(self):
        original, content = config(), {"pages": {}}
        changed, authored = apply_element_changes(original, content, [
            edit("add", preset="faq", key="questions"),
            edit("add", preset="table", key="status"),
            edit("resize", key="questions", width="half"),
            edit("move", key="questions", direction="down"),
            edit("add", preset="back-to-top", key="return"),
            edit("reorder", key="status", before=None),
            edit("remove", key="return"),
        ])
        self.assertEqual(list_elements(changed, authored, "operations"), [
            {"key": "questions", "preset": "faq", "width": "half", "title": "Questions", "placement": "content"},
            {"key": "status", "preset": "table", "width": "full", "title": "Status summary", "placement": "content"},
        ])
        self.assertEqual(list_elements(original, content, "operations"), [])
        self.assertEqual(content, {"pages": {}})
        reset, body = apply_element_changes(changed, authored, [
            edit("resize", key="questions", width="full"),
            edit("remove", key="questions"),
            edit("remove", key="status"),
        ])
        self.assertEqual(reset, original)
        self.assertEqual(body, content)

    def test_reorder_respects_explicit_sections_and_native_placement(self):
        original = config({"composition": "stack", "sections": {"order": ["second", "section-1"]}})
        body = {"pages": {}}
        initial, authored = apply_element_changes(original, body, [
            edit("add", preset="faq", key="first"),
            edit("add", preset="table", key="second"),
            edit("add", preset="breadcrumb", key="path"),
            edit("add", preset="pagination", key="links"),
        ])
        result, updated = apply_element_changes(initial, authored, [
            edit("reorder", key="first", before="second"),
            edit("remove", key="second"),
        ])
        self.assertEqual([item["key"] for item in list_elements(result, updated, "operations")],
                         ["path", "first", "links"])
        self.assertEqual(result["pages"][0]["presentation"]["sections"]["order"], ["first", "section-1"])
        with self.assertRaisesRegex(ValueError, "same area"):
            apply_element_changes(result, updated, [edit("reorder", key="links", before="first")])

    def test_rejected_batches_leave_inputs_intact(self):
        original, body = config(), {"pages": {}}
        for operation in [
            edit("add", preset="calendar"),
            edit("add", preset="faq", key="Questions"),
            edit("add", preset="faq", width="large"),
            edit("add", preset="faq", key="question"),
            edit("add", preset="faq", content={"title": "Testing", "items": [float("nan")]}),
            edit("add", preset="gallery"),
            edit("remove", key="missing"),
            dict(edit("resize", key="question", width="third"), page="missing"),
        ]:
            with self.subTest(operation=operation):
                saved = deepcopy((original, body))
                with self.assertRaises(ValueError):
                    apply_element_changes(original, body, [edit("add", preset="faq", key="question"), operation])
                self.assertEqual(saved, (original, body))

    def test_site_export_preserves_width_order_and_no_scripts_for_passive_components(self):
        settings, authored = apply_element_changes(config(), {"pages": {}}, [
            edit("add", preset="faq", key="faq", width="half"),
            edit("add", preset="table", key="summary", width="third"),
            edit("reorder", key="summary", before="faq"),
        ])
        with TemporaryDirectory() as directory:
            data = Path(directory) / "data"
            data.mkdir()
            (data / "config.json").write_text(json.dumps(settings), encoding="utf-8")
            (data / "content.json").write_text(json.dumps(authored), encoding="utf-8")
            output = Path(directory) / "site"
            export_site_data(data, output)
            html = (output / "pages/operations/index.html").read_text(encoding="utf-8")
            self.assertIn('data-preset="faq" data-preset-width="half"', html)
            self.assertIn('data-preset="table" data-preset-width="third"', html)
            self.assertLess(html.index('id="template-section-summary"'), html.index('id="template-section-faq"'))
            self.assertNotIn("<script", html)


if __name__ == "__main__":
    unittest.main()
