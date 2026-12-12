"""Extract 3D source data from the rev E plan PDF + facade PDF -> scene.json + textures."""
import sys, json, math, os
sys.path.insert(0, "/tmp/claude-0/s/453254569960/scratchpad/b")
import pymupdf as fitz
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from common import SRC, S100, X5B
import reve
OUT = "/tmp/claude-0/s/453254569960/scratchpad/r3d/data"; os.makedirs(OUT, exist_ok=True)
PDF = sys.argv[1] if len(sys.argv) > 1 else "/tmp/claude-0/s/453254569960/scratchpad/revF_test.pdf"
FAC = "/root/.claude/uploads/732fb8d8-f3d4-5136-a671-4eba444a6bc2/32b72345-Montazere_Nama_Faz2_ALL.pdf"
S50, YA50 = 56.693, 1194.9
BAS = (-5.2, -0.7, 25.2, 16.0); FLR = (-2.0, -0.7, 21.2, 16.2); FLG = (-2.0, -0.7, 21.9, 16.2)
PLANS = [  # key, page (rev F: cover = page 0), yA, X5, S, level, height(to slab underside), clip, fa name, en name, use fa, use en
 ("B4", 1, 1413.0, X5B, S100, -12.60, 3.65, BAS, "طبقه منفی چهار", "BASEMENT -4", "مرکز تصویربرداری پزشکی", "MEDICAL IMAGING CENTRE"),
 ("B3", 1, 648.0, X5B, S100, -8.60, 2.55, BAS, "طبقه منفی سه", "BASEMENT -3", "پارکینگ + اتاق گازهای طبی و انبار", "PARKING + MEDICAL GAS ROOM"),
 ("B2", 2, 1413.0, X5B, S100, -5.70, 3.55, BAS, "طبقه منفی دو", "BASEMENT -2", "پارکینگ + موتورخانه پمپ", "PARKING + PUMP ROOM"),
 ("B1", 2, 648.0, X5B, S100, -1.80, 2.65, BAS, "طبقه منفی یک", "BASEMENT -1", "آزمایشگاه تشخیص طبی", "MEDICAL LABORATORY"),
 ("G", 3, YA50, 541.2, S50, 1.20, 5.25, FLG, "طبقه همکف", "GROUND FLOOR", "تجاری – داروخانه و فروشگاه", "COMMERCIAL - PHARMACY + SHOP"),
 ("F1", 4, YA50, 476.1, S50, 6.80, 3.65, FLR, "طبقه اول", "FIRST FLOOR", "کلینیک دندانپزشکی تخصصی", "SPECIALIST DENTAL CLINIC"),
 ("F2", 5, YA50, 476.1, S50, 10.80, 3.65, FLR, "طبقه دوم", "SECOND FLOOR", "کلینیک زیبایی، پوست، لیزر و کاشت مژه", "BEAUTY CLINIC"),
 ("F3", 6, YA50, 476.1, S50, 14.80, 3.65, FLR, "طبقه سوم", "THIRD FLOOR", "کلینیک جراحی محدود و لاغری", "DAY-SURGERY & SLIMMING CLINIC"),
 ("F4", 7, YA50, 476.1, S50, 18.80, 3.65, FLR, "طبقه چهارم", "FOURTH FLOOR", "کلینیک کاشت مو و پوست", "HAIR TRANSPLANT & SKIN CLINIC"),
 ("R", 8, YA50, 476.1, S50, 22.80, 2.80, FLR, "بام – روف گاردن", "ROOF GARDEN", "روف گاردن + کافه بام", "ROOF GARDEN + ROOF CAFE"),
]
def col_eq(c, v, t=0.02): return c is not None and all(abs(a - v) < t for a in c)
def to_model(pts, X5, YA, S): return [((x - X5) / S, (YA - y) / S) for x, y in pts]
def path_subpaths(g):
    subs = []; cur = []; last = None
    def flush():
        nonlocal cur
        if len(cur) >= 3: subs.append(cur)
        cur = []
    for it in g['items']:
        k = it[0]
        if k == 'l':
            p1 = (it[1].x, it[1].y); p2 = (it[2].x, it[2].y)
            if last is None or abs(p1[0] - last[0]) > 1e-3 or abs(p1[1] - last[1]) > 1e-3:
                flush(); cur = [p1]
            cur.append(p2); last = p2
        elif k == 'c':
            p0, c1, c2, p3 = it[1], it[2], it[3], it[4]
            if last is None or abs(p0.x - last[0]) > 1e-3 or abs(p0.y - last[1]) > 1e-3:
                flush(); cur = [(p0.x, p0.y)]
            for i in range(1, 7):
                t = i / 6; a = (1 - t) ** 3; b = 3 * (1 - t) ** 2 * t; c = 3 * (1 - t) * t * t; d = t ** 3
                cur.append((a * p0.x + b * c1.x + c * c2.x + d * p3.x, a * p0.y + b * c1.y + c * c2.y + d * p3.y))
            last = (p3.x, p3.y)
        elif k == 're':
            flush(); r = it[1]; subs.append([(r.x0, r.y0), (r.x1, r.y0), (r.x1, r.y1), (r.x0, r.y1)]); last = None
        elif k == 'qu':
            flush(); q = it[1]; subs.append([(q.ul.x, q.ul.y), (q.ur.x, q.ur.y), (q.lr.x, q.lr.y), (q.ll.x, q.ll.y)]); last = None
    flush()
    return subs
