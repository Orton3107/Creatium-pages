"""Каталог товаров из таблицы «Товары»: секция с блоками, блок повторяется по записям таблицы.
Колонки таблицы: title, name_item (название), price_item (цена), photo_item (фото).
Запуск: python3 products_table.py [папка]"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from creatium import *  # noqa: E402,F403

out = sys.argv[1] if len(sys.argv) > 1 else "."
TABLE = "6af2f94d6d042cdefb037d93"  # ID таблицы «Товары» тестового сайта — замените на свой (cells.query.from)

card = [
    bound_image(TABLE, "photo_item", size=(900, 900), radius=8, pad=(0, 16)),
    bound_text([("name_item",)], TABLE, "h3", size=22, color_hex="#1f1b18"),
    bound_text([("price_item",), " ₽"], TABLE, "p", size=18, color_hex="#8a6d3b"),
    button("Подробнее", color_hex="#1f1b18", radius=6, pad=(12, 0)),
]
# Ссылки-фильтры: меняют параметр адресной строки ?max_price=…; фильтр секции читает его (url_param).
chips = component("Фильтр по цене", html="""<div class="chips">
  <a href="?" data-v="">Все</a>
  <a href="?max_price=150" data-v="150">до 150 ₽</a>
  <a href="?max_price=1000" data-v="1000">до 1000 ₽</a>
</div>""", css=""".chips{display:flex;gap:10px;justify-content:center;flex-wrap:wrap;margin:8px 0 12px}
.chips a{padding:8px 18px;border-radius:999px;border:1px solid #d8d0c4;color:#1f1b18;text-decoration:none;font-size:15px}
.chips a.on,.chips a:hover{background:#1f1b18;border-color:#1f1b18;color:#fff}""",
    js="""var v = new URLSearchParams(location.search).get('max_price') || '';
el.querySelectorAll('.chips a').forEach(function (a) { if (a.getAttribute('data-v') === v) a.classList.add('on'); });""")

sec = blocks_section(card, table_id=TABLE, title="Каталог", subtitle="Товары подгружаются из таблицы «Товары»",
                     cols=(3, None, 2, 1), card_bg="#ffffff", card_radius=12, card_pad=20, gap=(30, 30),
                     bg="#f6f3ee",
                     filters=[tfilter("price_item", "<=", url_param("max_price"))],
                     order=[torder("price_item", desc=True)], limit=6,
                     empty="Ничего не найдено", extra=[chips])
save(sec, os.path.join(out, "products-table-section.json"), top="SectionElements")
