"""rev F: consultant branding removed, north arrow, ground floor all-commercial (core opens north),
terrace decks + flower boxes, roof garden + cafe, area tables per floor, cover sheet with overall area schedule."""
import math, pymupdf as fitz, sedit, geom
from shapely.geometry import Polygon, box, LineString, Point
from shapely.ops import unary_union
from plan import *
from common import *
from reve import underlay, hlegend, glassify, floor_zones, floor_rooms, FL_LEG, S50, YA50, F_X5
from floors import spans, FLOORS

COL.update({'ret2': (0.98, 0.86, 0.68), 'deck': (0.94, 0.86, 0.73), 'plant': (0.80, 0.91, 0.70), 'lawn': (0.73, 0.88, 0.60),
            'cafe': (0.97, 0.90, 0.83), 'mepy': (0.89, 0.89, 0.89)})
BOARD = (0.74, 0.58, 0.40); LEAF = (0.30, 0.55, 0.22); DKLEAF = (0.18, 0.40, 0.15)
FLOWERS = [(0.93, 0.40, 0.62), (0.98, 0.80, 0.18), (0.60, 0.40, 0.82), (0.97, 0.97, 0.97), (0.90, 0.26, 0.24), (0.98, 0.58, 0.20)]
AREAS = {}

def mrect(X5, YA, S, x0, y0, x1, y1): return fitz.Rect(X5 + x0 * S, YA - y1 * S, X5 + x1 * S, YA - y0 * S)
def strip_rects(doc, page, rects):
    return sedit.strip_text(doc, page, lambda x, y: any(r.contains(fitz.Point(x, y)) for r in rects))
def del_fills(doc, page, X5, YA, S, zones):
    Z = [mrect(X5, YA, S, *z) for z in zones]
    def bb(i):
        xs = [p[0] for p in i['pts']]; ys = [p[1] for p in i['pts']]; return fitz.Rect(min(xs), min(ys), max(xs), max(ys))
    def pred(i):
        r = bb(i)
        if i['op'] in ('f', 'F', 'f*', 'b', 'B', 'b*', 'B*'):
            rg = i['rg']
            if abs(rg[0] - 0.588) < 0.02 and abs(rg[2] - 0.588) < 0.02:
                return any((z + (-0.5, -0.5, 0.5, 0.5)).contains(r) for z in Z)
        if i['op'] == 'S' and max(i['RG']) < 0.1 and i['w'] > 0.2:
            return all(any((z + (-1.5, -1.5, 1.5, 1.5)).contains(fitz.Point(x, y)) for z in Z) for x, y in i['pts'])
        return False
    return sedit.edit_paths(doc, page, pred)
def del_paths_in(doc, page, rects):
    def pred(i):
        return all(any(r.contains(fitz.Point(x, y)) for r in rects) for x, y in i['pts'])
    return sedit.edit_paths(doc, page, pred)
def parts(g):
    if g.is_empty: return []
    return [q for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type == 'Polygon' and q.area > 0.005]
def gpoly(P, g, **kw):
    for q in parts(g):
        P.poly(list(q.exterior.coords)[:-1], **kw)
        for h in q.interiors:
            if kw.get('fill') is not None and kw.get('color') is None: P.poly(list(h.coords)[:-1], fill=WHITE, color=None)
def boards(P, g, step=0.14, vertical=True, color=BOARD, width=0.22):
    for q in parts(g):
        x0, y0, x1, y1 = q.bounds
        if vertical:
            v = x0 + step / 2
            while v < x1:
                for s in parts_lines(q.intersection(LineString([(v, y0 - 1), (v, y1 + 1)]))): P.line(*s[0], *s[-1], color=color, width=width)
                v += step
        else:
            v = y0 + step / 2
            while v < y1:
                for s in parts_lines(q.intersection(LineString([(x0 - 1, v), (x1 + 1, v)]))): P.line(*s[0], *s[-1], color=color, width=width)
                v += step
def parts_lines(g):
    if g.is_empty: return []
    gs = g.geoms if hasattr(g, 'geoms') else [g]
    return [list(s.coords) for s in gs if s.geom_type == 'LineString' and s.length > 0.04]
def flowers_in(P, g, vertical=True, step=0.30, seed=0):
    """flower clumps along the centre line of a planter strip"""
    k = seed
    for q in parts(g):
        x0, y0, x1, y1 = q.bounds
        if vertical:
            v = y0 + step / 2
            while v < y1:
                for s in parts_lines(q.intersection(LineString([(x0 - 1, v), (x1 + 1, v)]))):
                    a, b = s[0], s[-1]
                    if abs(b[0] - a[0]) < 0.18: continue
                    c = ((a[0] + b[0]) / 2, v)
                    P.circle(c[0] + 0.07, c[1] + 0.05, 0.085, fill=LEAF, color=None)
                    P.circle(c[0] - 0.06, c[1] - 0.04, 0.075, fill=FLOWERS[k % len(FLOWERS)], color=(0.35, 0.35, 0.35), width=0.15)
                    k += 1
                v += step
        else:
            v = x0 + step / 2
            while v < x1:
                for s in parts_lines(q.intersection(LineString([(v, y0 - 1), (v, y1 + 1)]))):
                    a, b = s[0], s[-1]
                    if abs(b[1] - a[1]) < 0.18: continue
                    c = (v, (a[1] + b[1]) / 2)
                    P.circle(c[0] + 0.05, c[1] + 0.07, 0.085, fill=LEAF, color=None)
                    P.circle(c[0] - 0.04, c[1] - 0.06, 0.075, fill=FLOWERS[k % len(FLOWERS)], color=(0.35, 0.35, 0.35), width=0.15)
                    k += 1
                v += step
def shrub(P, x, y, r=0.32):
    P.circle(x, y, r, fill=(0.55, 0.76, 0.45), color=DKLEAF, width=0.4)
    for i in range(6):
        a = i * math.pi / 3
        P.circle(x + r * 0.45 * math.cos(a), y + r * 0.45 * math.sin(a), r * 0.28, fill=LEAF, color=None)
def tree(P, x, y, r=0.9):
    P.circle(x, y, r, fill=(0.62, 0.80, 0.50), color=DKLEAF, width=0.5)
    for i in range(9):
        a = i * 2 * math.pi / 9
        P.circle(x + r * 0.62 * math.cos(a), y + r * 0.62 * math.sin(a), r * 0.30, fill=(0.45, 0.68, 0.36), color=None)
    P.circle(x, y, r * 0.12, fill=(0.45, 0.30, 0.18), color=None)
def table_set(P, x, y, r=0.38, n=4, umb=None):
    if umb: P.circle(x, y, umb, fill=None, color=(0.55, 0.35, 0.20), width=0.4, )
    for i in range(n):
        a = i * 2 * math.pi / n + math.pi / 4 * (n == 4)
        P.chair(x + (r + 0.30) * math.cos(a), y + (r + 0.30) * math.sin(a), 0.40)
    P.circle(x, y, r, fill=WHITE, color=BLK, width=0.4)

# ================================================================== 1. branding
LOGO = fitz.Rect(2190.5, 1251.3, 2287.0, 1379.0)
NAME = fitz.Rect(1895, 1328, 2063, 1374)
INITIALS = [fitz.Rect(2211, 1199, 2243, 1213), fitz.Rect(2269, 1199, 2310, 1213)]
def debrand(doc):
    nimg = 0
    for page in doc:
        for x in page.get_images(full=True):
            if any(LOGO.contains(r) for r in page.get_image_rects(x[0])):
                page.delete_image(x[0]); nimg += 1
        for r in [NAME] + INITIALS: page.add_redact_annot(r, fill=False)
        page.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE, graphics=fitz.PDF_REDACT_LINE_ART_REMOVE_IF_COVERED,
                              text=fitz.PDF_REDACT_TEXT_REMOVE)
        # empty logo frame
        page.add_redact_annot(LOGO, fill=False)
        page.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE, graphics=fitz.PDF_REDACT_LINE_ART_REMOVE_IF_COVERED, text=fitz.PDF_REDACT_TEXT_NONE)
        assert 'Pardis Sazan' not in page.get_text()
    print("debrand: pages", doc.page_count, "logo images removed", nimg)

