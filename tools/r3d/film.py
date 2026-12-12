"""Bottom-to-top film + captioned per-floor stills from the rendered PNGs.
usage: python3 film.py RENDER_DIR OUT_DIR"""
import sys, os, json, subprocess, math
import numpy as np
from PIL import Image
import pymupdf as fitz
sys.path.insert(0, "/tmp/claude-0/s/453254569960/scratchpad/b")
from plan import Plan
RD, OD = sys.argv[1], sys.argv[2]
os.makedirs(OD, exist_ok=True); TMP = os.path.join(OD, "_seg"); os.makedirs(TMP, exist_ok=True)
W, H, FPS = 1920, 1080, 25
AREAS = json.load(open("/tmp/claude-0/s/453254569960/scratchpad/areas.json"))
NAVY = (0.07, 0.12, 0.24); GOLD = (0.95, 0.77, 0.33); WHITE = (1, 1, 1)
FA_DIG = str.maketrans("0123456789.", "۰۱۲۳۴۵۶۷۸۹٫")
FL = [  # key, fa name, en name, level, use fa, use en, short fa
    ("B4", "طبقه منفی چهار", "BASEMENT -4", "-12.60", "مرکز تصویربرداری پزشکی (MRI / CT / سونو)", "MEDICAL IMAGING CENTRE", "منفی ۴"),
    ("B3", "طبقه منفی سه", "BASEMENT -3", "-8.60", "پارکینگ + اتاق گازهای طبی و انبار", "PARKING + MEDICAL GAS ROOM + STORE", "منفی ۳"),
    ("B2", "طبقه منفی دو", "BASEMENT -2", "-5.70", "پارکینگ + موتورخانه پمپ آتش‌نشانی", "PARKING + FIRE / WATER PUMP ROOM", "منفی ۲"),
    ("B1", "طبقه منفی یک", "BASEMENT -1", "-1.80", "آزمایشگاه تشخیص طبی + حیاط پشتی", "MEDICAL LABORATORY + REAR YARD", "منفی ۱"),
    ("G", "طبقه همکف", "GROUND FLOOR", "+1.20", "تجاری – داروخانه و فروشگاه", "COMMERCIAL - PHARMACY + SHOP", "همکف"),
    ("F1", "طبقه اول", "FIRST FLOOR", "+6.80", "کلینیک دندانپزشکی تخصصی", "SPECIALIST DENTAL CLINIC", "اول"),
    ("F2", "طبقه دوم", "SECOND FLOOR", "+10.80", "کلینیک زیبایی (پوست، لیزر، کاشت مژه)", "BEAUTY CLINIC", "دوم"),
    ("F3", "طبقه سوم", "THIRD FLOOR", "+14.80", "کلینیک جراحی محدود و لاغری", "DAY-SURGERY & SLIMMING CLINIC", "سوم"),
    ("F4", "طبقه چهارم", "FOURTH FLOOR", "+18.80", "کلینیک کاشت مو و پوست", "HAIR TRANSPLANT & SKIN CLINIC", "چهارم"),
    ("R", "بام – روف گاردن", "ROOF GARDEN", "+22.80", "روف گاردن، کافه بام، پرگولا و فضای تأسیسات", "ROOF GARDEN + ROOF CAFE + PERGOLA", "بام"),
]
KEYS = [f[0] for f in FL]

# ------------------------------------------------------------------ overlays (vector text via the plan helpers, rasterised with alpha)
def canvas():
    d = fitz.open(); pg = d.new_page(width=W, height=H); return d, pg, Plan(pg, 0, 0, 1, lambda y: 0)
def raster(d, pg):
    pix = pg.get_pixmap(alpha=True)
    return Image.frombytes("RGBA", (pix.width, pix.height), pix.samples)
def box(P, x0, y0, x1, y1, fill, op=1.0, r=None, color=None, width=0):
    sh = P.sh; rect = fitz.Rect(x0, y0, x1, y1)
    if r: sh.draw_rect(rect, radius=r)
    else: sh.draw_rect(rect)
    sh.finish(fill=fill, color=color, width=width, fill_opacity=op, stroke_opacity=op if color else 1)
def brand(P):
    box(P, 1290, 30, 1890, 92, NAVY, 0.72, r=0.18)
    P.fapt(1872, 62, "ساختمان پزشکان پردیس – فاز ۲", size=22, align='r', color=WHITE)
    P.fapt(1872, 83, "شرکت عمران بتن راهیل", size=15, align='r', color=GOLD, bold=False)
    P.enpt(1308, 80, "PARDIS PHYSICIANS BLDG - PH.2", size=11, bold=True, color=WHITE)
def stack_index(P, cur):
    x0, x1, bh, gap, yb = 40, 250, 30, 6, 1040
    for i, (k, fa_, en_, lev, *_r) in enumerate(FL):
        y1 = yb - i * (bh + gap) - (14 if i >= 4 else 0); y0 = y1 - bh
        on = (k == cur)
        box(P, x0, y0, x1, y1, GOLD if on else NAVY, 0.92 if on else 0.55, r=0.2)
        P.fapt(x1 - 10, y1 - 9, FL[i][6], size=15, align='r', color=NAVY if on else WHITE, bold=on)
        P.enpt(x0 + 10, y1 - 10, lev, size=11, bold=on, color=NAVY if on else WHITE)
        if i == 3:   # sidewalk line between B-1 and G
            yl = y0 - 7; sh = P.sh; sh.draw_line(fitz.Point(x0 - 12, yl), fitz.Point(x1 + 12, yl)); sh.finish(color=(0.55, 0.35, 0.15), width=3)
