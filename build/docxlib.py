# -*- coding: utf-8 -*-
"""Сборка .docx вручную: точный контроль над форматированием по методичке ПолесГУ."""
import os, shutil, zipfile, re
BASE = os.path.dirname(os.path.abspath(__file__))
from xml.sax.saxutils import escape

NS = ('xmlns:wpc="http://schemas.microsoft.com/office/word/2010/wordprocessingCanvas" '
      'xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006" '
      'xmlns:o="urn:schemas-microsoft-com:office:office" '
      'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
      'xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math" '
      'xmlns:v="urn:schemas-microsoft-com:vml" '
      'xmlns:wp14="http://schemas.microsoft.com/office/word/2010/wordprocessingDrawing" '
      'xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" '
      'xmlns:w10="urn:schemas-microsoft-com:office:word" '
      'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
      'xmlns:w14="http://schemas.microsoft.com/office/word/2010/wordml" '
      'xmlns:w15="http://schemas.microsoft.com/office/word/2012/wordml" '
      'xmlns:w16se="http://schemas.microsoft.com/office/word/2015/wordml/symex" '
      'xmlns:w16cid="http://schemas.microsoft.com/office/word/2016/wordml/cid" '
      'xmlns:w16="http://schemas.microsoft.com/office/word/2018/wordml" '
      'xmlns:w16cex="http://schemas.microsoft.com/office/word/2018/wordml/cex" '
      'xmlns:w16sdtdh="http://schemas.microsoft.com/office/word/2020/wordml/sdtdatahash" '
      'mc:Ignorable="w14 w15 w16se w16cid w16 w16cex w16sdtdh"')

def rpr(size=28, bold=False, italic=False, font=None, color=None, no_proof=False):
    p = []
    if font:
        p.append(f'<w:rFonts w:ascii="{font}" w:hAnsi="{font}" w:cs="{font}"/>')
    if bold: p.append('<w:b/><w:bCs/>')
    if italic: p.append('<w:i/><w:iCs/>')
    if color: p.append(f'<w:color w:val="{color}"/>')
    if size: p.append(f'<w:sz w:val="{size}"/><w:szCs w:val="{size}"/>')
    if no_proof: p.append('<w:noProof/>')
    return '<w:rPr>' + ''.join(p) + '</w:rPr>' if p else ''

def run(text, size=None, bold=False, italic=False, font=None, color=None, no_proof=False, br=False):
    r = ''
    if br:
        r += '<w:br/>'
    if size or bold or italic or font or color or no_proof:
        r += rpr(size, bold, italic, font, color, no_proof)
    r += f'<w:t xml:space="preserve">{escape(text)}</w:t>'
    return f'<w:r>{r}</w:r>'

