"""Каталог с формой-фильтром: стандартная форма «Действие: Фильтр» слева, «Набор блоков» из таблицы справа.
Поля всех видов, проверенных на сайте (глава 45): список (kind, «Любой»), галочки (material → условие «Один из
вариантов»), радио (floors), ползунок (min_area), текст для числа (max_price), кнопка «Сбросить фильтр» (ссылка «/»).
Форма дописывает к адресу ?kind=…&material=Брус, Кирпич&…, фильтры запроса блоков читают эти параметры (url_param),
поля предзаполняются из них же. Таблица «Проекты домов» тестового сайта: title, kind (Дом/Баня/Гараж),
material (Брус/Газобетон/Кирпич), floors, area, price (числа), photo (картинка). Запуск: python3 table_filter_form.py [папка]"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from creatium import *  # noqa: E402,F403

out = sys.argv[1] if len(sys.argv) > 1 else "."
T = "6af700bb0bd65b6efb0080d2"  # ID таблицы — замените на свой (экспорт секции с блоками → cells.query.from)
reset = button("Сбросить фильтр", align="full")
reset["data"]["settings"]["vals"].update({"action": "link", "link": ast("/")})  # сброс = путь страницы без параметров
form = filter_form([
    form_field("select", "Тип", "kind", options=["Дом", "Баня", "Гараж"], empty_text="Любой"),
    form_field("checkboxes", "Материал", "material", options=["Брус", "Газобетон", "Кирпич"]),
    form_field("radio", "Этажей", "floors", options=["1", "2"]),
    form_field("slider", "Площадь от, м²", "min_area", min=0, max=300, step=10),
    form_field("text", "Цена до, ₽", "max_price"),
], title="Подбор проекта", button_label="Показать проекты", url="")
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
                            tfilter("floors", "=", url_param("floors")),
                            tfilter("area", ">=", url_param("min_area")),
                            tfilter("price", "<=", url_param("max_price"))],
                   order=[torder("price")])
sec = plain_section([
    text("Проекты домов", "h2", size=44, align="center", size_xs=32),
    grid([[form, reset], [cards]], widths=[32, 68], valign="top", paddings=30, wrap=True, wrap_sm=True),
], pad=(80, 80), bg="#f4f2ee")
save(sec, os.path.join(out, "table-filter-form-section.json"), top="SectionClear")