def area_line(k):
    a = AREAS[k]
    if a['excl']:
        return ("زیربنای ناخالص %s متر مربع – پارکینگ (جزو مساحت مفید نیست)" % ("%.1f" % a['gross']).translate(FA_DIG),
                "GROSS %.1f m2  |  PARKING - NOT IN NET AREA  |  %d CAR SPACES" % (a['gross'], a['parking']))
    if k == 'R':
        return ("کافه بام %s متر مربع + روف گاردن روباز" % ("%.1f" % a['net']).translate(FA_DIG),
                "ROOF CAFE NET %.1f m2  |  OPEN ROOF GARDEN, DECK & PERGOLA" % a['net'])
    return ("زیربنای ناخالص %s – مساحت مفید %s متر مربع" % (("%.1f" % a['gross']).translate(FA_DIG), ("%.1f" % a['net']).translate(FA_DIG)),
            "GROSS %.1f m2  |  NET %.1f m2%s" % (a['gross'], a['net'], "  (INCL. COVERED TERRACE)" if k in ('G', 'F1', 'F2', 'F3', 'F4') else ""))
def ov_floor(k):
    d, pg, P = canvas(); f = FL[KEYS.index(k)]
    brand(P); stack_index(P, k)
    box(P, 820, 858, 1890, 1048, NAVY, 0.80, r=0.08)
    box(P, 1878, 870, 1884, 1036, GOLD, 1.0)
    P.fapt(1862, 912, "%s   |   تراز %s" % (f[1], f[3].translate(FA_DIG)), size=36, align='r', color=WHITE)
    P.fapt(1862, 958, f[4], size=26, align='r', color=GOLD)
    fa_a, en_a = area_line(k)
    P.fapt(1862, 996, fa_a, size=19, align='r', color=WHITE, bold=False)
    P.enpt(846, 1018, "%s  %s  -  %s" % (f[2], f[3], f[5]), size=15, bold=True, color=WHITE)
    P.enpt(846, 1037, en_a, size=12.5, color=(0.85, 0.88, 0.95))
    P.commit(); return raster(d, pg)
def ov_stack(k):
    d, pg, P = canvas(); brand(P); stack_index(P, k)
    box(P, 700, 30, 1220, 112, NAVY, 0.72, r=0.18)
    P.fapt(960, 72, "از پایین به بالا", size=32, align='c', color=WHITE)
    P.enpt(960, 100, "BUILDING THE FLOORS - BOTTOM TO TOP", size=14, bold=True, color=GOLD, align='c')
    P.commit(); return raster(d, pg)
def ov_ext(fa_, en_):
    d, pg, P = canvas(); brand(P)
    box(P, 1220, 958, 1890, 1048, NAVY, 0.80, r=0.12)
    P.fapt(1862, 1000, fa_, size=30, align='r', color=WHITE)
    P.enpt(1250, 1034, en_, size=15, bold=True, color=GOLD)
    P.commit(); return raster(d, pg)
def card(lines_fa, lines_en):
    d, pg, P = canvas()
    box(P, 0, 0, W, H, NAVY, 1.0)
    sh = P.sh; sh.draw_line(fitz.Point(560, 525), fitz.Point(1360, 525)); sh.finish(color=GOLD, width=2.5)
    for (y, t, sz, col) in lines_fa: P.fapt(960, y, t, size=sz, align='c', color=col)
    for (y, t, sz, col) in lines_en: P.enpt(960, y, t, size=sz, bold=True, color=col, align='c')
    P.commit(); return raster(d, pg).convert("RGB")
TITLE = card([(330, "شرکت عمران بتن راهیل", 66, GOLD), (470, "ساختمان پزشکان پردیس – فاز ۲", 56, WHITE),
              (640, "معرفی سه‌بعدی طبقات – از پایین به بالا", 38, WHITE)],
             [(385, "OMRAN BETON RAHIL Co.", 26, GOLD), (510, "PARDIS PHYSICIANS BUILDING - PHASE 2", 24, WHITE),
              (690, "3D FLOOR-BY-FLOOR TOUR - BASEMENT -4 TO ROOF GARDEN", 20, (0.80, 0.84, 0.92))])
ENDC = card([(400, "ساختمان پزشکان پردیس – فاز ۲", 54, WHITE), (480, "کارفرما: شرکت عمران بتن راهیل", 40, GOLD),
             (640, "طراحی کاربری‌ها – ویرایش F", 30, WHITE)],
            [(575, "EMPLOYER: OMRAN BETON RAHIL Co.  |  USES & LAYOUT - REV F", 20, (0.80, 0.84, 0.92)),
             (690, "Concept visualisation - for coordination; dimensions per architectural drawings.", 15, (0.70, 0.74, 0.82))])

