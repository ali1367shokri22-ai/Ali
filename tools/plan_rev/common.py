import pymupdf as fitz, sedit
from plan import *
SRC="/root/.claude/uploads/732fb8d8-f3d4-5136-a671-4eba444a6bc2/0a1e249c-Montazere_Faz2_Plans_Nama_ALL.pdf"
S100=28.345; X5B=673.25
def prep_basement(doc,pn,yA,mask,delpoly=None,extra_text=(),maxlen=6.0):
    """collect columns, strip text + vector paths inside polygons (model coords); returns column rects"""
    page=doc[pn]; S=S100
    cols=[]
    for g in page.get_drawings():
        f=g.get('fill'); r=g['rect']
        if g['type'] in('f','fs') and f and max(f)<0.2 and 8<r.width<30 and 8<r.height<30 and (yA-16.2*S)<r.y0<(yA+10):
            cols.append(fitz.Rect(r))
    polypt=[(X5B+x*S,yA-y*S) for x,y in mask]
    delpt=[(X5B+x*S,yA-y*S) for x,y in (delpoly or mask)]
    def tpred(x,y):
        if sedit.inpoly(x,y,polypt): return True
        return any(r[0]<=x<=r[2] and r[1]<=y<=r[3] for r in extra_text)
    nt=sedit.strip_text(doc,page,tpred)
    def ppred(i):
        xs=[p[0] for p in i['pts']]; ys=[p[1] for p in i['pts']]
        if max(xs)-min(xs)>maxlen*S or max(ys)-min(ys)>maxlen*S: return False
        return all(sedit.inpoly(x,y,delpt) for x,y in i['pts'])
    npth=sedit.edit_paths(doc,page,ppred)
    print("page",pn,"cols",len(cols),"text removed",nt,"paths removed",npth)
    return cols
def gridlines(P,vs,hs):
    for x,y0,y1 in vs: P.line(x,y0,x,y1,color=(0.5,0.5,0.5),width=0.36,dashes="[9 4.5] 0")
    for y,x0,x1 in hs: P.line(x0,y,x1,y,color=(0.5,0.5,0.5),width=0.36,dashes="[9 4.5] 0")
def draw_cols(P,cols,mask):
    S=P.S; polypt=[(P.x5+x*S,P.yA-y*S) for x,y in mask]; mr=fitz.Rect(min(p[0] for p in polypt),min(p[1] for p in polypt),max(p[0] for p in polypt),max(p[1] for p in polypt))
    for r in cols:
        if r.intersects(mr):
            P.sh.draw_rect(r); P.sh.finish(fill=COLFILL,color=BLK,width=0.6)
def schedule(P,x0,y0,w,title_fa,title_en,rows,rowh=13.2,areas=None):
    """room schedule table at page pt (x0,y0) top-left; rows: (no,fa,en,key)"""
    sh=P.sh; areas=areas or {}
    P.fapt(x0+w,y0+13,title_fa,size=11,align='r'); P.enpt(x0,y0+12,title_en,size=6.5,bold=True)
    y=y0+20
    sh.draw_line(fitz.Point(x0,y),fitz.Point(x0+w,y)); sh.finish(color=BLK,width=0.8,closePath=False)
    P.enpt(x0+8,y+9,"No.",size=5.2,bold=True,align='c'); P.enpt(x0+20,y+9,"SPACE",size=5.2,bold=True)
    P.fapt(x0+w-34,y+9.5,"نام فضا",size=6.5,align='r'); P.enpt(x0+w-2,y+9,"m2",size=5.2,bold=True,align='r')
    y+=13
    sh.draw_line(fitz.Point(x0,y),fitz.Point(x0+w,y)); sh.finish(color=BLK,width=0.5,closePath=False)
    tot=0
    for no,fa_,en_,key in rows:
        c=fitz.Point(x0+8,y+rowh/2)
        sh.draw_circle(c,4.6); sh.finish(fill=WHITE,color=BLK,width=0.4)
        P.enpt(c.x,c.y+1.7,str(no),size=4.8,bold=True,align='c')
        P.enpt(x0+20,y+rowh/2+1.8,en_,size=5.0)
        P.fapt(x0+w-34,y+rowh/2+2.4,fa_,size=6.6,align='r')
        a=areas.get(key)
        if a: P.enpt(x0+w-2,y+rowh/2+1.8,"%.1f"%a,size=5.2,bold=True,align='r'); tot+=a
        y+=rowh
        sh.draw_line(fitz.Point(x0,y),fitz.Point(x0+w,y)); sh.finish(color=(0.6,0.6,0.6),width=0.25,closePath=False)
    sh.draw_line(fitz.Point(x0,y),fitz.Point(x0+w,y)); sh.finish(color=BLK,width=0.8,closePath=False)
    return y,tot
