"""Эталон: опции виджетов — колонки 3 шт. с разделителем, блок look 6, спойлер 3 раскрытый, вкладки 3 с автопереключением, слайдер 8. Запуск: python3 файл.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from creatium import *
t=lambda x,tag='p',**k: text(x,tag,size=k.pop('size',16),**k)
ws=[
 t('Колонки 40/60','h3',size=28),
 grid([[t('Колонка A')],[t('Колонка B'),button('Кнопка',radius=8)]],widths=[20,30,50]) if False else grid([[t('A')],[t('B')],[t('C')]],widths=[20,30,50],valign='top',delimiter=True),
 t('Блок (look 4)','h3',size=28),
 block([t('Заголовок карточки','h4',size=22),t('Текст внутри блока')],look=6),
 t('Спойлер (variant 2)','h3',size=28),
 spoiler('Что такое спойлер?',[t('Раскрывающийся текст')],variant=3,expanded=True),
 t('Вкладки (variant 6)','h3',size=28),
 tabs([('Первая',[t('Содержимое первой')]),('Вторая',[t('Содержимое второй')])],variant=3,auto=True,pause=2000,loop=True),
 t('Слайдер','h3',size=28),
 slider([[t('Слайд 1','h2',size=36)],[t('Слайд 2','h2',size=36)]],variant=8,auto=False),
 t('Меню','h3',size=28),
 menu([('Главная','#top'),('Цены','#price')]),
 t('Видео','h3',size=28),
 video('https://www.youtube.com/watch?v=3oem-M2tQU4'),
]
sec=plain_section(ws,pad=(40,40))
save(sec,'ntest2-section.json')
