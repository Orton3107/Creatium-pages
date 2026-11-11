"""Эталон: нативные Текст (толщина, колонки), Картинка (круглая, увеличение), Кнопка. Запуск: python3 native_basic.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from creatium import *
ws=[text('Заголовок: толщина 600, 2 колонки','h2',size=36,weight=600,columns=2),
    text('Простой абзац '*12,'p',size=16,columns=2),
    image('https://images.unsplash.com/photo-1506744038136-46273834b3fb',size=(1600,1067),shape='round',zoom=True,width=40),
    button('Кнопка из помощника',radius=20,color_hex='#c8a96e')]
save(plain_section(ws,pad=(40,40)),'ntest4-section.json')
