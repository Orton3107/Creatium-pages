"""Эталон: соцсети, «поделиться», кнопка-видео, гамбургер, слайдер и вкладки других видов. Запуск: python3 файл.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from creatium import *
t=lambda x,tag='p',**k: text(x,tag,size=k.pop('size',16),**k)
ws=[
 t('Соцсети (variant 2)','h3',size=28),
 socials([('vk','https://vk.com/test'),('tw','https://x.com/test'),('fb','https://facebook.com/test')],variant=2),
 t('Соцсети (variant 4)','h3',size=28),
 socials([('vk','https://vk.com/test'),('fb','https://facebook.com/test')],variant=4,size=30),
 t('Поделиться (variant 3)','h3',size=28),
 share(('fb','tw','vk'),variant=3),
 t('Кнопка-видео','h3',size=28),
 video_button('https://www.youtube.com/watch?v=3oem-M2tQU4',size=70),
 t('Гамбургер','h3',size=28),
 hamburger([menu([('Главная','#a'),('О нас','#b')])],mobile=[t('Моб.')]),
 t('Слайдер (variant 3) + вкладки (variant 11)','h3',size=28),
 slider([[t('A')],[t('B')]],variant=3),
 tabs([('Т1',[t('x')]),('Т2',[t('y')])],variant=11),
]
save(plain_section(ws,pad=(40,40)),'ntest3-section.json')
