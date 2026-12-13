"""rev E: glass partitions, colour-coded floors, decorated lobby, parking numbering/routes/colours,
pump room (B-2), medical-gas room + store (B-3), company name."""
import math, pymupdf as fitz, sedit
from plan import *
from common import *
S50=56.693; YA50=1194.9
F_X5={2:541.2,3:476.1,4:476.1,5:476.1,6:476.1,7:476.1}

# ------------------------------------------------------------------ helpers
def underlay(page,X5,YA,S,fn,lface=lambda y:0):
    P=Plan(page,X5,YA,S,lface); fn(P); P.sh.commit(overlay=False); return P
def glassify(doc,pn,X5,YA,S,zones):
    """convert original grey wall fills lying inside zones (model rects + kind) into glass symbols"""
    page=doc[pn]; found=[]
    Z=[(fitz.Rect(X5+x0*S,YA-y1*S,X5+x1*S,YA-y0*S),k) for x0,y0,x1,y1,k in zones]
    def bbox(i):
        xs=[p[0] for p in i['pts']]; ys=[p[1] for p in i['pts']]; return fitz.Rect(min(xs),min(ys),max(xs),max(ys))
    def pred(i):
        r=bbox(i)
        if i['op'] in ('f','F','f*','b','B','b*','B*'):
            rg=i['rg']
            if abs(rg[0]-0.588)<0.02 and abs(rg[2]-0.588)<0.02:
                for z,k in Z:
                    if (z+(-0.5,-0.5,0.5,0.5)).contains(r): found.append((r,k)); return True
        if i['op']=='S' and max(i['RG'])<0.1 and i['w']>0.9:      # wall outlines fully inside a zone
            for z,k in Z:
                if (z+(-1.5,-1.5,1.5,1.5)).contains(r): return True
        return False
    n=sedit.edit_paths(doc,page,pred)
    P=Plan(page,X5,YA,S,lambda y:0)
    for r,k in found:
        x0=(r.x0-X5)/S; x1=(r.x1-X5)/S; y0=(YA-r.y1)/S; y1=(YA-r.y0)/S
        P.glassrect(x0,y0,x1,y1,k)
    P.commit(); return len(found)
def hlegend(P,x0,y0,items,cols=5,colw=170,rowh=21,title_fa="راهنمای رنگ‌بندی فضاها و پارتیشن‌ها",title_en="COLOUR & PARTITION KEY"):
    """RTL horizontal legend in page pt; items: ('c',kind,fa,en) colour | ('g',kind,fa,en) glass"""
    P.fapt(x0+cols*colw,y0+10,title_fa,size=9.5,align='r'); P.enpt(x0,y0+9,title_en,size=6.5,bold=True)
    P.sh.draw_line(fitz.Point(x0,y0+14),fitz.Point(x0+cols*colw,y0+14)); P.sh.finish(color=BLK,width=0.5)
    for i,(t,k,fa_,en_) in enumerate(items):
        c=i%cols; r=i//cols; xr=x0+(cols-c)*colw; y=y0+21+r*rowh
        if t=='c':
            P.sh.draw_rect(fitz.Rect(xr-20,y,xr-2,y+10)); P.sh.finish(fill=COL[k],color=BLK,width=0.4)
        else:
            fill,line=GLASS[k]
            P.sh.draw_rect(fitz.Rect(xr-20,y+2,xr-2,y+8)); P.sh.finish(fill=fill,color=BLK,width=0.4)
            P.sh.draw_line(fitz.Point(xr-20,y+5),fitz.Point(xr-2,y+5)); P.sh.finish(color=line,width=1.0)
        P.fapt(xr-26,y+8,fa_,size=6.8,align='r',bold=False)
        P.enpt(xr-26,y+16,en_,size=4.4,align='r')
