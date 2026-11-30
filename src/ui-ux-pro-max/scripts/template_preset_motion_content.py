"""Optional comparison, timeline, notification, and audio sections."""

from base64 import b64decode
from binascii import Error as Base64Error
from io import BytesIO
import wave

from template_preset_support import check_fields, photo, text, web_link


KINDS = ("before-after", "audio-chapters", "timeline", "toast", "plan-comparison")
MAX_WAV_BYTES = 2 * 1024 * 1024
WAV_PREFIX = "data:audio/wav;base64,"

CSS = """
.motion-comparison-stage {
  position: relative;
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: .75rem;
}
.motion-comparison-stage img {
  display: block;
  inline-size: 100%;
  aspect-ratio: 4 / 3;
  object-fit: contain;
  background: var(--ui-muted);
}
.motion-comparison[data-ready] .motion-comparison-stage { grid-template-columns: minmax(0, 1fr); }
.motion-comparison[data-ready] .motion-comparison-stage img { grid-area: 1 / 1; }
.motion-comparison[data-ready] .motion-comparison-stage img + img {
  clip-path: inset(0 0 0 var(--comparison-point, 50%));
}
.motion-comparison[data-ready] .motion-comparison-stage::after {
  position: absolute;
  inset: 0 auto 0 var(--comparison-point, 50%);
  border-left: 2px solid var(--ui-action);
  pointer-events: none;
  content: "";
}
.motion-comparison [type="range"] { inline-size: 100%; min-block-size: 44px; accent-color: var(--ui-action); }
.motion-comparison-names { display: grid; grid-template-columns: 1fr 1fr; gap: .75rem; }
.motion-comparison-names > :last-child { text-align: end; }
.motion-audio audio { inline-size: min(100%, 40rem); }
.motion-audio button, .motion-toast button, .motion-toast-trigger,
.motion-timeline summary, .motion-plan-comparison label {
  max-inline-size: 100%;
  min-block-size: 44px;
  padding: .5rem .75rem;
  border: 1px solid var(--ui-border);
  border-radius: var(--ui-control-radius);
  background: var(--ui-surface);
  color: inherit;
  font: inherit;
  cursor: pointer;
}
.motion-audio li + li, .motion-timeline li + li { margin-block-start: .5rem; }
.motion-audio [aria-current="true"], .motion-timeline details[open] > summary {
  border-color: var(--ui-action);
  background: var(--ui-muted);
  color: var(--ui-muted-text);
}
.motion-timeline li:has(details[open])::marker { color: var(--ui-action); font-weight: 750; }
.motion-timeline details p { margin-block: .5rem; padding-inline: .75rem; }
.motion-toast-trigger, .motion-toast-close { display: none; }
@supports selector(:popover-open) {
  .motion-toast-trigger, .motion-toast-close { display: inline-flex; align-items: center; }
  .motion-toast > summary { display: none; }
  .motion-toast:popover-open {
    position: fixed;
    box-sizing: border-box;
    inset: auto 1rem 1rem auto;
    max-inline-size: min(calc(100% - 2rem), 25rem);
    margin: 0;
    padding: 1rem;
    border: 1px solid var(--ui-border);
    border-radius: var(--ui-panel-radius);
    background: var(--ui-surface);
    color: var(--ui-surface-text);
    box-shadow: 0 .5rem 1.5rem rgb(0 0 0 / .16);
  }
  .motion-toast:dir(rtl):popover-open { inset: auto auto 1rem 1rem; }
}
.motion-toast-message { margin-block: 0 .65rem; }
.motion-plan-comparison table { border-collapse: collapse; min-inline-size: 100%; }
.motion-plan-comparison :is(th, td) {
  padding: .45rem .75rem;
  border: 1px solid var(--ui-border);
  text-align: start;
}
.motion-plan-comparison [data-comparison-selected] {
  background: var(--ui-muted);
  color: var(--ui-muted-text);
  box-shadow: inset 2px 0 var(--ui-action);
}
.motion-plan-comparison .comparison-scroll { overflow: auto; }
.motion-plan-comparison fieldset { border: 0; margin: 0 0 .75rem; padding: 0; }
.motion-plan-comparison label { display: inline-flex; align-items: center; gap: .4rem; margin: .2rem; }
.motion-plan-comparison input { accent-color: var(--ui-action); }
"""


def _list(data, field, minimum=1, maximum=30):
    if not isinstance(data, list) or not minimum <= len(data) <= maximum:
        raise ValueError(f"{field} must contain between {minimum} and {maximum} items.")
    return data


def _before_after(data, section_id):
    check_fields(data, ("label", "items"), field="Before and after")
    label = text(data["label"], "Comparison slider label")
    items = _list(data["items"], "Comparison items", 2, 2)
    images = []
    titles = []
    for item in items:
        check_fields(item, ("label", "image"), field="Comparison item")
        images.append(photo(item["image"], "Comparison image"))
        titles.append(f'<span dir="auto">{text(item["label"], "Comparison figure label")}</span>')
    target = f"{section_id}-divider"
    return (
        '<div class="motion-comparison" data-motion-comparison>'
        f'<div class="motion-comparison-stage" dir="ltr">{"".join(images)}</div>'
        f'<p class="motion-comparison-names" dir="ltr">{"".join(titles)}</p>'
        f'<div hidden><label for="{target}">{label}</label>'
        f'<input type="range" id="{target}" min="0" max="100" value="50" dir="ltr"></div></div>'
    )


