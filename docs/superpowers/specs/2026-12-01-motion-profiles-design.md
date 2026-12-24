# Motion profiles: design and lane contract

Date: 2026-12-01. Branch: `feat/template-visual-upgrade`.

## Why

The owner wants a layer on top of the template system that makes pages feel smoother and faster: new motion, better easing, timing, and optimisation. They chose seven npm packages (framer-motion, motion, d3-ease, d3-timer, d3-transition, log-update, react-transition-group). A review found that none passes the project's licence rule (MIT or Apache-2.0, sub-packages included), that the React ones need React the templates do not have, and that `log-update` is terminal-only. The owner chose to **build the layer with no packages**: CSS first, plus a small runtime of our own. Adding the `motion` package later stays possible and needs a licence decision (`tslib` is 0BSD).

## Goals

- **Motion profiles**, chosen like design themes: `still`, `calm`, `lively`, `playful`. With no profile, output is byte-identical to today (the frozen baselines must not move).
- **Easing of our own**: springs, bounce, elastic, anticipation, generated in Python as CSS `linear()` curves, with `cubic-bezier()` fallbacks. This replaces `d3-ease`.
- **CSS-first motion**: entrances with `@starting-style`, scroll reveals with `animation-timeline: view()`, staggered groups, gentle hero parallax, smooth page-to-page transitions on sites with `@view-transition`.
- **A small runtime of our own** for what CSS cannot do: a fallback for scroll reveals where scroll timelines are missing, numbers that count up, staggered reveals in that fallback. It uses `IntersectionObserver` and `requestAnimationFrame`. This replaces `d3-timer`.
- **Optimisation**: only `transform`, `opacity` and `filter` animate; `will-change` only while something moves; `content-visibility: auto` on long pages where it cannot clip decorations.

## Non-goals and anti-goals

- No npm package, no download, no CDN, no network. Python standard library only.
- No change to the default output. No new default profile (that would be an owner decision).
- Failure even if it "works": content that stays hidden when JavaScript is off or when a screenshot is taken; motion that ignores `prefers-reduced-motion`; layout shift; a reveal that makes text unreadable mid-animation; a count-up that leaves the wrong number; anything that fights the existing `template_motion*` presets.

## Rules every profile follows

1. **Opt-in.** A profile is active only when chosen; it adds `data-motion-profile="<id>"` on `<html>`.
2. **Reduced motion wins.** Every animation and transition the profile adds sits inside `@media (prefers-reduced-motion: no-preference)`. `still` adds none at all.
3. **Never hidden.** Reveals start from at least `opacity: .15` and a short travel, never `0` and never `visibility: hidden`. Without JavaScript and without scroll-timeline support, content is simply visible. Printing shows everything at rest.
4. **No layout shift.** Reveals use `transform` and `opacity` only; count-up reserves the final width (`font-variant-numeric: tabular-nums`, and an inline size from the final value).
5. **Count-up is honest.** It only touches a stat whose whole text is one number (with optional prefix, suffix, separators); it ends on the exact original text; it skips anything focused, editable or inside a form.
6. **Logical properties and RTL.** Travel directions use the existing `--motion-from-start` and `--motion-from-end` tokens.
7. **Plays well with the existing system.** The profile sets the existing tokens `--motion-fast`, `--motion-base`, `--motion-slow`, `--motion-ease` (so the 50-odd existing motion presets follow the profile) and adds new ones.
8. **Page transitions only where they work.** Cross-document view transitions need same-origin pages served over HTTP(S); they are emitted for sites, and the docs say they do nothing on `file://`.
9. **`content-visibility` never clips.** It applies only to sections after the second, and only when the active design theme places no decoration on the section, card or heading slots (a hanging decoration would be clipped by paint containment).

## Contract

### `template_motion_profiles.py` (L3; lane A)

```python
@dataclass(frozen=True)
class MotionProfile:
    id: str                 # still | calm | lively | playful
    name: str
    summary: str
    fast: str               # e.g. "140ms"
    base: str
    slow: str
    ease: str               # key into EASINGS, for general interface motion
    enter: str              # key into EASINGS, for entrances
    exit: str               # key into EASINGS, for exits
    distance: str           # entrance travel, e.g. ".75rem"
    reveal: bool            # scroll reveals of sections, cards and stats
    stagger: str            # step between grouped items, "0ms" for none
    count_up: bool
    parallax: bool          # hero only, small
    page_transitions: bool  # sites only
    lazy_sections: bool     # content-visibility on long pages, see rule 9

PROFILES: dict[str, MotionProfile]
EASINGS: dict[str, tuple[str, str]]          # name -> (linear() curve, cubic-bezier() fallback)
def easing_linear(kind: str, **params) -> str  # spring, bounce, elastic, anticipate, ...; deterministic
def get_profile(profile_id: str) -> MotionProfile   # ValueError naming the known ids
def list_profiles() -> list[MotionProfile]
def normalize_profile_id(value, *, field="motion_profile") -> str | None   # None, "" and "none" mean no profile
def profile_css(profile_id: str, *, site: bool = False, decorated_slots: frozenset = frozenset()) -> str
def profile_script(profile_id: str) -> str    # our runtime, "" when the profile needs no JavaScript
def page_needs_script(profile_id: str, body: str) -> bool
```

`profile_css` scopes every rule under `[data-motion-profile="<id>"]`, reuses `template_themes.THEME_SLOTS` for its targets, and emits `@view-transition` only when `site=True` and the profile asks for it.

### Plumbing (lane B)

- `render_page.py`: `render_page(..., motion_profile=None)`, CLI `--motion-profile <id>` and `--list-motion-profiles [--json]`, `config.json` key `motion_profile`.
- `render_site.py` / `export_site()`: site plan and data-folder `motion_profile` (site-wide), CLI `--motion-profile`.
- Placement: `data-motion-profile` on `<html>`; the profile CSS comes after everything else and before author CSS. When a design theme is active, it goes in `@layer uipro-motion`, declared after `uipro-theme`; otherwise it is appended unlayered. The script is inline for a page and `assets/motion-profile.js` for a site, loaded only when `page_needs_script` says so.
- Unknown ids fail early and list the known ids. With no profile, every byte stays the same.

## Verification

- Tests: profile and easing validity (curves start at 0 and end at 1, deterministic, well-formed); every animation inside the reduced-motion guard; never-hidden start states; scoping; byte identity with no profile for all 201 templates and a site export; combination with a design theme; CLI and config.
- Browser checks with Playwright on Edge: reduced motion leaves no running animation; with JavaScript off, every section is visible; layout shift stays at 0 while scrolling a page; count-up ends on the original text; mid-scroll frames look smooth; RTL travel mirrors.
- Visual review of landing, content, dashboard, pricing and a report page in each profile.

## Lanes

| Lane | Owns |
|---|---|
| A: profiles and runtime | `template_motion_profiles.py`, `tests/test_template_motion_profiles.py`, `docs/templates/motion-profiles.md` |
| B: plumbing | `preview.py`, `render_page.py`, `render_site.py` (a `site_*` helper only if needed), `tests/test_motion_profile_plumbing.py`, short sections in `docs/templates/pages.md` and `sites.md`, a link in `docs/templates/README.md` |

Shared checkout, disjoint files, no commits, no mirror sync; the lead integrates.