# ================================================================== 2. north arrow + note
def north_arrow(P, cx, cy, r=17):
    sh = P.sh
    sh.draw_circle(fitz.Point(cx, cy), r); sh.finish(color=BLK, width=0.8)
    tip = fitz.Point(cx, cy - r * 1.30); bl = fitz.Point(cx - r * 0.48, cy + r * 0.62); br = fitz.Point(cx + r * 0.48, cy + r * 0.62)
    mid = fitz.Point(cx, cy + r * 0.22)
    sh.draw_polyline([tip, br, mid]); sh.finish(fill=BLK, color=BLK, width=0.5, closePath=True)
    sh.draw_polyline([tip, bl, mid]); sh.finish(fill=WHITE, color=BLK, width=0.5, closePath=True)
    P.enpt(cx, cy - r * 1.30 - 4, "N", size=12, bold=True, align='c')
    P.fapt(cx, cy + r + 15, "شمال", size=8.5, align='c')
def north(doc):
    for pn in range(8):
        page = doc[pn]
        strip_rects(doc, page, [fitz.Rect(2040, 180, 2316, 200), fitz.Rect(1888, 275, 2080, 286)])
        P = Plan(page, 0, 0, 1, lambda y: 0)
        P.fapt(2311, 195, "۶ جهت شمال طبق اعلام کارفرما؛ درب پله D1 در ضلع شمالی، انتهای غربی (کنار آسانسور ۱).", size=9.6, align='r', bold=False)
        P.enpt(1890, 283, "5. North per employer; stair door D1 on the north side, west end (next to lift 1), all floors.", size=7.0)
        if pn in (0, 1): north_arrow(P, 400, 200)
        else: north_arrow(P, 1822, 215)
        P.commit()
    print("north arrows on plan sheets")


# ================================================================== stair door D1 moved to the WEST end of the stair's north side (employer markup)
D1_A, D1_B = 9.53, 10.53          # door opening; 9.43-9.53 hinge stub; fire glass / wall from 10.53 to 13.93
def stair_door_west(doc, pn, X5, kind):
    """kind 'g' ground, 'f' floors 1-4, 'r' roof headhouse. Must run before any redaction (content-stream edit)."""
    page = doc[pn]; S = S50; YA = YA50
    Zarc = mrect(X5, YA, S, 12.88, 1.94, 13.88, 2.94); Ztag = mrect(X5, YA, S, 13.08, 3.19, 13.68, 3.56)
    def pred(i):          # old door leaf + swing (east end) and old D1 tag box: strokes only
        if i['op'] != 'S': return False
        return all(Zarc.contains(fitz.Point(x, y)) for x, y in i['pts']) or all(Ztag.contains(fitz.Point(x, y)) for x, y in i['pts'])
    n = sedit.edit_paths(doc, page, pred)
    t = strip_rects(doc, page, [Ztag])
    if kind == 'r':       # solid headhouse wall 9.43-12.83 -> 10.53-13.93
        n += del_fills(doc, page, X5, YA, S, [(9.40, 2.75, 12.86, 3.02)])
    P = Plan(page, X5, YA, S, lambda y: 0)
    if kind == 'r':
        P.rect(D1_B, 2.79, 13.93, 2.99, fill=(0.588, 0.588, 0.588), color=BLK, width=1.0)
    P.rect(9.43, 2.79, D1_A, 2.99, fill=(0.588, 0.588, 0.588), color=BLK, width=1.0)     # hinge stub
    P.line(D1_B, 2.79, D1_B, 2.99, width=0.8)
    P.door('h', 2.89, D1_A, D1_B, hinge='a', swing=-1)                                     # swings into the stair
    P.rect(9.58, 3.10, 10.06, 3.36, fill=WHITE, color=BLK, width=0.5); P.en(9.82, 3.23, "D1", size=5.6)
    P.commit()
    return n, t

