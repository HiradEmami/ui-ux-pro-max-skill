"""Reuse generated page designs across the renders of a test module.

Generating the design is most of the time of a plain page render, and it depends only on the brief, the
project name and the palette options. It never sees a design theme, a decoration set or a motion profile.
A module that renders the whole library to check one of those can therefore generate each design once.

A test module turns the cache on by importing the two hooks, which unittest and pytest call by name:

    from page_design_cache import setUpModule, tearDownModule

Do not use it in a module that tests design system or palette generation, or that changes the data files.
"""

import copy
from unittest import mock

import render_page
import render_site


_generate = render_page._page_design
_designs = {}


def _page_design(brief, project_name, **options):
    key = repr((brief, project_name, sorted(options.items())))
    if key not in _designs:
        _designs[key] = _generate(brief, project_name, **options)
    # A caller may change the design it gets, so the stored one is never handed out.
    return copy.deepcopy(_designs[key])


_patchers = [mock.patch.object(module, "_page_design", _page_design) for module in (render_page, render_site)]


def setUpModule():
    for patcher in _patchers:
        patcher.start()


def tearDownModule():
    for patcher in _patchers:
        patcher.stop()
