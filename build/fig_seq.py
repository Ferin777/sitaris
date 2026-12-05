# -*- coding: utf-8 -*-
import os as _os
BASE = _os.path.dirname(_os.path.abspath(__file__))
import sys; sys.path.insert(0,BASE + '')
from svglib import *

W, H = 1240, 1055
s = SVG(W, H)

lanes = [
    (110,  'Кассир', 'actor'),
    (330,  'Рабочее место\n(браузер)', 'obj'),
    (570,  'API сервера\nserver.js', 'obj'),
    (810,  'ExchangeService\nlogic.js', 'obj'),
    (1070, 'База данных\nSQL Server', 'obj'),
]
TOP, BOT = 40, 985

for x, name, t in lanes:
    if t == 'actor':
        cy = TOP + 26
        r = 8
        s.circle(x, cy, r, fill='#ffffff')
        s.line(x, cy+r, x, cy+34, sw=1.3)
        s.line(x-17, cy+12, x+17, cy+12, sw=1.3)
        s.line(x, cy+34, x-15, cy+57, sw=1.3)
        s.line(x, cy+34, x+15, cy+57, sw=1.3)
        s.text(x, cy+86, 'Кассир', size=15, bold=True)
        s.line(x, TOP+108, x, BOT, dash='6,5', sw=1.1)
    else:
        bw, bh = 210, 64
        s.rect(x-bw/2, TOP, bw, bh, fill='#f2f2f2')
        s.textblock(x, TOP+bh/2, name.split('\n'), size=14.5, bold=True, lh=19)
        s.line(x, TOP+bh, x, BOT, dash='6,5', sw=1.1)

def label(cx, y, text, size=12.5):
    lines = text.split('\n')
    wmax = max(M.width(l, size) for l in lines)
    h = size*1.22*len(lines) + 2
    s.rect(cx-wmax/2-4, y-h+size*0.22, wmax+8, h, fill='#ffffff', stroke=None)
    s.textblock(cx, y-h/2+size*0.35, lines, size=size, lh=size*1.22)

def msg(y, a, b, text, ret=False, size=12.5, above=True):
    xa, xb = lanes[a][0], lanes[b][0]
    if ret:
        s.line(xa, y, xb, y, dash='6,4', marker_end='mOpenS', sw=1.1)
    else:
        s.line(xa, y, xb, y, marker_end='mSolid', sw=1.1)
    if text:
        cx = (xa+xb)/2
        label(cx, y-9 if above else y+9+size, text, size)

def selfmsg(x, y, text, size=12.5, wdt=52, hgt=36):
    s.path(f'M {x} {y} h {wdt} v {hgt} h {-wdt}', sw=1.1, marker_end='mSolid')
    s.text(x+wdt+12, y+hgt/2+5, text, size=size, anchor='start')

# --- сообщения ---
msg(185, 0, 1, 'выбрать операцию\nи ввести сумму')
msg(265, 1, 2, 'POST /api/exchange/register  { dto }')
selfmsg(570, 330, 'readToken(): проверка сессии и роли')
msg(445, 2, 3, 'register(dto, session)')
msg(515, 3, 4, 'EXEC usp_RegisterExchange')

# активация на БД
fy, fh = 545, 305
s.rect(1046, fy, 48, fh, fill='#ffffff', sw=1.1)
s.text(1100, fy+6, 'одна', size=12.5, italic=True, anchor='start')
s.text(1100, fy+22, 'транзакция', size=12.5, italic=True, anchor='start')
s.text(1100, fy+44, 'BEGIN TRAN', size=12, italic=True, anchor='start')
s.text(1100, fy+60, '… COMMIT', size=12, italic=True, anchor='start')

# примечание о содержимом процедуры
nx, ny, nw, nh = 560, 585, 400, 150
s.rect(nx, ny, nw, nh, fill='#ffffff', stroke=None)
s.poly([(nx,ny),(nx+nw-16,ny),(nx+nw,ny+16),(nx+nw,ny+nh),(nx,ny+nh)], closed=True, fill='#ffffff', dash='5,4')
s.poly([(nx+nw-16,ny),(nx+nw-16,ny+16),(nx+nw,ny+16)], closed=False, sw=1.0)
s.textblock(nx+nw/2, ny+nh/2, [
    'внутри процедуры:',
    'блокировка курса и остатков (UPDLOCK, HOLDLOCK);',
    'расчёт суммы обмена и комиссии;',
    'списание и зачисление валюты по кассе;',
    'INSERT в ExchangeOperations и AuditLog',
], size=12, lh=17)

msg(790, 4, 3, 'номер и суммы операции', ret=True, size=12.5, above=False)
selfmsg(810, 835, "audit('Registration', №, касса)")
msg(895, 3, 2, 'result: { number, amountTo, rate }', ret=True, size=12.5, above=False)
msg(930, 2, 1, '200 OK (JSON)', ret=True, size=12.5, above=False)
msg(975, 1, 0, '', ret=True, size=12.5, above=False)
label(232, 966, 'чек и сообщение\n«операция проведена»')

s.save(BASE + '/fig/fig_2_2.svg')
print('saved')
