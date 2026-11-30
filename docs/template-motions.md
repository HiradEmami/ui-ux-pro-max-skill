# Template motion

> Evidence paths written as `out/...` are local-only. Git ignores `out/`, so they exist only in a checkout that still holds those files. See [the docs index](README.md).

Site exports include the shared motion CSS in `assets/interaction.css`.
Standalone pages embed the same styles. Interactive presets load their
scripts only when their markup is present. Reduced-motion mode keeps the
same state, focus, text, and actions and skips the animation. A custom site
layout uses its existing `layout.animation` setting. Set it to `true` to
enable motion inside that layout.

## Using the presets

Add a component to the page’s `presentation.presets` in `config.json` and
put its data at the matching key in `content.json`. The visual editor offers
starters for presets with useful sample data. Asset-dependent presets take
your own media.

```json
{
  "presets": [
    {"key": "bookmark", "preset": "saved-page"},
    {"key": "top", "preset": "back-to-top"},
    {"key": "status", "preset": "motion-feedback"}
  ]
}
```

```json
{
  "presets": {
    "bookmark": {"title": "Bookmark"},
    "top": {"title": "Page navigation", "floating": true},
    "status": {
      "title": "Delivery status",
      "activity_label": "Updating the delivery",
      "initial": "idle",
      "messages": {
        "loading": "Loading the delivery",
        "ready": "The delivery is ready",
        "error": "The delivery could not load",
        "export-ready": "The export is ready"
      },
      "retry_label": "Try again",
      "download_label": "Download the export"
    }
  }
}
```

- `layout.compact_panels` gives collapsible side panels a compact desktop
  rail. Ordinary navigation and the mobile disclosure keep their native controls.
- Commercial product rows accept `alternate_images` aligned with their
  primary `images`. `commerce-motions` adds product options, media, comparison,
  wishlist, and an editable cart with optional shipping and discount estimates.
  Product video accepts an HTTPS source or a project-local `video_url` such as
  `videos/intro.webm`. The local editor preview plays bundled WebM, MP4, and
  WAV assets. Each bundled video can be up to 2 MiB, with a 4 MiB per-page
  limit for all bundled video files.
  The checkout preview validates locally. Displayed order evidence comes
  from the author’s confirmation data.
- `form-controls` adds autocomplete, multiselect, conditional questions,
  date ranges, and upload feedback. Set `date-picker.calendar` to labels
  for the previous and next month, `appointment.selection_summary` to
  `true`, and `table.row_details` to notes aligned with body rows. Charts
  use optional `controls` for inspection, periods, and series.
- `before-after`, `audio-chapters`, `timeline`, `toast`, and
  `plan-comparison` are optional content presets. Audio takes an HTTPS
  source or a project-local PCM WAV of up to 2 MiB. Gallery viewing, help
  tips, tutorial completion, billing periods, and newsletter preferences
  use the respective preset’s data.
- `maintenance.recovery_deadline` takes an ISO timestamp with a timezone,
  such as `2080-05-02T16:30:20+02:00`. The timer shows the estimated time
  remaining. The page and its HTTP status are controlled by the host.

## Connecting real state

Use standard DOM events in your app or local script. File upload progress,
live metrics, dashboard refresh, feedback delivery, and other outside data
depend on the configured integration.

- Uploads listen for `uipro:transfer` on their file input. Send
  `{state: "progress", loaded, total}` while transferring, or use
  `waiting`, `complete`, `error`, or `cancelled` for its current state.
- Use the `dashboard-controls` preset to expose updates to metrics,
  thresholds, activity, and the refresh button. Its runtime handles
  `uipro:dashboard-updated` with `detail.metrics` entries containing `key`
  and `value` and `detail.activity` entries containing `key` and `text`.
  To wire the optional refresh button, send `uipro:dashboard-connect` on
  the dashboard component with a `detail.refresh` callback that resolves
  to that same data shape.
- Dispatch `uipro:feedback` on the configured `[data-motion-feedback]`
  element. Send `detail.state` matching a configured message and optional
  `detail.content` for visible text. Send the updated DOM element as
  `detail.item` for `first-item` or `restored`. For `export-ready`, pass
  the generated `Blob` as `detail.file` with its filename. If the app
  handles Retry, cancel the bubbling `uipro:retry` event and report the
  result through `uipro:feedback`. Otherwise Retry reloads the page.

