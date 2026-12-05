# -*- coding: utf-8 -*-
import os as _os
BASE = _os.path.dirname(_os.path.abspath(__file__))
import sys; sys.path.insert(0,BASE + '')
from svglib import *
from uml import poly, tag

W, H = 1330, 1060
s = SVG(W, H)

lanes = [(20, 300, 'Кассир'), (320, 300, 'Рабочее место\n(браузер)'),
         (620, 330, 'Сервер приложений'), (950, 360, 'Сервер БД\nSQL Server')]
LY, LH = 20, 1010
for x, w, name in lanes:
    s.rect(x, LY, w, LH, fill='#ffffff')
    s.rect(x, LY, w, 54, fill='#f2f2f2')
    s.textblock(x+w/2, LY+27, name.split('\n'), size=14, bold=True, lh=17)

XC, XW, XS = 170, 470, 785

def act(cx, cy, w, h, text, size=12.5):
    s.rect(cx-w/2, cy-h/2, w, h, rx=12, fill='#ffffff')
    s.textblock(cx, cy, text.split('\n'), size=size, lh=size*1.3)

def diamond(cx, cy, w, h, text, size=12):
    s.poly([(cx, cy-h/2), (cx+w/2, cy), (cx, cy+h/2), (cx-w/2, cy)], closed=True, fill='#ffffff')
    s.textblock(cx, cy, text.split('\n'), size=size, lh=size*1.25)

def arrow(pts, label=None, lpos=None, dash=None):
    d = 'M ' + ' L '.join(f'{x:.1f} {y:.1f}' for x,y in pts)
    s.path(d, sw=1.15, marker_end='mOpenS', dash=dash)
    if label and lpos:
        tag(s, lpos[0], lpos[1], label, size=11.5, anchor=lpos[2])

def endnode(x, y):
    s.circle(x, y, 12, fill='#ffffff')
    s.circle(x, y, 7, fill='#000000')

# ---------- ряд A ----------
yA = 150
s.circle(XC, 92, 9, fill='#000000')
arrow([(XC, 101), (XC, yA-31)])
act(XC, yA, 240, 62, 'Выбрать валютную пару,\nнаправление и сумму')
act(XW, yA, 260, 62, 'Проверить форму\nи запросить расчёт')
act(XS, yA, 270, 62, 'Найти действующий курс\nна момент сделки')
arrow([(XC+120, yA), (XW-130, yA)])
arrow([(XW+130, yA), (XS-135, yA)])

# ---------- ряд B ----------
yB = 290
diamond(XS, yB, 260, 100, 'Курс действует?')
arrow([(XS, yA+31), (XS, yB-50)])
arrow([(XS+130, yB), (1000, yB), (1000, 230), (1150, 230)], 'нет', (1110, 222, 'middle'))
endnode(1162, 230)
s.textblock(1075, 300, ['отказ: сообщить об ошибке,', 'данные не изменять'], size=11, lh=15)

# ---------- ряд C ----------
yC = 410
act(XS, yC, 270, 62, 'Рассчитать сумму,\nкомиссию и итог к выдаче')
act(XW, yC, 260, 62, 'Показать курс,\nсумму и комиссию')
act(XC, yC, 240, 62, 'Подтвердить операцию\nу кассира')
arrow([(XS, yB+50), (XS, yC-31)], 'да', (XS+12, yB+66, 'start'))
arrow([(XS-135, yC), (XW+130, yC)])
arrow([(XW-130, yC), (XC+120, yC)])

# ---------- ряд D ----------
yD = 530
act(XC, yD, 240, 62, 'Принять наличные\nот клиента')
act(XW, yD, 260, 62, 'Отправить запрос\nна регистрацию')
act(XS, yD, 270, 62, 'Проверить полномочия\nи открытость смены')
arrow([(XC, yC+31), (XC, yD-31)])
arrow([(XC+120, yD), (XW-130, yD)])
arrow([(XW+130, yD), (XS-135, yD)])

# ---------- ряд E ----------
yE = 670
diamond(XS, yE, 270, 100, 'Остаток валюты\nдостаточен?')
arrow([(XS, yD+31), (XS, yE-50)])
arrow([(XS+135, yE), (1000, yE), (1000, 985), (1150, 985)], 'нет', (1105, 975, 'middle'))
endnode(1162, 985)
s.textblock(1075, 945, ['отказ «недостаточно средств»,', 'данные не изменяются'], size=11, lh=14)

# ---------- ряд F: процедура ----------
yF = 810
act(XS, yF, 270, 62, 'Вызвать usp_RegisterExchange\n(одна транзакция)')
arrow([(XS, yE+50), (XS, yF-31)], 'да', (XS+12, yE+66, 'start'))
bx, by, bw, bh = 1050, yF-105, 250, 205
s.rect(bx, by, bw, bh, rx=10, fill='#ffffff', dash='6,5')
s.text(bx+bw/2, by+24, 'внутри процедуры', size=12.5, bold=True)
s.textblock(bx+bw/2, by+108, [
    'UPDLOCK, HOLDLOCK на курс;',
    'проверка остатка по кассе;',
    'списание и зачисление валюты;',
    'INSERT в ExchangeOperations;',
    'UPDATE статуса смены;',
    'COMMIT / ROLLBACK'], size=11.5, lh=16)
arrow([(XS+135, yF), (bx-4, yF)], None)

# ---------- ряд G ----------
yG = 930
act(XS, yG, 270, 62, 'Записать действие\nв журнал (AuditLog)')
act(XW, yG, 260, 62, 'Показать номер операции,\nсуммы и применённый курс')
act(XC, yG, 240, 62, 'Напечатать чек\nи выдать валюту')
arrow([(XS, yF+31), (XS, yG-31)])
arrow([(XS-135, yG), (XW+130, yG)])
arrow([(XW-130, yG), (XC+120, yG)])

# ---------- конец ----------
endnode(XC, 1012)
arrow([(XC, yG+31), (XC, 999)])

s.save(BASE + '/fig/fig_2_7.svg')
print('saved')
