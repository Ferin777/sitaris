# -*- coding: utf-8 -*-
"""Проверочный рендер блоков документа в страницы PNG (контроль вёрстки)."""
import os as _os
BASE = _os.path.dirname(_os.path.abspath(__file__))
import sys, os, math
sys.path.insert(0,BASE + '')
from PIL import Image, ImageDraw, ImageFont

SCALE = 110/1440.0
PAGE_W, PAGE_H = 11906, 16838
M_L, M_R, M_T, M_B = 1701, 851, 1134, 1134
TEXT_W = PAGE_W - M_L - M_R
FONT   = '/tmp/svgwork/ex/400Regular/Tinos_400Regular.ttf'
FONT_B = '/tmp/svgwork/ex/700Bold/Tinos_700Bold.ttf'
FONT_I = '/tmp/svgwork/ex/400Regular_Italic/Tinos_400Regular_Italic.ttf'
FONT_C = '/tmp/svgwork/exc/400Regular/Cousine_400Regular.ttf'
P = lambda tw: tw*SCALE   # твипы -> px

def wrap(draw, text, font, max_w):
    words = text.split(' ')
    lines, cur = [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if draw.textlength(t, font=font) <= max_w or not cur:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines or ['']

class Renderer:
    def __init__(self, outdir=BASE + '/pages'):
        self.outdir = outdir; os.makedirs(outdir, exist_ok=True)
        import glob
        self._img_seq = sorted(glob.glob(BASE + '/fig_png/fig_*.png'))
        self._img_i = 0
        self.pages = []; self.img=None; self.draw=None; self.y=M_T; self.anchors={}
        self.newpage()
    def newpage(self):
        if self.img:
            if self.pageno > 1:   # на титуле номер не печатается (titlePg)
                f = self.font(12)
                num = str(self.pageno)
                self.draw.text((P(PAGE_W)/2 - self.draw.textlength(num, font=f)/2, P(PAGE_H-M_B)+P(300)),
                               num, font=f, fill='black')
            self.pages.append(self.img)
            self.img = None
        self.pageno = getattr(self, 'pageno', 0) + 1
        self.img = Image.new('RGB', (int(PAGE_W*SCALE), int(PAGE_H*SCALE)), 'white')
        self.draw = ImageDraw.Draw(self.img); self.y = P(M_T)
    def font(self, size_pt, bold=False, italic=False, mono=False):
        px = max(6, int(round(size_pt * 110/72)))
        if mono: return ImageFont.truetype(FONT_C, px)
        return ImageFont.truetype(FONT_B if bold else FONT, px)
    def ensure(self, h):
        if self.y + h > P(PAGE_H - M_B):
            self.newpage()
    def para(self, text, size_pt, line_tw, left=0, first=0, bold=False, align='left', before=0, after=0):
        d = self.draw
        line_tw = line_tw if line_tw else int(size_pt*20*0.62)
        f = self.font(size_pt, bold=bold)
        line_h = P(line_tw)
        if line_h < size_pt*20*SCALE*1.15: line_h = size_pt*20*SCALE*1.15
        self.y += P(before)
        max_w = P(TEXT_W - left)
        if not text:
            self.ensure(line_h); self.y += line_h; self.y += P(after); return
        first_ind = P(first) if first and first > 0 else 0
        # вёрстка с учётом красной строки
        lines=[]; cur=''; is_first=True
        for w in text.split(' '):
            avail = max_w - (first_ind if is_first else 0)
            t = (cur+' '+w).strip()
            if d.textlength(t, font=f) <= avail or not cur:
                cur=t
            else:
                lines.append(cur); cur=w; is_first=False
        if cur: lines.append(cur)
        for i, ln in enumerate(lines):
            self.ensure(line_h)
            wpx = d.textlength(ln, font=f)
            if align=='center': x = P(M_L+left) + (max_w - wpx)/2
            elif align=='right': x = P(M_L+left) + max_w - wpx
            else: x = P(M_L+left) + (first_ind if i==0 else 0)
            self.draw.text((x, self.y + line_h*0.12), ln, font=f, fill='black')
            self.y += line_h
        self.y += P(after)
    def table(self, rows, widths, fs_pt, header=True):
        d=self.draw
        f = self.font(fs_pt); fb = self.font(fs_pt, bold=True)
        row_h=[]
        for ri,row in enumerate(rows):
            mx=1
            for ci,cell in enumerate(row):
                use = fb if (ri==0 and header) else f
                for part in str(cell).split('\n'):
                    mx = max(mx, len(wrap(d, part, use, P(widths[ci]-170))))
            row_h.append(mx*(fs_pt*110/72*1.18) + P(70))
        if self.y + row_h[0] > P(PAGE_H - M_B) and self.y > P(M_T): self.newpage()
        for ri,row in enumerate(rows):
            h = row_h[ri]
            if self.y + h > P(PAGE_H - M_B):
                self.newpage()
            d = self.draw
            x = M_L
            for ci,cell in enumerate(row):
                w = widths[ci]
                fill = '#f2f2f2' if (ri==0 and header) else None
                d.rectangle([P(x), self.y, P(x+w), self.y+h], fill=fill, outline='black')
                use = fb if (ri==0 and header) else f
                ty = self.y + P(35)
                for part in str(cell).split('\n'):
                    for ln in wrap(d, part, use, P(w-170)):
                        d.text((P(x+85), ty), ln, font=use, fill='black')
                        ty += fs_pt*110/72*1.18
                x += w
            self.y += h
        self.y += P(140)
    def image(self, cx, cy, caption, path=None):
        h = cy/635*SCALE; w = cx/635*SCALE
        if self.y + h + P(400) > P(PAGE_H-M_B) and self.y > P(M_T): self.newpage()
        x0 = P(PAGE_W/2) - w/2
        from PIL import Image as _I
        try:
            src = _I.open(path or self._img_seq[self._img_i]).convert('RGB')
            src = src.resize((max(1,int(w)), max(1,int(h))))
            self.img.paste(src, (int(x0), int(self.y)))
        except Exception:
            self.draw.rectangle([x0, self.y, x0+w, self.y+h], fill='#eeeeee', outline='#555')
        self.y += h + P(80)
        self.y += P(560)
    def tocline(self, text, size_pt, left=0, bold=False, align='left'):
        import re as _re
        m = _re.search(r'\s(\d+)$', text)
        num = m.group(1) if m else ''
        title = text[:m.start()] if m else text
        line_tw = 360
        line_h = P(line_tw)
        if self.y + line_h > P(PAGE_H - M_B): self.newpage()
        f = self.font(size_pt, bold=bold)
        x = P(M_L + left)
        max_w = P(TEXT_W - left) - (self.draw.textlength(num, font=f) + P(120) if num else 0)
        lines = wrap(self.draw, title, f, max_w)
        for i, ln in enumerate(lines):
            pre = ''.join(ch if ch == ' ' else '.' for ch in ln) if False else ''
            self.draw.text((x, self.y + line_h*0.12), ln, font=f, fill='black')
            self.y += line_h
        if num:
            self.y -= line_h
            # точки до номера
            last = lines[-1]
            tw = self.draw.textlength(last, font=f)
            dots_w = P(TEXT_W - left) - tw - self.draw.textlength(num, font=f) - P(80)
            if 0 < dots_w < max_w:
                dt = '.' * max(1, int(dots_w / self.draw.textlength('.', font=f)))
                self.draw.text((x + tw, self.y + line_h*0.12), dt, font=f, fill='black')
            self.draw.text((P(M_L + TEXT_W) - self.draw.textlength(num, font=f), self.y + line_h*0.12),
                           num, font=f, fill='black')
            self.y += line_h
        self.y += P(60)

    def code(self, lines, size_pt):
        f = self.font(size_pt, mono=True)
        lh = size_pt*110/72*1.15
        for ln in lines:
            if self.y + lh > P(PAGE_H-M_B): self.newpage()
            self.draw.text((P(M_L+425), self.y), ln, font=f, fill='black')
            self.y += lh
    def finish(self):
        if self.img: self.pages.append(self.img)
        for i,pg in enumerate(self.pages,1): pg.save(f'{self.outdir}/page{i:02d}.png')
        return len(self.pages)

def render(blocks, outdir=BASE + '/pages'):
    r = Renderer(outdir)
    for b in blocks:
        if b['t']=='pb': r.newpage(); continue
        if b.get('bookmark'): r.anchors[b['bookmark']] = len(r.pages) + 1
        if b['t']=='p':
            al = b.get('align') or ('both' if b['text'] else 'left')
            if b.get('style') in ('11','20') and b['text'][:3] not in ('ОГЛ',):
                r.tocline(b['text'], b['size']/2, b['left'] or 0, bold=False, align='left')
                continue
            r.para(b['text'], b['size']/2, b['line'] or 360, left=b['left'] or 0,
                   first=b['first_line'] if b['first_line'] and b['first_line']>0 else 0,
                   bold=b.get('style') in ('1','2'), align=al,
                   before=b['before'], after=b['after'])
        elif b['t']=='tbl': r.table(b['rows'], b['widths'], b['font_size']/2, b['header'])
        elif b['t']=='img': r.image(b['cx'], b['cy'], b.get('caption'), b.get('path'))
        elif b['t']=='code': r.code(b['lines'], b['size']/2)
    n = r.finish()
    return n, r.anchors

if __name__ == '__main__':
    import build_doc, json
    try: pg = json.load(open(BASE + '/anchors.json'))
    except Exception: pg = {}
    d = build_doc.build(pg)
    n,a = render(d.blocks)
    print('pages:', n)
    print('anchors:', a)
