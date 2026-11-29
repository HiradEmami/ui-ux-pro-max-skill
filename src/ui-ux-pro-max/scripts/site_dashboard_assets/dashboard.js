"use strict";

const COPY = {
  skip: ["Skip to workspace", "رفتن به فضای کار"],
  localWorkspace: ["Local workspace", "فضای کار محلی"],
  commands: ["Commands", "فرمان‌ها"],
  commandTemplate: ["Template", "قالب"],
  commandSitePreset: ["Site preset", "پریست سایت"],
  interfaceLanguage: ["Interface language", "زبان رابط"],
  projects: ["Projects", "پروژه‌ها"],
  newProject: ["New project", "پروژهٔ جدید"],
  noProjects: ["No projects yet.", "هنوز پروژه‌ای ساخته نشده."],
  emptyTitle: ["Build a site from your templates", "با قالب‌های آماده سایت بساز"],
  emptyDescription: ["Choose pages, edit their content, and review changes before making them active locally.", "صفحه‌ها را انتخاب کن، محتوا را ویرایش کن و قبل از فعال‌کردن، تغییرات را ببین."],
  browseTemplates: ["Browse templates", "دیدن قالب‌ها"],
  starterTemplates: ["Start with a template or preset", "با قالب یا پریست شروع کن"],
  restore: ["Restore previous version", "بازگرداندن نسخهٔ قبلی"],
  editProject: ["Edit project", "ویرایش پروژه"],
  editableDocument: ["Editable document", "سند قابل ویرایش"],
  content: ["Content", "محتوا"],
  settings: ["Settings", "تنظیمات"],
  fieldScope: ["Edit scope", "محدودهٔ ویرایش"],
  allFields: ["All fields", "همهٔ فیلدها"],
  sharedFields: ["Shared data", "دادهٔ مشترک"],
  editFields: ["Editable fields", "فیلدهای قابل ویرایش"],
  previous: ["Previous", "قبلی"],
  next: ["Next", "بعدی"],
  previewChanges: ["Preview changes", "پیش‌نمایش تغییرات"],
  discardChanges: ["Discard edits", "لغو ویرایش‌ها"],
  previewSite: ["Site preview", "پیش‌نمایش سایت"],
  openPreview: ["Open preview", "بازکردن پیش‌نمایش"],
  openMaintenance: ["Preview maintenance page", "پیش‌نمایش صفحهٔ تعمیرات"],
  visualEditor: ["Visual editor", "ویرایش روی صفحه"],
  reviewDraft: ["Review your draft", "بررسی پیش‌نویس"],
  activate: ["Activate locally", "فعال‌کردن محلی"],
  backToActive: ["Show active version", "نمایش نسخهٔ فعال"],
  previewPage: ["Preview page", "صفحهٔ پیش‌نمایش"],
  previewWidth: ["Preview width", "عرض پیش‌نمایش"],
  desktop: ["Desktop", "دسکتاپ"],
  mobile: ["Mobile", "موبایل"],
  frameTitle: ["Project site preview", "پیش‌نمایش سایت پروژه"],
  createIntro: ["Give your site a name and choose its first pages.", "برای سایت نام بگذار و صفحه‌های اولش را انتخاب کن."],
  close: ["Close", "بستن"],
  startFrom: ["Start from", "شروع با"],
  customTemplates: ["Choose templates", "انتخاب قالب‌ها"],
  projectName: ["Project name", "نام پروژه"],
  projectBrief: ["Project brief", "شرح پروژه"],
  briefPlaceholder: ["Optional", "اختیاری"],
  siteLanguage: ["Site language", "زبان سایت"],
  brandColor: ["Brand color", "رنگ برند"],
  colorHelp: ["Optional hex color, such as #2563EB.", "رنگ هگز اختیاری، مثل ‎#2563EB‎."],
  pageOrder: ["Page order", "ترتیب صفحه‌ها"],
  noneSelected: ["Choose at least one template.", "حداقل یک قالب انتخاب کن."],
  templates: ["Templates", "قالب‌ها"],
  searchTemplates: ["Search templates", "جست‌وجوی قالب‌ها"],
  family: ["Category", "دسته"],
  allCategories: ["All categories", "همهٔ دسته‌ها"],
  createProject: ["Create project", "ساخت پروژه"],
  remove: ["Remove", "حذف"],
  landing: ["Product landing page", "صفحهٔ معرفی محصول"],
  dashboard: ["Operations dashboard page", "صفحهٔ داشبورد عملیات"],
  report: ["Product Delivery Catalog", "کاتالوگ تحویل محصول"],
  starterLanding: ["Introduce a product and its key features.", "محصول و قابلیت‌های اصلی‌اش را معرفی کن."],
  starterDashboard: ["Review activity, key figures, and reports.", "فعالیت، شاخص‌ها و گزارش‌ها را مرور کن."],
  starterReport: ["Build a delivery report with browsable chapters.", "گزارش تحویلِ فصل‌بندی‌شده بساز."],
  loading: ["Loading workspace…", "در حال خواندن فضای کار…"],
  loadingProject: ["Opening project…", "در حال بازکردن پروژه…"],
  creating: ["Building your site…", "در حال ساخت سایت…"],
  rendering: ["Building the draft preview…", "در حال ساخت پیش‌نمایش…"],
  activating: ["Activating locally…", "در حال فعال‌کردن محلی…"],
  restoring: ["Restoring the previous version…", "در حال بازگرداندن نسخهٔ قبلی…"],
  created: ["Project created locally.", "پروژه به‌صورت محلی ساخته شد."],
  draftReady: ["Draft ready. Review the preview before activating.", "پیش‌نویس آماده است. پیش از فعال‌کردن آن را بررسی کن."],
  activated: ["The draft is now the active local version.", "پیش‌نویس اکنون نسخهٔ فعال محلی است."],
  restored: ["Previous version restored.", "نسخهٔ قبلی بازگردانده شد."],
  noneMatch: ["No templates match this search.", "قالبی با این جست‌وجو پیدا نشد."],
  templateCount: ["{n} templates", "{n} قالب"],
  pageCount: ["{n} site pages", "{n} صفحهٔ سایت"],
  onePage: ["1 site page", "۱ صفحهٔ سایت"],
  noFields: ["This project has no editable fields in this section.", "این بخش از پروژه فیلد قابل ویرایش ندارد."],
  noEdits: ["No pending edits", "ویرایش درانتظار وجود ندارد"],
  oneEdit: ["1 pending edit", "۱ ویرایش درانتظار"],
  pendingEdits: ["{n} pending edits", "{n} ویرایش درانتظار"],
  fieldPage: ["Page {n}", "صفحهٔ {n}"],
  activePreview: ["Active local version", "نسخهٔ فعال محلی"],
  draftPreview: ["Draft preview", "پیش‌نمایش پیش‌نویس"],
  index: ["Site index", "فهرست سایت"],
  changedSummary: ["Pages affected by this draft", "صفحه‌هایی که این پیش‌نویس تغییر می‌دهد"],
  sharedChanges: ["The site index or shared files changed.", "فهرست سایت یا فایل‌های مشترک تغییر کرده‌اند."],
  nameRequired: ["Enter a project name.", "نام پروژه را وارد کن."],
  stale: ["The project changed in another window. Reopen it from Projects to continue.", "پروژه در پنجره‌ای دیگر تغییر کرده. برای ادامه دوباره آن را از فهرست پروژه‌ها باز کن."],
  keepEditing: ["Discard pending edits and open another version?", "ویرایش‌های درانتظار لغو شوند و نسخهٔ دیگری باز شود؟"],
  offlineError: ["The dashboard could not reach the local workspace.", "داشبورد نتوانست به فضای کار محلی وصل شود."],
  editLimit: ["Preview up to 32 edits at a time.", "در هر پیش‌نمایش می‌شود تا ۳۲ ویرایش بررسی کرد."],
  invalidNumber: ["Enter a valid number for this field.", "برای این فیلد یک عدد معتبر وارد کن."],
  enabled: ["Enabled", "فعال"],
  disabled: ["Disabled", "غیرفعال"],
  unset: ["Not set", "تنظیم نشده"],
  labelTitle: ["Title", "عنوان"],
  labelDescription: ["Description", "توضیح"],
  labelAction: ["Action", "اقدام"],
  labelName: ["Name", "نام"],
  labelLocation: ["Location", "مکان"],
  labelHeader: ["Header", "سربرگ"],
  labelFooter: ["Footer", "پابرگ"],
  labelNav: ["Navigation position", "موقعیت منو"],
  labelLeft: ["Left panel", "پنل چپ"],
  labelRight: ["Right panel", "پنل راست"],
  labelAnimation: ["Animation", "انیمیشن"],
  labelIcons: ["Icon position", "موقعیت آیکون"],
  labelWidth: ["Content width", "عرض محتوا"],
  labelDensity: ["Spacing", "فاصله‌گذاری"],
  labelComposition: ["Section layout", "چیدمان بخش‌ها"],
  labelDefault: ["Default theme", "تم پیش‌فرض"],
  labelRTL: ["Right-to-left direction", "جهت راست‌به‌چپ"],
  labelBudget: ["Approved budget", "بودجهٔ مصوب"],
  labelActual: ["Recorded spend", "هزینهٔ ثبت‌شده"],
  labelForecast: ["Forecast", "پیش‌بینی"],
  labelDeadline: ["Deadline", "مهلت"],
  labelOwner: ["Owner", "مسئول"],
  labelStatus: ["Status", "وضعیت"],
  optionTop: ["Top", "بالا"], optionLeft: ["Left", "چپ"], optionRight: ["Right", "راست"],
  optionBottom: ["Bottom", "پایین"], optionHidden: ["Hidden", "پنهان"],
  optionFixed: ["Fixed", "ثابت"], optionCollapsible: ["Collapsible", "باز و بسته‌شونده"],
  optionStart: ["Start", "ابتدا"], optionEnd: ["End", "انتها"],
  optionReading: ["Reading", "مناسب مطالعه"], optionStandard: ["Standard", "استاندارد"], optionWide: ["Wide", "عریض"],
  optionCompact: ["Compact", "فشرده"], optionComfortable: ["Comfortable", "معمولی"], optionSpacious: ["Spacious", "باز"],
  optionPurpose: ["Template default", "پیش‌فرض قالب"], optionStack: ["Stacked", "زیر هم"], optionSplit: ["Side by side", "کنار هم"],
  optionSystem: ["Follow device", "مطابق دستگاه"], optionLight: ["Light", "روشن"], optionDark: ["Dark", "تیره"]
};