def path_pts(g):
    return [p for sp in path_subpaths(g) for p in sp]
def path_poly(g, X5, YA, S):
    ps = []
    for sp in path_subpaths(g):
        m = to_model(sp, X5, YA, S)
        try:
            q = Polygon(m).buffer(0)
            if not q.is_empty: ps.append(q)
        except Exception: pass
    return unary_union(ps) if ps else Polygon()
def polys_of(geom):
    if geom.is_empty: return []
    gs = [geom] if geom.geom_type == 'Polygon' else list(getattr(geom, 'geoms', []))
    res = []
    for g in gs:
        if g.geom_type != 'Polygon' or g.area < 0.004: continue
        g = g.simplify(0.01)
        res.append({"ext": [list(map(lambda v: round(v, 3), c)) for c in g.exterior.coords[:-1]],
                    "holes": [[list(map(lambda v: round(v, 3), c)) for c in h.coords[:-1]] for h in g.interiors]})
    return res

def extract_plan(doc, spec):
    key, pn, YA, X5, S, lev, h, clip = spec[:8]
    page = doc[pn]
    cx0, cy0, cx1, cy1 = clip
    prect = fitz.Rect(X5 + cx0 * S, YA - cy1 * S, X5 + cx1 * S, YA - cy0 * S)
    walls, dark, cols, frost_p, panes = [], [], [], [], []
    above = key in ("G", "F1", "F2", "F3", "F4", "R")
    for g in page.get_drawings():
        r = g['rect']
        if not prect.contains(r): continue
        f = g.get('fill'); c = g.get('color')
        if f is not None:
            P = path_poly(g, X5, YA, S)
            if P.is_empty or P.geom_type != 'Polygon' and P.area < 1e-4: continue
            if f[0] == f[1] == f[2] and (abs(f[0] - 0.588) < 0.02 or abs(f[0] - 0.60) < 0.006): walls.append(P)
            elif f[0] == f[1] and 0.24 <= f[0] <= 0.36 and abs(f[2] - f[0]) < 0.03:
                bx = P.bounds
                if above and 1.2 < bx[0] and bx[2] < 19.3: continue
                dark.append(P)
            elif max(f) < 0.15 and P.area > 0.05 and min(bx_w(P)) > 0.45 and is_rect(P): cols.append(P)
            elif abs(f[0] - 0.87) < 0.01 and abs(f[1] - 0.94) < 0.01 and abs(f[2] - 0.98) < 0.01: frost_p.append(P)
        if c is not None and (f is None):
            kind = None
            if col_eq(c, 0) is False and abs(c[0]) < 0.05 and abs(c[1] - 0.62) < 0.03 and abs(c[2] - 0.85) < 0.03: kind = 'glass'
            elif abs(c[0] - 0.85) < 0.03 and abs(c[1] - 0.18) < 0.03 and abs(c[2] - 0.08) < 0.03: kind = 'fire'
            elif c[0] < 0.05 and c[1] > 0.95 and c[2] > 0.95: kind = 'facade'
            elif abs(c[0]) < 0.05 and abs(c[1] - 0.55) < 0.03 and abs(c[2] - 0.75) < 0.03: kind = 'win'
            if kind:
                for it in g['items']:
                    if it[0] != 'l': continue
                    a = to_model([(it[1].x, it[1].y)], X5, YA, S)[0]; b = to_model([(it[2].x, it[2].y)], X5, YA, S)[0]
                    if math.dist(a, b) < 0.25: continue
                    panes.append([kind, round(a[0], 3), round(a[1], 3), round(b[0], 3), round(b[1], 3)])
    fz = unary_union(frost_p) if frost_p else None
    for p in panes:
        if p[0] == 'glass' and fz is not None and fz.buffer(0.02).contains(Point((p[1] + p[3]) / 2, (p[2] + p[4]) / 2)): p[0] = 'frost'
    W = unary_union([w.buffer(0.004) for w in walls]).buffer(-0.004)
    D = unary_union([d.buffer(0.01) for d in dark]).buffer(-0.008) if dark else Polygon()
    C = unary_union(cols) if cols else Polygon()
    # plan texture
    zoom = 90.0 / S   # 90 px per metre
    pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom), clip=prect, alpha=False)
    tex = f"{OUT}/plan_{key}.png"; pix.save(tex)
    return {"key": key, "level": lev, "h": h, "clip": clip, "tex": tex, "walls": polys_of(W), "dark": polys_of(D),
            "cols": polys_of(C), "panes": panes, "fa": spec[8], "en": spec[9], "use_fa": spec[10], "use_en": spec[11]}