```js
const status = document.querySelector("#template-section-status-feedback");
status.dispatchEvent(new CustomEvent("uipro:feedback", {
  detail: { state: "ready", content: "Three delivery items are ready." }
}));
```

## Coverage by item

### Navigation

| # | Behavior |
|---|---|
| 01 | Current-page underline appears in site navigation. Links keep normal document navigation. |
| 02 | Mobile menus enter at their associated edge and keep native dismiss and focus behavior. |
| 03 | Opt-in collapsible panels shrink to desktop icon rails, giving the content more room. |
| 04 | The current crumb gets a short emphasis. |
| 05 | The linked section heading gets a one-time emphasis as the fragment is reached. |
| 06 | A floating Back to top control appears after the first screen on long pages. The inline link also works on short pages and with scripts disabled. |
| 07 | The current page marker settles into place when the next document loads. |
| 08 | The label’s sun and moon follow the effective theme. |
| 09 | The bookmark fills when saved to the browser. |
| 10 | The editor and dashboard command menu move the selection marker with the actual keyboard highlight. |

### Storefront and product

| # | Behavior |
|---|---|
| 11 | A second product photo crossfades on hover or keyboard focus when supplied. |
| 12 | Product gallery thumbnail selection moves the frame and changes the displayed photo. |
| 13 | Add or remove a compared item to update the emphasized count. |
| 14 | Color selection updates the selected swatch and the corresponding image. |
| 15 | Size and variant selection update availability in place. |
| 16 | Activate a gallery image to open its enlarged view. |
| 17 | Activate the product poster to start using the supplied video player. |
| 18 | A variant’s availability label is emphasized when it changes. |
| 19 | The wishlist heart fills on save. |
| 20 | Applied filters display as removable chips alongside the live results count. |

### Cart and checkout

| # | Behavior |
|---|---|
| 21 | Add to cart confirms with a check and a button label. |
| 22 | The cart drawer enters from the cart side and preserves the return focus. |
| 23 | Newly added cart rows receive a short highlight. |
| 24 | Quantity changes update line subtotals and the estimated total. |
| 25 | Item removal exposes an Undo action and restores the item on request. |
| 26 | A matching authored promo code reveals its estimate in the cart. |
| 27 | Selecting a shipping option changes the estimate and arrival text. |
| 28 | The mobile summary expands from its trigger, with the total still in view. |
| 29 | The checkout marker advances after successful local validation. |
| 30 | Supplied order evidence displays with an order number and a one-time check. |

### Forms and scheduling

| # | Behavior |
|---|---|
| 31 | Field borders transition into clear focus states. |
| 32 | Inline validation calls out the real invalid field and error text. |
| 33 | Password visibility updates the control and text field together. |
| 34 | The autocomplete input opens its native suggestion list. |
| 35 | A selected option becomes a removable chip. |
| 36 | Conditional answers reveal the next field at the point of entry. |
| 37 | The optional inline calendar transitions by direction when the month changes. |
| 38 | A selected date interval is filled in the date-range calendar. |
| 39 | The selected appointment time updates its summary. |
| 40 | File progress switches from waiting to measured progress when a transfer reports bytes. |

### Dashboards and data

| # | Behavior |
|---|---|
| 41 | Updated live metric values get a short emphasis. |
| 42 | Changing chart periods resizes bars with the labels anchored. |
| 43 | Selecting a chart point emphasizes it and exposes its value. |
| 44 | The active legend selection fades or restores a series. |
| 45 | Threshold changes update the indicator and a readable status. |
| 46 | The table sort arrow follows the active order as rows update. |
| 47 | Optional row details expand immediately beneath the applicable row. |
| 48 | New activity entries are highlighted once. |
| 49 | Pinning moves the actual metric into the pinned group. |
| 50 | The refresh indicator tracks the duration of a host-provided refresh. |

### Reports and documentation

| # | Behavior |
|---|---|
| 51 | The active catalog chapter is marked in the contents. |
| 52 | Sequential book navigation uses short directional motion. |
| 53 | Document reading progress updates as the reader scrolls. |
| 54 | Optional footnotes open next to the source text. |
| 55 | A linked evidence block is emphasized when reached. |
| 56 | A range control moves the divider across two versions of a figure. |
| 57 | Opening a timeline event emphasizes its marker. |
| 58 | The code overlay confirms a successful clipboard copy. |
| 59 | Keyboard and pointer tab changes move the selected indicator. |
| 60 | The book print action reports preparation while handing off to the browser. |

