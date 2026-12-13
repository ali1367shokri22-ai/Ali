from common import *
B1_ROWS=[(1,"میکروب‌شناسی و مولکولی","MICROBIOLOGY & MOLECULAR",1),(2,"بیوشیمی و هورمون","BIOCHEMISTRY & HORMONE",2),
 (3,"هماتولوژی","HEMATOLOGY",3),(4,"اتاق مسئول فنی","LAB SUPERVISOR",4),(5,"آزمایشگاه مرکزی و آماده‌سازی","OPEN LAB / SAMPLE PREP",5),
 (6,"نمونه‌گیری (خون‌گیری)","BLOOD SAMPLING",6),(7,"نمونه‌گیری کودکان و بانوان","PAEDIATRIC / WOMEN SAMPLING",7),
 (8,"سردخانه و فریزر","COLD ROOM & FREEZERS",8),(9,"انبار کیت و معرف","KITS & REAGENTS STORE",9),(10,"تأسیسات","MECHANICAL",10),
 (11,"سرویس کارکنان","STAFF WC",11),(12,"پذیرش و سالن انتظار","RECEPTION & WAITING",12),(13,"سرویس بانوان","WC - WOMEN",13),
 (14,"سرویس آقایان","WC - MEN",14),(15,"جوابدهی و امور اداری","RESULTS & ADMIN",15),(16,"استراحت و رختکن کارکنان","STAFF REST & LOCKERS",16),
 (17,"راهرو کارکنان","STAFF CORRIDOR",17)]