class Doc:
    def __init__(self):
        self.body = []
        self.images = []   # (rId, path)
        self._next_rid = 10
        self._bookmark = 100
        self.toc_entries = []   # (level, text, bookmark)
        self._img_num = 1
        self.blocks = []        # запись блоков для симулятора вёрстки
        self.toc_index = None   # позиция в body, куда вставляется оглавление

    # ---------- абзацы ----------
    def p(self, text='', align='both', first_line=709, size=28, bold=False, italic=False,
          font=None, line=360, before=0, after=0, style=None, keep_next=False, page_break=False,
          color=None, left=None, hanging=None, spacing_rule='exact', bookmark=None):
        ppr = []
        if style: ppr.append(f'<w:pStyle w:val="{style}"/>')
        if page_break: ppr.append('<w:pageBreakBefore/>')
        if keep_next: ppr.append('<w:keepNext/>')
        sp = []
        if before: sp.append(f'w:before="{before}"')
        if after: sp.append(f'w:after="{after}"')
        if line: sp.append(f'w:line="{line}" w:lineRule="{spacing_rule}"')
        if sp: ppr.append('<w:spacing ' + ' '.join(sp) + '/>')
        ind = []
        if left is not None: ind.append(f'w:left="{left}"')
        if hanging is not None: ind.append(f'w:hanging="{hanging}"')
        elif first_line: ind.append(f'w:firstLine="{first_line}"')
        if ind: ppr.append('<w:ind ' + ' '.join(ind) + '/>')
        if align: ppr.append(f'<w:jc w:val="{align}"/>')
        self.blocks.append({'t':'p','text':text,'first_line':first_line if hanging is None else -hanging,
                            'left':left or 0,'size':size,'line':line,'before':before,'after':after,
                            'keep_next':keep_next,'page_break':page_break,'style':style,
                            'bookmark':bookmark[1] if (bookmark and len(bookmark)==2) else None,'align':align})
        inner = ''
        if bookmark and len(bookmark) == 2:
            inner += f'<w:bookmarkStart w:id="{bookmark[0]}" w:name="{bookmark[1]}"/>'
        if text:
            inner += run(text, size=size, bold=bold, italic=italic, font=font, color=color)
        if bookmark and len(bookmark) == 2:
            inner += f'<w:bookmarkEnd w:id="{bookmark[0]}"/>'
        self.body.append(f'<w:p><w:pPr>{"".join(ppr)}</w:pPr>{inner}</w:p>')

    def heading(self, text, level=1, bookmark=None):
        if bookmark and len(bookmark) == 1:
            self._bookmark += 1
            bookmark = (self._bookmark, bookmark[0])
        if level == 1:
            self.p(text, align='center', first_line=0, size=28, bold=False, style='1',
                   keep_next=True, line=360, before=0, after=360, bookmark=bookmark)
            if bookmark and len(bookmark)==2: self.toc_entries.append((1, text, bookmark[1]))
        else:
            self.p(text, align='both', first_line=709, size=28, bold=True, style='2',
                   keep_next=True, line=360, before=240, after=240, bookmark=bookmark)
            if bookmark and len(bookmark)==2: self.toc_entries.append((2, text, bookmark[1]))

    def empty(self, line=360):
        self.blocks.append({'t':'p','text':'','first_line':0,'left':0,'size':28,'line':line,
                            'before':0,'after':0,'keep_next':False,'page_break':False,'style':None,'bookmark':None})
        sp = f'<w:spacing w:line="{line}" w:lineRule="exact"/>' if isinstance(line,int) else '<w:spacing w:before="0" w:after="0"/>'
        self.body.append(f'<w:p><w:pPr>{sp}</w:pPr></w:p>')

    def pagebreak(self):
        self.blocks.append({'t':'pb'})
        self.body.append('<w:p><w:r><w:br w:type="page"/></w:r></w:p>')

    def toc_placeholder(self):
        '''Отмечает место, куда будет вставлено оглавление.'''
        self.toc_index = len(self.body)
        self.blocks.append({'t':'toc'})

    def new_bookmark(self, name):
        self._bookmark += 1
        return (self._bookmark, name)

    # ---------- таблица ----------
    def table(self, rows, widths, header=True, font_size=24, align_cols=None,
              shade_header='F2F2F2', repeat_header=True, indent=None, align_table='center'):
        """"""
        total = sum(widths)
        tbl = ['<w:tbl><w:tblPr>',
               '<w:tblStyle w:val="ac"/>',
               f'<w:tblW w:w="{total}" w:type="dxa"/>',
               f'<w:jc w:val="{align_table}"/>' if align_table else '',
               '<w:tblLayout w:type="fixed"/>',
               '<w:tblLook w:val="04A0" w:firstRow="1" w:lastRow="0" w:firstColumn="1" w:lastColumn="0" w:noHBand="0" w:noVBand="1"/>',
               '</w:tblPr><w:tblGrid>']
        for w in widths:
            tbl.append(f'<w:gridCol w:w="{w}"/>')
        tbl.append('</w:tblGrid>')
        for ri, row in enumerate(rows):
            is_head = header and ri == 0
            tbl.append('<w:tr>')
            if is_head and repeat_header:
                tbl.append('<w:trPr><w:cantSplit/><w:tblHeader/></w:trPr>')
            else:
                tbl.append('<w:trPr><w:cantSplit/></w:trPr>')
            for ci, cell in enumerate(row):
                w = widths[ci]
                al = 'center' if is_head else (align_cols[ci] if align_cols else 'left')
                tbl.append(f'<w:tc><w:tcPr><w:tcW w:w="{w}" w:type="dxa"/>')
                if is_head:
                    tbl.append(f'<w:shd w:val="clear" w:color="auto" w:fill="{shade_header}"/>')
                tbl.append('<w:vAlign w:val="center"/></w:tcPr>')
                lines = str(cell).split('\n')
                for li, line in enumerate(lines):
                    ppr = f'<w:pPr><w:spacing w:line="240" w:lineRule="auto" w:before="20" w:after="20"/><w:jc w:val="{al}"/></w:pPr>'
                    r = run(line, size=font_size, bold=is_head)
                    tbl.append(f'<w:p>{ppr}{r}</w:p>')
                tbl.append('</w:tc>')
            tbl.append('</w:tr>')
        tbl.append('</w:tbl>')
        self.blocks.append({'t':'tbl','rows':rows,'widths':widths,'font_size':font_size,'header':header})
        self.body.append(''.join(tbl))
        # Word требует абзац после таблицы перед следующей таблицей — добавим пустой при необходимости

    def caption(self, text, before=120, after=60, keep_next=False, align='left'):
        self.p(text, align=align, first_line=0, size=28, line=360, before=before, after=after,
               keep_next=keep_next)

    # ---------- рисунок ----------
    def image(self, path, width_cm=15.0, max_height_cm=21.0, caption=None):
        from PIL import Image
        im = Image.open(path)
        wpx, hpx = im.size
        cx = int(width_cm * 360000)
        cy = int(cx * hpx / wpx)
        if cy > int(max_height_cm * 360000):
            cy = int(max_height_cm * 360000)
            cx = int(cy * wpx / hpx)
        self.blocks.append({'t':'img','cx':cx,'cy':cy,'caption':caption,'path':path})
        rid = f'rIdImg{self._img_num}'
        self._img_num += 1
        self.images.append((rid, path))
        self.body.append(
            '<w:p><w:pPr><w:keepNext/><w:spacing w:before="120" w:after="60" w:line="240" w:lineRule="auto"/>'
            '<w:jc w:val="center"/></w:pPr><w:r><w:drawing>'
            f'<wp:inline distT="0" distB="0" distL="0" distR="0">'
            f'<wp:extent cx="{cx}" cy="{cy}"/><wp:effectExtent l="0" t="0" r="0" b="0"/>'
            f'<wp:docPr id="{self._img_num}" name="Рисунок {self._img_num}"/>'
            '<wp:cNvGraphicFramePr><a:graphicFrameLocks xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" noChangeAspect="1"/></wp:cNvGraphicFramePr>'
            '<a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
            '<a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
            '<pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture">'
            f'<pic:nvPicPr><pic:cNvPr id="{self._img_num}" name="image{self._img_num}.png"/><pic:cNvPicPr/></pic:nvPicPr>'
            f'<pic:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
            f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
            '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic></a:graphicData></a:graphic>'
            '</wp:inline></w:drawing></w:r></w:p>')
        if caption:
            self.p(caption, align='center', first_line=0, size=28, line=360, before=60, after=240)

    # ---------- код ----------
    def code(self, lines, size=20):
        self.blocks.append({'t':'code','lines':lines,'size':size})
        for line in lines:
            text = line.replace('\t', '    ')
            self.body.append(
                '<w:p><w:pPr><w:keepLines/><w:spacing w:line="240" w:lineRule="auto" w:before="0" w:after="0"/>'
                '<w:ind w:left="425" w:firstLine="0"/></w:pPr>'
                f'<w:r><w:rPr><w:rFonts w:ascii="Courier New" w:hAnsi="Courier New" w:cs="Courier New"/>'
                f'<w:sz w:val="{size}"/><w:szCs w:val="{size}"/></w:rPr>'
                f'<w:t xml:space="preserve">{escape(text)}</w:t></w:r></w:p>')

    # ---------- проверка пакета ----------
    def validate(self):
        """Ловит ошибки, из-за которых Word пишет «проблемы с содержимым»."""
        problems = []
        doc = ''.join(self.body)
        # 1) недопустимые значения числовых атрибутов (например w:line="None")
        for m in re.finditer(r'w:(line|before|after|left|right|firstLine|hanging|sz|szCs|top|bottom|width|w|val)="([^"]*)"', doc):
            attr, v = m.group(1), m.group(2)
            if attr in ('val', 'w'):     # val бывает строковым, проверим только размеры
                continue
            if v == '' or not re.fullmatch(r'-?\d+', v):
                problems.append(f'w:{attr}="{v}"')
        # 2) незакрытые теги
        for tag in ('w:p', 'w:tbl', 'w:tr', 'w:tc', 'w:r'):
            if doc.count(f'<{tag}>') != doc.count(f'</{tag}>'):
                problems.append(f'несбалансирован {tag}')
        # 3) пустые w:t без xml:space
        # 4) неэкранированный амперсанд
        if re.search(r'&(?!amp;|lt;|gt;|quot;|apos;|#\d+;)', doc):
            problems.append('неэкранированный &')
        # 5) дубли w:pStyle и пустые rPr
        if re.search(r'<w:rPr>\s*</w:rPr>', doc):
            problems.append('пустой rPr')
        return problems

    # ---------- сборка ----------
    def build(self, out_path, footer=True):
        os.makedirs(BASE + '/pkg/word/media', exist_ok=True)
        os.makedirs(BASE + '/pkg/word/_rels', exist_ok=True)
        os.makedirs(BASE + '/pkg/_rels', exist_ok=True)
        os.makedirs(BASE + '/pkg/docProps', exist_ok=True)
        # изображения
        rel_img = []
        for rid, path in self.images:
            name = os.path.basename(path)
            shutil.copy(path, f'{BASE}/pkg/word/media/{name}')
            rel_img.append(f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/{name}"/>')
        rels = [
            '<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/settings" Target="settings.xml"/>',
            '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>',
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/numbering" Target="numbering.xml"/>',
            '<Relationship Id="rId5" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footnotes" Target="footnotes.xml"/>',
            '<Relationship Id="rId6" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/endnotes" Target="endnotes.xml"/>',
            '<Relationship Id="rId16" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/fontTable" Target="fontTable.xml"/>',
            '<Relationship Id="rId17" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/theme" Target="theme/theme1.xml"/>',
        ]
        if footer:
            rels.append('<Relationship Id="rId15" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer" Target="footer1.xml"/>')
        rels += rel_img
        open(BASE + '/pkg/word/_rels/document.xml.rels', 'w', encoding='utf8').write(
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            + ''.join(rels) + '</Relationships>')
        sect = ('<w:sectPr><w:footerReference w:type="default" r:id="rId15"/>'
                '<w:pgSz w:w="11906" w:h="16838"/>'
                '<w:pgMar w:top="1134" w:right="851" w:bottom="1134" w:left="1701" w:header="708" w:footer="567" w:gutter="0"/>'
                '<w:cols w:space="720"/><w:titlePg/><w:docGrid w:linePitch="381"/></w:sectPr>')
        doc = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
               f'<w:document {NS}><w:body>' + ''.join(self.body) + sect + '</w:body></w:document>')
        open(BASE + '/pkg/word/document.xml', 'w', encoding='utf8').write(doc)
        # прочие части
        for f in ['styles.xml', 'footer1.xml', 'settings.xml', 'fontTable.xml', 'numbering.xml',
                  'footnotes.xml', 'endnotes.xml']:
            shutil.copy(f'{BASE}/{f}', f'{BASE}/pkg/word/{f}')
        os.makedirs(BASE + '/pkg/word/theme', exist_ok=True)
        shutil.copy(BASE + '/theme1.xml', BASE + '/pkg/word/theme/theme1.xml')
        open(BASE + '/pkg/word/_rels/footer1.xml.rels', 'w', encoding='utf8').write(
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"/>')
        open(BASE + '/pkg/_rels/.rels', 'w', encoding='utf8').write(
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>'
            '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>'
            '<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties" Target="docProps/app.xml"/>'
            '</Relationships>')
        open(BASE + '/pkg/docProps/core.xml', 'w', encoding='utf8').write(
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
            '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
            'xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" '
            'xmlns:dcmitype="http://purl.org/dc/dcmitype/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
            '<dc:title>Сетевая программная система управления валютно-обменными операциями банка</dc:title>'
            '<dc:creator></dc:creator><cp:lastModifiedBy></cp:lastModifiedBy><cp:revision>1</cp:revision>'
            '</cp:coreProperties>')
        open(BASE + '/pkg/docProps/app.xml', 'w', encoding='utf8').write(
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
            '<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties" '
            'xmlns:vt="http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes">'
            '<Application>Microsoft Office Word</Application></Properties>')
        open(BASE + '/pkg/[Content_Types].xml', 'w', encoding='utf8').write(
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
            '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
            '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
            '<Default Extension="xml" ContentType="application/xml"/>'
            '<Default Extension="png" ContentType="image/png"/>'
            '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
            '<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>'
            '<Override PartName="/word/settings.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.settings+xml"/>'
            '<Override PartName="/word/footer1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/>'
            '<Override PartName="/word/numbering.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.numbering+xml"/>'
            '<Override PartName="/word/footnotes.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footnotes+xml"/>'
            '<Override PartName="/word/endnotes.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.endnotes+xml"/>'
            '<Override PartName="/word/fontTable.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.fontTable+xml"/>'
            '<Override PartName="/word/theme/theme1.xml" ContentType="application/vnd.openxmlformats-officedocument.theme+xml"/>'
            '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>'
            '<Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>'
            '</Types>')
        # zip
        if os.path.exists(out_path):
            os.remove(out_path)
        zf = zipfile.ZipFile(out_path, 'w', zipfile.ZIP_DEFLATED)
        base = BASE + '/pkg'
        order = ['[Content_Types].xml', '_rels/.rels', 'word/document.xml', 'word/_rels/document.xml.rels',
                 'word/styles.xml', 'word/settings.xml', 'word/footer1.xml', 'word/_rels/footer1.xml.rels',
                 'word/numbering.xml', 'word/footnotes.xml', 'word/endnotes.xml', 'word/fontTable.xml',
                 'word/theme/theme1.xml', 'docProps/core.xml', 'docProps/app.xml']
        for f in order:
            zf.write(os.path.join(base, f), f)
        for rid, path in self.images:
            name = os.path.basename(path)
            zf.write(path, f'word/media/{name}')
        zf.close()
        return out_path
