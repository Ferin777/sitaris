# -*- coding: utf-8 -*-
import sys; sys.path.insert(0,'/tmp/build')
from svglib import *

class UClass:
    """Класс UML: шапка + атрибуты + операции. Геометрия считается заранее."""
    def __init__(self, svg, x, y, name, attrs, ops, w=250, fs=12, name_fs=14.5,
                 stereotype=None, fill='#ffffff', pad=8):
        self.svg, self.x, self.y, self.w, self.name = svg, x, y, w, name
        self.fs, self.name_fs, self.pad = fs, name_fs, pad
        lh = fs*1.55
        self.nh = name_fs*2.55 if stereotype else name_fs*1.95
        self.ah = (len(attrs)*lh + 10) if attrs else 0
        self.oh = (len(ops)*lh + 10) if ops else 0
        self.h = self.nh + self.ah + self.oh
        svg.rect(x, y, w, self.h, fill=fill, sw=1.1)
        svg.line(x, y+self.nh, x+w, y+self.nh, sw=1.1)
        if attrs and ops:
            svg.line(x, y+self.nh+self.ah, x+w, y+self.nh+self.ah, sw=1.1)
        if stereotype:
            svg.text(x+w/2, y+name_fs*0.95, stereotype, size=name_fs-3.5)
            svg.text(x+w/2, y+name_fs*2.05, name, size=name_fs, bold=True)
        else:
            svg.text(x+w/2, y+self.nh/2 + name_fs*0.36, name, size=name_fs, bold=True)
        yy = y + self.nh + 10 + fs*0.85
        for a in attrs:
            svg.text(x+pad, yy, a, size=fs, anchor='start'); yy += lh
        yy = y + self.nh + self.ah + 10 + fs*0.85
        for o in ops:
            svg.text(x+pad, yy, o, size=fs, anchor='start'); yy += lh
        self.lh = lh
    @property
    def cx(self): return self.x+self.w/2
    @property
    def cy(self): return self.y+self.h/2
    @property
    def right(self): return self.x+self.w
    @property
    def bottom(self): return self.y+self.h
    def edge(self, side, t=0.5):
        if side=='l': return (self.x, self.y + self.h*t)
        if side=='r': return (self.right, self.y + self.h*t)
        if side=='t': return (self.x + self.w*t, self.y)
        return (self.x + self.w*t, self.bottom)
    def bounds(self):
        return (self.x, self.y, self.right, self.bottom)

def poly(svg, pts, a_end=None, a_start=None, dash=None, sw=1.1):
    d = 'M ' + ' L '.join(f'{x:.1f} {y:.1f}' for x,y in pts)
    svg.path(d, sw=sw, marker_end=a_end, marker_start=a_start, dash=dash)

def tag(svg, x, y, text, size=11.5, anchor='middle', italic=False, bg=True):
    w = M.width(text, size)
    if bg:
        x0 = {'middle':x-w/2, 'start':x, 'end':x-w}[anchor]
        svg.rect(x0-3, y-size*0.95, w+6, size*1.35, fill='#ffffff', stroke=None)
    svg.text(x, y, text, size=size, anchor=anchor, italic=italic)