const FIELD_LABELS = {
  title: "labelTitle", description: "labelDescription", action: "labelAction", name: "labelName",
  location: "labelLocation", brief: "projectBrief", language: "siteLanguage", rtl: "labelRTL",
  header: "labelHeader", footer: "labelFooter", navigation: "labelNav", left_panel: "labelLeft",
  right_panel: "labelRight", animation: "labelAnimation", icons: "labelIcons", width: "labelWidth",
  density: "labelDensity", composition: "labelComposition", budget: "labelBudget", actual: "labelActual",
  forecast: "labelForecast", deadline: "labelDeadline", owner: "labelOwner", status: "labelStatus"
};
const FIELD_OPTIONS = {
  layout: {
    navigation: ["top", "left", "right", "bottom", "hidden"],
    left_panel: ["fixed", "collapsible", "hidden"],
    right_panel: ["fixed", "collapsible", "hidden"],
    icons: ["start", "end", "hidden"]
  },
  presentation: {
    width: ["reading", "standard", "wide"],
    density: ["compact", "comfortable", "spacious"],
    composition: ["purpose", "stack", "split"]
  },
  themes: {default: ["system", "light", "dark"]}
};
const FIELD_BATCH = 40;
const state = {
  language: "en", token: null, projects: [], catalog: [], presets: [], project: null,
  document: "content", scope: "", fieldData: null, offset: 0, edits: new Map(), inputs: new Map(),
  candidate: null, previewPage: "", mobile: false, busy: false, stale: false,
  selections: [], preset: "", notice: "", dialogNotice: ""
};
const byId = id => document.getElementById(id);
const text = (key, count) => COPY[key][state.language === "fa" ? 1 : 0]
  .replace("{n}", count === undefined ? "" : new Intl.NumberFormat(state.language).format(count));
