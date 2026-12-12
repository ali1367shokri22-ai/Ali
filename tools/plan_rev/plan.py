import math, pymupdf as fitz, ptext
GRAY=(0.60,0.60,0.60); DARK=(0.30,0.30,0.30); BLK=(0,0,0); WHITE=(1,1,1); COLFILL=(0.098,0.098,0.098)
COL={'img':(0.82,0.89,0.97),'pub':(0.99,0.93,0.82),'med':(0.86,0.94,0.85),'sup':(0.91,0.88,0.96),
     'adm':(0.92,0.92,0.92),'cir':(0.975,0.96,0.92),'lab':(0.82,0.93,0.94),'wc':(0.88,0.91,0.97),'ctl':(0.93,0.96,0.80),
     'surg':(0.78,0.92,0.91),'cons':(0.95,0.89,0.96),'beau':(0.99,0.86,0.90),'core':(0.90,0.89,0.85),'ret':(0.99,0.95,0.76),
     'lobby':(0.94,0.88,0.78),'stall':(0.80,0.89,0.98),'aisle':(0.93,0.93,0.93),'ramp':(1.0,0.88,0.72),'mep':(0.99,0.83,0.82),
     'gas':(0.80,0.93,0.80),'yard':(0.86,0.94,0.82)}
GLASS={'glass':((1,1,1),(0.0,0.62,0.85)),'frost':((0.87,0.94,0.98),(0.0,0.62,0.85)),'fire':((1.0,0.90,0.82),(0.85,0.18,0.08))}
class Plan:
    """model metres -> page pt.  x to the right, y up."""
    def __init__(s,page,x5,yA,S,lface):
        s.p=page; s.x5=x5; s.yA=yA; s.S=S; s.lface=lface; s.H=page.rect.height
        s.sh=page.new_shape(); s.walls=[]; s.rooms=[]; s.furn=[]
    def P(s,x,y): return fitz.Point(s.x5+x*s.S, s.yA-y*s.S)
    def R(s,x0,y0,x1,y1):
        a=s.P(min(x0,x1),max(y0,y1)); b=s.P(max(x0,x1),min(y0,y1)); return fitz.Rect(a,b)
    def L(s,y): return s.lface(y)
    def commit(s): s.sh.commit(); s.sh=s.p.new_shape()
    # ---------- primitives
    def poly(s,pts,fill=None,color=None,width=0.4,fo=1.0,dashes=None,close=True):
        q=[s.P(*a) for a in pts]
        s.sh.draw_polyline(q+([q[0]] if close else []))
        s.sh.finish(fill=fill,color=color,width=width,fill_opacity=fo,closePath=close,dashes=dashes)
    def rect(s,x0,y0,x1,y1,fill=None,color=BLK,width=0.35,fo=1.0,dashes=None,radius=None):
        s.sh.draw_rect(s.R(x0,y0,x1,y1),radius=radius); s.sh.finish(fill=fill,color=color,width=width,fill_opacity=fo,dashes=dashes)
    def line(s,x0,y0,x1,y1,color=BLK,width=0.35,dashes=None):
        s.sh.draw_line(s.P(x0,y0),s.P(x1,y1)); s.sh.finish(color=color,width=width,dashes=dashes,closePath=False)
    def circle(s,x,y,r,fill=None,color=BLK,width=0.35):
        s.sh.draw_circle(s.P(x,y),r*s.S); s.sh.finish(fill=fill,color=color,width=width)
    def oval(s,x0,y0,x1,y1,fill=None,color=BLK,width=0.3):
        s.sh.draw_oval(s.R(x0,y0,x1,y1)); s.sh.finish(fill=fill,color=color,width=width)
    # ---------- text
    def fa(s,x,y,txt,size=8,bold=True,color=BLK,align='c',lead=1.32):
        """Persian text centred at model (x,y); '\\n' for lines"""
        f=ptext.BOLD if bold else ptext.REG
        lines=txt.split('\n'); pt=s.P(x,y); n=len(lines)
        for i,t in enumerate(lines):
            yc=pt.y+(i-(n-1)/2)*size*lead
            o,w=ptext.ops(f,t,size,pt.x,s.H-(yc+0.30*size),align)
            s.sh.draw_cont+=o; s.sh.finish(fill=color,color=None,closePath=False)
    def fapt(s,px,py,txt,size=8,bold=True,color=BLK,align='r'):
        """Persian text with anchor in page pt (baseline)"""
        f=ptext.BOLD if bold else ptext.REG
        o,w=ptext.ops(f,txt,size,px,s.H-py,align); s.sh.draw_cont+=o; s.sh.finish(fill=color,color=None,closePath=False); return w
    def en(s,x,y,txt,size=4.6,bold=False,color=BLK):
        pt=s.P(x,y); s.enpt(pt.x,pt.y+size*0.35,txt,size,bold,color,'c')
    def enpt(s,px,py,txt,size=5,bold=False,color=BLK,align='l'):
        fn="hebo" if bold else "helv"; tl=fitz.get_text_length(txt,fontname=fn,fontsize=size)
        x=px-(tl/2 if align=='c' else (tl if align=='r' else 0))
        s.sh.insert_text(fitz.Point(x,py),txt,fontname=fn,fontsize=size,color=color); return tl
    def label(s,x,y,no,fa_,en_,area=None,size=7.6,ensize=4.3):
        n=fa_.count('\n')+1; S=s.S
        top=y+(n*size*1.32/2)/S
        if no is not None:
            s.circle(x,top+0.24,0.19,fill=WHITE,width=0.45); s.en(x,top+0.24,str(no),size=5.0,bold=True)
        s.fa(x,y,fa_,size=size)
        yb=y-(n*size*1.32/2)/S-0.10
        for i,t in enumerate(en_.split('\n')):
            s.en(x,yb-i*0.20,t,size=ensize)
        yb-= (en_.count('\n'))*0.20
        if area: s.en(x,yb-0.23,"%.1f m2"%area,size=4.6,bold=True)
    def level(s,x,y,txt):
        c=s.P(x,y); r=0.13*s.S
        s.sh.draw_circle(c,r); s.sh.finish(fill=WHITE,color=BLK,width=0.4)
        s.sh.draw_sector(c,fitz.Point(c.x+r,c.y),90); s.sh.finish(fill=BLK,color=BLK,width=0.2)
        s.sh.draw_sector(c,fitz.Point(c.x-r,c.y),90); s.sh.finish(fill=BLK,color=BLK,width=0.2)
        s.line(x-0.2,y,x+1.75,y,width=0.3); s.enpt(c.x+r+2.5,c.y-1.6,txt,size=6.0)
    # ---------- rooms / tints
    def room(s,key,pts,kind):
        """pts: polygon in model coords; tinted; returns area"""
        s.poly(pts,fill=COL[kind],color=None,fo=1.0)
        a=abs(sum(pts[i][0]*pts[(i+1)%len(pts)][1]-pts[(i+1)%len(pts)][0]*pts[i][1] for i in range(len(pts))))/2
        per=sum(math.dist(pts[i],pts[(i+1)%len(pts)]) for i in range(len(pts)))
        net=a-per*0.06
        s.rooms.append((key,net)); return net
    def rr(s,key,x0,y0,x1,y1,kind):
        if x0=='L': pts=[(s.L(y0),y0),(x1,y0),(x1,y1),(s.L(y1),y1)]
        else: pts=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
        return s.room(key,pts,kind)
    # ---------- walls (collected, drawn at once so that joints are clean)
    def _seg(s,a,b,gaps):
        segs=[]; cur=a
        for g0,g1 in sorted(gaps):
            if g0-cur>0.01: segs.append((cur,g0))
            cur=g1
        if b-cur>0.01: segs.append((cur,b))
        return segs
    def hw(s,y,x0,x1,t=0.12,doors=(),wins=(),shield=False,ext=True,kind=None):
        """horizontal wall at y from x0 to x1 ('L' = skew face). doors: (a,b,hinge,swing[,double]); wins: (a,b)"""
        e=t/2 if ext else 0; shield=kind or ('shield' if shield else 'solid')
        gaps=[(d[0],d[1]) for d in doors]+[(w[0],w[1]) for w in wins]
        skew=(x0=='L'); xa=(s.L(y)-0.03) if skew else x0-e
        for a,b in s._seg(xa,x1+e,gaps):
            if skew and abs(a-xa)<1e-6:
                s.walls.append(([(s.L(y-t/2)-0.02,y-t/2),(b,y-t/2),(b,y+t/2),(s.L(y+t/2)-0.02,y+t/2)],shield))
            else: s.walls.append(([(a,y-t/2),(b,y-t/2),(b,y+t/2),(a,y+t/2)],shield))
        for d in doors: s.doors.append(('h',y)+tuple(d))
        for w in wins: s.wins.append(('h',y,w[0],w[1],t))
    def vw(s,x,y0,y1,t=0.12,doors=(),wins=(),shield=False,ext=True,kind=None):
        e=t/2 if ext else 0; shield=kind or ('shield' if shield else 'solid')
        gaps=[(d[0],d[1]) for d in doors]+[(w[0],w[1]) for w in wins]
        for a,b in s._seg(y0-e,y1+e,gaps):
            s.walls.append(([(x-t/2,a),(x+t/2,a),(x+t/2,b),(x-t/2,b)],shield))
        for d in doors: s.doors.append(('v',x)+tuple(d))
        for w in wins: s.wins.append(('v',x,w[0],w[1],t))
    doors=None; wins=None
    def begin(s): s.walls=[]; s.doors=[]; s.wins=[]
    def draw_walls(s):
        for pts,k in s.walls:
            if k in GLASS: continue
            s.poly(pts,fill=None,color=BLK,width=1.0)
        for pts,k in s.walls:
            if k in GLASS: s.glasspoly(pts,k)
            else: s.poly(pts,fill=DARK if k=='shield' else GRAY,color=None)
        for w in s.wins:
            ori,c,a,b,t=w
            if ori=='h': s.rect(a,c-t/2,b,c+t/2,fill=WHITE,color=BLK,width=0.35); s.line(a,c,b,c,width=0.3,color=(0,0.55,0.75))
            else: s.rect(c-t/2,a,c+t/2,b,fill=WHITE,color=BLK,width=0.35); s.line(c,a,c,b,width=0.3,color=(0,0.55,0.75))
        for d in s.doors: s.door(*d)
    def glasspoly(s,pts,k):
        """glass partition symbol on a 4-point wall polygon"""
        fill,line=GLASS[k]
        s.poly(pts,fill=fill,color=BLK,width=0.45)
        xs=[p[0] for p in pts]; ys=[p[1] for p in pts]; w=0.9 if k=='fire' else 0.7
        if max(xs)-min(xs)>=max(ys)-min(ys):   # horizontal: centre line along x
            ym=(min(ys)+max(ys))/2; s.line(min(xs),ym,max(xs),ym,color=line,width=w)
        else:
            xm=(min(xs)+max(xs))/2; s.line(xm,min(ys),xm,max(ys),color=line,width=w)
    def glassrect(s,x0,y0,x1,y1,k):
        s.glasspoly([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],k)
    def door(s,ori,c,a,b,hinge='a',swing=1,kind='single'):
        """ori 'h': wall at y=c, opening x in [a,b]; 'v': wall at x=c, opening y in [a,b]. swing +1 -> +y (h) / +x (v)"""
        if kind=='double':
            m=(a+b)/2; s.door(ori,c,a,m,'a',swing); s.door(ori,c,m,b,'b',swing); return
        if kind=='slide':
            if ori=='h':
                s.line(a,c+0.05*swing,(a+b)/2+0.08,c+0.05*swing,width=0.8,color=(0,0.45,0.7)); s.line((a+b)/2-0.08,c+0.11*swing,b,c+0.11*swing,width=0.8,color=(0,0.45,0.7))
            else:
                s.line(c+0.05*swing,a,c+0.05*swing,(a+b)/2+0.08,width=0.8,color=(0,0.45,0.7)); s.line(c+0.11*swing,(a+b)/2-0.08,c+0.11*swing,b,width=0.8,color=(0,0.45,0.7))
            return
        w=b-a; h=a if hinge=='a' else b; o=b if hinge=='a' else a; pts=[]
        for i in range(13):
            t=math.pi/2*i/12
            if ori=='h': pts.append((h+(o-h)*math.cos(t), c+swing*w*math.sin(t)))
            else: pts.append((c+swing*w*math.sin(t), h+(o-h)*math.cos(t)))
        s.poly(pts,color=(0.35,0.35,0.35),width=0.25,close=False)
        if ori=='h': s.line(h,c,h,c+swing*w,width=0.7)
        else: s.line(c,h,c+swing*w,h,width=0.7)
    # ---------- furniture
    def bed(s,x0,y0,x1,y1,head='t'):
        s.furn.append(('bed',x0,y0,x1,y1))
        s.rect(x0,y0,x1,y1,fill=WHITE,width=0.35,radius=0.06)
        if head=='t': s.rect(x0+0.1,y1-0.42,x1-0.1,y1-0.08,width=0.25,radius=0.25)
        elif head=='b': s.rect(x0+0.1,y0+0.08,x1-0.1,y0+0.42,width=0.25,radius=0.25)
        elif head=='l': s.rect(x0+0.08,y0+0.1,x0+0.42,y1-0.1,width=0.25,radius=0.25)
        else: s.rect(x1-0.42,y0+0.1,x1-0.08,y1-0.1,width=0.25,radius=0.25)
    def chairs(s,x0,y0,n,step=0.56,sz=0.46,vert=False):
        for i in range(n):
            s.furn.append(('chair',x0,y0+i*step,x0+sz,y0+i*step+sz) if vert else ('chair',x0+i*step,y0,x0+i*step+sz,y0+sz))
            if vert: s.rect(x0,y0+i*step,x0+sz,y0+i*step+sz,fill=WHITE,width=0.3,radius=0.2)
            else: s.rect(x0+i*step,y0,x0+i*step+sz,y0+sz,fill=WHITE,width=0.3,radius=0.2)
    def chair(s,x,y,sz=0.44):
        s.furn.append(('chair',x-sz/2,y-sz/2,x+sz/2,y+sz/2)); s.rect(x-sz/2,y-sz/2,x+sz/2,y+sz/2,fill=WHITE,width=0.3,radius=0.25)
    def wc(s,x,y,rot='down'):
        s.furn.append(('wc',x-0.25,y-0.25,x+0.25,y+0.25))
        if rot=='down':   s.rect(x-0.2,y-0.17,x+0.2,y,fill=WHITE,width=0.3); s.oval(x-0.17,y-0.62,x+0.17,y-0.17,fill=WHITE)
        elif rot=='up':   s.rect(x-0.2,y,x+0.2,y+0.17,fill=WHITE,width=0.3); s.oval(x-0.17,y+0.17,x+0.17,y+0.62,fill=WHITE)
        elif rot=='left': s.rect(x-0.17,y-0.2,x,y+0.2,fill=WHITE,width=0.3); s.oval(x-0.62,y-0.17,x-0.17,y+0.17,fill=WHITE)
        else:             s.rect(x,y-0.2,x+0.17,y+0.2,fill=WHITE,width=0.3); s.oval(x+0.17,y-0.17,x+0.62,y+0.17,fill=WHITE)
    def sink(s,x,y,w=0.46,d=0.36):
        s.rect(x-w/2,y-d/2,x+w/2,y+d/2,fill=WHITE,width=0.3,radius=0.1); s.oval(x-w/3.2,y-d/3.2,x+w/3.2,y+d/3.2)
    def bench(s,x0,y0,x1,y1,sinks=(),fill=(0.96,0.96,0.96)):
        s.furn.append(('bench',x0,y0,x1,y1))
        s.rect(x0,y0,x1,y1,fill=fill,width=0.35)
        for (a,b) in sinks: s.sink(a,b,0.38,0.30)
    def desk(s,x0,y0,x1,y1,mon=(),chair=None):
        s.furn.append(('desk',x0,y0,x1,y1))
        for (a,b,o) in mon: s.furn.append(('mon',a-0.22,b-0.035,a+0.22,b+0.035) if o=='h' else ('mon',a-0.035,b-0.22,a+0.035,b+0.22))
        s.rect(x0,y0,x1,y1,fill=WHITE,width=0.35)
        for (a,b,o) in mon:
            if o=='h': s.rect(a-0.22,b-0.035,a+0.22,b+0.035,fill=BLK,width=0.2)
            else: s.rect(a-0.035,b-0.22,a+0.035,b+0.22,fill=BLK,width=0.2)
        if chair: s.chair(*chair)
    def xbox(s,x0,y0,x1,y1,fill=(0.94,0.94,0.94)):
        s.furn.append(('box',x0,y0,x1,y1))
        s.rect(x0,y0,x1,y1,fill=fill,width=0.35); s.line(x0,y0,x1,y1,width=0.2); s.line(x0,y1,x1,y0,width=0.2)
    def shelves(s,x0,y0,x1,y1,n=3,vert=False):
        s.furn.append(('shelf',x0,y0,x1,y1))
        s.rect(x0,y0,x1,y1,fill=(0.95,0.95,0.95),width=0.3)
        for i in range(1,n):
            if vert: yy=y0+(y1-y0)*i/n; s.line(x0,yy,x1,yy,width=0.2)
            else: xx=x0+(x1-x0)*i/n; s.line(xx,y0,xx,y1,width=0.2)
    def arrow(s,x0,y0,x1,y1,color=(0.8,0,0),width=1.2,head=0.35):
        s.line(x0,y0,x1,y1,color=color,width=width)
        ang=math.atan2(y1-y0,x1-x0); a1=ang+math.radians(155); a2=ang-math.radians(155)
        s.poly([(x1,y1),(x1+head*math.cos(a1),y1+head*math.sin(a1)),(x1+head*math.cos(a2),y1+head*math.sin(a2))],fill=color,color=color,width=0.3)
