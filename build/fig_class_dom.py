# -*- coding: utf-8 -*-
import os as _os
BASE = _os.path.dirname(_os.path.abspath(__file__))
import sys; sys.path.insert(0,BASE + '')
from svglib import *
from uml import *

W, H = 1300, 1060
s = SVG(W, H)
FS = 12
u = {}
A, WA = 30, 250
B, WB = 330, 270
C, WC = 650, 270
D, WD = 970, 280

u['Rate'] = UClass(s, A, 60, 'ExchangeRate', [
    '+ Id : int', '+ CurrencyPair : string', '+ BuyRate : decimal',
    '+ SellRate : decimal', '+ ValidFrom : datetime', '+ ValidTo : datetime',
    '+ Status : RateStatus', '+ AuthorId : int'],
    ['+ IsActiveAt(dt) : bool', '+ Publish()', '+ Approve()'], w=WA, fs=FS)
u['Currency'] = UClass(s, A, 400, 'Currency', [
    '+ Code : string', '+ Name : string', '+ Digits : int', '+ IsBase : bool'],
    ['+ Round(a : decimal) : decimal'], w=WA, fs=FS)
u['Oper'] = UClass(s, B, 60, 'ExchangeOperation', [
    '+ Id : int', '+ OperationNumber : string', '+ Direction : OperationType',
    '+ AmountFrom : decimal', '+ AmountTo : decimal',
    '+ AppliedBuyRate : decimal', '+ AppliedSellRate : decimal',
    '+ Commission : decimal', '+ CreatedAt : datetime',
    '+ Status : OperationStatus'],
    ['+ Calculate()', '+ Register()', '+ Cancel(reason : string)'], w=WB, fs=FS)
u['Client'] = UClass(s, B, 480, 'Client', [
    '+ Id : int', '+ Kind : ClientKind', '+ FullName : string',
    '+ DocumentNumber : string', '+ Phone : string'], [], w=WB, fs=FS)
u['Desk'] = UClass(s, C, 60, 'CashDesk', [
    '+ Id : int', '+ Number : string', '+ Name : string',
    '+ Address : string', '+ IsActive : bool'], [], w=WC, fs=FS)
u['Balance'] = UClass(s, C, 250, 'CashBalance', [
    '+ CashDeskId : int', '+ CurrencyCode : string',
    '+ Quantity : decimal', '+ Reserved : decimal'],
    ['+ Available() : decimal', '+ Apply(amount : decimal)'], w=WC, fs=FS)
u['Employee'] = UClass(s, C, 610, 'Employee', [
    '+ Id : int', '+ FullName : string', '+ Position : string',
    '+ CashDeskId : int'], [], w=WC, fs=FS)
u['Shift'] = UClass(s, C, 800, 'CashShift', [
    '+ Id : int', '+ OpenedAt : datetime', '+ ClosedAt : datetime',
    '+ ExpectedBalances : string', '+ FactBalances : string',
    '+ Status : ShiftStatus'],
    ['+ Open()', '+ Close()', '+ Reconcile()'], w=WC, fs=FS)
u['User'] = UClass(s, D, 60, 'User', [
    '+ Id : int', '+ Login : string', '+ PasswordHash : string',
    '+ Role : UserRole', '+ IsActive : bool', '+ EmployeeId : int'],
    ['+ CheckPassword(pwd) : bool', '+ HasAccess(action) : bool'], w=WD, fs=FS)
u['Session'] = UClass(s, D, 300, 'Session', [
    '+ Token : string', '+ UserId : int', '+ Role : UserRole',
    '+ LastSeenAt : datetime'], ['+ Expired() : bool'], w=WD, fs=FS)
u['Audit'] = UClass(s, D, 560, 'AuditRecord', [
    '+ Id : int', '+ UserId : int', '+ Action : string',
    '+ Entity : string', '+ EntityId : int', '+ CreatedAt : datetime'],
    ['+ Write()'], w=WD, fs=FS)

def path(pts, label=None, lpos=None, dash=None, a_end=None):
    poly(s, pts, a_end=a_end, dash=dash)
    if label and lpos:
        tag(s, lpos[0], lpos[1], label, size=11.5, anchor=lpos[2])

oy = lambda f: u['Oper'].y + u['Oper'].h*f
mid = lambda n, f: u[n].y + u[n].h*f

# 1. Currency -> ExchangeRate
path([(A+WA*0.5, u['Currency'].y), (A+WA*0.5, u['Rate'].bottom)], '1', (A+WA*0.5+12, u['Currency'].y-7, 'start'))
# 2. ExchangeRate -> ExchangeOperation
path([(A+WA, mid('Rate',0.30)), (B, mid('Rate',0.30))], '0..*', (A+WA-10, mid('Rate',0.30)-8, 'end'))
# 3. ExchangeOperation -> Client
path([(B+WB*0.55, u['Oper'].bottom), (B+WB*0.55, u['Client'].y)], '1', (B+WB*0.55+12, u['Client'].y-8, 'start'))
# 4. ExchangeOperation -> CashDesk (верхний обход)
path([(B+WB*0.22, u['Oper'].y), (B+WB*0.22, 30), (C+WC*0.30, 30), (C+WC*0.30, u['Desk'].y)],
     '1', (B+WB*0.22+14, 22, 'start'))
# 5. CashDesk -> CashBalance
path([(C+WC*0.30, u['Desk'].bottom), (C+WC*0.30, u['Balance'].y)], '*', (C+WC*0.30+12, u['Desk'].bottom+22, 'start'))
# 6. ExchangeOperation -> CashBalance
path([(B+WB, mid('Balance',0.42)), (C, mid('Balance',0.42))], '2', (610, mid('Balance',0.42)-8, 'middle'))
# 7. ExchangeOperation -> Employee (нижний обход слева)
path([(B+WB, mid('Employee',0.45)), (625, mid('Employee',0.45)), (625, mid('Employee',0.45)), (C, mid('Employee',0.45))],
     '1', (612, mid('Employee',0.45)-8, 'middle'))
# 8. Employee -> CashDesk
path([(C+WC, mid('Employee',0.25)), (928, mid('Employee',0.25)), (928, mid('Desk',0.80)), (C+WC, mid('Desk',0.80))],
     '1', (938, mid('Desk',0.80)-6, 'start'))
# 9. CashShift -> Employee
path([(C+WC*0.86, u['Shift'].y), (C+WC*0.86, u['Employee'].bottom)], '1', (C+WC*0.86+12, u['Shift'].y-8, 'start'))
# 10. ExchangeOperation -.-> AuditRecord
path([(B+WB*0.67, u['Oper'].bottom), (B+WB*0.67, 420), (940, 420), (940, mid('Audit',0.5)), (D, mid('Audit',0.5))],
     dash='5,4', a_end='mOpenS')
tag(s, 930, 412, '«audit»', size=11, anchor='end', italic=True)
# 11. Session -> User
path([(D+WD*0.30, u['Session'].y), (D+WD*0.30, u['User'].bottom)], '1', (D+WD*0.30+12, u['Session'].y-7, 'start'))

s.text(W/2, 1028, 'Обозначения: 1 — «один», * — «много»; 2 — две записи движения средств (списание и зачисление);',
       size=12.5, italic=True)
s.text(W/2, 1046, 'пунктирная стрелка «audit» — зависимость: каждая операция порождает запись в журнале действий',
       size=12.5, italic=True)

s.save(BASE + '/fig/fig_2_4a.svg')
print('saved')
