# -*- coding: utf-8 -*-
import os as _os
import os as _os2; BASE = _os2.path.dirname(_os2.path.abspath(__file__)) if '__file__' in dir() else _os2.getcwd()
import sys; sys.path.insert(0,BASE + '')


# ============================ ОГЛАВЛЕНИЕ ============================
def build_doc(docxlib, PAGES, TOC):
    d = docxlib.Doc()
    # -------------------- ТИТУЛЬНЫЙ ЛИСТ --------------------
    d.p('МИНИСТЕРСТВО ОБРАЗОВАНИЯ РЕСПУБЛИКИ БЕЛАРУСЬ', align='center', first_line=0, line=None)
    d.p('УЧРЕЖДЕНИЕ ОБРАЗОВАНИЯ', align='center', first_line=0, line=None)
    d.p('«ПОЛЕССКИЙ ГОСУДАРСТВЕННЫЙ УНИВЕРСИТЕТ»', align='center', first_line=0, line=None, bold=True)
    d.empty(line=None)
    d.p('Факультет ________________________________', align='left', first_line=0, line=None)
    d.p('Кафедра __________________________________', align='left', first_line=0, line=None)
    d.empty(line=None); d.empty(line=None); d.empty(line=None)
    d.p('Оценка', align='right', first_line=0, line=None)
    d.p('самостоятельной работы ____________', align='right', first_line=0, line=None)
    d.empty(line=None); d.empty(line=None); d.empty(line=None); d.empty(line=None)
    d.p('САМОСТОЯТЕЛЬНАЯ РАБОТА', align='center', first_line=0, line=None, bold=True, size=32)
    d.p('по дисциплине: «Средства и технологии анализа и разработки', align='center', first_line=0, line=None)
    d.p('информационных систем»', align='center', first_line=0, line=None)
    d.p('на тему: «Сетевая программная система управления', align='center', first_line=0, line=None, bold=True)
    d.p('валютно-обменными операциями банка»', align='center', first_line=0, line=None, bold=True)
    d.empty(line=None); d.empty(line=None); d.empty(line=None); d.empty(line=None); d.empty(line=None)
    d.p('Исполнитель:', align='right', first_line=0, line=None)
    d.p('студент группы № ________', align='right', first_line=0, line=None)
    d.p('___________________________', align='right', first_line=0, line=None)
    d.p('(инициалы, фамилия)', align='right', first_line=0, line=None, size=24)
    d.empty(line=None); d.empty(line=None)
    d.p('Научный руководитель:', align='right', first_line=0, line=None)
    d.p('___________________________', align='right', first_line=0, line=None)
    d.p('(инициалы, фамилия; учёная степень, звание)', align='right', first_line=0, line=None, size=24)
    d.empty(line=None); d.empty(line=None); d.empty(line=None)
    d.p('Пинск, 2026', align='center', first_line=0, line=None)
    d.pagebreak()

    # -------------------- ОГЛАВЛЕНИЕ --------------------
    d.p('ОГЛАВЛЕНИЕ', align='center', first_line=0, line=None, bold=True, after=240)
    for level, text, sec in TOC:
        left = 0 if level == 1 else 567
        pxy = PAGES.get(sec, '')
        p = ('<w:p><w:pPr>'
             f'<w:pStyle w:val="{"11" if level==1 else "20"}"/>'
             f'<w:tabs><w:tab w:val="right" w:leader="dot" w:pos="9345"/></w:tabs>'
             f'<w:spacing w:line="360" w:lineRule="exact" w:after="60"/>'
             + (f'<w:ind w:left="{left}"/>' if left else '') +
             '<w:jc w:val="left"/></w:pPr>'
             f'<w:r><w:t xml:space="preserve">{text}</w:t></w:r>'
             f'<w:r><w:tab/><w:t>{pxy}</w:t></w:r></w:p>')
        d.body.append(p)
        d.blocks.append({'t':'p','text':text+' '+str(pxy or '') if pxy else text,'first_line':0,'left':left,'size':28,
                         'line':360,'before':0,'after':60,'keep_next':False,'page_break':False,
                         'style':'11' if level==1 else '20','bookmark':None})
    d.pagebreak()

    import os
    g = {'d': d, 'docxlib': docxlib, 'FIG': BASE + '/fig_png/'}
    exec(compile(open(BASE + '/body.py', encoding='utf8').read(), 'body.py', 'exec'), g)
    return d

