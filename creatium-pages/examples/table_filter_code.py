"""Каталог с самописной формой-фильтром (HTML-компонент + JS), глава 45.
Фильтры блоков читают только адресную строку (url_param), поэтому параметры может ставить любой код:
скрипт ЗАМЕНЯЕТ параметры своих полей (URLSearchParams.set/delete) — адрес не разрастается, как у штатной формы,
и сам предзаполняет поля из адреса. Это не заявка: правило «формы — в заявки» сюда не относится.
Таблица «Проекты домов» тестового сайта — как в table_filter_form.py. Запуск: python3 table_filter_code.py [папка]"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from creatium import *  # noqa: E402,F403

out = sys.argv[1] if len(sys.argv) > 1 else "."
T = "6af700bb0bd65b6efb0080d2"  # ID таблицы — замените на свой

HTML = """<div class="uf" data-url-filter>
  <div class="uf-title">[[uf_title]]</div>
  <div class="uf-group">
    <div class="uf-label">Тип</div>
    <div class="uf-pills">
      <label><input type="radio" name="kind" value=""><span>Любой</span></label>
      <label><input type="radio" name="kind" value="Дом"><span>Дом</span></label>
      <label><input type="radio" name="kind" value="Баня"><span>Баня</span></label>
      <label><input type="radio" name="kind" value="Гараж"><span>Гараж</span></label>
    </div>
  </div>
  <div class="uf-group">
    <div class="uf-label">Материал</div>
    <label class="uf-check"><input type="checkbox" name="material" value="Брус"> Брус</label>
    <label class="uf-check"><input type="checkbox" name="material" value="Газобетон"> Газобетон</label>
    <label class="uf-check"><input type="checkbox" name="material" value="Кирпич"> Кирпич</label>
  </div>
  <div class="uf-group uf-row">
    <label><span class="uf-label">Площадь от, м²</span><input type="number" name="min_area" min="0" step="10" placeholder="0"></label>
    <label><span class="uf-label">Цена до, ₽</span><input type="number" name="max_price" min="0" step="100000" placeholder="любая"></label>
  </div>
  <button type="button" class="uf-go" data-apply>Показать проекты</button>
  <button type="button" class="uf-reset" data-reset>Сбросить</button>
</div>"""

CSS = """.uf{background:#fff;border-radius:12px;padding:24px;display:flex;flex-direction:column;gap:18px}
.uf-label{display:block;font-size:12px;letter-spacing:.08em;text-transform:uppercase;opacity:.6;margin-bottom:8px}
.uf-pills{display:flex;flex-wrap:wrap;gap:8px}
.uf-pills input,.uf-check input{accent-color:#1f1b18}
.uf-pills input{position:absolute;opacity:0;pointer-events:none}
.uf-pills span{display:inline-block;padding:8px 14px;border:1px solid #d8d0c4;border-radius:999px;cursor:pointer;font-size:14px}
.uf-pills input:checked+span{background:#1f1b18;border-color:#1f1b18;color:#fff}
.uf-check{display:flex;align-items:center;gap:8px;font-size:15px;margin:4px 0;cursor:pointer}
.uf-row{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.uf-row input{width:100%;box-sizing:border-box;padding:10px 12px;border:1px solid #d8d0c4;border-radius:8px;font:inherit}
.uf-go,.uf-reset{padding:14px;border-radius:8px;border:0;font:inherit;font-size:15px;cursor:pointer}
.uf-go{background:#1f1b18;color:#fff}
.uf-reset{background:transparent;color:#1f1b18;text-decoration:underline;padding:4px}
.screen-xs .uf-row{grid-template-columns:1fr}"""

JS = """var box = el.querySelector('[data-url-filter]');
if (!box) return;
var inputs = box.querySelectorAll('input[name]');
var names = [];
inputs.forEach(function (i) { if (names.indexOf(i.name) < 0) names.push(i.name); });

/* предзаполнение из адреса: галочки — список через запятую */
var q = new URLSearchParams(location.search);
inputs.forEach(function (i) {
  var v = q.get(i.name);
  if (i.type === 'checkbox') {
    i.checked = v !== null && v.split(',').map(function (s) { return s.trim(); }).indexOf(i.value) >= 0;
  } else if (i.type === 'radio') {
    i.checked = (v || '') === i.value;
  } else if (v !== null) {
    i.value = v;
  }
});

function go(clear) {
  var q = new URLSearchParams(location.search);
  names.forEach(function (n) {
    var vals = [];
    if (!clear) {
      box.querySelectorAll('input[name="' + n + '"]').forEach(function (i) {
        var on = (i.type === 'checkbox' || i.type === 'radio') ? i.checked : true;
        var v = String(i.value).trim();
        if (on && v !== '') vals.push(v);
      });
    }
    if (vals.length) q.set(n, vals.join(', ')); else q.delete(n);
  });
  q.delete('page');
  var s = q.toString();
  location.href = location.pathname + (s ? '?' + s : '');
}
box.querySelector('[data-apply]').addEventListener('click', function () { go(false); });
box.querySelector('[data-reset]').addEventListener('click', function () { go(true); });
box.addEventListener('keydown', function (e) { if (e.key === 'Enter') go(false); });"""

filt = component("Фильтр по адресной строке", html=HTML, css=CSS, js=JS,
                 sources={"uf_title": [text("<strong>Подбор проекта</strong>", "p", size=20)]})

card = [
    bound_image(T, "photo", size=(800, 533), radius=8, pad=(0, 12)),
    bound_text([("title",)], T, "h3", size=20),
    bound_text([("kind",), " · ", ("material",), " · ", ("floors",), " эт. · ", ("area",), " м²"], T, "p", size=14),
    bound_text([("price",), " ₽"], T, "p", size=18, weight=600),
]
cards = blocks_set([card], table_id=T, cols=(2, None, 2, 1), gap=(20, 20), card_bg="#ffffff", card_radius=12,
                   card_pad=16, limit=50, empty="По этим условиям проектов нет",
                   filters=[tfilter("kind", "Равняется", url_param("kind")),
                            tfilter("material", "Один из вариантов", url_param("material")),
                            tfilter("area", ">=", url_param("min_area")),
                            tfilter("price", "<=", url_param("max_price"))],
                   order=[torder("price")])
sec = plain_section([
    text("Проекты домов", "h2", size=44, align="center", size_xs=32),
    grid([[filt], [cards]], widths=[32, 68], valign="top", paddings=30, wrap=True, wrap_sm=True),
], pad=(80, 80), bg="#f4f2ee")
save(sec, os.path.join(out, "table-filter-code-section.json"), top="SectionClear")
