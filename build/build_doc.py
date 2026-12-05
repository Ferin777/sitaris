# -*- coding: utf-8 -*-
import os as _os
BASE = _os.path.dirname(_os.path.abspath(__file__))
import sys, importlib
sys.path.insert(0,BASE + '')

TOC_ENTRIES = [
    (1, 'ВВЕДЕНИЕ', 'sec_intro'),
    (1, 'ГЛАВА 1 ИССЛЕДОВАНИЕ ПРЕДМЕТНОЙ ОБЛАСТИ', 'sec_ch1'),
    (2, '1.1 Описание предметной области', 'sec_1_1'),
    (2, '1.2 Анализ проблем предметной области и мероприятия по улучшению бизнес-процессов', 'sec_1_2'),
    (1, 'ГЛАВА 2 МОДЕЛИРОВАНИЕ ПРОЦЕССОВ РЕШАЕМОЙ ЗАДАЧИ С ИСПОЛЬЗОВАНИЕМ ОБЪЕКТНО-ОРИЕНТИРОВАННОГО ПОДХОДА', 'sec_ch2'),
    (2, '2.1 Диаграмма вариантов использования', 'sec_2_1'),
    (2, '2.2 Диаграмма последовательности', 'sec_2_2'),
    (2, '2.3 Диаграмма кооперации', 'sec_2_3'),
    (2, '2.4 Диаграмма классов', 'sec_2_4'),
    (2, '2.5 Диаграмма состояний', 'sec_2_5'),
    (2, '2.6 Диаграмма деятельности', 'sec_2_6'),
    (2, '2.7 Диаграмма компонентов', 'sec_2_7'),
    (2, '2.8 Диаграмма размещения', 'sec_2_8'),
    (1, 'ГЛАВА 3 ГЕНЕРАЦИЯ ПРОГРАММНОГО КОДА', 'sec_ch3'),
    (1, 'ЗАКЛЮЧЕНИЕ', 'sec_concl'),
    (1, 'СПИСОК ИСПОЛЬЗОВАННЫХ ИСТОЧНИКОВ', 'sec_refs'),
    (1, 'ПРИЛОЖЕНИЯ', 'sec_app'),
]

def build(pages=None, out=BASE + '/out.docx'):
    g = {'__file__': BASE + '/content_head.py'}
    exec(compile(open(BASE + '/content_head.py', encoding='utf8').read(), 'content_head.py', 'exec'), g)
    import docxlib
    importlib.reload(docxlib)
    d = g['build_doc'](docxlib, pages or {}, TOC_ENTRIES)
    probs = d.validate()
    if probs:
        raise SystemExit('ОШИБКИ ПАКЕТА: ' + '; '.join(sorted(set(probs))[:10]))
    d.build(out)
    return d

if __name__ == '__main__':
    import layout, render, json
    d = build({})
    # 1) грубая стабилизация быстрым симулятором
    for it in range(4):
        _, total, anchors = layout.simulate(d.blocks, None)
        d2 = build(anchors)
        _, total2, anchors2 = layout.simulate(d2.blocks, None)
        if anchors2 == anchors:
            d = d2; break
        d = d2
    # 2) уточнение по реальному рендеру (метрики Times)
    for it in range(3):
        n, a = render.render(d.blocks, BASE + '/pages_check')
        print('render iter', it, 'pages', n, 'anchors', a)
        if a == anchors_prev if it else False:
            break
        d = build(a)
        anchors_prev = a
    n, a = render.render(d.blocks, BASE + '/pages_check')
    print('final pages', n)
    print('final anchors', a)
    json.dump(a, open(BASE + '/anchors.json','w'))
    print('saved')
