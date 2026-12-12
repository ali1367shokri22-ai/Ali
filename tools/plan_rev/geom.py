"""plan geometry helpers (model metres) for area tables / terraces"""
import sys
sys.path.insert(0, "/tmp/claude-0/s/453254569960/scratchpad/r3d")
import pymupdf as fitz
from shapely.geometry import Polygon, box, LineString, MultiPolygon
from shapely.ops import unary_union
from extract import path_poly, is_rect, bx_w
def fills(page, X5, YA, S, clip):
    cx0, cy0, cx1, cy1 = clip
    prect = fitz.Rect(X5 + cx0 * S, YA - cy1 * S, X5 + cx1 * S, YA - cy0 * S)
    walls, dark, cols = [], [], []
    for g in page.get_drawings():
        r = g['rect']; f = g.get('fill')
        if f is None or not prect.contains(r): continue
        P = path_poly(g, X5, YA, S)
        if P.is_empty: continue
        if f[0] == f[1] == f[2] and (abs(f[0] - 0.588) < 0.02 or abs(f[0] - 0.60) < 0.006): walls.append(P)
        elif f[0] == f[1] and 0.24 <= f[0] <= 0.36 and abs(f[2] - f[0]) < 0.03: dark.append(P)
        elif max(f) < 0.15 and P.area > 0.05 and min(bx_w(P)) > 0.08 and is_rect(P): cols.append(P)
    U = lambda L: unary_union([p.buffer(0.004) for p in L]).buffer(-0.004) if L else Polygon()
    return U(walls), U(dark), U(cols)
def largest(g):
    if g.geom_type == 'Polygon': return g
    return max(g.geoms, key=lambda q: q.area)
def outline(solid, close=0.9):
    g = solid.buffer(close, join_style=2).buffer(-close, join_style=2)
    return Polygon(largest(g).exterior)
from extract import path_pts, to_model
from shapely.geometry import Point
def skin_lines(page, X5, YA, S):
    """outer facade polylines (front min x / rear max x) of the dark skin fills of a floor page"""
    pieces = []
    for g in page.get_drawings():
        f = g.get('fill')
        if f is not None and f[0] == f[1] and 0.24 <= f[0] <= 0.31:
            pts = to_model(path_pts(g), X5, YA, S)
            if not pts: continue
            xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
            if min(ys) < -1 or max(ys) > 16.5: continue
            pieces.append((min(xs), max(xs), min(ys), max(ys)))
    front, rear = [], []
    y = -0.25
    while y <= 15.50:
        fr = [p[0] for p in pieces if p[1] < 1.2 and p[2] - 0.03 <= y <= p[3] + 0.03]
        rr = [p[1] for p in pieces if p[0] > 19.3 and p[2] - 0.03 <= y <= p[3] + 0.03]
        if fr: front.append((round(min(fr), 3), round(y, 3)))
        if rr: rear.append((round(max(rr), 3), round(y, 3)))
        y += 0.025
    simp = lambda pl: list(LineString(pl).simplify(0.02).coords)
    return simp(front), simp(rear)
FRONT_GLAZ = [(-0.36, -0.23), (-0.36, 4.62), (0.55, 4.62), (0.55, 15.48)]
REAR_GLAZ = [(19.77, -0.23), (19.77, 15.48)]
def floor_geom(page, X5=476.1, YA=1194.9, S=56.693):
    fl, rl = skin_lines(page, X5, YA, S)
    y0 = max(fl[0][1], rl[0][1]); y1 = min(fl[-1][1], rl[-1][1])
    enclosed = Polygon([(fl[0][0], -0.23)] + fl + [(fl[-1][0], 15.48), (rl[-1][0], 15.48)] + list(reversed(rl)) + [(rl[0][0], -0.23)]).buffer(0)
    bld = Polygon(FRONT_GLAZ + list(reversed(REAR_GLAZ))).buffer(0)
    W, Dk, C = fills(page, X5, YA, S, (-2.0, -0.7, 21.2, 16.2))
    terr_g = enclosed.difference(bld)
    terr_n = terr_g.difference(Dk.buffer(0.005)).difference(C)
    pieces = [g for g in (terr_n.geoms if hasattr(terr_n, 'geoms') else [terr_n]) if g.area > 0.15]
    return dict(enclosed=enclosed, bld=bld, terr_g=terr_g, terr=pieces, fl=fl, rl=rl, walls=W, dark=Dk, cols=C)