const temporaryNotices = new Set(["created", "activated", "restored"]);
let noticeTimer;

function element(tag, className, value) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (value !== undefined) node.textContent = value;
  return node;
}

function option(value, label) {
  const node = element("option", "", label);
  node.value = value;
  return node;
}

async function api(path, body) {
  const settings = body === undefined ? {} : {
    method: "POST",
    headers: {"Content-Type": "application/json", "X-Uipro-Token": state.token},
    body: JSON.stringify(body)
  };
  const response = await fetch(path, settings);
  const result = await response.json();
  if (!response.ok) throw new Error(result.error || text("offlineError"));
  return result;
}

function projectRoute(id, action = "") {
  return "/api/projects/" + encodeURIComponent(id) + action;
}

function notice(key) {
  if (key !== state.notice) {
    clearTimeout(noticeTimer);
    if (temporaryNotices.has(key)) noticeTimer = setTimeout(() => notice(""), 5000);
  }
  state.notice = key;
  byId("notice").textContent = key ? text(key) : "";
  byId("notice").hidden = !key;
}

function dialogNotice(key) {
  state.dialogNotice = key;
  byId("create-status").textContent = key ? text(key) : "";
}

function errorMessage(target, message = "") {
  const node = byId(target);
  node.textContent = message;
  node.hidden = !message;
  if (message) node.focus();
}

async function run(action, working = "", target = "error") {
  if (state.busy) return;
  errorMessage(target);
  state.busy = true;
  renderControls();
  const creating = target === "create-error";
  const showNotice = creating ? dialogNotice : notice;
  const progress = byId(creating ? "create-operation" : "workspace-operation");
  if (working) {
    showNotice(working);
    progress.hidden = false;
  }
  try {
    await action();
    if (state[creating ? "dialogNotice" : "notice"] === working) showNotice("");
  } catch (error) {
    showNotice("");
    errorMessage(target, error instanceof TypeError ? text("offlineError") : error.message);
  } finally {
    progress.hidden = true;
    state.busy = false;
    renderControls();
  }
}

