# Motion profiles

> Evidence paths written as `out/...` are local-only. Git ignores `out/`, so they exist only in a checkout that still holds those files. See [the docs index](../README.md).

A motion profile is an opt-in layer on top of the [template motion](../template-motions.md) system. It makes a page or site feel smoother: better easing and timing, entrances, scroll reveals, numbers that count up, and page-to-page transitions. It needs no npm package, no network and no CDN. It is CSS first, plus a small runtime of our own for what CSS cannot do.

With no profile chosen, and no profile from a design theme, the output is byte-identical to before. The design is in [the spec](../superpowers/specs/2026-12-01-motion-profiles-design.md); the code is `src/ui-ux-pro-max/scripts/template_motion_profiles.py`.

## Choosing a profile

| Profile | What it does |
|---|---|
| `still` | Adds no motion: no animation, no script and no `content-visibility`. Every motion duration token is `0ms`, so the motion presets that follow the tokens stop, and the fixed 380ms highlight of a linked heading, the current breadcrumb or a changed item is turned off. What still plays is short and follows an action: the 180ms script-driven cues of the commerce and chart presets, and the refresh icon of the dashboard controls while it waits. A site layout with `"animation": true` keeps its 180ms panel reveal. A theme or decoration set with its own effects keeps them. For people and products that want a static page by choice. |
| `calm` | Short and quiet. Fades with a half-rem rise that settles without overshoot (`decelerate`), 40ms stagger, soft page changes. No count-up. |
| `lively` | Noticeable reveals with a little spring (about 5% overshoot), a 60ms stagger, press feedback on buttons (scale .98), and stat numbers that count up over 1.1 s. |
| `playful` | Springy and bouncy. Bigger travel (1.1rem), a visible bounce (about 20% overshoot), 75ms stagger, press feedback (.96), count-up over 1.3 s, a gentle hero parallax, and a short anticipation before a page leaves. |

