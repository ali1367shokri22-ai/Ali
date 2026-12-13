"""Sales booklet (A3 landscape): cover + one page per floor with enlarged plan, floor-location section key, areas, 3D view."""
import sys, json, io
sys.path.insert(0, "/tmp/claude-0/s/453254569960/scratchpad/b")
import pymupdf as fitz
from PIL import Image
from plan import Plan
R3 = "/tmp/claude-0/s/453254569960/scratchpad/r3d"
SRC = "/home/user/Ali/Pardis_Faz2_Plans_Karbari_revG.pdf"; OUT = "/home/user/Ali/Pardis_Faz2_Sales_Plans.pdf"
src = open(R3 + "/film.py").read()
G = {}; exec(src[src.index("NAVY ="):src.index("KEYS =")], G)
FL = G['FL']; FA = G['FA_DIG']; AREAS = json.load(open("/tmp/claude-0/s/453254569960/scratchpad/areas.json"))
NAVY = (0.07, 0.12, 0.24); GOLD = (0.91, 0.72, 0.29); WHITE = (1, 1, 1); GREY = (0.45, 0.48, 0.55); INK = (0.10, 0.12, 0.18)
W, H = 1190.55, 841.89
PAGE = {"B4": 1, "B3": 2, "B2": 3, "B1": 4, "G": 5, "F1": 6, "F2": 7, "F3": 8, "F4": 9, "R": 10}
TOP = {"B4": -8.6, "B3": -5.7, "B2": -1.8, "B1": 1.2, "G": 6.8, "F1": 10.8, "F2": 14.8, "F3": 18.8, "F4": 22.8, "R": 26.0}
fa = lambda v: ("%.1f" % v).translate(FA)
def img_bytes(path, box=None, w=900):
    im = Image.open(path).convert("RGB")
    if box: im = im.crop(box)
    im = im.resize((w, int(w * im.height / im.width)), Image.LANCZOS); b = io.BytesIO(); im.save(b, "JPEG", quality=86); return b.getvalue()
def header(P, sub_fa, sub_en, n):
    P.sh.draw_rect(fitz.Rect(0, 0, W, 62)); P.sh.finish(fill=NAVY, color=None)
    P.sh.draw_rect(fitz.Rect(0, 62, W, 65)); P.sh.finish(fill=GOLD, color=None)
    P.fapt(W - 24, 30, "ساختمان پزشکان پردیس – فاز ۲", size=20, color=WHITE)
    P.fapt(W - 24, 51, "شرکت عمران بتن راهیل  |  " + sub_fa, size=12, color=GOLD, bold=False)
    P.enpt(24, 30, "PARDIS PHYSICIANS BUILDING - PHASE 2", size=12, bold=True, color=WHITE)
    P.enpt(24, 49, sub_en, size=9, bold=True, color=GOLD)
    P.enpt(W - 24, H - 14, "%d / 11" % n, size=8, color=GREY, align='r')
    P.enpt(24, H - 14, "OMRAN BETON RAHIL Co.  |  SALES PLANS - REV G  |  plans per architectural drawings rev G; areas in m2", size=7, color=GREY)
def section(P, x0, y0, w, h, cur=None, labels=True):
    """building section key: floors stacked to scale, current floor highlighted"""
    zmin, zmax = -12.6, 26.0; k = h / (zmax - zmin); yz = lambda z: y0 + h - (z - zmin) * k
    bx0, bx1 = x0 + 52, x0 + w - 70
    P.sh.draw_rect(fitz.Rect(x0 + 6, yz(0.0), x0 + w - 6, yz(zmin) + 4)); P.sh.finish(fill=(0.93, 0.89, 0.82), color=None)   # soil
    for f in FL:
        k_, z0, z1 = f[0], float(f[3]), TOP[f[0]]
        on = (k_ == cur)
        rx0, rx1 = (bx0, bx1) if k_ != 'R' else (bx0, bx0 + (bx1 - bx0) * 0.55)
        P.sh.draw_rect(fitz.Rect(rx0, yz(z1) + 1, rx1, yz(z0) - 1))
        P.sh.finish(fill=GOLD if on else ((0.80, 0.83, 0.88) if k_[0] != 'B' else (0.72, 0.75, 0.80)), color=NAVY if on else (0.55, 0.58, 0.65), width=1.4 if on else 0.5)
        if labels:
            P.fapt(rx1 + 6 if k_ != 'R' else bx1 + 6, (yz(z0) + yz(z1)) / 2 + 4, f[6], size=9.5 if on else 8.5, color=NAVY if on else INK, bold=on, align='l')
            P.enpt(x0 + 4, (yz(z0) + yz(z1)) / 2 + 3, f[3], size=7.5, bold=on, color=NAVY if on else GREY)
    P.sh.draw_line(fitz.Point(x0 + 2, yz(0.0)), fitz.Point(x0 + w - 2, yz(0.0))); P.sh.finish(color=(0.55, 0.35, 0.15), width=2)
    P.sh.draw_line(fitz.Point(x0 + w - 70, y0 + h + 16), fitz.Point(x0 + w - 50, y0 + h + 16)); P.sh.finish(color=(0.55, 0.35, 0.15), width=2)
    P.fapt(x0 + w - 74, y0 + h + 19, "تراز معبر ±۰٫۰۰ – زیر آن طبقات زیرزمین", size=7.5, color=(0.55, 0.35, 0.15), bold=False)
    if cur:
        z0, z1 = float(FL[[f[0] for f in FL].index(cur)][3]), TOP[cur]; ym = (yz(z0) + yz(z1)) / 2
        P.sh.draw_polyline([fitz.Point(bx0 - 4, ym), fitz.Point(bx0 - 14, ym - 6), fitz.Point(bx0 - 14, ym + 6)]); P.sh.finish(fill=NAVY, color=None, closePath=True)
