from common import *
Q=lambda a,b: abs(a-b)<1.2
def dehatch(doc,pn):
    page=doc[pn]
    tg={4:[(18,(593.2,328.5)),(4,(358.5,331.2))],5:[(13,(503.3,345.4))],6:[(13,(503.3,345.4))]}.get(pn,[])
    box=[((479.6,626.6),(652.5,626.6)),((652.5,331.2),(479.6,331.2)),((652.5,626.6),(652.5,331.2))] if pn==5 else []
    def pred(i):
        pts=i['pts']; RG=i['RG']; w=i['w']
        inz=all(330<=x<=760 and 250<=y<=1260 for x,y in pts)
        if i['op']=='S' and inz and len(pts)==2 and all(abs(c-0.588)<0.01 for c in RG) and abs(w-0.12)<0.02: return True
        if max(RG)<0.01:
            for n,(tx,ty) in tg:
                if len(pts)==n and Q(pts[0][0],tx) and Q(pts[0][1],ty): return True
            if len(pts)==2:
                for a,b in box:
                    if Q(pts[0][0],a[0]) and Q(pts[0][1],a[1]) and Q(pts[1][0],b[0]) and Q(pts[1][1],b[1]): return True
        return False
    n=sedit.edit_paths(doc,page,pred); print("page",pn,"facade-hatch paths removed",n); return n
