"""Пример: зеро-секция (свободные координаты) и обычная секция с зеро-слоем.
Запуск: python3 zero_section.py [папка_для_результата]"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from creatium import *  # noqa: E402,F403

out = sys.argv[1] if len(sys.argv) > 1 else "."

# Координаты lg — от левого верхнего угла холста ~1170 px; xs — холст ~290 px.
# Список слоёв = порядок наложения: последний — поверх всех.
layers = [
    # Цвет текста по умолчанию контрастный к фону СЕКЦИИ, поэтому тёмный фон задан через bg секции.
    z_text("Заголовок в зеро-блоке", 100, 80, 560, "h1", size=56, size_xs=30,
           xs=dict(x=15, y=30, w=260)),
    # size не указан — реальный размер читается из файла (картинка вертикальная, 3648×5472).
    z_image("https://images.unsplash.com/photo-1500530855697-b586d89ba3ee", 760, 60, 300,
            xs=dict(x=45, y=170, w=200)),
    z_figure("M80 40C80 62 62 80 40 80C18 80 0 62 0 40C0 18 18 0 40 0C62 0 80 18 80 40Z", (80, 80),
             100, 300, 60, 60, xs=dict(x=15, y=500)),
    z_html("Бейдж", "<div class='b'>NEW</div>",
           ".b{background:{{c}};color:#fff;padding:6px 12px;border-radius:6px;display:inline-block}",
           180, 310, 120, 40, variables=[var("c", "Цвет бейджа", "color", {"source": "global"})],
           xs=dict(x=90, y=510)),
    # Контейнер: любые обычные виджеты — кнопка, форма lead_form(...), компонент, слайдер…
    z_container([button("Записаться", radius=8)], 100, 400, 260, xs=dict(x=15, y=580)),
]

save(zero_section(layers, height=dict(lg=600, xs=680), bg="#1f1b18"),
     os.path.join(out, "zero-demo-section.json"), top="SectionZero")

# Обычная секция с отступами, внутри — зеро-слой. Плашка под текстом — прямоугольник,
# поэтому цвет текста задан явно (контраст считается от светлого фона секции, а не от плашки).
layer = zero_widget([
    z_rect(0, 0, 640, 200, "#1f1b18", xs=dict(w=290, h=220), name="Плашка"),
    z_text("Зеро-слой в обычной секции", 30, 30, 580, "h2", size=40, size_xs=26, color_hex="#ffffff",
           xs=dict(x=15, y=20, w=260)),
    z_rect(30, 130, 300, 40, "#f2c94c", alpha=0.8, xs=dict(x=15, y=150, w=200), name="Акцент"),
], height=dict(lg=220, xs=240))
save(plain_section([layer]), os.path.join(out, "zero-demo-layer-section.json"), top="SectionClear")
