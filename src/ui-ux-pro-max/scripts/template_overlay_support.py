"""Native dialogs, local actions, and no-script fallback shared by overlay presets."""

from template_locale import language_tag, ui_copy
from template_preset_locale import PRESET_COPY, preset_ui_attributes
from template_preset_support import text


INTERACTION_OVERLAYS = (
    "overlay-confirm", "overlay-typed-confirm", "overlay-select", "overlay-multi-select",
    "overlay-vote", "overlay-rating", "overlay-feedback", "overlay-report-issue",
    "overlay-preferences", "overlay-date",
)
UTILITY_OVERLAYS = (
    "overlay-notice", "overlay-welcome", "overlay-shortcuts", "overlay-image-preview",
    "overlay-share", "overlay-code", "overlay-acknowledge", "overlay-download",
    "overlay-quick-actions", "overlay-detail-drawer",
)
NATIVE_OVERLAYS = frozenset((
    "overlay-notice", "overlay-welcome", "overlay-shortcuts", "overlay-image-preview",
    "overlay-download", "overlay-quick-actions", "overlay-detail-drawer",
))

OVERLAY_CSS = """
.template-overlay { min-inline-size: 0; }
.template-overlay-fallback > summary, .template-overlay-opener, .template-overlay-close, .template-overlay-cancel {
  box-sizing: border-box;
  min-inline-size: 44px;
  min-block-size: 44px;
  max-inline-size: 100%;
  padding: .6rem .85rem;
  border: 1px solid var(--color-border);
  border-radius: var(--ui-control-radius);
  background: var(--color-muted);
  color: var(--color-muted-foreground);
  font: inherit;
  text-align: start;
  overflow-wrap: anywhere;
  cursor: pointer;
}
.template-overlay-opener {
  background: var(--color-primary);
  color: var(--color-on-primary);
  font-weight: 700;
}
.template-overlay :focus-visible { outline: 3px solid var(--color-ring); outline-offset: 2px; }
.template-overlay-status:empty { margin: 0; }
.template-overlay-native-trigger, .template-overlay-native-close { display: none; }
@supports selector(:popover-open) {
  .template-overlay-native-trigger, .template-overlay-native-close { display: inline-block; }
  .template-overlay-native-panel > summary { display: none; }
}
:is(.template-overlay-dialog, .template-overlay-native-panel:popover-open) {
  box-sizing: border-box;
  inline-size: min(calc(100% - 2rem), 40rem);
  max-inline-size: none;
  max-block-size: calc(100% - 2rem);
  margin: auto;
  padding: 0;
  overflow: auto;
  overscroll-behavior: contain;
  border: 1px solid var(--color-border);
  border-radius: 1rem;
  background: var(--color-card);
  color: var(--color-card-foreground);
}
.template-overlay-dialog::backdrop { background: rgb(0 0 0 / .55); }
:is(.template-overlay-dialog, .template-overlay-native-panel:popover-open)[data-placement="drawer"] {
  inline-size: min(100%, 30rem);
  min-block-size: 100%;
  max-block-size: 100%;
  margin: 0;
  margin-inline-start: auto;
  border-radius: 0;
  border-start-start-radius: .85rem;
  border-end-start-radius: .85rem;
}
@media (max-width: 32rem) {
  :is(.template-overlay-dialog, .template-overlay-native-panel:popover-open)[data-placement="drawer"] {
    min-block-size: 0;
    max-block-size: calc(100% - 1rem);
    margin: auto 0 0;
    border-radius: .85rem .85rem 0 0;
  }
}
.template-overlay-header:not([hidden]) {
  inline-size: 100%;
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: .75rem;
  padding: clamp(.8rem, 3vw, 1.25rem);
  border-block-end: 1px solid var(--color-border);
}
.template-overlay-header h3 { min-inline-size: 0; margin: .4rem 0; overflow-wrap: anywhere; }
.template-overlay-body { min-inline-size: 0; padding: clamp(.8rem, 3vw, 1.25rem); }
.template-overlay-body img { display: block; max-inline-size: 100%; block-size: auto; }
.template-overlay-form fieldset { min-inline-size: 0; }
.template-overlay-form > fieldset { margin: 0; padding: 0; border: 0; }
.template-overlay-form > fieldset[disabled] { opacity: .7; }
.template-overlay-actions {
  display: flex;
  flex-wrap: wrap;
  gap: var(--ui-space-2);
  margin-block-start: var(--ui-space-3);
}
.template-overlay-submit {
  box-sizing: border-box;
  padding: .6rem .85rem;
  min-block-size: 44px;
  min-inline-size: 44px;
  max-inline-size: 100%;
  border: 1px solid transparent;
  border-radius: var(--ui-control-radius);
  color: var(--ui-action-text);
  background: var(--ui-action);
  font: inherit;
  font-weight: 700;
  overflow-wrap: anywhere;
  cursor: pointer;
}
.template-preset-overlay-typed-confirm .template-overlay-submit {
  background: var(--ui-danger);
  color: var(--ui-danger-text);
}
.template-overlay-submit:disabled {
  border-color: var(--ui-border);
  background: var(--ui-muted);
  color: var(--ui-muted-text);
  cursor: not-allowed;
}
"""

