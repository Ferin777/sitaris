# -*- coding: utf-8 -*-
import os as _os
BASE = _os.path.dirname(_os.path.abspath(__file__))
import sys; sys.path.insert(0,BASE + '')
from svglib import *
from uml import poly, tag

W, H = 1300, 780
s = SVG(W, H)

# ---------- общие элементы ----------
def start_dot(x, y):
    s.circle(x, y, 9, fill='#000000')

def end_dot(x, y):
    s.circle(x, y, 11, fill='#ffffff')
    s.circle(x, y, 6.5, fill='#000000')

def st(x, y, w, h, text, size=13.5, bold=False):
    s.rect(x, y, w, h, rx=16, fill='#ffffff')
    s.textblock(x+w/2, y+h/2, text.split('\n'), size=size, bold=bold, lh=size*1.3)
    return (x, y, w, h)

def arr(pts, label=None, lpos=None, dash=None):
    d = 'M ' + ' L '.join(f'{x:.1f} {y:.1f}' for x,y in pts)
    s.path(d, sw=1.15, marker_end='mOpenS', dash=dash)
    if label and lpos:
        tag(s, lpos[0], lpos[1], label, size=11.5, anchor=lpos[2])

# ================= ВЕРХ: жизненный цикл обменного курса =================
s.text(650, 36, 'Жизненный цикл обменного курса', size=16.5, bold=True)

Y = 90; HH = 56
b1 = st(95, Y, 165, HH, 'Черновик')
b2 = st(360, Y, 165, HH, 'На утверждении')
b3 = st(625, Y, 165, HH, 'Действует')
b4 = st(890, Y, 165, HH, 'Архив')
start_dot(50, Y+HH/2)
arr([(59, Y+HH/2), (95, Y+HH/2)])
arr([(260, Y+HH/2), (360, Y+HH/2)], 'отправить\nна утверждение', (310, Y+HH/2-16, 'middle'))
arr([(525, Y+HH/2), (625, Y+HH/2)], 'утвердить', (575, Y+HH/2-14, 'middle'))
arr([(790, Y+HH/2), (890, Y+HH/2)], 'истёк срок\nили заменён', (840, Y+HH/2-16, 'middle'))
# возврат на доработку
arr([(707, Y), (707, Y-28), (442, Y-28), (442, Y)], 'вернуть на доработку\n(с указанием причины)', (575, Y-36, 'middle'))
# отмена
b5 = st(360, Y+130, 165, HH, 'Отменён')
arr([(177, Y+HH), (177, Y+158), (360, Y+158)], 'отклонить', (250, Y+150, 'start'))
end_dot(620, Y+158)
arr([(525, Y+158), (608, Y+158)])
end_dot(1110, Y+HH/2)
arr([(1055, Y+HH/2), (1098, Y+HH/2)])

# ================= НИЗ: жизненный цикл операции =================
s.text(650, 400, 'Жизненный цикл валютно-обменной операции', size=16.5, bold=True)

Y2 = 460; HH2 = 58
c1 = st(60, Y2, 150, HH2, 'Черновик')
c2 = st(300, Y2, 165, HH2, 'Рассчитана')
c3 = st(555, Y2, 175, HH2, 'Зарегистрирована')
c4 = st(560, Y2+150, 165, HH2, 'Отменена')
c5 = st(880, Y2, 165, HH2, 'Чек напечатан')
c6 = st(880, Y2+150, 200, HH2, 'Закрыта сменой')
start_dot(20, Y2+HH2/2)
arr([(29, Y2+HH2/2), (60, Y2+HH2/2)])
arr([(210, Y2+HH2/2), (300, Y2+HH2/2)], 'ввести сумму\nи курс', (255, Y2+HH2/2-16, 'middle'))
arr([(465, Y2+HH2/2), (555, Y2+HH2/2)], 'подтвердить\n(проверка остатка)', (510, Y2+HH2/2-18, 'middle'))
arr([(730, Y2+HH2/2), (880, Y2+HH2/2)], 'напечатать\nчек', (805, Y2+HH2/2-16, 'middle'))
arr([(642, Y2+HH2), (642, Y2+150)], 'отмена\nс причиной', (654, Y2+HH2+36, 'start'))
arr([(890, Y2+HH2), (890, Y2+150+HH2/2), (880, Y2+150+HH2/2)],
    'закрыть смену', (900, Y2+HH2+70, 'start'))
end_dot(1190, Y2+HH2/2)
arr([(1045, Y2+HH2/2), (1178, Y2+HH2/2)])
end_dot(490, Y2+150+HH2/2)
arr([(560, Y2+150+HH2/2), (502, Y2+150+HH2/2)])

s.text(650, 752, 'Переходы проверяются на сервере: клиент не может записать статус напрямую, каждое изменение пишется в журнал действий',
       size=12.5, italic=True)

s.save(BASE + '/fig/fig_2_6.svg')
print('saved')
