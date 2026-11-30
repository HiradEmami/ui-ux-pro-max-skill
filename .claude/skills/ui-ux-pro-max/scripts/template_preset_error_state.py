"""Render a recoverable error message as ordinary page content."""

from template_preset_empty_state import CSS, render_state


def render(data, section_id, rtl):
    return render_state(data, "Error state", state="error")