# ================================================================== 3. ground floor: all commercial
G_INT = Polygon([(0.53, 0.21), (19.62, 0.21), (19.62, 15.28), (-0.30, 15.28), (-0.30, 4.48), (0.53, 4.48)])
G_CORE = unary_union([box(4.88, 0.0, 9.43, 2.66), box(9.43, 0.0, 14.13, 2.99), box(10.53, 2.99, 12.73, 3.39)])
G_SPLIT = 10.73
G_GROSS = Polygon([(0.54, -0.21), (19.80, -0.21), (19.80, 15.48), (-0.40, 15.48), (-0.40, 4.40), (0.54, 4.40)])
def build_ground_f(doc):
    pn = 2; page = doc[pn]; X5 = F_X5[pn]; S = S50; YA = YA50
    _, _, C = geom.fills(page, X5, YA, S, (-2.0, -0.7, 21.2, 16.2))
    GG = geom.floor_geom(page, X5, YA, S)
    rterr = [t for t in GG['terr'] if t.bounds[0] > 19.0]          # rear ground terrace (+1.10)
    gross_g = unary_union([G_GROSS, GG['enclosed'].intersection(box(19.6, -1, 25, 17))]).area
    front = G_INT.intersection(box(-2, -1, G_SPLIT, 17)).difference(G_CORE).difference(C)
    rear = G_INT.intersection(box(G_SPLIT, -1, 22, 17)).difference(G_CORE).difference(C)
    # --- partitions of the old lobby / lift hall / common hall removed
    n = del_fills(doc, page, X5, YA, S, [(0.35, 4.40, 5.30, 4.76), (5.20, 4.90, 10.90, 5.26), (10.57, 3.33, 10.90, 5.26)])
    # stair north wall -> fire glass + door D1; west opening closed with fire glass
    n += del_fills(doc, page, X5, YA, S, [(10.45, 2.72, 14.00, 3.05)])
    Zh = mrect(X5, YA, S, 10.78, 2.94, 14.08, 5.23)
    def hall(i):          # old common-hall outline (L polyline 10.83..14.03 x 2.99..5.18)
        if i['op'] != 'S' or i['w'] < 1.0: return False
        xs = [p[0] for p in i['pts']]
        return all(Zh.contains(fitz.Point(x, y)) for x, y in i['pts']) and max(xs) - min(xs) > 2.5 * S
    n += sedit.edit_paths(doc, page, hall)
    # old labels (lobby, lift hall, common hall, zone names + areas)
    rects = [mrect(X5, YA, S, *r) for r in ((6.7, 3.45, 8.4, 4.35), (11.4, 3.62, 12.9, 4.5), (1.45, 1.9, 3.9, 2.75), (6.4, 9.65, 9.1, 10.5), (14.5, 9.8, 17.0, 10.5))]
    t = strip_rects(doc, page, rects)
    t += strip_rects(doc, page, [fitz.Rect(1700, 522, 1800, 560)])     # old rear-terrace note (over the terrace)
    def tint(P):
        gpoly(P, front, fill=COL['ret'], color=None); gpoly(P, rear, fill=COL['ret2'], color=None)
        P.rect(9.43, 0.31, 13.93, 2.79, fill=(0.95, 0.94, 0.91), color=None)
        for t_ in rterr: gpoly(P, t_, fill=COL['deck'], color=None)
    underlay(page, X5, YA, S, tint)
    P = Plan(page, X5, YA, S, lambda y: 0)
    P.glassrect(D1_B, 2.79, 13.93, 2.99, 'fire')
    P.commit(); stair_door_west(doc, pn, X5, 'g')
    # zone divide (open plan)
    P.line(G_SPLIT, 3.40, G_SPLIT, 15.28, color=(0.55, 0.42, 0.10), width=0.6, dashes="[6 2 1.5 2] 0")
    # lift landing zone (keep clear)
    P.rect(5.90, 2.72, 9.30, 4.20, fill=None, color=(0.45, 0.45, 0.45), width=0.4, dashes="[2 2] 0")
    P.fa(7.55, 3.62, "ورودی آسانسورها (ضلع شمالی)", size=6.4); P.en(7.55, 3.30, "LIFT ENTRANCE - NORTH SIDE (KEEP CLEAR)", size=4.6)
    P.fa(9.55, 5.02, "درب ورودی پله – ضلع شمالی، انتهای غربی", size=6.4, color=(0.70, 0.10, 0.05)); P.en(9.55, 4.72, "STAIR DOOR D1 - NORTH SIDE, WEST END, EI60 SELF-CLOSING", size=4.4)
    P.arrow(9.95, 4.55, 9.95, 3.45, color=(0.70, 0.10, 0.05), width=0.9, head=0.22)
    # ---- fit-out: unit 1 pharmacy
    wood = (0.86, 0.74, 0.58)
    P.rect(9.55, 5.60, 10.15, 12.20, fill=wood, color=BLK, width=0.5)                    # dispensing counter
    P.shelves(10.20, 5.60, 10.60, 12.20, n=12, vert=True)                                 # drug shelving
    for yy in (6.4, 8.7, 10.0, 11.3): P.chair(9.0, yy, 0.42)
    for y0 in (9.20, 11.20, 13.10): P.shelves(1.6, y0, 7.6, y0 + 0.55, n=10)              # gondolas
    for a, b in ((0.6, 5.25), (5.9, 9.0), (9.65, 10.4)): P.shelves(a, 14.80, b, 15.22, n=max(2, int((b - a) / 0.6)))   # wall shelving (D side)
    P.rect(1.0, 5.15, 3.2, 5.75, fill=wood, color=BLK, width=0.5); P.rect(2.0, 5.30, 2.45, 5.60, fill=BLK, color=None)   # cashier
    P.fa(2.1, 6.15, "صندوق", size=5.2, bold=False)
    P.fa(9.85, 12.75, "پیشخوان نسخه‌پیچی", size=5.2, bold=False)
    # ---- fit-out: unit 2 shop
    for a, b in ((11.2, 14.0), (14.55, 19.0)): P.shelves(a, 14.80, b, 15.22, n=max(2, int((b - a) / 0.6)))
    P.shelves(14.7, 0.35, 19.0, 0.75, n=7)
    P.rect(12.0, 12.5, 14.4, 13.1, fill=wood, color=BLK, width=0.5); P.fa(13.2, 13.45, "پیشخوان", size=5.2, bold=False)
    for (x0, y0) in ((15.4, 9.3), (15.4, 5.6), (12.0, 8.6)): P.rect(x0, y0, x0 + 2.2, y0 + 1.1, fill=WHITE, color=BLK, width=0.45, radius=0.1)
    # ---- labels
    af = sum(q.area for q in parts(front)); ar = sum(q.area for q in parts(rear))
    def zlabel(x, y, fa_, en_, a):
        P.fa(x, y, fa_, size=13); P.en(x, y - 0.42, en_, size=6.6); P.en(x, y - 0.68, "%.1f m2" % a, size=7.4, bold=True)
    zlabel(4.6, 6.6, "تجاری – بخش جلو (داروخانه)", "COMMERCIAL - FRONT (PHARMACY)", af)
    zlabel(15.6, 11.3, "تجاری – بخش عقب (فروشگاه)", "COMMERCIAL - REAR (SHOP)", ar)
    P.fa(2.65, 1.25, "ورودی فروشگاه از پیاده‌رو", size=6.4); P.en(2.65, 0.95, "SHOP ENTRANCE (FROM SIDEWALK)", size=4.6)
    P.commit()
    _, trg = terraces(P, dict(GG, terr=rterr))
    P.rect(19.90, 9.72, 21.02, 11.22, fill=WHITE, color=(0.45, 0.32, 0.18), width=0.4, radius=0.08)
    P.fa(20.46, 10.82, "تراس عقب همکف", size=5.6); P.en(20.46, 10.42, "REAR TERRACE +1.10", size=3.6); P.en(20.46, 10.05, "%.1f m2" % trg, size=4.6, bold=True)
    P.commit()
    items = [('c', 'ret', "تجاری – بخش جلو (داروخانه)", "COMMERCIAL - FRONT (PHARMACY)"), ('c', 'ret2', "تجاری – بخش عقب", "COMMERCIAL - REAR"),
             ('c', 'deck', "تراس – کف دک چوبی", "TERRACE - TIMBER DECK"), ('c', 'plant', "فلاورباکس و گل‌کاری", "FLOWER BOX / PLANTING"),
             ('g', 'fire', "شیشه ضدحریق سکوریت EI60 باکس پله", "FIRE-RATED GLASS EI60 - STAIR"),
             ('c', 'core', "هسته پله و آسانسور", "STAIR & LIFT CORE")]
    hlegend(P, 72, 1512, items, cols=6, colw=300)
    P.commit()
    core = G_GROSS.intersection(unary_union([box(4.88, -0.21, 9.43, 2.66), box(9.43, -0.21, 14.13, 2.99)])).area
    AREAS['G'] = dict(rows=[("تجاری – بخش جلو (داروخانه)", "COMMERCIAL - FRONT (PHARMACY)", af), ("تجاری – بخش عقب (فروشگاه)", "COMMERCIAL - REAR (SHOP)", ar),
                            ("تراس عقب همکف +1.10 (سرپوشیده)", "REAR TERRACE +1.10 (COVERED)", trg)],
                      net=af + ar + trg, core=core, gross=gross_g, open=[], parking=0)
    print("ground F: walls removed", n, "labels removed", t, "front %.1f rear %.1f" % (af, ar))

# ================================================================== 4. floors 1-4: colours (rev E) + terraces
def build_floor_f(doc, pn):
    page = doc[pn]; X5 = F_X5[pn]
    G = geom.floor_geom(page, X5, YA50, S50)
    def tint(P):
        for pts, k in floor_rooms(pn): P.poly(pts, fill=COL[k], color=None)
        for t in G['terr']: gpoly(P, t, fill=COL['deck'], color=None)
    underlay(page, X5, YA50, S50, tint)
    n = glassify(doc, pn, X5, YA50, S50, floor_zones(pn))
    stair_door_west(doc, pn, X5, 'f')
    P = Plan(page, X5, YA50, S50, lambda y: 0)
    for old, a in (("7.7 m2", LIFT_HALL.area), ("7.9 m2", COMMON_HALL.area)):
        for r in page.search_for(old):
            strip_rects(doc, page, [r + (-0.5, -0.5, 0.5, 0.5)])
            P.enpt((r.x0 + r.x1) / 2, r.y1 - 1.6, "%.1f m2" % a, size=7.5, bold=True, align='c')
    if pn == 3: P.glassrect(5.82, 4.98, 8.83, 5.18, 'glass')
    P.commit()
    tf, tr = terraces(P, G)
    # side notes (replace the old terrace notes)
    strip_rects(doc, page, [fitz.Rect(40, 515, 345, 550), fitz.Rect(1688, 515, 1878, 550)])
    P.fapt(330, 528, "تراس جلو سرپوشیده (جزو مفید) – دک چوبی و فلاورباکس – %.1f m2" % tf, size=7.4, align='r')
    P.enpt(330, 539, "COVERED FRONT TERRACE (IN NET AREA) - DECK + FLOWER BOXES - %.1f m2" % tf, size=5.0, align='r')
    P.fapt(1874, 528, "فلاورباکس عقب (غیرقابل تردد) – %.1f m2" % tr, size=7.4, align='r')
    P.enpt(1874, 539, "REAR FLOWER LEDGE (NOT WALKABLE) - %.1f m2" % tr, size=5.0, align='r')
    items = [('c', k, fa_, en_) for k, fa_, en_ in FL_LEG[pn]] + [('c', 'pub', "پذیرش و انتظار", "RECEPTION / WAITING"), ('c', 'cir', "راهرو", "CORRIDOR"),
             ('c', 'core', "لابی آسانسور و راهرو مشاع", "LIFT LOBBY / COMMON HALL"), ('c', 'wc', "سرویس بهداشتی", "WC"),
             ('c', 'deck', "تراس – کف دک چوبی", "TERRACE - TIMBER DECK"), ('c', 'plant', "فلاورباکس و گل‌کاری", "FLOWER BOX / PLANTING"),
             ('g', 'glass', "پارتیشن شیشه سکوریت شفاف", "CLEAR TEMPERED GLASS"), ('g', 'frost', "شیشه سکوریت مات (حریم)", "FROSTED GLASS (PRIVACY)"),
             ('g', 'fire', "شیشه ضدحریق سکوریت EI60 باکس پله", "FIRE-RATED GLASS EI60 - STAIR")]
    hlegend(P, 72, 1512, items, cols=7, colw=257)
    P.commit()
    # areas
    rooms = floor_area_rows(pn)
    core = 7.7 + 7.9
    lifts = STAIR_LIFT.area
    net = sum(a for _, _, a in rooms)
    rooms = rooms + [("تراس جلو (سرپوشیده)", "FRONT TERRACE (COVERED)", tf)]
    AREAS[{3: 'F1', 4: 'F2', 5: 'F3', 6: 'F4'}[pn]] = dict(rows=rooms, net=net + tf, core=lifts, gross=G['enclosed'].area,
                                                         inner=[("فلاورباکس عقب", "REAR FLOWER LEDGE", tr)], open=[], parking=0)
    print("floor F page", pn, "glass", n, "terrace front %.1f rear %.1f" % (tf, tr))
