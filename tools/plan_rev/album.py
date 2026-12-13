"""Professional sales album (A4 landscape) for the sales team: cover, story, key numbers, building at a glance,
architecture, one spread per floor with interior renders + plan + areas, parking, finishes, area schedule, contact."""
import sys, json, io, os
sys.path.insert(0, "/tmp/claude-0/s/453254569960/scratchpad/b")
import pymupdf as fitz
from PIL import Image, ImageEnhance
from plan import Plan
SP = "/tmp/claude-0/s/453254569960/scratchpad"; R3 = SP + "/r3d"; RI = R3 + "/real/interior"; RF = R3 + "/real/frames"
SRC = "/home/user/Ali/Pardis_Faz2_Plans_Karbari_revG.pdf"; OUT = os.environ.get('OUT', "/home/user/Ali/Pardis_Faz2_Sales_Album.pdf")
AREAS = json.load(open(SP + "/areas.json")); UROWS = json.load(open(SP + "/unit_rows.json"))
W, H = 841.89, 595.28
NAVY = (0.075, 0.11, 0.19); GOLD = (0.74, 0.58, 0.33); IVORY = (0.975, 0.965, 0.94); SAND = (0.925, 0.900, 0.855)
INK = (0.14, 0.14, 0.16); GREY = (0.47, 0.47, 0.49); WHITE = (1, 1, 1); LINE = (0.80, 0.76, 0.70)
FAD = str.maketrans("0123456789.,", "۰۱۲۳۴۵۶۷۸۹٫٬")
fa = lambda s: str(s).translate(FAD)
def num(v, d=1): return fa(("{:,.%df}" % d).format(v))
PAGE = {"B4": 1, "B3": 2, "B2": 3, "B1": 4, "G": 5, "F1": 6, "F2": 7, "F3": 8, "F4": 9, "R": 10}
LEVEL = {"B4": "-12.60", "B3": "-8.60", "B2": "-5.70", "B1": "-1.80", "G": "+1.20", "F1": "+6.80", "F2": "+10.80", "F3": "+14.80", "F4": "+18.80", "R": "+22.80"}
SHORT = {"B4": "منفی ۴", "B3": "منفی ۳", "B2": "منفی ۲", "B1": "منفی ۱", "G": "همکف", "F1": "اول", "F2": "دوم", "F3": "سوم", "F4": "چهارم", "R": "بام"}
ORDER = ["B4", "B3", "B2", "B1", "G", "F1", "F2", "F3", "F4", "R"]
LS = "/usr/share/fonts/truetype/liberation/LiberationSans-%s.ttf"
EN = []
def enpt(px, py, txt, size=8, bold=False, color=GREY, align='l', track=0.0):
    f = fitz.Font(fontfile=LS % ("Bold" if bold else "Regular"))
    if track: txt = (" " * 0).join(txt)
    tl = f.text_length(txt, fontsize=size); x = px - (tl / 2 if align == 'c' else (tl if align == 'r' else 0))
    EN.append((x, py, txt, size, bold, color)); return tl
def flush(pg):
    for x, y, t, sz, b, c in EN:
        pg.insert_text((x, y), t, fontsize=sz, fontname="LSB" if b else "LSR", fontfile=LS % ("Bold" if b else "Regular"), color=c)
    EN.clear()
srcdoc = fitz.open(SRC); out = fitz.open(); NPG = [0]
def newpage(bg=IVORY):
    pg = out.new_page(width=W, height=H); pg.draw_rect(fitz.Rect(0, 0, W, H), color=None, fill=bg); NPG[0] += 1
    return pg, Plan(pg, 0, 0, 1, lambda y: 0)
def put(pg, r, path, focus=(0.5, 0.5), dpi=190, enh=1.03):
    if not os.path.exists(path): pg.draw_rect(r, color=None, fill=SAND); return
    im = Image.open(path).convert("RGB"); ar = r.width / r.height; iw, ih = im.size
    if iw / ih > ar: nw = int(ih * ar); x0 = int((iw - nw) * focus[0]); im = im.crop((x0, 0, x0 + nw, ih))
    else: nh = int(iw / ar); y0 = int((ih - nh) * focus[1]); im = im.crop((0, y0, iw, y0 + nh))
    tw = int(r.width / 72 * dpi)
    if tw < im.width: im = im.resize((tw, int(round(tw / ar))), Image.LANCZOS)
    if enh: im = ImageEnhance.Contrast(im).enhance(enh)
    b = io.BytesIO(); im.save(b, "JPEG", quality=87); pg.insert_image(r, stream=b.getvalue())
def rect(P, r, fill=None, color=None, width=0.6, op=1.0):
    P.sh.draw_rect(r); P.sh.finish(fill=fill, color=color, width=width, fill_opacity=op)
def line(P, a, b, color=GOLD, width=0.8):
    P.sh.draw_line(fitz.Point(*a), fitz.Point(*b)); P.sh.finish(color=color, width=width)
def grad(P, r, col, a0, a1, n=1024, axis='y'):
    """smooth colour-to-transparent ramp, inserted as an RGBA image (vector strips showed seams)"""
    a = [round(255 * (a0 + (a1 - a0) * k / (n - 1))) for k in range(n)]
    sz = (8, n) if axis == 'y' else (n, 8)
    alpha = Image.new('L', sz)
    alpha.putdata([a[yy] for yy in range(n) for _ in range(8)] if axis == 'y' else [a[xx] for _ in range(8) for xx in range(n)])
    im = Image.new('RGB', sz, tuple(int(round(c * 255)) for c in col)); im.putalpha(alpha)
    buf = io.BytesIO(); im.save(buf, 'PNG'); P.p.insert_image(r, stream=buf.getvalue(), keep_proportion=False)
def para(P, x, y, lines, size=10.5, lh=None, color=INK, bold=False, align='r'):
    lh = lh or size * 1.75
    for i, t in enumerate(lines): P.fapt(x, y + i * lh, t, size=size, color=color, bold=bold, align=align)
    return y + len(lines) * lh