def offset_path(pts,d):
    """offset an axis-aligned polyline by d (left of travel direction positive)"""
    segs=[]
    for (x0,y0),(x1,y1) in zip(pts,pts[1:]):
        L=math.hypot(x1-x0,y1-y0); nx,ny=-(y1-y0)/L,(x1-x0)/L
        segs.append(((x0+nx*d,y0+ny*d),(x1+nx*d,y1+ny*d)))
    out=[segs[0][0]]
    for (a0,a1),(b0,b1) in zip(segs,segs[1:]):
        if abs(a0[0]-a1[0])<1e-9: out.append((a0[0],b0[1]))      # vertical then horizontal
        else: out.append((b0[0],a0[1]))
    out.append(segs[-1][1]); return out
def route(P,pts,color,dashes="[4 2.5] 0",width=1.1,heads=True,head=0.30):
    P.poly(pts,color=color,width=width,close=False,dashes=dashes)
    if heads:
        for (x0,y0),(x1,y1) in zip(pts,pts[1:]):
            L=math.hypot(x1-x0,y1-y0)
            if L<0.9: continue
            mx,my=x0+(x1-x0)*0.55,y0+(y1-y0)*0.55; ux,uy=(x1-x0)/L,(y1-y0)/L
            a=math.atan2(uy,ux)
            P.poly([(mx,my),(mx-head*math.cos(a-0.45),my-head*math.sin(a-0.45)),(mx-head*math.cos(a+0.45),my-head*math.sin(a+0.45))],fill=color,color=color,width=0.3)
        (x0,y0),(x1,y1)=pts[-2],pts[-1]; L=math.hypot(x1-x0,y1-y0); a=math.atan2((y1-y0)/L,(x1-x0)/L)
        P.poly([(x1,y1),(x1-head*math.cos(a-0.45),y1-head*math.sin(a-0.45)),(x1-head*math.cos(a+0.45),y1-head*math.sin(a+0.45))],fill=color,color=color,width=0.3)
def two_way(P,pts,color=(0.05,0.35,0.75),d=0.32):
    route(P,offset_path(pts,-d),color,dashes=None,width=0.9)
    route(P,offset_path(list(reversed(pts)),-d),color,dashes=None,width=0.9)
def tag(P,x,y,txt,w=1.15,h=0.66,color=(0.05,0.30,0.70)):
    P.rect(x-w/2,y-h/2,x+w/2,y+h/2,fill=WHITE,color=color,width=0.9,radius=0.25)
    pt=P.P(x,y); P.enpt(pt.x,pt.y+3.0,txt,size=8.4,bold=True,color=color,align='c')

# ------------------------------------------------------------------ company name (all sheets)
def company(doc):
    n=0
    for page in doc:
        sp=[s for b in page.get_text("dict",clip=fitz.Rect(1880,1300,2384,1380))["blocks"] for l in b.get("lines",[]) for s in l["spans"] if 'Pardis Sazan' in s['text']]
        if not sp: continue
        r=fitz.Rect(sp[0]['bbox']); dy=r.y0-1330.4; dx=r.x0-1901.7
        P=Plan(page,0,0,1,lambda y:0)
        P.fapt(2150+dx,1279+dy,"شرکت عمران بتن راهیل",size=15,align='r',color=(0.05,0.18,0.55))
        P.enpt(1893+dx,1292+dy,"OMRAN BETON RAHIL Co.",size=9.5,bold=True,color=(0.05,0.18,0.55))
        P.commit(); n+=1
    print("company name on",n,"sheets")

# ------------------------------------------------------------------ floors 1-4
FL_KIND={3:dict(R1A='med',R2A='med',R3A='surg',R4A='img',R1B='med',R2B='sup',R3B='med'),
         4:dict(R1A='beau',R2A='beau',R3A='beau',R4A='cons',R1B='beau',R2B='beau',R3B='beau'),
         5:dict(R1A='cons',R2A='surg',R3A='surg',R4A='med',R1B='cons',R2B='med',R3B='med'),
         6:dict(R1A='med',R2A='cons',R3A='surg',R4A='med',R1B='cons',R2B='med',R3B='beau')}