def is_rect(P):
    if P.geom_type != 'Polygon': return False
    q = P.simplify(0.01); b = q.bounds; ba = (b[2] - b[0]) * (b[3] - b[1])
    return q.geom_type == 'Polygon' and len(q.exterior.coords) <= 7 and ba > 0 and q.area / ba > 0.88
def bx_w(P):
    b = P.bounds; return (b[2] - b[0], b[3] - b[1])

def facade_lines(doc):
    """outer facade polylines (front: min x, rear: max x) from the dark skin fills of floor 1"""
    page = doc[4]; X5 = 476.1
    pieces = []
    for g in page.get_drawings():
        f = g.get('fill')
        if f is not None and f[0] == f[1] and 0.24 <= f[0] <= 0.31:
            pts = to_model(path_pts(g), X5, YA50, S50)
            xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
            pieces.append((min(xs), max(xs), min(ys), max(ys)))
    front, rear = [], []
    y = -0.30
    while y <= 15.70:
        fr = [p[0] for p in pieces if p[1] < 1.2 and p[2] - 0.03 <= y <= p[3] + 0.03]
        rr = [p[1] for p in pieces if p[0] > 19.3 and p[2] - 0.03 <= y <= p[3] + 0.03]
        if fr: front.append((round(min(fr), 3), round(y, 3)))
        if rr: rear.append((round(max(rr), 3), round(y, 3)))
        y += 0.05
    simp = lambda pl: [list(c) for c in LineString(pl).simplify(0.03).coords]
    return simp(front), simp(rear)

def facade_textures():
    f = fitz.open(FAC)
    # front elevation 1:50 (page 2 of the facade set): remove small annotation text, keep signage
    p = f[1]
    for b in p.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            for s in l["spans"]:
                if s['text'].strip() and s['size'] < 24: p.add_redact_annot(fitz.Rect(s['bbox']))
    p.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE, graphics=fitz.PDF_REDACT_LINE_ART_NONE, text=fitz.PDF_REDACT_TEXT_REMOVE)
    z0 = 1508.6; k = 56.70
    clip = fitz.Rect(251.9, z0 - k * 24.75, 1138.7, z0)
    zoom = 110 / k
    p.get_pixmap(matrix=fitz.Matrix(zoom, zoom), clip=clip, alpha=False).save(f"{OUT}/facade_front.png")
    # rear elevation 1:100 (page 1)
    q = f[0]
    for b in q.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            for s in l["spans"]:
                if s['text'].strip() and s['size'] < 12: q.add_redact_annot(fitz.Rect(s['bbox']))
    q.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE, graphics=fitz.PDF_REDACT_LINE_ART_NONE, text=fitz.PDF_REDACT_TEXT_REMOVE)
    k2 = 28.345; zr = 1275.6 + 1.2 * k2   # page y of z=0
    clip2 = fitz.Rect(840.1, zr - k2 * 24.75, 1291.4, zr + k2 * 2.85)
    q.get_pixmap(matrix=fitz.Matrix(110 / k2, 110 / k2), clip=clip2, alpha=False).save(f"{OUT}/facade_rear.png")
    return {"front": {"tex": f"{OUT}/facade_front.png", "y_left": 15.51, "y_right": -0.14, "z0": 0.0, "z1": 24.75},
            "rear": {"tex": f"{OUT}/facade_rear.png", "y_left": -0.30, "y_right": 15.62, "z0": -2.85, "z1": 24.75}}

