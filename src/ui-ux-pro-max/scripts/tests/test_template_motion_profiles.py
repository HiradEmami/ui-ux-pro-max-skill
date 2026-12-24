"""Coverage for the motion profiles: easing curves, profile CSS rules and the runtime."""

import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import template_motion_profiles as mp
from template_motion_profiles import (
    EASINGS,
    PROFILES,
    easing_linear,
    get_profile,
    list_profiles,
    normalize_profile_id,
    page_needs_script,
    profile_css,
    profile_script,
)


GUARD = "prefers-reduced-motion: no-preference"
MOVING = ("animation", "transition")
ACTIVE = ("calm", "lively", "playful")


def strip_comments(css):
    return re.sub(r"/\*.*?\*/", "", css, flags=re.S)


def walk(css):
    """Yield ("open", parents, prelude) and ("decl", parents, text) for a flat CSS source."""
    stack, buffer = [], ""
    for char in strip_comments(css):
        if char == "{":
            prelude = buffer.strip()
            yield "open", tuple(stack), prelude
            stack.append(prelude)
            buffer = ""
        elif char == "}":
            if buffer.strip():
                yield "decl", tuple(stack), buffer.strip()
            buffer = ""
            stack.pop()
        elif char == ";":
            if buffer.strip():
                yield "decl", tuple(stack), buffer.strip()
            buffer = ""
        else:
            buffer += char
    assert not stack, "unbalanced braces"


def split_top_level(selector):
    parts, depth, start = [], 0, 0
    for index, char in enumerate(selector):
        if char in "([":
            depth += 1
        elif char in ")]":
            depth -= 1
        elif char == "," and depth == 0:
            parts.append(selector[start:index].strip())
            start = index + 1
    parts.append(selector[start:].strip())
    return parts


def curve_numbers(curve):
    inner = curve[curve.index("(") + 1 : curve.rindex(")")]
    return [float(item) for item in inner.split(",")]


def find_node():
    node = shutil.which("node")
    if node:
        return node
    candidate = Path(os.environ.get("USERPROFILE", "")) / ".cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node.exe"
    return str(candidate) if candidate.exists() else None


class ProfileTests(unittest.TestCase):
    def test_four_profiles_in_listing_order_each_complete(self):
        self.assertEqual(list(PROFILES), ["still", "calm", "lively", "playful"])
        self.assertEqual([p.id for p in list_profiles()], list(PROFILES))
        for profile in list_profiles():
            with self.subTest(profile=profile.id):
                self.assertTrue(profile.name and profile.summary)
                for field in ("fast", "base", "slow", "stagger"):
                    self.assertRegex(getattr(profile, field), r"^\d+ms$")
                for field in ("ease", "enter", "exit"):
                    self.assertIn(getattr(profile, field), EASINGS)
                self.assertRegex(profile.distance, r"^\.?\d+(\.\d+)?rem$")
                for field in ("reveal", "count_up", "parallax", "page_transitions", "lazy_sections"):
                    self.assertIsInstance(getattr(profile, field), bool)
                self.assertLessEqual(int(profile.fast[:-2]), int(profile.base[:-2]))
                self.assertLessEqual(int(profile.base[:-2]), int(profile.slow[:-2]))

    def test_profiles_differ_the_way_their_names_say(self):
        still, calm, lively, playful = (PROFILES[key] for key in ("still", "calm", "lively", "playful"))
        self.assertEqual((still.fast, still.base, still.slow), ("0ms",) * 3)
        self.assertFalse(any((still.reveal, still.count_up, still.parallax, still.page_transitions, still.lazy_sections)))
        self.assertTrue(calm.reveal and not calm.count_up and not calm.parallax)
        self.assertTrue(lively.reveal and lively.count_up and not lively.parallax)
        self.assertTrue(playful.reveal and playful.count_up and playful.parallax)
        self.assertLess(int(calm.slow[:-2]), int(lively.slow[:-2]))
        self.assertLess(int(lively.slow[:-2]), int(playful.slow[:-2]))
        self.assertLess(float(calm.distance[:-3]), float(playful.distance[:-3]))
        self.assertLess(int(calm.stagger[:-2]), int(playful.stagger[:-2]))
        # Interface motion never overshoots; only travel and press feedback may.
        for profile in (calm, lively, playful):
            self.assertFalse(profile.ease.startswith(("spring", "bounce", "elastic", "anticipate")))

    def test_lookup_and_normalisation(self):
        self.assertIs(get_profile("calm"), PROFILES["calm"])
        with self.assertRaisesRegex(ValueError, "still, calm, lively, playful"):
            get_profile("wild")
        for empty in (None, "", "none"):
            self.assertIsNone(normalize_profile_id(empty))
        self.assertEqual(normalize_profile_id("lively"), "lively")
        with self.assertRaisesRegex(ValueError, "motion_profile.*lively"):
            normalize_profile_id("wild")
        with self.assertRaisesRegex(ValueError, "my_field"):
            normalize_profile_id(3, field="my_field")


