"""Offline comparison of two semantic color palettes on one specimen."""

from base64 import b64encode
from html import escape
from pathlib import Path
from tempfile import NamedTemporaryFile

from design_system import _write_persisted_file
from palette_specimens import (
    CONTENT_STYLE, DASHBOARD_STYLE, LANDING_STYLE,
    content_specimen, dashboard_specimen, landing_specimen,
)
from preview import format_preview_html


_STYLE = """\
body { margin: 0 auto; max-width: 76rem; padding: 1rem; font: 1rem/1.45 system-ui, sans-serif; }
.preview-controls { display: flex; flex-wrap: wrap; gap: .75rem 1rem; margin-block: 1rem; }
.preview-controls label { font-weight: 600; margin: 0; }
.preview-controls select { font: inherit; margin-inline-start: .25rem; padding: .25rem; }
.previews section { min-inline-size: 0; }
h1, h2 { line-height: 1.2; }
.previews { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 1rem; }
.previews.single { grid-template-columns: minmax(0, 1fr); }
iframe { display: block; width: 100%; height: 34rem; box-sizing: border-box; border: 1px solid #747474; border-radius: .5rem; }
fieldset { padding: 0.75rem; }
label { margin-inline-end: 1rem; }
a { margin-inline-end: 1rem; }
.downloads p { display: none; margin-bottom: 0.25rem; }
#select-a:checked ~ .downloads #tokens-a, #select-b:checked ~ .downloads #tokens-b { display: block; }
:focus-visible { outline: 3px solid #2758a5; outline-offset: 3px; }
@media (max-width: 49rem) { .previews { grid-template-columns: minmax(0, 1fr); } }
"""


_CONTROLS = """\
<div class="preview-controls">
  <label for="preview-layout">Layout
    <select id="preview-layout">
      <option value="dashboard">Dashboard</option>
      <option value="landing">Product landing</option>
      <option value="content">Content page</option>
    </select>
  </label>
  <label for="preview-direction">Content
    <select id="preview-direction">
      <option value="ltr">English (LTR)</option>
      <option value="rtl">فارسی (RTL)</option>
    </select>
  </label>
  <label id="dashboard-data-control" for="preview-dashboard-state">Dashboard data
    <select id="preview-dashboard-state">
      <option value="populated">With reports</option>
      <option value="empty">Empty</option>
    </select>
  </label>
</div>
"""

_LAYOUT_SCRIPT = """\
<script>
(() => {
  const layout = document.getElementById("preview-layout");
  const direction = document.getElementById("preview-direction");
  const dataState = document.getElementById("preview-dashboard-state");
  const dataControl = document.getElementById("dashboard-data-control");
  const parser = new DOMParser();
  const previews = Array.from(document.querySelectorAll(".previews iframe"), frame => ({
    frame,
    specimen: parser.parseFromString(frame.srcdoc, "text/html"),
  }));
  function updatePreviews() {
    const dashboard = layout.value === "dashboard";
    const state = dashboard ? "-" + dataState.value : "";
    const fixture = document.getElementById("specimen-" + layout.value + "-" + direction.value + state);
    dataControl.hidden = !dashboard;
    for (const {frame, specimen} of previews) {
      specimen.body.replaceChildren(fixture.content.cloneNode(true));
      specimen.documentElement.lang = direction.value === "rtl" ? "fa" : "en";
      specimen.documentElement.dir = direction.value;
      frame.title = frame.dataset.optionLabel + " " + layout.selectedOptions[0].textContent.toLowerCase();
      frame.srcdoc = "<!doctype html>" + specimen.documentElement.outerHTML;
    }
  }
  for (const control of [layout, direction, dataState]) {
    control.addEventListener("change", updatePreviews);
  }
})();
</script>
"""


def _specimen_templates() -> str:
    templates = []
    for direction in ("ltr", "rtl"):
        rtl = direction == "rtl"
        fixtures = {
            f"dashboard-{direction}-populated": dashboard_specimen(rtl=rtl),
            f"dashboard-{direction}-empty": dashboard_specimen(rtl=rtl, empty=True),
            f"landing-{direction}": landing_specimen(rtl=rtl),
            f"content-{direction}": content_specimen(rtl=rtl),
        }
        templates.extend(
            f'<template id="specimen-{name}">{fixture}</template>'
            for name, fixture in fixtures.items()
        )
    return "\n".join(templates)