def scalebar(P, x, y, ptm):
    for i in range(5):
        P.sh.draw_rect(fitz.Rect(x + i * ptm, y, x + (i + 1) * ptm, y + 5)); P.sh.finish(fill=INK if i % 2 == 0 else WHITE, color=INK, width=0.5)
    for i in (0, 1, 2, 3, 4, 5): P.enpt(x + i * ptm, y + 14, str(i), size=7, color=INK, align='c')
    P.enpt(x + 5 * ptm + 8, y + 6, "m", size=8, bold=True, color=INK)
LS = "/usr/share/fonts/truetype/liberation/LiberationSans-%s.ttf"
EN = []
def _enpt(self, px, py, txt, size=5, bold=False, color=(0, 0, 0), align='l'):
    f = fitz.Font(fontfile=LS % ("Bold" if bold else "Regular")); tl = f.text_length(txt, fontsize=size)
    x = px - (tl / 2 if align == 'c' else (tl if align == 'r' else 0)); EN.append((x, py, txt, size, bold, color)); return tl
Plan.enpt = _enpt
def flush(pg):
    for x, y, t, sz, b, c in EN:
        pg.insert_text((x, y), t, fontsize=sz, fontname="LSB" if b else "LSR", fontfile=LS % ("Bold" if b else "Regular"), color=c)
    EN.clear()
srcdoc = fitz.open(SRC); out = fitz.open()
# ------------------------------------------------------------------ cover
pg = out.new_page(width=W, height=H); P = Plan(pg, 0, 0, 1, lambda y: 0)
pg.insert_image(fitz.Rect(24, 80, 700, 80 + 676 * 9 / 16), stream=img_bytes(R3 + "/real/frames/A_street/0148.png", w=1400))
header(P, "پلان‌های فروش – جانمایی طبقات", "SALES PLANS - FLOOR LOCATION KEY", 1)
P.fapt(1166, 112, "پلان‌های فروش", size=30, color=NAVY)
P.fapt(1166, 140, "هر صفحه: پلان بزرگ‌نمایی‌شدهٔ یک طبقه + جانمایی آن طبقه در مقطع ساختمان", size=11, color=INK, bold=False)
P.enpt(724, 160, "Each page: one enlarged floor plan + its location in the building section", size=8.5, color=GREY)
# index table
ty = 190; P.sh.draw_rect(fitz.Rect(724, ty, 1166, ty + 22)); P.sh.finish(fill=NAVY, color=None)
for x, t in ((1160, "طبقه"), (1080, "کاربری"), (800, "ناخالص"), (748, "مفید")): P.fapt(x, ty + 15, t, size=9.5, color=WHITE)
P.fapt(864, ty + 15, "صفحه", size=9.5, color=WHITE)
for i, f in enumerate(reversed(FL)):
    y = ty + 22 + i * 24; a = AREAS[f[0]]
    if i % 2 == 0: P.sh.draw_rect(fitz.Rect(724, y, 1166, y + 24)); P.sh.finish(fill=(0.94, 0.95, 0.97), color=None)
    P.fapt(1160, y + 16, f[1], size=9.5, color=INK)
    use = f[4] if len(f[4]) < 34 else f[4][:32] + "…"
    P.fapt(1080, y + 16, use, size=8.5, color=INK, bold=False)
    P.fapt(856, y + 16, str(PAGE[f[0]] + 1).translate(FA), size=9, color=NAVY)
    P.fapt(800, y + 16, fa(a['gross']), size=9, color=INK, bold=False)
    P.fapt(748, y + 16, "پارکینگ" if a['excl'] else fa(a['net']), size=9, color=(0.05, 0.30, 0.62))