class EasingTests(unittest.TestCase):
    def test_every_easing_is_a_compact_curve_from_0_to_exactly_1_with_a_fallback(self):
        self.assertGreaterEqual(len(EASINGS), 8)
        for name, (curve, fallback) in EASINGS.items():
            with self.subTest(easing=name):
                self.assertRegex(curve, r"^linear\(0, [^)]*, 1\)$")
                self.assertRegex(fallback, r"^cubic-bezier\(-?\.?\d[\d.]*(, -?\.?\d[\d.]*){3}\)$")
                numbers = curve_numbers(curve)
                self.assertEqual((numbers[0], numbers[-1]), (0.0, 1.0))
                self.assertGreaterEqual(len(numbers), 12)
                self.assertLess(len(curve), 400)
                self.assertNotIn("nan", curve.lower())

    def test_curves_are_deterministic(self):
        for kind, params in (("spring", {"bounce": 0.4}), ("spring", {"stiffness": 200, "damping": 12}),
                             ("bounce", {}), ("elastic", {}), ("anticipate", {}), ("standard", {}),
                             ("decelerate", {}), ("accelerate", {}), ("smooth", {})):
            self.assertEqual(easing_linear(kind, **params), easing_linear(kind, **params), kind)
        self.assertEqual(mp._build_easings(), EASINGS)

    def test_spring_shapes(self):
        bouncy = curve_numbers(EASINGS["spring-bouncy"][0])
        soft = curve_numbers(EASINGS["spring-soft"][0])
        settle = curve_numbers(EASINGS["spring-settle"][0])
        self.assertGreater(max(bouncy), 1.1)
        self.assertGreater(max(bouncy), max(soft))
        self.assertGreater(max(soft), 1.0)
        self.assertLessEqual(max(settle), 1.0)
        for values in (bouncy, soft, settle):
            self.assertLess(abs(values[-2] - 1), 0.02)   # settled before the end
        # Critically damped springs rise monotonically.
        self.assertEqual(settle, sorted(settle))
        # Physical parameters work and an overdamped spring does not overshoot.
        over = curve_numbers(easing_linear("spring", stiffness=100, damping=40))
        self.assertLessEqual(max(over), 1.0)
        self.assertGreater(max(curve_numbers(easing_linear("spring", stiffness=170, damping=8))), 1.2)

    def test_other_families(self):
        bounce = curve_numbers(EASINGS["bounce"][0])
        self.assertLessEqual(max(bounce), 1.0)
        self.assertTrue(any(a > b for a, b in zip(bounce, bounce[1:])), "a bounce falls back after hitting 1")
        self.assertGreater(max(curve_numbers(EASINGS["elastic"][0])), 1.0)
        self.assertLess(min(curve_numbers(EASINGS["anticipate"][0])), 0.0)
        for kind in ("standard", "smooth", "decelerate", "accelerate"):
            values = curve_numbers(easing_linear(kind))
            self.assertEqual(values, sorted(values), kind)
        self.assertGreater(curve_numbers(easing_linear("decelerate"))[3], curve_numbers(easing_linear("accelerate"))[3])

    def test_bad_input_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "Known kinds"):
            easing_linear("wobble")
        with self.assertRaises(ValueError):
            easing_linear("spring", bounce=1.5)
        with self.assertRaises(ValueError):
            easing_linear("spring", stiffness=-1)