### Overlays and feedback

| # | Behavior |
|---|---|
| 61 | The confirmation dialog and backdrop enter together. |
| 62 | Dismissal returns visible focus to the invoking control. |
| 63 | Record details enter in a drawer and keep their record title visible. |
| 64 | The popover opens relative to its invoking control. |
| 65 | The toast enters and leaves the notification area. |
| 66 | Vote results highlight the selected option alongside the supplied counts. |
| 67 | The selected stars fill as a group and remain keyboard-operable. |
| 68 | Feedback acknowledges the configured submit action in place. |
| 69 | Successful share-link copying switches the button to its success state. |
| 70 | Quick actions give press feedback and proceed to their configured destinations. |

### Galleries, guides, and content

| # | Behavior |
|---|---|
| 71 | Previous and next slideshow controls move in their respective directions. |
| 72 | Viewer changes crossfade the gallery photo and caption together. |
| 73 | The audio chapter marker tracks real playback and seeks. |
| 74 | The FAQ chevron follows its native disclosure state. |
| 75 | Completing a tutorial step shows a check beside the selected step. |
| 76 | Billing-period changes keep prices in a stable display area. |
| 77 | The plan comparator highlights the selected table column. |
| 78 | A glossary disclosure opens at the term being explained. |
| 79 | Optional contextual help opens next to its control. |
| 80 | Newsletter customization opens the authored preference inputs. |

### Loading, errors, and recovery

| # | Behavior |
|---|---|
| 81 | The status preset reserves space for a loading placeholder and reveals the real content. |
| 82 | Refresh shows a cue while leaving the current content readable. |
| 83 | The first real item can be emphasized at the empty-state location. |
| 84 | Retry updates the status when the host handles the action, or reloads the current page. |
| 85 | Undo can emphasize the real restored item at its current location. |
| 86 | The optional network banner updates on browser connection changes. |
| 87 | The timed notice pauses on focus and accepts an explicit pause. |
| 88 | A ready export offers the generated file as a download. |
| 89 | A maintenance deadline counts down in a reserved numeric area. |
| 90 | Saving and saved share a status region. The editor uses its actual save state. |

### Visual editor and annotation

| # | Behavior |
|---|---|
| 91 | Inspect mode follows the hovered or keyboard-focused target. |
| 92 | Selecting a target leaves a persistent outline. |
| 93 | A saved note is marked on the selected element for that page and revision. |
| 94 | The actual canvas width changes for the desktop and mobile previews. |
| 95 | The inspector separator shows the current width during pointer or keyboard resizing. |
| 96 | A drop marker with directional spacing previews the insertion point. |
| 97 | Keyboard reorder retains focus and announces the resulting position. |
| 98 | A temporary text-color preview updates the selected element and its swatch together. |
| 99 | The compare divider reveals live read-only previews of the active and draft output. |
| 100 | The active version marker responds after the local activation succeeds. |

## Local verification

- Open the motion workshop (`out/motion-showcase/site-release/pages/workshop/index.html`) for navigation, disclosure, bookmark, and status examples. The Edge run exercised the workspace and local editor with standard motion and reduced motion, and the native controls with scripts disabled. Browser results (`out/motion-showcase/browser-results.txt`)
- The storefront demo (`out/motion-commerce/site-final-e6d70ebb/index.html`) was checked with pointer and keyboard controls, offline video, and cart flows in English and Persian RTL. Commerce evidence (`out/motion-commerce/browser-evidence.json`)
- The forms and dashboard demo (`out/template-motion-forms/verified/pages/forms/index.html`) was checked on desktop and in a 390-pixel Persian RTL, dark, reduced-motion viewport. Forms and data evidence (`out/template-motion-forms/browser-results.json`)
- The reports and content demo (`out/motion-content-verification/site-release/index.html`) was checked on a 390-pixel viewport with standard motion, reduced motion, and JavaScript disabled. The delivery catalog produced four A4 pages. Bundled WebM and WAV also played in the sandboxed local editor. Content evidence (`out/motion-content-verification/result.json`) · Editor media evidence (`out/motion-showcase/host-media.txt`)
- The full renderer suite passed 494 tests. One was skipped because the Windows process could not create symlinks. The CLI and installed-skill assets passed the mirror check. Final regression log (`out/motion-showcase/full-suite-final.txt`)
