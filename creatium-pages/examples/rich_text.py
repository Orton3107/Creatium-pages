"""Эталон: форматирование внутри текста — жирный, курсив, ссылка, цвет палитры, маркер, переменная года. Запуск: python3 rich_text.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from creatium import *
rich=['Обычный <strong>жирный</strong>, <em>курсив</em>, <u>подчёркнутый</u>, <s>зачёркнутый</s>, H<sub>2</sub>O, x<sup>2</sup>, ',
      '<a href="https://example.com" target="_blank">ссылка</a>, ', gcolor('цвет сайта',0,0),' и ',gcolor('тёмный',0,-0.5),', ',
      '<span style="background-color: rgb(255, 241, 0);">маркер</span>, <span style="font-size: 70%;">мелкий</span>, © ', site_var('system-year')]
save(plain_section([text(rich,'p',size=18)],pad=(40,40)),'rich-text-section.json')
