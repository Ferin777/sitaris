# -*- coding: utf-8 -*-
import os as _os
BASE = _os.path.dirname(_os.path.abspath(__file__))
import sys; sys.path.insert(0,BASE + '')
from svglib import *
from uml import poly, tag

W, H = 1320, 900
s = SVG(W, H)

def node(cx, cy, w, h, title, lines=None, size=13.5, fill='#f7f7f7'):
    x, y = cx-w/2, cy-h/2
    # 3D-«коробка»
    d = 16
    s.poly([(x, y), (x+w, y), (x+w, y+h), (x, y+h)], closed=True, fill=fill)
    s.poly([(x, y), (x+d, y-d), (x+w+d, y-d), (x+w, y)], closed=True, fill='#eeeeee')
    s.poly([(x+w, y), (x+w+d, y-d), (x+w+d, y+h-d), (x+w, y+h)], closed=True, fill='#e6e6e6')
    if lines:
        s.text(cx+d/2, y+32, title, size=size, bold=True)
        s.textblock(cx+d/2, y+h/2+20, lines, size=11.5, lh=15.5)
    else:
        s.text(cx+d/2, cy+5, title, size=size, bold=True)

def ar(pts, label=None, lpos=None, dash=None, a_end='mOpenS'):
    d = 'M ' + ' L '.join(f'{x:.1f} {y:.1f}' for x,y in pts)
    s.path(d, sw=1.1, marker_end=a_end, dash=dash)
    if label and lpos:
        tag(s, lpos[0], lpos[1], label, size=11, anchor=lpos[2])

# рабочие места
node(220, 120, 340, 120, 'Рабочие места кассиров', ['ПК Windows 10/11', 'браузер: веб-версия', 'WPF-приложение (.NET 8)'])
node(220, 330, 340, 100, 'Рабочее место старшего кассира', ['ПК Windows 10/11', 'браузер: контроль смены и отчёты'])
node(220, 530, 340, 100, 'Рабочее место специалиста по курсам', ['ПК Windows 10/11', 'браузер: установка курсов'])
node(220, 730, 340, 100, 'Рабочее место администратора', ['ПК Windows 10/11', 'браузер: учётные записи, журнал'])

# коммутатор
node(640, 420, 230, 120, 'Коммутатор ЛВС', ['локальная сеть банка', 'VLAN кассовых узлов', 'HTTP, порт 8787'])

# серверы
node(1030, 220, 340, 140, 'Сервер приложений', ['Windows Server / Linux', 'Node.js 22, server.js', 'API и статические файлы веб-версии', 'порт 8787 (HTTP)'])
node(1030, 620, 340, 150, 'Сервер базы данных', ['SQL Server 2022', 'БД BankFx', 'TDS, порт 1433', 'резервное копирование'])

# связи
ar([(390, 120), (525, 120), (525, 380)], 'HTTP', (450, 112, 'middle'), a_end=None)
ar([(390, 330), (525, 330)], 'HTTP', (450, 322, 'middle'), a_end=None)
ar([(390, 530), (525, 530)], 'HTTP', (450, 522, 'middle'), a_end=None)
ar([(390, 730), (525, 730), (525, 460)], 'HTTP', (450, 722, 'middle'), a_end=None)
ar([(771, 420), (880, 420), (880, 292)], 'HTTP, 8787', (830, 412, 'middle'))
ar([(870, 360), (870, 620), (860, 620)], None, None)

s.text(W/2, 862, 'Для небольшого отделения сервер приложений и база данных могут размещаться на одном компьютере;',
       size=12.5, italic=True)
s.text(W/2, 880, 'резервные копии хранятся на отдельном носителе и восстанавливаются скриптом db-restore',
       size=12.5, italic=True)

s.save(BASE + '/fig/fig_2_9.svg')
print('saved')

# подпись протокола между сервером приложений и БД
tag(s, 880, 470, 'TDS, 1433', size=11, anchor='start')
s.save(BASE + '/fig/fig_2_9.svg')
print('re-saved')