function renderControls() {
  const disabled = !state.token || state.busy;
  const canCreate = !disabled && state.catalog.length > 0;
  byId("new-project").disabled = !canCreate;
  byId("browse-templates").disabled = !canCreate;
  byId("workspace-commands").disabled = !canCreate;
  for (const button of byId("starter-templates").querySelectorAll("button")) button.disabled = !canCreate;
  for (const button of byId("project-list").querySelectorAll("button")) button.disabled = disabled;
  byId("rollback").disabled = disabled || !state.project?.previous_revision;
  byId("content-tab").disabled = disabled;
  byId("config-tab").disabled = disabled;
  byId("editor-scope").disabled = disabled;
  byId("editor-fields").disabled = disabled || state.stale;
  byId("previous-fields").disabled = disabled || state.offset === 0;
  byId("next-fields").disabled = disabled || state.fieldData?.next_offset == null;
  byId("preview-changes").disabled = disabled || state.stale || !state.edits.size || !!state.candidate;
  byId("discard-changes").disabled = disabled || !state.edits.size;
  byId("activate").disabled = disabled || !state.candidate;
  byId("show-active").disabled = disabled;
  byId("close-create").disabled = disabled;
  byId("create-project").disabled = disabled;
  byId("create-form").setAttribute("aria-busy", String(state.busy));
  byId("editor-form").setAttribute("aria-busy", String(state.busy));
  const pending = state.edits.size === 1 ? text("oneEdit")
    : state.edits.size ? text("pendingEdits", state.edits.size) : text("noEdits");
  if (byId("pending").textContent !== pending) byId("pending").textContent = pending;
}

function renderProjects() {
  const links = state.projects.map(project => {
    const item = element("li");
    const button = element("button", "project-link");
    button.type = "button";
    button.dataset.project = project.id;
    button.append(element("bdi", "", project.name));
    if (project.id === state.project?.id) button.setAttribute("aria-current", "page");
    button.addEventListener("click", () => openProject(project.id));
    item.append(button);
    return item;
  });
  byId("project-list").replaceChildren(...links);
  byId("project-count").textContent = links.length ? new Intl.NumberFormat(state.language).format(links.length) : "";
  byId("no-projects").hidden = !state.token || !!links.length;
}

function templateFor(key) {
  return state.catalog.find(template => template.key === key);
}

function presetFor(key) {
  return state.presets.find(preset => preset.key === key);
}

function presetCopy(preset, field) {
  return state.language === "fa" ? preset[field + "_fa"] || preset[field] : preset[field];
}

function renderStarters() {
  const all = [
    ...state.presets.map(preset => ({key: preset.key, title: presetCopy(preset, "title"),
      description: presetCopy(preset, "description"), preset: true, art: "dashboard"})),
    ...[
      ["landing", "landing", "starterLanding"],
      ["dashboard", "dashboard", "starterDashboard"],
      ["product-delivery-catalog", "report", "starterReport"]
    ].filter(([key]) => templateFor(key)).map(([key, label, summary]) => ({
      key, title: text(label), description: text(summary), art: key
    }))
  ];
  const cards = all.map(entry => {
    const button = element("button", "starter-card");
    button.type = "button";
    const diagram = element("span", "starter-art");
    diagram.dataset.type = entry.art;
    diagram.setAttribute("aria-hidden", "true");
    diagram.append(element("i"), element("i"), element("i"), element("i"));
    button.append(diagram, element("span", "starter-label", entry.title));
    if (entry.description) button.append(element("span", "starter-detail", entry.description));
    button.addEventListener("click", () => entry.preset ? openCreate("", entry.key) : openCreate(entry.key));
    return button;
  });
  byId("starter-templates").replaceChildren(...cards);
  byId("starter-templates").parentElement.hidden = !cards.length;
}

function renderSelected() {
  const entries = state.selections.map(key => {
    const template = templateFor(key);
    const item = element("li");
    const row = element("div", "chosen-row");
    const name = element("bdi", "", template.title);
    name.lang = "en";
    const remove = element("button", "button text-button compact", text("remove"));
    remove.type = "button";
    remove.setAttribute("aria-label", text("remove") + " " + template.title);
    remove.addEventListener("click", () => {
      toggleTemplate(key, false);
      const selected = byId("selected-templates").querySelector("button");
      (selected || byId("template-search")).focus();
    });
    row.append(name, remove);
    item.append(row);
    return item;
  });
  byId("selected-templates").replaceChildren(...entries);
  byId("no-templates-selected").hidden = !!entries.length;
}

