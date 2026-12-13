"""Roof: café interior and the roof garden under the pergola."""
import sys; sys.path.insert(0, "/tmp/claude-0/s/453254569960/scratchpad/r3d/real")
from interior_lib import *
import bmesh
sc, M, cam, C, Z = init('R', context=True, hide_furn=False)
ZF = Z + 0.12                       # café finished floor
# strip the block-model café furniture out of furn_R (keep garden, pergola, terraces)
fo = bpy.data.objects['furn_R']; bm = bmesh.new(); bm.from_mesh(fo.data)
TBL = [(6.6, 11.35, Z + 0.12), (9.57, 11.35, Z + 0.12), (12.5, 11.35, Z + 0.12), (2.4, 11.6, Z + 0.12), (16.4, 10.2, Z + 0.12), (16.6, 12.9, Z + 0.12)]
def _kill(c):
    if 5.20 < c.x < 13.95 and 5.0 < c.y < 9.82 and c.z > ZF + 0.005: return True
    return any(math.hypot(c.x - tx, c.y - ty) < 1.25 and tz + 0.005 < c.z < tz + 2.6 for tx, ty, tz in TBL)
kill = [f for f in bm.faces if _kill(f.calc_center_median())]
bmesh.ops.delete(bm, geom=kill, context='FACES'); bm.to_mesh(fo.data); bm.free()
mb = S.MB(); mbl = S.MB()
floor_cap(mb, [(5.22, 5.05, 13.92, 9.80)], ZF, X['oakfloor'])
# ceiling: oak battens under the white soffit
zc = Z + 2.78
x = 5.35
while x < 13.85: mb.box(x, 5.12, x + 0.045, 9.75, zc - 0.10, zc, X['oak']); x += 0.12
for x in np.arange(6.0, 13.6, 1.5):
    for y in (6.0, 8.9): downlight(mbl, x, y, zc - 0.10, 16)
# back counter + shelves + sign on the south wall (y 5.10)
mb.box(8.95, 5.12, 12.25, 5.72, ZF, ZF + 0.10, X['black']); mb.box(8.97, 5.12, 12.23, 5.70, ZF + 0.10, ZF + 0.88, X['walnut'])
mb.box(8.93, 5.10, 12.27, 5.74, ZF + 0.88, ZF + 0.92, X['wallm'])
mb.box(9.4, 5.25, 10.15, 5.65, ZF + 0.92, ZF + 1.38, X['steel']); mb.box(9.45, 5.24, 10.1, 5.25, ZF + 1.0, ZF + 1.3, X['black'])
for k in range(2): mb.cyl(9.6 + k * 0.35, 5.55, 0.03, ZF + 1.05, ZF + 1.12, X['black'], n=8)
mb.box(10.4, 5.3, 10.65, 5.55, ZF + 0.92, ZF + 1.30, X['black']); mb.cyl(10.52, 5.42, 0.07, ZF + 1.30, ZF + 1.45, X['glassI'], n=12)
slats(mb, 'x', 5.12, 8.95, 12.25, ZF, Z + 2.68, X['walnut'], face=+1)
for lv in (1.45, 1.85):
    mb.box(9.1, 5.16, 12.1, 5.45, ZF + lv, ZF + lv + 0.03, X['oak']); mb.box(9.1, 5.43, 12.1, 5.445, ZF + lv - 0.006, ZF + lv, X['shelfled'])
    t = 9.2
    while t < 12.0:
        if rnd.random() < 0.5: mb.cyl(t, 5.30, 0.04, ZF + lv + 0.03, ZF + lv + 0.12, X['solid'], n=12)
        else: mb.cyl(t, 5.30, 0.035, ZF + lv + 0.03, ZF + lv + 0.30, X['bottle'], n=10)
        t += rnd.uniform(0.1, 0.16)
sign('cafe', 400, 110, [(200, 62, "کافه بام", 44, 'c', (0.93, 0.86, 0.70))], en=[(200, 96, "ROOF CAFÉ", 14, (0.85, 0.78, 0.62))])
panel_x(mb, 5.172, 9.6, 11.6, ZF + 2.2, ZF + 2.6, X['cafe'], +1)
point(10.6, 5.5, ZF + 2.35, 8, WARM, 0.3)
# front bar with stools
mb.box(9.10, 6.62, 11.70, 7.18, ZF, ZF + 0.10, X['bronze']); mb.box(9.13, 6.65, 11.67, 7.15, ZF + 0.10, ZF + 1.04, X['oak'])
for k in range(22): mb.box(9.15 + k * 0.115, 7.15, 9.19 + k * 0.115, 7.19, ZF + 0.10, ZF + 1.04, X['walnut'])
mb.box(9.05, 6.58, 11.75, 7.24, ZF + 1.04, ZF + 1.09, X['wallm'])
mb.box(9.15, 7.17, 11.65, 7.19, ZF + 0.10, ZF + 0.115, X['led'])
for x in (9.45, 10.05, 10.65, 11.25): stool(mb, x, 7.62, ZF, 0.76, X['cognac'])
for x in (9.5, 10.4, 11.3): pendant(mb, x, 6.9, zc - 0.10, ZF + 1.95, 0.13, 14)
for k in range(3): mb.cyl(9.7 + k * 0.55, 6.85, 0.045, ZF + 1.09, ZF + 1.19, X['solid'], n=14)
# tables (marble top, bronze base) + chairs
for (tx, ty, ch) in ((6.2, 8.75, 3), (7.75, 8.75, 3), (6.35, 6.6, 2), (12.6, 8.4, 2), (10.5, 8.9, 2)):
    table_round(mb, tx, ty, ZF, 0.36)
    for k in range(ch):
        a = math.pi / 2 + k * 2 * math.pi / ch + 0.3
        cx, cy = tx + 0.62 * math.cos(a), ty + 0.62 * math.sin(a)
        side_chair(mb, cx, cy, ZF, frot(tx - cx, ty - cy), X['cream'] if k % 2 else X['sage'], X['walnut'])
    mb.cyl(tx + 0.1, ty, 0.04, ZF + 0.72, ZF + 0.82, X['solid'], n=12)
# garden tables (replace the block-model ones): marble top, bronze base, upholstered chairs
for (tx, ty, tz) in TBL:
    table_round(mb, tx, ty, tz, 0.38)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2; cx, cy = tx + 0.66 * math.cos(a), ty + 0.66 * math.sin(a)
        side_chair(mb, cx, cy, tz, frot(tx - cx, ty - cy), X['cream'], X['walnut'])
finish(mb, 'i_cafe')
mbl.obj('i_downlights', C)
potted('cp1', 5.6, 5.5, ZF, 1.3, 0.22); potted('cp2', 8.7, 9.45, ZF, 1.2, 0.2)
# warm string lights under the pergola + lanterns on garden tables
mb = S.MB()
for py in (10.3, 11.4, 12.5):
    for k in range(18):
        x = 5.5 + k * 0.48; z = Z + 0.12 + 2.62 - 0.12 * math.sin(math.pi * (k % 6) / 6)
        mb.sphere(x, py, z, 0.03, X['ledw'], n=4)
finish(mb, 'i_strings', 0)
VIEWS = {"R_1_cafe": ((13.55, 9.35, ZF + 1.55), (7.0, 6.0, ZF + 1.15), 17, 0.3),
         "R_2_roof_garden": ((18.3, 11.7, Z + 1.7), (7.5, 10.6, Z + 1.3), 19, -0.6)}
render(VIEWS, "")
