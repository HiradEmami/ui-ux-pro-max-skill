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
``test_layer_table_matches_docs`` compares all three, so change them together.

Imports are followed when they are ``import x``, ``from x import y`` or
``import_module("x")`` / ``import_module(name="x")`` with a literal name. A
module name assembled at run time cannot be followed, so the test fails on
every such call except the one allowed case: ``template_presets`` builds
``template_preset_<kind>``, and every target of that call sits in the same
layer as its caller. Relative imports are rejected outright, because the
scan resolves siblings by absolute name.
"""

import ast
from pathlib import Path
import re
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

# (module, constant prefix): the only call that builds a module name at run time.
ALLOWED_COMPUTED_IMPORT = ("template_presets", "template_preset_")

NAMED_LAYER = {name: layer for layer, names in LAYER_MODULES.items() for name in names}


def layer_of(module):
    if module in NAMED_LAYER:
        return NAMED_LAYER[module]
    if module.startswith(TEMPLATE_PREFIX):
        return TEMPLATE_LAYER
    return None


def top_level_modules():
    return sorted(path.stem for path in SCRIPTS.glob("*.py"))


def _import_call_name_argument(node):
    """Return the name argument of an import_module/__import__ call.

    Returns ``False`` when ``node`` is not such a call, ``None`` when the call
    passes no name at all, and the argument expression otherwise.
    """
    if not isinstance(node, ast.Call):
        return False
    function = node.func
    name = function.attr if isinstance(function, ast.Attribute) else getattr(function, "id", None)
    if name not in ("import_module", "__import__"):
        return False
    if node.args:
        return node.args[0]
    for keyword in node.keywords:
        if keyword.arg == "name":
            return keyword.value
    return None


def _literal_import_module(node):
    """Return the module name of ``import_module("x")`` / ``import_module(name="x")``."""
    argument = _import_call_name_argument(node)
    if isinstance(argument, ast.Constant) and isinstance(argument.value, str):
        return argument.value.split(".")[0]
    return None


def _is_allowed_computed_import(source, argument):
    """The one computed import: ``import_module("template_preset_" + kind)``."""
    return (
        source == ALLOWED_COMPUTED_IMPORT[0]
        and isinstance(argument, ast.BinOp)
        and isinstance(argument.op, ast.Add)
        and isinstance(argument.left, ast.Constant)
        and argument.left.value == ALLOWED_COMPUTED_IMPORT[1]
    )


def find_unchecked_imports(modules):
    """Return descriptions of imports the layer scan cannot follow."""
    problems = []
    for source in modules:
        path = SCRIPTS / f"{source}.py"
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and node.level > 0:
                problems.append(
                    f"{source}.py:{node.lineno} uses a relative import "
                    f"(from {'.' * node.level}{node.module or ''} import ...)"
                )
                continue
            argument = _import_call_name_argument(node)
            if argument is False:
                continue
            literal = isinstance(argument, ast.Constant) and isinstance(argument.value, str)
            if not literal and not _is_allowed_computed_import(source, argument):
                problems.append(
                    f"{source}.py:{node.lineno} imports a module by a name that is not "
                    "a string literal, so its layer cannot be checked"
                )
    return problems


def _doc_layer_rows(path):
    """Return {layer: (name, modules)} from the ``| L1 |`` .. ``| L5 |`` table rows."""
    rows = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        match = re.match(r"^\|\s*L(\d)\s*\|\s*([^|]+?)\s*\|\s*(.*?)\s*\|\s*$", line)
        if not match:
            continue
        layer = int(match.group(1))
        modules = {
            name for name in re.findall(r"`([^`]+)`", match.group(3)) if "*" not in name
        }
        if layer in rows:
            raise AssertionError(f"{path.name} lists layer L{layer} more than once")
        rows[layer] = (match.group(2), modules)
    return rows


def find_docs_root():
    for parent in Path(__file__).resolve().parents:
        if (parent / "CLAUDE.md").is_file() and (parent / "docs" / "architecture.md").is_file():
            return parent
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

    def test_no_unchecked_dynamic_or_relative_imports(self):
        problems = find_unchecked_imports(self.modules)
        self.assertEqual(
            problems, [],
            "Imports the layer test cannot follow:\n  " + "\n  ".join(problems),
        )

    def test_layer_table_matches_docs(self):
        root = find_docs_root()
        if root is None:
            self.skipTest("CLAUDE.md and docs/architecture.md are not part of this copy")
        for document in (root / "CLAUDE.md", root / "docs" / "architecture.md"):
            with self.subTest(document=document.name):
                rows = _doc_layer_rows(document)
                self.assertEqual(
                    sorted(rows), sorted(LAYER_NAMES),
                    f"{document.name} must have one table row for each of L1..L5",
                )
                for layer, (name, modules) in rows.items():
                    self.assertEqual(name, LAYER_NAMES[layer], f"{document.name} L{layer} name")
                    self.assertEqual(
                        modules, set(LAYER_MODULES[layer]),
                        f"{document.name} L{layer} modules differ from test_module_layers.py",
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