class CssTests(unittest.TestCase):
    def scoped_rules(self, css, profile_id):
        scope = f'[data-motion-profile="{profile_id}"]'
        for kind, parents, prelude in walk(css):
            if kind != "open" or prelude.startswith("@"):
                continue
            if any(parent.startswith("@keyframes") for parent in parents):
                continue
            for part in split_top_level(prelude):
                yield prelude, part, scope

    def test_still_adds_no_motion_at_all(self):
        css = profile_css("still", site=True)
        self.assertNotIn("@keyframes", css)
        self.assertNotIn("@view-transition", css)
        self.assertNotIn("content-visibility", css)
        for kind, _parents, text in walk(css):
            if kind == "decl" and text != "animation: none":
                self.assertFalse(text.startswith(MOVING), text)
        self.assertIn("--motion-fast: 0ms", css)
        self.assertIn("--motion-slow: 0ms", css)

    def test_still_stops_the_existing_animations_that_have_a_fixed_duration(self):
        import template_motion_core
        import template_preset_motion_feedback

        self.assertIn(f'[data-motion-profile="still"] :is({mp.FIXED_CUES}) {{ animation: none; }}', profile_css("still"))
        fixed = set()
        for css in (template_motion_core.MOTION_CSS, template_preset_motion_feedback.CSS):
            for kind, parents, text in walk(css):
                if kind == "decl" and text.startswith("animation:") and re.search(r"\d+m?s\b", re.sub(r"var\([^)]*\)", "", text)):
                    fixed.update(split_top_level(parents[-1]))
        self.assertTrue(fixed)
        self.assertEqual(fixed, set(split_top_level(mp.FIXED_CUES)))
        for pid in ACTIVE:
            self.assertNotIn(mp.FIXED_CUES, profile_css(pid))

    def test_tokens_follow_the_profile(self):
        for pid in ACTIVE:
            profile = PROFILES[pid]
            css = profile_css(pid)
            with self.subTest(profile=pid):
                for token, value in (("fast", profile.fast), ("base", profile.base), ("slow", profile.slow),
                                     ("distance", profile.distance), ("stagger", profile.stagger)):
                    self.assertIn(f"--motion-{token}: {value}", css)
                for token in ("ease", "enter", "exit", "spring"):
                    self.assertIn(f"--motion-{token}: cubic-bezier(", css)
                    self.assertIn(f"--motion-{token}: linear(", css)
                # linear() is only used where supported; the cubic-bezier value comes first.
                self.assertIn("@supports (transition-timing-function: linear(0, 1))", css)
                self.assertLess(css.index("--motion-ease: cubic-bezier("), css.index("--motion-ease: linear("))

    def test_every_animation_transition_and_keyframe_sits_inside_the_reduced_motion_guard(self):
        for pid in ACTIVE:
            for site in (False, True):
                css = profile_css(pid, site=site)
                with self.subTest(profile=pid, site=site):
                    count = 0
                    for kind, parents, text in walk(css):
                        guarded = any(GUARD in parent for parent in parents)
                        if kind == "open" and text.startswith(("@keyframes", "@starting-style", "@view-transition")):
                            count += 1
                            self.assertTrue(guarded, text)
                        if kind == "decl" and not text.startswith("--") and text.split(":")[0].strip().startswith(MOVING)                                 and not text.split(":", 1)[1].strip().startswith("none"):
                            count += 1
                            self.assertTrue(guarded, text)
                    self.assertGreater(count, 5)
                    self.assertIn("@media (prefers-reduced-motion: no-preference)", css)

    def test_no_reduced_motion_branch_adds_motion(self):
        for pid in ACTIVE:
            self.assertNotIn("prefers-reduced-motion: reduce", profile_css(pid, site=True))

    def test_reveals_never_start_below_opacity_15_and_never_hide(self):
        for pid in ACTIVE:
            css = profile_css(pid, site=True)
            with self.subTest(profile=pid):
                values = [float(v) for v in re.findall(r"opacity:\s*(-?[\d.]+)", css)]
                self.assertTrue(values)
                for value in values:
                    self.assertGreaterEqual(value, 0.15)
                self.assertNotRegex(css, r"visibility:\s*hidden")
                self.assertNotRegex(css, r"display:\s*none")
                self.assertNotRegex(css, r"opacity:\s*0\s*[;}]")
        self.assertGreaterEqual(float(mp.START_OPACITY), 0.15)

    def test_only_compositor_properties_move(self):
        allowed = {"opacity", "translate", "scale"}
        for pid in ACTIVE:
            css = profile_css(pid, site=True)
            for text in re.findall(r"transition:\s*([^;]+);", css):
                if text.strip().startswith("none"):
                    continue
                for item in text.split(", "):
                    self.assertIn(item.split()[0], allowed, text)
            for value in re.findall(r"will-change:\s*([^;]+);", css):
                self.assertEqual(value.strip(), "opacity, translate")
            self.assertEqual(css.count("will-change"), 1, "will-change only exists on marked, moving elements")
            for block in re.findall(r"@keyframes [\w-]+ \{(.*?)\}\s*\}", css, flags=re.S):
                for prop in re.findall(r"([\w-]+):", block):
                    self.assertIn(prop, allowed | {"from", "to"})

    def test_every_rule_is_scoped_to_the_profile_attribute(self):
        for pid in ACTIVE + ("still",):
            for site in (False, True):
                css = profile_css(pid, site=site)
                with self.subTest(profile=pid, site=site):
                    for _prelude, part, scope in self.scoped_rules(css, pid):
                        self.assertTrue(part.startswith(scope), part[:120])
                    for other in set(PROFILES) - {pid}:
                        self.assertNotIn(f'data-motion-profile="{other}"', css)

    def test_scroll_reveals_stagger_and_parallax(self):
        for pid in ACTIVE:
            css = profile_css(pid)
            self.assertIn("@supports (animation-timeline: view())", css)
            self.assertIn("animation-timeline: view()", css)
            self.assertIn("animation-fill-mode: backwards", css, "the rest state is never held by the animation")
            self.assertIn("@starting-style", css)
            self.assertIn("--mp-i", css)
            self.assertIn("--motion-from-start", css, "travel mirrors through the existing RTL tokens")
            self.assertIn(".uipro-mp-js [data-mp", css)
        self.assertNotIn("scroll(root", profile_css("calm"))
        self.assertNotIn("scroll(root", profile_css("lively"))
        playful = profile_css("playful")
        self.assertIn("@supports (animation-timeline: scroll())", playful)
        self.assertIn("scroll(root block)", playful)
        self.assertRegex(playful, r"uipro-mp-drift-down \{ to \{ translate: 0 1\.25rem")

    def test_fallback_states_need_the_script_class(self):
        for pid in ACTIVE:
            css = profile_css(pid)
            for kind, parents, prelude in walk(css):
                if kind == "open" and '[data-mp="wait"]' in prelude:
                    self.assertIn("@supports not (animation-timeline: view())", parents)
                    self.assertIn(".uipro-mp-js", prelude)

    def test_view_transitions_only_for_sites_that_ask(self):
        for pid in ACTIVE:
            self.assertNotIn("@view-transition", profile_css(pid))
            self.assertNotIn("view-transition-name", profile_css(pid, site=False))
            site = profile_css(pid, site=True)
            self.assertIn("@view-transition { navigation: auto; }", site)
            self.assertIn("view-transition-name: uipro-mp-header", site)
            self.assertIn("view-transition-name: uipro-mp-title", site)
        self.assertNotIn("@view-transition", profile_css("still", site=True))

    def test_view_transitions_respect_the_profile_flag(self):
        quiet = mp.MotionProfile(**{**PROFILES["calm"].__dict__, "page_transitions": False})
        original = dict(mp.PROFILES)
        mp.PROFILES["calm"] = quiet
        try:
            self.assertNotIn("@view-transition", profile_css("calm", site=True))
        finally:
            mp.PROFILES.clear()
            mp.PROFILES.update(original)

    def test_content_visibility_only_when_nothing_decorates_section_card_or_heading(self):
        for pid in ACTIVE:
            css = profile_css(pid)
            self.assertIn("content-visibility: auto", css)
            self.assertIn("contain-intrinsic-block-size: auto", css)
            self.assertIn("section:nth-of-type(n + 3)", css, "sections after the second only")
            for slot in ("section", "card", "heading"):
                self.assertNotIn("content-visibility: auto", profile_css(pid, decorated_slots=frozenset({slot})), slot)
            self.assertIn("content-visibility: auto", profile_css(pid, decorated_slots=frozenset({"hero", "link", "figure"})))
            self.assertIn("content-visibility: auto", profile_css(pid, decorated_slots=frozenset()))
        self.assertNotIn("content-visibility: auto", profile_css("still"))

    def test_lazy_sections_leave_room_for_focus_rings_outside_the_section_box(self):
        for pid in ACTIVE:
            css = profile_css(pid)
            lazy = [(parents, text) for kind, parents, text in walk(css)
                    if kind == "decl" and text in ("content-visibility: auto", "overflow-clip-margin: 1rem")]
            self.assertEqual([text for _parents, text in lazy], ["content-visibility: auto", "overflow-clip-margin: 1rem"])
            for parents, _text in lazy:
                self.assertIn("@supports (overflow-clip-margin: 1rem)", parents, "no clip without the margin")

    def test_a_section_with_a_floating_link_is_neither_revealed_nor_lazy(self):
        import template_preset_back_to_top

        marker = "data-motion-back-top"
        self.assertIn(f" {marker}", template_preset_back_to_top.render({"floating": True}, "top", False))
        section = mp._TARGETS[0]
        self.assertIn(f", [{marker}]))", section[:section.index(":not(@C@ *")])
        for pid in ACTIVE:
            css = profile_css(pid)
            self.assertIn(f"main section:nth-of-type(n + 3):not(:has([{marker}])) {{", css)
            for kind, _parents, prelude in walk(css):
                if kind == "open":
                    for part in split_top_level(prelude):
                        if "] main section:" in part:
                            self.assertIn(f"[{marker}]", part)
            self.assertIn(f"section, [{marker}]))", profile_script(pid), "the runtime leaves out the same section")

    def test_print_shows_everything_at_rest(self):
        for pid in ACTIVE:
            css = profile_css(pid)
            blocks = [prelude for kind, parents, prelude in walk(css) if kind == "open" and "@media print" in parents]
            self.assertTrue(blocks, pid)
            self.assertIn("animation: none !important", css)
            self.assertIn("content-visibility: visible !important", css)
            self.assertIn("[data-mp] { opacity: 1 !important", css)

    def test_targets_come_from_the_design_theme_slots(self):
        from template_themes import THEME_SLOTS

        sel = mp._selectors()
        for slot in ("card", "stat", "hero", "button"):
            fragment = THEME_SLOTS[slot].removeprefix("main ")
            self.assertTrue(any(fragment in value for value in sel.values() if isinstance(value, str)), slot)

    def test_css_is_deterministic_and_compact(self):
        for pid in PROFILES:
            self.assertEqual(profile_css(pid, site=True), profile_css(pid, site=True))
            self.assertLess(len(profile_css(pid, site=True)), 14_000)

    def test_unknown_profile_is_rejected(self):
        for function in (profile_css, profile_script):
            with self.assertRaisesRegex(ValueError, "Known profiles"):
                function("wild")
        with self.assertRaises(ValueError):
            page_needs_script("wild", "")


