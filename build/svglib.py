# -*- coding: utf-8 -*-
"""Мини-библиотека для UML-диаграмм в SVG с точными метриками Tinos (Times New Roman)."""
from fontTools.ttLib import TTFont

FONT_FILES = {
    ('Tinos', 400, False): '/tmp/svgwork/ex/400Regular/Tinos_400Regular.ttf',
    ('Tinos', 700, False): '/tmp/svgwork/ex/700Bold/Tinos_700Bold.ttf',
    ('Tinos', 400, True):  '/tmp/svgwork/ex/400Regular_Italic/Tinos_400Regular_Italic.ttf',
    ('Tinos', 700, True):  '/tmp/svgwork/ex/700Bold_Italic/Tinos_700Bold_Italic.ttf',
    ('Cousine', 400, False): '/tmp/svgwork/exc/400Regular/Cousine_400Regular.ttf',
}
_cache = {}

class Metrics:
    def __init__(self):
        self.data = {}
        for key, path in FONT_FILES.items():
            f = TTFont(path)
            self.data[key] = (f.getBestCmap(), f['hmtx'], f['head'].unitsPerEm)
        # widths of common missing glyphs (approx, in em)
        self.fallback = {'→':0.75,'←':0.75,'↑':0.75,'↓':0.75,'≤':0.55,'≥':0.55,'✓':0.7,'⚠':0.8,'•':0.35}
    def width(self, s, size, bold=False, italic=False, family='Tinos'):
        cmap, hmtx, upem = self.data[(family, 700 if bold else 400, bool(italic))]
        w = 0.0
        for ch in s:
            o = ord(ch)
            if o in cmap:
                w += hmtx[cmap[o]][0]
            else:
                w += self.fallback.get(ch, 0.55) * upem
        return w * size / upem

M = Metrics()

def esc(s):
    return (s.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
             .replace('"','&quot;'))