def furniture():
    """re-run the B-4 / B-1 builders on a scratch copy to collect recorded furniture"""
    from b4 import build_b4
    from b1 import build_b1
    d = fitz.open(SRC)
    P4, _ = build_b4(d); P1, _ = build_b1(d)
    return {"B4": P4.furn, "B1": P1.furn}

def green_data():
    """terrace decks / planter bands / shrub spots (G rear, F1-F4) and roof garden parts, same rules as the rev F plans"""
    import geom, revf
    from shapely.geometry import box
    src = fitz.open(SRC); out = {}
    for key, pn in (('G', 2), ('F1', 3), ('F2', 4), ('F3', 5), ('F4', 6)):
        X5 = 541.2 if pn == 2 else 476.1
        G = geom.floor_geom(src[pn], X5, YA50, S50)
        items = []
        for t in G['terr']:
            if key == 'G' and t.bounds[0] < 19: continue
            front = t.bounds[2] < 5
            skin = LineString(G['fl'] if front else G['rl'])
            depth = t.area / max(0.1, t.bounds[3] - t.bounds[1])
            band = t if depth < 0.85 else t.intersection(skin.buffer(0.62, cap_style=2))
            shrubs = []
            if depth >= 0.85:
                free = t.difference(band.buffer(0.05)); y = t.bounds[1] + 1.6
                while y < t.bounds[3] - 1.0:
                    seg = revf.parts_lines(free.intersection(LineString([(t.bounds[0] - 1, y), (t.bounds[2] + 1, y)])))
                    if seg:
                        a, b = seg[0][0], seg[0][-1]
                        if abs(b[0] - a[0]) > 0.55: shrubs.append([(a[0] + b[0]) / 2, y, min(0.30, abs(b[0] - a[0]) / 2 - 0.04)])
                    y += 2.6
            items.append({"terr": polys_of(t), "band": polys_of(band), "shrubs": shrubs})
        out[key] = items
    G = geom.floor_geom(src[7], 476.1, YA50, S50)
    W, Dk, C = G['walls'], G['dark'], G['cols']
    inner = G['enclosed'].difference(Dk.buffer(0.01)).difference(W.buffer(0.005)).difference(C)
    inner = max(revf.parts(inner), key=lambda q: q.area)
    fl = LineString(G['fl']); rl = LineString(G['rl'])
    band_f = inner.intersection(fl.buffer(1.05, cap_style=2)).intersection(box(-3, 5.18, 30, 30))
    band_d = inner.intersection(box(-3, 14.45, 30, 30))
    band_r = inner.intersection(rl.buffer(0.95, cap_style=2)).intersection(box(-3, 7.97, 30, 30))
    plant = unary_union([band_f, band_d, band_r]).difference(revf.CAFE)
    garden = inner.intersection(box(-3, -1, 4.87, 5.18))
    deck = inner.difference(revf.HEAD).difference(revf.CAFE).difference(revf.MEPY.buffer(0.21)).difference(garden).difference(plant)
    deck = unary_union([q for q in revf.parts(deck) if q.area > 0.6])
    shr = [[x, y] for (x, y) in ((0.2, 6.6), (0.25, 9.3), (0.2, 12.1), (3.6, 14.85), (8.8, 14.85), (13.6, 14.85), (18.9, 14.6), (18.95, 11.2)) if inner.contains(Point(x, y))]
    out['R'] = {"plant": polys_of(plant), "garden": polys_of(garden), "deck": polys_of(deck), "shrubs": shr, "inner": polys_of(inner)}
    return out

if __name__ == "__main__":
    doc = fitz.open(PDF)
    data = {"plans": [extract_plan(doc, s) for s in PLANS]}
    data["facade_front_line"], data["facade_rear_line"] = facade_lines(doc)
    data["facade"] = facade_textures()
    data["furn"] = furniture()
    data["rooms"] = {pn: [[pts, k] for pts, k in reve.floor_rooms(pn)] for pn in (3, 4, 5, 6)}
    data["green"] = green_data()
    json.dump(data, open(f"{OUT}/scene.json", "w"))
    for p in data["plans"]:
        print(p["key"], "walls", len(p["walls"]), "dark", len(p["dark"]), "cols", len(p["cols"]), "panes", len(p["panes"]),
              {k: sum(1 for q in p["panes"] if q[0] == k) for k in ("glass", "frost", "fire", "facade", "win")})
    print("front pts", len(data["facade_front_line"]), "rear pts", len(data["facade_rear_line"]))
    print(data["facade_front_line"][:6], data["facade_rear_line"][:6])
