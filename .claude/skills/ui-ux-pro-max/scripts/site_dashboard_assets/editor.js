"use strict";

const COPY = {
  skip: ["Skip to editor", "رفتن به ویرایشگر"],
  dashboard: ["Dashboard", "داشبورد"],
  title: ["Visual editor", "ویرایشگر دیداری"],
  language: ["Editor language", "زبان ویرایشگر"],
  commands: ["Commands", "فرمان‌ها"],
  commandComponent: ["Component preset", "پریست جزء"],
  loading: ["Loading the project…", "در حال بارگیری پروژه…"],
  noProject: ["Open a project from the dashboard to use the editor.", "برای استفاده از ویرایشگر، یک پروژه را از داشبورد باز کنید."],
  loadError: ["The project preview could not load.", "پیش‌نمایش پروژه بارگیری نشد."],
  canvas: ["Page preview", "پیش‌نمایش صفحه"],
  active: ["Active version", "نسخهٔ فعال"],
  working: ["Working preview", "پیش‌نمایش تغییرات"],
  before: ["Before", "نسخهٔ قبل"],
  draft: ["Draft", "پیش‌نویس"],
  compare: ["Preview version", "نسخهٔ پیش‌نمایش"],
  compareRevisions: ["Compare revisions", "مقایسهٔ نسخه‌ها"],
  compareDivider: ["Reveal the draft", "نمایش پیش‌نویس"],
  previewInk: ["Preview text color", "پیش‌نمایش رنگ متن"],
  previewInkHint: ["This preview color is temporary.", "رنگ پیش‌نمایش موقت است."],
  moved: ["Moved to position {position} of {total}.", "به جایگاه {position} از {total} منتقل شد."],
  page: ["Page", "صفحه"],
  index: ["Site index", "فهرست سایت"],
  modeControls: ["Interaction mode", "حالت کار با صفحه"],
  select: ["Select", "انتخاب"],
  browse: ["Browse", "مرور"],
  widthControls: ["Preview width", "عرض پیش‌نمایش"],
  desktop: ["Desktop", "دسکتاپ"],
  mobile: ["Mobile", "موبایل"],
  frameTitle: ["Interactive project preview", "پیش‌نمایش تعاملی پروژه"],
  selectHint: ["Select an element to edit or annotate it.", "برای ویرایش یا نوشتن یادداشت، یک عنصر را انتخاب کنید."],
  browseHint: ["Follow links and try the page in Browse mode.", "در حالت مرور، پیوندها و تعامل‌های صفحه فعال‌اند."],
  openPage: ["Open page", "باز کردن صفحه"],
  inspector: ["Inspector", "بازرس صفحه"],
  resizeHelp: ["Use Left and Right Arrow to resize, or Home and End for the limits.", "برای تغییر اندازه از کلیدهای جهت‌دار چپ و راست و برای رسیدن به حداقل و حداکثر از Home و End استفاده کنید."],
  pixels: ["pixels", "پیکسل"],
  annotation: ["Annotation", "یادداشت"],
  chooseElement: ["Page element", "عنصر صفحه"],
  noSelection: ["Choose an element", "انتخاب عنصر"],
  pickHint: ["Click an element on the page or choose one above.", "روی یکی از عناصر صفحه کلیک کنید یا آن را از فهرست انتخاب کنید."],
  writeNote: ["Write a note", "نوشتن یادداشت"],
  noteText: ["What should change?", "چه چیزی تغییر کند؟"],
  saveNote: ["Save note locally", "ذخیرهٔ محلی یادداشت"],
  copyNote: ["Copy for agent", "کپی برای دستیار"],
  chatgptNote: ["Open in Annotate", "باز کردن در Annotate"],
  notes: ["Saved notes", "یادداشت‌های ذخیره‌شده"],
  saved: ["Note saved in this browser.", "یادداشت در همین مرورگر ذخیره شد."],
  savedForSession: ["Note saved for this session.", "یادداشت برای همین نشست ذخیره شد."],
  copied: ["Instruction copied.", "دستور کپی شد."],
  selectCopy: ["Select and copy the instruction below.", "دستور زیر را انتخاب و کپی کنید."],
  annotationOpened: ["Review your note in Annotate before sending it.", "پیش از ارسال، یادداشت را در Annotate بررسی کنید."],
  annotationUnavailable: ["Annotate did not open. You can still copy the instruction.", "Annotate باز نشد. می‌توانید دستور را کپی کنید."],
  sourceField: ["Source field", "فیلد منبع"],
  chooseField: ["Choose the source field", "انتخاب فیلد منبع"],
  disambiguate: ["This text appears in more than one source field. Choose the intended field.", "این متن در چند فیلد منبع آمده است. فیلد مورد نظر را انتخاب کنید."],
  applyLinked: ["Apply to all linked pages", "همهٔ صفحه‌های مرتبط"],
  sharedPage: ["Only this page changes in the draft.", "در پیش‌نویس، فقط همین صفحه تغییر می‌کند."],
  sharedAll: ["Review the linked pages in the draft. Activating it replaces their page-specific values with the shared text.", "صفحه‌های مرتبط را در پیش‌نویس مرور کنید. با فعال‌سازی، مقدار اختصاصی آن‌ها با این متن مشترک جایگزین می‌شود."],
  elementText: ["Element text", "متن عنصر"],
  stageText: ["Stage text", "آماده‌سازی متن"],
  noField: ["This element has no editable text field in this page’s source data.", "این عنصر در دادهٔ منبع این صفحه فیلد متنی قابل ویرایش ندارد."],
  componentWidth: ["Component width", "عرض جزء"],
  full: ["Full", "تمام‌عرض"],
  half: ["Half", "نیم‌عرض"],
  third: ["Third", "یک‌سوم عرض"],
  stageWidth: ["Stage width", "آماده‌سازی عرض"],
  draftReadOnly: ["Switch to Before to stage another change.", "برای آماده‌سازی تغییر بعدی، نسخهٔ قبل را باز کنید."],
  components: ["Components", "اجزا"],
  emptyComponents: ["No optional components on this page.", "این صفحه جزء افزودنی ندارد."],
  indexComponents: ["Choose a content page to edit its components.", "برای ویرایش اجزا، یک صفحهٔ محتوا را انتخاب کنید."],
  componentKind: ["Add a component", "افزودن جزء"],
  chooseComponent: ["Choose a component", "انتخاب جزء"],
  componentContent: ["Component data", "دادهٔ جزء"],
  componentJson: ["Content JSON", "محتوای JSON"],
  componentRequired: ["Provide the content JSON to add this component.", "برای افزودن این جزء، محتوای JSON را وارد کنید."],
  invalidJson: ["Enter a valid JSON object for the component’s content.", "برای محتوای جزء، یک شیء JSON معتبر وارد کنید."],
  stageAdd: ["Stage component", "آماده‌سازی جزء"],
  up: ["Up", "بالا"],
  down: ["Down", "پایین"],
  remove: ["Remove", "حذف"],
  editLoadError: ["Editing data could not load. Browsing and annotations are still available.", "دادهٔ ویرایش بارگیری نشد. مرور و یادداشت همچنان در دسترس‌اند."],
  writeError: ["The local dashboard could not be reached. Try the action again.", "ارتباط با داشبورد محلی برقرار نشد. دوباره اقدام را امتحان کنید."],
  buildDraft: ["Build draft", "ساخت پیش‌نویس"],
  buildingDraft: ["Building the draft…", "در حال ساخت پیش‌نویس…"],
  reviewDraft: ["Review draft", "بازبینی پیش‌نویس"],
  reviewReady: ["Review the draft before activating it.", "پیش از فعال‌سازی، پیش‌نویس را بررسی کنید."],
  apply: ["Activate locally", "فعال‌کردن محلی"],
  applying: ["Activating the draft locally…", "در حال فعال‌کردن محلی پیش‌نویس…"],
  applied: ["The draft is now the active local version.", "پیش‌نویس اکنون نسخهٔ فعال محلی است."],
  discard: ["Discard changes", "کنار گذاشتن تغییرات"],
  discardConfirm: ["Discard staged changes and return to the active version?", "تغییرات آماده‌شده کنار گذاشته شوند و نسخهٔ فعال باز شود؟"],
  restore: ["Restore previous version", "بازگرداندن نسخهٔ قبلی"],
  restoreConfirm: ["Restore the previous active version?", "نسخهٔ فعال قبلی بازگردانده شود؟"],
  restoreWithWork: ["Discard staged changes and restore the previous active version?", "تغییرات آماده‌شده کنار گذاشته شوند و نسخهٔ فعال قبلی بازگردانده شود؟"],
  restoring: ["Restoring the previous version…", "در حال بازگرداندن نسخهٔ قبلی…"],
  restored: ["The previous version is active.", "نسخهٔ قبلی فعال شد."],
  staged: ["staged", "تغییر آماده"],
  batchLimit: ["Build and activate a draft before staging more changes.", "پیش از آماده‌سازی تغییرات بیشتر، پیش‌نویس را بسازید و فعال کنید."]
};