def chrome(P, pg, sec_fa, sec_en, dark=False, en_left=True):
    """running header + footer"""
    c = WHITE if dark else GREY
    P.fapt(W - 28, 26, "ساختمان پزشکان پردیس  •  فاز ۲", size=8.5, color=GOLD if not dark else GOLD, bold=True)
    P.fapt(W - 28, 39, sec_fa, size=7.5, color=c, bold=False)
    if en_left:
        enpt(28, 26, "PARDIS PHYSICIANS BUILDING  ·  PHASE 2", 6.5, True, GOLD)
        enpt(28, 38, sec_en, 6, False, c)
        enpt(28, H - 16, "OMRAN BETON RAHIL Co.", 6, True, c)
    enpt(W - 28, H - 16, "%02d" % NPG[0], 7, True, GOLD, 'r')
    P.fapt(W - 50, H - 16, "شرکت عمران بتن راهیل", size=6.5, color=c, bold=False)
def ribbon(P, x1, y, cur, cw=22.5, ch=13):
    """floor indicator: 10 cells B4 ... R (right-to-left reading: roof at the left end), current floor in gold"""
    for i, k in enumerate(ORDER):
        x = x1 - (i + 1) * (cw + 2)
        on = k == cur; bs = k[0] == 'B'
        rect(P, fitz.Rect(x, y, x + cw, y + ch), fill=GOLD if on else (NAVY if not bs else (0.36, 0.40, 0.48)), op=1.0 if on else (0.85 if not bs else 0.55))
        P.fapt(x + cw / 2, y + ch + 10, SHORT[k], size=5.6, color=NAVY if on else GREY, bold=on, align='c')
    enpt(x1 - 10 * (cw + 2), y - 4, "LEVELS", 5.5, True, GREY)
def plan_into(pg, P, key, box, card=True):
    base = key[0] == 'B'
    clip = fitz.Rect(70, 80, 1352, 912) if base else fitz.Rect(80, 150, 1866, 1440)
    if card: rect(P, box, fill=WHITE, color=LINE, width=0.5)
    inner = fitz.Rect(box.x0 + 6, box.y0 + 6, box.x1 - 6, box.y1 - 6)
    sc = min(inner.width / clip.width, inner.height / clip.height)
    w, h = clip.width * sc, clip.height * sc
    tgt = fitz.Rect(inner.x0 + (inner.width - w) / 2, inner.y0 + (inner.height - h) / 2, inner.x0 + (inner.width + w) / 2, inner.y0 + (inner.height + h) / 2)
    return tgt, clip
def kpi(P, x1, y, big, small, en=None, w=118):
    P.fapt(x1, y, big, size=22, color=NAVY, bold=True)
    P.fapt(x1, y + 15, small, size=7.6, color=INK, bold=False)
    if en: enpt(x1, y + 26, en, 5.6, True, GREY, 'r')
FLR = {   # key: (title fa, title en, level label, copy lines, images [(path, focus)])
 "G": ("داروخانه و فروشگاه سلامت", "COMMERCIAL · PHARMACY & HEALTH STORE", "طبقه همکف",
       ["همکف تجاری با بَر مستقیم خیابان و ویترین شیشه‌ای تمام‌قد؛",
        "داروخانه و فروشگاه محصولات سلامت، درست در مسیر همهٔ",
        "مراجعه‌کنندگانِ تصویربرداری، آزمایشگاه و کلینیک‌ها.",
        "لابی آسانسور با سنگ، قاب برنزی و نورپردازی مخفی."],
       [(RI + "/G1_pharmacy.png", (0.5, 0.5)), (RI + "/G2_lift_lobby.png", (0.5, 0.5)), (RI + "/G4_to_street.png", (0.5, 0.5)), (RI + "/G3_shop.png", (0.5, 0.5))]),
 "F1": ("کلینیک دندانپزشکی تخصصی", "SPECIALIST DENTAL CLINIC", "طبقه اول",
       ["دو واحد مستقل (الف و ب) با پذیرش و انتظار جداگانه؛",
        "یونیت‌های ترمیمی، اندو، ارتودنسی، پروتز و زیبایی،",
        "جراحی دهان و ایمپلنت، رادیولوژی OPG / CBCT،",
        "دندانپزشکی کودکان و استریلیزاسیون مرکزی.",
        "نور طبیعی و تراس سبز رو به خیابان در اتاق‌های درمان."],
       [(RI + "/F1_1_reception.png", (0.5, 0.5)), (RI + "/F1_2_dental_suite.png", (0.5, 0.5))]),
 "F2": ("کلینیک زیبایی؛ پوست، لیزر، مژه", "BEAUTY CLINIC · SKIN, LASER & LASH", "طبقه دوم",
       ["واحد الف: پوست و لیزر – لیزر موهای زائد، بوتاکس و فیلر،",
        "جوان‌سازی پوست HIFU / RF و اتاق مشاوره پزشک.",
        "واحد ب: کاشت مژه، میکروبلیدینگ و تاتو ابرو،",
        "کاشت ناخن و لیفت مژه و ابرو.",
        "فضاهایی روشن و آرام با نمای سبز تراس."],
       [(RI + "/F2_1_reception.png", (0.5, 0.5)), (RI + "/F2_2_laser_room.png", (0.5, 0.5))]),
 "F3": ("جراحی محدود و کلینیک لاغری", "DAY-SURGERY & SLIMMING CLINIC", "طبقه سوم",
       ["واحد الف: جراحی محدود سرپایی با اتاق عمل،",
        "آماده‌سازی و اسکراب، ریکاوری دو تخته و مشاورهٔ جراح.",
        "واحد ب: کلینیک لاغری و تناسب اندام – آنالیز بدن و",
        "مشاورهٔ تغذیه، مزوتراپی و دستگاه‌های کویتیشن، کرایو و RF."],
       [(RI + "/F3_1_reception_B.png", (0.5, 0.5)), (RI + "/F3_2_operating_room.png", (0.5, 0.5))]),
 "F4": ("کلینیک کاشت مو و پوست", "HAIR TRANSPLANT & SKIN CLINIC", "طبقه چهارم",
       ["واحد الف: کلینیک کاشت مو با اتاق کاشت، PRP و مزوتراپی،",
        "مشاوره و طراحی خط رویش و اتاق آماده‌سازی و استراحت.",
        "واحد ب: کلینیک پوست – ویزیت متخصص، درموسکوپی،",
        "کرایوتراپی و لیزر و درمان‌های پوستی."],
       [(RI + "/F4_1_reception.png", (0.5, 0.5)), (RI + "/F4_2_hair_transplant.png", (0.5, 0.5))]),
 "R": ("روف‌گاردن و کافهٔ بام", "ROOF GARDEN & ROOF CAFÉ", "بام",
       ["کافه‌ای شیشه‌ای رو به باغ بام، پرگولای چوبی، باغچه‌ها",
        "و فضای نشیمن در هوای آزاد؛ امتیازی کم‌نظیر برای",
        "کادر درمان و مراجعان و فضایی برای استراحت میان نوبت‌ها.",
        "تأسیسات بام در محوطهٔ مجزا و پوشیده قرار گرفته است."],
       [(RI + "/R_2_roof_garden.png", (0.5, 0.5)), (RI + "/R_1_cafe.png", (0.5, 0.5)), (RF + "/C_roof/0040.png", (0.5, 0.5))]),
 "B1": ("آزمایشگاه تشخیص طبی", "MEDICAL DIAGNOSTIC LABORATORY", "طبقه منفی یک",
       ["ورودی اصلی مستقیم از هستهٔ آسانسور و پله؛ پذیرش و",
        "انتظار روشن، اتاق‌های نمونه‌گیری و بخش‌های آزمایش",
        "با دیوارهای شیشه‌ای. حیاط پشتی اختصاصی با ۳ جای پارک",
        "برای دسترسی سریع آمبولانس و نمونه‌ها."],
       [(RI + "/B1_1_reception.png", (0.5, 0.5)), (RI + "/B1_2_laboratory.png", (0.5, 0.5))]),
 "B4": ("مرکز تصویربرداری پزشکی", "MEDICAL IMAGING CENTRE · MRI / CT / X-RAY / US", "طبقه منفی چهار",
       ["بزرگ‌ترین طبقهٔ مفید ساختمان با ۴۲۸ متر مربع؛ فضای",
        "MRI، سی‌تی‌اسکن، رادیولوژی و سونوگرافی، اتاق گزارش‌نویسی،",
        "آماده‌سازی و ریکاوری، با پذیرش و انتظاری در تراز",
        "یک لابی هتل. دسترسی با دو آسانسور از همکف."],
       [(RI + "/B4_1_reception.png", (0.5, 0.5)), (RI + "/B4_2_waiting_lifts.png", (0.5, 0.5)), (RI + "/B4_3_mri.png", (0.5, 0.5))]),
}

