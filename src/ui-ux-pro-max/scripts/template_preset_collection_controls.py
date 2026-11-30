"""Search and facet controls for a single rendered collection."""

from html import escape
import json

from template_locale import ui_copy, ui_language
from template_localized_value import localized_fallback
from template_preset_support import check_fields, text


COPY = {
    "es": ("Buscar en esta página", "Todo", "Borrar filtros", "Coincidencias: {count}",
           "Ningún registro coincide con la búsqueda.", "Esta colección está vacía."),
    "fr": ("Rechercher sur cette page", "Tout", "Effacer les filtres", "Résultats : {count}",
           "Aucun élément ne correspond à votre recherche.", "Cette collection est vide."),
    "en": ("Search this page", "All", "Clear filters", "Matching records: {count}",
           "No records match your search.", "This collection is empty."),
    "fa": ("جست‌وجو در این صفحه", "همه", "پاک کردن فیلترها", "تعداد نتایج: {count}",
           "موردی مطابق جست‌وجو پیدا نشد.", "این مجموعه خالی است."),
    "ar": ("البحث في هذه الصفحة", "الكل", "مسح عوامل التصفية", "عدد النتائج: {count}",
           "لا توجد نتائج مطابقة.", "هذه المجموعة فارغة."),
    "he": ("חיפוש בדף זה", "הכול", "ניקוי מסננים", "מספר תוצאות: {count}",
           "לא נמצאו תוצאות תואמות.", "האוסף הזה ריק."),
    "zh": ("搜索此页", "全部", "清除筛选", "匹配记录：{count}", "没有匹配的记录。", "此集合为空。"),
    "ja": ("このページを検索", "すべて", "絞り込みを解除", "一致する項目：{count} 件", "一致する項目がありません。", "項目がありません。"),
    "hi": ("इस पेज में खोजें", "सभी", "फ़िल्टर हटाएँ", "मिलते नतीजे: {count}",
           "कोई नतीजा नहीं मिला।", "यह संग्रह खाली है।"),
    "de": ("Diese Seite durchsuchen", "Alle", "Filter zurücksetzen", "Treffer: {count}",
           "Keine passenden Einträge.", "Diese Sammlung ist leer."),
}

SORT_COPY = {
    "en": ("Sort rows", "Source order", "Ascending", "Descending", "Reset table"),
    "fa": ("مرتب‌سازی ردیف‌ها", "ترتیب اصلی", "صعودی", "نزولی", "بازنشانی جدول"),
    "ar": ("ترتيب الصفوف", "الترتيب الأصلي", "تصاعدي", "تنازلي", "إعادة ضبط الجدول"),
    "he": ("מיון שורות", "סדר מקורי", "עולה", "יורד", "איפוס הטבלה"),
    "zh": ("行排序", "原始顺序", "升序", "降序", "重置表格"),
    "ja": ("行を並べ替え", "元の順序", "昇順", "降順", "表をリセット"),
    "hi": ("पंक्तियाँ क्रम में लगाएँ", "मूल क्रम", "आरोही", "अवरोही", "तालिका रीसेट करें"),
    "de": ("Zeilen sortieren", "Ursprüngliche Reihenfolge", "Aufsteigend", "Absteigend", "Tabelle zurücksetzen"),
    "es": ("Ordenar filas", "Orden original", "Ascendente", "Descendente", "Restablecer tabla"),
    "fr": ("Trier les lignes", "Ordre d’origine", "Croissant", "Décroissant", "Réinitialiser le tableau"),
}

