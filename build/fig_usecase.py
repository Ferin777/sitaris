# -*- coding: utf-8 -*-
import os as _os
BASE = _os.path.dirname(_os.path.abspath(__file__))
import sys; sys.path.insert(0,BASE + '')
from svglib import *

W, H = 1200, 1330
s = SVG(W, H)

BX0, BY0, BX1, BY1 = 215, 50, 985, 1240
s.rect(BX0, BY0, BX1-BX0, BY1-BY0, fill='#ffffff', dash='7,6', sw=1.3)
s.text((BX0+BX1)/2, BY0+44, 'Сетевая программная система управления', size=21, bold=True)
s.text((BX0+BX1)/2, BY0+72, 'валютно-обменными операциями банка', size=21, bold=True)

rows = [205, 360, 515, 670, 825, 980, 1135]
CXL, CXR = 405, 795
RW, RH = 330, 68

left = [
    'Просмотреть курсы\nна электронном табло',
    'Войти в систему',
    'Рассчитать сумму\nобмена',
    'Зарегистрировать валютно-\nобменную операцию',
    'Напечатать чек\nпо операции',
    'Открыть / закрыть\nкассовую смену',
]
right = [
    'Подкрепить / изъять\nналичные из кассы',
    'Отменить\nоперацию',
    'Сформировать\nотчёт смены',
    'Установить и\nопубликовать курс',
    'Просмотреть\nжурнал операций',
    'Сформировать\nаналитический отчёт',
    'Управлять учётными\nзаписями и справочниками',
]

def uc(cx, cy, text):
    lines = text.split('\n')
    s.ellipse(cx, cy, RW/2, RH/2, fill='#ffffff')
    size = 15.5
    for l in lines:
        w = M.width(l, size)
        if w > RW-30:
            size = min(size, size*(RW-30)/w)
    s.textblock(cx, cy, lines, size=size, lh=19)

for i, t in enumerate(left):  uc(CXL, rows[i], t)
for i, t in enumerate(right): uc(CXR, rows[i], t)

def actor2(cx, cy, label, sub=None):
    r = 8
    s.circle(cx, cy, r, fill='#ffffff')
    s.line(cx, cy+r, cx, cy+36, sw=1.3)
    s.line(cx-17, cy+13, cx+17, cy+13, sw=1.3)
    s.line(cx, cy+36, cx-15, cy+59, sw=1.3)
    s.line(cx, cy+36, cx+15, cy+59, sw=1.3)
    s.text(cx, cy+90, label, size=15, bold=True)
    if sub: s.text(cx, cy+107, sub, size=12.5)

# (cx, cy, label, sub, side)
actors = {
 'client':  (85, 140, 'Клиент', '(физическое лицо)', 'L'),
 'cashier': (85, 520, 'Кассир', '', 'L'),
 'senior':  (1120, 240, 'Старший кассир', '', 'R'),
 'rate':    (1120, 660, 'Специалист', 'по курсам', 'R'),
 'control': (1120, 900, 'Контролёр', '', 'R'),
 'admin':   (1120, 1145, 'Администратор', '', 'R'),
}
for cx, cy, lab, sub, side in actors.values():
    actor2(cx, cy, lab, sub if sub else None)

def assoc(key, row, dy=0.0):
    cx, cy, lab, sub, side = actors[key]
    py = cy+14
    if side == 'L':
        px, ex = cx+28, cx+28+42
        tx = CXL - RW/2
    else:
        px, ex = cx-28, cx-28-42
        tx = CXR + RW/2
    s.line(px, py, ex, py, sw=1.1)
    s.line(ex, py, tx, rows[row]+dy, sw=1.1)

assoc('client', 0); assoc('client', 1)
assoc('cashier', 1); assoc('cashier', 2); assoc('cashier', 3); assoc('cashier', 5)
assoc('senior', 0); assoc('senior', 1); assoc('senior', 2)
assoc('rate', 3)
assoc('control', 4); assoc('control', 5)
assoc('admin', 6)

# include: чек включён в регистрацию операции
x = CXL
y1 = rows[3]+RH/2
y2 = rows[4]-RH/2
s.line(x, y1, x, y2, dash='6,5', marker_end='mOpen', sw=1.2)
lbl = '«include»'
w = M.width(lbl, 13.5)
s.rect(x+14, (y1+y2)/2-14, w+8, 21, fill='#ffffff', stroke=None)
s.text(x+18, (y1+y2)/2+5, lbl, size=13.5, anchor='start')

s.text(W/2, H-30, 'Пунктирная стрелка со стереотипом «include» — обязательное включение варианта использования',
       size=13.5, italic=True)

s.save(BASE + '/fig/fig_2_1.svg')
print('saved')