FLOORS={
 3:dict(use=("کاربری: کلینیک دندانپزشکی تخصصی","USE: SPECIALIST DENTAL CLINIC"),
   units=("واحد الف\nکلینیک دندانپزشکی تخصصی","واحد ب\nکلینیک دندانپزشکی تخصصی"),
   rooms={'ROOM 1 - UNIT A':("یونیت دندانپزشکی ۱ و ۲\nترمیمی و اندو","DENTAL UNITS 1-2 - RESTORATIVE / ENDO"),
          'WAITING - UNIT A':("پذیرش و انتظار","RECEPTION & WAITING - UNIT A"),
          'ROOM 2 - UNIT A':("یونیت دندانپزشکی ۳ و ۴\nارتودنسی","DENTAL UNITS 3-4 - ORTHODONTICS"),
          'ROOM 3 - UNIT A':("جراحی دهان و ایمپلنت","ORAL SURGERY & IMPLANT"),
          'ROOM 4 - UNIT A':("رادیولوژی دندان\nOPG / CBCT","DENTAL RADIOLOGY (OPG / CBCT)"),
          'ROOM 1 - UNIT B':("دندانپزشکی کودکان","PAEDIATRIC DENTISTRY"),
          'WAITING - UNIT B':("پذیرش و انتظار","RECEPTION & WAITING - UNIT B"),
          'ROOM 2 - UNIT B':("استریلیزاسیون","STERILIZATION (CSSD)"),
          'ROOM 3 - UNIT B':("یونیت دندانپزشکی ۵ تا ۷\nپروتز و زیبایی","DENTAL UNITS 5-7 - PROSTHO / COSMETIC"),
          'SERVICE':("کمپرسور\nو ساکشن","COMPRESSOR / SUCTION")}),
 4:dict(use=("کاربری: کلینیک زیبایی","USE: BEAUTY CLINIC (SKIN, LASER, LASH)"),
   units=("واحد الف\nکلینیک زیبایی پوست و لیزر","واحد ب\nکلینیک زیبایی – کاشت مژه و ابرو"),
   rooms={'ROOM 1 - UNIT A':("لیزر موهای زائد","LASER HAIR REMOVAL"),
          'WAITING - UNIT A':("پذیرش و انتظار","RECEPTION & WAITING - UNIT A"),
          'ROOM 2 - UNIT A':("تزریق بوتاکس و فیلر","BOTOX & FILLER INJECTION"),
          'ROOM 3 - UNIT A':("جوان‌سازی پوست\nHIFU / RF","SKIN REJUVENATION (HIFU / RF)"),
          'ROOM 4 - UNIT A':("ویزیت و مشاوره پزشک","CONSULTATION / VISIT"),
          'ROOM 1 - UNIT B':("کاشت مژه","EYELASH EXTENSION"),
          'WAITING - UNIT B':("پذیرش و انتظار","RECEPTION & WAITING - UNIT B"),
          'ROOM 2 - UNIT B':("میکروبلیدینگ\nو تاتو ابرو","MICROBLADING / BROW TATTOO"),
          'ROOM 3 - UNIT B':("کاشت ناخن\nلیفت مژه و ابرو","NAILS / LASH & BROW LIFT"),
          'SERVICE':("انبار و\nاستریل","STORE / STERILE")}),
 5:dict(use=("کاربری: کلینیک جراحی محدود و لاغری","USE: DAY-SURGERY & SLIMMING CLINIC"),
   units=("واحد الف\nکلینیک جراحی محدود (سرپایی)","واحد ب\nکلینیک لاغری و تناسب اندام"),
   rooms={'ROOM 1 - UNIT A':("ویزیت و مشاوره جراح","SURGEON CONSULTATION"),
          'WAITING - UNIT A':("پذیرش و انتظار","RECEPTION & WAITING - UNIT A"),
          'ROOM 2 - UNIT A':("آماده‌سازی بیمار\nو اسکراب","PATIENT PREP / SCRUB"),
          'ROOM 3 - UNIT A':("اتاق عمل سرپایی\n(جراحی محدود)","OUTPATIENT OR - LIMITED SURGERY"),
          'ROOM 4 - UNIT A':("ریکاوری (۲ تخت)","RECOVERY (2 BEDS)"),
          'ROOM 1 - UNIT B':("مشاوره تغذیه\nو آنالیز بدن","NUTRITION & BODY ANALYSIS"),
          'WAITING - UNIT B':("پذیرش و انتظار","RECEPTION & WAITING - UNIT B"),
          'ROOM 2 - UNIT B':("تزریق لیپولیز\nو مزوتراپی","LIPOLYSIS / MESOTHERAPY"),
          'ROOM 3 - UNIT B':("دستگاه‌های لاغری\nکویتیشن، کرایو، RF","BODY CONTOURING DEVICES"),
          'SERVICE':("انبار\nاستریل","STERILE STORE")}),
 6:dict(use=("کاربری: کلینیک کاشت مو و پوست","USE: HAIR TRANSPLANT & SKIN CLINIC"),
   units=("واحد الف\nکلینیک کاشت مو","واحد ب\nکلینیک پوست"),
   rooms={'ROOM 1 - UNIT A':("PRP و مزوتراپی مو","PRP & HAIR MESOTHERAPY"),
          'WAITING - UNIT A':("پذیرش و انتظار","RECEPTION & WAITING - UNIT A"),
          'ROOM 2 - UNIT A':("مشاوره و طراحی\nخط رویش مو","CONSULTATION / HAIRLINE DESIGN"),
          'ROOM 3 - UNIT A':("اتاق کاشت مو","HAIR TRANSPLANT ROOM"),
          'ROOM 4 - UNIT A':("آماده‌سازی و استراحت","PREP & REST"),
          'ROOM 1 - UNIT B':("ویزیت متخصص پوست","DERMATOLOGIST VISIT"),
          'WAITING - UNIT B':("پذیرش و انتظار","RECEPTION & WAITING - UNIT B"),
          'ROOM 2 - UNIT B':("درموسکوپی\nو کرایوتراپی","DERMOSCOPY / CRYOTHERAPY"),
          'ROOM 3 - UNIT B':("لیزر و درمان پوست","SKIN LASER & TREATMENT"),
          'SERVICE':("انبار","STORE")}),
}
def spans(page):
    out=[]
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines",[]):
            for s in l["spans"]:
                if s["text"].strip(): out.append((fitz.Rect(s["bbox"]),s["font"],s["size"],s["text"].strip()))
    return out