function toggleTemplate(key, checked) {
  if (checked && !state.selections.includes(key)) state.selections.push(key);
  if (!checked) state.selections = state.selections.filter(selected => selected !== key);
  const input = [...byId("template-list").querySelectorAll("input")].find(item => item.value === key);
  if (input) input.checked = checked;
  if (state.selections.length) errorMessage("create-error");
  renderSelected();
}

function renderCatalog() {
  const query = byId("template-search").value.trim().toLowerCase();
  const family = byId("template-family").value;
  const matches = state.catalog.filter(template => (!family || template.family === family)
    && [template.title, template.description, template.family, template.key].join(" ").toLowerCase().includes(query));
  const nodes = matches.map(template => {
    const label = element("label", "template-option");
    label.lang = "en";
    const checkbox = element("input");
    checkbox.type = "checkbox";
    checkbox.value = template.key;
    checkbox.checked = state.selections.includes(template.key);
    const box = element("span");
    const title = element("strong", "", template.title);
    title.id = "template-" + template.key;
    checkbox.setAttribute("aria-labelledby", title.id);
    checkbox.addEventListener("change", () => toggleTemplate(template.key, checkbox.checked));
    box.append(title, element("small", "", template.description));
    label.append(checkbox, box);
    return label;
  });
  byId("catalog-summary").textContent = matches.length ? text("templateCount", matches.length) : text("noneMatch");
  byId("template-list").replaceChildren(...nodes);
}

function renderCreateChoices() {
  const picker = byId("project-preset");
  picker.replaceChildren(option("", text("customTemplates")), ...state.presets.map(preset =>
    option(preset.key, presetCopy(preset, "title"))));
  picker.value = state.preset;
  byId("preset-picker").hidden = !state.presets.length;
  const description = byId("preset-description");
  description.textContent = state.preset ? presetCopy(presetFor(state.preset), "description") : "";
  description.hidden = !description.textContent;
  const families = [...new Set(state.catalog.map(template => template.family))].sort();
  const family = byId("template-family").value;
  byId("template-family").replaceChildren(option("", text("allCategories")), ...families.map(name => option(name, name)));
  if (families.includes(family)) byId("template-family").value = family;
  renderSelected();
  renderCatalog();
}

function openCreate(template = "", preset = "") {
  if (!state.token || state.busy || byId("create-dialog").open) return;
  byId("create-form").reset();
  byId("template-family").value = "";
  state.preset = preset;
  state.selections = preset ? [...presetFor(preset).templates] : template ? [template] : [];
  byId("project-language").value = state.language;
  errorMessage("create-error");
  dialogNotice("");
  renderCreateChoices();
  byId("create-dialog").showModal();
  byId("project-name").focus();
}

function chosenPreset() {
  state.preset = byId("project-preset").value;
  if (state.preset) state.selections = [...presetFor(state.preset).templates];
  errorMessage("create-error");
  renderCreateChoices();
}

function keepOrDiscard() {
  return !state.edits.size || window.confirm(text("keepEditing"));
}

function setProject(project) {
  state.project = project;
  state.stale = false;
  state.fieldData = null;
  state.offset = 0;
  state.document = "content";
  state.scope = "";
  state.edits.clear();
  state.inputs.clear();
  state.candidate = null;
  state.previewPage = "";
  if (project) {
    const index = state.projects.findIndex(item => item.id === project.id);
    if (index < 0) state.projects.unshift(project);
    else state.projects[index] = project;
  }
  renderWorkspace();
}

function renderWorkspace() {
  renderProjects();
  renderStarters();
  byId("empty-workspace").hidden = !!state.project;
  byId("project-workspace").hidden = !state.project;
  if (state.project) {
    byId("project-title").querySelector("bdi").textContent = state.project.name;
    const pages = state.project.pages?.length || 0;
    byId("project-summary").textContent = pages === 1 ? text("onePage") : text("pageCount", pages);
    renderFields();
    renderPreview(true);
  }
  renderControls();
}

function scopeLabel(path) {
  return path.map(String).join(" / ");
}

function fieldLabel(path, activeDocument) {
  const field = path.at(-1);
  const parent = path.at(-2);
  if (activeDocument === "config" && parent === "brand_colors") return text("brandColor");
  if (parent === "themes" && field === "default") return text("labelDefault");
  if (Object.hasOwn(FIELD_LABELS, field)) return text(FIELD_LABELS[field]);
  const result = String(field).replaceAll("_", " ");
  return typeof field === "number" ? scopeLabel(path.slice(-2)) : result.charAt(0).toUpperCase() + result.slice(1);
}

