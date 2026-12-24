"""Register the curated decoration sets that place themselves on a theme.

A decoration set is a named, curated group of decorations (``quiet``,
``editorial``, ``joy``). Unlike a theme's own ``decorations`` field, a set
does not name fixed targets: it places itself by slot on whatever theme it
is combined with, reserves headroom for decorations that stand above their
target, avoids channel conflicts with the theme's decorations and CSS in
code, and never makes the theme fail its own checks.

A set is an ordered list of wishes. A wish names a slot and lists candidate
decorations in order of preference. ``place_set`` takes the first candidate of
each wish that fits, and skips the wish when none does. A candidate fits when:

- the theme does not already use it;
- none of its channels is used on an element it can share with a decoration
  the theme already placed or an earlier pick (``template_themes`` answers
  "can these two paint one element" from the measured slot model and from what
  each decoration paints: ``wink-dot-nav`` on the nav paints the links in it);
- none of its channels is used by the theme's own CSS on an overlapping
  selector (``template_themes.css_claims``: ``background``, ``border``,
  ``box-shadow``, ``outline``, ``text-decoration``, ``mask`` and the four
  pseudo-elements ``::before``, ``::after``, ``::marker``, ``::first-letter``);
- a decoration that stands above its target (``var(--deco-headroom, X)`` in its
  CSS) finds the margin on that side free and the target neither clipped nor
  masked, by the theme's CSS or by another decoration, and no other headroom
  decoration sits on a target that may overlap or nest with its slot;
- the whole theme layer stays within ``LAYER_BUDGET`` in its widest form;
- a delight is a single moment: it is placed on ``first_of(selector)``, the first match in document
  order, not on every match, and a set adds at most one character-kind delight, counting the theme's own.

A set uses the cautious overlap answer (any possible overlap is a conflict), so it never leaves a
pair of targets for the render-time check to find.

``docs/templates/decoration-sets.md`` is the reference.

This module is layer L3. ``template_themes`` imports it, so it must import
``template_themes`` inside functions only.
"""

from __future__ import annotations

from dataclasses import dataclass

import template_decorations
import template_selectors


NO_SET = "none"


@dataclass(frozen=True)
class Wish:
    """One slot a set wants to decorate, with candidate decorations in order of preference.

    ``target`` is optional: a literal selector inside the slot that narrows the wish, such as
    ``main section > h2`` for the section titles within the ``heading`` slot. The placed pair
    names the target when there is one and the slot otherwise.
    """

    slot: str
    candidates: tuple
    target: str | None = None

    @property
    def where(self):
        return self.target or self.slot


@dataclass(frozen=True)
class DecorationSet:
    """A curated group of decorations that places itself by slot."""

    id: str
    name: str
    summary: str
    wishes: tuple = ()


def _wish(slot, *candidates, target=None):
    return Wish(slot, tuple(candidates), target)


_TITLES = "main section > h2"    # section titles: the ``heading`` slot without the page title and card titles

SETS = {
    "quiet": DecorationSet(
        id="quiet",
        name="Quiet",
        summary="Barely there: a faint texture, hairline rules and soft link underlines.",
        wishes=(
            _wish("page", "dot-grid-fade", "paper-grain"),
            _wish("section", "fade-rule", "hairline-double-rule"),
            _wish("table", "table-header-rule"),
            _wish("quote", "quote-mark"),
            _wish("link", "grow-underline", "squiggle-link"),
            _wish("footer", "fade-rule", "hairline-double-rule"),
        ),
    ),
    "editorial": DecorationSet(
        id="editorial",
        name="Editorial",
        summary="A printed-page finish: ruled headings, framed figures, quote marks and table rules.",
        wishes=(
            _wish("heading", "heading-rule", target=_TITLES),
            _wish("figure", "passe-partout", "double-frame"),
            _wish("quote", "quote-mark", "quote-rail"),
            _wish("table", "table-header-rule"),
            _wish("footer", "footer-ticks"),
        ),
    ),
    "joy": DecorationSet(
        id="joy",
        name="Joy",
        summary="Small delights: doodles, a celebration on the hero and playful hover moments.",
        wishes=(
            _wish("hero", "confetti-sprinkle", "bunting-flags", "streamer-curls"),
            _wish("heading", "star-doodles", "scribble-flourish", target=_TITLES),
            _wish("button", "hop-arrow", "swirl-arrow"),
            _wish("card", "houseplant-corner", "hedgehog-corner"),
            _wish("nav", "wink-dot-nav"),
        ),
    ),
}


def get_set(set_id):
    """Return a decoration set by id; a ValueError names the known ids."""
    if isinstance(set_id, str) and set_id in SETS:
        return SETS[set_id]
    raise ValueError(f"Unknown decoration set {set_id!r}. Known sets: {', '.join(SETS)}, or none.")


def list_sets():
    """Return every decoration set in listing order."""
    return list(SETS.values())


