"""Поиск по таблице с переходом на шаблонную страницу записи (проверено на сайте 524811, 01.12.2026).
HTML-компонент подключён к таблице (component(query=…)): все строки приходят в data.rows, поиск — в браузере
по названию и доп. колонкам (несколько слов — все должны встретиться, ё = е), выпадающий список с фото и ценой,
стрелки/Enter/Esc, переход по адресу /%slug% из ЧПУ-колонки. Колонки и адрес — в панели компонента.
Шаблонная страница: «Набор блоков» с фильтром slug = url_param("slug"), limit 1 (гл. 6, «Картинка»).
Таблица «Проекты домов» тестового сайта: title, kind, material, floors, area, price, photo, slug (ЧПУ).
ЧПУ-колонка и шаблонная страница (параметр адреса slug, ЧПУ из колонки slug) создаются в кабинете.
Файлы: search-component.json (компонент), search-section.json (секция страницы поиска),
project-section.json (секция шаблонной страницы). Запуск: python3 table_search.py [папка]"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from creatium import *  # noqa: E402,F403

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
T = "6af700bb0bd65b6efb0080d2"  # ID таблицы «Проекты домов» — замените на свой

HTML = """<div class="only-for-editor"></div>
<div class="cs" data-search>
  <div class="cs-box">
    <svg class="cs-ico" viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><circle cx="11" cy="11" r="7" fill="none" stroke="currentColor" stroke-width="2"/><path d="M20 20l-4-4" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>
    <input class="cs-input" type="text" autocomplete="off" spellcheck="false" placeholder="{{placeholder}}" aria-label="{{placeholder}}" role="combobox" aria-expanded="false" aria-autocomplete="list">
    <button class="cs-clear" type="button" aria-label="Очистить">&times;</button>
  </div>
  <div class="cs-list" role="listbox"></div>
  <div class="cs-demo">
    <div class="cs-item"><span class="cs-thumb"></span><span class="cs-body"><span class="cs-name">Дом «Сосна»</span><span class="cs-meta">Дом · Брус</span></span><span class="cs-price">3 900 000{{price_suffix}}</span></div>
    <div class="cs-item"><span class="cs-thumb"></span><span class="cs-body"><span class="cs-name">Дом «Кедр»</span><span class="cs-meta">Дом · Брус</span></span><span class="cs-price">6 200 000{{price_suffix}}</span></div>
    <div class="cs-note">Пример выдачи. Поиск работает на опубликованной странице.</div>
  </div>
</div>"""

CSS = """.cs { position: relative; max-width: {{max_width}}px; margin: 0 auto; }
.cs-box { display: flex; align-items: center; gap: 10px; height: {{height}}px; padding: 0 14px 0 18px;
  background: {{field_bg}}; color: {{field_bg.l_inv(1)}}; border: 1px solid {{field_bg.l_inv(0.18)}};
  border-radius: {{radius}}px; box-sizing: border-box; transition: border-color .2s, box-shadow .2s; }
.cs-box:focus-within { border-color: {{accent}}; box-shadow: 0 0 0 3px {{accent.a_set(0.18)}}; }
.cs-ico { flex: none; opacity: .55; }
.cs-input { flex: 1; min-width: 0; height: 100%; border: 0; outline: 0; background: transparent; color: inherit;
  font: inherit; font-size: 17px; padding: 0; }
.cs-input::placeholder { color: inherit; opacity: .5; }
.cs-clear { flex: none; display: none; width: 32px; height: 32px; border: 0; border-radius: 50%; cursor: pointer;
  background: transparent; color: inherit; font-size: 22px; line-height: 1; opacity: .5; }
.cs-clear:hover { opacity: 1; background: {{field_bg.l_inv(0.08)}}; }
.cs.has-value .cs-clear { display: block; }
.cs-list, .cs-demo { position: absolute; left: 0; right: 0; top: calc(100% + 8px); z-index: 50; display: none;
  max-height: 420px; overflow-y: auto; padding: 6px; box-sizing: border-box;
  background: {{field_bg}}; color: {{field_bg.l_inv(1)}}; border-radius: {{radius}}px;
  box-shadow: 0 16px 40px rgba(0,0,0,.16), 0 0 0 1px {{field_bg.l_inv(0.1)}}; }
.cs.open .cs-list { display: block; }
.only-for-editor + .cs .cs-demo { display: block; position: static; margin-top: 8px; }
.cs-item { display: flex; align-items: center; gap: 12px; padding: 8px 10px; border-radius: 8px; cursor: pointer;
  text-decoration: none; color: inherit; }