def _wav_source(source):
    if not isinstance(source, str) or not source.startswith(WAV_PREFIX):
        raise ValueError("Audio audio.src must identify a local PCM WAV in the data folder.")
    encoded = source.removeprefix(WAV_PREFIX)
    if len(encoded) > 4 * ((MAX_WAV_BYTES + 2) // 3):
        raise ValueError("The local WAV exceeds 2 MiB.")
    try:
        payload = b64decode(encoded, validate=True)
        if len(payload) > MAX_WAV_BYTES:
            raise ValueError("The local WAV exceeds 2 MiB.")
        with wave.open(BytesIO(payload)) as audio:
            length = audio.getnframes()
            expected = length * audio.getsampwidth() * audio.getnchannels()
            if not length or len(audio.readframes(length)) != expected:
                raise ValueError("The local WAV does not contain its declared PCM audio.")
    except (Base64Error, EOFError, wave.Error) as error:
        raise ValueError("The local WAV must be a valid PCM audio file.") from error
    return source


def _audio_chapters(data, _section_id):
    check_fields(data, ("label", "chapters"), ("source", "audio"), "Audio chapters")
    if ("source" in data) == ("audio" in data):
        raise ValueError("Audio chapters require either a local audio file or an HTTPS source.")
    if "audio" in data:
        check_fields(data["audio"], ("src",), field="Audio audio")
        source = _wav_source(data["audio"]["src"])
    else:
        source = web_link(data["source"], "Audio source")
    label = text(data["label"], "Audio label")
    entries = []
    previous = -1
    for item in _list(data["chapters"], "Audio chapters", 1, 50):
        check_fields(item, ("title", "seconds"), field="Audio chapter")
        title = text(item["title"], "Audio chapter title")
        time = item["seconds"]
        if type(time) is not int or not previous < time <= 86_400:
            raise ValueError("Audio chapters must use increasing integer seconds from 0 to 86400.")
        previous = time
        minute, second = divmod(time, 60)
        stamp = f'<bdi>{minute}:{second:02d}</bdi>'
        entries.append(
            f'<li><span>{stamp} · {title}</span>'
            f'<button type="button" data-audio-position="{time}" hidden>{stamp} · {title}</button></li>'
        )
    return (f'<div class="motion-audio" data-motion-audio><audio controls preload="metadata" src="{source}" '
            f'aria-label="{label}"></audio><ol>{"".join(entries)}</ol></div>')


def _timeline(data, _section_id):
    check_fields(data, ("items",), field="Timeline")
    entries = []
    for item in _list(data["items"], "Timeline items"):
        check_fields(item, ("label", "details"), field="Timeline event")
        label = text(item["label"], "Timeline event label")
        details = text(item["details"], "Timeline event details")
        entries.append(f'<li><details><summary>{label}</summary><p>{details}</p></details></li>')
    return f'<ol class="motion-timeline">{"".join(entries)}</ol>'


def _toast(data, section_id):
    check_fields(data, ("trigger", "message", "dismiss"), field="Toast")
    trigger = text(data["trigger"], "Toast trigger")
    message = text(data["message"], "Toast message")
    dismiss = text(data["dismiss"], "Toast dismiss label")
    target = f"{section_id}-notice"
    return (f'<button type="button" class="motion-toast-trigger" popovertarget="{target}">{trigger}</button>'
            f'<details class="motion-toast" id="{target}" popover open><summary>{trigger}</summary>'
            f'<p class="motion-toast-message" role="status">{message}</p>'
            f'<button type="button" class="motion-toast-close" popovertarget="{target}" '
            f'popovertargetaction="hide">{dismiss}</button></details>')


def _plan_comparison(data, section_id):
    check_fields(data, ("label", "feature_label", "plans", "rows"), field="Plan comparison")
    label = text(data["label"], "Plan selection label")
    corner = text(data["feature_label"], "Plan comparison feature heading")
    plans = _list(data["plans"], "Plan names", 2, 8)
    names = [text(plan, "Plan name") for plan in plans]
    if len(set(names)) != len(names):
        raise ValueError("Plan names must be unique.")
    controls = []
    headers = []
    for index, name in enumerate(names):
        checked = " checked" if index == 0 else ""
        controls.append(f'<label><input type="radio" name="{section_id}-column" value="{index}"{checked}> {name}</label>')
        headers.append(f'<th scope="col" data-comparison-column="{index}">{name}</th>')
    body = []
    for row in _list(data["rows"], "Comparison rows"):
        check_fields(row, ("label", "values"), field="Plan comparison row")
        title = text(row["label"], "Comparison row label")
        values = _list(row["values"], "Comparison values", len(names), len(names))
        cells = "".join(
            f'<td data-comparison-column="{index}">{text(value, "Comparison value")}</td>'
            for index, value in enumerate(values)
        )
        body.append(f'<tr><th scope="row">{title}</th>{cells}</tr>')
    return (
        '<div class="motion-plan-comparison" data-motion-plans>'
        f'<fieldset hidden><legend>{label}</legend>{"".join(controls)}</fieldset>'
        f'<div class="comparison-scroll" role="region" aria-label="{label}" tabindex="0"><table>'
        f'<thead><tr><th scope="col">{corner}</th>{"".join(headers)}</tr></thead>'
        f'<tbody>{"".join(body)}</tbody></table></div></div>'
    )


_RENDERERS = dict(zip(KINDS, (_before_after, _audio_chapters, _timeline, _toast, _plan_comparison)))


def render(kind, data, section_id):
    return _RENDERERS[kind](data, section_id)