const PRESET_NAMES_FA = {
  about: "معرفی", contact: "تماس", appointment: "نوبت", table: "جدول", image: "تصویر",
  slideshow: "اسلایدها", gallery: "گالری", faq: "پرسش‌های متداول", pricing: "قیمت‌گذاری",
  testimonials: "نظر مشتریان", tabs: "زبانه‌ها", cta: "دعوت به اقدام", newsletter: "خبرنامه",
  steps: "مراحل", help: "راهنما", "back-to-top": "بازگشت به بالا", timer: "زمان‌سنج",
  "date-picker": "انتخاب تاریخ", collapsible: "بخش بازشو", "empty-state": "وضعیت خالی",
  "error-state": "وضعیت خطا", breadcrumb: "مسیر صفحه", pagination: "صفحه‌بندی",
  "overlay-confirm": "تأیید", "overlay-typed-confirm": "تأیید با نوشتن عبارت",
  "overlay-select": "انتخاب یک گزینه", "overlay-multi-select": "انتخاب چند گزینه",
  "overlay-vote": "رأی‌گیری", "overlay-rating": "امتیازدهی", "overlay-feedback": "بازخورد",
  "overlay-report-issue": "گزارش مشکل", "overlay-preferences": "ترجیحات",
  "overlay-date": "پنجرهٔ انتخاب تاریخ", "overlay-notice": "اطلاعیه", "overlay-welcome": "خوشامدگویی",
  "overlay-shortcuts": "میان‌برها", "overlay-image-preview": "پیش‌نمایش تصویر",
  "overlay-share": "اشتراک‌گذاری", "overlay-code": "نمونه‌کد",
  "overlay-acknowledge": "تأیید مطالعه", "overlay-download": "دریافت فایل",
  "overlay-quick-actions": "اقدام‌های سریع", "overlay-detail-drawer": "پنل جزئیات"
};

const params = new URLSearchParams(location.search);
const frame = document.getElementById("editor-frame");
const state = {
  language: "en",
  project: null,
  pages: [],
  page: null,
  framePath: null,
  nonce: null,
  mode: "select",
  mobile: false,
  targets: new Map(),
  selected: null,
  notes: new Map(),
  drafts: new Map(),
  token: null,
  data: new Map(),
  scalarChanges: new Map(),
  bindings: new Map(),
  operations: [],
  selectedField: null,
  selectedComponent: null,
  draft: null,
  view: "active",
  busy: false,
  dragging: null,
  notice: "loading"
};
const byId = id => document.getElementById(id);
const text = key => COPY[key][state.language === "fa" ? 1 : 0];
const noteStorage = () => "uipro.editor.notes." + state.project.id;
const hasNativeAnnotate = () => typeof document.oai?.annotation?.request === "function";
const widths = new Set(["full", "half", "third"]);
const pagesUrl = () => "/api/projects/" + encodeURIComponent(state.project.id);
const activeData = () => state.data.get(state.page?.slug);
const currentVersion = () => state.view === "draft" ? state.draft.candidate_revision : state.project.version;
const changeCount = () => state.scalarChanges.size + state.operations.length;
const fieldKey = field => JSON.stringify([field.document, field.path]);
const editable = () => !state.busy && state.view === "active" && Boolean(activeData());
const temporaryNotices = new Set(["saved", "applied", "restored"]);
let noticeTimer;

function readStorage(key) {
  try {
    return localStorage.getItem(key);
  } catch {
    return null;
  }
}

function writeStorage(key, value) {
  try {
    localStorage.setItem(key, value);
    return true;
  } catch {
    return false;
  }
}

