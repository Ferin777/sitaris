# -*- coding: utf-8 -*-
import os as _os
BASE = _os.path.dirname(_os.path.abspath(__file__))
import sys; sys.path.insert(0,BASE + '')
from svglib import *
from uml import *

W, H = 1480, 1310
s = SVG(W, H)

FS = 12
u = {}

# ---------- столбец 1 ----------
u['Rate'] = UClass(s, 40, 60, 'ExchangeRate', [
    '+ Id : int', '+ CurrencyPair : string', '+ BuyRate : decimal',
    '+ SellRate : decimal', '+ ValidFrom : datetime', '+ ValidTo : datetime',
    '+ Status : RateStatus', '+ ApprovedBy : int'],
    ['+ IsActiveAt(dt) : bool', '+ Publish()', '+ Approve()'], w=250, fs=FS)
u['Currency'] = UClass(s, 40, 330, 'Currency', [
    '+ Code : string', '+ Name : string', '+ Digits : int',
    '+ IsBase : bool'], ['+ Round(amount) : decimal'], w=250, fs=FS)
u['CashDesk'] = UClass(s, 40, 500, 'CashDesk', [
    '+ Id : int', '+ Number : string', '+ Name : string',
    '+ Address : string', '+ IsActive : bool'], [], w=250, fs=FS)

# ---------- столбец 2 ----------
u['Operation'] = UClass(s, 355, 60, 'ExchangeOperation', [
    '+ Id : int', '+ OperationNumber : string', '+ Direction : OperationType',
    '+ AmountFrom : decimal', '+ AmountTo : decimal', '+ AppliedBuyRate : decimal',
    '+ AppliedSellRate : decimal', '+ Commission : decimal',
    '+ CreatedAt : datetime', '+ Status : OperationStatus'],
    ['+ Calculate()', '+ Register()', '+ Cancel(reason : string)'], w=280, fs=FS)
u['Balance'] = UClass(s, 355, 430, 'CashBalance', [
    '+ CashDeskId : int', '+ CurrencyCode : string',
    '+ Quantity : decimal', '+ Reserved : decimal'],
    ['+ Available() : decimal', '+ Apply(amount : decimal)'], w=280, fs=FS)
u['Client'] = UClass(s, 355, 620, 'Client', [
    '+ Id : int', '+ Kind : ClientKind', '+ FullName : string',
    '+ DocumentNumber : string', '+ Phone : string'], [], w=280, fs=FS)
u['Shift'] = UClass(s, 355, 790, 'CashShift', [
    '+ Id : int', '+ OpenedAt : datetime', '+ ClosedAt : datetime',
    '+ ExpectedBalances : string', '+ FactBalances : string',
    '+ Status : ShiftStatus'],
    ['+ Open()', '+ Close()', '+ Reconcile()'], w=280, fs=FS)

# ---------- столбец 3 ----------
u['User'] = UClass(s, 700, 60, 'User', [
    '+ Id : int', '+ Login : string', '+ PasswordHash : string',
    '+ Role : UserRole', '+ IsActive : bool', '+ EmployeeId : int'],
    ['+ CheckPassword(pwd) : bool', '+ HasAccess(action) : bool'], w=250, fs=FS)
u['Audit'] = UClass(s, 700, 270, 'AuditRecord', [
    '+ Id : int', '+ UserId : int', '+ Action : string',
    '+ Entity : string', '+ EntityId : int', '+ CreatedAt : datetime'],
    ['+ Write()'], w=250, fs=FS)
u['Receipt'] = UClass(s, 700, 450, 'Receipt', [
    '+ Id : int', '+ OperationId : int', '+ PrintedAt : datetime',
    '+ Template : string'], ['+ Render() : string'], w=250, fs=FS)
u['Employee'] = UClass(s, 700, 620, 'Employee', [
    '+ Id : int', '+ FullName : string', '+ Position : string',
    '+ CashDeskId : int'], [], w=250, fs=FS)
u['Session'] = UClass(s, 700, 770, 'Session', [
    '+ Token : string', '+ UserId : int', '+ Role : UserRole',
    '+ LastSeenAt : datetime'], ['+ Expired() : bool'], w=250, fs=FS)

# ---------- столбец 4: сервисы ----------
u['AuthSvc'] = UClass(s, 1040, 60, 'AuthService', [
    '+ login(login, pwd) : Session', '+ logout(token)', '+ readToken(token) : Session'],
    [], w=250, fs=FS, stereotype='«service»')
u['ExchSvc'] = UClass(s, 1040, 215, 'ExchangeService', [
    '+ quote(dto) : Quote', '+ register(dto, s) : Operation',
    '+ cancel(opId, reason, s)'], [], w=250, fs=FS, stereotype='«service»')
