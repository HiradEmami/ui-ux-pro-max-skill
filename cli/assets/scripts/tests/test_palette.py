"""Acceptance fixtures for opt-in color analysis and generation."""

import base64
import json
import re
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from design_system import _contrast_ratio
from palette import COLOR_ROLES, analyze_palettes, parse_locks, parse_seeds


DASHBOARD_COLORS = {
    "background": "#F8FAFC", "foreground": "#14161D",
    "card": "#FFFFFF", "card_foreground": "#14161D",
    "muted": "#E9EFF8", "muted_foreground": "#475569",
    "primary": "#2563EB", "on_primary": "#FFFFFF",
    "secondary": "#1D4ED8", "on_secondary": "#FFFFFF",
    "accent": "#0F766E", "on_accent": "#FFFFFF",
    "destructive": "#B91C1C", "on_destructive": "#FFFFFF",
    "border": "#E2E8F0", "ring": "#2563EB",
}


def row(identity, **overrides):
    return {
        "id": identity,
        "category": "Operations Dashboard",
        "source": {"number": identity},
        "colors": {**DASHBOARD_COLORS, **overrides},
    }


def analyze(rows, seeds, *, mode="light", **options):
    return analyze_palettes(
        rows, parse_seeds(seeds), category="Operations Dashboard", mode=mode,
        contrast_ratio=_contrast_ratio, **options,
    )


def evidence(candidate, foreground, background):
    return next(
        item for item in candidate["contrast"]
        if item["foreground_role"] == foreground and item["background_role"] == background
    )


class PaletteTests(unittest.TestCase):
    def test_seed_normalization_origins_and_role_order(self):
        image = "image:accent=#0f766e"
        manual = "primary=#2563eb"
        seeds = parse_seeds([image, manual])
        self.assertEqual(seeds, parse_seeds([manual, image]))
        self.assertEqual(seeds, [
            {"role": "primary", "original": "#2563eb", "normalized": "#2563EB", "origin": "manual"},
            {"role": "accent", "original": "#0f766e", "normalized": "#0F766E", "origin": "image"},
        ])
        self.assertEqual(parse_seeds("#2563eb"), seeds[:1])

    def test_malformed_and_ambiguous_input(self):
        for specs in (
            ("#GG63EB",), ("#2563EB", "accent=#0F766E"),
            ("primary=#2563EB", "primary=#1D4ED8"), ("fg=#2563EB",),
        ):
            with self.subTest(specs=specs), self.assertRaises(ValueError):
                parse_seeds(specs)
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            parse_locks(["primary=#2563EB", "primary=#1D4ED8"])

    def test_catalog_exact_match_and_stable_ties(self):
        rows = [row("c", primary="#1D4ED8"), row("b"), row("a", ring="#1D4ED8")]
        result = analyze(rows, "#2563eb")
        self.assertEqual(result, analyze(reversed(rows), "#2563eb"))
        self.assertEqual([candidate["id"] for candidate in result["candidates"]], ["a", "b", "c"])
        self.assertEqual(result["candidates"][0]["matches"][0]["value"], "#2563EB")
        self.assertEqual(result["candidates"][0]["distance"], 0)
        self.assertGreater(result["candidates"][2]["distance"], 0)

    def test_closest_passing_after_unrounded_gate_and_missing_role(self):
        result = analyze([
            row("nearest", primary="#006FFB"),
            row("readable"),
            row("incomplete", on_primary=None),
        ], "#006FFB")
        self.assertEqual([candidate["id"] for candidate in result["candidates"]], ["readable"])
        rejected = {candidate["id"]: candidate for candidate in result["rejected"]}
        near_limit = evidence(rejected["nearest"], "on_primary", "primary")
        self.assertEqual(rejected["nearest"]["distance"], 0)
        self.assertAlmostEqual(near_limit["ratio"], 4.49988808778)
        self.assertEqual(f'{near_limit["ratio"]:.2f}', "4.50")
        self.assertFalse(near_limit["passed"])
        self.assertIsNone(evidence(rejected["incomplete"], "on_primary", "primary")["ratio"])

        repaired = analyze(
            [row("nearest", primary="#006FFB")], "#006FFB", generate=True,
            locked=parse_locks(["primary=#2563EB", "on_primary=#FFFFFF"]),
        )
        selected = repaired["candidates"][0]
        self.assertAlmostEqual(evidence(selected, "on_primary", "primary")["ratio"], 5.16855556)
        self.assertEqual(selected["matches"][0]["original"], "#006FFB")
        self.assertEqual(selected["matches"][0]["value"], "#2563EB")

    def test_locked_midgray_keeps_surface_and_repairs_text(self):
        original = row("midgray", primary="#888888", on_primary="#F8FAFC")
        result = analyze(
            [original], "#888888", generate=True, locked=parse_locks(["primary=#888888"]),
        )
        rejected = next(candidate for candidate in result["rejected"] if candidate["id"] == "midgray")
        self.assertAlmostEqual(evidence(rejected, "on_primary", "primary")["ratio"], 3.3880992)
        self.assertTrue(result["candidates"])
        candidate = result["candidates"][0]
        check = evidence(candidate, "on_primary", "primary")
        self.assertEqual((check["background"], check["foreground"]), ("#888888", "#14161D"))
        self.assertAlmostEqual(check["ratio"], 5.097033265)
        self.assertTrue(check["passed"])
        changes = {change["role"]: change for change in candidate["changes"]}
        self.assertEqual(changes["on_primary"]["from"], "#F8FAFC")
        self.assertEqual(changes["on_primary"]["to"], "#14161D")
        self.assertEqual(original["colors"]["on_primary"], "#F8FAFC")

    def test_generation_with_no_catalog_covers_both_modes(self):
        for mode in ("light", "dark"):
            with self.subTest(mode=mode):
                result = analyze([], "#006FFB", mode=mode, generate=True)
                self.assertGreaterEqual(len(result["candidates"]), 2)
                for candidate in result["candidates"]:
                    self.assertTrue(set(COLOR_ROLES) <= set(candidate["colors"]))
                    self.assertTrue(all(check["passed"] for check in candidate["contrast"]))
        self.assertEqual(analyze([row("base")], (), generate=True)["seeds"][0]["origin"], "catalog")

    def test_impossible_locks_and_identical_alternatives(self):
        impossible = parse_locks(["background=#000000", "foreground=#000000"])
        self.assertFalse(analyze([], "#2563EB", generate=True, locked=impossible)["candidates"])
        all_locked = parse_locks([f"{role}={value}" for role, value in DASHBOARD_COLORS.items()])
        self.assertEqual(len(analyze([], "#2563EB", generate=True, locked=all_locked)["candidates"]), 1)
        self.assertFalse(analyze([], "#2563EB")["candidates"])


