# -*- coding: utf-8 -*-
import os as _os
BASE = _os.path.dirname(_os.path.abspath(__file__))
import sys; sys.path.insert(0,BASE + '')
from svglib import *
from uml import *

W, H = 1240, 870
s = SVG(W, H)
FS = 11.5

def package(x, y, w, h, title):
    s.rect(x, y, w, h, fill='#ffffff')
    s.rect(x, y, 150, 26, fill='#ffffff')
    s.text(x+75, y+18, title, size=13.5, bold=True)

package(20, 30, 370, 175, 'Controllers')
package(20, 235, 370, 390, 'Commands')
package(420, 30, 380, 400, 'Services')
package(420, 460, 380, 200, 'Data')
package(830, 30, 390, 140, 'Security')
package(830, 200, 390, 450, 'Reports')

u = {}
u['EC'] = UClass(s, 50, 80, 'ExchangeController', [
    '+ quote(dto)', '+ register(dto)', '+ cancel(id, reason)', '+ receipt(id)'],
    [], w=310, fs=FS, stereotype='«controller»')
u['ES'] = UClass(s, 455, 80, 'ExchangeService', [
    '- calc : IExchangeCalculator', '- repo : ExchangeRepository', '- guard : AccessGuard'],
    ['+ quote(dto) : Quote', '+ register(dto) : Operation', '+ cancel(id, reason)'], w=310, fs=FS, stereotype='«service»')
u['AS'] = UClass(s, 455, 280, 'AuthService', [
    '- repo : UserRepository'], ['+ login(login, pwd) : Session', '+ readToken(t)'], w=310, fs=FS, stereotype='«service»')
u['AG'] = UClass(s, 860, 72, 'AccessGuard', [
    '+ ensureRole(s, role)', '+ ensureShiftOpen(deskId)'],
    [], w=330, fs=FS, stereotype='«security»')
u['ER'] = UClass(s, 455, 510, 'ExchangeRepository', [
    '- db : AppDbContext'],
    ['+ findRate(pair, dt)', '+ lockBalances(desk)', '+ save(op)', '+ history(client)'], w=310, fs=FS, stereotype='«repository»')
u['IC'] = UClass(s, 50, 290, 'ICommand<TResult>', [
    '+ Execute() : TResult'],
    [], w=310, fs=FS, stereotype='«interface»')
u['RC'] = UClass(s, 50, 410, 'RegisterExchangeCommand', [
    '- service : ExchangeService'], ['+ Execute() : Operation'], w=310, fs=FS)
u['CC'] = UClass(s, 50, 520, 'CancelExchangeCommand', [
    '- service : ExchangeService'], ['+ Execute() : Operation'], w=310, fs=FS)
u['RP'] = UClass(s, 860, 235, 'ReportController', [
    '+ shiftReport(shiftId)', '+ periodReport(dto)'], [], w=330, fs=FS, stereotype='«controller»')
u['RF'] = UClass(s, 860, 350, 'ReportFactory', [
    '+ create(kind) : IReport'], [], w=330, fs=FS, stereotype='«factory»')
u['PD'] = UClass(s, 860, 450, 'PdfReport', ['+ Build(data)'], [], w=330, fs=FS, stereotype='«report»')
u['EX'] = UClass(s, 860, 530, 'ExcelReport', ['+ Build(data)'], [], w=330, fs=FS, stereotype='«report»')

def arrow(pts, label=None, lpos=None):
    poly(s, pts, dash='5,4', a_end='mOpenS')
    if label and lpos:
        tag(s, lpos[0], lpos[1], label, size=10.5, anchor=lpos[2])

# контроллер -> сервис
arrow([(360, 125), (455, 125)])
# сервис -> безопасность
arrow([(765, 115), (812, 115), (812, 100), (860, 100)], '«use»', (818, 92, 'start'))
# сервис -> репозиторий: по правому зазору пакета Services/Data
arrow([(765, 195), (785, 195), (785, 555), (765, 555)], '«use»', (795, 380, 'start'))
# команды -> интерфейс
arrow([(205, 380), (205, 410)], 'implements', (218, 402, 'start'))
arrow([(205, 490), (205, 520)], 'implements', (218, 512, 'start'))
# команда -> сервис
arrow([(360, 425), (405, 425), (405, 215), (455, 215)], '«use»', (415, 320, 'start'))
# отчётность
arrow([(1025, 310), (1025, 350)], '«use»', (1035, 338, 'start'))
arrow([(1025, 405), (1025, 450)])
arrow([(862, 402), (838, 402), (838, 558), (860, 558)])
tag(s, 832, 545, '«create»', size=10.5, anchor='end')

s.text(W/2, 800, 'Пунктирная стрелка — зависимость («use», «implements»); слои разделены пакетами:',
       size=12.5, italic=True)
s.text(W/2, 818, 'контроллеры вызывают сервисы, сервисы работают через репозиторий; команды и отчёты подключаются через интерфейсы',
       size=12.5, italic=True)

s.save(BASE + '/fig/fig_2_5.svg')
print('saved')