function fieldOptions(field, activeDocument) {
  if (activeDocument !== "config" || typeof field.value !== "string") return null;
  const name = field.path.at(-1);
  const group = field.path.at(-2);
  if (name === "language") {
    const locales = [...byId("project-language").options].map(item => option(item.value, item.textContent));
    if (locales.some(item => item.value === field.value)) return locales;
  }
  if (Object.hasOwn(FIELD_OPTIONS, group) && Object.hasOwn(FIELD_OPTIONS[group], name)) {
    const entries = FIELD_OPTIONS[group][name];
    if (entries.includes(field.value)) return entries.map(value => option(value, text("option" + value[0].toUpperCase() + value.slice(1))));
  }
  return null;
}

function editKey(activeDocument, field) {
  return JSON.stringify([activeDocument, field.path]);
}

function updateField(control, row, key, activeDocument, field) {
  let value;
  state.inputs.set(key, control.value);
  if (typeof field.value === "boolean") value = control.checked;
  else if (typeof field.value === "number") value = control.valueAsNumber;
  else value = control.value;
  if (value === field.value) {
    state.edits.delete(key);
    state.inputs.delete(key);
  } else {
    state.edits.set(key, {document: activeDocument, path: field.path, value});
  }
  row.toggleAttribute("data-dirty", state.edits.has(key));
  if (state.candidate) {
    state.candidate = null;
    renderPreview(true);
  }
  errorMessage("error");
  renderControls();
}

function fieldRow(field, index, activeDocument) {
  const key = editKey(activeDocument, field);
  const inputId = "edit-field-" + index;
  const value = state.edits.has(key) ? state.edits.get(key).value : field.value;
  const row = element("div", "field-row");
  const label = element("label", "", fieldLabel(field.path, activeDocument));
  label.htmlFor = inputId;
  const path = element("p", "field-path", scopeLabel(field.path));
  path.id = inputId + "-path";
  path.dir = "ltr";
  path.lang = "en";
  const choices = fieldOptions(field, activeDocument);
  let input;
  if (choices) {
    input = element("select");
    input.append(...choices);
  } else if (typeof field.value === "string" && (field.value.length > 110 || field.value.includes("\n"))) {
    input = element("textarea");
    input.rows = 3;
  } else {
    input = element("input");
    input.type = typeof field.value === "boolean" ? "checkbox" : typeof field.value === "number" ? "number" : "text";
  }
  input.id = inputId;
  input.dir = "auto";
  input.dataset.fieldPath = JSON.stringify(field.path);
  input.setAttribute("aria-describedby", path.id);
  if (typeof field.value === "boolean") input.checked = value;
  else if (field.value === null) {
    input.value = text("unset");
    input.readOnly = true;
  } else {
    if (typeof field.value === "number") input.step = "any";
    if (typeof field.value === "string" && !choices) input.maxLength = 16384;
    input.value = state.inputs.has(key) ? state.inputs.get(key) : value;
  }
  if (field.value !== null) {
    input.addEventListener(input.type === "checkbox" || choices ? "change" : "input",
      () => updateField(input, row, key, activeDocument, field));
  }
  row.toggleAttribute("data-dirty", state.edits.has(key));
  if (typeof field.value === "boolean") {
    label.className = "toggle-field";
    label.append(input);
    row.append(label, path);
  } else {
    row.append(label, path, input);
  }
  return row;
}

function renderFields() {
  byId("content-tab").setAttribute("aria-pressed", String(state.document === "content"));
  byId("config-tab").setAttribute("aria-pressed", String(state.document === "config"));
  const scopes = [];
  if (state.document === "content" && state.project.has_shared_data) {
    scopes.push(option("shared-data", text("sharedFields")));
  }
  for (const page of state.project.pages || []) {
    if (state.document === "config" || page.has_content !== false) {
      scopes.push(option("page:" + page.slug, page.title));
    }
  }
  byId("field-scope").hidden = !scopes.length;
  byId("editor-scope").replaceChildren(option("", text("allFields")), ...scopes);
  byId("editor-scope").value = state.scope;
  const fields = state.fieldData?.fields || [];
  const fieldRows = fields.map((field, index) => fieldRow(field, index, state.document));
  byId("field-list").replaceChildren(...(fieldRows.length ? fieldRows :
    [element("p", "small muted", text(state.fieldData ? "noFields" : "loading"))]));
  byId("field-pagination").hidden = state.offset === 0 && state.fieldData?.next_offset == null;
  byId("field-page").textContent = text("fieldPage", Math.floor(state.offset / FIELD_BATCH) + 1);
}

async function loadFields(activeDocument, offset = 0, scope = "") {
  const query = new URLSearchParams({document: activeDocument, offset, limit: FIELD_BATCH});
  if (scope === "shared-data") query.set("path", JSON.stringify(["data"]));
  if (scope.startsWith("page:")) {
    const slug = scope.slice(5);
    const pageIndex = state.project.pages.findIndex(page => page.slug === slug);
    query.set("path", JSON.stringify(["pages", activeDocument === "config" ? pageIndex : slug]));
  }
  const fields = await api(projectRoute(state.project.id, "/fields?") + query);
  if (fields.revision !== state.project.revision) {
    state.stale = true;
    throw new Error(text("stale"));
  }
  state.document = activeDocument;
  state.scope = scope;
  state.offset = offset;
  state.fieldData = fields;
  renderFields();
}