def legend(P,x0,y0,items,title_fa="راهنمای رنگ",title_en="COLOUR KEY",xr=150):
    P.fapt(x0+xr,y0+10,title_fa,size=9,align='r'); P.enpt(x0,y0+9,title_en,size=6,bold=True)
    y=y0+18
    for kind,fa_,en_ in items:
        P.sh.draw_rect(fitz.Rect(x0,y,x0+16,y+9)); P.sh.finish(fill=COL[kind],color=BLK,width=0.4)
        P.enpt(x0+21,y+7,en_,size=5.0); P.fapt(x0+xr,y+7.6,fa_,size=6.4,align='r',bold=False)
        y+=13
    return y
def notes(P,x0,y0,w,title_fa,lines_fa,lines_en,size=6.4):
    P.fapt(x0+w,y0+10,title_fa,size=9,align='r'); y=y0+22
    for t in lines_fa:
        P.fapt(x0+w,y,t,size=size,align='r',bold=False); y+=size*1.55
    y+=4
    for t in lines_en:
        P.enpt(x0,y,t,size=5.0); y+=7.2
    return y

GLASS_ITEMS=[('glass',"پارتیشن شیشه سکوریت شفاف","CLEAR TEMPERED GLASS PARTITION"),
             ('frost',"پارتیشن شیشه سکوریت مات (حریم)","FROSTED GLASS PARTITION (PRIVACY)"),
             ('fire',"شیشه ضدحریق سکوریت EI60 (باکس پله)","FIRE-RATED GLASS EI60 (STAIR BOX)")]
def glass_legend(P,x0,y0,items=GLASS_ITEMS,xr=330):
    y=y0
    for k,fa_,en_ in items:
        fill,line=GLASS[k]
        P.sh.draw_rect(fitz.Rect(x0,y+2,x0+16,y+7)); P.sh.finish(fill=fill,color=BLK,width=0.4)
        P.sh.draw_line(fitz.Point(x0,y+4.5),fitz.Point(x0+16,y+4.5)); P.sh.finish(color=line,width=0.9)
        P.enpt(x0+21,y+7,en_,size=5.0); P.fapt(x0+xr,y+7.6,fa_,size=6.4,align='r',bold=False)
        y+=13
    return y
def line_legend(P,x0,y0,items,xr=150):
    """items: (color,dashes,fa,en)"""
    y=y0
    for col,da,fa_,en_ in items:
        P.sh.draw_line(fitz.Point(x0,y+4.5),fitz.Point(x0+16,y+4.5)); P.sh.finish(color=col,width=1.3,dashes=da)
        P.sh.draw_polyline([fitz.Point(x0+16,y+4.5),fitz.Point(x0+12,y+2.3),fitz.Point(x0+12,y+6.7)]); P.sh.finish(fill=col,color=col,width=0.3,closePath=True)
        P.enpt(x0+21,y+7,en_,size=5.0); P.fapt(x0+xr,y+7.6,fa_,size=6.4,align='r',bold=False)
        y+=13
    return y