# ------------------------------------------------------------------ frames
def kenburns(img, n, z0=1.0, z1=1.16, c0=(0.5, 0.5), c1=(0.5, 0.5)):
    sw, sh = img.size; ar = W / H
    for i in range(n):
        t = i / max(1, n - 1); e = t * t * (3 - 2 * t)
        z = z0 + (z1 - z0) * e
        cw = sw / z; chh = cw / ar
        if chh > sh: chh = sh; cw = chh * ar
        cx = (c0[0] + (c1[0] - c0[0]) * e) * sw; cy = (c0[1] + (c1[1] - c0[1]) * e) * sh
        cx = min(max(cx, cw / 2), sw - cw / 2); cy = min(max(cy, chh / 2), sh - chh / 2)
        yield img.transform((W, H), Image.EXTENT, (cx - cw / 2, cy - chh / 2, cx + cw / 2, cy + chh / 2), resample=Image.BICUBIC)
def encode(path, frames):
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    n = 0
    for fr in frames: p.stdin.write(np.asarray(fr.convert("RGB"), dtype=np.uint8).tobytes()); n += 1
    p.stdin.close(); p.wait(); return n / FPS
def with_overlay(frames, ov):
    for fr in frames:
        fr = fr.convert("RGBA"); fr.alpha_composite(ov); yield fr
def fade(frames, n_in=0, n_out=0, total=0):
    for i, fr in enumerate(frames):
        a = 1.0
        if n_in and i < n_in: a = i / n_in
        if n_out and i >= total - n_out: a = min(a, (total - 1 - i) / n_out)
        yield Image.blend(Image.new("RGB", (W, H)), fr.convert("RGB"), max(0.0, a)) if a < 1 else fr
def still(img, n):
    for _ in range(n): yield img

segs = []   # (path, duration, transition-into-next)
def seg(name, frames, trans):
    path = os.path.join(TMP, name + ".mp4"); dur = encode(path, frames); segs.append((path, dur, trans)); print("segment", name, round(dur, 2), "s", flush=True)
seg("00_title", fade(still(TITLE, 110), 20, 0, 110), 0.8)
for k in KEYS:
    im = Image.open(os.path.join(RD, f"stack_{k}.png")).convert("RGB")
    seg("10_stack_" + k, with_overlay(kenburns(im, 30, 1.0, 1.03), ov_stack(k)), 0.3)
segs[-1] = (segs[-1][0], segs[-1][1], 0.8)
for k in KEYS:
    im = Image.open(os.path.join(RD, f"floor_{k}.png")).convert("RGB")
    ov = ov_floor(k)
    seg("20_floor_" + k, with_overlay(kenburns(im, 120, 1.0, 1.20, (0.5, 0.5), (0.52, 0.47)), ov), 0.6)
    # captioned still (zoomed) for the user
    fr = next(kenburns(im, 1, 1.10, 1.10, (0.51, 0.48))).convert("RGBA"); fr.alpha_composite(ov)
    fr.convert("RGB").save(os.path.join(OD, "floor_%02d_%s.png" % (KEYS.index(k) + 1, k)))
segs[-1] = (segs[-1][0], segs[-1][1], 0.8)
for nm, fa_, en_, c1 in (("ext_hero", "نمای خیابان – ورودی داروخانه", "STREET VIEW - MAIN FACADE", (0.5, 0.45)),
                         ("ext_aerial", "نمای هوایی – روف گاردن و کافه بام", "AERIAL VIEW - ROOF GARDEN + CAFE", (0.55, 0.40))):
    im = Image.open(os.path.join(RD, nm + ".png")).convert("RGB"); ov = ov_ext(fa_, en_)
    seg("30_" + nm, with_overlay(kenburns(im, 125, 1.0, 1.12, (0.5, 0.5), c1), ov), 0.8)
    fr = im.resize((W, H), Image.LANCZOS).convert("RGBA"); fr.alpha_composite(ov); fr.convert("RGB").save(os.path.join(OD, nm + ".png"))
seg("40_end", fade(still(ENDC, 100), 0, 25, 100), 0)

# ------------------------------------------------------------------ join with cross-fades
args = ["ffmpeg", "-y", "-loglevel", "error"]
for p, _, _ in segs: args += ["-i", p]
fc = []; prev = "[0:v]"; acc = segs[0][1]
for i in range(1, len(segs)):
    tr = segs[i - 1][2]; off = acc - tr
    out = f"[v{i}]" if i < len(segs) - 1 else "[vout]"
    fc.append(f"{prev}[{i}:v]xfade=transition=fade:duration={tr}:offset={off:.3f}{out}")
    prev = out; acc = off + segs[i][1]
args += ["-filter_complex", ";".join(fc), "-map", "[vout]", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
         "-movflags", "+faststart", os.path.join(OD, "Pardis_Faz2_Film_Bottom_to_Top.mp4")]
subprocess.run(args, check=True)
print("film", round(acc, 1), "s ->", os.path.join(OD, "Pardis_Faz2_Film_Bottom_to_Top.mp4"))