CSS = """
.catalog-page [data-collection-record][hidden],
.template-preset [data-collection-record][hidden],
.template-preset-collection-controls form[hidden] { display: none !important; }
.template-preset-collection-controls form {
  display: flex; flex-wrap: wrap; align-items: end; gap: var(--ui-space-3);
}
.template-preset-collection-controls label {
  display: grid; gap: var(--ui-space-1); flex: 1 1 10rem; min-inline-size: 0;
  overflow-wrap: anywhere;
}
.template-preset-collection-controls :is(input, select, button) {
  font: inherit; padding: .5rem .65rem; min-block-size: 2.75rem; max-inline-size: 100%;
  min-inline-size: 0; border: 1px solid var(--ui-border);
  border-radius: var(--ui-control-radius); background: var(--ui-canvas); color: var(--ui-text);
}
.template-preset-collection-controls button { cursor: pointer; }
.template-preset-collection-controls button:hover { text-decoration: underline; }
.template-preset-collection-controls .collection-feedback { display: contents; }
.template-preset-collection-controls [data-collection-status] {
  flex: 1 0 100%; margin: 0; overflow-wrap: anywhere;
  font-size: .925rem; font-variant-numeric: tabular-nums;
}
.template-preset-collection-controls :is([data-collection-empty], [data-collection-state="no-match"] .collection-feedback) {
  padding: var(--ui-space-4, 1rem);
  border: 1px dashed var(--ui-border, var(--color-border));
  border-radius: var(--ui-panel-radius, .625rem);
  background: var(--ui-muted, var(--color-muted));
  color: var(--ui-muted-text, var(--color-muted-foreground));
}
.template-preset-collection-controls [data-collection-state="no-match"] .collection-feedback {
  display: flex; flex: 1 0 100%; flex-wrap: wrap; align-items: center; gap: var(--ui-space-2, .5rem);
}
.template-preset-collection-controls [data-collection-state="no-match"] [data-collection-status] {
  order: -1; flex: 1 1 14rem;
}
.catalog-table th[aria-sort] { box-shadow: inset 0 -2px var(--ui-action); }
@media (max-width: 26rem) {
  .template-preset-collection-controls label { flex-basis: 100%; }
}
"""

SORT_SCRIPT = r"""
(() => {
  function sortValue(cell) {
    const typed = cell.querySelector('[data-uipro-value]')?.dataset;
    const plain = Array.from(cell.childNodes)
      .filter(node => !node.matches?.('[data-motion-show-row]'))
      .map(node => node.textContent).join('').trim();
    if (typed?.uiproValue === 'money') return [typed.currency, Number(typed.rawValue)];
    if (typed?.uiproValue === 'number') return ['number', Number(typed.rawValue)];
    if (typed?.uiproValue === 'date' || typed?.uiproValue === 'timestamp') {
      return ['date', Date.parse(typed.rawValue)];
    }
    if (/^[+-]?\d+(?:\.\d+)?(?:e[+-]?\d+)?$/i.test(plain) && Number.isFinite(Number(plain))) {
      return ['number', Number(plain)];
    }
    return ['text', plain];
  }
  for (const sort of document.querySelectorAll('select[data-collection-sort]')) {
    const form = sort.form;
    const target = document.getElementById(form.getAttribute('aria-controls'));
    const rows = Array.from(target.querySelectorAll('[data-collection-record]'));
    const body = rows[0].parentElement;
    const related = new Map(rows.map(row => {
      const trigger = row.querySelector('[data-motion-show-row]');
      return [row, trigger ? document.getElementById(trigger.getAttribute('aria-controls')) : null];
    }));
    function reorder(order) {
      body.append(...order.flatMap(row => related.get(row) ? [row, related.get(row)] : [row]));
    }
    const headings = Array.from(body.closest('table').tHead.rows[0].cells);
    for (const heading of headings) {
      const arrow = document.createElement('span');
      arrow.className = 'collection-sort-arrow';
      arrow.setAttribute('aria-hidden', 'true');
      arrow.textContent = '↑';
      heading.append(arrow);
    }
    const alphabet = new Intl.Collator(sort.closest('label').lang, {numeric: true, sensitivity: 'base'});
    function sortRows() {
      for (const heading of headings) heading.removeAttribute('aria-sort');
      if (!sort.value) {
        reorder(rows);
        return;
      }
      const [column, direction] = sort.value.split(':');
      headings[column].setAttribute('aria-sort', direction);
      const order = direction === 'ascending' ? 1 : -1;
      const values = rows.map(row => ({row, key: sortValue(row.cells[column])}));
      values.sort((left, right) => {
        const [leftType, first] = left.key;
        const [rightType, second] = right.key;
        if (leftType !== rightType) return order * alphabet.compare(leftType, rightType);
        return order * (typeof first === 'number' ? first - second : alphabet.compare(first, second));
      });
      reorder(values.map(value => value.row));
    }
    sort.addEventListener('change', sortRows);
    form.addEventListener('reset', () => queueMicrotask(sortRows));
  }
})();
"""