def relabel_floor(doc,pn,cfg):
    page=doc[pn]; sp=spans(page); P=Plan(page,0,0,1,lambda y:0)
    jobs=[]; kill=[]
    for key,(fa_,en_) in cfg['rooms'].items():
        en=[r for r,f,z,t in sp if t==key and f.startswith('Arial') and 6<z<7.2 and r.x0<1700]
        assert len(en)==1,(pn,key,en)
        er=en[0]
        far=[r for r,f,z,t in sp if f.startswith('Vazir') and 15<z<15.5 and abs(r.y1-er.y0)<6 and r.x0<er.x1 and r.x1>er.x0]
        assert len(far)==1,(pn,key,far)
        kill+= [er,far[0]]; jobs.append((far[0],er,fa_,en_))
    ul=[r for r,f,z,t in sp if f.startswith('Vazir') and 13<z<14.2 and r.y0<1300]
    assert len(ul)==2,(pn,ul)
    ul.sort(key=lambda r:r.x0); kill+=ul
    n=sedit.strip_text(doc,page,lambda x,y: any((r+(-1,-1,1,1)).contains(fitz.Point(x,y)) for r in kill))
    for far,er,fa_,en_ in jobs:
        lines=fa_.split('\n'); size=11.5 if len(lines)==1 else 10.5; lead=size*1.28
        cx=(far.x0+far.x1)/2; base=er.y0-3.2
        for i,t in enumerate(reversed(lines)): P.fapt(cx,base-i*lead,t,size=size,align='c')
        P.enpt((er.x0+er.x1)/2,er.y1-1.0,en_,size=6.0,align='c')
    for r,txt,dx in ((ul[0],cfg['units'][0],0),(ul[1],cfg['units'][1],-38)):
        lines=txt.split('\n'); cx=(r.x0+r.x1)/2+dx
        P.fapt(cx,r.y1-12,lines[0],size=11.5,align='c',color=(0.05,0.25,0.55))
        P.fapt(cx,r.y1+2,lines[1],size=10,align='c',color=(0.05,0.25,0.55))
    # use subtitle next to the plan title
    et=[r for r,f,z,t in sp if f.startswith('Arial-Bold') and 13<z<14 and 'PLAN' in t][0]
    P.enpt(et.x1+14,et.y1-1.5,cfg['use'][1],size=8,bold=True)
    pt_=[r for r,f,z,t in sp if f.startswith('Vazir') and z>26 and r.y0>1400][0]
    P.fapt(pt_.x0-16,pt_.y1-8,cfg['use'][0],size=11,align='r')
    P.commit(); print("page",pn,"labels replaced",len(jobs),"text pieces removed",n)
def build_floors(doc):
    for pn in (4,5,6): dehatch(doc,pn)
    for pn,cfg in FLOORS.items(): relabel_floor(doc,pn,cfg)
def build_ground(doc):
    pn=2; page=doc[pn]; P=Plan(page,0,0,1,lambda y:0)
    R1=fitz.Rect(401,333,517.6,424.5); R2=fitz.Rect(528.4,333,540.4,424.5)
    U=fitz.Rect(401,333,541.2,424.8)
    def gp(i):
        if not all(U.contains(fitz.Point(x,y)) for x,y in i['pts']): return False
        if i['RG'][0]<0.1 and i['RG'][1]>0.9: return False                       # facade glazing
        if i['op'] in ('f','b','B','f*') and abs(i['rg'][0]-0.2745)<0.01 and min(x for x,y in i['pts'])>517: return False  # facade wall fill
        return True
    n=sedit.edit_paths(doc,page,gp)
    t=sedit.strip_text(doc,page,lambda x,y: R1.contains(fitz.Point(x,y)) or fitz.Rect(175,452,295,477).contains(fitz.Point(x,y)))
    for r in (R1,R2): P.sh.draw_rect(r); P.sh.finish(fill=WHITE,color=None)
    sp=spans(page)
    et=[r for r,f,z,tx in sp if f.startswith('Arial-Bold') and 13<z<14 and 'PLAN' in tx][0]
    P.enpt(et.x1+14,et.y1-1.5,"USE: COMMERCIAL (RETAIL / PHARMACY)",size=8,bold=True)
    pt_=[r for r,f,z,tx in sp if f.startswith('Vazir') and z>26 and r.y0>1400][0]
    P.fapt(pt_.x0-16,pt_.y1-8,"کاربری: تجاری (فروشگاه / داروخانه)",size=11,align='r')
    P.commit(); print("ground: stair paths removed",n,"texts removed",t)
if __name__=="__main__":
    doc=fitz.open(SRC); build_floors(doc); build_ground(doc)
    for pn in (2,3,4,5,6): doc[pn].get_pixmap(dpi=62,clip=fitz.Rect(380,280,1880,1530)).save(f"fl{pn}.png")
    doc[2].get_pixmap(dpi=150,clip=fitz.Rect(330,290,700,520)).save("gst_after.png")