def terraces(P, G):
    tf = tr = 0.0
    for t in G['terr']:
        front = t.bounds[2] < 5
        skin = LineString(G['fl'] if front else G['rl'])
        depth = t.area / max(0.1, t.bounds[3] - t.bounds[1])
        if front: tf += t.area
        else: tr += t.area
        boards(P, t, vertical=True)
        band = t if depth < 0.85 else t.intersection(skin.buffer(0.62, cap_style=2))
        gpoly(P, band, fill=COL['plant'], color=LEAF, width=0.45)
        flowers_in(P, band, vertical=True, step=0.30, seed=int(t.bounds[1] * 7))
        gpoly(P, t, fill=None, color=(0.45, 0.32, 0.18), width=0.5)
        if depth >= 0.85:   # potted trees on the deck where it is deep enough
            free = t.difference(band.buffer(0.05))
            y = t.bounds[1] + 1.6
            while y < t.bounds[3] - 1.0:
                seg = parts_lines(free.intersection(LineString([(t.bounds[0] - 1, y), (t.bounds[2] + 1, y)])))
                if seg:
                    a, b = seg[0][0], seg[0][-1]
                    if abs(b[0] - a[0]) > 0.55: shrub(P, (a[0] + b[0]) / 2, y, min(0.30, abs(b[0] - a[0]) / 2 - 0.04))
                y += 2.6
    return tf, tr
FL_AREA_POS = [('ROOM 1 - UNIT A', 23.6), ('WAITING - UNIT A', 27.2), ('ROOM 2 - UNIT A', 21.9), ('ROOM 3 - UNIT A', 26.9), ('ROOM 4 - UNIT A', 17.6),
               ('WC-A', 2.6), ('ROOM 1 - UNIT B', 15.7), ('WAITING - UNIT B', 19.1), ('ROOM 2 - UNIT B', 10.9), ('ROOM 3 - UNIT B', 34.8),
               ('WC-B', 3.1), ('SERVICE', 3.3)]
def floor_area_rows(pn):
    cfg = FLOORS[pn]['rooms']; rows = []
    rp = floor_rooms(pn)
    cirA = Polygon(rp[3][0]).area; cirB = Polygon(rp[10][0]).area
    ua = cfg and FLOORS[pn]['units'][0].split('\n')[1]; ub = FLOORS[pn]['units'][1].split('\n')[1]
    for key, a in FL_AREA_POS:
        if key == 'WC-A': rows.append(("سرویس بهداشتی – واحد الف", "WC - UNIT A", a)); continue
        if key == 'WC-B': rows.append(("سرویس بهداشتی – واحد ب", "WC - UNIT B", a)); continue
        fa_, en_ = cfg[key]
        fa_ = fa_.replace('\n', ' ')
        if key.startswith('WAITING'): fa_ += " – واحد " + ("الف" if key.endswith('A') else "ب")
        rows.append((fa_, en_, a))
        if key == 'ROOM 4 - UNIT A': rows.append(("راهرو – واحد الف", "CORRIDOR - UNIT A", cirA))
    rows.insert(len(rows) - 1, ("راهرو – واحد ب", "CORRIDOR - UNIT B", cirB))
    rows.append(("هال آسانسور و راهرو مشاع", "LIFT LOBBY + COMMON HALL", LIFT_HALL.area + COMMON_HALL.area))
    return rows