OVERLAY_SCRIPT = r"""
(() => {
  if (!window.HTMLDialogElement || typeof HTMLDialogElement.prototype.showModal !== "function") return;
  const openers = new Map();
  const navigating = new WeakSet();
  const nativePanels = new Map();
  const nativeTriggers = new WeakMap();

  function restoreFocus(trigger) {
    trigger.setAttribute("data-overlay-refocused", "");
    trigger.addEventListener("blur", () => trigger.removeAttribute("data-overlay-refocused"), {once: true});
    trigger.focus({preventScroll: true});
  }

  for (const container of document.querySelectorAll("[data-native-overlay]")) {
    const panel = container.querySelector("[popover]");
    if (typeof panel?.showPopover !== "function") continue;
    nativePanels.set(container.dataset.nativeOverlay, panel);
    panel.addEventListener("toggle", event => {
      if (event.newState !== "closed") return;
      const trigger = nativeTriggers.get(panel);
      nativeTriggers.delete(panel);
      if (!navigating.delete(panel) && trigger?.isConnected &&
          (document.activeElement === trigger || document.activeElement === document.body ||
           panel.contains(document.activeElement))) {
        restoreFocus(trigger);
      }
    });
  }

  for (const container of document.querySelectorAll("[data-template-overlay]")) {
    const fallback = container.querySelector(".template-overlay-fallback");
    const summary = fallback?.querySelector("summary");
    const body = fallback?.querySelector(".template-overlay-body");
    const header = fallback?.querySelector(".template-overlay-header");
    const close = header?.querySelector(".template-overlay-close");
    const owner = container.closest("section[data-preset]");
    if (!summary || !body || !close || !owner) continue;

    const opener = document.createElement("button");
    opener.type = "button";
    opener.className = "template-overlay-opener";
    opener.textContent = summary.textContent;
    if (summary.lang) opener.lang = summary.lang;
    opener.setAttribute("aria-haspopup", "dialog");

    const dialog = document.createElement("dialog");
    dialog.id = "template-overlay-panel-" + owner.id;
    opener.setAttribute("aria-controls", dialog.id);
    dialog.className = "template-overlay-dialog";
    dialog.dataset.placement = container.dataset.overlayPlacement;
    dialog.lang = container.lang;
    dialog.dir = container.dir;

    dialog.setAttribute("aria-labelledby", container.dataset.overlayTitle);
    header.hidden = false;
    dialog.append(header, body);
    fallback.replaceWith(opener, dialog);

    const typed = dialog.querySelector("[data-overlay-confirmation]")?.elements.namedItem("confirmation");
    const status = container.querySelector("[data-overlay-status]");
    let lastTrigger = opener;
    const open = trigger => {
      if (dialog.open) return;
      const feedback = dialog.querySelector("[data-feedback-confirmed]");
      if (feedback) {
        feedback.textContent = feedback.dataset.feedbackConfirmed;
        feedback.removeAttribute("data-feedback-confirmed");
        feedback.removeAttribute("aria-disabled");
        feedback.style.removeProperty("inline-size");
      }
      if (typed) {
        typed.value = "";
        typed.dispatchEvent(new Event("input"));
      }
      lastTrigger = trigger;
      trigger.focus({preventScroll: true});
      dialog.showModal();
      close.focus();
    };
    opener.addEventListener("click", () => open(opener));
    close.addEventListener("click", () => dialog.close());
    dialog.addEventListener("close", () => {
      if (!navigating.delete(dialog) && !dialog.open && lastTrigger.isConnected &&
          (document.activeElement === lastTrigger || document.activeElement === document.body ||
           dialog.contains(document.activeElement))) {
        restoreFocus(lastTrigger);
      }
    });
    openers.set(owner.id, open);

    for (const control of dialog.querySelectorAll("[data-overlay-enable]")) {
      control.disabled = false;
    }
    for (const group of dialog.querySelectorAll("[data-uipro-required-options]")) {
      const choices = Array.from(group.querySelectorAll('input[type="checkbox"]'));
      if (!choices.length) continue;
      const update = () => choices[0].setCustomValidity(
        choices.some(choice => choice.checked) ? "" : group.dataset.uiproRequiredOptions
      );
      for (const choice of choices) choice.addEventListener("change", update);
      update();
    }
    for (const form of dialog.querySelectorAll("[data-overlay-form]")) {
      const cancel = form.querySelector("[data-overlay-cancel]");
      cancel.hidden = false;
      cancel.addEventListener("click", () => dialog.close());
      const confirmation = form.elements.namedItem("confirmation");
      if (confirmation && "overlayConfirmation" in form.dataset) {
        const update = () => confirmation.setCustomValidity(
          confirmation.value === form.dataset.overlayConfirmation ? "" : container.dataset.overlayMismatch
        );
        confirmation.addEventListener("input", update);
        update();
      }
      form.addEventListener("submit", event => {
        event.preventDefault();
        const submit = form.querySelector(".template-overlay-submit");
        if (!dialog.open || submit.hasAttribute("data-feedback-confirmed") || !form.reportValidity()) return;
        const fields = Array.from(new FormData(form).entries());
        if (confirmation) {
          confirmation.value = "";
          confirmation.dispatchEvent(new Event("input"));
        }
        const selected = form.querySelector('[name="choice"]:checked');
        status.textContent = selected?.dataset.optionLabel
          ? selected.dataset.optionLabel + " — " + form.dataset.overlayResult
          : form.dataset.overlayResult;
        if (selected) {
          const results = owner.querySelector("[data-overlay-vote-results]");
          if (results) {
            for (const option of results.children) {
              option.toggleAttribute("data-vote-selected", option.dataset.voteValue === selected.value);
            }
            results.hidden = false;
          }
        }
        if (form.dataset.overlayEvent === "overlay-feedback") {
          submit.style.inlineSize = submit.getBoundingClientRect().width + "px";
          submit.dataset.feedbackConfirmed = submit.textContent;
          submit.setAttribute("aria-disabled", "true");
          submit.textContent = form.dataset.overlayResult;
        } else dialog.close();
        owner.dispatchEvent(new CustomEvent("uipro:overlay-action", {
          bubbles: true,
          detail: {overlay: form.dataset.overlayEvent, section: owner.id, fields},
        }));
      });
    }
    for (const button of dialog.querySelectorAll("[data-overlay-copy]")) {
      const source = button.parentElement.querySelector("[data-overlay-copy-source]");
      const message = button.parentElement.querySelector("[data-overlay-copy-status]");
      if (!source || !message) continue;
      const label = button.textContent;
      let reset;
      button.addEventListener("click", async () => {
        try {
          await navigator.clipboard.writeText(source.value);
          message.textContent = container.dataset.overlayCopied;
          button.textContent = container.dataset.overlayCopied;
          button.setAttribute("data-copy-succeeded", "");
          clearTimeout(reset);
          reset = setTimeout(() => {
            button.textContent = label;
            button.removeAttribute("data-copy-succeeded");
          }, 1400);
        } catch {
          source.focus();
          source.select();
          message.textContent = container.dataset.overlaySelect;
        }
      });
    }
  }

  document.addEventListener("click", event => {
    const link = event.target.closest?.("a[data-preset-action]");
    if (!link || event.defaultPrevented || event.button ||
        event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
    const href = link.getAttribute("href");
    if (!href?.startsWith("#")) return;
    const target = href.slice(1);
    const open = openers.get(target);
    const panel = nativePanels.get(target);
    const sourceDialog = link.closest("dialog.template-overlay-dialog[open]");
    const sourcePanel = link.closest(".template-overlay-native-panel[popover]");
    const sourcePopoverOpen = typeof sourcePanel?.hidePopover === "function" && sourcePanel.matches(":popover-open");
    if (open) {
      event.preventDefault();
      let trigger = link;
      if (sourcePopoverOpen) {
        trigger = nativeTriggers.get(sourcePanel) ?? sourcePanel.previousElementSibling;
        navigating.add(sourcePanel);
        sourcePanel.hidePopover();
        trigger.focus({preventScroll: true});
      }
      open(trigger);
      return;
    }
    if (sourceDialog) {
      navigating.add(sourceDialog);
      sourceDialog.close();
    }
    if (panel) {
      event.preventDefault();
      if (!panel.matches(":popover-open")) {
        const trigger = sourceDialog?.previousElementSibling ?? link;
        if (sourceDialog) trigger.focus({preventScroll: true});
        nativeTriggers.set(panel, trigger);
        panel.showPopover({source: trigger});
      }
    } else if (sourcePopoverOpen) {
      navigating.add(sourcePanel);
      sourcePanel.hidePopover();
    }
  });
})();
"""