# ================================================================== 1. cover
pg, P = newpage(NAVY)
HERO = R3 + "/real/hero_A_street.png"; HERO = HERO if os.path.exists(HERO) else RF + "/A_street/0148.png"
HERO2 = R3 + "/real/hero_B_crane.png"; HERO2 = HERO2 if os.path.exists(HERO2) else RF + "/B_crane/0030.png"
put(pg, fitz.Rect(0, 0, W, H), HERO, (0.5, 0.45), 200, 1.04)
grad(P, fitz.Rect(0, H * 0.40, W, H), NAVY, 0.0, 0.93)
grad(P, fitz.Rect(W * 0.45, 0, W, H), NAVY, 0.0, 0.35, axis='x')
P.fapt(W - 44, H - 168, "آلبوم فروش", size=11, color=GOLD, bold=True)
line(P, (W - 44, H - 158), (W - 140, H - 158), GOLD, 1.2)
P.fapt(W - 44, H - 118, "ساختمان پزشکان پردیس", size=38, color=WHITE, bold=True)
P.fapt(W - 44, H - 88, "فاز ۲  —  مرکز جامع خدمات پزشکی و درمانی", size=15, color=WHITE, bold=False)
P.fapt(W - 44, H - 62, "تصویربرداری  •  آزمایشگاه  •  داروخانه  •  کلینیک‌های تخصصی  •  روف‌گاردن", size=9.5, color=GOLD, bold=False)
enpt(44, H - 74, "PARDIS PHYSICIANS BUILDING", 15, True, WHITE)
enpt(44, H - 58, "PHASE 2  ·  SALES BROCHURE", 8.5, True, GOLD)
line(P, (44, H - 40), (W - 44, H - 40), (1, 1, 1), 0.3)
P.fapt(W - 44, H - 22, "شرکت عمران بتن راهیل", size=8.5, color=WHITE, bold=True)
enpt(44, H - 22, "OMRAN BETON RAHIL Co.", 7, True, WHITE)
P.commit(); flush(pg)

# ================================================================== 2. story + key numbers
pg, P = newpage()
put(pg, fitz.Rect(0, 0, 360, H), RF + "/A_street/0060.png", (0.60, 0.5))
grad(P, fitz.Rect(250, 0, 360, H), IVORY, 0.0, 1.0, axis='x')
chrome(P, pg, "معرفی پروژه", "THE PROJECT", en_left=False)
x1 = W - 44
P.fapt(x1, 92, "یک نشانی؛ همهٔ خدمات سلامت", size=24, color=NAVY, bold=True)
enpt(x1, 108, "ONE ADDRESS FOR EVERY HEALTH SERVICE", 7, True, GOLD, 'r')
line(P, (x1, 118), (x1 - 60, 118), GOLD, 1.2)
para(P, x1, 142, ["ساختمان پزشکان پردیس – فاز ۲ با یک ایده طراحی شده است: بیمار",
                  "تصویربرداری و آزمایش، ویزیت و درمان، و داروخانه را زیر یک سقف",
                  "و تنها با چند طبقه جابه‌جایی پیدا کند. همین زنجیرهٔ کامل، برای هر",
                  "واحد جریان دائمی مراجعه‌کننده می‌سازد؛ بیمارِ آزمایشگاه و تصویربرداری،",
                  "مراجع داروخانهٔ همکف و کلینیک‌های طبقات بالاست."], 10.2, 18)
