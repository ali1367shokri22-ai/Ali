"""B-4 medical imaging centre: reception, waiting toward the lifts, MRI suite."""
import sys; sys.path.insert(0, "/tmp/claude-0/s/453254569960/scratchpad/r3d/real")
from interior_lib import *
sc, M, cam, C, Z = init('B4', context=False)
ZC = Z + 3.0
# ---------------- floors
mb = S.MB()
floor_cap(mb, [(3.0, 2.62, 14.3, 10.32)], Z, X['floor'])
X['vin'] = vinyl('i_vinyl_mri', (0.60, 0.58, 0.55))
floor_cap(mb, [(-3.6, 10.32, 4.9, 15.4)], Z, X['vin'])
floor_cap(mb, [(-5.0, -0.3, 3.0, 10.32), (14.3, -0.3, 24.9, 15.7), (4.9, 10.32, 14.3, 15.7), (3.0, -0.3, 14.3, 2.62)], Z, X['porc'])
finish(mb, 'i_floor', 0)
# ---------------- ceilings
mb = S.MB(); mbl = S.MB()
ZK = ceiling(mb, [(3.0, 2.62), (14.3, 2.62), (14.3, 10.32), (3.0, 10.32)], ZC, [(5.6, 3.5, 9.1, 8.3), (10.2, 5.0, 13.9, 8.5)])
ceiling(mb, [(-3.6, 10.32), (4.9, 10.32), (4.9, 15.4), (-3.6, 15.4)], ZC, holes=[[(-0.6, 11.95), (2.6, 11.95), (2.6, 13.75), (-0.6, 13.75)]])
finish(mb, 'i_ceiling', 0)
grid_lights(mbl, 5.6, 3.5, 9.1, 8.3, ZK, 1.8, 30); grid_lights(mbl, 10.2, 5.0, 13.9, 8.5, ZK, 1.8, 30)
for x in (3.9,):
    for y in np.arange(3.4, 10.2, 1.6): downlight(mbl, x, y, ZC, 20)
for x in np.arange(10.0, 14.2, 1.4): downlight(mbl, x, 9.6, ZC, 20)
for y in (5.6, 7.2): downlight(mbl, 9.65, y, ZC, 18)
downlight(mbl, 9.7, 3.4, ZC, 22); downlight(mbl, 13.6, 4.4, ZC, 18)
# MRI room: sky panel + panels + downlights along the walls
mb = S.MB()
skypanel('sky1'); hpanel(mb, -0.6, 11.95, 2.6, 13.75, ZC + 0.08, X['sky1'])
for (a, b, c, d) in ((-0.6, 11.95, 2.6, 12.0), (-0.6, 13.70, 2.6, 13.75), (-0.62, 11.95, -0.6, 13.75), (2.6, 11.95, 2.62, 13.75)): mb.box(a, b, c, d, ZC - 0.002, ZC + 0.08, X['ceil'])
ld = bpy.data.lights.new("sky", 'AREA'); ld.shape = 'RECTANGLE'; ld.size = 3.2; ld.size_y = 1.8; ld.energy = 140; ld.color = (0.85, 0.92, 1.0)
ob = bpy.data.objects.new("sky", ld); C.objects.link(ob); ob.location = (1.0, 12.85, ZC + 0.05)
for x in (-2.4, -1.3, 3.6): 
    for y in (11.0, 14.7): downlight(mbl, x, y, ZC, 24, (1.0, 0.88, 0.74))
downlight(mbl, 3.6, 12.85, ZC, 24, (1.0, 0.88, 0.74))
light_panel(mb, -2.6, 12.25, -1.4, 13.45, ZC, 60)
finish(mb, 'i_mri_ceiling', 0); mbl.obj('i_downlights', C)

mb = S.MB()
# ---------------- lift lobby: marble portals, bronze frames, steel doors, signage
sign('lift1', 200, 50, [(100, 34, "آسانسور ۱", 26, 'c', GOLDT)]); sign('lift2', 200, 50, [(100, 34, "آسانسور ۲", 26, 'c', GOLDT)])
for (sx0, sx1, lab) in ((5.84, 7.61, 'lift2'), (7.69, 9.21, 'lift1')):
    mx = (sx0 + sx1) / 2
    panel_x(mb, 2.622, sx0 - 0.02, sx1 + 0.02, Z, ZC, X['wallm'], +1)
    mb.box(mx - 0.55, 2.62, mx + 0.55, 2.66, Z, Z + 2.25, X['bronze'])
    mb.box(mx - 0.48, 2.655, mx - 0.005, 2.672, Z, Z + 2.18, X['steel']); mb.box(mx + 0.005, 2.655, mx + 0.48, 2.672, Z, Z + 2.18, X['steel'])
    panel_x(mb, 2.674, mx - 0.42, mx + 0.42, Z + 2.42, Z + 2.63, X[lab], +1)
    mb.box(sx1 - 0.16, 2.66, sx1 - 0.08, 2.68, Z + 1.0, Z + 1.25, X['bronze'])