# ================================================================== 5. roof garden + cafe
LIFT_HALL = box(5.82, 2.66, 9.43, 4.98).difference(box(9.23, 2.66, 9.43, 2.99))
COMMON_HALL = box(9.43, 2.99, 13.93, 4.98)
STAIR_LIFT = box(4.88, -0.23, 9.43, 2.66).union(box(9.43, -0.23, 14.13, 2.99))     # stair + lift box (only non-net part)
HEAD = box(4.87, -0.23, 14.13, 5.18)
CAFE = box(5.22, 5.18, 13.92, 9.80)
MEPY = box(14.13, 0.27, 19.55, 7.77)
WCR = box(12.30, 5.18, 13.92, 6.73)
def build_roof(doc):
    pn = 7; page = doc[pn]; X5 = F_X5[pn]; S = S50; YA = YA50
    G = geom.floor_geom(page, X5, YA, S)
    W, Dk, C = G['walls'], G['dark'], G['cols']
    inner = G['enclosed'].difference(Dk.buffer(0.01)).difference(W.buffer(0.005)).difference(C)
    inner = max(parts(inner), key=lambda q: q.area)
    stair_door_west(doc, pn, X5, 'r')
    fl = LineString(G['fl']); rl = LineString(G['rl'])
    # planting bands along the parapets
    band_f = inner.intersection(fl.buffer(1.05, cap_style=2)).intersection(box(-3, 5.18, 30, 30))
    band_d = inner.intersection(box(-3, 14.45, 30, 30))
    band_r = inner.intersection(rl.buffer(0.95, cap_style=2)).intersection(box(-3, 7.97, 30, 30))
    plant = unary_union([band_f, band_d, band_r]).difference(CAFE)
    garden = inner.intersection(box(-3, -1, 4.87, 5.18))
    deck = inner.difference(HEAD).difference(CAFE).difference(MEPY.buffer(0.21)).difference(garden).difference(plant)
    deck = unary_union([q for q in parts(deck) if q.area > 0.6])
    # --- clean the old texts (ROOF labels + TOS level inside the cafe)
    t = strip_rects(doc, page, [mrect(X5, YA, S, *r) for r in ((7.4, 9.9, 8.1, 10.6), (16.5, 3.5, 17.2, 4.2), (9.3, 8.4, 10.3, 8.7))])
    k = del_paths_in(doc, page, [mrect(X5, YA, S, 8.95, 8.33, 10.35, 8.80)])
    def tint(P):
        gpoly(P, garden, fill=COL['lawn'], color=None); gpoly(P, deck, fill=COL['deck'], color=None)
        gpoly(P, plant, fill=COL['plant'], color=None); P.rect(*CAFE.bounds, fill=COL['cafe'], color=None)
        P.rect(14.23, 0.37, 19.45, 7.67, fill=COL['mepy'], color=None)
    underlay(page, X5, YA, S, tint)
    P = Plan(page, X5, YA, S, lambda y: 0)
    boards(P, deck, step=0.15, vertical=False)
    gpoly(P, plant, fill=None, color=LEAF, width=0.5)
    flowers_in(P, band_d.difference(CAFE), vertical=False, step=0.34, seed=3)
    for q in parts(band_f): flowers_in(P, q, vertical=True, step=0.34, seed=5)
    for q in parts(band_r): flowers_in(P, q, vertical=True, step=0.34, seed=9)
    for (x, y) in ((0.2, 6.6), (0.25, 9.3), (0.2, 12.1), (3.6, 14.85), (8.8, 14.85), (13.6, 14.85), (18.9, 14.6), (18.95, 11.2)):
        if inner.contains(Point(x, y)): shrub(P, x, y, 0.36)
    # --- lawn garden (front-left): tree, stepping stones, benches
    tree(P, 1.55, 2.75, 1.05)
    for i, (x, y) in enumerate(((4.55, 5.55), (4.05, 4.85), (3.55, 4.15), (3.20, 3.40), (3.05, 2.55), (3.10, 1.70))):
        P.rect(x - 0.24, y - 0.17, x + 0.24, y + 0.17, fill=(0.90, 0.89, 0.86), color=(0.5, 0.5, 0.5), width=0.3, radius=0.4)
    P.rect(3.80, 0.55, 4.55, 2.45, fill=(0.78, 0.62, 0.42), color=BLK, width=0.45, radius=0.08)
    P.rect(0.60, 4.30, 2.60, 4.85, fill=(0.78, 0.62, 0.42), color=BLK, width=0.45, radius=0.08)
    P.fa(2.0, 1.05, "باغچه و چمن", size=7.0, color=(0.15, 0.40, 0.12)); P.en(2.0, 0.78, "LAWN GARDEN", size=4.8)
    # --- cafe: glass walls, doors, WC
    P.begin()
    P.vw(5.22, 5.18, 9.80, t=0.10, kind='glass', doors=[(6.05, 7.05, 'a', -1, 'slide')])
    P.hw(9.80, 5.22, 13.92, t=0.10, kind='glass', doors=[(8.20, 9.60, 'a', 1, 'slide'), (11.25, 12.45, 'a', 1, 'slide')])
    P.vw(14.02, 5.18, 6.44, t=0.20, ext=False)
    P.vw(13.92, 8.02, 9.80, t=0.10, kind='glass')
    P.hw(6.73, 12.30, 13.92, t=0.10, doors=[(12.55, 13.30, 'a', 1)])
    P.vw(12.30, 5.18, 6.73, t=0.10)
    P.draw_walls()
    P.door('h', 5.08, 5.95, 8.70, kind='slide', swing=1)
    P.wc(13.55, 5.30, 'up'); P.sink(12.75, 5.45, 0.42, 0.32)
    P.fa(12.95, 6.15, "WC", size=5.2)
    wood = (0.62, 0.42, 0.26)
    P.rect(9.10, 5.20, 12.20, 5.78, fill=(0.93, 0.92, 0.90), color=BLK, width=0.45)
    P.rect(10.55, 5.30, 11.05, 5.68, fill=BLK, color=None); P.sink(9.70, 5.49, 0.40, 0.30)
    P.rect(9.10, 6.70, 11.65, 7.25, fill=wood, color=BLK, width=0.5)
    for x in (9.45, 10.05, 10.65, 11.25): P.circle(x, 7.62, 0.20, fill=WHITE, color=BLK, width=0.35)
    P.fa(10.4, 6.25, "بار و آماده‌سازی", size=5.0, bold=False)
    for x in (6.05, 7.45, 10.35, 13.10):
        P.chair(x, 8.32, 0.40); P.chair(x, 9.28, 0.40); P.circle(x, 8.80, 0.30, fill=WHITE, color=BLK, width=0.4)
    for y in (7.25,):
        for x in (6.20, 7.90):
            P.chair(x - 0.55, y, 0.40); P.chair(x + 0.55, y, 0.40); P.circle(x, y, 0.30, fill=WHITE, color=BLK, width=0.4)
    acafe = CAFE.area - WCR.area
    P.fa(7.05, 6.25, "کافه بام", size=11, color=(0.45, 0.22, 0.08)); P.en(7.05, 5.93, "ROOF CAFE  %.1f m2" % acafe, size=5.6, bold=True)
    # --- pergola over the north deck + outdoor seating
    P.rect(5.22, 9.90, 13.92, 12.85, fill=None, color=(0.45, 0.30, 0.18), width=0.9)
    x = 5.42
    while x < 13.9: P.line(x, 9.90, x, 12.85, color=(0.55, 0.38, 0.22), width=0.35); x += 0.40
    for (px, py) in ((5.22, 9.90), (13.92, 9.90), (5.22, 12.85), (13.92, 12.85), (9.57, 12.85)): P.rect(px - 0.1, py - 0.1, px + 0.1, py + 0.1, fill=BLK, color=None)
    for xx in (6.6, 9.57, 12.5): table_set(P, xx, 11.35, 0.42, 4)
    P.fa(9.57, 13.30, "پرگولا و نشیمن روباز", size=6.6); P.en(9.57, 13.02, "PERGOLA + OPEN-AIR SEATING (TIMBER DECK)", size=4.6)
    for (xx, yy) in ((2.4, 11.6), (16.4, 10.2), (16.6, 12.9)): table_set(P, xx, yy, 0.40, 4, umb=1.15)
    # lounge on the west deck
    P.rect(0.90, 6.10, 1.55, 8.90, fill=(0.88, 0.82, 0.74), color=BLK, width=0.45, radius=0.1)
    P.rect(1.55, 8.30, 3.60, 8.90, fill=(0.88, 0.82, 0.74), color=BLK, width=0.45, radius=0.1)
    P.rect(2.20, 6.80, 3.10, 7.70, fill=(0.62, 0.42, 0.26), color=BLK, width=0.4, radius=0.08)
    P.fa(2.9, 6.05, "نشیمن لانژ", size=5.6, bold=False)
    # --- MEP yard (behind the existing wall)
    P.begin(); P.vw(14.02, 4.98, 5.18, t=0.20, ext=False); P.draw_walls()
    P.rect(15.80, 7.77, 16.80, 7.97, fill=WHITE, color=None); P.door('h', 7.87, 15.80, 16.80, swing=1)
    for x0 in (14.8, 16.1, 17.4): P.xbox(x0, 0.75, x0 + 1.0, 1.75)
    for cx in (15.4, 16.9, 18.4): P.circle(cx, 5.85, 0.55, fill=(0.85, 0.90, 0.96), color=BLK, width=0.45)
    P.rect(14.6, 2.6, 18.9, 3.9, fill=(0.75, 0.82, 0.92), color=BLK, width=0.4)
    for i in range(1, 6): P.line(14.6 + i * 0.72, 2.6, 14.6 + i * 0.72, 3.9, width=0.2)
    P.fa(16.9, 4.65, "فضای تأسیسات بام", size=8.0); P.en(16.9, 4.33, "ROOF MEP YARD - CONDENSERS / TANKS / SOLAR", size=4.6)
    P.en(16.9, 4.08, "%.1f m2" % MEPY.area, size=5.0, bold=True)
    # --- titles
    adeck = sum(q.area for q in parts(deck)); aplant = sum(q.area for q in parts(plant)); agard = sum(q.area for q in parts(garden))
    P.fa(16.2, 14.0, "روف گاردن (باغ بام)", size=12, color=(0.12, 0.40, 0.12)); P.en(16.2, 13.62, "ROOF GARDEN", size=6.4, bold=True)
    P.level(1.2, 13.25, "TOD +22.95 (DECK)")
    P.commit()
    items = [('c', 'cafe', "کافه بام (شیشه‌ای)", "ROOF CAFE (GLAZED)"), ('c', 'deck', "دک چوبی و نشیمن", "TIMBER DECK / SEATING"),
             ('c', 'lawn', "چمن و باغچه", "LAWN GARDEN"), ('c', 'plant', "فلاورباکس و گیاهان", "PLANTERS / FLOWER BEDS"),
             ('c', 'mepy', "فضای تأسیسات بام", "ROOF MEP YARD"), ('c', 'core', "خرپشته پله و آسانسور", "STAIR + LIFT HEADHOUSE"),
             ('g', 'glass', "دیوار شیشه‌ای سکوریت دوجداره", "DOUBLE-GLAZED TEMPERED GLASS")]
    hlegend(P, 72, 1512, items, cols=7, colw=257, title_fa="راهنمای روف گاردن و کافه", title_en="ROOF GARDEN & CAFE KEY")
    # notes on the left margin
    notes(P, 72, 570, 165, "یادداشت‌های بام",
          ["بار خاک، دک و کافه با محاسبات سازه کنترل شود.",
           "عایق دولایه + لایه ضدریشه و زهکش زیر باغچه.",
           "دک روی پایه قابل‌تنظیم؛ کف‌شوی‌ها در دسترس.",
           "نرده شیشه‌ای روی جان‌پناه تا ۱.۱۰ متر از کف دک.",
           "کافه: اسکلت سبک فلزی + شیشه دوجداره Low-E."],
          ["Soil / deck / cafe loads: structural check.",
           "Waterproofing + root barrier + drainage.",
           "Deck on pedestals; roof drains accessible.",
           "Glass balustrade 1.10 m above deck."], size=5.6)
    P.commit()
    head = HEAD.area
    AREAS['R'] = dict(rows=[("کافه بام (بدون سرویس)", "ROOF CAFE", acafe), ("سرویس بهداشتی کافه", "CAFE WC", WCR.area - 0.25),
                            ("هال آسانسور و پاگرد پله بام", "ROOF LIFT LOBBY + STAIR LANDING", LIFT_HALL.area + COMMON_HALL.area)],
                      net=0.0, core=STAIR_LIFT.intersection(HEAD).area, gross=head + CAFE.area,
                      open=[("دک چوبی و نشیمن روباز", "TIMBER DECK", adeck), ("چمن و باغچه", "LAWN GARDEN", agard),
                            ("فلاورباکس و گیاهان", "PLANTERS", aplant), ("فضای تأسیسات بام", "MEP YARD", MEPY.area)], parking=0)
    print("roof: texts", t, "paths", k, "deck %.1f plant %.1f garden %.1f cafe %.1f" % (adeck, aplant, agard, acafe))

