from common import *
B4_ROWS=[(1,"اتاق MRI","MRI ROOM",1),(2,"کنترل MRI","MRI CONTROL",2),(3,"اتاق تجهیزات MRI","MRI TECHNICAL ROOM",3),
 (4,"سی‌تی‌اسکن","CT SCAN",4),(5,"کنترل CT و رادیولوژی","CT / X-RAY CONTROL",5),(6,"رادیولوژی (X-Ray)","X-RAY",6),
 (7,"راهرو تصویربرداری","IMAGING CORRIDOR",7),(8,"رختکن بیماران","PATIENT CHANGING",8),(9,"پذیرش و سالن انتظار","RECEPTION & WAITING",9),
 (10,"سونوگرافی ۱","SONOGRAPHY 1",10),(11,"سونوگرافی ۲","SONOGRAPHY 2",11),(12,"سرویس بیماران","PATIENT WC (M / F)",12),
 (13,"تزریق و آماده‌سازی","INJECTION / PREP",13),(14,"ریکاوری و تحت‌نظر","RECOVERY / OBSERVATION",14),(15,"ایستگاه پرستاری","NURSE STATION",None),
 (16,"کار تمیز","CLEAN UTILITY",16),(17,"کار کثیف","DIRTY UTILITY",17),(18,"اتاق گزارش‌نویسی","REPORTING ROOM",18),
 (19,"اتاق رادیولوژیست","RADIOLOGIST OFFICE",19),(20,"UPS و تأسیسات","UPS & MECHANICAL",20),(21,"انبار تجهیزات","EQUIPMENT STORE",21),
 (22,"سرویس کارکنان","STAFF WC",22),(23,"راهرو کارکنان","STAFF CORRIDOR",23)]