def build_b1(doc):
    pn=1; yA=648.0; page=doc[pn]
    Lf=lambda y: -4.124+0.1155*y
    T=15.27; R=19.39; B0=0.12; xl=lambda y: Lf(y)+0.03
    mask=[(xl(B0),B0),(4.80,B0),(4.80,2.82),(5.56,2.82),(5.56,4.24),(5.90,4.24),(5.90,2.74),(9.20,2.74),(9.20,3.20),
          (10.52,3.20),(10.52,3.48),(12.72,3.48),(12.72,3.20),(13.88,3.20),(13.88,3.47),(14.16,3.47),(14.16,B0),
          (R,B0),(R,T),(xl(T),T)]
    dl=lambda y: Lf(y)-0.15
    delpoly=[(dl(B0),B0)]+mask[1:-1]+[(R,T),(Lf(15.29)-0.6,15.29),(Lf(10.2)-0.6,10.2),(dl(10.2),10.2)]
    # entrance opening: remove existing glazing (cyan) in the rear wall
    S=S100; ent=fitz.Rect(X5B+19.58*S,yA-11.50*S,X5B+19.80*S,yA-7.20*S)
    nent=sedit.edit_paths(doc,page,lambda i: all(ent.contains(fitz.Point(x,y)) for x,y in i['pts']))
    cols=prep_basement(doc,pn,yA,mask,delpoly=delpoly)
    P=Plan(page,X5B,yA,S100,Lf); P.begin()
    P.poly(mask,fill=WHITE,color=None)
    # boundary inner faces (re-drawn where old lines were removed)
    P.line(Lf(10.2),10.2,Lf(15.3),15.3,width=0.54); P.line(Lf(15.3),15.3,1.4,15.3,width=0.54)
    A={}
    A[1]=P.room(1,[(xl(B0),B0),(4.80,B0),(4.80,2.95),(3.4,2.95),(3.4,4.6),(xl(4.6),4.6)],'lab')
    A[2]=P.rr(2,'L',4.6,3.4,9.2,'lab'); A[3]=P.rr(3,'L',9.2,3.4,13.0,'lab'); A[4]=P.rr(4,'L',13.0,3.4,T,'adm')
    A[17]=P.room(17,[(3.4,2.95),(4.80,2.95),(4.80,2.82),(5.56,2.82),(5.56,5.1),(4.85,5.1),(4.85,11.0),(15.4,11.0),(15.4,12.6),
                     (4.85,12.6),(4.85,T),(3.4,T)],'cir')
    A[5]=P.rr(5,4.85,5.1,10.4,11.0,'lab'); A[6]=P.rr(6,10.4,5.1,14.3,8.4,'med'); A[7]=P.rr(7,10.4,8.4,14.3,11.0,'med')
    A[8]=P.rr(8,4.85,12.6,7.4,T,'sup'); A[9]=P.rr(9,7.4,12.6,9.9,T,'sup'); A[10]=P.rr(10,9.9,12.6,11.9,T,'sup'); A[11]=P.rr(11,11.9,12.6,14.3,T,'wc')
    A[12]=P.room(12,[(5.90,2.74),(9.20,2.74),(9.20,3.20),(10.52,3.20),(10.52,3.48),(12.72,3.48),(12.72,3.20),(13.88,3.20),(13.88,3.47),
                     (14.16,3.47),(14.16,2.6),(R,2.6),(R,11.0),(14.3,11.0),(14.3,5.1),(5.90,5.1),(5.90,4.24)],'pub')
    A[13]=P.rr(13,14.16,B0,16.8,2.6,'wc'); A[14]=P.rr(14,16.8,B0,R,2.6,'wc')
    A[15]=P.rr(15,15.4,11.0,R,12.6,'adm'); A[16]=P.rr(16,14.3,12.6,R,T,'adm')
    gridlines(P,[(0,B0,T),(5.57,5.1,T),(9.32,3.2,T),(14.27,3.47,T)],
                [(4.65,xl(4.65),5.56),(4.65,5.90,R),(7.73,xl(7.73),R),(15.22,xl(15.22),R)])
    # ---- furniture
    # lab 1 microbiology / molecular
    P.bench(Lf(0.8)+0.05,B0+0.02,4.72,0.75,sinks=[(4.2,0.43)])
    P.xbox(-2.6,0.16,-1.3,0.95,fill=(0.9,0.95,0.97)); P.en(-1.95,1.12,"BSC",size=3.8,bold=True)
    P.xbox(0.4,0.16,1.6,0.95,fill=(0.9,0.95,0.97)); P.en(1.0,1.12,"PCR",size=3.8,bold=True)
    P.bench(2.75,1.3,3.34,2.9); P.chair(-1.95,1.6); P.chair(1.0,1.6)
    # lab 2 biochemistry
    P.bench(2.75,4.66,3.34,7.4,sinks=[(3.05,5.4)])
    for x0 in (-2.0,-0.6,0.8): P.xbox(x0,8.45,x0+1.2,9.14,fill=(0.9,0.95,0.97))
    P.en(-0.0,8.25,"ANALYZERS",size=3.8,bold=True)
    P.bench(-1.2,6.1,1.6,6.8); P.chair(-0.5,5.7); P.chair(0.9,5.7)
    # lab 3 hematology
    P.bench(Lf(12.94)+0.12,12.3,3.34,12.94,sinks=[(2.7,12.62)])
    P.xbox(-1.4,12.35,-0.3,12.9,fill=(0.9,0.95,0.97)); P.xbox(0.0,12.35,1.1,12.9,fill=(0.9,0.95,0.97))
    P.bench(2.75,9.26,3.34,11.2); P.chair(-0.85,11.9); P.chair(0.55,11.9)
    # supervisor
    P.desk(-0.6,14.5,1.4,15.18,mon=[(0.4,15.05,'h')],chair=(0.4,14.15)); P.chair(0.4,13.4); P.shelves(2.85,13.1,3.34,14.6,n=3,vert=True)
    # open lab 5
    P.bench(4.91,8.6,5.5,10.94); P.bench(6.2,7.3,8.9,8.1,sinks=[(6.7,7.7)])
    for cx in (7.6,8.4): P.circle(cx,7.7,0.22,fill=WHITE,width=0.35)
    P.chair(7.2,6.9); P.chair(8.2,6.9)
    P.xbox(7.6,5.16,8.4,5.85); P.xbox(8.5,5.16,9.3,5.85); P.en(8.45,6.05,"FRIDGES",size=3.6)
    P.bench(9.75,6.1,10.34,7.6); P.bench(9.75,9.35,10.34,10.94)
    P.rect(8.45,9.25,10.34,10.94,color=(0.2,0.4,0.6),width=0.4,dashes="[2.5 1.5] 0")
    P.fa(9.0,10.55,"دریافت نمونه",size=4.6); P.en(9.0,10.25,"SAMPLE RECEIVING",size=3.4)
    # sampling 6
    for cx in (10.95,11.85,12.75):
        P.rect(cx-0.3,5.2,cx+0.3,5.9,fill=WHITE,width=0.35,radius=0.1); P.rect(cx-0.38,5.2,cx-0.3,5.75,fill=(0.8,0.8,0.8),width=0.25)
    P.bench(10.5,7.84,13.3,8.34,sinks=[(12.9,8.09)])
    # sampling 7
    P.bed(10.5,10.18,12.5,10.92,head='l'); P.rect(13.2,8.6,13.8,9.3,fill=WHITE,width=0.35,radius=0.1)
    # cold / kits / mech / staff WC
    for x0 in (4.95,5.75,6.55): P.xbox(x0,14.55,x0+0.75,15.2,fill=(0.9,0.95,0.97))
    P.shelves(5.0,12.7,5.4,14.2,n=3,vert=True)
    P.shelves(7.5,14.75,9.8,15.2,n=4); P.shelves(9.35,12.7,9.8,14.6,n=3,vert=True)
    P.xbox(10.05,14.3,11.0,15.2); P.xbox(11.05,14.3,11.8,15.2)
    P.wc(13.8,15.2,'down'); P.line(13.2,13.9,13.2,T,width=0.5); P.sink(12.35,15.0); P.shelves(11.98,12.7,12.4,13.6,n=2,vert=True)
    # reception & waiting
    P.chairs(15.2,3.25,6); P.chairs(15.2,3.77,6); P.chairs(15.2,7.85,6); P.chairs(15.2,8.37,6)
    P.chairs(14.42,5.0,1); P.desk(16.0,9.95,19.25,10.55,mon=[(16.9,10.45,'h'),(18.2,10.45,'h')]); P.chair(16.9,10.75); P.chair(18.2,10.75)
    # WCs
    P.wc(16.74,0.85,'left'); P.sink(14.8,0.4); P.wc(19.33,0.85,'left'); P.sink(17.4,0.4); P.rect(18.0,0.16,18.4,0.45,fill=WHITE,width=0.3,radius=0.1)
    # admin / results
    P.desk(17.6,11.98,19.3,12.52,mon=[(18.1,12.4,'h'),(18.8,12.4,'h')],chair=(18.45,11.6))
    # staff rest
    P.rect(16.0,13.4,17.4,14.3,fill=WHITE,width=0.35,radius=0.1)
    for cx,cy in ((16.35,13.05),(17.05,13.05),(16.35,14.65),(17.05,14.65)): P.chair(cx,cy,0.38)
    P.shelves(18.0,14.75,19.3,15.2,n=3); P.shelves(18.85,12.7,19.3,14.6,n=4,vert=True)
    # ---- walls
    P.hw(2.95,3.4,4.80,doors=[(3.6,4.5,'a',-1)],kind='glass')
    P.vw(3.4,2.95,T,doors=[(7.6,8.5,'b',-1),(11.4,12.3,'b',-1),(13.4,14.3,'b',-1)],kind='glass')
    P.hw(4.6,'L',3.4,kind='glass'); P.hw(9.2,'L',3.4,kind='glass'); P.hw(13.0,'L',3.4,kind='glass')
    P.hw(5.1,4.85,10.4,doors=[(6.4,7.3,'a',1)],kind='glass'); P.hw(5.1,10.4,14.3,kind='frost')
    P.vw(4.85,5.1,11.0,doors=[(7.4,8.3,'a',1)],kind='glass'); P.vw(4.85,12.6,T)
    P.hw(11.0,4.85,10.4,doors=[(5.4,6.3,'a',-1)],kind='glass'); P.hw(11.0,10.4,15.4,kind='frost')
    P.vw(10.4,5.1,11.0,kind='frost'); P.hw(8.4,10.4,14.3)
    P.vw(14.3,5.1,11.0,doors=[(5.5,6.4,'b',-1),(9.6,10.5,'a',-1)],kind='frost')
    P.hw(11.0,15.4,R,doors=[(18.4,19.25,'b',-1)],kind='glass')
    P.hw(12.6,4.85,R,doors=[(5.4,6.3,'a',1),(7.9,8.8,'a',1),(10.4,11.3,'a',1),(12.25,13.05,'a',1),(14.45,15.3,'a',1)])
    P.vw(15.4,11.0,12.6,doors=[(11.3,12.2,'a',1)])
    P.vw(7.4,12.6,T); P.vw(9.9,12.6,T); P.vw(11.9,12.6,T); P.vw(14.3,12.6,T)
    P.hw(2.6,14.16,R,doors=[(14.65,15.45,'a',-1),(17.25,18.05,'a',-1)]); P.vw(16.8,B0,2.6)
    P.draw_walls()
    # entrance door (rear wall)
    P.begin(); P.vw(19.69,7.26,8.45,t=0.15,ext=False,kind='shield'); P.vw(19.69,9.95,11.46,t=0.15,ext=False,kind='shield'); P.draw_walls()
    P.door('v',19.69,8.5,9.9,kind='double',swing=-1)
    draw_cols(P,cols,mask)
    # ---- labels
    P.label(0.2,2.75,1,"میکروب‌شناسی و مولکولی","MICROBIOLOGY & MOLECULAR (PCR)",A[1],size=7.2)
    P.label(-0.3,7.55,2,"بیوشیمی و هورمون","BIOCHEMISTRY & HORMONE",A[2],size=7.6)
    P.label(-0.4,10.75,3,"هماتولوژی","HEMATOLOGY",A[3],size=7.6)
    P.label(-1.1,14.15,4,"مسئول فنی","LAB SUPERVISOR",A[4],size=6.8)
    P.label(7.0,9.55,5,"آزمایشگاه مرکزی\nآماده‌سازی و سانتریفیوژ","OPEN LAB / SAMPLE PREP\n& CENTRIFUGE",A[5],size=6.8,ensize=3.9)
    P.label(12.35,6.95,6,"نمونه‌گیری","BLOOD SAMPLING (3)",A[6],size=7.0)
    P.label(11.9,9.35,7,"نمونه‌گیری\nکودکان و بانوان","PAEDIATRIC / WOMEN",A[7],size=5.8,ensize=3.8)
    P.label(6.4,13.5,8,"سردخانه و فریزر","COLD ROOM",A[8],size=5.6,ensize=3.8)
    P.label(8.4,13.55,9,"انبار کیت\nو معرف","KITS & REAGENTS",A[9],size=5.6,ensize=3.8)
    P.label(10.9,13.45,10,"تأسیسات","MECHANICAL",A[10],size=5.6,ensize=3.8)
    P.label(12.6,14.15,11,"سرویس\nکارکنان","STAFF WC",A[11],size=5.0,ensize=3.6)
    P.label(16.85,6.25,12,"پذیرش و سالن انتظار","RECEPTION & WAITING",A[12],size=8.2)
    P.label(15.6,1.55,13,"سرویس بانوان","WC - WOMEN",A[13],size=5.6,ensize=3.8)
    P.label(18.0,1.6,14,"سرویس آقایان","WC - MEN",A[14],size=5.6,ensize=3.8)
    P.label(16.6,11.75,15,"جوابدهی و اداری","RESULTS & ADMIN",A[15],size=5.6,ensize=3.8)
    P.label(15.6,14.5,16,"استراحت و رختکن\nکارکنان","STAFF REST & LOCKERS",A[16],size=5.6,ensize=3.8)
    P.label(4.12,9.0,17,"راهرو\nکارکنان","STAFF\nCORRIDOR",None,size=5.0,ensize=3.5)
    P.fa(7.9,4.05,"لابی آسانسور",size=5.6); P.en(7.9,3.72,"LIFT LOBBY",size=4.0)
    P.level(16.0,4.75,"-1.80"); P.level(5.15,6.5,"-1.80")
    # main entrance: from the stair & lift core
    gc=(0.0,0.5,0.2); rc=(0.8,0.05,0.05)
    P.arrow(7.55,2.95,7.55,4.55,color=gc,width=1.6,head=0.34); P.arrow(11.62,3.55,11.62,4.75,color=gc,width=1.6,head=0.34)
    P.fa(9.6,4.55,"ورودی اصلی",size=6.4,color=gc); P.en(9.6,4.22,"MAIN ENTRANCE",size=3.6,bold=True,color=gc)
    P.en(9.6,4.0,"(STAIR & LIFTS)",size=3.4,bold=True,color=gc)
    # secondary entrance from the rear yard
    P.poly([(23.3,10.9),(23.3,10.3),(21.1,10.3),(21.1,9.2)],color=rc,width=1.1,close=False,dashes="[3 2] 0")
    P.arrow(21.1,9.2,19.95,9.2,color=rc,width=1.1,head=0.28)
    P.fa(21.0,8.25,"ورودی فرعی\nاز حیاط پشتی",size=5.0,color=rc)
    P.en(21.0,7.62,"SECONDARY ENTRANCE",size=3.3,bold=True,color=rc); P.en(21.0,7.42,"FROM REAR YARD",size=3.3,bold=True,color=rc)
    P.commit()
    # ---- side panel
    x0=1500; w=330
    y,_=schedule(P,x0,140,w,"جدول فضاها – آزمایشگاه تشخیص طبی","ROOM SCHEDULE - B-1",B1_ROWS,areas=A)
    y=legend(P,x0,y+12,[('lab',"بخش‌های آزمایشگاه","LABORATORY"),('med',"نمونه‌گیری","SAMPLING"),('pub',"پذیرش و انتظار","RECEPTION / WAITING"),
        ('adm',"اداری و کارکنان","ADMIN / STAFF"),('sup',"انبار و تأسیسات","STORES / MEP"),('wc',"سرویس‌ها","WC"),('cir',"راهرو کارکنان","STAFF CIRCULATION")],xr=w)
    y=glass_legend(P,x0,y+2)
    notes(P,x0,y+8,w,"یادداشت‌ها",
      ["ورودی اصلی آزمایشگاه از هسته پله و آسانسور است؛ حیاط پشتی (هم‌تراز ‎-1.80) ورودی فرعی است.",
       "پارتیشن‌های آزمایشگاه شیشه سکوریت؛ اتاق‌های نمونه‌گیری شیشه مات؛ باکس پله شیشه ضدحریق.",
       "کف بخش جلو از ‎-2.80 به ‎-1.80 با کف‌سازی سبک بالا می‌آید؛ کنترل سازه و ارتفاع آزاد الزامی است.",
       "پله جلو (همکف به زیرزمین اول)، پله داخلی و تیغه‌های قبلی حذف شده‌اند؛ هسته آسانسور و پله حفظ شده است.",
       "هود بیولوژیک، تهویه با فشار منفی برای میکروب‌شناسی و آب مقطر طبق ضوابط آزمایشگاه طبی."],
      ["Main entrance from the stair & lift core; rear yard (-1.80) is a secondary entrance.",
       "Lab partitions in tempered glass, sampling rooms frosted, stair box fire-rated glass.",
       "Front zone floor raised from -2.80 to -1.80 (lightweight fill) - verify structure & clear height.",
       "Front stair, internal stair and old partitions removed; lift and stair core kept."])
    P.fapt(1185,765,"کاربری: آزمایشگاه تشخیص طبی",size=11,align='r')
    P.commit()
    # plan title: drop the old split level from the English title
    sedit.strip_text(doc,page,lambda x,y: 606<=x<=830 and 750<=y<=768)
    P.enpt(608,764.5,"BASEMENT -1 PLAN (-1.80)",size=13.5,bold=True)
    P.enpt(808,764.5,"USE: MEDICAL LABORATORY",size=8,bold=True)
    P.commit()
    print("entrance glazing paths removed",nent)
    return P,A
if __name__=="__main__":
    doc=fitz.open(SRC); P,A=build_b1(doc)
    doc[1].get_pixmap(dpi=150,clip=fitz.Rect(520,185,1400,675)).save("b1_out.png")
    doc[1].get_pixmap(dpi=110,clip=fitz.Rect(560,120,1880,800)).save("b1_side.png")
