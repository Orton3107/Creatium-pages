"""Тест всех 17 типов настроек HTML-компонента и подключения к таблице (гл. 4, 11; проверено на сайте 13.11.2026).
Запуск: python3 settings_all_types.py — кладёт settings-all-types-section.json рядом.
Два компонента (формат данных v0.2 и v0.1) выводят каждую настройку через {{x}}, а на сайте JS печатает params и data.
T — id таблицы «Товары» тестового сайта; для своего сайта замените id и колонки."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from creatium import *
T = "6af2f94d6d042cdefb037d93"
dyn = {"datamix": {"ast": V}, "children": [
    {"type": "Code", "code": "promo="},
    {"type": "Variable", "variable": {"target": "string", "source": "get-parameter", "id": "promo", "fallback": "нет"}}]}
VARS = [
    var("s_string", "Строка", "string", "привет", js=True),
    var("s_text", "Многострочный", "textarea", "строка1\nстрока2", js=True),
    var("s_dyn", "Строка с переменными", "dynamicstring", dyn, js=True),
    var("s_num", "Число", "number", 7, js=True, min=0, max=20),
    var("s_chk", "Галочка", "checkbox", True, js=True),
    var("s_sel", "Выпадающий", "select", "b", js=True, values={"a": "Альфа", "b": "Бета", "c": "Гамма"}),
    var("s_btn", "Кнопки", "btngroup", "x", js=True, values={"x": "Икс", "y": "Игрек"}),
    var("s_radio", "Переключатели", "radiolist", "r2", js=True, values={"r1": "Один", "r2": "Два"}),
    var("s_cbl", "Галочки", "checkboxlist", ["c1", "c3"], js=True, values={"c1": "Первая", "c2": "Вторая", "c3": "Третья"}),
    var("s_color", "Цвет свой", "color", color("#e06030"), js=True),
    var("s_colorg", "Цвет сайта", "color", color(source="global"), js=True),
    var("s_font", "Шрифт", "font", "font-header", js=True),
    var("s_img", "Картинка", "image", {"datamix": {"img": V}, "file": "//s.platformalp.ru/img/icons-simple-solid/77--blue.png", "size": [256, 256]}, js=True),
    var("s_info", "Подсказка", "info", message="<b>Текст подсказки</b> с <i>HTML</i>"),
    var("s_q1", "Колонка", "queryfieldone", "name_item", js=True, tab="data"),
    var("s_qm", "Колонки", "queryfieldmany", ["name_item", "price_item"], js=True, tab="data"),
    var("s_formula", "Формула", "formula", "2 * 21", js=True),
    var("s_scen", "Сценарий", "scenariopicker", None, js=True),
]
rows = "\n".join(f'<tr><td>{v["macros"]}</td><td class="v">{{{{{v["macros"]}}}}}</td></tr>' for v in VARS if v["type"] != "info")
HTML = f'''<div class="at">
<h4>{{{{_uid}}}} · prod={{{{_is_production}}}} · colorside={{{{_colorside}}}}</h4>
<table>{rows}
<tr><td>s_info</td><td class="v">{{{{s_info}}}}</td></tr>
<tr><td>typeof data</td><td class="v">{{{{typeof data}}}}</td></tr>
<tr><td>typeof table</td><td class="v">{{{{typeof table}}}}</td></tr>
<tr><td>s_color.a_set(.3)</td><td class="v">{{{{s_color.a_set(0.3)}}}}</td></tr>
<tr><td>Array.isArray(s_cbl)</td><td class="v">{{{{Array.isArray(s_cbl)}}}}</td></tr>
<tr><td>typeof s_scen</td><td class="v">{{{{typeof s_scen}}}} {{{{JSON.stringify(s_scen)}}}}</td></tr>
<tr><td>typeof s_formula</td><td class="v">{{{{typeof s_formula}}}}</td></tr>
<tr><td>typeof s_q1 / s_qm</td><td class="v">{{{{typeof s_q1}}}} / {{{{typeof s_qm}}}} {{{{JSON.stringify(s_qm)}}}}</td></tr>
</table>
<pre class="js-out">JS не выполнялся</pre>
</div>'''
CSS = '''.at { font: 13px/1.4 monospace; color: {{_textcolor}}; }
.at table { border-collapse: collapse; width: 100%; }
.at td { border: 1px solid rgba(127,127,127,.4); padding: 2px 6px; vertical-align: top; }
.at .v { word-break: break-all; }
.at h4 { margin: 0 0 6px; font: bold 14px monospace; color: {{s_color}}; font-family: {{s_font}}; }
.at pre { white-space: pre-wrap; word-break: break-all; background: rgba(127,127,127,.1); padding: 8px; }'''
JS = r'''
var out = {};
Object.keys(params).forEach(function (k) {
  var v = params[k], t = typeof v, s;
  try { s = (v && typeof v.evaluate === 'function') ? 'evaluate()=' + JSON.stringify(v.evaluate()) : JSON.stringify(v); } catch (e) { s = 'ERR ' + e.message; }
  if (t === 'object' && v && typeof v.evaluate !== 'function') s += ' | String()=' + String(v) + ' | ctor=' + (v.constructor && v.constructor.name) + ' | keys=' + Object.keys(v).join(',');
  out[k] = t + ': ' + s;
});
var d = (typeof data === 'undefined') ? 'undefined' : (data === null ? 'null' : JSON.stringify({columns: data.columns, rows: (data.rows || []).slice(0, 2), keys: Object.keys(data), n: (data.rows || []).length}));
el.querySelector('.js-out').textContent = 'params:\n' + Object.keys(out).map(function (k) { return k + ' = ' + out[k]; }).join('\n') + '\n\ndata: ' + d +
  '\n\nlocals: page=' + (typeof page) + ' el=' + (el && el.className) + ' state=' + (typeof state) + ' $=' + (typeof $);
'''
tabs = panel_tabs(("main", "Главные"), ("data", "Таблица"))
q = {"from": T, "limit": 3, "order": [{"field": "price_item", "type": "desc", "formula": ""}]}
c2 = component("ВСЕ ТИПЫ v0.2", HTML, CSS, JS, variables=VARS, tab_list=tabs, query=q, query_scheme="v0.2")
c1 = component("ВСЕ ТИПЫ v0.1", HTML, CSS, JS, variables=VARS, tab_list=tabs, query=q, query_scheme="v0.1")
sec = plain_section([text("ТЕСТ: все типы настроек (v0.2 сверху, v0.1 снизу)", "h3", size=20), c2, c1], pad=(30, 30))
save(sec, "settings-all-types-section.json")
