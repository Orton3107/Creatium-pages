"""Эталон вкладки CDN (проверено на сайте 13.11.2026): таблица записей из «Базы данных» на библиотеке Tabulator 6.3.0 (CSS и JS из CDN).
Данные — подключение компонента к таблице (component(query=…)), колонки — настройка «Список колонок».
Запуск: python3 cdn_table.py — кладёт cdn-table-section.json и cdn-table.json рядом.
T — id таблицы «Товары» тестового сайта; для своего сайта замените id и колонки по умолчанию."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from creatium import *

T = "6af2f94d6d042cdefb037d93"
TAB = "https://cdn.jsdelivr.net/npm/tabulator-tables@6.3.0/dist"

HTML = """<div class="only-for-editor"></div>
<div class="dt-wrap">
  <div class="dt-stub">Таблица «{{_uid}}» строится скриптом на опубликованной странице: колонки {{cols}}, по {{page_size}} строк на странице.</div>
  <div class="dt"></div>
</div>"""

CSS = """.dt-wrap { border-radius: {{radius}}px; overflow: hidden; }
.dt-stub { display: none; padding: 24px; border: 1px dashed rgba(127,127,127,.5); border-radius: {{radius}}px;
  font-size: 14px; color: {{_textcolor}}; }
.only-for-editor ~ .dt-wrap .dt-stub { display: block; }
.dt { border: 0; font-size: {{font_size}}px; background: transparent; }
.dt .tabulator-header, .dt .tabulator-header .tabulator-col { background: {{head_bg}}; color: {{head_bg.l_inv(1)}}; border-color: {{head_bg.l_inv(0.15)}}; }
.dt .tabulator-header .tabulator-col.tabulator-sortable.tabulator-col-sorter-element:hover,
.dt .tabulator-header .tabulator-col.tabulator-sortable:hover { background: {{head_bg.a_set(0.85)}}; }
.dt .tabulator-header .tabulator-col .tabulator-col-sorter .tabulator-arrow { border-bottom-color: {{head_bg.l_inv(0.5)}}; }
.dt .tabulator-header .tabulator-col input { color: #333; background: #fff; border: 0; border-radius: 4px; padding: 4px 6px; }
.dt .tabulator-row { background: transparent; }
.dt .tabulator-row.tabulator-row-even { background: {{stripe.a_set(0.06)}}; }
.dt .tabulator-row:hover { background: {{stripe.a_set(0.14)}} !important; }
.dt .tabulator-cell img { border-radius: 6px; object-fit: cover; }
.dt .tabulator-footer { background: {{head_bg.a_set(0.06)}}; border-top: 0; }
"""
JS = r"""
var box = el.querySelector('.dt');
if (typeof Tabulator === 'undefined') { box.textContent = 'Библиотека Tabulator не загрузилась (вкладка CDN).'; return; }
if (!data || !data.rows) { box.textContent = 'Нет подключения к таблице'; return; }
var price = /price|cost|sum/;
var columns = (data.columns || []).map(function (c) {
  var id = c.id || c.key;
  var col = { title: c.name, field: id, headerFilter: params.filter ? 'input' : false, minWidth: 90, vertAlign: 'middle' };
  if (c.type === 'image' || /photo|image|img/.test(id)) {
    col.formatter = 'image'; col.formatterParams = { height: '56px', width: '56px' };
    col.headerFilter = false; col.headerSort = false; col.width = 110; col.minWidth = 110; col.hozAlign = 'center';
  } else if (c.type === 'number') {
    col.sorter = 'number'; col.hozAlign = 'right';
    col.formatter = 'money';
    col.formatterParams = { thousand: ' ', decimal: ',', precision: false, symbol: price.test(id) ? ' ₽' : '', symbolAfter: true };
    if (params.filter) { col.headerFilter = 'number'; col.headerFilterFunc = '<='; col.headerFilterPlaceholder = '≤'; }
  } else if (/url|link|href/.test(id)) {
    col.formatter = 'link'; col.formatterParams = { target: '_blank' };
  }
  return col;
});
new Tabulator(box, {
  data: data.rows,
  columns: columns,
  layout: params.layout,
  height: params.height > 0 ? params.height + 'px' : false,
  pagination: params.page_size > 0,
  paginationSize: params.page_size || 10,
  placeholder: 'Нет записей',
  locale: 'ru',
  langs: { ru: { pagination: { first: '«', first_title: 'Первая', last: '»', last_title: 'Последняя',
                               prev: '‹', prev_title: 'Назад', next: '›', next_title: 'Вперёд',
                               page_size: 'Строк', page_title: 'Страница', counter: { showing: 'Показаны', of: 'из', rows: 'строк', pages: 'стр.' } },
                 headerFilters: { default: 'фильтр…' } } }
});
"""

VARS = [
    var("cols", "Колонки таблицы", "queryfieldmany", ["name_item", "price_item", "photo_item"], js=True),
    var("page_size", "Строк на странице (0 — без страниц)", "number", 5, js=True, min=0, max=50),
    var("height", "Высота таблицы, px (0 — по содержимому)", "number", 0, js=True, min=0, max=1000),
    var("layout", "Ширина колонок", "select", "fitColumns", js=True,
        values={"fitColumns": "Растянуть на всю ширину", "fitData": "По содержимому", "fitDataStretch": "По содержимому + последняя тянется"}),
    var("filter", "Фильтры в заголовках", "checkbox", True, js=True),
    var("font_size", "Размер текста", "number", 15, min=11, max=22, tab="look"),
    var("radius", "Скругление", "number", 12, min=0, max=40, tab="look"),
    var("head_bg", "Фон заголовка", "color", color("#1f1b18"), tab="look"),
    var("stripe", "Цвет полос и наведения", "color", color(source="global"), tab="look"),
]

table = component("Таблица записей (Tabulator)", HTML, CSS, JS, variables=VARS,
                  tab_list=panel_tabs(("main", "Таблица"), ("look", "Оформление")),
                  cdn=[f"{TAB}/css/tabulator.min.css", f"{TAB}/js/tabulator.min.js"],
                  query={"from": T, "limit": 100})
save(table, "cdn-table.json")
save(plain_section([text("Каталог таблицей", "h2", size=32), text("Данные — таблица «Товары», вывод — библиотека Tabulator из CDN.", "p", size=16), table],
                   pad=(60, 60)), "cdn-table-section.json")