function safePreviewUrl(value) {
  if (!value) return "";
  const url = new URL(value, window.location.origin);
  return url.origin === window.location.origin && url.pathname.startsWith("/preview/") ? url.pathname : "";
}

function renderPreview(rebuildOptions = false) {
  if (!state.project) return;
  const pageSelect = byId("preview-page");
  const pages = state.project.pages || [];
  if (rebuildOptions) {
    pageSelect.replaceChildren(option("", text("index")), ...pages.map(page => option(page.slug, page.title)));
    pageSelect.value = state.previewPage;
  }
  const page = pages.find(item => item.slug === state.previewPage);
  let source = state.candidate?.preview_url || state.project.preview_url;
  if (page) {
    source = state.candidate ? source.replace(/index\.html$/, "pages/" + encodeURIComponent(page.slug) + "/index.html")
      : page.preview_url;
  }
  source = safePreviewUrl(source);
  const frame = byId("preview-frame");
  frame.title = text("frameTitle");
  if (source && source !== frame.getAttribute("src")) frame.src = source;
  const link = byId("open-preview");
  link.hidden = !source;
  if (source) link.href = source;
  else link.removeAttribute("href");
  const maintenance = byId("open-maintenance");
  const maintenanceUrl = safePreviewUrl((state.candidate || state.project).maintenance_preview_url);
  maintenance.hidden = !maintenanceUrl;
  if (maintenanceUrl) maintenance.href = maintenanceUrl;
  else maintenance.removeAttribute("href");
  const editor = new URL("/editor/", window.location.origin);
  editor.searchParams.set("project", state.project.id);
  editor.searchParams.set("lang", state.language);
  if (page) editor.searchParams.set("page", page.slug);
  byId("visual-editor").href = editor.href;
  byId("preview-state").textContent = text(state.candidate ? "draftPreview" : "activePreview");
  byId("preview-stage").dataset.width = state.mobile ? "mobile" : "desktop";
  byId("full-width").setAttribute("aria-pressed", String(!state.mobile));
  byId("mobile-width").setAttribute("aria-pressed", String(state.mobile));
  byId("draft-card").hidden = !state.candidate;
  const changed = state.candidate?.changed_pages || [];
  const rows = changed.map(slug => element("li", "", pages.find(item => item.slug === slug)?.title || slug));
  for (const row of rows) row.dir = "auto";
  byId("changed-pages").replaceChildren(...rows);
  byId("draft-summary").textContent = text(changed.length ? "changedSummary" : "sharedChanges");
}

function openProject(id) {
  if (state.busy || !keepOrDiscard()) return;
  run(async () => {
    setProject(await api(projectRoute(id)));
    await loadFields("content");
    byId("project-title").focus();
  }, "loadingProject");
}

function previewWidth(mobile) {
  state.mobile = mobile;
  renderPreview();
}

function applyLanguage(next) {
  state.language = next === "fa" ? "fa" : "en";
  document.documentElement.lang = state.language;
  document.documentElement.dir = state.language === "fa" ? "rtl" : "ltr";
  byId("interface-language").value = state.language;
  for (const node of document.querySelectorAll("[data-copy]")) node.textContent = text(node.dataset.copy);
  for (const node of document.querySelectorAll("[data-copy-aria]")) node.setAttribute("aria-label", text(node.dataset.copyAria));
  for (const node of document.querySelectorAll("[data-copy-placeholder]")) node.placeholder = text(node.dataset.copyPlaceholder);
  if (state.notice) notice(state.notice);
  if (state.dialogNotice) dialogNotice(state.dialogNotice);
  renderWorkspace();
  if (byId("create-dialog").open) renderCreateChoices();
}