SCRIPT = r"""
(() => {
  let locale;
  try {
    // The page language describes the records, even when the controls use fallback UI copy.
    locale = Intl.getCanonicalLocales(document.documentElement.lang)[0] || 'en';
  } catch (_) {
    locale = 'en';
  }
  const searchText = value => value.normalize('NFC').toLocaleLowerCase(locale)
    .normalize('NFC').replace(/\s+/g, ' ').trim();

  function localizedSearchValues(record) {
    const columns = record.dataset.collectionLocalizedSearch;
    if (!columns) return [];
    // Localized values have already been formatted by the preceding page script.
    return JSON.parse(columns).flatMap(column => {
      const cell = record.matches('tr') ? record.cells[column] : record.querySelector('.catalog-price');
      const value = cell?.querySelector('[data-uipro-value]');
      return value ? [value.textContent] : [];
    });
  }

  for (const form of document.querySelectorAll('[data-collection-controls]')) {
    const target = document.getElementById(form.getAttribute('aria-controls'));
    const query = form.querySelector('input');
    const facets = Array.from(form.querySelectorAll('[data-collection-facet]'));
    const status = form.querySelector('[data-collection-status]');
    const filterChips = target.dataset.sectionKind === 'products' && facets.length ? document.createElement('ul') : null;
    if (filterChips) {
      filterChips.className = 'motion-filter-chips';
      status.before(filterChips);
    }
    let activeFacets;
    const records = Array.from(target.querySelectorAll('[data-collection-record]'), node => ({
      node,
      fields: [...JSON.parse(node.dataset.collectionSearch), ...localizedSearchValues(node)].map(searchText),
      facets: JSON.parse(node.dataset.collectionFacets),
      detailsTrigger: node.querySelector('[data-motion-show-row]'),
    }));
    const number = new Intl.NumberFormat(status.lang);
    function update() {
      const term = query ? searchText(query.value) : '';
      let count = 0;
      for (const record of records) {
        const matches = (!term || record.fields.some(field => field.includes(term)))
          && facets.every((select, index) => !select.value || select.value === record.facets[index]);
        record.node.hidden = !matches;
        if (record.detailsTrigger) {
          const details = document.getElementById(record.detailsTrigger.getAttribute('aria-controls'));
          details.hidden = !matches || record.detailsTrigger.getAttribute('aria-expanded') !== 'true';
        }
        if (matches) count++;
      }
      form.dataset.collectionState = count ? 'matches' : 'no-match';
      const selectedFacets = JSON.stringify(facets.map(select => select.value));
      if (filterChips && selectedFacets !== activeFacets) {
        activeFacets = selectedFacets;
        const active = facets.filter(select => select.value).map(select => {
          const chip = document.createElement('li');
          const label = select.closest('label').querySelector('span').textContent;
          chip.textContent = `${label}: ${select.selectedOptions[0].textContent}`;
          return chip;
        });
        filterChips.replaceChildren(...active);
        filterChips.hidden = !active.length;
      }
      status.textContent = count
        ? `${status.dataset.count.replace('{count}', number.format(count))} / ${number.format(records.length)}`
        : status.dataset.noMatch;
    }
    form.addEventListener('submit', event => event.preventDefault());
    if (query) query.addEventListener('input', update);
    for (const facet of facets) facet.addEventListener('change', update);
    form.querySelector('button').addEventListener('click', () => {
      form.reset();
      update();
    });
    if (records.length) {
      form.hidden = false;
      update();
    }
  }
})();
"""