# ================================================================== 6. basements (areas only)
xin = lambda y: -4.53 + 0.1145 * y
BAS_GROSS = Polygon([(xin(-0.2) - 0.3, -0.2), (24.85, -0.2), (24.85, 15.6), (xin(15.6) - 0.3, 15.6)])
BAS_INT = Polygon([(xin(0.1), 0.1), (24.55, 0.1), (24.55, 15.3), (xin(15.3), 15.3)])
B_CORE = unary_union([box(4.62, 0.0, 9.43, 2.66), box(9.43, 0.0, 14.13, 3.0)])
def basement_areas(A4, A1):
    st = [box(2.12, 0.10, 4.62, 5.11), box(-2.88, 5.02, 2.12, 7.52), box(-2.89, 7.52, 2.11, 10.02), box(-2.68, 10.02, 2.32, 12.52),
          box(-2.40, 12.52, 2.60, 15.02), box(19.55, 5.10, 24.55, 7.43), box(19.55, 2.76, 24.55, 5.10), box(19.55, 0.43, 24.55, 2.76)]
    stalls = unary_union(st).area
    core = B_CORE.area
    for key, ramp, rooms in (('B2', unary_union([box(7.60, 11.50, 24.70, 15.00), box(7.60, 7.99, 17.45, 11.50)]).intersection(BAS_INT),
                              [("موتورخانه پمپ آتش‌نشانی و آبرسانی", "PUMP ROOM", Polygon([(xin(0.1), 0.1), (1.07, 0.1), (1.07, 4.52), (xin(4.52), 4.52)]).area)]),
                             ('B3', box(8.30, 11.51, 17.45, 15.03),
                              [("اتاق گازهای طبی (اکسیژن)", "MEDICAL GAS ROOM", Polygon([(xin(0.1), 0.1), (-0.21, 0.1), (-0.21, 2.24), (xin(2.24), 2.24)]).area),
                               ("انبار مرکزی", "CENTRAL STORE", Polygon([(xin(2.36), 2.36), (-0.21, 2.36), (-0.21, 4.52), (xin(4.52), 4.52)]).area),
                               ("پیش‌ورودی", "VESTIBULE", box(-0.09, 0.1, 1.07, 4.52).area)])):
        rsum = sum(a for _, _, a in rooms)
        aisle = BAS_INT.area - stalls - ramp.area - core - rsum
        AREAS[key] = dict(rows=[("جای پارک (۸ عدد)", "PARKING SPACES (8)", stalls), ("مسیر دسترسی و مانور", "DRIVE AISLE", aisle),
                                ("رمپ", "RAMP", ramp.area)] + rooms, net=0.0, excl=True, core=core,
                          inner=[("پارکینگ، مسیر، رمپ و تأسیسات", "PARKING / AISLE / RAMP / PLANT", stalls + aisle + ramp.area + rsum)],
                          gross=BAS_GROSS.area, open=[], parking=8)
    a4 = sum(v for v in A4.values() if v)
    AREAS['B4'] = dict(rows=[("فضاهای مرکز تصویربرداری (جدول فضاها)", "IMAGING CENTRE ROOMS (SEE SCHEDULE)", a4),
                             ("راهرو، لابی آسانسور و گردش", "CORRIDORS / LIFT LOBBY / CIRCULATION", BAS_INT.area - a4 - core)],
                       net=BAS_INT.area - core, core=core, gross=BAS_GROSS.area, open=[], parking=0)
    a1 = sum(v for v in A1.values() if v)
    g1 = Polygon([(xin(-0.2) - 0.3, -0.2), (20.05, -0.2), (20.05, 15.6), (xin(15.6) - 0.3, 15.6)])
    i1 = Polygon([(xin(0.1), 0.1), (19.75, 0.1), (19.75, 15.3), (xin(15.3), 15.3)])
    yard = box(19.75, -0.17, 24.55, 15.0)
    AREAS['B1'] = dict(rows=[("فضاهای آزمایشگاه (جدول فضاها)", "LABORATORY ROOMS (SEE SCHEDULE)", a1),
                             ("ورودی، لابی آسانسور و راهرو", "ENTRANCE / LIFT LOBBY / CIRCULATION", i1.area - a1 - core)],
                       net=i1.area - core, core=core, gross=g1.area,
                       open=[("حیاط پشتی، رمپ و ۳ پارکینگ روباز", "REAR YARD + RAMP + 3 OPEN PARKING", yard.area)], parking=3)

# ================================================================== 7. area tables
FINFO = [  # key, page, fa, en, level, use_fa, use_en
 ('R', 7, "بام (روف گاردن)", "ROOF (ROOF GARDEN)", "+22.80", "روف گاردن + کافه بام", "ROOF GARDEN + CAFE"),
 ('F4', 6, "طبقه چهارم", "4TH FLOOR", "+18.80", "کلینیک کاشت مو و پوست", "HAIR & SKIN CLINIC"),
 ('F3', 5, "طبقه سوم", "3RD FLOOR", "+14.80", "کلینیک جراحی محدود و لاغری", "DAY-SURGERY & SLIMMING"),
 ('F2', 4, "طبقه دوم", "2ND FLOOR", "+10.80", "کلینیک زیبایی", "BEAUTY CLINIC"),
 ('F1', 3, "طبقه اول", "1ST FLOOR", "+6.80", "کلینیک دندانپزشکی تخصصی", "SPECIALIST DENTAL"),
 ('G', 2, "همکف", "GROUND FLOOR", "+1.20", "تجاری (داروخانه و فروشگاه)", "COMMERCIAL"),
 ('B1', 1, "زیرزمین اول (۱-)", "BASEMENT -1", "-1.80", "آزمایشگاه تشخیص طبی", "MEDICAL LABORATORY"),
 ('B2', 1, "زیرزمین دوم (۲-)", "BASEMENT -2", "-5.70", "پارکینگ + موتورخانه پمپ", "PARKING + PUMP ROOM"),
 ('B3', 0, "زیرزمین سوم (۳-)", "BASEMENT -3", "-8.60", "پارکینگ + گازهای طبی و انبار", "PARKING + MED. GAS / STORE"),
 ('B4', 0, "زیرزمین چهارم (۴-)", "BASEMENT -4", "-12.60", "مرکز تصویربرداری پزشکی", "MEDICAL IMAGING CENTRE")]