byId("interface-language").addEventListener("change", event => {
  applyLanguage(event.target.value);
  try { localStorage.setItem("uipro-dashboard-language", state.language); } catch {}
});
byId("new-project").addEventListener("click", () => openCreate());
byId("browse-templates").addEventListener("click", () => openCreate());
window.attachCommandPicker(byId("workspace-commands"), () => [
  ...state.catalog.map(template => ({
    key: template.key,
    label: template.title,
    kind: text("commandTemplate"),
    search: [template.family, template.description].join(" "),
    run: () => openCreate(template.key)
  })),
  ...state.presets.map(preset => ({
    key: preset.key,
    label: presetCopy(preset, "title"),
    kind: text("commandSitePreset"),
    search: presetCopy(preset, "description"),
    run: () => openCreate("", preset.key)
  }))
]);
byId("close-create").addEventListener("click", () => byId("create-dialog").close());
byId("create-dialog").addEventListener("cancel", event => {
  if (state.busy) event.preventDefault();
});
byId("project-preset").addEventListener("change", chosenPreset);
byId("template-search").addEventListener("input", renderCatalog);
byId("template-family").addEventListener("change", renderCatalog);
byId("create-form").addEventListener("submit", event => {
  event.preventDefault();
  const name = byId("project-name").value.trim();
  if (!name) {
    errorMessage("create-error", text("nameRequired"));
    return;
  }
  if (!state.selections.length) {
    errorMessage("create-error", text("noneSelected"));
    return;
  }
  if (!keepOrDiscard()) return;
  const payload = {
    name, language: byId("project-language").value,
    templates: [...state.selections]
  };
  const brief = byId("project-brief").value.trim();
  const color = byId("project-color").value.trim();
  if (brief) payload.brief = brief;
  if (color) payload.brand_color = color;
  if (state.preset) payload.preset = state.preset;
  run(async () => {
    const project = await api("/api/projects", payload);
    byId("create-dialog").close();
    setProject(project);
    notice("created");
    try {
      await loadFields("content");
    } catch (error) {
      errorMessage("error", error.message);
      return;
    }
    byId("project-title").focus();
  }, "creating", "create-error");
});
byId("content-tab").addEventListener("click", () => run(() => loadFields("content")));
byId("config-tab").addEventListener("click", () => run(() => loadFields("config")));
byId("editor-scope").addEventListener("change", event => {
  const scope = event.target.value;
  run(() => loadFields(state.document, 0, scope));
});
byId("previous-fields").addEventListener("click", () => run(() =>
  loadFields(state.document, Math.max(0, state.offset - FIELD_BATCH), state.scope)));
byId("next-fields").addEventListener("click", () => run(() =>
  loadFields(state.document, state.fieldData.next_offset, state.scope)));
byId("discard-changes").addEventListener("click", () => {
  state.edits.clear();
  state.inputs.clear();
  state.candidate = null;
  errorMessage("error");
  notice("");
  renderFields();
  renderPreview();
  renderControls();
});
byId("editor-form").addEventListener("submit", event => {
  event.preventDefault();
  if (state.busy || !state.edits.size || state.candidate) return;
  if (state.edits.size > 32) {
    errorMessage("error", text("editLimit"));
    return;
  }
  const changes = [...state.edits.values()];
  if (changes.some(change => typeof change.value === "number" && !Number.isFinite(change.value))) {
    errorMessage("error", text("invalidNumber"));
    return;
  }
  run(async () => {
    state.candidate = await api(projectRoute(state.project.id, "/preview"), {revision: state.project.revision, changes});
    if (state.candidate.changed_pages?.length === 1) state.previewPage = state.candidate.changed_pages[0];
    renderPreview(true);
    notice("draftReady");
    byId("draft-title").tabIndex = -1;
    byId("draft-title").focus();
  }, "rendering");
});
byId("activate").addEventListener("click", () => run(async () => {
  const project = await api(projectRoute(state.project.id, "/activate"), {review_id: state.candidate.review_id});
  const selected = state.previewPage;
  setProject(project);
  state.previewPage = selected;
  renderPreview(true);
  await loadFields("content");
  notice("activated");
  byId("project-title").focus();
}, "activating"));
byId("show-active").addEventListener("click", () => {
  state.candidate = null;
  notice("");
  renderPreview();
  renderControls();
  byId("preview-title").tabIndex = -1;
  byId("preview-title").focus();
});
byId("rollback").addEventListener("click", () => {
  if (state.busy || !keepOrDiscard()) return;
  run(async () => {
    const project = await api(projectRoute(state.project.id, "/rollback"), {revision: state.project.revision});
    setProject(project);
    await loadFields("content");
    notice("restored");
    byId("project-title").focus();
  }, "restoring");
});
byId("preview-page").addEventListener("change", event => {
  state.previewPage = event.target.value;
  renderPreview();
});
byId("full-width").addEventListener("click", () => previewWidth(false));
byId("mobile-width").addEventListener("click", () => previewWidth(true));

let savedLanguage;
try { savedLanguage = localStorage.getItem("uipro-dashboard-language"); } catch {}
applyLanguage(savedLanguage);
run(async () => {
  const [session, catalog, projects] = await Promise.all([
    api("/api/session"), api("/api/catalog"), api("/api/projects")
  ]);
  state.token = session.token;
  state.catalog = catalog.templates;
  state.presets = catalog.presets || [];
  state.projects = projects.projects;
  const initial = state.projects[0];
  if (initial) {
    setProject(await api(projectRoute(initial.id)));
    await loadFields("content");
  } else {
    renderWorkspace();
  }
}, "loading");
