# -*- coding: utf-8 -*-
import os as _os
BASE = _os.path.dirname(_os.path.abspath(__file__))
import sys; sys.path.insert(0,BASE + '')
from svglib import *
from uml import poly, tag

W, H = 1300, 960
s = SVG(W, H)

def comp(cx, cy, w, h, title, lines=None, size=13.5):
    x, y = cx-w/2, cy-h/2
    s.rect(x, y, w, h, fill='#f7f7f7')
    ix, iy = x+16, y+14
    s.rect(ix, iy, 24, 16, fill='#ffffff')
    s.rect(ix+9, iy-5, 24, 16, fill='#ffffff')
    if lines:
        s.text(cx+10, y+30, title, size=size, bold=True)
        s.textblock(cx+10, y+h/2+18, lines, size=11.5, lh=15)
    else:
        s.text(cx+10, cy+5, title, size=size, bold=True)

def lolli(x, y, r=8):
    s.circle(x, y, r, fill='#ffffff')

def ar(pts, label=None, lpos=None, dash=None, a_end='mOpenS'):
    d = 'M ' + ' L '.join(f'{x:.1f} {y:.1f}' for x,y in pts)
    s.path(d, sw=1.1, marker_end=a_end, dash=dash)
    if label and lpos:
        tag(s, lpos[0], lpos[1], label, size=11, anchor=lpos[2])

# клиенты
comp(210, 105, 340, 118, 'Веб-клиент', ['index.html, app.js, styles.css', 'браузер кассира и старшего кассира'])
comp(1090, 105, 340, 118, 'Десктоп-клиент WPF', ['BankFx.exe (.NET 8)', 'рабочее место кассира'])

# сервер
comp(650, 300, 420, 140, 'Сервер приложений', ['server.js: маршруты /api/*', 'auth, exchange, rates, shifts, reports', 'Node.js 22'])
# предоставляемый интерфейс REST API
s.line(650, 230, 650, 212, sw=1.1)
lolli(650, 204, 9)
tag(s, 668, 200, 'API (REST/JSON)', size=11, anchor='start')

# сервисы и доступ к данным
comp(320, 540, 340, 116, 'Сервисы (logic.js)', ['ExchangeService, RateService,', 'ShiftService, ReportService'])
comp(980, 540, 340, 116, 'Доступ к данным (db.js)', ['query / exec / tx', 'пул соединений mssql'])
lolli(980, 598, 8)
s.line(980, 598, 980, 598, sw=1.1)
tag(s, 992, 620, 'доступ к БД', size=11, anchor='start')

# БД
comp(660, 800, 470, 130, 'База данных SQL Server', ['ExchangeRates, ExchangeOperations, CashBalances,',
      'CashShifts, Receipts, Sessions, AuditLog;', 'usp_RegisterExchange, usp_UpdateRates'])

# связи
ar([(210, 164), (210, 300), (440, 300)], 'HTTP / JSON', (330, 292, 'middle'), a_end=None)
ar([(1090, 164), (1090, 300), (860, 300)], 'HTTP / JSON', (970, 292, 'middle'), a_end=None)
ar([(520, 370), (520, 470), (320, 470), (320, 482)], '«use»', (430, 462, 'middle'))
ar([(780, 370), (780, 445), (980, 445), (980, 482)], '«use»', (880, 437, 'middle'))
ar([(490, 540), (810, 540)], 'запросы', (650, 532, 'middle'))
ar([(980, 596), (980, 800), (895, 800)], 'TDS / TCP 1433', (990, 700, 'start'))

s.text(W/2, 925, 'Все клиенты работают только через API: прямого доступа к базе данных у них нет',
       size=12.5, italic=True)

s.save(BASE + '/fig/fig_2_8.svg')
print('saved')