section(P, 30, 478, 300, 308, None)
P.fapt(690, 500, "مقطع شماتیک طبقات", size=12, color=NAVY)
P.fapt(690, 520, "۴ طبقه زیرزمین + همکف تجاری + ۴ طبقه کلینیک + روف گاردن و کافه بام", size=9.5, color=INK, bold=False)
y = 552
for t in ("مساحت‌ها از جداول ویرایش G (متر مربع)؛ مساحت مفید = ناخالص منهای راه‌پله و باکس آسانسور.",
          "طبقات منفی ۲ و ۳ پارکینگ هستند (هر کدام ۸ واحد پارکینگ) و جزو مساحت مفید نیستند.",
          "پلان‌ها از نقشه‌های معماری ویرایش G گرفته شده‌اند؛ مقیاس ترسیمی هر صفحه با خط‌کش متری مشخص است.",
          "تصاویر سه‌بعدی برای معرفی است؛ ملاک ابعاد، نقشه‌های اجرایی است."):
    P.fapt(690, y, "• " + t, size=9, color=INK, bold=False); y += 20
P.commit(); flush(pg)
# ------------------------------------------------------------------ floor pages
for n, f in enumerate(FL):
    k = f[0]; a = AREAS[k]; base = k.startswith('B')
    pg = out.new_page(width=W, height=H); P = Plan(pg, 0, 0, 1, lambda y: 0)
    clip = fitz.Rect(80, 88, 1420, 962) if base else fitz.Rect(80, 150, 1866, 1440)
    box = fitz.Rect(20, 78, 872, 800)
    sc = min(box.width / clip.width, box.height / clip.height)
    tgt = fitz.Rect(box.x0, box.y0, box.x0 + clip.width * sc, box.y0 + clip.height * sc)
    dy = (box.height - tgt.height) / 2; tgt = fitz.Rect(tgt.x0, tgt.y0 + dy, tgt.x1, tgt.y1 + dy)
    pg.show_pdf_page(tgt, srcdoc, PAGE[k], clip=clip)
    pg.insert_image(fitz.Rect(892, 600, 1170, 600 + 278 * 9 / 16), stream=img_bytes(R3 + "/real/frames/D_%s/0030.png" % k, (100, 40, 1180, 648), 700))
    header(P, "پلان فروش – " + f[1], "SALES PLAN - " + f[2], n + 2)
    ptm = (28.345 * 4 / 3 if base else 56.693) * sc
    scalebar(P, 30, tgt.y1 + 6 if tgt.y1 + 26 < 812 else 790, ptm)
    # right column
    x1 = 1170
    P.fapt(x1, 104, f[1], size=26, color=NAVY)
    P.fapt(x1, 128, "تراز " + f[3].translate(FA), size=13, color=INK, bold=False)
    P.fapt(x1, 150, f[4], size=11.5 if len(f[4]) < 40 else 9.5, color=(0.70, 0.50, 0.08))
    P.enpt(892, 166, "%s  %s  -  %s" % (f[2], f[3], f[5]), size=7.5, bold=True, color=GREY)
    # area box
    P.sh.draw_rect(fitz.Rect(892, 176, x1, 236 if not a['excl'] else 236)); P.sh.finish(fill=(0.94, 0.95, 0.97), color=None)
    P.fapt(x1 - 8, 196, "زیربنای ناخالص", size=10, color=INK, bold=False); P.enpt(900, 196, "%.1f m2" % a['gross'], size=10, bold=True, color=INK)
    if a['excl']:
        P.fapt(x1 - 8, 222, "پارکینگ – %s واحد (جزو مفید نیست)" % str(a['parking']).translate(FA), size=10, color=(0.05, 0.30, 0.62))
    else:
        P.fapt(x1 - 8, 222, "مساحت مفید" if k != 'R' else "مساحت مفید (کافه بام)", size=10.5, color=(0.05, 0.30, 0.62)); P.enpt(900, 222, "%.1f m2" % a['net'], size=11, bold=True, color=(0.05, 0.30, 0.62))
    # floor location key
    P.fapt(x1, 262, "جانمایی طبقه در ساختمان", size=12, color=NAVY)
    P.enpt(892, 262, "FLOOR LOCATION", size=7.5, bold=True, color=GREY)
    section(P, 900, 272, 262, 282, k)
    P.fapt(x1, 594, "نمای سه‌بعدی طبقه", size=10, color=NAVY)
    P.commit(); flush(pg)
out.save(OUT, garbage=4, deflate=True, deflate_images=True, deflate_fonts=True)
print("saved", OUT, len(out))
for i in (0, 1, 6, 10): out[i].get_pixmap(dpi=60).save("/tmp/claude-0/s/453254569960/scratchpad/sales_%d.png" % i)