class PaletteCliTests(unittest.TestCase):
    def search(self, *args, status=0):
        script = Path(__file__).resolve().parent.parent / "search.py"
        result = subprocess.run(
            [sys.executable, "-B", str(script), "operations dashboard", "--design-system", *args],
            capture_output=True, encoding="utf-8",
        )
        self.assertEqual(result.returncode, status, result.stderr)
        return result

    def test_compare_download_uses_the_same_selected_tokens(self):
        flags = ("--brand-color", "image:primary=#006FFB", "--generate-palettes", "--palette-mode", "dark")
        with TemporaryDirectory() as directory:
            result = self.search(*flags, "--preview", "--output-dir", directory, "--json")
            data = json.loads(result.stdout)
            analysis = data["palette_analysis"]
            self.assertEqual(analysis["seeds"][0]["origin"], "image")
            self.assertEqual(analysis["mode"], "dark")
            selected = analysis["candidates"][1]["id"]
            html = Path(data["preview"]["preview_file"]).read_text(encoding="utf-8")

        for format_name, extension in (("css", "css"), ("dtcg", "json")):
            download = re.search(rf'base64,([A-Za-z0-9+/=]+)" download="palette-b\.{extension}"', html)
            self.assertIsNotNone(download)
            token_doc = self.search(*flags, "--palette-id", selected, "--tokens", format_name)
            self.assertEqual(base64.b64decode(download.group(1)).decode(), token_doc.stdout)
            self.assertIn("Palette analysis", token_doc.stderr)

    def test_preview_embeds_dashboard_and_landing_for_each_direction(self):
        flags = ("--brand-color", "#2563EB", "--generate-palettes", "--palette-mode", "light")
        with TemporaryDirectory() as directory:
            result = self.search(*flags, "--preview", "--output-dir", directory, "--json")
            data = json.loads(result.stdout)
            page = Path(data["preview"]["preview_file"]).read_text(encoding="utf-8")

        self.assertIn('id="preview-layout"', page)
        self.assertIn('id="preview-direction"', page)
        self.assertIn('id="preview-dashboard-state"', page)
        self.assertIn('id="preview-a" title="Option A dashboard"', page)
        self.assertIn('id="preview-b" title="Option B dashboard"', page)
        for direction in ("ltr", "rtl"):
            for state in ("populated", "empty"):
                self.assertIn(f'id="specimen-dashboard-{direction}-{state}"', page)
            self.assertIn(f'id="specimen-landing-{direction}"', page)
            self.assertIn(f'id="specimen-content-{direction}"', page)
        self.assertIn('Turn activity into reports', page)
        self.assertIn('داشبورد عملیات', page)

    def test_no_palette_preview_has_no_layout_or_downloads(self):
        with TemporaryDirectory() as directory:
            result = self.search(
                "--brand-color", "#2563EB", "--generate-palettes", "--palette-mode", "light",
                "--lock-color", "primary=#FFFFFF", "--lock-color", "on_primary=#FFFFFF",
                "--preview", "--output-dir", directory, "--json",
            )
            data = json.loads(result.stdout)
            page = Path(data["preview"]["preview_file"]).read_text(encoding="utf-8")
        self.assertEqual(data["palette_analysis"]["candidates"], [])
        self.assertIn("No eligible palettes", page)
        self.assertNotIn('id="preview-layout"', page)
        self.assertNotIn('download="palette-', page)

    def test_no_tokens_on_invalid_or_impossible_selection(self):
        invalid = self.search("--brand-color", "#XYZ123", "--tokens", "css", status=2)
        self.assertEqual(invalid.stdout, "")
        flags = ("--brand-color", "#2563EB", "--generate-palettes", "--palette-mode", "dark")
        conflicting = self.search(*flags, "--lock-color", "background=#FFFFFF",
                                  "--tokens", "css", status=2)
        self.assertIn("does not fit dark mode", conflicting.stderr)
        impossible = self.search(*flags, "--lock-color", "primary=#FFFFFF",
                                 "--lock-color", "on_primary=#FFFFFF", "--tokens", "dtcg", status=1)
        self.assertEqual(impossible.stdout, "")
        self.assertIn("No generated palette passes", impossible.stderr)


if __name__ == "__main__":
    unittest.main()
