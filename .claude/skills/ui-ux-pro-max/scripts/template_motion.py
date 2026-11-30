"""Shared CSS and page-scoped behavior for the template motion system."""

import template_motion_commerce
import template_motion_content
import template_motion_core
import template_motion_forms_data


MOTION_STYLES = "\n\n".join(
    module.MOTION_CSS.strip()
    for module in (template_motion_core, template_motion_commerce, template_motion_forms_data, template_motion_content)
)


def motion_scripts(body):
    return {
        **template_motion_core.motion_scripts(body),
        **template_motion_forms_data.motion_scripts(body),
        **template_motion_content.motion_scripts(body),
    }
