# Draft for owner decision D6; not installed

This section is a draft. It is not in the installed skill guide. Do not install it until the owner decides D6 in `docs/decisions.md`.

## Offline pages and sites

Use the template system to make a self-contained HTML page, or a site of several pages. It needs no network and no build step.

1. Look at the choices first. Run `python <skill>/scripts/render_page.py --describe`. Add `--json` for the same list as compact JSON.
2. Render with a design theme. `--design-theme ID` alone gives the finished look, because the theme names its own decoration set and motion profile:

   `python <skill>/scripts/render_page.py "<brief>" --layout <template> --design-theme ID --output page.html`

3. Change only what you need:
   - `--decoration-set ID|none` replaces the theme's set, or turns it off.
   - `--motion-profile ID|none` replaces the theme's profile, or turns it off.
   - `render_site.py` takes the same flags, and `--describe` works there too.
4. Do not place decorations by hand. Sets place themselves, and the renderer checks for conflicts.
5. Motion is opt-in: themes default to `still`. If you add `--motion-profile calm`, `lively` or `playful`, check the page with reduced motion on, because those reveal sections on scroll and a full-page screenshot without scrolling shows lower sections faint.

The full references are in `docs/templates/*.md`. Start with `pages.md` and `sites.md`, then `themes.md`, `decoration-sets.md`, `materials.md` and `motion-profiles.md`.