FL_LEG={3:[('med',"یونیت و درمان دندانپزشکی","DENTAL TREATMENT"),('surg',"جراحی دهان و ایمپلنت","ORAL SURGERY"),('img',"رادیولوژی دندان","DENTAL RADIOLOGY"),('sup',"استریل و تأسیسات","STERILE / MEP")],
        4:[('beau',"درمان‌های زیبایی و لیزر","AESTHETIC / LASER"),('cons',"ویزیت و مشاوره","CONSULTATION"),('sup',"انبار و استریل","STORE / STERILE")],
        5:[('surg',"اتاق عمل و آماده‌سازی","OR / PREP & SCRUB"),('med',"ریکاوری و درمان","RECOVERY / TREATMENT"),('cons',"ویزیت و مشاوره","CONSULTATION"),('sup',"انبار استریل","STERILE STORE")],
        6:[('surg',"اتاق کاشت مو","HAIR TRANSPLANT"),('med',"درمان و آماده‌سازی","TREATMENT / PREP"),('beau',"لیزر و درمان پوست","SKIN LASER"),('cons',"ویزیت و مشاوره","CONSULTATION"),('sup',"انبار","STORE")]}
def floor_rooms(pn):
    a,b=(10.25,5.13) if pn in (3,4) else (9.97,4.93)
    LA,LW,LR=-0.36,0.51,0.57; R=19.68; k=FL_KIND[pn]
    return [
     ([(LA,0.2),(4.87,0.2),(4.87,2.66),(5.62,2.66),(5.62,b),(LA,b)],k['R1A']),
     ([(LW,b),(4.5,b),(4.5,a),(LW,a)],'pub'),
     ([(LR,a),(5.71,a),(5.71,15.28),(LR,15.28)],k['R2A']),
     ([(4.5,b),(10.98,b),(10.98,7.23),(8.23,7.23),(8.23,11.35),(5.71,11.35),(5.71,a),(4.5,a)],'cir'),
     ([(5.71,11.35),(12.78,11.35),(12.78,15.28),(5.71,15.28)],k['R3A']),
     ([(8.23,7.23),(12.68,7.23),(12.68,11.35),(8.23,11.35)],k['R4A']),
     ([(11.03,5.53),(12.68,5.53),(12.68,7.23),(11.03,7.23)],'wc'),
     ([(5.72,2.61),(9.33,2.61),(9.33,2.89),(14.03,2.89),(14.03,5.08),(5.72,5.08)],'core'),
     ([(14.13,0.27),(R,0.27),(R,2.94),(14.13,2.94)],k['R1B']),
     ([(14.13,2.94),(R,2.94),(R,6.92),(14.57,6.92),(14.57,5.53),(14.13,5.53)],'pub'),
     ([(14.57,6.92),(16.42,6.92),(16.42,7.02),(15.87,7.02),(15.87,10.02),(12.83,10.02),(12.83,9.64),(14.57,9.64)],'cir'),
     ([(15.87,7.02),(R,7.02),(R,10.02),(15.87,10.02)],k['R2B']),
     ([(12.83,10.02),(R,10.02),(R,15.27),(12.83,15.27)],k['R3B']),
     ([(12.83,5.53),(14.57,5.53),(14.57,7.47),(12.83,7.47)],'wc'),
     ([(12.83,7.47),(14.57,7.47),(14.57,9.64),(12.83,9.64)],'sup')]
def floor_zones(pn):
    z=[(-1.1,9.8,4.75,10.4,'frost'),(0.3,4.4,4.5,5.25,'frost'),(5.75,4.9,9.5,5.25,'glass'),(5.55,2.6,5.9,4.35,'frost'),
       (9.4,2.75,14.0,3.05,'fire'),(15.35,2.8,19.65,3.05,'frost'),(16.35,6.8,19.65,7.05,'glass'),(15.75,7.4,16.0,9.05,'glass')]
    if pn in (4,5,6):
        k='glass' if pn==5 else 'frost'
        z+=[(8.1,7.7,8.35,10.5,k),(8.7,7.1,11.05,7.35,k)]
    return z
