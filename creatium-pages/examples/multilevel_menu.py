"""Эталон: многоуровневое меню (HTML-компонент) из нативных кнопок-ссылок Креатиума.
Запуск: python3 multilevel_menu.py — кладёт multilevel-menu-section.json и multilevel-menu.json рядом.
Вставка: секция — пустая секция → «Импорт»; компонент — выделить любой виджет → «Импорт» (заменит его)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from creatium import *

tree = [
    ("Главная", None),
    ("Услуги", [
        ("Дизайн", [("Логотипы", None), ("Фирменный стиль", None), ("Упаковка", None)]),
        ("Разработка сайтов", [("Лендинги", None), ("Интернет-магазины", None)]),
        ("Продвижение", None),
    ]),
    ("Портфолио", [("Веб", None), ("Брендинг", None)]),
    ("О компании", None),
    ("Контакты", None),
]
m = multilevel_menu(tree, size=15)
save(m, "multilevel-menu.json")
save(plain_section([m], pad=(20, 20)), "multilevel-menu-section.json")