_COPY = {
    **PRESET_COPY["overlay"],
    False: ("Close", "Enter the exact confirmation text.", "Copied.", "Text selected. Copy it with your keyboard.",
            "Enable JavaScript to submit this action on this page."),
    True: ("بستن", "متن تأیید را دقیق وارد کنید.", "کپی شد.", "متن انتخاب شد. می‌توانید آن را با کیبورد کپی کنید.",
           "برای ثبت این اقدام در صفحه، جاوااسکریپت را فعال کنید."),
}


_CANCEL = {
    "en": "Cancel", "fa": "لغو", "ar": "إلغاء", "he": "ביטול", "zh": "取消",
    "ja": "キャンセル", "hi": "रद्द करें", "de": "Abbrechen", "es": "Cancelar", "fr": "Annuler",
}


def overlay(*, section_id, rtl, title, trigger, body, placement="dialog", native=False, trigger_is_generated=True):
    """Use a declarative popover for passive content and an inline fallback for actions."""
    if placement not in ("dialog", "drawer", "popover") or (placement == "popover" and not native):
        raise ValueError("Overlay placement must be dialog, drawer, or a native popover.")
    close, mismatch, copied, select, _ = (text(value, "Overlay label") for value in ui_copy(rtl, _COPY))
    lang = language_tag(rtl)
    direction = "rtl" if rtl else "ltr"
    label_attributes = preset_ui_attributes(rtl)
    trigger_attributes = label_attributes if trigger_is_generated else ""
    trigger = text(trigger, "Overlay trigger")
    heading_id = f"overlay-title-{section_id}"
    panel_id = f"template-overlay-panel-{section_id}"
    close_controls = (
        f' popovertarget="{panel_id}" popovertargetaction="hide" autofocus' if native else ""
    )
    close_class = "template-overlay-close template-overlay-native-close" if native else "template-overlay-close"
    header_visibility = "" if native else " hidden"
    contents = (
        f'<header class="template-overlay-header"{header_visibility}>'
        f'<h3 id="{heading_id}" dir="auto">{text(title, "Overlay title")}</h3>'
        f'<button class="{close_class}" type="button"{close_controls}{label_attributes}>{close}</button></header>'
        f'<div class="template-overlay-body">{body}</div>'
    )
    if native:
        return (
            f'<div class="template-overlay" data-native-overlay="{section_id}" lang="{lang}" dir="{direction}">'
            f'<button class="template-overlay-opener template-overlay-native-trigger" type="button" aria-controls="{panel_id}" '
            f'popovertarget="{panel_id}" aria-haspopup="dialog"{trigger_attributes}>{trigger}</button>'
            f'<details class="template-overlay-fallback template-overlay-native-panel" '
            f'id="{panel_id}" data-placement="{placement}" popover open><summary{trigger_attributes}>{trigger}</summary>'
            f'<div role="dialog" aria-labelledby="{heading_id}">{contents}</div></details></div>'
        )
    return (
        f'<div class="template-overlay" data-template-overlay lang="{lang}" dir="{direction}" '
        f'data-overlay-title="{heading_id}" data-overlay-placement="{placement}" '
        f'data-overlay-close="{close}" data-overlay-mismatch="{mismatch}" '
        f'data-overlay-copied="{copied}" data-overlay-select="{select}">'
        f'<details class="template-overlay-fallback"><summary{trigger_attributes}>{trigger}</summary>'
        f'{contents}</details>'
        f'<p class="template-overlay-status" data-overlay-status role="status"{label_attributes}></p></div>'
    )


def overlay_form(*, fields, submit, result, event, rtl, confirmation=None, submit_is_generated=True):
    """Publish local form values only after optional exact confirmation."""
    submit = text(submit, "Overlay submit")
    result = text(result, "Overlay result")
    event = text(event, "Overlay event")
    expected = "" if confirmation is None else f' data-overlay-confirmation="{text(confirmation, "Confirmation")}"'
    label_attributes = preset_ui_attributes(rtl)
    submit_attributes = label_attributes if submit_is_generated else ""
    hint = text(ui_copy(rtl, _COPY)[4], "Overlay fallback")
    cancel = text(ui_copy(rtl, _CANCEL), "Overlay cancel")
    return (
        f'<form class="template-overlay-form" method="dialog" data-overlay-form data-overlay-event="{event}" '
        f'data-overlay-result="{result}"{expected}><fieldset disabled data-overlay-enable>{fields}'
        f'<div class="template-overlay-actions">'
        f'<button class="template-overlay-cancel" type="button" data-overlay-cancel hidden{label_attributes}>{cancel}</button>'
        f'<button class="template-overlay-submit" type="submit"{submit_attributes}>{submit}</button>'
        f'</div></fieldset><noscript><p{label_attributes}>{hint}</p></noscript></form>'
    )