def build_b4(doc):
    pn=0; yA=1413.0; page=doc[pn]
    Lf=lambda y: -4.544+0.11475*y
    T=15.28; R=24.52; B0=0.12; xl=lambda y: Lf(y)+0.03
    mask=[(xl(B0),B0),(4.84,B0),(4.84,4.46),(5.86,4.46),(5.86,2.63),(9.19,2.63),(9.19,2.97),(9.45,2.97),(9.45,2.75),
          (10.49,2.75),(10.49,3.36),(12.76,3.36),(12.76,2.96),(14.30,2.96),(14.30,B0),(R,B0),(R,7.87),
          (22.42,7.87),(22.42,11.63),(R,11.63),(R,T),(xl(T),T)]
    cols=prep_basement(doc,pn,yA,mask)
    P=Plan(page,X5B,yA,S100,Lf); P.begin()
    P.poly(mask,fill=WHITE,color=None)
    A={}
    A[1]=P.rr(1,'L',10.4,5.0,T,'img'); A[2]=P.rr(2,5.0,10.4,7.6,12.5,'ctl'); A[3]=P.rr(3,5.0,12.5,7.6,T,'sup')
    A[4]=P.rr(4,'L',6.0,3.0,10.4,'img'); A[5]=P.rr(5,'L',4.0,3.0,6.0,'ctl'); A[6]=P.rr(6,'L',B0,3.0,4.0,'img')
    A[7]=P.room(7,[(3.0,B0),(4.84,B0),(4.84,8.9),(9.4,8.9),(9.4,10.4),(3.0,10.4)],'cir')
    A[8]=P.rr(8,7.6,10.4,9.4,T,'wc')
    A[9]=P.room(9,[(4.85,4.46),(5.86,4.46),(5.86,2.63),(9.19,2.63),(9.19,2.97),(9.45,2.97),(9.45,2.75),(10.49,2.75),(10.49,3.36),
                   (10.6,3.36),(10.6,4.45),(14.3,4.45),(14.3,10.4),(9.4,10.4),(9.4,8.9),(4.85,8.9)],'pub')
    A[10]=P.rr(10,9.4,10.4,11.85,T,'img'); A[11]=P.rr(11,11.85,10.4,14.3,T,'img')
    A[12]=P.rr(12,10.6,3.36,12.4,4.45,'wc')+P.room(12.5,[(12.4,3.36),(12.76,3.36),(12.76,2.96),(14.3,2.96),(14.3,4.45),(12.4,4.45)],'wc')
    A[13]=P.rr(13,14.3,9.5,17.4,T,'med'); A[14]=P.rr(14,17.4,9.5,22.4,T,'med')
    A[16]=P.rr(16,22.4,13.5,R,T,'sup'); A[17]=P.rr(17,22.4,11.63,R,13.5,'sup')
    A[18]=P.rr(18,14.3,4.45,19.4,7.74,'adm'); A[19]=P.rr(19,21.0,4.6,R,7.74,'adm')
    A[20]=P.rr(20,14.3,B0,19.4,4.45,'sup'); A[21]=P.rr(21,21.0,2.2,R,4.6,'sup'); A[22]=P.rr(22,21.0,B0,R,2.2,'wc')
    A[23]=P.room(23,[(14.3,7.74),(22.4,7.74),(22.4,9.5),(14.3,9.5)],'cir')+P.rr(23.5,19.4,B0,21.0,7.74,'cir')
    gridlines(P,[(0,B0,T),(5.57,4.46,T),(9.32,2.97,T),(14.27,2.96,T),(19.40,B0,T)],
                [(4.65,xl(4.65),4.84),(4.65,5.86,R),(7.73,xl(7.73),R),(15.22,xl(15.22),R)])
    # MRI
    P.rect(-1.3,11.75,0.9,13.95,fill=(0.93,0.93,0.95),width=0.5,radius=0.12); P.circle(-0.2,12.85,0.55,fill=WHITE,width=0.4)
    P.rect(0.9,12.5,3.5,13.2,fill=WHITE,width=0.4,radius=0.3)
    rc=(0.75,0.1,0.1)
    P.poly([(Lf(10.9)+0.45,10.9),(4.4,10.9),(4.4,14.85),(Lf(14.85)+0.45,14.85)],color=rc,width=0.3,dashes="[3 2] 0")
    P.en(-2.0,11.15,"5 GAUSS LINE",size=3.6,color=rc)
    # CT
    P.rect(-1.9,7.15,-1.0,9.35,fill=(0.93,0.93,0.95),width=0.5,radius=0.1); P.circle(-1.45,8.25,0.36,fill=WHITE,width=0.4)
    P.rect(-1.0,7.9,1.5,8.6,fill=WHITE,width=0.4,radius=0.3)
    P.xbox(Lf(9.9)+0.15,9.55,Lf(9.9)+0.95,10.25)
    # X-ray
    P.rect(-2.2,1.3,0.0,2.1,fill=WHITE,width=0.4,radius=0.05); P.rect(-1.4,1.05,-0.8,2.35,width=0.3,dashes="[2 1.5] 0")
    P.rect(Lf(3.0)+0.12,2.6,Lf(3.0)+0.32,3.4,fill=(0.9,0.9,0.9),width=0.4); P.rect(1.9,0.3,2.7,0.85,fill=(0.93,0.93,0.95),width=0.35)
    # control CT/XR
    P.desk(0.6,4.2,2.4,4.75,mon=[(1.1,4.33,'h'),(1.9,4.33,'h')],chair=(1.5,5.0)); P.desk(0.6,5.3,2.4,5.84,mon=[(1.1,5.72,'h'),(1.9,5.72,'h')])
    P.shelves(Lf(5)+0.12,4.2,Lf(5)+0.6,5.8,n=3,vert=True)
    # MRI control + technical
    P.desk(5.12,10.75,5.7,12.3,mon=[(5.25,11.2,'v'),(5.25,11.85,'v')],chair=(5.98,11.55))
    P.xbox(5.25,14.5,6.0,15.15); P.xbox(6.05,14.5,6.8,15.15); P.xbox(6.85,14.5,7.45,15.15)
    # changing: 2 cubicles + bench
    P.line(8.5,13.6,8.5,T,width=0.5); P.line(7.6,13.6,9.4,13.6,width=0.3,dashes="[2 1.5] 0",color=(0.3,0.3,0.6))
    P.rect(7.7,14.75,8.4,15.18,fill=WHITE,width=0.3); P.rect(8.6,14.75,9.3,15.18,fill=WHITE,width=0.3)
    P.shelves(7.68,10.9,7.98,12.9,n=4,vert=True)
    # sonography
    for x0 in (9.4,11.85):
        P.bed(x0+0.2,12.9,x0+0.9,14.9,head='t'); P.rect(x0+1.0,14.35,x0+1.5,14.9,fill=(0.93,0.93,0.95),width=0.35)
        P.desk(x0+1.85,11.45,x0+2.37,12.6,mon=[(x0+2.25,12.0,'v')],chair=(x0+1.6,12.02)); P.sink(x0+2.05,15.03)
    # waiting + reception
    P.desk(5.7,7.15,9.0,7.75,mon=[(6.4,7.6,'h'),(7.9,7.6,'h')]); P.desk(5.7,7.75,6.3,8.6); P.chair(6.9,8.15); P.chair(8.2,8.15)
    P.chairs(10.2,5.85,6); P.chairs(10.2,6.37,6); P.chairs(5.05,5.3,3,vert=True); P.chairs(10.2,7.75,6)
    # patient WCs
    P.wc(10.72,3.9,'right'); P.sink(12.1,3.65); P.wc(14.18,3.75,'left'); P.sink(12.75,4.15)
    # injection / prep
    P.bench(14.45,14.55,17.25,15.2,sinks=[(15.0,14.87)]); P.bed(14.5,11.6,15.3,13.5,head='t'); P.bed(16.3,11.6,17.1,13.5,head='t')
    # recovery + nurse station
    for x0 in (17.75,19.4,21.05): P.bed(x0,13.1,x0+0.9,15.1,head='t')
    for xx in (19.05,20.7): P.line(xx,12.9,xx,15.25,width=0.3,dashes="[2 2] 0",color=(0.3,0.3,0.6))
    P.line(17.5,12.9,22.3,12.9,width=0.3,dashes="[2 2] 0",color=(0.3,0.3,0.6))
    P.desk(20.4,9.62,22.3,10.2,mon=[(21.0,10.1,'h'),(21.7,10.1,'h')],chair=(21.35,10.5))
    # utility
    P.bench(24.0,13.62,24.45,15.2,sinks=[(24.22,14.65)]); P.bench(24.0,11.75,24.45,13.35,sinks=[(24.22,12.2)])
    # reporting
    for x0 in (14.6,16.15,17.7):
        P.desk(x0,4.6,x0+1.4,5.25,mon=[(x0+0.45,4.75,'h'),(x0+0.95,4.75,'h')],chair=(x0+0.7,5.6))
    P.shelves(14.42,7.15,15.2,7.62,n=2)
    # radiologist
    P.desk(23.85,5.0,24.45,6.8,mon=[(24.3,5.9,'v')],chair=(23.55,5.9))
    # UPS / mech
    for i in range(4): P.xbox(14.6+i*0.85,0.25,14.6+i*0.85+0.75,1.0)
    P.xbox(14.6,3.3,16.0,4.2); P.rect(16.4,3.3,17.6,4.2,fill=(0.94,0.94,0.94),width=0.35); P.circle(17.0,3.75,0.3,width=0.3)
    P.rect(18.2,3.3,19.2,4.2,fill=(0.94,0.94,0.94),width=0.35)
    # store
    P.shelves(21.2,4.05,24.45,4.5,n=6); P.shelves(24.0,2.35,24.45,3.9,n=3,vert=True)
    # staff WC
    P.line(22.9,B0,22.9,2.14,width=0.5); P.wc(24.4,0.62,'left'); P.wc(24.4,1.62,'left'); P.line(22.9,1.15,R,1.15,width=0.5)
    P.sink(22.55,0.45)
    # walls
    P.vw(3.0,B0,4.0,t=0.25,doors=[(1.6,2.8,'a',-1)],shield=True)
    P.vw(3.0,4.0,6.0,doors=[(4.55,5.45,'a',-1)],kind='glass')
    P.vw(3.0,6.0,10.4,t=0.25,doors=[(7.4,8.6,'a',-1)],shield=True)
    P.hw(4.0,'L',3.0,t=0.25,wins=[(0.9,2.1)],shield=True); P.hw(6.0,'L',3.0,t=0.25,wins=[(0.9,2.1)],shield=True)
    P.hw(10.4,'L',5.0,t=0.25,doors=[(3.45,4.65,'a',-1)],shield=True)
    P.vw(5.0,10.4,T,t=0.25,wins=[(11.0,12.1)],shield=True)
    P.vw(4.85,4.46,8.9,kind='frost'); P.hw(8.9,4.85,9.4,kind='frost')
    P.vw(9.4,8.9,T,doors=[(9.05,10.25,'a',-1,'double')])
    P.hw(10.4,5.0,14.3,doors=[(5.6,6.5,'a',1),(8.05,8.95,'a',1),(10.2,11.2,'a',1),(12.6,13.6,'a',1)])
    P.vw(7.6,10.4,T); P.hw(12.5,5.0,7.6,doors=[(6.2,7.0,'a',1)]); P.vw(11.85,10.4,T)
    P.vw(14.3,2.96,T,doors=[(8.25,9.35,'b',1)],kind='frost')
    P.hw(4.45,10.6,19.4,doors=[(11.05,11.85,'a',1),(13.0,13.8,'a',1)])
    P.vw(10.6,3.36,4.45); P.vw(12.4,3.36,4.45)
    P.hw(7.74,14.3,19.4,doors=[(15.4,16.3,'a',-1)]); P.hw(7.74,21.0,R)
    P.vw(19.4,B0,7.74,doors=[(1.4,2.8,'a',-1,'double')])
    P.vw(21.0,B0,7.74,doors=[(0.3,1.05,'a',1),(2.9,3.8,'a',1),(6.7,7.55,'b',1)])
    P.hw(2.2,21.0,R); P.hw(4.6,21.0,R)
    P.hw(9.5,14.3,22.4,doors=[(15.3,16.4,'a',1),(18.8,20.2,'a',1,'double')],kind='glass')
    P.vw(17.4,9.5,T); P.vw(22.4,11.63,T,doors=[(12.2,13.0,'a',1),(14.0,14.8,'a',1)]); P.hw(13.5,22.4,R)
    P.draw_walls(); draw_cols(P,cols,mask)
    # labels
    P.label(1.7,14.25,1,"اتاق MRI","MRI ROOM (RF SHIELDED)",A[1])
    P.label(6.85,11.25,2,"کنترل\nMRI","MRI CONTROL",A[2],size=6.2,ensize=3.8)
    P.label(6.3,13.55,3,"تجهیزات MRI","MRI TECHNICAL RM",A[3],size=6.4,ensize=3.9)
    P.label(0.9,9.35,4,"سی‌تی‌اسکن","CT SCAN (LEAD LINED)",A[4])
    P.label(-1.6,5.0,5,"اتاق کنترل\nCT و رادیولوژی","CT / X-RAY CONTROL",A[5],size=6.8)
    P.label(0.9,3.0,6,"رادیولوژی X-Ray","X-RAY (LEAD LINED)",A[6])
    P.label(3.93,5.6,7,"راهرو\nتصویربرداری","IMAGING\nCORRIDOR",None,size=5.6,ensize=3.9)
    P.label(8.5,12.2,8,"رختکن\nبیماران","PATIENT\nCHANGING",A[8],size=6.2,ensize=4.0)
    P.label(8.6,5.55,9,"پذیرش و سالن انتظار","RECEPTION & WAITING",A[9],size=8.6)
    P.label(10.5,11.95,10,"سونوگرافی ۱","SONOGRAPHY 1",A[10],size=6.4,ensize=3.9)
    P.label(12.95,11.95,11,"سونوگرافی ۲","SONOGRAPHY 2",A[11],size=6.4,ensize=3.9)
    P.fa(11.5,3.75,"WC بانوان",size=4.6); P.fa(13.45,3.4,"WC آقایان",size=4.6)
    P.circle(12.4,4.95,0.19,fill=WHITE,width=0.45); P.en(12.4,4.95,"12",size=5,bold=True)
    P.label(15.85,10.6,13,"تزریق و\nآماده‌سازی","INJECTION / PREP",A[13],size=6.8)
    P.label(18.85,11.55,14,"ریکاوری و تحت‌نظر","RECOVERY (3 BEDS)",A[14],size=7.0)
    P.label(21.35,11.55,15,"ایستگاه\nپرستاری","NURSE STATION",None,size=5.6,ensize=3.8)
    P.label(23.15,14.3,16,"کار تمیز","CLEAN UTILITY",A[16],size=5.6,ensize=3.8)
    P.label(23.15,12.5,17,"کار کثیف","DIRTY UTILITY",A[17],size=5.6,ensize=3.8)
    P.label(16.85,6.55,18,"اتاق گزارش‌نویسی","REPORTING ROOM",A[18],size=7.2)
    P.label(22.45,5.55,19,"اتاق\nرادیولوژیست","RADIOLOGIST",A[19],size=5.8,ensize=3.9)
    P.label(16.85,2.1,20,"اتاق UPS و تأسیسات","UPS & MECHANICAL ROOM",A[20],size=7.2)
    P.label(22.75,3.25,21,"انبار تجهیزات","EQUIPMENT STORE",A[21],size=5.8,ensize=3.9)
    P.label(22.15,1.55,22,"سرویس\nکارکنان","STAFF WC",A[22],size=5.0,ensize=3.6)
    P.label(18.0,8.62,23,"راهرو کارکنان","STAFF CORRIDOR",None,size=5.6,ensize=3.8)
    P.fa(23.45,9.9,"وید / نورگیر",size=4.8); P.en(23.45,9.55,"VOID",size=4.0)
    P.fa(7.5,3.75,"لابی آسانسور",size=5.6); P.en(7.5,3.42,"LIFT LOBBY",size=4.0)
    P.level(6.4,6.45,"-12.60")
    P.commit()
    # ---- side panel
    x0=1500; w=330
    y,_=schedule(P,x0,905,w,"جدول فضاها – مرکز تصویربرداری پزشکی","ROOM SCHEDULE - B-4 IMAGING CENTRE",B4_ROWS,areas=A)
    y=legend(P,x0,y+12,[('img',"اتاق‌های تصویربرداری","IMAGING ROOMS"),('ctl',"اتاق کنترل","CONTROL"),('pub',"پذیرش و انتظار","RECEPTION / WAITING"),
        ('med',"تزریق و ریکاوری","CLINICAL (PREP / RECOVERY)"),('adm',"گزارش و اداری","REPORTING / OFFICE"),('sup',"پشتیبانی و تأسیسات","SUPPORT / MEP"),
        ('wc',"سرویس و رختکن","WC / CHANGING"),('cir',"راهرو","CIRCULATION")],xr=w)
    P.sh.draw_rect(fitz.Rect(x0,y+2,x0+16,y+11)); P.sh.finish(fill=DARK,color=BLK,width=0.4)
    P.enpt(x0+21,y+9,"LEAD / RF SHIELDED WALL",size=5.0); P.fapt(x0+w,y+9.6,"دیوار با حفاظ سربی / RF",size=6.4,align='r',bold=False)
    y=glass_legend(P,x0,y+15)
    notes(P,x0,y+6,w,"یادداشت‌ها",
      ["چیدمان شماتیک است؛ ابعاد نهایی با مشخصات فنی دستگاه‌ها و ضوابط وزارت بهداشت کنترل شود.",
       "دیوار تیره: حفاظ سربی (X-Ray و CT) و قفس RF (MRI)؛ ضخامت توسط فیزیک بهداشت محاسبه شود.",
       "هسته آسانسور، پله، داکت و وید موجود بدون تغییر است؛ تیغه‌های قبلی حذف شده‌اند.",
       "لوله کوئنچ MRI، تهویه و سرمایش دستگاه‌ها در هماهنگی با تأسیسات مکانیکی و برق."],
      ["Schematic layout - verify with equipment vendor data and MoH standards.",
       "Dark walls: lead shielding (X-ray, CT) / RF cage (MRI) - by radiation physicist.",
       "Lift, stair, shaft and void unchanged; previous partitions removed."])
    P.fapt(1185,1531,"کاربری: مرکز تصویربرداری پزشکی",size=11,align='r')
    P.enpt(808,1530,"USE: MEDICAL IMAGING CENTRE",size=8,bold=True)
    P.commit()
    return P,A
if __name__=="__main__":
    doc=fitz.open(SRC); P,A=build_b4(doc)
    doc[0].get_pixmap(dpi=150,clip=fitz.Rect(520,950,1400,1440)).save("b4_out.png")
    doc[0].get_pixmap(dpi=110,clip=fitz.Rect(780,880,1880,1570)).save("b4_side.png")
