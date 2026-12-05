# -*- coding: utf-8 -*-
import os as _os
BASE = _os.path.dirname(_os.path.abspath(__file__))
import sys; sys.path.insert(0,BASE + '')
from svglib import *
from uml import poly, tag

W, H = 1320, 800
s = SVG(W, H)

def obj(cx, cy, w, h, title, sub=None):
    s.rect(cx-w/2, cy-h/2, w, h, fill='#f7f7f7')
    if sub:
        s.text(cx, cy-6, title, size=13.5, bold=True)
        s.text(cx, cy+14, sub, size=11.5)
    else:
        s.text(cx, cy+5, title, size=13.5, bold=True)

def msg(a, b, label, lpos, anchor='middle'):
    d = f'M {a[0]:.1f} {a[1]:.1f} L {b[0]:.1f} {b[1]:.1f}'
    s.path(d, sw=1.1, marker_end='mOpenS')
    tag(s, lpos[0], lpos[1], label, size=11, anchor=anchor)

# --- объекты (сетка) ---
obj(180, 100, 250, 58, 'Кассир')
obj(500, 100, 270, 58, 'Окно кассира', ': ExchangeView')
obj(500, 300, 270, 58, 'Контроллер', ': ExchangeController')
obj(880, 300, 270, 58, 'Сервис обмена', ': ExchangeService')
obj(1180, 100, 240, 58, 'Проверка прав', ': AccessGuard')
obj(880, 500, 270, 58, 'Репозиторий', ': ExchangeRepository')
obj(880, 690, 270, 58, 'Процедура', ': usp_RegisterExchange')
obj(1180, 500, 240, 58, 'Журнал', ': AuditLog')

# --- связи ---
msg((305, 86), (365, 86), '1', (335, 64, 'middle'))
msg((440, 129), (440, 271), '2: register(dto)', (452, 200, 'start'))
msg((635, 300), (745, 300), '3', (690, 278, 'middle'))
msg((1015, 288), (1096, 129), '3.1: checkRole', (1070, 215, 'start'))
msg((880, 329), (880, 471), '4', (892, 400, 'start'))
msg((880, 529), (880, 661), '4.1: EXEC', (892, 595, 'start'))
msg((1015, 500), (1060, 500), '4.2', (1038, 478, 'middle'), anchor='middle')
msg((745, 322), (635, 322), '5', (690, 344, 'middle'))
msg((560, 271), (560, 129), '6: результат', (572, 200, 'start'))
msg((365, 114), (305, 114), '7', (335, 136, 'middle'))

s.text(210, 520, 'Подпись объекта:', size=12, italic=True, anchor='start')
s.text(210, 542, '«имя : Класс»;', size=12, italic=True, anchor='start')
s.text(210, 564, 'номера задают порядок вызова,', size=12, italic=True, anchor='start')
s.text(210, 586, 'вложенные — 3.1, 4.1 и т. д.', size=12, italic=True, anchor='start')

s.text(W/2, 776, 'Номера сообщений задают последовательность вызова, вложенные вызовы нумеруются 3.1, 4.1 и так далее',
       size=12.5, italic=True)

s.save(BASE + '/fig/fig_2_3.svg')
print('saved')
