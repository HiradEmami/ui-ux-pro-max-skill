"""Exercise locale-aware values and translated controls in a combined site export."""

from copy import deepcopy
from pathlib import Path
from shutil import which
from subprocess import run
import tempfile
import unittest

from test_template_collection_controls import collection_bundle, write_bundle
from render_page import page_example, render_page
from render_site import export_site_data
from site_edit_workflow import activate_site, initialize_site, preview_site, rollback_site, site_fields
from template_locale import UI_LANGUAGES
from template_localized_value import SCRIPT
from template_preset_locale import PRESET_COPY


def combined_bundle(directory):
    config, content = collection_bundle(directory)
    config.update({"language": "fr-CA", "brand": {"name": "Demo Studio"},
                   "layout": {"header": True, "navigation": "top", "footer": True},
                   "maintenance": {"base_path": None}})
    content["maintenance"] = {"status_url": "pages/plain/index.html"}
    content["data"] = {"measure": {"type": "number", "value": 12345.5}}
    config["pages"][0]["language"] = "es-MX"
    dashboard = page_example("dashboard")
    dashboard["metrics"] = [
        {"label": "Metric", "value": {"$data": "measure"}},
        {"label": "Zero", "value": {"type": "number", "value": 0}},
        {"label": "Negative", "value": {"type": "number", "value": -12345.5}},
        {"label": "Raw total", "value": "5 total (legacy)"},
    ]
    dashboard["presets"] = {"pricing": {"title": "Pricing", "plans": [
        {"name": "JPY", "price": {"type": "money", "value": "12345", "currency": "JPY"}},
        {"name": "KWD", "price": {"type": "money", "value": "12345.678", "currency": "KWD"}},
        {"name": "Legacy", "price": "$12 per seat"},
    ]}}
    for slug, language in (("numbers-english", "en-GB"), ("numbers-french", "fr-FR")):
        config["pages"].append({"slug": slug, "template": "dashboard", "language": language,
                                "presentation": {"presets": [{"preset": "pricing", "key": "pricing"}]}})
        content["pages"][slug] = deepcopy(dashboard)

    config["pages"].extend([
        {"slug": "book-french", "template": "product-delivery-catalog"},
        {"slug": "book-spanish", "template": "product-delivery-catalog", "language": "es"},
        {"slug": "report", "template": "dev-report-owner-weekly", "language": "en-GB"},
        {"slug": "fallback", "template": "dashboard", "language": "pt-BR", "rtl": True},
    ])
    report = {
        "title": "Weekly report", "description": "Decisions and checkpoints", "action": "Review the decision",
        "sections": [
            {"kind": "callout", "title": "Decision", "rows": [["Transfer", "Complete the handoff."]]},
            {"kind": "timeline", "title": "Deadlines", "rows": [
                [{"type": "date", "value": "2026-01-01"}, "Calendar deadline", "Date in the brief"],
                [{"type": "timestamp", "value": "2026-01-01T00:30:00Z", "time_zone": "America/Los_Angeles"},
                 "Pacific deadline", "Pacific time"],
                [{"type": "timestamp", "value": "2026-01-01T00:30:00Z", "time_zone": "UTC"},
                 "UTC deadline", "UTC time"],
                ["Thursday at 14:00", "Legacy deadline", "Keep the authored wording"],
            ]},
            {"kind": "table", "title": "Costs", "rows": [
                ["Area", "Spent"],
                ["Tools", {"type": "money", "value": "1500.50", "currency": "EUR"}],
            ]},
        ],
    }
    content["pages"]["report"] = report
    write_bundle(directory, config, content)
    return config, content


class LocalizedValueTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.source = self.root / "data"
        self.config, self.content = combined_bundle(self.source)

    def page(self, index, slug):
        return (Path(index).parent / "pages" / slug / "index.html").read_text(encoding="utf-8")

    def test_combined_export_includes_regional_labels_and_unbundled_fallback(self):
        index = export_site_data(self.source, self.root / "site")
        spanish = self.page(index, "english")
        french_book = self.page(index, "book-french")
        spanish_book = self.page(index, "book-spanish")
        self.assertIn('<html lang="es-MX" dir="ltr">', spanish)
        self.assertIn("Páginas del sitio", spanish)
        self.assertIn("Buscar en esta página", spanish)
        self.assertIn('<html lang="fr-CA" dir="ltr">', french_book)
        self.assertIn("Imprimer toutes les pages", french_book)
        self.assertIn("Pages du site", french_book)
        self.assertIn("Imprimir todas las páginas", spanish_book)
        self.assertIn("Posición de lectura", spanish_book)
        fallback = self.page(index, "fallback")
        self.assertIn('<html lang="pt-BR" dir="rtl">', fallback)
        self.assertIn('aria-label="Site pages" lang="en"', fallback)
        maintenance = (index.parent / "maintenance.html").read_text(encoding="utf-8")
        self.assertIn("Maintenance planifiée", maintenance)
        self.config["language"] = "es"
        write_bundle(self.source, self.config, self.content)
        other = export_site_data(self.source, self.root / "site-es")
        self.assertIn("Mantenimiento programado", (other.parent / "maintenance.html").read_text(encoding="utf-8"))

    def test_generated_preset_packs_cover_shared_copy_shapes(self):
        self.assertEqual(("en", "fa", "ar", "he", "zh", "ja", "hi", "de", "es", "fr"), UI_LANGUAGES)
        for group, translations in PRESET_COPY.items():
            german = translations["de"]
            for language in ("es", "fr"):
                with self.subTest(group=group, language=language):
                    translated = translations[language]
                    self.assertIs(type(translated), type(german))
                    if isinstance(german, dict):
                        self.assertEqual(translated.keys(), german.keys())
                    if isinstance(german, list):
                        self.assertEqual(len(translated), len(german))

    def test_typed_values_preserve_source_and_no_script_fallback(self):
        for slug in ("numbers-english", "numbers-french"):
            self.content["pages"][slug]["metrics"].extend([
                {"label": "Tiny positive", "value": {"type": "number", "value": 1e-21}},
                {"label": "Tiny negative", "value": {"type": "number", "value": -1e-21}},
            ])
        write_bundle(self.source, self.config, self.content)
        index = export_site_data(self.source, self.root / "site")
        for slug in ("numbers-english", "numbers-french"):
            page = self.page(index, slug)
            self.assertIn('data-raw-value="12345.5">12345.5</bdi>', page)
            self.assertIn('data-raw-value="0">0</bdi>', page)
            self.assertIn('data-raw-value="-12345.5">-12345.5</bdi>', page)
            self.assertIn('data-raw-value="1e-21">1e-21</bdi>', page)
            self.assertIn('data-raw-value="-1e-21">-1e-21</bdi>', page)
            self.assertIn('data-currency="JPY">12345 JPY</bdi>', page)
            self.assertIn('data-currency="KWD">12345.678 KWD</bdi>', page)
            self.assertIn("$12 per seat", page)
            self.assertIn("5 total (legacy)", page)
            self.assertIn('src="../../assets/localized-values.js"', page)
        report = self.page(index, "report")
        self.assertIn('datetime="2026-01-01">2026-01-01</time>', report)
        self.assertIn("2026-01-01T00:30:00Z (America/Los_Angeles)", report)
        self.assertIn("2026-01-01T00:30:00Z (UTC)", report)
        self.assertIn("Thursday at 14:00", report)
        self.assertIn('data-currency="EUR">1500.50 EUR</bdi>', report)
        self.assertNotIn('src="../../assets/localized-values.js"', self.page(index, "plain"))

    def test_runtime_preserves_nonzero_numbers_below_decimal_precision(self):
        node = which("node")
        if node is None:
            self.skipTest("Node.js is required to run the localized-values script.")
        runner = r"""
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const source = fs.readFileSync(0, 'utf8');
const tiny = ['1e-21', '-1e-21', '2.5e-21', '5e-324'];
const ordinary = ['0', '12345.5', '-12345.5', '5e-21', '-5e-21'];
const currencies = [['12345', 'JPY'], ['12345.678', 'KWD']];
for (const lang of ['en-GB', 'fr-FR']) {
  const values = [...tiny, ...ordinary].map(rawValue => ({uiproValue: 'number', rawValue}));
  values.push(...currencies.map(([rawValue, currency]) => ({uiproValue: 'money', rawValue, currency})));
  const elements = values.map(dataset => ({dataset, textContent: dataset.rawValue}));
  vm.runInNewContext(source, {Intl, document: {documentElement: {lang}, querySelectorAll: () => elements}});
  const decimal = new Intl.NumberFormat(lang, {maximumFractionDigits: 20});
  const scientific = new Intl.NumberFormat(lang, {notation: 'scientific', maximumSignificantDigits: 21});
  const expected = [
    ...tiny.map(value => scientific.format(value)),
    ...ordinary.map(value => decimal.format(value)),
    ...currencies.map(([value, currency]) => new Intl.NumberFormat(lang, {style: 'currency', currency}).format(value)),
  ];
  assert.deepEqual(elements.map(element => element.textContent), expected);
  assert.deepEqual(elements.map(element => element.dataset.rawValue), [...tiny, ...ordinary, ...currencies.map(([value]) => value)]);
}
"""
        result = run([node, "-e", runner], input=SCRIPT, capture_output=True, encoding="utf-8")
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_invalid_fields_are_rejected_by_the_normal_page_renderer(self):
        cases = (
            ({"type": "date", "value": "2026-02-30"}, "valid YYYY-MM-DD date"),
            ({"type": "money", "value": "2.00", "currency": "US"}, "three-letter"),
            ({"type": "money", "value": 2.00, "currency": "USD"}, "decimal amount string"),
            ({"type": "timestamp", "value": "2026-01-01T00:30:00", "time_zone": "UTC"}, "ISO timestamp"),
            ({"type": "timestamp", "value": "2026-01-01T00:30:00Z", "time_zone": "America/Invalid"}, "IANA"),
            ({"type": "number", "value": float("inf")}, "finite number"),
        )
        report = self.content["pages"]["report"]
        for spec, message in cases:
            report["sections"][2]["rows"][1][1] = spec
            with self.subTest(spec=spec), self.assertRaisesRegex(ValueError, message):
                render_page("product report", "dev-report-owner-weekly", content=report)

    def test_rollback_restores_both_authored_data_and_page_locale(self):
        workspace = self.root / "versions"
        active = initialize_site(self.source, workspace)
        candidate = preview_site(workspace, active["revision"], [
            {"document": "content", "path": ["data", "measure", "value"], "value": 76543.5},
            {"document": "config", "path": ["pages", 4, "language"], "value": "fr-CA"},
        ])
        self.assertTrue({"numbers-english", "numbers-french"} <= set(candidate["changed_pages"]))
        draft = self.page(candidate["index_path"], "numbers-french")
        self.assertIn('lang="fr-CA" dir="ltr"', draft)
        self.assertIn('data-raw-value="76543.5"', draft)
        self.assertIn('lang="fr-FR" dir="ltr"', self.page(active["index_path"], "numbers-french"))
        selected = activate_site(workspace, candidate["review_id"])
        restored = rollback_site(workspace, selected["revision"])
        original = self.page(restored["index_path"], "numbers-french")
        self.assertIn('lang="fr-FR" dir="ltr"', original)
        self.assertIn('data-raw-value="12345.5"', original)
        value = site_fields(workspace, "content", ["data", "measure", "value"])
        self.assertEqual(12345.5, value["fields"][0]["value"])


if __name__ == "__main__":
    unittest.main()
