"""rev G: each basement plan on its own sheet at 1:75 (was two plans per sheet at 1:100), sheet renumbering."""
import re
import pymupdf as fitz
from plan import Plan

K = 100 / 75.0
NONE_I, NONE_G = fitz.PDF_REDACT_IMAGE_NONE, fitz.PDF_REDACT_LINE_ART_NONE
#            src page, half, Persian title, English title, sequence
HALVES = [(0, 'bot', "پلان زیرزمین چهارم (۴-)", "BASEMENT -4 PLAN (-12.60) - MEDICAL IMAGING CENTRE", "101A"),
          (0, 'top', "پلان زیرزمین سوم (۳-)", "BASEMENT -3 PLAN (-8.60) - PARKING + MED. GAS / STORE", "101B"),
          (1, 'bot', "پلان زیرزمین دوم (۲-)", "BASEMENT -2 PLAN (-5.70) - PARKING + PUMP ROOM", "102A"),
          (1, 'top', "پلان زیرزمین اول (۱-)", "BASEMENT -1 PLAN (-1.80) - MEDICAL LABORATORY", "102B")]

def inside(r, R): return R.x0 <= r.x0 and r.x1 <= R.x1 and R.y0 <= r.y0 and r.y1 <= R.y1
def tight(page, R, pad=4):
    bb = fitz.Rect()
    for dr in page.get_drawings():
        if inside(dr['rect'], R): bb |= dr['rect']
    for b in page.get_text('dict', clip=R)['blocks']:
        r = fitz.Rect(b['bbox'])
        if inside(r, R) and r.width > 0: bb |= r
    return bb + (-pad, -pad, pad, pad)

def kill_text(page, rects):
    for r in rects: page.add_redact_annot(r, fill=False)
    page.apply_redactions(images=NONE_I, graphics=NONE_G, text=fitz.PDF_REDACT_TEXT_REMOVE)

def split_basements(doc):
    src = fitz.open("pdf", doc.tobytes())
    n0 = doc.page_count; new = []
    for spn, half, fa_, en_, seq in HALVES:
        sp = src[spn]
        y0, y1 = (122, 808) if half == 'top' else (886, 1572)
        pclip = fitz.Rect(456, y0, 1444, y1)                                   # plan incl. grid bubbles + title
        tclip = tight(sp, fitz.Rect(70, 255 if half == 'top' else 880, 450, 820 if half == 'top' else 1600))   # area table
        lclip = tight(sp, fitz.Rect(1488, y0, 1874, y1 + 30))                  # legend / room schedule / notes
        doc.fullcopy_page(spn); pg = doc[-1]; new.append(pg.number)
        pg.add_redact_annot(fitz.Rect(68, 68, 1876, 1612), fill=False)
        pg.apply_redactions(images=fitz.PDF_REDACT_IMAGE_REMOVE, graphics=fitz.PDF_REDACT_LINE_ART_REMOVE_IF_COVERED, text=fitz.PDF_REDACT_TEXT_REMOVE)
        kill_text(pg, [fitz.Rect(2120, 1475, 2314, 1502), fitz.Rect(1888, 1505, 2300, 1518), fitz.Rect(1929, 1533, 1962, 1547), fitz.Rect(2180, 1600, 2212, 1616)])
        # plan, enlarged 1:100 -> 1:75
        dst = fitz.Rect(78, 92, 78 + pclip.width * K, 92 + pclip.height * K)
        pg.show_pdf_page(dst, src, spn, clip=pclip)
        P = Plan(pg, 0, 0, 1, lambda y: 0); sh = P.sh
        for s in sp.search_for('SCALE 1:100'):
            if inside(s, pclip):
                r = fitz.Rect(dst.x0 + (s.x0 - pclip.x0) * K, dst.y0 + (s.y0 - pclip.y0) * K, dst.x0 + (s.x1 - pclip.x0) * K, dst.y0 + (s.y1 - pclip.y0) * K)
                sh.draw_rect(r + (-1, -1, 1, 1)); sh.finish(fill=(1, 1, 1), color=None)
                P.enpt(r.x1, r.y1 - 2.0, "SCALE 1:75", size=r.height * 0.95, bold=True, align='r')
        # north arrow (from the upper half of the original sheet)
        na = fitz.Rect(362, 150, 448, 238)
        pg.show_pdf_page(fitz.Rect(dst.x1 - 4 - na.width * 1.25, 74, dst.x1 - 4, 74 + na.height * 1.25), src, 0, clip=na)
        # legend / schedule: right column, enlarged to fit
        k2 = min(1.30, (1872 - 1440) / lclip.width, (1600 - 92) / lclip.height)
        pg.show_pdf_page(fitz.Rect(1440, 92, 1440 + lclip.width * k2, 92 + lclip.height * k2), src, spn, clip=lclip)
        # area table: under the plan, enlarged
        ty = dst.y1 + 26
        k3 = min(2.0, (1600 - ty) / tclip.height, 900 / tclip.width)
        pg.show_pdf_page(fitz.Rect(90, ty, 90 + tclip.width * k3, ty + tclip.height * k3), src, spn, clip=tclip)
        P.commit()
        # title block
        P.fapt(2310, 1495, fa_, size=13.6, align='r', bold=True)
        P.enpt(1890, 1515, en_, size=8.7, bold=True)
        P.enpt(1931, 1544, "1:75", size=10.3, bold=True)
        P.enpt(2184, 1613, seq, size=11.9)
        P.commit()
    keep = [i for i in range(n0) if i not in (0, 1)]
    doc.select(new + keep)
    print("basements split:", len(new), "sheets; pages", doc.page_count)

SHEETS_TXT = "SHEETS:  A-101A/B Basements -4,-3  /  A-102A/B Basements -2,-1 (1:75)  /  A-103 Ground  /  A-104..107 Floors 1-4  /  A-108 Roof (1:50)"
def renumber(doc):
    total = doc.page_count - 1
    for i in range(0, doc.page_count):
        pg = doc[i]; P = Plan(pg, 0, 0, 1, lambda y: 0); kills = []; adds = []
        for b in pg.get_text('dict', clip=fitz.Rect(2240, 1596, 2380, 1620))['blocks']:
            for l in b.get('lines', []):
                for sp in l['spans']:
                    if re.fullmatch(r'\d+/\d+', sp['text'].strip()):
                        r = fitz.Rect(sp['bbox']); kills.append(r); adds.append(('n', (r.x0 + r.x1) / 2, r.y1 - 1.0, sp['size']))
        for r in pg.search_for('A-101 Basements'):
            line = fitz.Rect(1888, r.y0, 2292, r.y1); kills.append(line); adds.append(('s', 1890.0, r.y1 - 1.3, 6.7))
        kill_text(pg, kills)
        for t, x, y, sz in adds:
            if t == 'n': P.enpt(x, y, "%d/%d" % (i, total), size=sz, align='c')
            else: P.enpt(x, y, SHEETS_TXT, size=sz)
        P.commit()
    print("renumbered sheets 1..%d" % total)