def _keys(values, field, is_key):
    if not isinstance(values, list) or any(not is_key(value) for value in values):
        raise ValueError(f"{field} must be an array of lowercase hyphenated keys.")
    if len(values) != len(set(values)):
        raise ValueError(f"{field} contains a duplicate key.")
    return values


def validate_definition(definition, field, is_key):
    if not is_key(definition.get("target")):
        raise ValueError(f"{field} needs a stable target section key.")
    search = _keys(definition.get("search_fields", []), f"{field}.search_fields", is_key)
    facets = _keys(definition.get("facets", []), f"{field}.facets", is_key)
    sort = _keys(definition.get("sort_fields", []), f"{field}.sort_fields", is_key)
    if not (search or facets or sort):
        raise ValueError(f"{field} needs a searchable field, a facet, or a sort field.")


def _row_fields(kind, rows, field):
    if not isinstance(rows, list):
        raise ValueError(f"{field} needs a rows array.")
    if kind == "table":
        if not rows or not isinstance(rows[0], list) or len(rows[0]) < 2:
            raise ValueError(f"{field} needs table headings.")
        return [f"column-{index}" for index in range(1, len(rows[0]) + 1)], rows[1:]
    return (["title", "price", "description"] if kind == "products" else ["title", "description"]), rows


def _record_attributes(record, searchable, selected_facets, localized_columns):
    def attribute(values):
        return escape(json.dumps(values, ensure_ascii=False), quote=True)

    localized = (f' data-collection-localized-search="{attribute(localized_columns)}"'
                 if localized_columns else "")
    return (
        f' data-collection-record="{record}" data-collection-search="{attribute(searchable)}"'
        f' data-collection-facets="{attribute(selected_facets)}"{localized}'
    )


