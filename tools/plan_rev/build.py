import sys, pymupdf as fitz
from common import SRC
from b4 import build_b4
from b1 import build_b1
from floors import build_floors, build_ground
from reve import *
import revf
out=sys.argv[1]; hero=sys.argv[2] if len(sys.argv)>2 else None
doc=fitz.open(SRC)
_,A4=build_b4(doc); _,A1=build_b1(doc); build_ground(doc); build_floors(doc)
# ---- rev E
B2=[(3.35,2.65),(-0.17,6.12),(-0.18,8.61),(0.07,11.13),(0.30,13.60),(22.16,5.95),(22.17,3.73),(22.17,1.53)]
B3=[(22.17,5.96),(22.16,3.62),(22.18,1.41),(3.33,2.42),(-0.18,5.99),(-0.19,8.48),(0.06,11.00),(0.30,13.47)]
build_parking(doc,1,1413.0,2,4,B2); build_parking(doc,0,648.0,3,12,B3); build_b1_rear(doc)
print("B-4 stair glass",glassify(doc,0,X5B,1413.0,S100,[(9.38,2.70,14.2,3.1,'fire')]))
print("B-1 stair glass",glassify(doc,1,X5B,648.0,S100,[(9.38,2.70,14.2,3.1,'fire')]))
company(doc)
# ---- rev F
revf.build_ground_f(doc)
for pn in (3,4,5,6): revf.build_floor_f(doc,pn)
revf.build_roof(doc)
revf.basement_areas(A4,A1)
revf.north(doc)
revf.area_tables(doc)
revf.debrand(doc)
import bsplit
bsplit.split_basements(doc)
revf.cover(doc,hero,tpl=5)
bsplit.renumber(doc)
doc.save(out,garbage=4,deflate=True,deflate_images=True,deflate_fonts=True,use_objstms=1)
import json
json.dump({k:dict(gross=round(v['gross'],1),net=round(v['net'],1),excl=bool(v.get('excl',False)),parking=v['parking']) for k,v in revf.AREAS.items()},
          open('/tmp/claude-0/s/453254569960/scratchpad/areas.json','w'),ensure_ascii=False,indent=1)
print("saved",out,doc.page_count)
