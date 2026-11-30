"""Select the reviewed default stylesheet for a live template."""

import template_fieldwork_public
import template_fieldwork_reports
import template_fieldwork_workspaces


_MODULES = (template_fieldwork_public, template_fieldwork_workspaces, template_fieldwork_reports)
_DESIGNS = {}
for _design in _MODULES:
    if _DESIGNS.keys() & _design.KEYS:
        raise ValueError(f"Fieldwork default design ownership overlaps in {_design.__name__}.")
    _DESIGNS.update(dict.fromkeys(_design.KEYS, _design.CSS))


def fieldwork_styles(key):
    """Return the generated styles owned by the template’s design lane."""
    return _DESIGNS[key]