def prepare_collections(definitions, presets, sections, is_key):
    """Bind authored facet values to original rows before rendering either section."""
    controls = {}
    bindings = {}
    targets = {item.get("key"): (item.get("kind"), item) for item in sections if is_key(item.get("key"))}
    targets.update({
        item["key"]: ("table", presets.get(item["key"])) for item in definitions if item["preset"] == "table"
    })
    for definition in definitions:
        if definition["preset"] != "collection-controls":
            continue
        key, target = definition["key"], definition["target"]
        field = f"content.presets.{key}"
        kind, collection = targets.get(target, (None, None))
        if kind not in {"table", "list", "products"} or not isinstance(collection, dict):
            raise ValueError(f"{field} targets an unknown table, list or product collection: {target!r}.")
        if target in bindings:
            raise ValueError(f"Collection {target!r} already has controls.")
        payload = presets.get(key)
        check_fields(payload, ("title", "records"), ("facet_labels",), field)
        names, rows = _row_fields(kind, collection.get("rows"), f"Collection {target!r}")
        search_fields = definition.get("search_fields", [])
        if any(name not in names for name in search_fields):
            raise ValueError(f"{field} refers to an unknown searchable field in {target!r}.")
        sort_fields = definition.get("sort_fields", [])
        if sort_fields and (kind != "table" or any(name not in names for name in sort_fields)):
            raise ValueError(f"{field}.sort_fields must name columns in the target table {target!r}.")
        sort_columns = [names.index(name) for name in sort_fields]
        sorting = [(column, text(collection["rows"][0][column], f"{target}.sort_fields"))
                   for column in sort_columns]
        columns = [names.index(name) for name in search_fields]
        facet_keys = definition.get("facets", [])
        labels = payload.get("facet_labels", {})
        check_fields(labels, facet_keys, field=f"{field}.facet_labels")
        for facet, label in labels.items():
            check_fields(label, ("label", "options"), field=f"{field}.facet_labels.{facet}")
            text(label["label"], f"{field}.facet_labels.{facet}.label")
            options = label["options"]
            if not isinstance(options, dict) or any(not is_key(value) for value in options):
                raise ValueError(f"{field}.facet_labels.{facet}.options needs stable value keys.")
            for value, option_label in options.items():
                text(option_label, f"{field}.facet_labels.{facet}.options.{value}")
        records = payload["records"]
        if not isinstance(records, list) or len(records) != len(rows):
            raise ValueError(f"{field}.records needs one record per target row, in source order.")
        identifiers = set()
        attributes = []
        for index, (record, row) in enumerate(zip(records, rows)):
            slot = f"{field}.records[{index}]"
            check_fields(record, ("id",), ("facets",), slot)
            identifier = record["id"]
            if not is_key(identifier) or identifier in identifiers:
                raise ValueError(f"{slot}.id must be a unique lowercase hyphenated key.")
            identifiers.add(identifier)
            selected = record.get("facets", {})
            check_fields(selected, facet_keys, field=f"{slot}.facets")
            for facet, value in selected.items():
                if not is_key(value) or value not in labels[facet]["options"]:
                    raise ValueError(f"{slot}.facets.{facet} names an unknown facet value.")
            if not isinstance(row, list) or len(row) != len(names):
                raise ValueError(f"Collection {target!r} row {index + 1} must have {len(names)} fields.")
            searchable = [
                localized_fallback(row[column], f"{target}.rows[{index}][{column}]")
                if isinstance(row[column], dict) else str(row[column])
                for column in columns
            ]
            localized_columns = [column for column in columns if isinstance(row[column], dict)]
            attributes.append(_record_attributes(
                identifier, searchable, [selected[facet] for facet in facet_keys], localized_columns,
            ))
        controls[key] = (target, bool(search_fields), [labels[facet] for facet in facet_keys], sorting, bool(rows))
        bindings[target] = attributes
    return controls, bindings


def render(binding, rtl):
    target, searchable, facets, sorting, has_records = binding
    search, all_label, clear, count, no_match, empty = (escape(label) for label in ui_copy(rtl, COPY))
    language = ui_language(rtl)
    if not has_records:
        return f'<p lang="{language}" data-collection-empty data-state="empty">{empty}</p>'
    query = (f'<label lang="{language}"><span>{search}</span><input type="search" autocomplete="off"></label>'
             if searchable else "")
    selects = []
    for facet in facets:
        label = escape(facet["label"])
        options = "".join(
            f'<option value="{value}">{escape(name)}</option>' for value, name in facet["options"].items()
        )
        selects.append(f'<label><span>{label}</span><select data-collection-facet>'
                       f'<option value="" lang="{language}">{all_label}</option>{options}</select></label>')
    if sorting:
        sort_label, original, ascending, descending, clear = (escape(label) for label in ui_copy(rtl, SORT_COPY))
        options = "".join(
            f'<option value="{column}:{direction}">{heading} ({label})</option>'
            for column, heading in sorting
            for direction, label in (("ascending", ascending), ("descending", descending))
        )
        selects.append(f'<label lang="{language}"><span>{sort_label}</span><select data-collection-sort>'
                       f'<option value="">{original}</option>{options}</select></label>')
    return (
        f'<form data-collection-controls aria-controls="template-section-{target}" hidden>'
        f'{query}{"".join(selects)}<div class="collection-feedback">'
        f'<button type="button" lang="{language}">{clear}</button>'
        f'<p data-collection-status data-count="{count}" data-no-match="{no_match}" '
        f'lang="{language}" role="status"></p></div></form>'
    )
