"""Пример: все типы зеро-элементов и параметры слоя (проверено вставкой и публикацией 10.11.2026).
Запуск: python3 zero_all_elements.py [папка_для_результата]"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from creatium import *  # noqa: E402,F403

out = sys.argv[1] if len(sys.argv) > 1 else "."

# Холст: lg 1200 px, xs 320 px. На телефоне — свои x/y/w/h (xs=dict(...)).
layers = [
    z_text("Все элементы зеро", 40, 30, 600, "h2", size=40, size_xs=24, xs=dict(x=15, y=20, w=290)),
    z_video("https://www.youtube.com/watch?v=dQw4w9WgXcQ", 40, 110, 400, 225, xs=dict(x=15, y=80, w=290, h=163)),
    z_map(55.751, 37.618, 470, 110, 300, 225, xs=dict(x=15, y=260, w=290, h=200)),
    z_glass(800, 110, 360, 225, xs=dict(x=15, y=480, w=290, h=120)),
    # HTML-слой с JS: JS работает только на опубликованной странице, лениво (когда слой виден).
    z_html("Счётчик", "<div class='c'>0</div>",
           ".c{font-size:32px;padding:10px;position:absolute;width:100%;height:100%;box-sizing:border-box}",
           40, 360, 200, 80, height_mode="fixed", js="var c = el.querySelector('.c'); c.textContent = 'JS ok';",
           xs=dict(x=15, y=620)),
    # Группа: координаты слоёв внутри — от угла группы.
    z_group([z_rect(0, 0, 100, 60, "#ff3366", radius=8, name="Г1"),
             z_rect(120, 0, 100, 60, "#33cc99", radius=8, name="Г2")], 270, 370, 60, xs=dict(x=15, y=720)),
    # Привязка к правому нижнему углу, поворот, отражение, клики насквозь, скрыт на телефоне.
    z_rect(-40, -30, 120, 60, "#222222", origin=("right", "bottom"), rotate=-10, mirror="h", pointer=False,
           hidden_on=("xs",), name="Угол"),
]
save(zero_section(layers, height=dict(lg=480, xs=820)), os.path.join(out, "zero-all-elements.json"),
     top="SectionZero")