function setupPanelResize() {
  const workspace = byId("editor-workspace");
  const splitter = byId("editor-splitter");
  const storageKey = "uipro.editor.inspector-width";
  const storedWidth = Number(readStorage(storageKey));
  const minimum = 256;
  const preferredMaximum = 640;
  const minimumPreview = 448;
  let preferredWidth = Number.isFinite(storedWidth) && storedWidth > 0 ? storedWidth : 336;
  let currentWidth = preferredWidth;
  let drag = null;

  function renderWidth(requested = drag?.width ?? preferredWidth) {
    const handleWidth = splitter.offsetWidth;
    if (!handleWidth) return currentWidth;
    const maximum = Math.max(minimum, Math.min(preferredMaximum, workspace.clientWidth - handleWidth - minimumPreview));
    currentWidth = Math.min(maximum, Math.max(minimum, Math.round(requested)));
    workspace.style.setProperty("--inspector-width", `${currentWidth}px`);
    splitter.setAttribute("aria-valuemin", minimum);
    splitter.setAttribute("aria-valuemax", maximum);
    splitter.setAttribute("aria-valuenow", currentWidth);
    const measured = `${currentWidth.toLocaleString(state.language)} ${text("pixels")}`;
    splitter.setAttribute("aria-valuetext", measured);
    byId("inspector-size").textContent = measured;
    return currentWidth;
  }

  function rememberWidth(width) {
    preferredWidth = width;
    writeStorage(storageKey, String(width));
  }

  const widthDirection = () => document.documentElement.dir === "rtl" ? 1 : -1;
  splitter.addEventListener("keydown", event => {
    if (drag || event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
    const targets = {
      ArrowLeft: currentWidth - widthDirection() * 16,
      ArrowRight: currentWidth + widthDirection() * 16,
      Home: minimum,
      End: preferredMaximum
    };
    if (!Object.hasOwn(targets, event.key)) return;
    event.preventDefault();
    const previous = currentWidth;
    const width = renderWidth(targets[event.key]);
    if (width !== previous) rememberWidth(width);
  });
  splitter.addEventListener("pointerdown", event => {
    if (drag || !event.isPrimary || event.button !== 0) return;
    event.preventDefault();
    splitter.focus({preventScroll: true});
    splitter.setPointerCapture(event.pointerId);
    drag = {id: event.pointerId, x: event.clientX, initial: currentWidth, width: currentWidth, direction: widthDirection()};
    workspace.setAttribute("data-panel-resizing", "");
  });
  splitter.addEventListener("pointermove", event => {
    if (event.pointerId !== drag?.id) return;
    drag.width = renderWidth(drag.initial + (event.clientX - drag.x) * drag.direction);
  });
  function endDrag(event) {
    if (event.pointerId !== drag?.id) return;
    const {width, initial} = drag;
    drag = null;
    workspace.removeAttribute("data-panel-resizing");
    if (width !== initial) rememberWidth(width);
    renderWidth();
  }
  for (const event of ["pointerup", "pointercancel", "lostpointercapture"]) {
    splitter.addEventListener(event, endDrag);
  }
  new ResizeObserver(() => renderWidth()).observe(workspace);
  return () => renderWidth();
}

function choice(value, label) {
  const element = document.createElement("option");
  element.value = value;
  element.textContent = label;
  return element;
}

function notice(key) {
  if (key !== state.notice) {
    clearTimeout(noticeTimer);
    if (temporaryNotices.has(key)) noticeTimer = setTimeout(() => notice(""), 5000);
  }
  state.notice = key;
  const node = byId("editor-notice");
  node.textContent = key ? text(key) : "";
  node.hidden = !key;
  node.dataset.feedbackState = temporaryNotices.has(key) || key === "savedForSession" ? "saved" : "";
}

function showError(message) {
  const node = byId("editor-error");
  node.textContent = message;
  node.hidden = !message;
  if (message) node.focus();
}

function setLocale(language) {
  state.language = language === "fa" ? "fa" : "en";
  document.documentElement.lang = state.language;
  document.documentElement.dir = state.language === "fa" ? "rtl" : "ltr";
  byId("editor-language").value = state.language;
  document.title = text("title") + " | UI/UX Pro Max";
  for (const node of document.querySelectorAll("[data-copy]")) node.textContent = text(node.dataset.copy);
  for (const node of document.querySelectorAll("[data-aria]")) node.setAttribute("aria-label", text(node.dataset.aria));
  frame.title = text("frameTitle");
  notice(state.notice);
  renderPageOptions();
  renderTargetPicker();
  renderEditing();
  refreshPanelLayout();
  updateControls();
}

function previewEntry(slug, title, value) {
  const url = new URL(value, location.origin);
  const base = "/preview/" + encodeURIComponent(state.project.id) + "/" + encodeURIComponent(state.project.version) + "/";
  const expected = slug ? base + "pages/" + encodeURIComponent(slug) + "/index.html" : base + "index.html";
  if (url.origin !== location.origin || url.pathname !== expected || url.search || url.hash) throw new Error(text("loadError"));
  return {slug, title, preview: url.pathname};
}

function renderPageOptions() {
  const picker = byId("editor-page");
  picker.replaceChildren(...state.pages.map(page => choice(page.slug, page.slug ? page.title : text("index"))));
  if (state.page) picker.value = state.page.slug;
}

function renderPageLink() {
  byId("browser-path").textContent = state.page.slug ? "/pages/" + state.page.slug + "/" : "/";
  byId("open-page").href = currentPreview(state.page);
  byId("editor-page").value = state.page.slug;
}

function updateEditorAddress() {
  const url = new URL(location.href);
  url.searchParams.set("page", state.page.slug);
  history.replaceState(null, "", url);
}

function setPage(page) {
  state.page = page;
  state.framePath = null;
  state.nonce = null;
  state.targets.clear();
  changeSelection(null);
  state.selectedComponent = null;
  renderPageLink();
  renderTargetPicker();
  renderSavedNotes();
  renderEditing();
  updateEditorAddress();
  frame.src = currentInspect(page);
  loadEditingData(page);
}

function draftPreview(page) {
  const route = state.draft.preview_url;
  return page.slug ? route.slice(0, -"index.html".length) + "pages/" + encodeURIComponent(page.slug) + "/index.html" : route;
}

function currentPreview(page) {
  return state.view === "active" ? page.preview : draftPreview(page);
}

function currentInspect(page) {
  return "/inspect/" + currentPreview(page).slice("/preview/".length);
}

async function requestJson(path, body) {
  const settings = body === undefined ? {} : {
    method: "POST",
    headers: {"Content-Type": "application/json", "X-Uipro-Token": state.token},
    body: JSON.stringify(body)
  };
  const response = await fetch(path, settings);
  const result = await response.json();
  if (!response.ok) throw new Error(result.error || text("loadError"));
  return result;
}

async function loadEditingData(page) {
  if (!page.slug || state.data.has(page.slug)) return;
  const version = state.project.version;
  const query = new URLSearchParams({version, page: page.slug});
  try {
    const result = await requestJson(pagesUrl() + "/visual?" + query);
    if (state.project.version !== version) return;
    state.data.set(page.slug, result);
    if (page === state.page) {
      renderEditing();
      connectFrame();
    }
  } catch {
    if (page === state.page && state.project.version === version) notice("editLoadError");
  }
}

function targetFromMessage(value) {
  if (!value || typeof value.id !== "string" || !value.id || value.id.length > 180 ||
      typeof value.label !== "string" || typeof value.kind !== "string") return null;
  return {
    id: value.id,
    label: value.label.slice(0, 180),
    kind: value.kind.slice(0, 32),
    tag: typeof value.tag === "string" ? value.tag.slice(0, 24) : "",
    text: typeof value.text === "string" ? value.text.slice(0, 500) : "",
    preset_key: typeof value.preset_key === "string" ? value.preset_key.slice(0, 128) : "",
    adjustable: value.adjustable === true
  };
}

function sendToFrame(type, values = {}) {
  if (state.nonce) frame.contentWindow?.postMessage({type, nonce: state.nonce, ...values}, "*");
}

function connectFrame() {
  sendToFrame("uipro:connect", {mode: state.mode, editable: editable()});
}

function beginFrameSession() {
  if (!state.page) return;
  state.framePath = null;
  state.nonce = Array.from(crypto.getRandomValues(new Uint8Array(16)), number => number.toString(16).padStart(2, "0")).join("");
  connectFrame();
  updateControls();
}

function renderTargetPicker() {
  const picker = byId("element-picker");
  picker.replaceChildren(
    choice("", text("noSelection")),
    ...[...state.targets.values()].map(target => choice(target.id, target.label))
  );
  picker.value = state.selected?.id || "";
  updateControls();
}

function receiveFrameMessage(event) {
  if (event.source !== frame.contentWindow || event.origin !== "null" || !state.nonce) return;
  const data = event.data;
  if (!data || data.nonce !== state.nonce) return;
  if (data.type === "uipro:ready") {
    const page = state.pages.find(item => currentInspect(item) === data.path);
    if (!page || !Array.isArray(data.targets)) return;
    state.framePath = data.path;
    if (page !== state.page) {
      state.page = page;
      changeSelection(null);
      state.selectedComponent = null;
      renderPageLink();
      renderSavedNotes();
      renderEditing();
      updateEditorAddress();
      loadEditingData(page);
    }
    state.targets = new Map(data.targets.slice(0, 160).map(targetFromMessage).filter(Boolean).map(target => [target.id, target]));
    if (state.selected && !state.targets.has(state.selected.id)) state.targets.set(state.selected.id, state.selected);
    renderTargetPicker();
    replayWorkingPreview();
    updateAnnotationPin();
  } else if (data.type === "uipro:select" && state.mode === "select" && state.framePath === currentInspect(state.page)) {
    if (data.target === null) changeSelection(null);
    else {
      const target = state.targets.get(data.target?.id) || targetFromMessage(data.target);
      if (target) {
        if (!state.targets.has(target.id)) {
          if (state.targets.size >= 192) {
            const added = [...state.targets.keys()][160];
            state.targets.delete(added);
          }
          state.targets.set(target.id, target);
          renderTargetPicker();
        }
        changeSelection(target);
      }
    }
  } else if (data.type === "uipro:reorder" && state.mode === "select" && state.framePath === currentInspect(state.page)) {
    stageReorder(data.key, data.before, true);
  } else if (data.type === "uipro:style-color" && state.mode === "select" && data.id === state.selected?.id &&
      typeof data.color === "string" && /^#[a-f0-9]{6}$/i.test(data.color)) {
    byId("preview-ink").value = data.color;
    byId("preview-color").hidden = false;
  }
}

function setMode(mode) {
  if (mode === state.mode) return;
  state.mode = mode;
  byId("preview-color").hidden = true;
  if (mode === "select" && state.framePath !== currentInspect(state.page)) {
    frame.src = currentInspect(state.page);
  } else {
    connectFrame();
    if (mode === "select" && state.selected) sendToFrame("uipro:highlight", {id: state.selected.id});
  }
  if (mode === "select" && state.selected) sendToFrame("uipro:style-request", {id: state.selected.id});
  updateControls();
}

function updateComparison() {
  const compare = byId("revision-compare");
  const available = Boolean(state.draft && state.page);
  compare.hidden = !available;
  if (!available) compare.open = false;
  const before = byId("revision-before");
  const after = byId("revision-after");
  if (available && compare.open) {
    const draft = draftPreview(state.page);
    if (before.getAttribute("src") !== state.page.preview) before.src = state.page.preview;
    if (after.getAttribute("src") !== draft) after.src = draft;
  } else {
    if (before.hasAttribute("src")) before.removeAttribute("src");
    if (after.hasAttribute("src")) after.removeAttribute("src");
  }
}

function updateControls() {
  byId("editor-commands").disabled = !state.project || Boolean(state.busy);
  byId("select-mode").setAttribute("aria-pressed", String(state.mode === "select"));
  byId("browse-mode").setAttribute("aria-pressed", String(state.mode === "browse"));
  byId("desktop-width").setAttribute("aria-pressed", String(!state.mobile));
  byId("mobile-width").setAttribute("aria-pressed", String(state.mobile));
  byId("frame-stage").dataset.width = state.mobile ? "mobile" : "desktop";
  byId("mode-hint").textContent = text(state.mode === "select" ? "selectHint" : "browseHint");
  byId("element-picker").disabled = state.mode !== "select" || !state.framePath || state.targets.size === 0;
  byId("chatgpt-note").hidden = !hasNativeAnnotate();
  const empty = !state.selected || !byId("note-text").value.trim();
  for (const id of ["save-note", "copy-note", "chatgpt-note"]) byId(id).disabled = empty || Boolean(state.busy);
  const count = changeCount();
  byId("work-count").hidden = count === 0;
  byId("work-count").textContent = new Intl.NumberFormat(state.language).format(count) + " " + text("staged");
  byId("build-draft").disabled = !count || state.busy || Boolean(state.draft);
  byId("build-draft").textContent = text(state.busy === "buildingDraft" ? "buildingDraft" : "buildDraft");
  byId("compare-controls").hidden = !state.draft;
  updateComparison();
  byId("show-active").setAttribute("aria-pressed", String(state.view === "active"));
  byId("show-draft").setAttribute("aria-pressed", String(state.view === "draft"));
  byId("view-state").textContent = text(state.view === "draft" ? "draft" : count && !state.draft ? "working" : "active");
  byId("draft-summary").hidden = !state.draft;
  byId("activate-draft").disabled = Boolean(state.busy);
  byId("discard-changes").hidden = !count;
  byId("discard-changes").disabled = Boolean(state.busy);
  byId("rollback-version").hidden = !state.project?.previous_revision;
  byId("rollback-version").disabled = Boolean(state.busy);
  byId("editor-page").disabled = Boolean(state.busy);
  updateEditingControls();
}

function noteKey(page, version, element) {
  return JSON.stringify([version, page, element]);
}

function currentNoteKey() {
  return noteKey(state.page.slug, currentVersion(), state.selected.id);
}

function updateAnnotationPin() {
  const id = state.selected && state.notes.has(currentNoteKey()) ? state.selected.id : null;
  sendToFrame("uipro:annotation-pin", {id});
}

function changeSelection(target) {
  if (target?.id === state.selected?.id) return;
  state.selected = target;
  state.selectedField = null;
  byId("apply-linked").checked = false;
  state.selectedComponent = target?.preset_key || null;
  byId("element-picker").value = target?.id || "";
  byId("pick-empty").hidden = Boolean(target);
  byId("picked-element").hidden = !target;
  byId("note-form").hidden = !target;
  byId("annotation-shortcut").hidden = !target;
  byId("copy-fallback").hidden = true;
  byId("preview-color").hidden = true;
  if (target) {
    byId("picked-name").textContent = target.label;
    byId("picked-context").textContent = target.preset_key || target.tag;
    byId("picked-context").hidden = !target.preset_key && !target.tag;
    byId("picked-text").textContent = target.text;
    byId("picked-text").hidden = !target.text || target.text === target.label;
    const key = currentNoteKey();
    byId("note-text").value = state.drafts.get(key) ?? state.notes.get(key)?.note ?? "";
    sendToFrame("uipro:style-request", {id: target.id});
  }
  updateAnnotationPin();
  renderEditingSelection();
  updateControls();
}

function loadNotes() {
  try {
    const raw = JSON.parse(readStorage(noteStorage()) || "[]");
    if (!Array.isArray(raw)) return;
    for (const note of raw) {
      const target = targetFromMessage(note?.target);
      if (target && typeof note.note === "string" && typeof note.version === "string" && typeof note.page === "string") {
        state.notes.set(noteKey(note.page, note.version, target.id), {...note, target});
      }
    }
  } catch {
    state.notes.clear();
  }
}

function renderSavedNotes() {
  const notes = [...state.notes.values()]
    .filter(note => note.page === state.page.slug && note.version === currentVersion())
    .reverse();
  const rows = notes.map(note => {
    const row = document.createElement("li");
    row.className = "note-row";
    const button = document.createElement("button");
    const label = document.createElement("span");
    const excerpt = document.createElement("span");
    button.type = "button";
    button.className = "button quiet";
    label.textContent = note.target.label;
    excerpt.className = "note-excerpt";
    excerpt.textContent = note.note.length > 98 ? note.note.slice(0, 98).trimEnd() + "…" : note.note;
    button.append(label, excerpt);
    button.dir = "auto";
    button.addEventListener("click", () => {
      if (state.mode !== "select") setMode("select");
      const target = state.targets.get(note.target.id) || note.target;
      changeSelection(target);
      sendToFrame("uipro:highlight", {id: target.id});
      byId("note-text").focus();
    });
    row.append(button);
    return row;
  });
  byId("note-list").replaceChildren(...rows);
  byId("saved-notes").hidden = !rows.length;
}

function saveNote(event) {
  event.preventDefault();
  if (state.busy) return;
  const note = byId("note-text").value.trim();
  if (!note || !state.selected) return;
  const key = currentNoteKey();
  state.drafts.delete(key);
  state.notes.delete(key);
  state.notes.set(key, {page: state.page.slug, version: currentVersion(), target: state.selected, note});
  const saved = writeStorage(noteStorage(), JSON.stringify([...state.notes.values()]));
  byId("copy-fallback").hidden = true;
  renderSavedNotes();
  updateAnnotationPin();
  notice(saved ? "saved" : "savedForSession");
}

function instructionForAgent(note) {
  const target = state.selected;
  return [
    "Project: " + state.project.name + " (" + state.project.id + ")",
    "Page: " + currentPreview(state.page),
    "Element: " + target.label + " (" + target.id + ")",
    ...(target.preset_key ? ["Component: " + target.preset_key] : []),
    ...(target.text && target.text !== target.label ? ["Selected text: " + target.text] : []),
    "",
    note
  ].join("\n");
}

async function copyNote() {
  const note = byId("note-text").value.trim();
  if (!note || !state.selected) return;
  const instruction = instructionForAgent(note);
  try {
    await navigator.clipboard.writeText(instruction);
    byId("copy-fallback").hidden = true;
    notice("copied");
  } catch {
    const fallback = byId("copy-fallback");
    fallback.value = instruction;
    fallback.hidden = false;
    fallback.focus();
    fallback.select();
    notice("selectCopy");
  }
}

function openAnnotate() {
  const note = byId("note-text").value.trim();
  if (!note || !state.selected || !hasNativeAnnotate()) return;
  try {
    const result = document.oai.annotation.request(byId("picked-element"), {
      initialComment: note.slice(0, 240).replace(/[\uD800-\uDBFF]$/, ""),
      metadata: {
        Project: state.project.id.slice(0, 256),
        Page: (state.page.slug || "index").slice(0, 256),
        Element: state.selected.id,
        Component: state.selected.preset_key || null
      },
      omitScreenshot: true
    });
    notice(result?.accepted ? "annotationOpened" : "annotationUnavailable");
  } catch {
    notice("annotationUnavailable");
  }
}

function comparable(value) {
  return value.replace(/\s+/g, " ").trim();
}

function sharedField(field) {
  return field.document === "content" && field.shared === true && ["data", "blocks"].includes(field.path[0]);
}

function matchingFields() {
  const target = state.selected;
  if (!target?.adjustable || !target.text || !activeData()) return [];
  const candidates = activeData().fields.filter(field => {
    const source = field.path;
    if (field.type !== "string") return false;
    if (!target.preset_key && sharedField(field)) return true;
    if (field.document !== "content" || source[0] !== "pages" || source[1] !== state.page.slug) return false;
    if (target.preset_key) {
      if (source[2] !== "presets" || source[3] !== target.preset_key) return false;
    } else if (source[2] === "presets") return false;
    return true;
  });
  const picked = comparable(target.text);
  const binding = state.bindings.get(state.page.slug)?.get(target.id);
  const bound = binding && candidates.find(field => fieldKey(field) === fieldKey(binding));
  if (bound && currentFieldValue(bound) !== bound.value && comparable(currentFieldValue(bound)) === picked) {
    return [bound];
  }
  const fields = candidates.filter(field => comparable(field.value) === picked);
  if (target.kind !== "title") return fields;
  const titles = fields.filter(field => field.path[0] === "pages" && field.path.length === 3 && field.path[2] === "title");
  return titles.length ? titles : fields.filter(sharedField);
}

function pickedField() {
  return matchingFields().find(field => fieldKey(field) === state.selectedField);
}

function scopedFieldKey(field, scope, page) {
  if (!scope) return fieldKey(field);
  return JSON.stringify([field.document, field.path, scope, ...(scope === "page" ? [page] : [])]);
}

function currentFieldValue(field, page = state.page.slug) {
  if (!sharedField(field)) return state.scalarChanges.get(fieldKey(field))?.value ?? field.value;
  const local = state.scalarChanges.get(scopedFieldKey(field, "page", page));
  const common = state.scalarChanges.get(scopedFieldKey(field, "shared", page));
  return local?.value ?? common?.value ?? field.value;
}

function pendingTextAction(field, value) {
  const page = state.page.slug;
  const scope = sharedField(field) ? byId("apply-linked").checked ? "shared" : "page" : null;
  const key = scopedFieldKey(field, scope, page);
  const previous = state.scalarChanges.get(key);
  let clearing = [];
  let baseline = field.value;
  if (scope === "shared") {
    baseline = field.shared_value;
    clearing = [...state.scalarChanges].filter(([, change]) => change.scope === "page" &&
      fieldKey(change) === fieldKey(field)).map(([key]) => key);
  } else if (scope === "page") {
    baseline = state.scalarChanges.get(scopedFieldKey(field, "shared", page))?.value ?? field.value;
  }
  const keep = value !== baseline || (scope === "shared" && field.has_overrides);
  if (keep ? previous?.value === value && !clearing.length : !previous && !clearing.length) return null;
  const change = keep ? {document: field.document, path: field.path, value} : null;
  if (change && scope) Object.assign(change, {scope, page});
  return {key, change, clearing};
}

function elementPlacement(kind) {
  if (kind === "breadcrumb") return "before";
  if (kind === "pagination") return "after";
  return "content";
}

function reorderRows(rows, key, before) {
  const from = rows.findIndex(item => item.key === key);
  if (from < 0) return;
  const item = rows.splice(from, 1)[0];
  const position = before === null ? rows.findLastIndex(row => row.placement === item.placement) + 1
    : rows.findIndex(row => row.key === before);
  rows.splice(position, 0, item);
}

function currentElements() {
  if (!activeData()) return [];
  const rows = activeData().elements.map(item => ({...item, placement: item.placement || "content"}));
  for (const operation of state.operations) {
    if (operation.page !== state.page.slug) continue;
    const index = rows.findIndex(item => item.key === operation.key);
    if (operation.op === "add") {
      const placement = elementPlacement(operation.preset);
      const item = {
        key: operation.key, preset: operation.preset, width: operation.width, placement,
        title: operation.content?.title || componentName(operation.preset)
      };
      rows.push(item);
      rows.sort((first, second) => ["before", "content", "after"].indexOf(first.placement) -
        ["before", "content", "after"].indexOf(second.placement));
    } else if (index >= 0 && operation.op === "remove") rows.splice(index, 1);
    else if (index >= 0 && operation.op === "resize") rows[index].width = operation.width;
    else if (index >= 0 && operation.op === "reorder") reorderRows(rows, operation.key, operation.before);
  }
  return rows;
}

function componentName(kind) {
  if (state.language === "fa" && Object.hasOwn(PRESET_NAMES_FA, kind)) return PRESET_NAMES_FA[kind];
  const label = kind.replace(/-/g, " ");
  return label.charAt(0).toUpperCase() + label.slice(1);
}

function renderEditingSelection() {
  const selected = Boolean(state.selected);
  const edit = state.view === "active" && Boolean(activeData());
  const options = matchingFields();
  if (options.length === 1) state.selectedField = fieldKey(options[0]);
  else if (!options.some(field => fieldKey(field) === state.selectedField)) state.selectedField = null;
  const field = pickedField();
  const picker = byId("field-picker");
  picker.replaceChildren(
    choice("", text("chooseField")),
    ...options.map(item => choice(fieldKey(item), (sharedField(item) ? item.path : item.path.slice(2)).join(" / ")))
  );
  picker.value = state.selectedField || "";
  byId("field-choice").hidden = options.length < 2;
  byId("text-form").hidden = !edit || options.length === 0;
  byId("no-field").hidden = !edit || !selected || options.length > 0;
  byId("field-value").value = field ? currentFieldValue(field) : "";
  byId("shared-field").hidden = !field || !sharedField(field);

  const component = currentElements().find(item => item.key === state.selectedComponent);
  byId("component-size-form").hidden = !edit || !component;
  if (component) byId("selected-width").value = component.width;
  byId("draft-readonly").hidden = state.view !== "draft";
  updateEditingControls();
}

function updateEditingControls() {
  const edit = editable();
  const field = pickedField();
  const value = byId("field-value").value;
  byId("field-picker").disabled = !edit;
  byId("field-value").disabled = !edit || !field;
  byId("apply-linked").disabled = !edit || !field || !sharedField(field);
  byId("shared-impact").textContent = text(byId("apply-linked").checked ? "sharedAll" : "sharedPage");
  byId("stage-text").disabled = !edit || !field || !pendingTextAction(field, value);
  byId("selected-width").disabled = !edit;
  const component = currentElements().find(item => item.key === state.selectedComponent);
  byId("stage-width").disabled = !edit || !component || byId("selected-width").value === component.width;
  byId("component-kind").disabled = !edit;
  byId("component-content").disabled = !edit;
  byId("added-width").disabled = !edit;
  byId("add-component-button").disabled = !edit || !byId("component-kind").value;
}

function rowButton(label, action, callback, disabled = false) {
  const button = document.createElement("button");
  button.type = "button";
  button.className = "button quiet";
  button.textContent = label;
  button.dataset.action = action;
  button.disabled = disabled;
  button.addEventListener("click", callback);
  return button;
}

function canReorder(key, before) {
  const rows = currentElements();
  const item = rows.find(row => row.key === key);
  if (!item || key === before) return false;
  const group = rows.filter(row => row.placement === item.placement);
  if (before !== null && !group.some(row => row.key === before)) return false;
  return (group[group.indexOf(item) + 1]?.key ?? null) !== before;
}

function renderComponents(focusKey, focusAction = "choose") {
  const list = byId("component-list");
  const items = currentElements();
  const edit = editable();
  const rows = items.map(item => {
    const row = document.createElement("li");
    row.className = "component-row";
    row.dataset.key = item.key;
    const button = rowButton("", "choose", () => selectComponent(item.key), !edit);
    button.classList.add("component-label");
    button.draggable = edit;
    button.setAttribute("aria-pressed", String(state.selectedComponent === item.key));
    const label = document.createElement("span");
    label.dir = "auto";
    label.textContent = item.title;
    const width = document.createElement("small");
    width.textContent = text(item.width);
    button.append(label, width);
    const siblings = items.filter(other => other.placement === item.placement);
    const index = siblings.indexOf(item);
    const actions = document.createElement("div");
    actions.className = "component-action";
    actions.append(
      rowButton(text("up"), "up", () => stageReorder(item.key, siblings[index - 1]?.key, false, "up"), !edit || index === 0),
      rowButton(text("down"), "down", () => stageReorder(item.key, siblings[index + 2]?.key ?? null, false, "down"),
        !edit || index === siblings.length - 1),
      rowButton(text("remove"), "remove", () => removeComponent(item.key), !edit)
    );
    row.append(button, actions);
    button.addEventListener("dragstart", event => {
      if (!editable() || !event.dataTransfer) return;
      state.dragging = item.key;
      event.dataTransfer.effectAllowed = "move";
      event.dataTransfer.setData("text/plain", item.key);
    });
    button.addEventListener("dragend", () => {
      state.dragging = null;
      for (const target of list.querySelectorAll("[data-drop]")) delete target.dataset.drop;
    });
    const dropBefore = event => {
      const box = row.getBoundingClientRect();
      return event.clientY > box.top + box.height / 2 ? siblings[index + 1]?.key ?? null : item.key;
    };
    row.addEventListener("dragover", event => {
      if (!editable() || !state.dragging || !canReorder(state.dragging, dropBefore(event))) return;
      event.preventDefault();
      row.dataset.drop = dropBefore(event) === item.key ? "before" : "after";
      if (event.dataTransfer) event.dataTransfer.dropEffect = "move";
    });
    row.addEventListener("dragleave", event => {
      if (!row.contains(event.relatedTarget)) delete row.dataset.drop;
    });
    row.addEventListener("drop", event => {
      delete row.dataset.drop;
      if (!state.dragging) return;
      event.preventDefault();
      const key = state.dragging;
      state.dragging = null;
      stageReorder(key, dropBefore(event));
    });
    return row;
  });
  list.replaceChildren(...rows);
  byId("empty-components").hidden = items.length > 0;
  byId("empty-components").textContent = text(state.page?.slug ? "emptyComponents" : "indexComponents");
  if (focusKey) {
    const row = rows.find(item => item.dataset.key === focusKey);
    const buttons = row ? [...row.querySelectorAll("button")] : [];
    (buttons.find(button => button.dataset.action === focusAction && !button.disabled) || buttons[0])?.focus();
  }
}

function selectComponent(key) {
  const target = [...state.targets.values()].find(item => item.preset_key === key && item.kind === "section") ||
    [...state.targets.values()].find(item => item.preset_key === key);
  if (target) {
    changeSelection(target);
    sendToFrame("uipro:highlight", {id: target.id});
  } else changeSelection(null);
  state.selectedComponent = key;
  renderEditingSelection();
  renderComponents(key);
  if (!byId("component-size-form").hidden) byId("selected-width").focus();
}

function refreshComponentStarter() {
  const kind = byId("component-kind").value;
  const defaults = activeData()?.component_defaults || {};
  const starter = Object.hasOwn(defaults, kind) ? defaults[kind] : null;
  byId("component-content").value = starter ? JSON.stringify(starter, null, 2) : "";
  byId("component-data").open = Boolean(kind && !starter);
  byId("component-hint").hidden = !kind || Boolean(starter);
  byId("component-hint").textContent = text("componentRequired");
  updateEditingControls();
}

function renderEditing() {
  const data = activeData();
  const kind = byId("component-kind");
  const previous = kind.value;
  const kinds = Array.isArray(data?.component_kinds) ? data.component_kinds : [];
  kind.replaceChildren(choice("", text("chooseComponent")),
    ...kinds.map(value => choice(value, componentName(value))));
  kind.value = kinds.includes(previous) ? previous : "";
  if (kind.value !== previous) refreshComponentStarter();
  byId("add-component").hidden = !kinds.length || state.view !== "active";
  renderComponents();
  renderEditingSelection();
  renderDraft();
}

function renderDraft() {
  const draft = state.draft;
  byId("draft-detail").textContent = draft ? text("reviewReady") : "";
  byId("draft-pages").replaceChildren(...(draft?.changed_pages || []).map(slug => {
    const item = document.createElement("li");
    item.dir = "auto";
    item.textContent = state.pages.find(page => page.slug === slug)?.title || slug;
    return item;
  }));
  updateControls();
}

function markWorking() {
  if (state.draft) {
    state.draft = null;
    replayWorkingPreview();
  }
  showError("");
  notice("");
  renderDraft();
}

function replayWorkingPreview() {
  if (state.view !== "active" || state.draft || state.mode !== "select" || !state.page) return;
  for (const [id, field] of state.bindings.get(state.page.slug) || []) {
    sendToFrame("uipro:adjust", {id, text: currentFieldValue(field)});
  }
  for (const operation of state.operations) {
    if (operation.page !== state.page.slug) continue;
    if (operation.op === "resize") {
      const id = [...state.targets.values()].find(target => target.preset_key === operation.key)?.id;
      if (id) sendToFrame("uipro:adjust", {id, width: operation.width, preset_key: operation.key});
    } else if (operation.op === "reorder") {
      sendToFrame("uipro:reorder", {key: operation.key, before: operation.before});
    }
  }
}

function stageText(event) {
  event.preventDefault();
  if (!editable()) return;
  const field = pickedField();
  const value = byId("field-value").value;
  const action = field && pendingTextAction(field, value);
  if (!action) return;
  const {key, change, clearing} = action;
  if (change && !state.scalarChanges.has(key) && state.scalarChanges.size - clearing.length >= 32) {
    showError(text("batchLimit"));
    return;
  }
  for (const scopedKey of clearing) state.scalarChanges.delete(scopedKey);
  state.scalarChanges.delete(key);
  if (change) state.scalarChanges.set(key, change);
  if (!state.bindings.has(state.page.slug)) state.bindings.set(state.page.slug, new Map());
  state.bindings.get(state.page.slug).set(state.selected.id, field);
  markWorking();
  replayWorkingPreview();
  updateEditingControls();
}

function stageOperation(operation) {
  if (!editable()) return false;
  const change = {page: state.page.slug, ...operation};
  if (change.op === "resize") {
    const recent = state.operations.findLast(item => item.page === change.page && item.key === change.key &&
      ["resize", "add", "remove"].includes(item.op));
    if (recent?.op === "resize" || recent?.op === "add") {
      recent.width = change.width;
      markWorking();
      return true;
    }
  }
  if (state.operations.length >= 32) {
    showError(text("batchLimit"));
    return false;
  }
  state.operations.push(change);
  markWorking();
  return true;
}

function stageWidth(event) {
  event.preventDefault();
  const key = state.selectedComponent;
  const item = currentElements().find(component => component.key === key);
  const width = byId("selected-width").value;
  if (!item || !widths.has(width) || item.width === width || !stageOperation({op: "resize", key, width})) return;
  const id = [...state.targets.values()].find(target => target.preset_key === key)?.id;
  if (id) sendToFrame("uipro:adjust", {id, width, preset_key: key});
  renderComponents();
  renderEditingSelection();
}

function stageReorder(key, before, fromFrame = false, focusAction = "choose") {
  if (typeof key !== "string" || !canReorder(key, before)) return;
  if (!stageOperation({op: "reorder", key, before})) {
    if (fromFrame) setPage(state.page);
    return;
  }
  if (!fromFrame) sendToFrame("uipro:reorder", {key, before});
  renderComponents(fromFrame ? null : key, focusAction);
  const rows = [...byId("component-list").children];
  const position = rows.findIndex(row => row.dataset.key === key);
  if (position < 0) return;
  const row = rows[position];
  row.setAttribute("data-reordered", "");
  setTimeout(() => row.removeAttribute("data-reordered"), 380);
  const format = new Intl.NumberFormat(state.language);
  byId("reorder-status").textContent = text("moved")
    .replace("{position}", format.format(position + 1)).replace("{total}", format.format(rows.length));
}

function removeComponent(key) {
  if (!currentElements().some(item => item.key === key) || !stageOperation({op: "remove", key})) return;
  for (const [fieldKey, change] of state.scalarChanges) {
    if (change.path[1] === state.page.slug && change.path[2] === "presets" && change.path[3] === key) {
      state.scalarChanges.delete(fieldKey);
    }
  }
  if (state.selectedComponent === key) {
    changeSelection(null);
    state.selectedComponent = null;
  }
  renderComponents();
  renderEditingSelection();
  updateControls();
  byId("component-kind").focus();
}

function addComponent(event) {
  event.preventDefault();
  const data = activeData();
  const preset = byId("component-kind").value;
  const width = byId("added-width").value;
  if (!editable() || !data.component_kinds.includes(preset) || !widths.has(width)) return;
  let content;
  try {
    content = JSON.parse(byId("component-content").value);
    if (!content || typeof content !== "object" || Array.isArray(content)) throw new Error();
  } catch {
    byId("component-data").open = true;
    showError(text("invalidJson"));
    return;
  }
  const keys = new Set(currentElements().map(item => item.key));
  let key = preset;
  for (let number = 2; keys.has(key); number++) key = preset + "-" + number;
  if (!stageOperation({op: "add", key, preset, width, content})) return;
  state.selectedComponent = key;
  renderComponents(key);
  renderEditingSelection();
}

function chooseComponentCommand(preset) {
  if (!editable()) return;
  byId("component-panel").open = true;
  const kind = byId("component-kind");
  const content = byId("component-content");
  if (kind.value !== preset) {
    kind.value = preset;
    refreshComponentStarter();
  }
  if (content.value.trim()) {
    byId("add-component").requestSubmit();
  } else {
    byId("component-data").open = true;
    content.focus();
  }
}

async function runWrite(status, action) {
  if (state.busy) return;
  state.busy = status;
  notice(status);
  byId("editor-operation").hidden = false;
  byId("editor-workspace").setAttribute("aria-busy", "true");
  showError("");
  renderEditing();
  connectFrame();
  try {
    await action();
  } catch (error) {
    notice("");
    showError(error instanceof TypeError ? text("writeError") : error.message);
  } finally {
    byId("editor-operation").hidden = true;
    byId("editor-workspace").setAttribute("aria-busy", "false");
    state.busy = false;
    renderEditing();
    connectFrame();
  }
}

function clearWork() {
  state.scalarChanges.clear();
  state.bindings.clear();
  state.operations = [];
  state.draft = null;
  state.view = "active";
}

function installProject(project) {
  const slug = state.page?.slug;
  state.project = project;
  state.data.clear();
  state.pages = [
    previewEntry("", "", project.preview_url),
    ...project.pages.map(page => previewEntry(page.slug, page.title, page.preview_url))
  ];
  byId("project-name").textContent = project.name;
  renderPageOptions();
  setPage(state.pages.find(page => page.slug === slug) || state.pages[1] || state.pages[0]);
}

function buildDraft() {
  if (!changeCount() || state.draft) return;
  runWrite("buildingDraft", async () => {
    const draft = await requestJson(pagesUrl() + "/visual-preview", {
      revision: state.project.revision,
      changes: [...state.scalarChanges.values()],
      elements: state.operations
    });
    const expected = "/preview/" + encodeURIComponent(state.project.id) + "/" + encodeURIComponent(draft.candidate_revision) + "/index.html";
    if (draft.preview_url !== expected) throw new Error(text("loadError"));
    state.draft = draft;
    state.view = "draft";
    setPage(state.page);
    notice("reviewReady");
    byId("show-draft").focus();
  });
}

function showVersion(version) {
  if (!state.draft || state.view === version || state.busy) return;
  state.view = version;
  setPage(state.page);
}

function activateDraft() {
  if (!state.draft) return;
  runWrite("applying", async () => {
    const project = await requestJson(pagesUrl() + "/activate", {review_id: state.draft.review_id});
    clearWork();
    installProject(project);
    notice("applied");
    const marker = byId("view-state");
    marker.setAttribute("data-revision-activated", "");
    setTimeout(() => marker.removeAttribute("data-revision-activated"), 380);
  });
}

function rollbackVersion() {
  if (state.busy || !state.project.previous_revision ||
      !confirm(text(changeCount() ? "restoreWithWork" : "restoreConfirm"))) return;
  runWrite("restoring", async () => {
    const project = await requestJson(pagesUrl() + "/rollback", {revision: state.project.revision});
    clearWork();
    installProject(project);
    notice("restored");
  });
}

async function start() {
  const projectId = params.get("project");
  setLocale(params.get("lang") || readStorage("uipro.editor.language"));
  if (!projectId || !/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(projectId)) {
    notice("");
    showError(text("noProject"));
    return;
  }
  try {
    const [body, session] = await Promise.all([
      requestJson("/api/projects/" + encodeURIComponent(projectId)),
      requestJson("/api/session")
    ]);
    if (body.id !== projectId || !Array.isArray(body.pages) || typeof body.version !== "string") {
      throw new Error(text("loadError"));
    }
    state.token = session.token;
    state.project = body;
    state.pages = [
      previewEntry("", "", body.preview_url),
      ...body.pages.map(page => previewEntry(page.slug, page.title, page.preview_url))
    ];
    loadNotes();
    byId("project-name").textContent = body.name;
    renderPageOptions();
    byId("editor-workspace").hidden = false;
    const slug = params.get("page");
    const page = state.pages.find(item => item.slug === slug) || state.pages[1] || state.pages[0];
    setPage(page);
    notice("");
  } catch (error) {
    notice("");
    showError(error instanceof TypeError ? text("loadError") : error.message);
  }
}

window.addEventListener("message", receiveFrameMessage);
frame.addEventListener("load", beginFrameSession);
byId("revision-compare").addEventListener("toggle", updateComparison);
byId("revision-divider").addEventListener("input", event => {
  byId("revision-stack").style.setProperty("--revision-reveal", event.target.valueAsNumber + "%");
});
byId("preview-ink").addEventListener("input", event => {
  if (!state.selected || state.mode !== "select") return;
  sendToFrame("uipro:style-preview", {id: state.selected.id, color: event.target.value});
});
byId("editor-language").addEventListener("change", event => {
  writeStorage("uipro.editor.language", event.target.value);
  setLocale(event.target.value);
  const url = new URL(location.href);
  url.searchParams.set("lang", state.language);
  history.replaceState(null, "", url);
});
byId("editor-page").addEventListener("change", event => {
  const page = state.pages.find(item => item.slug === event.target.value);
  if (page) setPage(page);
});
window.attachCommandPicker(byId("editor-commands"), () => [
  ...state.pages.map(page => ({
    key: page.slug || "index",
    label: page.slug ? page.title : text("index"),
    kind: text("page"),
    run: () => { if (page !== state.page) setPage(page); }
  })),
  ...(editable() ? activeData().component_kinds.map(preset => ({
    key: preset,
    label: componentName(preset),
    kind: text("commandComponent"),
    run: () => chooseComponentCommand(preset)
  })) : [])
]);
byId("element-picker").addEventListener("change", event => {
  const target = state.targets.get(event.target.value) || null;
  changeSelection(target);
  sendToFrame("uipro:highlight", {id: target?.id || null});
});
byId("select-mode").addEventListener("click", () => setMode("select"));
byId("browse-mode").addEventListener("click", () => setMode("browse"));
byId("desktop-width").addEventListener("click", () => {
  state.mobile = false;
  updateControls();
});
byId("mobile-width").addEventListener("click", () => {
  state.mobile = true;
  updateControls();
});
byId("note-text").addEventListener("input", event => {
  if (state.selected) state.drafts.set(currentNoteKey(), event.target.value);
  byId("copy-fallback").hidden = true;
  updateControls();
});
byId("note-form").addEventListener("submit", saveNote);
byId("field-picker").addEventListener("change", event => {
  state.selectedField = event.target.value;
  byId("apply-linked").checked = false;
  renderEditingSelection();
});
byId("field-value").addEventListener("input", updateEditingControls);
byId("apply-linked").addEventListener("change", updateEditingControls);
byId("text-form").addEventListener("submit", stageText);
byId("selected-width").addEventListener("change", updateEditingControls);
byId("component-size-form").addEventListener("submit", stageWidth);
byId("component-kind").addEventListener("change", refreshComponentStarter);
byId("add-component").addEventListener("submit", addComponent);
byId("build-draft").addEventListener("click", buildDraft);
byId("show-active").addEventListener("click", () => showVersion("active"));
byId("show-draft").addEventListener("click", () => showVersion("draft"));
byId("activate-draft").addEventListener("click", activateDraft);
byId("discard-changes").addEventListener("click", () => {
  if (!confirm(text("discardConfirm"))) return;
  clearWork();
  setPage(state.page);
  notice("");
});
byId("rollback-version").addEventListener("click", rollbackVersion);
byId("annotation-shortcut").addEventListener("click", event => {
  event.preventDefault();
  byId("note-text").focus();
});
byId("copy-note").addEventListener("click", copyNote);
byId("chatgpt-note").addEventListener("click", openAnnotate);
window.addEventListener("beforeunload", event => {
  if (changeCount()) event.preventDefault();
});
const refreshPanelLayout = setupPanelResize();
start();