def area_table(P, x0, y0, w, key, two=False):
    A = AREAS[key]; info = [f for f in FINFO if f[0] == key][0]
    sh = P.sh; rh = 11.2 if two else 12.4; gap = 10
    cw = (w - gap) / 2 if two else w
    P.fapt(x0 + w, y0 + 12, "جدول سطوح – " + info[2], size=10, align='r'); P.enpt(x0, y0 + 11, "AREA SCHEDULE - " + info[3], size=6.2, bold=True)
    rh = 10.9 if two else 12.4
    cols = [x0 + w - cw, x0] if two else [x0]
    ys = {}
    for cx in cols:
        y = y0 + 18
        sh.draw_line(fitz.Point(cx, y), fitz.Point(cx + cw, y)); sh.finish(color=BLK, width=0.8)
        P.fapt(cx + cw - 2, y + 9.5, "فضا" if cx == cols[0] else "جمع‌بندی", size=6.4, align='r'); P.enpt(cx + 2, y + 8.6, "m2", size=5.4, bold=True)
        y += 12.5; sh.draw_line(fitz.Point(cx, y), fitz.Point(cx + cw, y)); sh.finish(color=BLK, width=0.5)
        ys[cx] = y
    def row(cx, fa_, en_, a, bold=False, fill=None, line=(0.62, 0.62, 0.62), fmt="%.1f"):
        y = ys[cx]
        if fill: sh.draw_rect(fitz.Rect(cx, y, cx + cw, y + rh)); sh.finish(fill=fill, color=None)
        P.fapt(cx + cw - 2, y + rh * 0.72, fa_, size=5.8 if two else 6.2, align='r', bold=bold)
        P.enpt(cx + 30, y + rh * 0.68, en_, size=3.3 if two else 3.9)
        P.enpt(cx + 2, y + rh * 0.70, fmt % a, size=5.6, bold=True)
        y += rh; sh.draw_line(fitz.Point(cx, y), fitz.Point(cx + cw, y)); sh.finish(color=line, width=0.25)
        ys[cx] = y
    c1 = cols[0]; c2 = cols[-1]
    for fa_, en_, a in A['rows']: row(c1, fa_, en_, a)
    if A.get('excl'):
        row(c2, "مساحت مفید (پارکینگ – منظور نمی‌شود)", "NET USEFUL AREA (PARKING - EXCLUDED)", 0.0, True, (0.93, 0.95, 0.99))
        inner = sum(a for _, _, a in A.get('inner', []))
        for fa_, en_, a in A.get('inner', []): row(c2, fa_, en_, a)
        row(c2, "راه‌پله و باکس آسانسور", "STAIR + LIFT BOX", A['core'])
        row(c2, "دیوارها و ستون‌ها (تقریبی)", "WALLS & COLUMNS (APPROX.)", max(0.0, A['gross'] - inner - A['core']))
    else:
        row(c2, "جمع مساحت مفید", "TOTAL NET AREA", A['net'], True, (0.93, 0.95, 0.99))
        row(c2, "راه‌پله و باکس آسانسور (غیرمفید)", "STAIR + LIFT BOX (NOT NET)", A['core'])
    row(c2, "زیربنای ناخالص طبقه", "GROSS FLOOR AREA", A['gross'], True, (0.99, 0.95, 0.80), line=BLK)
    for fa_, en_, a in A['open']: row(c2, fa_ + " (روباز)", en_ + " (OPEN)", a, False, (0.90, 0.96, 0.88))
    if A['parking']: row(c2, "تعداد پارکینگ", "PARKING SPACES", A['parking'], True, fmt="%d")
    for cx in cols:
        sh.draw_line(fitz.Point(cx, ys[cx]), fitz.Point(cx + cw, ys[cx])); sh.finish(color=BLK, width=0.8)
    yb = max(ys.values())
    P.enpt(x0, yb + 8, "Areas in m2; parking floor - not counted in net useful area." if A.get('excl') else "Areas in m2; net = gross minus stair + lift box only (walls, columns, lift lobby, common hall, covered terraces included).", size=3.8)
    return yb + 10
def finalize_net():
    for k, A in AREAS.items():
        if A.get('excl'): continue
        A['rows'] = A['rows'] + A.pop('inner', [])
        w = A['gross'] - A['core'] - sum(a for _, _, a in A['rows'])
        assert w > -0.6, (k, w)
        A['rows'].append(("دیوارها، ستون‌ها و تیغه‌ها", "WALLS, COLUMNS, PARTITIONS", max(0.0, w)))
        A['net'] = A['gross'] - A['core']
def area_tables(doc):
    finalize_net()
    pos = {'B3': (0, 75, 290, 365, False), 'B4': (0, 75, 918, 365, False), 'B1': (1, 75, 290, 365, False), 'B2': (1, 75, 918, 365, False)}
    for k, pn in (('G', 2), ('F1', 3), ('F2', 4), ('F3', 5), ('F4', 6), ('R', 7)): pos[k] = (pn, 1886, 308, 427, True)
    for key, (pn, x0, y0, w, two) in pos.items():
        P = Plan(doc[pn], 0, 0, 1, lambda y: 0)
        yb = area_table(P, x0, y0, w, key, two); P.commit()
        assert not two or yb < 552, (key, yb)
    print("area tables:", ", ".join("%s %.0f" % (k, AREAS[k]['gross']) for k in pos))