class ScriptTests(unittest.TestCase):
    PAGE = "<main><section><article class=\"x-card\">a</article></section></main>"
    STATS = "<main><dl class=\"x-kpis\"><dd>24</dd></dl></main>"

    def test_still_needs_no_script(self):
        self.assertEqual(profile_script("still"), "")
        self.assertFalse(page_needs_script("still", self.PAGE + self.STATS))

    def test_script_contains_the_guards(self):
        for pid in ACTIVE:
            source = profile_script(pid)
            with self.subTest(profile=pid):
                self.assertIn("prefers-reduced-motion: reduce", source)
                self.assertLess(source.index("prefers-reduced-motion: reduce"), source.index("classList.add"))
                self.assertIn('R.classList.contains(K)', source)          # idempotent
                self.assertIn(f'"{pid}"', source)
                self.assertIn('"uipro-mp-js"', source)
                self.assertIn('CSS.supports("animation-timeline: view()")', source)
                self.assertIn("IntersectionObserver", source)
                self.assertNotIn("</script", source.lower())
                self.assertNotRegex(source, r"[^\x00-\x7f]")
                self.assertLess(len(source.encode()), 4_000)

    def test_the_fallback_reveal_does_not_wait_for_a_share_of_the_target(self):
        # A target many viewports tall never shows a tenth of itself, so any other threshold keeps it faint.
        for pid in ACTIVE:
            self.assertIn('{threshold:0,rootMargin:"0px 0px -6% 0px"}', profile_script(pid))

    def test_count_up_is_present_only_where_the_profile_asks(self):
        self.assertNotIn("requestAnimationFrame", profile_script("calm"))
        for pid in ("lively", "playful"):
            source = profile_script(pid)
            self.assertIn("requestAnimationFrame", source)
            self.assertIn("el.textContent=c.text", source, "ends on the exact original text")
            self.assertIn("tabular-nums", source)
            self.assertIn("el.style.inlineSize", source, "reserves the final width")
            self.assertIn("el.style.minBlockSize", source, "reserves the lines a wrapped number takes")
            self.assertIn("document.activeElement", source, "skips focused content")
            for skipped in ("form", "contenteditable", "textarea", "[role=status]"):
                self.assertIn(skipped, source)
            self.assertIn("isContentEditable", source)
        self.assertLess(profile_script("lively").count("1100"), 3)
        self.assertIn("1300", profile_script("playful"))

    def test_page_needs_script_only_with_matching_markup(self):
        for pid in ACTIVE:
            self.assertFalse(page_needs_script(pid, "<main><p>text</p></main>"), pid)
            self.assertFalse(page_needs_script(pid, ""), pid)
            self.assertTrue(page_needs_script(pid, self.PAGE), pid)
        self.assertFalse(page_needs_script("calm", "<main><dl><dd>24</dd></dl></main>"), "calm has no count-up and no reveal target")
        self.assertTrue(page_needs_script("lively", "<main><dl><dd>24</dd></dl></main>"))
        self.assertTrue(page_needs_script("playful", self.STATS))

    def test_script_and_css_target_the_same_elements(self):
        source = profile_script("lively")
        for fragment in ("${C}", "${S}", "${H}", "main section:not(:has(", ":not(:has(${C}))"):
            self.assertIn(fragment, source)
        css = profile_css("lively")
        card, stat, hero = mp._selectors()["parts"]
        self.assertIn(mp._fill(mp._TARGETS[1], card, stat, hero), css)

    def test_script_parses_and_formats_numbers_in_node(self):
        node = find_node()
        if not node:
            self.skipTest("node is not available")
        harness = r"""
const src = require('fs').readFileSync(process.argv[2], 'utf8');
const elements = [];
function El(text, inside, figures, lang) {
  this.figures = figures || 'normal';
  this.textContent = text; this.childElementCount = 0; this.isContentEditable = false; this.style = {};
  this.attrs = {}; this.contains = () => false;
  this.closest = s => (s === '[lang]' ? (lang ? { lang } : null) : s.split(',').includes(inside) ? this : null);
  this.getBoundingClientRect = () => { this.measured = { ...this.style }; return { width: 80, height: 40 } };
  this.getAttribute = k => (k in this.attrs ? this.attrs[k] : null);
  this.setAttribute = (k, v) => { this.attrs[k] = v }; this.removeAttribute = k => { delete this.attrs[k] };
  this.querySelectorAll = () => [];
}
const wrap = new El(''); wrap.childElementCount = 1;
const texts = ['24', '1,234', '$1.5M', '99.9%', '1.234,56', '2024', 'Q4', '24/7', '0', '10k+', '12 users', '+12', '3.14159',
  '1,234.567', '1.234,567', '1234,567', '1234.567', '1,234,567', '$11,111.11'];
const skips = ['output', '[role=status]', '[role=alert]', '[role=log]', '[role=timer]', '[aria-live]', "[class*='-facts']", 'a',
  'address', 'kbd', '.overlay-utility-details'];
const figures = ['normal', 'lining-nums', 'lining-nums tabular-nums'];
const plain = texts.map(t => new El(t)), skipped = skips.map(s => new El('48,213', s)), styled = figures.map(f => new El('48,213', '', f));
// One separator before three digits: the language of the element, then of the page, says what it is.
const lone = [['1.234', 'en'], ['1.234', 'de'], ['1,234', 'en'], ['1,234', 'fr'], ['1.050x', ''], ['0.125', 'en']];
const alone = lone.map(([t, l]) => new El(t, '', '', l));
const els = [...plain, ...skipped, ...styled, ...alone];
wrap.querySelectorAll = () => els;
const frames = [];
let now = 0, pending = [];
global.window = { CSS: { supports: () => true }, IntersectionObserver: function (cb) { this.observe = e => frames.push([cb, e]); this.unobserve = () => {}; } };
global.IntersectionObserver = window.IntersectionObserver;
global.CSS = window.CSS;
global.matchMedia = () => ({ matches: false });
global.getComputedStyle = e => ({ display: 'block', fontVariantNumeric: e.figures });
Object.defineProperty(globalThis, 'performance', { value: { now: () => now }, configurable: true });
global.requestAnimationFrame = f => pending.push(f);
global.document = {
  activeElement: null,
  documentElement: { lang: 'en', dataset: { motionProfile: 'lively' }, classList: { s: new Set(), contains(c) { return this.s.has(c) }, add(c) { this.s.add(c) } } },
  querySelectorAll: s => (s.startsWith('main :is(dl') ? [wrap] : []),
  // A number of ten characters or more takes two lines here.
  createRange: () => ({ selectNodeContents(e) { this.node = e }, getClientRects() { return this.node.textContent.length < 10 ? [1] : [1, 2] } }),
};
eval(src);
for (const [cb, e] of frames) { cb([{ isIntersecting: true, target: e }]); }
// A frame can carry a time a little before performance.now() at the start of the count.
now = -8; pending.splice(0).forEach(f => f(now));
const first = plain.map(e => e.textContent);
now = 110; pending.splice(0).forEach(f => f(now));
const early = alone.map(e => e.textContent);
const reserved = [styled[0], plain[texts.indexOf('1.234,567')], plain[texts.indexOf('$11,111.11')]]
  .map(e => [e.measured.fontVariantNumeric, e.style.inlineSize, e.style.minBlockSize || '']);
now = 550; pending.splice(0).forEach(f => f(now));
const mid = plain.map(e => e.textContent), skippedMid = skipped.map(e => e.textContent);
const styledMid = styled.map(e => [e.textContent, e.style.fontVariantNumeric || '']);
now = 5000; for (let i = 0; i < 4; i++) pending.splice(0).forEach(f => f(now));
console.log(JSON.stringify({ texts, first, mid, end: plain.map(e => e.textContent), styles: els.map(e => e.getAttribute('style')),
  skips, skippedMid, figures, styledMid, lone, early, loneEnd: alone.map(e => e.textContent), reserved }));
"""
        with TemporaryDirectory() as tmp:
            source = Path(tmp) / "runtime.js"
            driver = Path(tmp) / "driver.js"
            source.write_text(profile_script("lively"), encoding="utf-8")
            driver.write_text(harness, encoding="utf-8")
            result = subprocess.run([node, str(driver), str(source)], capture_output=True, text=True, timeout=60)
        self.assertEqual(result.returncode, 0, result.stderr)
        import json

        data = json.loads(result.stdout.strip().splitlines()[-1])
        self.assertEqual(data["end"], data["texts"], "every counted number ends on its exact original text")
        counted = {text: mid for text, mid in zip(data["texts"], data["mid"]) if mid != text}
        for text in ("24", "1,234", "$1.5M", "99.9%", "1.234,56", "10k+", "+12", "3.14159"):
            self.assertIn(text, counted, f"{text} counts up")
        # The value at half time: a separator before three digits is a decimal when it differs from the
        # thousands separator or follows more than three digits.
        for text, expected in (("1,234.567", "1,157.407"), ("1.234,567", "1.157,407"), ("1234,567", "1157,407"),
                               ("1234.567", "1157.407"), ("1,234,567", "1,157,407")):
            self.assertEqual(counted.get(text), expected, text)
        for text, first in zip(data["texts"], data["first"]):
            if text in counted:
                self.assertNotRegex(first, r"[1-9-]", f"{text} starts at zero, not below it")
        for text in ("2024", "Q4", "24/7", "0", "12 users"):
            self.assertNotIn(text, counted, f"{text} is left alone")
        # Separators and affixes survive mid-count.
        self.assertRegex(counted["$1.5M"], r"^\$\d\.\dM$")
        self.assertRegex(counted["99.9%"], r"^\d+\.\d%$")
        self.assertIn(",", counted["1.234,56"].replace(".", "") if counted["1.234,56"].count(",") else counted["1.234,56"])
        self.assertEqual(data["styles"], [None] * len(data["styles"]), "reserved-width styles are removed at the end")
        for skip, text in zip(data["skips"], data["skippedMid"]):
            self.assertEqual(text, "48,213", f"a number inside {skip} is left alone")
        # A lone separator before three digits: a decimal sign where the language writes one so, else a group.
        self.assertEqual(data["early"], ["0.424", "424", "424", "0,424", "0.361x", "0.043"])
        self.assertEqual(data["loneEnd"], [text for text, _ in data["lone"]])
        self.assertEqual(data["reserved"], [["tabular-nums", "80px", height] for height in ("", "", "40px")],
                         "measured with the figures it will show; a number that wraps keeps its lines")
        # Tabular figures are added to the figures the page asks for.
        for figures, (text, during) in zip(data["figures"], data["styledMid"]):
            self.assertNotEqual(text, "48,213")
            self.assertEqual(during, {"normal": "tabular-nums", "lining-nums": "lining-nums tabular-nums"}.get(figures, ""))

    def test_script_is_valid_javascript(self):
        node = find_node()
        if not node:
            self.skipTest("node is not available")
        for pid in ACTIVE:
            with TemporaryDirectory() as tmp:
                path = Path(tmp) / "runtime.js"
                path.write_text(profile_script(pid), encoding="utf-8")
                result = subprocess.run([node, "--check", str(path)], capture_output=True, text=True, timeout=60)
            self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == "__main__":
    unittest.main()
