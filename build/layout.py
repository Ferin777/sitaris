# -*- coding: utf-8 -*-
"""Приближённый расчёт вёрстки: какие абзацы попадают на какие страницы."""
import os as _os
BASE = _os.path.dirname(_os.path.abspath(__file__))
import sys; sys.path.insert(0,BASE + '')
from svglib import M

# параметры страницы (твипы)
PAGE_H = 16838
M_TOP, M_BOT = 1134, 1134
TEXT_H = PAGE_H - M_TOP - M_BOT        # 14570
TEXT_W = 11906 - 1701 - 851            # 9354

def para_height(text, size, line, first_line, left, bold=False):
    """высота абзаца в твипах (line — точный интерлиньяж в твипах)"""
    avail = TEXT_W - left - (first_line if first_line > 0 else 0)
    size_pt = size / 2
    # средняя ширина символа Times ~ 0.47em
    chars = max(1, int(avail / (size_pt * 20 * 0.47)))
    import math
    n = max(1, math.ceil(len(text) / chars)) if text else 1
    h = n * line if line else n * size_pt * 20 * 1.15
    if first_line > 0:
        # первая строка короче на отступ — грубо учитываем отдельно
        avail0 = TEXT_W - left - first_line
        chars0 = max(1, int(avail0 / (size_pt * 20 * 0.47)))
        n0 = max(1, math.ceil(len(text) / chars0)) if text else 1
        h = n0 * line if line else h
        if n > n0:
            h = n0 * line + (n - n0) * line if line else h
    return h

def simulate(blocks, img_sizes):
    """возвращает: page_number для каждого блока, всего страниц, и якоря по bookmark"""
    y = 0.0
    page = 1
    out = []
    anchors = {}
    for b in blocks:
        if b['t'] == 'pb':
            page += 1; y = 0; out.append((page, 0)); continue
        if b['t'] == 'p':
            line = b['line'] or 360
            if b.get('page_break'):
                page += 1; y = 0
            h = para_height(b['text'], b['size'], line, b['first_line'], b['left'])
            space = (b['before'] + b['after'])
            if y + h + space > TEXT_H and y > 0:
                page += 1; y = 0
            if b.get('bookmark'): anchors[b['bookmark']] = page
            y += h + space
            out.append((page, y))
        elif b['t'] == 'tbl':
            # высота таблицы: строки по 2 строки текста min
            total = 0
            for ri, row in enumerate(b['rows']):
                # оценка высоты строки: макс. число строк в ячейке
                maxlines = 1
                for ci, cell in enumerate(row):
                    w = b['widths'][ci] - 200
                    size = b['font_size'] / 2
                    per_line = max(1, int(w / (size * 20 * 0.47)))
                    lines = 0
                    for part in str(cell).split('\n'):
                        lines += max(1, -(-len(part) // per_line))
                    maxlines = max(maxlines, lines)
                total += maxlines * (b['font_size'] / 2 * 20 * 1.2) + 120
            if y + total > TEXT_H and y > 0:
                page += 1; y = 0
            # таблица может разрываться между страницами
            y += total
            while y > TEXT_H:
                page += 1; y -= TEXT_H
            out.append((page, y))
        elif b['t'] == 'img':
            h = b['cy'] / 635  # EMU -> твипы (1 twip = 635 EMU)
            h += 400  # подпись и отступы
            if y + h > TEXT_H and y > 0:
                page += 1; y = 0
            y += h
            out.append((page, y))
        elif b['t'] == 'code':
            lh = b['size'] / 2 * 20 * 1.12
            h = lh * len(b['lines']) + 40
            if y + h > TEXT_H and y > 0:
                page += 1; y = 0
            y += h
            while y > TEXT_H:
                page += 1; y -= TEXT_H
            out.append((page, y))
        else:
            out.append((page, y))
    return out, page, anchors

def toc_height(entries):
    """высота оглавления: заголовок + строки"""
    h = 0
    h += 360 + 240  # ОГЛАВЛЕНИЕ
    for level, text, sec in entries:
        left = 0 if level == 1 else 567
        avail = TEXT_W - left
        chars = max(1, int(avail / (14 * 20 * 0.47)))
        import math
        n = max(1, math.ceil((len(text) + 8) / chars))
        h += n * 360 + 60
    return h