# ================================================================== 8. cover sheet
def cover(doc, hero=None, tpl=3):
    doc.fullcopy_page(tpl)
    cp = doc.page_count - 1; page = doc[cp]
    for r in (fitz.Rect(68, 68, 1876, 1612), fitz.Rect(1882, 68, 2380, 1196)):
        page.add_redact_annot(r, fill=False)
    page.apply_redactions(images=fitz.PDF_REDACT_IMAGE_REMOVE, graphics=fitz.PDF_REDACT_LINE_ART_REMOVE_IF_COVERED, text=fitz.PDF_REDACT_TEXT_REMOVE)
    # title block: drawing title / scale / sequence / sheet
    tb = [s for s in spans(page) if s[0].y0 > 1196 and s[0].x0 > 1880]
    kill = [r for r, f, z, t in tb if t in ("FIRST FLOOR PLAN", "SCALE  1:50", "SCALE 1:50", "104", "4/22") or (f.startswith('Vazir') and 1470 < r.y0 < 1530)]
    for r in kill: page.add_redact_annot(r + (-0.5, -0.5, 0.5, 0.5), fill=(1, 1, 1))
    page.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE, graphics=fitz.PDF_REDACT_LINE_ART_NONE, text=fitz.PDF_REDACT_TEXT_REMOVE)
    P = Plan(page, 0, 0, 1, lambda y: 0)
    for r, f, z, t in tb:
        if t == "FIRST FLOOR PLAN": P.enpt(r.x0, r.y1 - 1.6, "COVER SHEET - OVERALL AREA SCHEDULE", size=z * 0.95)
        elif t.startswith("SCALE") and "1:50" in t: P.enpt(r.x0, r.y1 - 1.6, "SCALE  -", size=z * 0.95, bold=True)
        elif t == "104": P.enpt((r.x0 + r.x1) / 2, r.y1 - 1.6, "100", size=z, align='c')
        elif t == "4/22": P.enpt((r.x0 + r.x1) / 2, r.y1 - 1.6, "0/22", size=z, align='c')
    P.fapt(2310, 1495, "روکش – جدول کلی سطوح", size=13.6, align='r')
    # ---- heading
    P.fapt(1840, 150, "ساختمان پزشکان پردیس – فاز ۲", size=34, align='r')
    P.enpt(110, 140, "PARDIS PHYSICIANS BUILDING - PHASE 2", size=22, bold=True)
    P.fapt(1840, 196, "کارفرما: شرکت عمران بتن راهیل", size=17, align='r', color=(0.05, 0.18, 0.55))
    P.enpt(110, 172, "EMPLOYER: OMRAN BETON RAHIL Co.", size=12, bold=True, color=(0.05, 0.18, 0.55))
    P.enpt(110, 192, "ARCHITECTURAL PLANS & USES - REV G", size=10)
    P.sh.draw_line(fitz.Point(100, 212), fitz.Point(1850, 212)); P.sh.finish(color=BLK, width=1.4)
    # ---- overall table
    cols = [("طبقه", "FLOOR", 230), ("تراز", "LEVEL", 80), ("کاربری", "USE", 330), ("زیربنای ناخالص", "GROSS m2", 125), ("مساحت مفید", "NET m2", 115),
            ("تراس / حیاط / بام باز", "OPEN AREAS m2", 145), ("پارکینگ", "PARKING", 80)]
    W = sum(c[2] for c in cols); xr = 1850; x0 = xr - W; y = 262
    P.fapt(xr, y - 14, "جدول کلی سطوح ساختمان", size=18, align='r'); P.enpt(x0, y - 16, "OVERALL AREA SCHEDULE", size=11, bold=True)
    sh = P.sh; hdr = 34; rh = 30
    sh.draw_rect(fitz.Rect(x0, y, xr, y + hdr)); sh.finish(fill=(0.16, 0.24, 0.40), color=BLK, width=0.8)
    cx = xr
    for fa_, en_, w in cols:
        P.fapt(cx - w / 2, y + 16, fa_, size=10.5, align='c', color=WHITE); P.enpt(cx - w / 2, y + 28, en_, size=6.5, bold=True, align='c', color=WHITE)
        cx -= w
    y += hdr
    tot = {'ag': [0, 0, 0, 0], 'bg': [0, 0, 0, 0]}
    usec = {'R': (0.86, 0.94, 0.80), 'F4': COL['med'], 'F3': COL['surg'], 'F2': COL['beau'], 'F1': COL['med'], 'G': COL['ret'], 'B1': COL['lab'],
            'B2': COL['stall'], 'B3': COL['stall'], 'B4': COL['img']}
    def cells(vals, fill=None, bold=False, sz=10):
        nonlocal y
        if fill: sh.draw_rect(fitz.Rect(x0, y, xr, y + rh)); sh.finish(fill=fill, color=None)
        cx = xr
        for (fa_, en_, w), v in zip(cols, vals):
            if isinstance(v, tuple):
                P.fapt(cx - 8, y + 14, v[0], size=sz, align='r', bold=bold); P.enpt(cx - 8, y + 25, v[1], size=6.0, align='r')
            else: P.enpt(cx - w / 2, y + 19, v, size=sz, bold=True, align='c')
            cx -= w
        y += rh; sh.draw_line(fitz.Point(x0, y), fitz.Point(xr, y)); sh.finish(color=(0.55, 0.55, 0.55), width=0.4)
    for key, pn, fa_, en_, lev, ufa, uen in FINFO:
        A = AREAS[key]; op = sum(a for _, _, a in A['open'])
        t = tot['bg' if key.startswith('B') else 'ag']
        t[0] += A['gross']; t[1] += A['net']; t[2] += op; t[3] += A['parking']
        sh.draw_rect(fitz.Rect(xr - 10, y + 4, xr - 4, y + rh - 4)); sh.finish(fill=usec[key], color=BLK, width=0.3)
        cells([(fa_, en_), lev, (ufa, uen), "%.1f" % A['gross'], ("-" if A.get('excl') else "%.1f" % A['net']), ("%.1f" % op) if op else "-", str(A['parking']) if A['parking'] else "-"])
    sh.draw_line(fitz.Point(x0, y), fitz.Point(xr, y)); sh.finish(color=BLK, width=1.0)
    for k, fa_, en_ in (('ag', "جمع طبقات روی زمین", "ABOVE GROUND TOTAL"), ('bg', "جمع زیرزمین‌ها", "BELOW GROUND TOTAL")):
        t = tot[k]
        cells([(fa_, en_), "", "", "%.1f" % t[0], "%.1f" % t[1], "%.1f" % t[2], str(t[3]) if t[3] else "-"], fill=(0.94, 0.95, 0.98), bold=True)
    T = [tot['ag'][i] + tot['bg'][i] for i in range(4)]
    cells([("جمع کل ساختمان", "BUILDING TOTAL"), "", "", "%.1f" % T[0], "%.1f" % T[1], "%.1f" % T[2], str(T[3])], fill=(0.99, 0.93, 0.70), bold=True, sz=11.5)
    sh.draw_rect(fitz.Rect(x0, 262, xr, y)); sh.finish(color=BLK, width=1.2)
    cx = xr
    for fa_, en_, w in cols[:-1]:
        cx -= w; sh.draw_line(fitz.Point(cx, 262), fitz.Point(cx, y)); sh.finish(color=(0.55, 0.55, 0.55), width=0.4)
    P.commit(); sh = P.sh
    yb = y + 18
    for i, t in enumerate(["مساحت مفید = زیربنای ناخالص منهای راه‌پله و باکس آسانسور؛ دیوارها، ستون‌ها، هال آسانسور، راهرو مشاع و تراس‌های سرپوشیده جزو مفید است.",
                           "طبقات ۲- و ۳- (پارکینگ و تأسیسات) جزو مساحت مفید منظور نشده‌اند؛ حیاط پشتی و بام روباز جدا از زیربنا آمده است.",
                           "مساحت‌ها از روی نقشه‌های معماری محاسبه شده و تقریبی است؛ قبل از اقدام برای پروانه با نقشه برداری و DWG نهایی کنترل شود.",
                           "پارکینگ: ۳ عدد در حیاط پشتی طبقه ۱- (P1-P3)، ۸ عدد در طبقه ۲- (P4-P11)، ۸ عدد در طبقه ۳- (P12-P19)."]):
        P.fapt(xr, yb + i * 15, t, size=8.4, align='r', bold=False)
    P.enpt(x0, yb + 63, "Net = gross minus stair + lift box only (walls, columns, lift lobby, common hall, covered terraces in net); B-2 / B-3 parking not counted in net; open yard / roof listed separately.", size=6.4)
    # ---- stacked floor diagram
    dx0, dy0, dw = 110, 262, 520
    P.fapt(dx0 + dw, dy0 - 14, "دیاگرام کاربری طبقات", size=14, align='r'); P.enpt(dx0, dy0 - 16, "FLOOR USE DIAGRAM", size=9, bold=True)
    yy = dy0; hh = 41
    for key, pn, fa_, en_, lev, ufa, uen in FINFO:
        wfac = 0.62 if key == 'R' else (1.0 if key.startswith('B') else 0.86)
        x1 = dx0 + dw * (1 - wfac) / 2 if key != 'R' else dx0 + dw * 0.20
        sh.draw_rect(fitz.Rect(x1, yy, x1 + dw * wfac, yy + hh - 3)); sh.finish(fill=usec[key], color=BLK, width=0.7)
        P.fapt(x1 + dw * wfac - 8, yy + 17, fa_ + " – " + ufa, size=9.4, align='r')
        P.enpt(x1 + 8, yy + 31, "%s  %s  |  %.0f m2" % (en_, lev, AREAS[key]['gross']), size=6.6, bold=True)
        if key == 'G':
            yy += hh
            sh.draw_line(fitz.Point(dx0 - 30, yy - 1.5), fitz.Point(dx0 + dw + 30, yy - 1.5)); sh.finish(color=(0.35, 0.22, 0.08), width=2.4)
            P.enpt(dx0 - 30, yy + 10, "+-0.00 SIDEWALK", size=6.4, bold=True); P.fapt(dx0 + dw + 30, yy + 11, "تراز پیاده‌رو", size=7.5, align='r')
            yy += 8
        else: yy += hh
    P.commit(); sh = P.sh
    idx = [("0", "روکش – جدول کلی سطوح", "COVER - AREA SCHEDULE"), ("1-4", "زیرزمین‌های ۴- تا ۱- (هر طبقه یک شیت)", "BASEMENTS -4 TO -1, ONE SHEET EACH (1:75)"),
           ("5", "پلان همکف – تجاری", "GROUND FLOOR - COMMERCIAL"),
           ("6-9", "پلان طبقات اول تا چهارم – کلینیک‌ها", "FLOORS 1-4 - CLINICS"), ("10", "پلان بام – روف گاردن و کافه", "ROOF GARDEN + CAFE"),
           ("11-24", "نماها، برش‌ها و جزئیات", "ELEVATIONS, SECTIONS, DETAILS")]
    ys = max(y, yy) + 118
    if hero:
        r = fitz.Rect(110, ys - 16, 1430, 1590)
        P.fapt(1430, r.y0 - 10, "تصویر سه‌بعدی ساختمان", size=12, align='r'); P.enpt(110, r.y0 - 10, "3D VIEW", size=9, bold=True)
        page.insert_image(r + (0, 6, 0, 0), filename=hero, keep_proportion=True)
        xl, xr2 = 1470, 1850
        P.fapt(xr2, ys, "فهرست نقشه‌ها", size=14, align='r'); P.enpt(xl, ys, "SHEET INDEX", size=9, bold=True)
        for i, (n_, fa_, en_) in enumerate(idx):
            yy2 = ys + 26 + i * 30
            P.enpt(xr2, yy2, n_, size=9, bold=True, align='r'); P.fapt(xr2 - 34, yy2 + 1, fa_, size=9.6, align='r', bold=False)
            P.enpt(xr2 - 34, yy2 + 11, en_, size=6.4, align='r')
        P.commit()
    else:
        P.fapt(1850, ys, "فهرست نقشه‌ها", size=14, align='r'); P.enpt(110, ys, "SHEET INDEX", size=9, bold=True)
        for i, (n_, fa_, en_) in enumerate(idx):
            yy2 = ys + 24 + i * 19
            P.enpt(1850 - 40, yy2, n_, size=9, bold=True, align='r'); P.fapt(1850 - 70, yy2 + 1, fa_, size=10, align='r', bold=False); P.enpt(1100, yy2, en_, size=7.5)
        P.commit()
    doc.select([cp] + list(range(cp)))
    print("cover sheet added; total", tot, T)