def build_floor_e(doc,pn):
    page=doc[pn]; X5=F_X5[pn]
    def tint(P):
        for pts,k in floor_rooms(pn): P.poly(pts,fill=COL[k],color=None)
    underlay(page,X5,YA50,S50,tint)
    n=glassify(doc,pn,X5,YA50,S50,floor_zones(pn))
    P=Plan(page,X5,YA50,S50,lambda y:0)
    if pn==3: P.glassrect(5.82,4.98,8.83,5.18,'glass')
    P.commit()
    items=[('c',k,fa_,en_) for k,fa_,en_ in FL_LEG[pn]]+[('c','pub',"پذیرش و انتظار","RECEPTION / WAITING"),('c','cir',"راهرو","CORRIDOR"),
           ('c','core',"لابی آسانسور و راهرو مشاع","LIFT LOBBY / COMMON HALL"),('c','wc',"سرویس بهداشتی","WC"),
           ('g','glass',"پارتیشن شیشه سکوریت شفاف","CLEAR TEMPERED GLASS"),('g','frost',"شیشه سکوریت مات (حریم)","FROSTED GLASS (PRIVACY)"),
           ('g','fire',"شیشه ضدحریق سکوریت EI60 باکس پله","FIRE-RATED GLASS EI60 - STAIR")]
    hlegend(P,40,1512,items,cols=6,colw=303)
    P.commit(); print("floor page",pn,"glass walls",n)

