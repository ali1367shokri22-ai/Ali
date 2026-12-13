"""Persian/Latin text as vector outlines (HarfBuzz shaping) for PyMuPDF Shapes."""
import os, uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
HERE=os.path.dirname(os.path.abspath(__file__))
class _Pen(BasePen):
    def __init__(s,gs,k,ox,oy):
        super().__init__(gs); s.k=k; s.ox=ox; s.oy=oy; s.o=[]
    def _p(s,pt): return "%.2f %.2f"%(s.ox+pt[0]*s.k, s.oy+pt[1]*s.k)
    def _moveTo(s,pt): s.o.append(s._p(pt)+" m")
    def _lineTo(s,pt): s.o.append(s._p(pt)+" l")
    def _curveToOne(s,a,b,c): s.o.append("%s %s %s c"%(s._p(a),s._p(b),s._p(c)))
    def _closePath(s): s.o.append("h")
    def _endPath(s): pass
class Font:
    def __init__(s,fn):
        path=os.path.join(HERE,fn)
        s.face=hb.Face(hb.Blob.from_file_path(path)); s.font=hb.Font(s.face)
        s.tt=TTFont(path); s.gs=s.tt.getGlyphSet(); s.order=s.tt.getGlyphOrder(); s.upem=s.face.upem
        s.cache={}
    def shape(s,text,rtl):
        key=(text,rtl)
        if key in s.cache: return s.cache[key]
        buf=hb.Buffer(); buf.add_str(text)
        buf.direction='rtl' if rtl else 'ltr'; buf.script='Arab' if rtl else 'Latn'; buf.language='fa' if rtl else 'en'
        hb.shape(s.font,buf)
        out=[(i.codepoint,p.x_advance,p.x_offset,p.y_offset) for i,p in zip(buf.glyph_infos,buf.glyph_positions)]
        s.cache[key]=out; return out
def _cls(ch):
    o=ord(ch)
    if ch in '\u066b\u066c': return 'O'
    if 0x06F0<=o<=0x06F9 or 0x0660<=o<=0x0669 or ch in '0123456789': return 'N'
    if 0x0600<=o<=0x06FF or 0xFB50<=o<=0xFEFF or o in (0x200c,0x200d): return 'R'
    if ch.isalpha(): return 'L'
    return 'O'
def _runs(text):
    n=len(text); c=[_cls(ch) for ch in text]
    for i,ch in enumerate(text):           # numeric separators / signs
        if c[i]=='O':
            if ch in ".,/:\u066b\u066c" and 0<i<n-1 and c[i-1]=='N' and c[i+1]=='N': c[i]='N'
            elif ch in "-+\u2212" and i<n-1 and c[i+1]=='N' and (i==0 or c[i-1]!='N'): c[i]='N'
            elif ch=='%' and i>0 and c[i-1]=='N': c[i]='N'
    strong=None                              # numbers after latin text behave as latin
    for i in range(n):
        if c[i] in 'LR': strong=c[i]
        elif c[i]=='N' and strong=='L' and text[i].isascii(): c[i]='L'
    d=[None]*n
    for i in range(n):
        if c[i]=='R': d[i]='r'
        elif c[i] in 'LN': d[i]='l'
    for i in range(n):
        if d[i] is None:
            a=next((c[j] for j in range(i-1,-1,-1) if c[j]!='O'),'R')
            b=next((c[j] for j in range(i+1,n) if c[j]!='O'),'R')
            d[i]='l' if (a=='L' and b=='L') else 'r'
    runs=[]
    for i,ch in enumerate(text):
        if runs and runs[-1][1]==d[i]: runs[-1][0]+=ch
        else: runs.append([ch,d[i]])
    return runs
def layout(font,text,size,base_rtl=True):
    """returns (glyph list [(gid,x,y)], width) in pt, visual order from x=0"""
    k=size/font.upem; x=0; out=[]
    runs=_runs(text) if base_rtl else [[text,'l']]
    seq=reversed(runs) if base_rtl else runs
    for t,dr in seq:
        for gid,adv,xo,yo in font.shape(t,dr=='r'):
            out.append((gid,x+xo*k,yo*k)); x+=adv*k
    return out,x
def ops(font,text,size,x,y,align='c',base_rtl=True):
    """PDF path operators for text; (x,y) in PDF space (y up) = baseline anchor; align l/c/r"""
    g,w=layout(font,text,size,base_rtl)
    x0=x-(w/2 if align=='c' else (w if align=='r' else 0)); k=size/font.upem; o=[]
    for gid,gx,gy in g:
        pen=_Pen(font.gs,k,x0+gx,y+gy); font.gs[font.order[gid]].draw(pen); o+=pen.o
    return "\n".join(o)+"\n", w
BOLD=Font("Vazirmatn-Bold.ttf"); REG=Font("Vazirmatn-Regular.ttf"); MED=Font("Vazirmatn-Medium.ttf")