def normalize_set_id(value, *, field="decoration_set"):
    """Validate a set id from a flag or config. None or "" -> None, "none" -> "none"."""
    if value is None or value == "":
        return None
    if not isinstance(value, str):
        raise ValueError(f"{field} must be a decoration set id or none.")
    if value == NO_SET:
        return NO_SET
    try:
        return get_set(value).id
    except ValueError as error:
        raise ValueError(f"{field}: {error}") from error


def set_problems(sets=None):
    """Return every problem in the set definitions; an empty list means they are valid."""
    import template_themes as themes

    known = template_decorations.decorations()
    problems = []
    for item in (SETS if sets is None else sets).values():
        if not item.wishes:
            problems.append(f"{item.id}: a set needs at least one wish")
        for wish in item.wishes:
            where = f"{item.id}/{wish.slot}"
            if wish.slot not in themes.THEME_SLOTS:
                problems.append(f"{where}: {wish.slot!r} is not a slot; known: {', '.join(themes.THEME_SLOTS)}")
            elif wish.target is not None and (
                template_selectors.split_list(wish.target) is None
                or not themes.targets_may_overlap(wish.slot, wish.target)
            ):
                problems.append(f"{where}: the target {wish.target!r} must parse and select elements of the slot")
            if not wish.candidates:
                problems.append(f"{where}: a wish needs at least one candidate")
            if len(set(wish.candidates)) != len(wish.candidates):
                problems.append(f"{where}: a candidate is listed twice")
            for candidate in wish.candidates:
                if candidate not in known:
                    problems.append(f"{where}: unknown decoration {candidate!r}")
                elif wish.slot not in known[candidate].targets:
                    problems.append(
                        f"{where}: {candidate!r} does not suit the {wish.slot} slot "
                        f"(it suits {', '.join(known[candidate].targets)})"
                    )
    return problems


def _fits(candidate, slot, placed, claims, themes):
    """True when a candidate can go on a slot next to what is placed and what the theme's CSS styles."""
    here = (candidate, slot)
    needs = themes.placement_channels(candidate)
    standing = themes.has_headroom(candidate)
    for other, target in placed:
        shared = needs & themes.placement_channels(other)
        if any(themes.channel_overlap(channel, here, (other, target)) for channel in shared):
            return False
        if standing and themes.has_headroom(other) and themes.targets_may_nest(slot, target):
            return False
        # What stands above a masked or clipped target is cut off, and its room stays empty.
        cut_off = (themes.clips_target(other) if standing
                   else themes.clips_target(candidate) and themes.has_headroom(other))
        if cut_off and themes.targets_may_overlap(slot, target):
            return False
    # The theme's CSS claims plain channels on its own selectors, which may be the parts (thead cells, rows)
    # a qualified channel such as "background@header" paints. Compare base channels: conservative.
    return not any(
        template_decorations.base_channel(channel) in channels
        and themes.channel_overlap(channel, here, (None, selector))
        for channel in needs for selector, channels in claims
    )


def place_set(set_id, theme):
    """Return the ``(decoration_id, target)`` pairs a set adds to a theme, in wish order.

    The target is the wish's slot, or its narrowing selector when it has one. A delight (``family ==
    "delights"``) is made a single moment of the page: its target is ``first_of(selector)``, which matches
    only the first element in document order, so it never repeats on every heading or card. A set also adds
    at most one character-kind delight, counting the theme's own: a second one would crowd the page.

    ``theme`` is a ``Theme``; ``None`` means ``boring-default``. The result is
    deterministic, never repeats a decoration the theme already uses, never shares
    a channel on an element with the theme's decorations, earlier picks or CSS, and
    keeps the theme layer within ``LAYER_BUDGET``. A wish no candidate can satisfy
    is skipped.
    """
    import template_themes as themes

    item = get_set(set_id)
    if theme is None:
        theme = themes.THEMES[themes.DEFAULT_THEME]
    known = template_decorations.decorations()
    claims = themes.theme_claims(theme)
    placed = list(theme.decorations)
    present = {decoration_id for decoration_id, _ in placed}
    characters = sum(1 for decoration_id, _ in placed if decoration_id in known and known[decoration_id].kind == "character")
    size = themes.layer_bytes(theme, theme.decorations)
    picks = []
    for wish in item.wishes:
        for candidate in wish.candidates:
            decoration = known[candidate]
            if candidate in present or (decoration.kind == "character" and characters):
                continue
            target = wish.where
            if decoration.family == "delights":
                target = themes.first_of(themes.THEME_SLOTS.get(target, target))
            if not _fits(candidate, target, placed, claims, themes):
                continue
            cost = len(
                template_decorations.decoration_css(candidate, themes.target_selector(target, theme.id)).encode("utf-8")
            )
            if size + cost > themes.LAYER_BUDGET:
                continue
            picks.append((candidate, target))
            placed.append((candidate, target))
            characters += decoration.kind == "character"
            size += cost
            break
    return tuple(picks)