def _download(text: str, extension: str, name: str) -> str:
    media = {"css": "text/css", "json": "application/json"}[extension]
    encoded = b64encode(text.encode("utf-8")).decode("ascii")
    label = {"css": "CSS", "json": "DTCG"}[extension]
    return (
        f'<a href="data:{media};base64,{encoded}" '
        f'download="palette-{name}.{extension}">Download {label}</a>'
    )


def _contrast_details(pairs: list) -> str:
    rows = []
    for pair in pairs:
        foreground = escape(pair["foreground_role"])
        background = escape(pair["background_role"])
        ratio = pair["ratio"]
        displayed = "unavailable" if ratio is None else f"{ratio:.8g}:1"
        status = "Pass" if pair["passed"] else "Fail"
        rows.append(f"<li>{foreground} on {background} · {displayed} · {status}</li>")
    if not rows:
        return ""
    return "<details><summary>Text contrast</summary><ul>" + "".join(rows) + "</ul></details>"


def format_palette_preview(variants: list) -> str:
    """Render up to two variants, each with its own canonical token downloads."""
    options, downloads, frames = [], [], []
    initial_specimen = dashboard_specimen()
    specimen_css = DASHBOARD_STYLE + LANDING_STYLE + CONTENT_STYLE
    for name, variant in zip("ab", variants):
        title = f"Option {name.upper()}"
        checked = " checked" if name == "a" else ""
        options.append(
            f'<input id="select-{name}" name="palette" type="radio"{checked}>'
            f'<label for="select-{name}">{title}</label>'
        )
        downloads.append(
            f'<p id="tokens-{name}">'
            + _download(variant["css"], "css", name)
            + _download(variant["dtcg"], "json", name)
            + "</p>"
        )
        design = variant["design_system"]
        typography = {**(design.get("typography") or {}), "google_fonts_url": ""}
        rendered = format_preview_html(
            {**design, "typography": typography},
            specimen_html=initial_specimen, specimen_css=specimen_css, specimen_language="en",
        )
        candidate = escape(str(variant["id"]))
        reason = escape(variant["reason"])
        details = _contrast_details(variant["contrast"])
        frames.append(
            f'<section><h2>{title}</h2><iframe id="preview-{name}" title="{title} dashboard" '
            f'data-option-label="{title}" sandbox="" '
            f'srcdoc="{escape(rendered, quote=True)}"></iframe>'
            f'<p><strong>{candidate}</strong> · {reason}</p>{details}</section>'
        )
    if options:
        content = (
            _CONTROLS + '<fieldset><legend>Palette to export</legend>' + "".join(options)
            + '<div class="downloads">' + "".join(downloads) + "</div></fieldset>"
        )
        columns = "previews" if len(frames) == 2 else "previews single"
        if len(frames) == 1:
            content += "<p>One palette meets the text contrast and role requirements.</p>"
        content += f'<div class="{columns}">' + "".join(frames) + "</div>"
        content += _specimen_templates() + _LAYOUT_SCRIPT
    else:
        content = "<p>No eligible palettes. Change the seed or its locked roles and try again.</p>"
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Palette comparison</title>
<style>{_STYLE}</style>
</head>
<body><main><h1>Palette comparison</h1>{content}</main></body>
</html>
"""


def write_palette_preview(variants: list, output_dir: str = None, force: bool = False) -> dict:
    """Write palette-compare.html with the standard preview result shape."""
    content = format_palette_preview(variants)
    if output_dir is None:
        with NamedTemporaryFile(mode="w", encoding="utf-8", suffix=".html",
                                prefix="palette-compare-", delete=False) as handle:
            handle.write(content)
        path = Path(handle.name)
    else:
        path = Path(output_dir) / "palette-compare.html"
        path.parent.mkdir(parents=True, exist_ok=True)
        try:
            _write_persisted_file(path, content, force)
        except FileExistsError:
            return {
                "status": "skipped_exists", "preview_file": str(path), "created_files": [],
                "message": f"{path} already exists and was not modified. Re-run with --force to overwrite.",
            }
    return {"status": "success", "preview_file": str(path), "created_files": [str(path)]}