slats(mb, 'x', 2.62, 5.10, 5.82, Z, ZC, face=+1)
mb.box(9.21, 2.62, 9.50, 2.70, Z, ZC, X['wallm'])
# ---------------- reception: desk + feature wall (walnut slats, marble panel, back-lit sign)
counter(mb, 5.7, 9.3, 7.30, 7.95, Z, 'x', front=-1)
mb.box(5.7, 7.95, 9.3, 8.45, Z + 0.72, Z + 0.75, X['walnut'])
for xm in (6.6, 8.3): monitor(mb, xm, 8.15, Z + 0.75, math.pi); office_chair(mb, xm, 8.55, Z, math.pi)
slats(mb, 'x', 8.86, 4.95, 9.40, Z, ZC, face=-1)
mb.box(6.20, 8.78, 8.80, 8.84, Z + 1.20, Z + 2.55, X['wallm'])
sign('b4sign', 420, 130, [(210, 62, "مرکز تصویربرداری پزشکی", 34, 'c', GOLDT)], en=[(210, 100, "MEDICAL IMAGING CENTRE", 15, (0.45, 0.40, 0.34))])
panel_x(mb, 8.775, 6.40, 8.60, Z + 1.45, Z + 2.13, X['b4sign'], -1)
mb.box(6.20, 8.74, 8.80, 8.78, Z + 2.555, Z + 2.57, X['led'])
# ---------------- waiting lounge
rug(mb, 11.0, 4.9, 14.15, 7.7, Z)
armchair(mb, 13.70, 6.30, Z, frot(-1, 0), X['cream'], w=2.1)
for y in (5.55, 7.05): armchair(mb, 11.55, y, Z, frot(1, 0), X['cognac'], w=0.78)
coffee_table(mb, 12.6, 6.3, Z, 0.45)
for k in range(3): mb.box(12.4 + k * 0.05, 6.15, 12.66 + k * 0.05, 6.35, Z + 0.40 + k * 0.012, Z + 0.412 + k * 0.012, X['book'][k])
painting('b4art', 11, [[0.62, 0.50, 0.36], [0.78, 0.68, 0.52], [0.40, 0.34, 0.28], [0.85, 0.80, 0.70]])
panel_x(mb, 4.52, 10.75, 12.45, Z + 1.15, Z + 2.25, X['b4art'], +1); mb.box(10.72, 4.49, 12.48, 4.515, Z + 1.12, Z + 2.28, X['bronze'])
mb.box(10.55, 4.45, 12.85, 4.52, Z, Z + 0.10, X['walnut'])
# side wall at x=14.3 frost: walnut slats behind the sofa
slats(mb, 'y', 14.26, 4.9, 7.7, Z, ZC, face=-1)
finish(mb, 'i_furniture')
potted('ip1', 13.95, 4.95, Z, 1.6); potted('ip2', 5.35, 4.95, Z, 1.5); potted('ip4', 9.75, 8.5, Z, 1.4, 0.24)

# ---------------- MRI suite
mb = S.MB()
Lf = lambda y: -4.544 + 0.11475 * y
mb.prism([(Lf(10.2) - 0.3, 10.2), (Lf(10.2) + 0.12, 10.2), (Lf(15.5) + 0.12, 15.5), (Lf(15.5) - 0.3, 15.5)], [], Z, ZC + 0.4, M['wall'])
X['mriacc'] = pbr('i_mri_accent', (0.48, 0.58, 0.66), 0.5)
mb.prism([(Lf(10.6) + 0.12, 10.6), (Lf(10.6) + 0.16, 10.6), (Lf(15.1) + 0.16, 15.1), (Lf(15.1) + 0.12, 15.1)], [], Z + 0.1, ZC - 0.05, X['mriacc'])
i0 = len(mb.v)
# gantry built in local (u=y-offset, v=z, w=x) then remapped: profile = rounded rectangle with the bore hole
def rrect(hw, h, rt, rb, n=6):
    pts = []
    for (cx, cy, r, a0) in ((hw - rb, rb, rb, -90), (hw - rt, h - rt, rt, 0), (-hw + rt, h - rt, rt, 90), (-hw + rb, rb, rb, 180)):
        for k in range(n + 1): a = math.radians(a0 + 90 * k / n); pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts
bore = [(0.36 * math.cos(2 * math.pi * k / 40), 1.10 + 0.36 * math.sin(2 * math.pi * k / 40)) for k in range(40)]
mb.prism(rrect(1.05, 2.12, 0.55, 0.08), [bore[::-1]], 0.0, 1.5, X['eq'])
flare = [(0.52 * math.cos(2 * math.pi * k / 40), 1.10 + 0.52 * math.sin(2 * math.pi * k / 40)) for k in range(40)]
mb.prism(rrect(1.10, 2.16, 0.58, 0.08), [flare[::-1]], 1.5, 1.56, X['eq'])
mb.prism(flare, [bore[::-1]], 1.5, 1.535, X['eqgrey'])
mb.prism(rrect(0.98, 0.10, 0.02, 0.02), [], 0.0, 1.5, X['eqgrey'])            # dark plinth band
remap(mb, i0, lambda u, v, w: (-0.95 + w, 12.85 + u, Z + v))
# bore light ring + inner liner
for k in range(40):
    a0, a1 = 2 * math.pi * k / 40, 2 * math.pi * (k + 1) / 40
    P = lambda a, x: (x, 12.85 + 0.355 * math.cos(a), Z + 1.10 + 0.355 * math.sin(a))
    mb.face([P(a0, 0.60), P(a1, 0.60), P(a1, -0.95), P(a0, -0.95)], X['lacq'])
mb.box(-0.95, 12.6, 0.62, 13.1, Z + 1.43, Z + 1.445, X['ledc'])
# status display on the front cowl
mb.box(0.61, 13.35, 0.625, 13.75, Z + 1.55, Z + 1.80, X['scrn'])
# patient table
mb.box(0.75, 12.55, 2.55, 13.15, Z, Z + 0.06, X['eqgrey']); mb.box(0.90, 12.62, 2.40, 13.08, Z + 0.06, Z + 0.70, X['eq'])
mb.box(-0.4, 12.58, 2.95, 13.12, Z + 0.74, Z + 0.80, X['eq']); mb.box(0.62, 12.62, 2.85, 13.08, Z + 0.80, Z + 0.86, X['mattress'])
mb.box(2.25, 12.66, 2.75, 13.04, Z + 0.86, Z + 0.95, X['sheet'])
# head coil on the table
mb.box(0.62, 12.68, 0.98, 13.02, Z + 0.86, Z + 1.10, X['eq'])
# cabinets along the south wall, wood accent on the north wall, injector, monitor
mb.box(-2.6, 10.36, 1.6, 10.95, Z, Z + 0.10, X['black']); mb.box(-2.6, 10.36, 1.6, 10.94, Z + 0.10, Z + 0.88, X['lacq'])
mb.box(-2.62, 10.34, 1.62, 11.0, Z + 0.88, Z + 0.92, X['solid'])
for k in range(7): mb.box(-2.6 + k * 0.6 + 0.298, 10.94, -2.6 + k * 0.6 + 0.302, 10.95, Z + 0.12, Z + 0.86, X['black'])
mb.box(-2.6, 10.36, 1.6, 10.72, Z + 1.75, Z + 2.55, X['lacq'])
slats(mb, 'x', 15.30, -2.2, 4.80, Z, ZC, X['oak'], face=-1)
mb.box(1.3, 14.0, 1.6, 14.3, Z, Z + 0.06, X['eqgrey']); mb.cyl(1.45, 14.15, 0.03, Z + 0.06, Z + 1.0, X['steel'], n=10)
mb.box(1.25, 13.95, 1.65, 14.35, Z + 1.0, Z + 1.30, X['eq']); mb.box(1.30, 13.94, 1.60, 13.95, Z + 1.10, Z + 1.26, X['scrn'])
finish(mb, 'i_mri')
potted('ip5', -2.5, 14.7, Z, 1.5, 0.26)

VIEWS = {"B4_1_reception": ((11.3, 4.95, Z + 1.6), (6.4, 8.4, Z + 1.30), 18),
         "B4_2_waiting_lifts": ((13.75, 8.55, Z + 1.55), (6.0, 4.4, Z + 1.35), 17),
         "B4_3_mri": ((3.75, 10.85, Z + 1.6), (-0.4, 13.3, Z + 1.0), 18, -0.45)}
render(VIEWS, "", 1.0)