How to pick one is listed by the page renderer (plumbing is described in [pages](pages.md) and [sites](sites.md)): `--list-motion-profiles [--json]`, `--motion-profile <id>`, and the `motion_profile` key in `config.json`. `--describe` lists the profiles with the other choices. A theme can name a default profile. See [Theme defaults and none](#theme-defaults-and-none).

### Timings

| Profile | fast | base | slow | travel | stagger | ease | enter | exit |
|---|---|---|---|---|---|---|---|---|
| still | 0 | 0 | 0 | 0 | 0 | standard | standard | standard |
| calm | 120ms | 200ms | 320ms | .5rem | 40ms | smooth | decelerate | accelerate |
| lively | 140ms | 240ms | 400ms | .75rem | 60ms | standard | spring-soft | accelerate |
| playful | 160ms | 280ms | 520ms | 1.1rem | 75ms | smooth | spring-bouncy | anticipate-soft |

Durations grow with the personality, because a spring needs time to settle and a long fade reads as slow. The general interface curve (`ease`) never overshoots: it also drives fades, colours and the existing presets, and an overshoot there would show as a flicker. Only travel and press feedback use a spring.

## Theme defaults and none

A design theme can name a default profile. Its page or site then uses that profile when you pass `--design-theme <id>` and no `--motion-profile`. The same rules apply everywhere the option is read: `render_page.py`, `render_site.py`, a data folder's `config.json`, a site plan file, and the Python functions.

- `--motion-profile <id>` replaces the theme's default.
- `--motion-profile none` turns the default off. The page then has no `data-motion-profile`, and the theme layer has no motion layer.
- Without a theme, there is no default. A page has a profile only when you choose one.

`--describe` lists each theme with its default profile. [themes.md](themes.md) describes how a theme sets one.

Every theme defaults to `still` (owner decision D18 in [decisions.md](../decisions.md), 2026-12-02), so
motion is opt-in: choose `--motion-profile calm`, `lively` or `playful` (or `motion_profile` in `config.json`
or the site plan). Checking such a page with a screenshot: those three reveal sections on scroll, so a
full-page screenshot that does not scroll shows the content below the first screen in its faint start
state, and a count-up may be caught mid-run. Take such screenshots with reduced motion
(`reducedMotion: "reduce"` in Playwright).

## Tokens

The profile sets, on `<html>`:

- the existing `--motion-fast`, `--motion-base`, `--motion-slow` and `--motion-ease`, so the 50-odd existing presets follow the profile;
- new `--motion-enter` (entrance travel), `--motion-exit` (page-leave fades), `--motion-spring` (press feedback), `--motion-distance` and `--motion-stagger`;
- `--mp-x`, the small inline drift of a card. It derives from the existing `--motion-from-start`, so right-to-left pages mirror it.

## Easing

`easing_linear(kind, **params)` builds CSS `linear()` curves in pure Python. They are deterministic, start at exactly 0 and end at exactly 1, and use 16 to 40 points (under 400 characters). `EASINGS` maps a name to `(linear() curve, cubic-bezier() fallback)`.

| Name | Kind | Peak | Use |
|---|---|---|---|
| `standard` | smooth bezier (.2, .7, .25, 1) | 1 | the existing system curve |
| `smooth` | smooth bezier (.4, 0, .2, 1) | 1 | fades and colours |
| `decelerate` | bezier (.05, .7, .1, 1) | 1 | calm entrances |
| `accelerate` | bezier (.3, 0, .8, .15) | 1 | exits |
| `spring-settle` | critically damped spring | 1 | a spring with no overshoot |
| `spring-soft` | damped spring, bounce .3 | 1.046 | lively travel |
| `spring-bouncy` | damped spring, bounce .55 | 1.205 | playful travel |
| `bounce` | ease-out bounce | 1 | available, not used by a profile |
| `elastic` | ease-out elastic | 1.32 | available, not used by a profile |
| `anticipate` | back-in, overshoot 1.2 | min -.053 | available |
| `anticipate-soft` | back-in, overshoot .7 | min -.018 | playful page exit |

The spring solves the damped oscillator in closed form (under, critical and over damped), then normalises time to the point where it settles within 0.2%. So the CSS duration is the settle time, and only the damping ratio shapes the curve. Pass `bounce` (0 critically damped, toward 1 bouncier, negative overdamped) or physical `stiffness`, `damping` and `mass`.

```python
easing_linear("spring", bounce=0.4)
easing_linear("spring", stiffness=170, damping=12)
easing_linear("elastic", amplitude=1.2, period=0.4)
```

The tokens are written twice: the `cubic-bezier()` value first, then the `linear()` value inside `@supports (transition-timing-function: linear(0, 1))`. A browser without `linear()` keeps the bezier approximation of the same curve. Bezier fallbacks approximate a spring with a single overshoot; they cannot ring.

## What a profile adds

All rules are scoped under `[data-motion-profile="<id>"]` (the one exception is `@view-transition`, which an at-rule cannot scope; it is only emitted with the profile's CSS on a site). Everything that moves sits inside `@media (prefers-reduced-motion: no-preference)` and animates `opacity`, `translate` or `scale` only.

- **Hero entrance.** The direct children of the hero fade in and rise with `@starting-style` and a staggered `transition-delay`. Direct links and buttons use an animation instead, so a button keeps its own hover transitions.
- **Scroll reveals** with `animation-timeline: view()` inside `@supports`. Sections, cards and stats fade in and rise over the first 55% of their entry. Cards in a group are staggered by shifting the range start (up to four steps, repeating per row). Cards drift in from the inline start side. Reveals use `animation-fill-mode: backwards`, so after the reveal the element is exactly at rest and its own hover and focus rules are never overridden.
- **No double reveals.** A target is never inside or around another target (a card inside a revealed card, a stat that holds cards, anything inside the hero), so opacity never compounds. A section that holds a floating back-to-top link is not a target either: travel would tie the fixed link to the section instead of the viewport.
- **Hero parallax** (playful only). Hero media drifts down 1.25rem and the hero `h1` up .6rem over the first 70vh of scroll, with `animation-timeline: scroll(root block)`.
- **Press feedback** (lively, playful). `scale` on `:active` for buttons, with the spring.
- **Page transitions** (sites only, calm, lively and playful). `@view-transition { navigation: auto; }`, the durations and easing of the root fade and morph, and view-transition names for the header and the first `h1`. If two elements get the same name the browser skips the transition, which is safe. These transitions need pages served over HTTP(S) from one origin. They do nothing on `file://`.
- **`content-visibility: auto`** on sections after the second, with `contain-intrinsic-block-size: auto 36rem`. Its paint containment clips at the section box, so `overflow-clip-margin: 1rem` leaves room for focus rings and soft shadows, and the whole rule sits inside `@supports (overflow-clip-margin: 1rem)`. A section that holds a floating back-to-top link is left out, because containment would tie the link to the section. The rule is emitted only when the active design theme decorates none of the `section`, `card` and `heading` slots (`decorated_slots`), because a decoration can hang further outside its box than that margin. The block size is used instead of `contain-intrinsic-size`, because the single-value form would also size the width.
- **Print reset.** In print, targets get `animation: none`, `translate: none`, `content-visibility: visible` and full opacity.

## Rules

1. **Opt-in.** Nothing changes unless a profile is chosen, by the option or by a theme's default.
2. **Reduced motion wins.** All animation and transition declarations, all keyframes and `@starting-style` blocks are inside the `no-preference` query. `still` adds none. The runtime does nothing at all under reduced motion: no class, no marks, no timers.
3. **Never hidden.** Reveals start at opacity .2 (the floor is .15) with a short travel, never `0` and never `visibility: hidden`. With scroll timelines, a below-the-fold element rests at its start state until scrolled into view; that needs no JavaScript. Without scroll timelines the start state exists only once the runtime has added its class to `<html>`, so with JavaScript off the content is simply visible.
4. **No layout shift.** Only `opacity`, `translate` and `scale` change. `will-change` exists only on elements the runtime has marked and is removed when they finish.
5. **Count-up is honest.** See below.

## The runtime

`profile_script(id)` returns plain JavaScript that is safe to inline (about 1.3 KB for calm, 3.9 KB for lively and playful; ASCII only). `profile_script("still")` is `""`. `page_needs_script(id, body)` is true only when the page contains reveal targets (a `section`, an `article` or a `-card` class) or stat markup for a profile with count-up, so a page without them carries no script.

It:

- returns at once under `prefers-reduced-motion: reduce`, when `<html>` has a different profile, or when it already ran (the class `uipro-mp-js` is the idempotence guard);
- adds `uipro-mp-js` on `<html>`, which switches on the fallback start states;
- reveals with `IntersectionObserver` only when `CSS.supports("animation-timeline: view()")` is false, staggering the items that enter together (a step of the profile's stagger, at most five steps), then removes its marks. A target counts as entered as soon as any part of it is above the bottom 6% of the viewport, so a section of any height is revealed;
- counts numbers up with `requestAnimationFrame` (lively and playful).

### Count-up

It only touches a leaf element, inside a stat container, whose whole text is one number with an optional prefix (a currency symbol or sign) and suffix (`%`, `+`, `k`, `M`, `B`, `x`, a short unit). `1,234`, `$1.5M`, `99.9%` and `1.234,56` count; `24/7`, `Q4`, `12 users`, a bare year such as `2024` and `0` do not. Thousands groups must all use one separator, so `1,234.567` and `1234,567` have three decimals. A lone `1.234` depends on the language of the element or page: three decimals in English, a thousands group in German. It starts at zero, keeps the prefix, suffix and separators, uses the same number of decimals, reserves the final box (`tabular-nums` added to the figures the page already uses and `inline-block` for inline elements, then the inline size, and for a number that wraps also the height, measured before the first change), ends by writing back the exact original text and removing its inline styles, and skips anything inside a form, input, link, button, live region (`aria-live`, `output`, and the roles `status`, `alert`, `log` and `timer`) or editable element, or that holds focus (also if focus arrives while it runs). It also skips fact lists (a class that contains `-facts`, such as `catalog-facts`), the detail drawer, contact details (`address`) and keys (`kbd`), because a version, an order number or a phone number there is a label, not a quantity. A stat counts up when 60% of it is visible.

## Browser support and fallbacks

Versions are the first stable releases, from memory; check a current compatibility table before relying on them.

| Feature | Supported from | Without it |
|---|---|---|
| `linear()` easing | Chrome and Edge 113, Firefox 112, Safari 17.2 | the `cubic-bezier()` approximation |
| `@starting-style` | Chrome and Edge 117, Safari 17.5, Firefox 129 | no hero entrance; content is visible |
| `animation-timeline: view()` and `scroll()` | Chrome and Edge 115, Safari 26 | the runtime reveals with `IntersectionObserver`; no parallax |
| cross-document `@view-transition` | Chrome and Edge 126, Safari 18.2 | an ordinary page load |
| `content-visibility: auto` with `overflow-clip-margin` and `:has()` | Chrome and Edge 105, Firefox 125; Safari only once it has `overflow-clip-margin` | the section renders normally |
| `:has()` in targets | Chrome and Edge 105, Safari 15.4, Firefox 121 | no reveal; content is visible |

## Verification

`tests/test_template_motion_profiles.py` covers profile completeness, easing determinism and endpoints, the reduced-motion guard on every animation, transition and keyframe, start opacity floors, scoping, view transitions only for sites, the `content-visibility` guard, the print reset, the script guards, and (when Node is available) the runtime's number parsing and its exact-text restore.

Browser checks ran with Playwright on Edge against landing, dashboard, product-pricing and content pages, and two longer stay pages for `content-visibility`, in calm, lively and playful, both with native scroll timelines and with them forced off: with reduced motion no animation runs and the script is inert; with JavaScript off every section has opacity 1 after scrolling and at least .2 at load; layout shift stays at 0 while scrolling; count-up ends on the original text and leaves no inline style; a right-to-left page mirrors card travel.

Further checks in headless Edge: the floating back-to-top link sits in the viewport corner at full opacity on all 201 templates with calm, and on a pricing page with every profile, with and without a theme and reduced motion; a focus ring at the edge of a late section is complete; a section 17 viewports tall is revealed with scroll timelines forced off.

## Adding a profile

1. Add a `MotionProfile` to `PROFILES` in `template_motion_profiles.py`. `ease`, `enter` and `exit` are keys of `EASINGS`. Keep `ease` free of overshoot, and keep fast <= base <= slow.
2. For a new spring, add an entry to `_build_easings()` with a `cubic-bezier()` fallback. Curves must start at 0 and end at exactly 1.
3. Add its spring token to `_SPRING`; add press scale to `_PRESS`, count-up time to `_COUNT_MS` or drift to `_DRIFT` when it uses them.
4. Run `tests/test_template_motion_profiles.py` and the plumbing tests. Then check a long page with Playwright (reduced motion, JavaScript off, layout shift) as described above.