# ------------------------------------------------------------------ ground floor: retail + decorated lobby
def build_ground_e(doc):
    pn=2; page=doc[pn]; X5=F_X5[pn]
    LOBBY=[(0.5,0.21),(4.88,0.21),(4.88,2.66),(5.82,2.66),(5.82,4.28),(5.22,4.28),(5.22,4.48),(0.45,4.48)]
    LIFT=[(5.82,2.61),(9.33,2.61),(9.33,2.99),(10.63,2.99),(10.63,4.98),(5.82,4.98)]
    def tint(P):
        P.poly([(-0.30,4.68),(5.22,4.68),(5.22,5.08),(10.88,5.08),(10.88,15.28),(-0.36,15.28)],fill=COL['ret'],color=None)
        P.poly([(10.88,5.18),(14.13,5.18),(14.13,0.27),(19.62,0.27),(19.62,15.28),(10.88,15.28)],fill=COL['ret'],color=None)
        P.poly(LOBBY,fill=COL['lobby'],color=None); P.poly(LIFT,fill=COL['lobby'],color=None)
        P.rect(10.83,3.39,14.03,5.18,fill=COL['core'],color=None)
        # stone floor grid 0.6 m
        tc=(0.86,0.78,0.66)
        for i in range(1,8):
            x=0.5+i*0.6
            if x<4.88: P.line(x,0.25,x,4.44,color=tc,width=0.25)
        for j in range(1,8):
            y=0.21+j*0.6
            if y<4.48: P.line(0.55,y,4.84,y,color=tc,width=0.25)
        for i in range(1,8):
            x=5.82+i*0.6
            if x<10.6: P.line(x,2.7,x,4.94,color=tc,width=0.25)
    underlay(page,X5,YA50,S50,tint)
    n=glassify(doc,pn,X5,YA50,S50,[(0.35,4.4,5.3,4.75,'glass'),(5.75,4.9,10.7,5.25,'glass'),(10.45,2.75,14.0,3.05,'fire')])
    P=Plan(page,X5,YA50,S50,lambda y:0)
    br=(0.55,0.36,0.20); stone=(0.80,0.70,0.58); green=(0.30,0.60,0.30)
    # border band + medallion (lobby)
    P.rect(0.85,0.55,4.5,4.1,color=br,width=2.2,fill=None)
    P.circle(2.05,1.35,0.62,fill=stone,color=br,width=1.0); P.circle(2.05,1.35,0.40,fill=(0.93,0.88,0.80),color=br,width=0.6)
    for i in range(8):
        a=math.pi*i/4; P.line(2.05+0.40*math.cos(a),1.35+0.40*math.sin(a),2.05+0.62*math.cos(a),1.35+0.62*math.sin(a),color=br,width=0.5)
    # concierge desk + chair + wood-slat feature wall
    P.rect(3.62,0.55,4.22,2.35,fill=(0.97,0.95,0.92),color=BLK,width=0.6,radius=0.3)
    P.rect(3.62,0.55,3.72,2.35,fill=br,color=None)
    P.chair(4.52,1.45,0.42)
    for k in range(9): P.line(4.80,0.30+k*0.27,4.80,0.30+k*0.27+0.20,color=br,width=2.0)
    P.fa(4.18,2.68,"میز نگهبانی",size=4.4,bold=False); P.en(4.18,2.48,"CONCIERGE",size=3.4)
    # lounge: sofa + side table + planters
    P.rect(1.25,3.95,3.25,4.42,fill=(0.85,0.80,0.74),color=BLK,width=0.5,radius=0.12)
    P.rect(1.35,3.97,3.15,4.15,fill=(0.92,0.89,0.84),color=None)
    P.circle(2.25,3.55,0.22,fill=WHITE,color=BLK,width=0.4)
    for cx,cy,r in ((0.95,4.12,0.26),(3.55,4.15,0.24),(0.92,0.58,0.26),(6.15,4.62,0.24),(10.28,4.62,0.24)):
        P.circle(cx,cy,r,fill=(0.80,0.90,0.76),color=green,width=0.6); P.circle(cx,cy,r*0.45,fill=green,color=None)
    # floor directory totem
    P.rect(5.30,3.05,5.50,3.85,fill=(0.25,0.25,0.28),color=BLK,width=0.4); P.fa(5.95,3.45,"تابلو\nراهنما",size=3.8,bold=False)
    # lift-lobby inlay
    P.rect(6.35,3.05,10.15,4.55,color=br,width=1.4); P.rect(6.55,3.25,9.95,4.35,color=stone,width=0.6)
    # labels
    P.commit()
    items=[('c','ret',"فضای تجاری (داروخانه / فروشگاه)","COMMERCIAL (PHARMACY / RETAIL)"),('c','lobby',"لابی ورودی و لابی آسانسور (دکوراتیو)","ENTRANCE & LIFT LOBBY (DECORATED)"),
           ('c','core',"راهرو مشاع","COMMON HALL"),('g','glass',"پارتیشن شیشه سکوریت شفاف","CLEAR TEMPERED GLASS"),
           ('g','fire',"شیشه ضدحریق سکوریت EI60 باکس پله","FIRE-RATED GLASS EI60 - STAIR")]
    hlegend(P,40,1512,items,cols=5,colw=363)
    P.commit(); print("ground glass walls",n)

# ------------------------------------------------------------------ parking levels
VC=(0.05,0.35,0.75); PC=(0.0,0.55,0.25)
xin=lambda y: -4.53+0.1145*y
def stalls_b2(dy=0.0):
    L=[(-2.88,5.02,2.12,7.52),(-2.89,7.52,2.11,10.02),(-2.68,10.02,2.32,12.52),(-2.40,12.52,2.60,15.02)]
    Rr=[(19.55,5.10,24.55,7.43),(19.55,2.76,24.55,5.10),(19.55,0.43,24.55,2.76)]
    return [(2.12,0.10,4.62,5.11)]+L+Rr
