"""Enforce the layering of the top-level modules in the scripts folder.

Every top-level ``scripts/*.py`` module belongs to exactly one layer. A module
may import sibling modules from its own layer or a lower one, never from a
higher one:

    L1  search core
    L2  design system
    L3  pages
    L4  sites
    L5  local tools

Two upward imports are tolerated because they are optional, lazy hooks. They
must stay function-level imports so that importing the lower module never
loads the higher one. The test fails if a listed exception disappears or
stops pointing upward, so the list cannot rot.

The same layer table is documented in ``CLAUDE.md`` and ``docs/architecture.md``.
Change all three together.

Only static imports are followed: ``import x``, ``from x import y`` and
``import_module("x")`` with a literal name. A module name assembled at run
time (``template_presets`` builds ``template_preset_<kind>``) is not visible
to this test; every such target sits in the same layer as its caller.
"""

import ast
from pathlib import Path
import unittest


SCRIPTS = Path(__file__).resolve().parents[1]

LAYER_NAMES = {
    1: "search core",
    2: "design system",
    3: "pages",
    4: "sites",
    5: "local tools",
}

# Modules named one by one. Every ``template_*`` module is also layer 3, see
# ``layer_of``.
LAYER_MODULES = {
    1: ("core", "reasoning_contract", "validate_data"),
    2: ("design_system", "palette", "preview", "search"),
    3: (
        "render_page", "palette_preview", "palette_specimens",
        "product_delivery_catalog", "product_delivery_catalog_runtime",
    ),
    4: (
        "render_site", "local_site_fields", "site_composition", "site_layout",
        "site_layout_sections", "site_maintenance", "site_navigation",
        "site_not_found", "site_presets", "site_shared_overrides", "site_theme",
        "site_theme_switch", "site_visual_components",
    ),
    5: (
        "site_workflow", "site_edit_workflow", "site_dashboard",
        "site_dashboard_projects", "site_mcp", "site_maintenance_preview",
    ),
}
TEMPLATE_PREFIX = "template_"
TEMPLATE_LAYER = 3

# (importing module, imported module). Each must be a function-level import.
ALLOWED_UPWARD = (
    ("design_system", "palette_preview"),
    ("preview", "template_brand"),
)

NAMED_LAYER = {name: layer for layer, names in LAYER_MODULES.items() for name in names}


def layer_of(module):
    if module in NAMED_LAYER:
        return NAMED_LAYER[module]
    if module.startswith(TEMPLATE_PREFIX):
        return TEMPLATE_LAYER
    return None


def top_level_modules():
    return sorted(path.stem for path in SCRIPTS.glob("*.py"))


def _literal_import_module(node):
    """Return the module name of ``import_module("x")`` / ``__import__("x")``."""
    if not isinstance(node, ast.Call) or not node.args:
        return None
    function = node.func
    name = function.attr if isinstance(function, ast.Attribute) else getattr(function, "id", None)
    if name not in ("import_module", "__import__"):
        return None
    first = node.args[0]
    if isinstance(first, ast.Constant) and isinstance(first.value, str):
        return first.value.split(".")[0]
    return None


def collect_edges(modules):
    """Return (source, target, lazy, line) for each import of a sibling module."""
    known = set(modules)
    edges = []
    for source in modules:
        path = SCRIPTS / f"{source}.py"
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))

        def visit(node, lazy):
            for child in ast.iter_child_nodes(node):
                inside = lazy or isinstance(
                    child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)
                )
                targets = []
                if isinstance(child, ast.Import):
                    targets = [alias.name.split(".")[0] for alias in child.names]
                elif isinstance(child, ast.ImportFrom) and child.level == 0 and child.module:
                    targets = [child.module.split(".")[0]]
                else:
                    target = _literal_import_module(child)
                    if target:
                        targets = [target]
                edges.extend(
                    (source, target, inside, child.lineno)
                    for target in targets if target in known and target != source
                )
                visit(child, inside)

        visit(tree, False)
    return edges


class ModuleLayerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.modules = top_level_modules()
        cls.edges = collect_edges(cls.modules)

    def test_scripts_folder_is_found(self):
        self.assertTrue((SCRIPTS / "core.py").is_file(), f"No scripts folder at {SCRIPTS}")
        self.assertTrue(self.edges, "No sibling imports found; the scan is broken")

    def test_every_module_is_classified(self):
        unclassified = [name for name in self.modules if layer_of(name) is None]
        self.assertEqual(
            unclassified, [],
            "Add each new top-level module to a layer in test_module_layers.py "
            "(and in CLAUDE.md and docs/architecture.md): " + ", ".join(unclassified),
        )

    def test_layer_table_names_only_existing_modules(self):
        missing = [name for name in NAMED_LAYER if name not in self.modules]
        self.assertEqual(
            missing, [],
            "Modules in the layer table that no longer exist: " + ", ".join(missing),
        )

    def test_no_module_is_in_two_layers(self):
        names = [name for names in LAYER_MODULES.values() for name in names]
        duplicated = sorted({name for name in names if names.count(name) > 1})
        self.assertEqual(duplicated, [])
        prefixed = sorted(name for name in names if name.startswith(TEMPLATE_PREFIX))
        self.assertEqual(prefixed, [], "template_* modules are classified by prefix")

    def test_no_upward_imports(self):
        violations = []
        for source, target, lazy, line in self.edges:
            source_layer, target_layer = layer_of(source), layer_of(target)
            if source_layer is None or target_layer is None:
                continue  # reported by test_every_module_is_classified
            if target_layer > source_layer and (source, target) not in ALLOWED_UPWARD:
                violations.append(
                    f"{source}.py:{line} imports {target} "
                    f"(L{source_layer} {LAYER_NAMES[source_layer]} -> "
                    f"L{target_layer} {LAYER_NAMES[target_layer]})"
                )
        self.assertEqual(
            violations, [],
            "Upward imports break the layering:\n  " + "\n  ".join(violations),
        )

    def test_allowed_exceptions_still_exist_and_point_upward(self):
        present = {(source, target) for source, target, _, _ in self.edges}
        for source, target in ALLOWED_UPWARD:
            with self.subTest(edge=f"{source} -> {target}"):
                self.assertTrue(
                    (source, target) in present,
                    f"{source} no longer imports {target}; remove the exception",
                )
                self.assertGreater(
                    layer_of(target), layer_of(source),
                    f"{source} -> {target} no longer points upward; remove the exception",
                )

    def test_allowed_exceptions_stay_function_level(self):
        for source, target in ALLOWED_UPWARD:
            with self.subTest(edge=f"{source} -> {target}"):
                eager = [
                    f"{source}.py:{line}"
                    for edge_source, edge_target, lazy, line in self.edges
                    if (edge_source, edge_target) == (source, target) and not lazy
                ]
                self.assertEqual(
                    eager, [],
                    f"{source} must import {target} inside a function, not at module level",
                )


if __name__ == "__main__":
    unittest.main()