# key numbers 3 x 2
K = [("۱۰", "تراز؛ ۴ زیرزمین، همکف، ۴ طبقه و بام", "LEVELS"),
     (num(3509.7), "متر مربع زیربنای ناخالص", "GROSS FLOOR AREA m2"),
     (num(2376.3), "متر مربع مساحت مفید", "NET USABLE AREA m2"),
     ("۲", "آسانسور + پلکان با جعبهٔ شیشه‌ای ضدحریق", "PASSENGER LIFTS"),
     ("۱۹", "جای پارک؛ ۱۶ در زیرزمین + ۳ در حیاط", "PARKING SPACES"),
     ("۸", "واحد کلینیکی در ۴ طبقه", "CLINIC UNITS")]
for i, (b, s, e) in enumerate(K):
    cx = x1 - (i % 3) * 150; cy = 272 + (i // 3) * 72
    line(P, (cx, cy - 26), (cx - 128, cy - 26), LINE, 0.6)
    kpi(P, cx, cy, b, s, e)
P.fapt(x1, 428, "چرا پردیس؟", size=13, color=NAVY, bold=True)
B = ["هم‌افزایی خدمات: تصویربرداری، آزمایشگاه، داروخانه و کلینیک‌ها در یک ساختمان",
     "پلان منعطف: هر طبقهٔ کلینیکی قابل بهره‌برداری به‌صورت دو واحد مستقل یا یک واحد",
     "دسترسی آسان: ورودی از خیابان، دو آسانسور و پارکینگ در زیرزمین و حیاط",
     "کیفیت معماری: نمای سنگ و شیشه با فلاورباکس و تراس سبز در طبقات",
     "رفاه: روف‌گاردن و کافهٔ بام برای کادر درمان و مراجعان"]
for i, t in enumerate(B):
    y = 452 + i * 20; P.sh.draw_circle(fitz.Point(x1 - 3, y - 3.5), 2.2); P.sh.finish(fill=GOLD, color=None)
    P.fapt(x1 - 12, y, t, size=9.2, color=INK, bold=False)
P.commit(); flush(pg)

# ================================================================== 3. building at a glance
pg, P = newpage()
put(pg, fitz.Rect(0, 0, 400, H), RF + "/E_orbit/0030.png", (0.47, 0.5))
chrome(P, pg, "ساختمان در یک نگاه", "BUILDING AT A GLANCE", en_left=False)
x1 = W - 40
P.fapt(x1, 82, "ساختمان در یک نگاه", size=22, color=NAVY, bold=True)
enpt(x1, 97, "TEN LEVELS · ONE COMPLETE MEDICAL HUB", 7, True, GOLD, 'r')
USE = {"R": ("روف‌گاردن و کافهٔ بام", "Roof garden & café"), "F4": ("کلینیک کاشت مو و پوست", "Hair transplant & skin"),
       "F3": ("جراحی محدود و کلینیک لاغری", "Day-surgery & slimming"), "F2": ("کلینیک زیبایی؛ پوست، لیزر، مژه", "Beauty: skin, laser, lash"),
       "F1": ("کلینیک دندانپزشکی تخصصی", "Specialist dental"), "G": ("داروخانه و فروشگاه سلامت", "Pharmacy & health store"),
       "B1": ("آزمایشگاه تشخیص طبی + حیاط", "Diagnostic laboratory + yard"), "B2": ("پارکینگ + موتورخانهٔ آتش‌نشانی", "Parking + pump room"),
       "B3": ("پارکینگ + گازهای طبی و انبار", "Parking + medical gas / store"), "B4": ("مرکز تصویربرداری پزشکی", "Medical imaging centre")}
y0 = 116; rh = 41
rect(P, fitz.Rect(422, y0, x1, y0 + 18), fill=NAVY)
P.fapt(x1 - 8, y0 + 12.5, "طبقه", size=8, color=WHITE); P.fapt(x1 - 92, y0 + 12.5, "کاربری", size=8, color=WHITE)
P.fapt(530, y0 + 12.5, "مفید م²", size=8, color=WHITE, align='c'); P.fapt(470, y0 + 12.5, "ناخالص م²", size=8, color=WHITE, align='c')
for i, k in enumerate(reversed(ORDER)):
    y = y0 + 18 + i * rh; a = AREAS[k]
    if i % 2 == 0: rect(P, fitz.Rect(422, y, x1, y + rh), fill=SAND, op=0.7)
    if k == 'G': line(P, (422, y + rh), (x1, y + rh), (0.55, 0.35, 0.15), 1.6)
    P.fapt(x1 - 8, y + 18, SHORT[k], size=10.5, color=NAVY, bold=True)
    enpt(x1 - 8, y + 31, LEVEL[k], 6.5, True, GOLD, 'r')
    P.fapt(x1 - 92, y + 18, USE[k][0], size=10, color=INK, bold=True)
    enpt(x1 - 92, y + 31, USE[k][1].upper(), 6, False, GREY, 'r')
    P.fapt(470, y + 22, num(a['gross']), size=9.5, color=INK, bold=False, align='c')
    P.fapt(530, y + 22, num(a['net']) if not a['excl'] else ("%s پارک" % fa(a['parking'])), size=9.5, color=NAVY if not a['excl'] else GREY, bold=not a['excl'], align='c')
yb = y0 + 18 + 10 * rh + 16
P.fapt(x1, yb, "جمع: زیربنای ناخالص %s م²  •  مساحت مفید %s م²  (پارکینگ‌های منفی ۲ و ۳ در مفید منظور نشده‌اند)" % (num(3509.7), num(2376.3)), size=8, color=GREY, bold=False)
P.commit(); flush(pg)

# ================================================================== 3b. who is it for + purchase options
pg, P = newpage()
chrome(P, pg, "مخاطبان و گزینه‌های خرید", "WHO IS IT FOR")
x1 = W - 28
P.fapt(x1, 84, "هر طبقه، برای یک تخصص", size=22, color=NAVY, bold=True)
enpt(x1, 99, "EVERY FLOOR IS PLANNED FOR A SPECIALTY  ·  WHO IS IT FOR", 7, True, GOLD, 'r')
line(P, (x1, 109), (x1 - 60, 109), GOLD, 1.2)
WHO = [("منفی ۴", "مراکز تصویربرداری و رادیولوژی", ["بزرگ‌ترین طبقهٔ مفید (۴۲۸ م²)", "فضای MRI، CT، رادیولوژی و سونو"], "B4"),
       ("منفی ۱", "آزمایشگاه‌های تشخیص طبی", ["ورودی مستقیم از هستهٔ آسانسور", "حیاط اختصاصی با ۳ جای پارک"], "B1"),
       ("همکف", "داروخانه و فروشگاه سلامت", ["بَر خیابان و ویترین تمام‌شیشه", "در مسیر همهٔ مراجعان ساختمان"], "G"),
       ("اول", "دندانپزشکان و کلینیک‌های دندان", ["دو واحد مستقل در طبقه", "رادیولوژی OPG/CBCT و استریل"], "F1"),
       ("دوم", "کلینیک‌های زیبایی، پوست و لیزر", ["اتاق‌های روشن رو به تراس سبز", "واحد مژه و ابرو در جبههٔ پشت"], "F2"),
       ("سوم", "جراحی محدود و کلینیک لاغری", ["اتاق عمل سرپایی و ریکاوری", "واحد تناسب اندام مستقل"], "F3"),
       ("چهارم", "کاشت مو و متخصصان پوست", ["اتاق کاشت، PRP و مشاوره", "واحد پوست و لیزر مستقل"], "F4"),
       ("بام", "بهره‌بردار کافه و فضای رفاهی", ["کافهٔ شیشه‌ای و روف‌گاردن", "پرگولا و نشیمن در فضای باز"], "R")]
cw = (W - 56 - 3 * 10) / 4; chh = 150
for i, (fl, who, why, kk) in enumerate(WHO):
    c = i % 4; r = i // 4
    xr = W - 28 - c * (cw + 10); xl = xr - cw; yt = 126 + r * (chh + 12)
    rect(P, fitz.Rect(xl, yt, xr, yt + chh), fill=WHITE, color=LINE, width=0.5)
    rect(P, fitz.Rect(xl, yt, xr, yt + 4), fill=GOLD)
    P.fapt(xr - 12, yt + 26, "طبقه " + fl if fl not in ("همکف", "بام") else fl, size=8.5, color=GOLD, bold=True)
    enpt(xl + 12, yt + 25, LEVEL[kk], 7, True, GREY)
    P.fapt(xr - 12, yt + 52, who, size=11 if len(who) < 30 else 10, color=NAVY, bold=True)
    line(P, (xr - 12, yt + 64), (xr - 40, yt + 64), GOLD, 0.8)
    for j, t in enumerate(why):
        y = yt + 86 + j * 19; P.sh.draw_circle(fitz.Point(xr - 14, y - 3.2), 1.8); P.sh.finish(fill=GOLD, color=None)
        P.fapt(xr - 21, y, t, size=8.8, color=INK, bold=False)
    a = AREAS[kk]; P.fapt(xr - 12, yt + chh - 12, "مفید " + num(a['net']) + " م²", size=8, color=GREY, bold=False)
yb = 126 + 2 * (chh + 12) + 4
rect(P, fitz.Rect(28, yb, W - 28, yb + 78), fill=NAVY)
P.fapt(W - 46, yb + 28, "گزینه‌های خرید", size=13, color=GOLD, bold=True)
P.fapt(W - 46, yb + 50, "طبقات کلینیکی (اول تا چهارم): خرید یک واحد مستقل (الف یا ب) یا یک طبقهٔ کامل؛ واحدهای هر طبقه قابل ادغام‌اند.", size=9.2, color=WHITE, bold=False)
P.fapt(W - 46, yb + 68, "طبقات منفی ۴، منفی ۱، همکف و بام: مناسب واگذاری یک‌جا به بهره‌بردار تخصصی.  شرایط فروش و قیمت‌ها: از دفتر فروش استعلام شود.", size=9.2, color=WHITE, bold=False)
P.commit(); flush(pg)

# ================================================================== 4. architecture
pg, P = newpage()
put(pg, fitz.Rect(28, 52, 520, 330), HERO2, (0.5, 0.45))
put(pg, fitz.Rect(28, 338, 272, 543), RF + "/A_street/0060.png", (0.62, 0.5))
put(pg, fitz.Rect(280, 338, 520, 543), RF + "/C_roof/0040.png", (0.5, 0.5))
chrome(P, pg, "معماری و نما", "ARCHITECTURE & FACADE")
x1 = W - 40
P.fapt(x1, 92, "معماری‌ای که دیده می‌شود", size=22, color=NAVY, bold=True)
enpt(x1, 107, "A LANDMARK FACADE ON THE STREET", 7, True, GOLD, 'r')
line(P, (x1, 117), (x1 - 60, 117), GOLD, 1.2)
para(P, x1, 142, ["نمای سنگ روشن و قاب‌های تیره با شیشه‌های تمام‌قد،",
                  "فلاورباکس‌ها و تراس‌های سبز در هر طبقه، و ورودی",
                  "تجاری همکف با ویترین رو به خیابان؛ هویتی آرام،",
                  "معتبر و درمانی که از دور شناخته می‌شود."], 10.2, 18)
SP_ = [("نما", "سنگ روشن، قاب تیره و شیشه‌های تمام‌قد"), ("سبزینگی", "فلاورباکس و تراس سبز در جبههٔ خیابان و پشت"),
       ("هسته", "دو آسانسور و پلکان با جعبهٔ شیشه‌ای ضدحریق"), ("بام", "روف‌گاردن، کافه، پرگولا و تأسیسات پوشیده"),
       ("دسترسی", "ورودی تجاری از خیابان، ورودی هسته از شمال"), ("زیرزمین", "۱۶ جای پارک با رمپ، به‌علاوهٔ ۳ جای پارک در حیاط")]
for i, (a, b) in enumerate(SP_):
    y = 245 + i * 38
    line(P, (x1, y - 16), (x1 - 250, y - 16), LINE, 0.5)
    P.fapt(x1, y, a, size=9.5, color=GOLD, bold=True); P.fapt(x1 - 62, y, b, size=9.2, color=INK, bold=False)
P.fapt(x1, 520, "تصاویر سه‌بعدی بر اساس نقشه‌های معماری؛ جهت معرفی طرح.", size=7.2, color=GREY, bold=False)
P.commit(); flush(pg)

# ================================================================== floor pages
SPACES = {"B1": ["میکروبیولوژی و مولکولی", "بیوشیمی و هورمون", "هماتولوژی", "آزمایشگاه باز و آماده‌سازی نمونه",
                 "اتاق سرد و فریزرها", "انبار کیت و معرف", "نمونه‌گیری خون", "نمونه‌گیری کودکان و بانوان",
                 "پذیرش، انتظار و جوابدهی", "اتاق مسئول فنی", "سرویس بانوان و آقایان", "استراحت و رختکن کارکنان"]}
def floor_page(k):
    t_fa, t_en, lvl, copy, imgs = FLR[k]
    pg, P = newpage()
    L = fitz.Rect(28, 52, 548, 543)
    if len(imgs) >= 4:
        put(pg, fitz.Rect(28, 52, 548, 334), *imgs[0]); w3 = (520 - 16) / 3
        for j in range(3): put(pg, fitz.Rect(28 + j * (w3 + 8), 342, 28 + j * (w3 + 8) + w3, 342 + w3 * 0.75 + 10), *imgs[1 + j])
        ptg = None
    elif len(imgs) == 3:
        put(pg, fitz.Rect(28, 52, 548, 334), *imgs[0])
        put(pg, fitz.Rect(28, 342, 284, 543), *imgs[1]); put(pg, fitz.Rect(292, 342, 548, 543), *imgs[2]); ptg = None
    else:
        put(pg, fitz.Rect(28, 52, 548, 334), *imgs[0]); put(pg, fitz.Rect(28, 342, 296, 543), *imgs[1])
        ptg = fitz.Rect(304, 342, 548, 543)
    chrome(P, pg, lvl + "  •  " + t_fa, t_en)
    x1 = W - 36
    ribbon(P, x1, 56, k)
    P.fapt(x1, 106, lvl + "   |   تراز " + fa(LEVEL[k].replace('+', '+')), size=9, color=GOLD, bold=True)
    P.fapt(x1, 134, t_fa, size=19 if len(t_fa) < 26 else 16, color=NAVY, bold=True)
    enpt(x1, 149, t_en, 6.3, True, GREY, 'r')
    line(P, (x1, 158), (x1 - 50, 158), GOLD, 1.2)
    y = para(P, x1, 180, copy, 9.6, 16.5)
    a = AREAS[k]; y = max(y + 8, 270)
    line(P, (x1, y - 2), (x1 - 252, y - 2), LINE, 0.5)
    kpi(P, x1, y + 24, num(a['gross']), "متر مربع ناخالص", "GROSS m2"); kpi(P, x1 - 130, y + 24, num(a['net']), "متر مربع مفید", "NET m2")
    y += 58
    if k in SPACES:
        sp = SPACES[k]; half = (len(sp) + 1) // 2
        line(P, (x1, y), (x1 - 252, y), LINE, 0.5)
        P.fapt(x1, y + 18, "فضاهای این طبقه", size=9, color=GOLD, bold=True); enpt(x1 - 252, y + 17, "SPACES ON THIS LEVEL", 5.6, True, GREY, 'l')
        for i, t in enumerate(sp):
            cx = x1 if i < half else x1 - 128; yy = y + 38 + (i % half) * 16
            rect(P, fitz.Rect(cx - 3, yy - 5.5, cx, yy - 2.5), fill=GOLD)
            P.fapt(cx - 7, yy, t, size=8.2, color=INK, bold=False)
        y += 38 + half * 16
        P.fapt(x1, y + 2, "مطابق جدول فضاهای نقشهٔ کاربری همین طبقه.", size=6.8, color=GREY, bold=False)
    pn = {"F1": "3", "F2": "4", "F3": "5", "F4": "6"}.get(k)
    if pn:
        r_ = UROWS[pn]; A = sum(q[2] for q in r_[0:7]); Bv = sum(q[2] for q in r_[7:14]); Cm = r_[14][2]
        rows = [("واحد الف (جبههٔ خیابان) – فضاهای داخلی", A), ("واحد ب (جبههٔ پشت) – فضاهای داخلی", Bv),
                ("هال آسانسور و راهروی مشاع", Cm), ("تراس جلو + لبهٔ سبز پشت", 15.2 + 5.3)]
        line(P, (x1, y), (x1 - 252, y), LINE, 0.5)
        for i, (t, v) in enumerate(rows):
            yy = y + 17 + i * 17
            P.fapt(x1, yy, t, size=8.6, color=INK, bold=i < 2); P.fapt(x1 - 252, yy, num(v) + " م²", size=8.6, color=NAVY, bold=True, align='l')
        y += 17 * 4 + 8
        P.fapt(x1, y + 4, "مساحت مفید شامل تیغه‌ها و تراس‌هاست؛ واحدها قابل ادغام‌اند.", size=6.8, color=GREY, bold=False)
        y += 10
    pr = ptg or fitz.Rect(x1 - 252, max(y + 8, 336), x1, 543)
    tgt, clip = plan_into(pg, P, k, pr)
    P.commit(); pg.show_pdf_page(tgt, srcdoc, PAGE[k], clip=clip)
    P2 = Plan(pg, 0, 0, 1, lambda y: 0)
    P2.fapt(pr.x1 - 8, pr.y0 + 16, "پلان " + SHORT[k], size=7.5, color=NAVY, bold=True)
    P2.commit(); flush(pg)
for k in ("G", "F1", "F2", "F3", "F4", "R", "B1", "B4"): floor_page(k)

# ================================================================== parking & access
pg, P = newpage()
put(pg, fitz.Rect(28, 52, 548, 300), RF + "/D_B2/0030.png", (0.5, 0.5))
P.commit()
for j, kk in enumerate(("B2", "B3")):
    r = fitz.Rect(28 + j * 264, 308, 284 + j * 264, 543); P = Plan(pg, 0, 0, 1, lambda y: 0)
    tgt, clip = plan_into(pg, P, kk, r); P.fapt(r.x1 - 8, r.y0 + 16, "پلان " + SHORT[kk], size=7.5, color=NAVY, bold=True); P.commit()
    pg.show_pdf_page(tgt, srcdoc, PAGE[kk], clip=clip)
P = Plan(pg, 0, 0, 1, lambda y: 0)
chrome(P, pg, "پارکینگ و دسترسی", "PARKING & ACCESS")
x1 = W - 36; ribbon(P, x1, 56, None)
P.fapt(x1, 112, "پارکینگ و دسترسی", size=20, color=NAVY, bold=True)
enpt(x1, 127, "PARKING · LIFTS · SERVICES", 6.5, True, GREY, 'r'); line(P, (x1, 136), (x1 - 50, 136), GOLD, 1.2)
para(P, x1, 160, ["دو طبقهٔ پارکینگ در منفی ۲ و منفی ۳، هر کدام ۸ جای پارک،",
                  "با رمپ اختصاصی؛ به‌علاوهٔ ۳ جای پارک در حیاط پشتی منفی ۱.",
                  "موتورخانهٔ پمپ آتش‌نشانی و آب در منفی ۲ و اتاق گازهای",
                  "طبی و انبار در منفی ۳ پشتیبان کلینیک‌ها و تصویربرداری‌اند.",
                  "دو آسانسور و پلکان، همهٔ طبقات را به هم وصل می‌کنند."], 9.6, 16.5)
for i, (b, s, e) in enumerate([("۸", "جای پارک – منفی ۲", "B-2"), ("۸", "جای پارک – منفی ۳", "B-3"), ("۳", "جای پارک – حیاط منفی ۱", "B-1 YARD")]):
    kpi(P, x1 - i * 86, 300, b, s, e)
P.commit(); flush(pg)

# ================================================================== finishes
pg, P = newpage()
FIN = [(RI + "/B4_1_reception.png", (0.62, 0.55), "سنگ مرمر در کف لابی‌ها و پذیرش‌ها", "MARBLE FLOORS IN LOBBIES"),
       (RI + "/G2_lift_lobby.png", (0.5, 0.5), "قاب برنزی و درب استیل آسانسورها", "BRONZE-FRAMED LIFT PORTALS"),
       (RI + "/F1_1_reception.png", (0.35, 0.4), "دیوارپوش چوبی و نور مخفی سقف", "TIMBER SLATS & COVE LIGHTING"),
       (RF + "/B_crane/0080.png", (0.3, 0.5), "فلاورباکس و تراس سبز در نما", "PLANTED TERRACES"),
       (RI + "/R_2_roof_garden.png", (0.5, 0.5), "پرگولا و روف‌گاردن", "PERGOLA & ROOF GARDEN"),
       (RI + "/B1_2_laboratory.png", (0.5, 0.5), "پارتیشن‌های شیشه‌ای و نور یکنواخت", "GLASS PARTITIONS")]
cw, chh = (W - 56 - 16) / 3, 190
for i, (p_, f_, a, e) in enumerate(FIN):
    c = 2 - (i % 3); r = i // 3
    rr = fitz.Rect(28 + c * (cw + 8), 92 + r * (chh + 46), 28 + c * (cw + 8) + cw, 92 + r * (chh + 46) + chh); put(pg, rr, p_, f_)
P = Plan(pg, 0, 0, 1, lambda y: 0)
chrome(P, pg, "کیفیت و متریال", "FINISHES & QUALITY")
P.fapt(W - 28, 78, "کیفیتی که حس می‌شود", size=18, color=NAVY, bold=True)
for i, (p_, f_, a, e) in enumerate(FIN):
    c = 2 - (i % 3); r = i // 3; x0 = 28 + c * (cw + 8); yb = 92 + r * (chh + 46) + chh
    P.fapt(x0 + cw, yb + 16, a, size=9.2, color=INK, bold=True); enpt(x0 + cw, yb + 27, e, 5.8, True, GREY, 'r')
P.fapt(W - 28, H - 32, "متریال، مبلمان و تجهیزات نمایش‌داده‌شده پیشنهادی و برای معرفی فضاست و در اجرا قابل تغییر است.", size=7, color=GREY, bold=False)
P.commit(); flush(pg)

# ================================================================== area schedule
pg, P = newpage()
chrome(P, pg, "جدول مساحت‌ها", "AREA SCHEDULE")
x1 = W - 40; x0 = 40
P.fapt(x1, 82, "جدول مساحت‌ها", size=20, color=NAVY, bold=True)
enpt(x1, 96, "AREAS PER ARCHITECTURAL DRAWINGS REV G  ·  m2", 6.5, True, GOLD, 'r')
cols = [(x1 - 8, "طبقه", 'r'), (x1 - 80, "تراز", 'r'), (x1 - 150, "کاربری", 'r'), (420, "ناخالص (م²)", 'c'), (330, "مفید (م²)", 'c'), (240, "واحد الف", 'c'), (150, "واحد ب", 'c'), (70, "پارکینگ", 'c')]
y0 = 112; rect(P, fitz.Rect(x0, y0, x1, y0 + 22), fill=NAVY)
for x, t, al in cols: P.fapt(x, y0 + 15, t, size=8.5, color=WHITE, align=al)
for i, k in enumerate(reversed(ORDER)):
    y = y0 + 22 + i * 26; a = AREAS[k]
    if i % 2 == 0: rect(P, fitz.Rect(x0, y, x1, y + 26), fill=SAND, op=0.75)
    pn = {"F1": "3", "F2": "4", "F3": "5", "F4": "6"}.get(k)
    P.fapt(x1 - 8, y + 17, SHORT[k], size=9.5, color=NAVY, bold=True)
    P.fapt(x1 - 80, y + 17, fa(LEVEL[k]), size=8.5, color=GREY, bold=False)
    P.fapt(x1 - 150, y + 17, USE[k][0], size=9, color=INK, bold=False)
    P.fapt(420, y + 17, num(a['gross']), size=9.2, color=INK, bold=False, align='c')
    P.fapt(330, y + 17, num(a['net']) if not a['excl'] else "—", size=9.2, color=NAVY, bold=True, align='c')
    if pn:
        r_ = UROWS[pn]; P.fapt(240, y + 17, num(sum(q[2] for q in r_[0:7])), size=8.8, color=INK, bold=False, align='c'); P.fapt(150, y + 17, num(sum(q[2] for q in r_[7:14])), size=8.8, color=INK, bold=False, align='c')
    else: P.fapt(240, y + 17, "—", size=8.8, color=GREY, bold=False, align='c'); P.fapt(150, y + 17, "—", size=8.8, color=GREY, bold=False, align='c')
    P.fapt(70, y + 17, fa(a['parking']) if a['parking'] else "—", size=8.8, color=INK, bold=False, align='c')
y = y0 + 22 + 10 * 26
rect(P, fitz.Rect(x0, y, x1, y + 26), fill=GOLD, op=0.9)
P.fapt(x1 - 8, y + 17, "جمع کل ساختمان", size=10, color=WHITE, bold=True)
P.fapt(420, y + 17, num(3509.7), size=10, color=WHITE, bold=True, align='c'); P.fapt(330, y + 17, num(2376.3), size=10, color=WHITE, bold=True, align='c')
P.fapt(70, y + 17, "۱۹", size=10, color=WHITE, bold=True, align='c')
notes = ["مساحت مفید = زیربنای ناخالص منهای جعبهٔ پله و آسانسور؛ هال آسانسور و راهروی مشاع در مفید منظور شده است.",
         "پارکینگ‌های منفی ۲ و منفی ۳ در مساحت مفید منظور نشده‌اند. «واحد الف/ب» = جمع فضاهای داخلی هر واحد (بدون تیغه و تراس).",
         "مساحت‌ها بر اساس نقشه‌های معماری ویرایش G است و مساحت قطعی پس از اجرا و صورت‌مجلس تفکیکی تعیین می‌شود."]
for i, t in enumerate(notes): P.fapt(x1, y + 50 + i * 15, t, size=7.6, color=GREY, bold=False)
P.commit(); flush(pg)

# ================================================================== contact
pg, P = newpage(NAVY)
put(pg, fitz.Rect(0, 0, W, H), RI + "/R_2_roof_garden.png", (0.5, 0.5), 160)
rect(P, fitz.Rect(0, 0, W, H), fill=NAVY, op=0.80)
P.fapt(W / 2, 150, "برای بازدید از پروژه و دریافت اطلاعات فروش", size=22, color=WHITE, bold=True, align='c')
enpt(W / 2, 170, "VISITS & SALES ENQUIRIES", 8, True, GOLD, 'c')
line(P, (W / 2 - 30, 182), (W / 2 + 30, 182), GOLD, 1.2)
F_ = [("دفتر فروش", "SALES OFFICE"), ("تلفن", "TELEPHONE"), ("نشانی پروژه", "PROJECT ADDRESS"), ("ساعات بازدید", "VISITING HOURS")]
for i, (a, e) in enumerate(F_):
    y = 232 + i * 44
    P.fapt(W / 2 + 180, y, a, size=11, color=GOLD, bold=True); enpt(W / 2 + 180, y + 12, e, 6, True, (0.75, 0.75, 0.78), 'r')
    P.sh.draw_line(fitz.Point(W / 2 - 200, y + 2), fitz.Point(W / 2 + 90, y + 2)); P.sh.finish(color=(0.75, 0.72, 0.65), width=0.5, dashes="[2 3] 0")
P.fapt(W / 2, 445, "شرکت عمران بتن راهیل", size=16, color=WHITE, bold=True, align='c')
enpt(W / 2, 462, "OMRAN BETON RAHIL Co.", 8, True, GOLD, 'c')
P.fapt(W / 2, H - 46, "تصاویر این آلبوم سه‌بعدی و رایانه‌ای و برای معرفی طرح است؛ کاربری‌ها، متریال و مبلمان پیشنهادی است.", size=7.2, color=(0.78, 0.78, 0.80), bold=False, align='c')
P.fapt(W / 2, H - 32, "مساحت‌ها طبق نقشه‌های ویرایش G؛ اطلاعات قطعی در قرارداد فروش درج می‌شود.", size=7.2, color=(0.78, 0.78, 0.80), bold=False, align='c')
P.commit(); flush(pg)

out.set_metadata({"title": "Pardis Physicians Building - Phase 2 | Sales Album", "author": "OMRAN BETON RAHIL Co.", "subject": "Sales album: renders, floor plans and areas (rev G)", "creator": "", "producer": ""})
out.save(OUT, garbage=4, deflate=True, deflate_images=True)
print("saved", OUT, out.page_count, "pages", round(os.path.getsize(OUT) / 1e6, 1), "MB")