def build_parking(doc,pn,yA,level,first,old_nums):
    page=doc[pn]; S=S100
    st=stalls_b2()
    def tint(P):
        P.poly([(xin(0.1),0.1),(24.55,0.1),(24.55,15.3),(xin(15.3),15.3)],fill=COL['aisle'],color=None)
        for r in st: P.rect(*r,fill=COL['stall'],color=None)
        if level==2: P.rect(7.60,11.50,24.70,15.00,fill=COL['ramp'],color=None); P.rect(7.60,7.99,17.45,11.50,fill=COL['ramp'],color=None)
        else: P.rect(8.30,11.51,17.45,15.03,fill=COL['ramp'],color=None)
        P.rect(4.62,0.0,14.13,3.0,fill=COL['core'],color=None); P.rect(4.97,2.7,9.43,4.4,fill=COL['core'],color=None)
        if level==2: P.poly([(xin(0.1),0.1),(1.07,0.1),(1.07,4.52),(xin(4.52),4.52)],fill=COL['mep'],color=None)
        else:
            P.poly([(xin(0.1),0.1),(-0.21,0.1),(-0.21,2.24),(xin(2.24),2.24)],fill=COL['gas'],color=None)
            P.poly([(xin(2.36),2.36),(-0.21,2.36),(-0.21,4.52),(xin(4.52),4.52)],fill=COL['sup'],color=None)
            P.rect(-0.09,0.1,1.07,4.52,fill=COL['cir'],color=None)
    underlay(page,X5B,yA,S,tint,lface=xin)
    # remove old stall numbers (text) - circles are covered by the new tags
    pts=[(X5B+x*S,yA-y*S) for x,y in old_nums]
    nt=sedit.strip_text(doc,page,lambda x,y: any(abs(x-px)<14 and abs(y-py)<14 for px,py in pts))
    P=Plan(page,X5B,yA,S,xin)
    # routes
    foot=7.4 if level==2 else 8.1
    two_way(P,[(foot+0.3,13.25),(5.05,13.25),(5.05,6.45),(17.6,6.45),(17.6,3.0)])
    route(P,[(2.85,9.6),(2.85,5.55),(7.45,5.55),(7.45,3.45)],PC)
    route(P,[(19.2,4.15),(12.9,4.15),(9.0,4.15),(8.0,3.45)],PC)
    P.fa(5.1,14.45,"ورود و خروج\nخودرو از رمپ",size=6.0,color=VC)
    # stall tags
    for i,(x,y) in enumerate(old_nums): tag(P,x,y,"P%d"%(first+i))
    if level==2:
        # ---- pump room
        P.door('v',1.17,3.40,4.42,hinge='b',swing=-1)
        rc=(0.75,0.08,0.08); bc=(0.05,0.35,0.75)
        P.rect(-3.55,0.55,-1.95,1.25,fill=WHITE,color=BLK,width=0.6); P.circle(-3.15,0.90,0.22,fill=(0.95,0.75,0.72)); P.rect(-2.75,0.7,-2.1,1.1,fill=(0.95,0.75,0.72),width=0.4)
        P.rect(-1.70,0.55,-1.05,1.05,fill=WHITE,color=BLK,width=0.6); P.circle(-1.38,0.80,0.15,fill=(0.95,0.75,0.72))
        P.rect(-0.70,0.55,0.85,1.30,fill=WHITE,color=BLK,width=0.6)
        for cx in (-0.40,0.10,0.60): P.circle(cx,0.92,0.17,fill=(0.75,0.86,0.97))
        P.circle(0.45,2.0,0.30,fill=(0.75,0.86,0.97),color=BLK,width=0.5)
        P.line(-3.4,1.55,-1.0,1.55,color=rc,width=1.6); P.line(-3.4,1.25,-3.4,1.55,color=rc,width=1.6); P.line(-1.38,1.05,-1.38,1.55,color=rc,width=1.2)
        P.line(-0.6,1.68,0.9,1.68,color=bc,width=1.6); P.line(0.1,1.30,0.1,1.68,color=bc,width=1.2)
        P.rect(-3.20,4.05,-1.10,4.42,fill=(0.85,0.85,0.85),color=BLK,width=0.5); P.en(-2.15,4.18,"MCC / CONTROL PANELS",size=3.2,bold=True)
        P.rect(-3.75,2.45,-2.95,3.25,color=BLK,width=0.5,dashes="[2 1.5] 0"); P.circle(-3.35,2.85,0.18,fill=(0.75,0.86,0.97))
        P.en(-3.35,2.25,"SUMP",size=3.2,bold=True)
        P.en(-2.75,0.33,"FIRE PUMP",size=3.0,bold=True); P.en(-1.38,0.33,"JOCKEY",size=3.0,bold=True); P.en(0.08,0.33,"BOOSTER SET",size=3.0,bold=True)
        P.fa(-1.15,3.05,"موتورخانه پمپ\nآتش‌نشانی و آبرسانی",size=6.2,color=(0.55,0.05,0.05))
        P.en(-1.15,2.38,"PUMP ROOM - FIRE & WATER BOOSTER",size=3.5,bold=True); P.en(-1.15,2.17,"%.1f m2"%22.5,size=4.2,bold=True)
    else:
        # ---- medical gas + store with vestibule
        P.begin()
        P.vw(-0.15,0.1,4.52,t=0.12,ext=False,doors=[(0.75,1.65,'a',1),(2.95,3.85,'b',1)])
        P.hw(2.30,'L',-0.21,t=0.15)
        P.draw_walls()
        P.door('v',1.17,3.40,4.42,hinge='b',swing=-1)
        for cx in (-4.05,-3.73,-3.41,-3.09,-1.86,-1.54,-1.22,-0.90):
            P.circle(cx,0.45,0.13,fill=(0.80,0.93,0.80),color=BLK,width=0.45); P.circle(cx,0.45,0.05,fill=BLK)
        P.line(-4.25,0.66,-0.70,0.66,color=(0.4,0.4,0.4),width=0.6,dashes="[1.5 1] 0")
        P.rect(-2.80,0.15,-2.15,0.55,fill=(0.85,0.85,0.85),color=BLK,width=0.5); P.en(-2.48,0.78,"MANIFOLD",size=3.0,bold=True)
        P.fa(-2.25,1.55,"اتاق گازهای طبی\n(مانیفولد اکسیژن)",size=5.4,color=(0.05,0.40,0.10))
        P.en(-2.25,0.98,"MEDICAL GAS / O2 MANIFOLD",size=3.2,bold=True)
        P.shelves(-3.55,3.95,-0.45,4.42,n=5); P.shelves(-3.25,2.50,-2.80,3.70,n=3,vert=True)
        P.fa(-1.85,3.25,"انبار مرکزی\nلوازم و تجهیزات پزشکی",size=5.0)
        P.en(-1.85,2.72,"CENTRAL STORE",size=3.3,bold=True)
        P.fa(0.49,2.30,"پیش\nورودی",size=4.0,bold=False)
    P.commit()
    # ---- side panel
    x0=1500; w=330; y0=140 if level==3 else 930
    P.fapt(x0+w,y0+12,"پارکینگ طبقه %s – شماره‌گذاری، مسیر حرکت و رنگ‌بندی"%("۳-" if level==3 else "۲-"),size=10.5,align='r')
    P.enpt(x0,y0+26,"BASEMENT -%d PARKING - NUMBERING, ROUTES & ZONES"%level,size=6.2,bold=True)
    leg=[('stall',"جای پارک (شماره‌دار)","PARKING SPACE (NUMBERED)"),('aisle',"مسیر دسترسی و مانور خودرو","DRIVE AISLE"),('ramp',"رمپ","RAMP"),
         ('core',"هسته پله و آسانسور / لابی","STAIR & LIFT CORE / LOBBY")]
    leg+=[('mep',"موتورخانه پمپ","PUMP ROOM")] if level==2 else [('gas',"اتاق گازهای طبی","MEDICAL GAS ROOM"),('sup',"انبار مرکزی","CENTRAL STORE")]
    y=legend(P,x0,y0+36,leg,title_fa="راهنمای رنگ",title_en="ZONES",xr=w)
    y=line_legend(P,x0,y+2,[(VC,None,"مسیر حرکت خودرو (دوطرفه)","VEHICLE ROUTE (TWO-WAY)"),(PC,"[4 2.5] 0","مسیر پیاده تا پله و آسانسور","PEDESTRIAN ROUTE TO CORE")],xr=w)
    if level==2:
        y+=8
        P.fapt(x0+w,y+10,"جدول تعداد پارکینگ",size=9,align='r'); P.enpt(x0,y+9,"PARKING SCHEDULE",size=6,bold=True); y+=16
        for fa_,en_,rng,nn in (("طبقه ۱- (حیاط پشتی)","B-1 (REAR YARD)","P1 - P3","3"),("طبقه ۲-","B-2","P4 - P11","8"),("طبقه ۳-","B-3","P12 - P19","8"),("جمع","TOTAL","","19")):
            P.enpt(x0,y+8,en_,size=5.2,bold=(nn=="19")); P.enpt(x0+110,y+8,rng,size=5.2,bold=True); P.enpt(x0+180,y+8,nn,size=5.2,bold=True)
            P.fapt(x0+w,y+8.6,fa_,size=6.4,align='r',bold=(nn=="19"))
            P.sh.draw_line(fitz.Point(x0,y+12),fitz.Point(x0+w,y+12)); P.sh.finish(color=(0.6,0.6,0.6),width=0.3); y+=13
    notes(P,x0,y+6,w,"یادداشت‌ها",
      (["موتورخانه پمپ: پمپ آتش‌نشانی اصلی + جاکی و بوستر آبرسانی؛ مخزن ذخیره طبق محاسبات مکانیک.",
        "درب ضدحریق، کف‌کش و چاهک، تهویه و دسترسی تعویض تجهیزات در طراحی تأسیسات کنترل شود.",
        "شماره‌گذاری پارکینگ‌ها از طبقه ۱- به پایین (P1 تا P19) است."] if level==2 else
       ["اتاق گازهای طبی با دیوار و درب ضدحریق یک‌ساعته، تهویه مکانیکی دائم و تابلو هشدار.",
        "انبار مواد قابل اشتعال جدا از اتاق اکسیژن است؛ دسترسی هر دو از پیش‌ورودی.",
        "محل نهایی مانیفولد با مشاور گازهای طبی تأیید شود (ترجیحاً با دسترسی آسان برای تعویض سیلندر)."]),
      (["Fire pump set (main + jockey) and water booster set; tank size by MEP design."] if level==2 else
       ["Medical gas room: 1-hr fire-rated, permanent mechanical ventilation; store separated."]))
    P.commit(); print("parking B-%d: tags %d, old numbers removed %d"%(level,len(old_nums),nt))

def build_b1_rear(doc):
    pn=1; yA=648.0; page=doc[pn]; S=S100
    def tint(P):
        for y0,y1 in ((4.83,7.33),(2.33,4.83),(-0.17,2.33)): P.rect(19.75,y0,24.55,y1,fill=COL['stall'],color=None)
        P.rect(19.75,7.33,22.45,11.49,fill=COL['yard'],color=None)
        P.rect(19.75,11.49,24.55,15.0,fill=COL['ramp'],color=None); P.rect(22.55,7.99,24.05,11.49,fill=COL['ramp'],color=None)
    underlay(page,X5B,yA,S,tint)
    P=Plan(page,X5B,yA,S,lambda y:0)
    for i,yc in enumerate((6.08,3.58,1.08)): tag(P,23.9,yc,"P%d"%(i+1),w=1.0)
    P.fa(21.1,10.85,"حیاط پشتی",size=5.0,color=(0.15,0.45,0.15))
    P.commit()