.cs-item:hover, .cs-item.active { background: {{accent.a_set(0.1)}}; }
.cs-thumb { flex: none; width: 56px; height: 40px; border-radius: 6px; background: {{field_bg.l_inv(0.1)}}; display: block; object-fit: cover; }
.cs-body { flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 2px; }
.cs-name { font-size: 16px; font-weight: 600; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.cs-name mark { background: {{accent.a_set(0.25)}}; color: inherit; border-radius: 2px; }
.cs-meta { font-size: 13px; opacity: .6; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.cs-price { flex: none; font-size: 15px; font-weight: 600; white-space: nowrap; }
.cs-empty, .cs-note { padding: 14px 12px; font-size: 14px; opacity: .6; }
.screen-xs .cs-price { display: none; }
.screen-xs .cs-input { font-size: 16px; }"""

JS = r"""
var root = el.querySelector('[data-search]');
if (!root) return;
var input = root.querySelector('.cs-input');
var list = root.querySelector('.cs-list');
var clearBtn = root.querySelector('.cs-clear');
var rows = (data && data.rows) ? data.rows : [];

function str(v) { return v === null || v === undefined ? '' : String(v); }
function norm(s) { return str(s).toLowerCase().replace(/ё/g, 'е').replace(/[«»"']/g, '').replace(/\s+/g, ' ').trim(); }
/* сущности собираются из частей: сайт раскодирует их прямо в тексте скрипта */
var Q = '&' + 'quot;';
function esc(s) { var d = document.createElement('div'); d.textContent = str(s); return d.innerHTML.replace(/"/g, Q); }
function imgUrl(v) {
  if (!v) return '';
  if (typeof v === 'object') v = v.file || v.url || '';
  v = str(v).split('#')[0];
  return v.indexOf('//') === 0 ? 'https:' + v : v;
}
function money(v) {
  if (v === '' || v === null || v === undefined) return '';
  var n = Number(v);
  return (isNaN(n) ? str(v) : n.toLocaleString('ru-RU')) + str(params.price_suffix);
}
function link(row) {
  var slug = str(row[params.slug_col]).trim();
  if (!slug) return '';
  return str(params.url_tpl || '/%slug%').replace('%slug%', encodeURIComponent(slug));
}
function highlight(text, q) {
  var i = norm(text).indexOf(q);
  if (!q || i < 0 || norm(text).length !== str(text).toLowerCase().length) return esc(text);
  return esc(text.slice(0, i)) + '<mark>' + esc(text.slice(i, i + q.length)) + '</mark>' + esc(text.slice(i + q.length));
}

var extra = [].concat(params.extra_cols || []).filter(function (c) { return c && c !== '...'; });
var index = rows.map(function (r) {
  var parts = [r[params.name_col]].concat(extra.map(function (c) { return r[c]; }));
  return { row: r, name: norm(r[params.name_col]), all: norm(parts.join(' ')) };
});

var found = [], active = -1;

function render(q) {
  var qn = norm(q);
  root.classList.toggle('has-value', q.length > 0);
  if (qn.length < (params.min_chars || 1)) { close(); return; }
  var words = qn.split(' ');
  found = index.filter(function (it) {
    return words.every(function (w) { return it.all.indexOf(w) >= 0; });
  }).sort(function (a, b) {
    var pa = a.name.indexOf(qn) === 0 ? 0 : a.name.indexOf(qn) > 0 ? 1 : 2;
    var pb = b.name.indexOf(qn) === 0 ? 0 : b.name.indexOf(qn) > 0 ? 1 : 2;
    return pa - pb;
  }).slice(0, params.limit || 6);
  active = found.length ? 0 : -1;
  if (!found.length) {
    list.innerHTML = '<div class="cs-empty">' + esc(params.empty_text) + '</div>';
  } else {
    list.innerHTML = found.map(function (it, i) {
      var r = it.row, img = imgUrl(r[params.img_col]);
      var meta = extra.map(function (c) { return str(r[c]); }).filter(Boolean).join(' · ');
      return '<a class="cs-item' + (i === active ? ' active' : '') + '" role="option" data-i="' + i + '" href="' + esc(link(r) || '#') + '"' +
        (params.new_tab ? ' target="_blank" rel="noopener"' : '') + '>' +
        (img ? '<img class="cs-thumb" src="' + esc(img) + '" alt="" loading="lazy">' : '<span class="cs-thumb"></span>') +
        '<span class="cs-body"><span class="cs-name">' + highlight(str(r[params.name_col]), qn) + '</span>' +
        (meta ? '<span class="cs-meta">' + esc(meta) + '</span>' : '') + '</span>' +
        (params.price_col ? '<span class="cs-price">' + esc(money(r[params.price_col])) + '</span>' : '') + '</a>';
    }).join('');
  }
  root.classList.add('open');
  input.setAttribute('aria-expanded', 'true');
}
function close() {
  root.classList.remove('open');
  input.setAttribute('aria-expanded', 'false');
  active = -1;
}
function setActive(i) {
  var items = list.querySelectorAll('.cs-item');
  if (!items.length) return;
  active = (i + items.length) % items.length;
  items.forEach(function (n, k) { n.classList.toggle('active', k === active); });
  items[active].scrollIntoView({ block: 'nearest' });
}
function go(i) {
  var it = found[i];
  if (!it) return;
  var url = link(it.row);
  if (!url) return;
  if (params.new_tab) window.open(url, '_blank'); else location.href = url;
}

var timer;
input.addEventListener('input', function () {
  clearTimeout(timer);
  timer = setTimeout(function () { render(input.value); }, 120);
});
input.addEventListener('focus', function () { if (input.value) render(input.value); });
input.addEventListener('keydown', function (e) {
  if (e.key === 'ArrowDown') { e.preventDefault(); if (!root.classList.contains('open')) render(input.value); else setActive(active + 1); }
  else if (e.key === 'ArrowUp') { e.preventDefault(); setActive(active - 1); }
  else if (e.key === 'Enter') { e.preventDefault(); go(active < 0 ? 0 : active); }
  else if (e.key === 'Escape') { close(); }
});
list.addEventListener('click', function (e) {
  var a = e.target.closest('.cs-item');
  if (!a) return;
  if (a.getAttribute('href') === '#') e.preventDefault();
});
list.addEventListener('mousemove', function (e) {
  var a = e.target.closest('.cs-item');
  if (a && Number(a.dataset.i) !== active) setActive(Number(a.dataset.i));
});
clearBtn.addEventListener('click', function () { input.value = ''; render(''); input.focus(); });
document.addEventListener('click', function (e) { if (!root.contains(e.target)) close(); });
"""

VARS = [
    var("info", "", "info", tab="data",
        message="Компонент подключён к таблице (вкладка «Данные» в коде компонента). Здесь выберите колонки: "
                "по названию ищем, по ЧПУ строим ссылку на шаблонную страницу записи."),
    var("name_col", "Колонка названия", "queryfieldone", "title", js=True, tab="data"),
    var("slug_col", "Колонка ЧПУ (адрес записи)", "queryfieldone", "slug", js=True, tab="data"),
    var("img_col", "Колонка картинки", "queryfieldone", "photo", js=True, tab="data"),
    var("price_col", "Колонка цены", "queryfieldone", "price", js=True, tab="data"),
    var("extra_cols", "Ещё искать по колонкам (выводятся подписью)", "queryfieldmany", ["kind", "material"],
        js=True, tab="data"),
    var("url_tpl", "Адрес страницы записи (%slug% — значение ЧПУ)", "string", "/%slug%", js=True),
    var("placeholder", "Подсказка в поле", "string", "Найти проект: «Сосна», баня, кирпич…"),
    var("limit", "Сколько результатов показывать", "number", 6, js=True, min=1, max=30),
    var("min_chars", "Искать от символов", "number", 1, js=True, min=1, max=5),
    var("empty_text", "Текст, если ничего не найдено", "string", "Ничего не найдено", js=True),
    var("price_suffix", "После цены", "string", " ₽", js=True),
    var("new_tab", "Открывать в новой вкладке", "checkbox", False, js=True),
    var("accent", "Акцентный цвет", "color", color(source="global"), tab="look"),
    var("field_bg", "Фон поля и списка", "color", color("#ffffff"), tab="look"),
    var("radius", "Скругление, px", "number", 12, min=0, max=40, tab="look"),
    var("height", "Высота поля, px", "number", 56, min=40, max=80, tab="look"),
    var("max_width", "Максимальная ширина, px", "number", 720, min=280, max=1200, tab="look"),
]

QUERY = {"from": T, "limit": 500, "limit_dev": 500, "order": [torder("title")]}

search = component("Поиск по таблице", HTML, CSS, JS, variables=VARS,
                   tab_list=panel_tabs(("main", "Главные"), ("data", "Данные"), ("look", "Оформление")),
                   query=QUERY)
save(search, os.path.join(OUT, "search-component.json"), top="WidgetMetaHtml")

save(plain_section([
    text("Поиск проекта", "h2", size=44, size_xs=32, align="center"),
    text("Начните вводить название, тип или материал — выберите проект из списка.", "p", size=18, align="center"),
    search,
], pad=(80, 220), pad_xs=(50, 200), bg="#f4f2ee"), os.path.join(OUT, "search-section.json"), top="SectionClear")

# ---- шаблонная страница: одна запись по параметру slug (ЧПУ из адреса /<slug>) ----
card = [
    bound_image(T, "photo", size=(800, 533), radius=12, pad=(0, 20)),
    bound_text([("title",)], T, "h1", size=44, size_xs=32),
    bound_text([("kind",), " · ", ("material",), " · ", ("floors",), " эт. · ", ("area",), " м²"], T, "p", size=18),
    bound_text([("price",), " ₽"], T, "p", size=28, weight=600),
    button("Оставить заявку", radius=8),
]
proj = blocks_set([card], table_id=T, cols=(1, None, None, None), empty="Проект не найден",
                  filters=[tfilter("slug", "Равняется", url_param("slug"))], limit=1, ignore_empty=False)
save(plain_section([proj], pad=(60, 80), bg="#ffffff"), os.path.join(OUT, "project-section.json"), top="SectionClear")