u['RateSvc'] = UClass(s, 1040, 375, 'RateService', [
    '+ current(pair) : ExchangeRate', '+ setRate(dto, s)',
    '+ approve(rateId, s)'], [], w=250, fs=FS, stereotype='«service»')
u['ShiftSvc'] = UClass(s, 1040, 530, 'ShiftService', [
    '+ openShift(deskId, s)', '+ closeShift(shiftId, s)',
    '+ reconcile(shiftId)'], [], w=250, fs=FS, stereotype='«service»')
u['ReportSvc'] = UClass(s, 1040, 690, 'ReportService', [
    '+ shiftReport(shiftId) : Report', '+ periodReport(dto) : Report'],
    [], w=250, fs=FS, stereotype='«service»')
u['Repo'] = UClass(s, 1040, 830, 'ExchangeRepository', [
    '+ findRate(pair, dt)', '+ lockBalances(deskId)', '+ save(op)',
    '+ history(clientId)'], [], w=250, fs=FS, stereotype='«repository»')
u['Guard'] = UClass(s, 1040, 1020, 'AccessGuard', [
    '+ ensureRole(s, role)', '+ ensureShiftOpen(deskId)'],
    [], w=250, fs=FS, stereotype='«security»')

def r(name): return u[name].x + u[name].w   # правая граница
def l(name): return u[name].x
def t(name): return u[name].y
def b(name): return u[name].bottom
def mx(name): return u[name].cx
def my(name): return u[name].cy

# ---------- связи ----------
# Operation -> Rate (0..*)
link(s, [(l('Operation'), 200), (330, 200), (330, 175), (r('Rate'), 175)],
     label='0..*', lpos=(258, 190, 'middle'))
link(s, [(l('Operation'), 230), (320, 230), (320, 205), (r('Rate'), 205)],
     label='1', lpos=(298, 244, 'middle'))
# Operation -> Currency? (нет, курс задаёт пару) — Operation -> CashDesk
link(s, [(l('Operation'), 290), (300, 290), (300, 545), (r('CashDesk'), 545)],
     label='1', lpos=(276, 300, 'start'), a_start=None)
# Operation -> Client
link(s, [(l('Operation'), 320), (290, 320), (290, 665), (r('Client'), 665)],
     label='1', lpos=(266, 330, 'start'))
# Operation -> Employee (операцию оформил)
link(s, [(r('Operation'), 360), (660, 360), (660, 655), (l('Employee'), 655)],
     label='*', lpos=(645, 380, 'end'))
# Operation -> Receipt (1:1)
link(s, [(r('Operation'), 390), (680, 390), (680, 505), (l('Receipt'), 505)],
     label='1', lpos=(700-2, 400, 'start'))
# Receipt -> ...
# Operation -> Balance (списание/зачисление)
link(s, [(mx('Operation'), b('Operation')), (mx('Operation'), 420), (r('Balance'), 420)],
     label='2', lpos=(mx('Operation')+12, 405, 'start'))
# Operation -> Shift
link(s, [(l('Operation'), 350), (310, 350), (310, 845), (r('Shift'), 845)],
     label='1', lpos=(300, 360, 'start'))
# CashDesk -> Balance
link(s, [(r('CashDesk'), 545), (340, 545), (340, 490), (l('Balance'), 490)])
label='*'
link(s, [(mx('CashDesk'), t('CashDesk')), (mx('CashDesk'), 470), (330, 470), (330, 505), (l('Balance'), 505)])
# Shift -> CashDesk
link(s, [(mx('Shift'), t('Shift')), (mx('Shift'), 755), (320, 755), (320, 530), (r('CashDesk'), 530)])
# Employee -> CashDesk
link(s, [(mx('Employee'), t('Employee')), (mx('Employee'), 595), (335, 595), (335, 515), (r('CashDesk'), 515)])
# employee->user
link(s, [(l('Employee'), 640), (690, 640), (690, 175), (r('User'), 175)],
     label='1', lpos=(720, 630, 'start'))
# Currency -> Rate
link(s, [(mx('Currency'), t('Currency')), (mx('Currency'), 300), (150, 300), (150, 275), (mx('Rate'), b('Rate'))])

# аудит — зависимость (пунктир) от Operation
link(s, [(r('Operation'), 480), (760, 480), (760, 420), (l('Audit'), 420)], dash='5,4', a_end='mOpenS')
s.text(763, 470, '«audit»', size=11.5, anchor='start', italic=True)
# Session -> User
link(s, [(l('Session'), 800), (690, 800), (690, 240), (l('User'), 240)], dash='5,4', a_end='mOpenS')

s.save(BASE + '/fig/fig_2_4.svg')
print('saved')