class SVG:
    def __init__(self, w, h, bg='#ffffff'):
        self.w, self.h = w, h
        self.parts = []
        self.defs = []
        self.bg = bg
        self._marker_defs()
    def _marker_defs(self):
        defs = '''<defs>
  <marker id="mOpen" viewBox="0 0 12 12" refX="10.5" refY="6" markerWidth="9" markerHeight="9" orient="auto-start-reverse">
    <path d="M1,1 L11,6 L1,11 z" fill="#ffffff" stroke="#000000" stroke-width="1"/></marker>
  <marker id="mOpenS" viewBox="0 0 12 12" refX="10.5" refY="6" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
    <path d="M1,1 L11,6 L1,11 z" fill="#ffffff" stroke="#000000" stroke-width="1"/></marker>
  <marker id="mSolid" viewBox="0 0 12 12" refX="10.5" refY="6" markerWidth="9" markerHeight="9" orient="auto-start-reverse">
    <path d="M1,1 L11,6 L1,11 z" fill="#000000" stroke="#000000" stroke-width="1"/></marker>
  <marker id="mDiamond" viewBox="0 0 14 10" refX="12.5" refY="5" markerWidth="12" markerHeight="10" orient="auto-start-reverse">
    <path d="M1,5 L7,1.2 L13,5 L7,8.8 z" fill="#ffffff" stroke="#000000" stroke-width="1"/></marker>
  <marker id="mDiamondF" viewBox="0 0 14 10" refX="12.5" refY="5" markerWidth="12" markerHeight="10" orient="auto-start-reverse">
    <path d="M1,5 L7,1.2 L13,5 L7,8.8 z" fill="#000000" stroke="#000000" stroke-width="1"/></marker>
  <marker id="mCircle" viewBox="0 0 12 12" refX="10.5" refY="6" markerWidth="11" markerHeight="11" orient="auto-start-reverse">
    <circle cx="6" cy="6" r="4.4" fill="#ffffff" stroke="#000000" stroke-width="1"/></marker>
</defs>'''
        self.defs.append(defs)
    # ---------- primitives ----------
    def rect(self, x, y, w, h, fill='#ffffff', stroke='#000000', sw=1.1, rx=0, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ''
        st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ' stroke="none"'
        self.parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}"{st}{d}/>')
    def line(self, x1, y1, x2, y2, sw=1.1, dash=None, marker_end=None, marker_start=None, color='#000000'):
        d = f' stroke-dasharray="{dash}"' if dash else ''
        me = f' marker-end="url(#{marker_end})"' if marker_end else ''
        ms = f' marker-start="url(#{marker_start})"' if marker_start else ''
        self.parts.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" stroke-width="{sw}"{d}{me}{ms}/>')
    def poly(self, pts, fill='none', stroke='#000000', sw=1.1, closed=False, dash=None,
             marker_end=None, marker_start=None):
        p = ' '.join(f'{x:.1f},{y:.1f}' for x,y in pts)
        tag = 'polygon' if closed else 'polyline'
        d = f' stroke-dasharray="{dash}"' if dash else ''
        me = f' marker-end="url(#{marker_end})"' if marker_end else ''
        ms = f' marker-start="url(#{marker_start})"' if marker_start else ''
        self.parts.append(f'<{tag} points="{p}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"{d}{me}{ms}/>')
    def path(self, d, fill='none', stroke='#000000', sw=1.1, dash=None, marker_end=None, marker_start=None):
        dd = f' stroke-dasharray="{dash}"' if dash else ''
        me = f' marker-end="url(#{marker_end})"' if marker_end else ''
        ms = f' marker-start="url(#{marker_start})"' if marker_start else ''
        self.parts.append(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{dd}{me}{ms}/>')
    def ellipse(self, cx, cy, rx, ry, fill='#ffffff', stroke='#000000', sw=1.1, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ''
        self.parts.append(f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')
    def circle(self, cx, cy, r, fill='#000000', stroke='#000000', sw=1.1):
        self.parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
    def text(self, x, y, s, size=14, bold=False, italic=False, anchor='middle', family='Tinos',
             color='#000000', lh=None):
        """anchor: start | middle | end; y = baseline"""
        fw = ' font-weight="700"' if bold else ''
        fs = ' font-style="italic"' if italic else ''
        self.parts.append(f'<text x="{x:.1f}" y="{y:.1f}" font-family="{family}" font-size="{size}"{fw}{fs} '
                          f'text-anchor="{ {"start":"start","middle":"middle","end":"end"}[anchor] }" fill="{color}">{esc(s)}</text>')
    def textblock(self, cx, cy, lines, size=14, bold=False, italic=False, lh=None, anchor='middle', color='#000000', family='Tinos'):
        """lines: list of (text) or (text, dict overrides). cy = centre of block"""
        lh = lh or size*1.22
        lines = [(l,{}) if isinstance(l,str) else l for l in lines]
        n = len(lines)
        y0 = cy - (n-1)*lh/2
        for i,(t,ov) in enumerate(lines):
            self.text(cx, y0 + i*lh, t, size=ov.get('size',size), bold=ov.get('bold',bold),
                      italic=ov.get('italic',italic), anchor=anchor, color=ov.get('color',color),
                      family=ov.get('family',family))
    def save(self, path, scale=1.0):
        head = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w*scale:.0f}" height="{self.h*scale:.0f}" '
                f'viewBox="0 0 {self.w} {self.h}">')
        open(path,'w',encoding='utf-8').write(head + ''.join(self.defs) +
            f'<rect width="{self.w}" height="{self.h}" fill="{self.bg}"/>' + ''.join(self.parts) + '</svg>')

# ---------- высокоуровневые фигуры ----------
def wrap(text, width, size, bold=False, italic=False):
    words = text.split()
    lines, cur = [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if M.width(t, size, bold, italic) <= width or not cur:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def box(svg, x, y, w, h, lines, size=14, bold=False, fill='#ffffff', rx=0, dash=None, pad=8, lh=None, align='middle'):
    svg.rect(x, y, w, h, fill=fill, rx=rx, dash=dash)
    if isinstance(lines, str): lines=[lines]
    # auto-wrap
    out=[]
    for l in lines:
        out.extend(wrap(l, w-2*pad, size, bold))
    svg.textblock(x+w/2, y+h/2, out, size=size, bold=bold, lh=lh)

def actor(svg, cx, cy, label, sub=None, size=14):
    """stick figure, head centre at (cx, cy-?) label under."""
    # total height ~70
    r = 7.5
    svg.circle(cx, cy, r, fill='#ffffff')
    svg.line(cx, cy+r, cx, cy+34, sw=1.3)
    svg.line(cx-16, cy+12, cx+16, cy+12, sw=1.3)
    svg.line(cx, cy+34, cx-14, cy+56, sw=1.3)
    svg.line(cx, cy+34, cx+14, cy+56, sw=1.3)
    svg.text(cx, cy+78, label, size=size, bold=True)
    if sub:
        svg.text(cx, cy+94, sub, size=size-3)

def arrow_label(svg, x, y, text, size=11, anchor='middle', bg='#ffffff'):
    w = M.width(text, size) + 6
    if anchor=='middle':
        svg.rect(x-w/2, y-size*0.78, w, size*1.05, fill=bg, stroke=None)
    elif anchor=='start':
        svg.rect(x-3, y-size*0.78, w, size*1.05, fill=bg, stroke=None)
    else:
        svg.rect(x-w+3, y-size*0.78, w, size*1.05, fill=bg, stroke=None)
    svg.text(x, y, text, size=size, anchor=anchor, italic=False)
