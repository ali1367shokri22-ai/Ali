"""B-1 medical diagnostic laboratory: reception/waiting and a laboratory room behind glass."""
import sys; sys.path.insert(0, "/tmp/claude-0/s/453254569960/scratchpad/r3d/real")
from interior_lib import *
sc, M, cam, C, Z = init('B1', context=False, hide_ext=True)
ZC = Z + 2.55
X['vin'] = vinyl('i_vinyl_lab', (0.80, 0.80, 0.78))
mb = S.MB()
floor_cap(mb, [(4.85, 2.62, 14.3, 5.1)], Z, X['floor'])
floor_cap(mb, [(14.3, 2.6, 19.72, 11.05)], Z, X['porc'])
floor_cap(mb, [(-4.9, -0.3, 3.4, 15.6), (3.4, 5.1, 14.3, 15.6), (14.3, 11.05, 19.72, 15.6)], Z, X['vin'])
floor_cap(mb, [(3.4, -0.3, 4.85, 5.1), (4.85, -0.3, 19.72, 2.62), (19.72, -0.3, 19.8, 15.6)], Z, X['porc'])
Lf = lambda y: -4.544 + 0.11475 * y
mb.prism([(Lf(-0.3) - 0.3, -0.3), (Lf(-0.3) + 0.12, -0.3), (Lf(15.6) + 0.12, 15.6), (Lf(15.6) - 0.3, 15.6)], [], Z, ZC + 0.3, M['wall'])
finish(mb, 'i_floor', 0)
mb = S.MB(); mbl = S.MB()
outline = [(Lf(-0.2), -0.2), (19.72, -0.2), (19.72, 15.5), (Lf(15.5), 15.5)]
ceiling(mb, outline, ZC)
finish(mb, 'i_ceiling', 0)
mb = S.MB()
# ---------------- reception (x 14.4-19.7, y 5.15-11.0): desk at north, seats facing it
counter(mb, 15.6, 18.6, 9.75, 10.35, Z, 'x', front=-1)
mb.box(15.6, 10.35, 18.6, 10.85, Z + 0.72, Z + 0.75, X['walnut'])
for xm in (16.3, 17.9): monitor(mb, xm, 10.6, Z + 0.75, math.pi); office_chair(mb, xm, 10.75, Z, math.pi)
slats(mb, 'x', 10.98, 14.5, 19.65, Z, ZC, X['walnut'], face=-1)
mb.box(16.0, 10.90, 18.2, 10.94, Z + 1.20, Z + 2.25, X['wallm'])
sign('b1sign', 440, 120, [(220, 58, "آزمایشگاه تشخیص طبی", 32, 'c', GOLDT)], en=[(220, 96, "MEDICAL DIAGNOSTIC LABORATORY", 13, (0.45, 0.40, 0.34))])
panel_x(mb, 10.895, 16.1, 18.1, Z + 1.42, Z + 1.97, X['b1sign'], -1)
mb.box(16.0, 10.86, 18.2, 10.90, Z + 2.255, Z + 2.27, X['led'])
mbS = S.MB()                                                   # linked waiting seats on a steel beam, facing the desk
for row_y in (7.2, 8.15):
    xs = [15.4 + k * 0.62 for k in range(5)]
    mb.box(xs[0] - 0.30, row_y - 0.05, xs[-1] + 0.30, row_y + 0.01, Z + 0.34, Z + 0.39, X['steel'])
    for lx in (xs[0] - 0.22, xs[-1] + 0.22):
        mb.box(lx - 0.03, row_y - 0.04, lx + 0.03, row_y, Z + 0.02, Z + 0.34, X['steel'])
        mb.box(lx - 0.035, row_y - 0.28, lx + 0.035, row_y + 0.24, Z, Z + 0.03, X['steel'])
    for x_ in xs:
        mb.box(x_ - 0.03, row_y - 0.20, x_ + 0.03, row_y + 0.16, Z + 0.39, Z + 0.42, X['steel'])
        mbS.box(x_ - 0.25, row_y - 0.21, x_ + 0.25, row_y + 0.22, Z + 0.42, Z + 0.49, X['navy'])
        beam(mbS, (x_, row_y - 0.235, Z + 0.52), (x_, row_y - 0.30, Z + 0.88), (1, 0, 0), 0.50, 0.055, X['navy'])
        beam(mb, (x_, row_y - 0.15, Z + 0.40), (x_, row_y - 0.275, Z + 0.60), (1, 0, 0), 0.06, 0.03, X['steel'])
    for k in range(6):
        ax = xs[0] - 0.31 + k * 0.62
        mb.box(ax - 0.015, row_y - 0.02, ax + 0.015, row_y + 0.01, Z + 0.39, Z + 0.62, X['steel'])
        mb.box(ax - 0.03, row_y - 0.20, ax + 0.03, row_y + 0.16, Z + 0.62, Z + 0.65, X['black'])
finish(mbS, 'i_seats', 0.018)
tv(mb, 'y', 14.36, 6.6, 8.0, Z + 1.35, Z + 2.13, +1)
sign('queue', 300, 170, [(150, 70, "نوبت", 40, 'c', (0.9, 0.85, 0.7)), (150, 140, "۰۴۲", 60, 'c', (1, 1, 1))], bg=(0.10, 0.20, 0.28))
panel_y(mb, 14.395, 6.65, 7.95, Z + 1.39, Z + 2.09, X['queue'], +1)
X['queue'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 1.2 if 'Principled BSDF' in X['queue'].node_tree.nodes else 0
for (a, b, c, d) in ((15.2, 6.0, 16.6, 6.7), (17.4, 6.0, 18.8, 6.7), (15.2, 9.0, 16.6, 9.5)): pass
grid_lights(mbl, 14.6, 5.4, 19.5, 10.9, ZC, 1.7, 22)
for x in np.arange(5.5, 14.2, 1.6): downlight(mbl, x, 3.9, ZC, 20)
for x in np.arange(15.0, 19.6, 1.6): downlight(mbl, x, 4.0, ZC, 20)
# lift lobby portals
sign('lift1', 200, 50, [(100, 34, "آسانسور ۱", 26, 'c', GOLDT)]); sign('lift2', 200, 50, [(100, 34, "آسانسور ۲", 26, 'c', GOLDT)])
for (sx0, sx1, lab) in ((5.84, 7.61, 'lift2'), (7.69, 9.21, 'lift1')):
    mx = (sx0 + sx1) / 2
    panel_x(mb, 2.622, sx0 - 0.02, sx1 + 0.02, Z, ZC, X['wallm'], +1)
    mb.box(mx - 0.55, 2.62, mx + 0.55, 2.66, Z, Z + 2.25, X['bronze'])
    mb.box(mx - 0.48, 2.655, mx - 0.005, 2.672, Z, Z + 2.18, X['steel']); mb.box(mx + 0.005, 2.655, mx + 0.48, 2.672, Z, Z + 2.18, X['steel'])
    panel_x(mb, 2.674, mx - 0.42, mx + 0.42, Z + 2.28, Z + 2.48, X[lab], +1)
finish(mb, 'i_reception')
potted('ip1', 19.3, 10.6, Z, 1.4, 0.25); potted('ip2', 14.75, 10.6, Z, 1.3, 0.24); potted('ip3', 19.3, 5.5, Z, 1.2, 0.22)

# ---------------- laboratory room (x -3.5..3.4, y 4.6..9.2), glass to corridor (x 3.4) and to the next lab (y 9.2)
mb = S.MB()
def bench(x0, y0, x1, y1, top=None, h=0.90, along='x'):
    mb.box(x0, y0, x1, y1, Z, Z + 0.08, X['black'])
    mb.box(x0 + 0.02, y0 + 0.02, x1 - 0.02, y1 - 0.02, Z + 0.08, Z + h - 0.04, X['lacq'])
    mb.box(x0 - 0.01, y0 - 0.01, x1 + 0.01, y1 + 0.01, Z + h - 0.04, Z + h, top or X['epoxy'])
    n = int(((x1 - x0) if along == 'x' else (y1 - y0)) / 0.6)
    for k in range(1, n):
        if along == 'x': mb.box(x0 + k * (x1 - x0) / n - 0.002, y0, x0 + k * (x1 - x0) / n + 0.002, y1 + 0.003, Z + 0.1, Z + h - 0.06, X['black'])
        else: mb.box(x0, y0 + k * (y1 - y0) / n - 0.002, x1 + 0.003, y0 + k * (y1 - y0) / n + 0.002, Z + 0.1, Z + h - 0.06, X['black'])
def analyzer(x, y, w, d, h, rot=0.0, z0=None):
    z0 = Z + 0.90 if z0 is None else z0
    mb.box(x - w / 2, y - d / 2, x + w / 2, y + d / 2, z0, z0 + h, X['eq']); mb.box(x - w / 2 + 0.03, y - d / 2 - 0.005, x + w / 2 - 0.03, y - d / 2, z0 + h * 0.55, z0 + h * 0.9, X['eqgrey'])
    mb.box(x + w / 2 - 0.30, y - d / 2 - 0.012, x + w / 2 - 0.05, y - d / 2 - 0.005, z0 + h * 0.2, z0 + h * 0.45, X['scrn'])
bench(-2.7, 6.1, 1.9, 6.95)                                    # island bench
mb.box(-2.7, 6.50, 1.9, 6.55, Z + 0.90, Z + 1.55, X['glassI']); mb.box(-2.7, 6.45, 1.9, 6.6, Z + 1.55, Z + 1.58, X['steel'])
bench(-3.0, 8.55, 2.6, 9.15)                                   # bench along the y=9.2 glass
bench(2.75, 4.75, 3.35, 8.0, along='y')                        # bench along the corridor glass
analyzer(-1.6, 6.32, 0.9, 0.42, 0.55); analyzer(0.9, 6.32, 0.7, 0.42, 0.45)
analyzer(-1.9, 8.85, 1.1, 0.55, 0.70); analyzer(-0.3, 8.85, 0.8, 0.55, 0.55); analyzer(1.4, 8.85, 1.0, 0.55, 0.62)
mb.cyl(-0.6, 6.75, 0.2, Z + 0.9, Z + 1.18, X['eq'], n=24); mb.cyl(-0.6, 6.75, 0.16, Z + 1.18, Z + 1.2, X['eqgrey'], n=24)
# microscope on the side bench
mx, my = 3.05, 5.6
mb.box(mx - 0.12, my - 0.15, mx + 0.12, my + 0.15, Z + 0.9, Z + 0.95, X['eq']); tube(mb, (mx + 0.05, my, Z + 0.95), (mx + 0.05, my, Z + 1.28), 0.035, 0.035, X['eq'], 10)
tube(mb, (mx + 0.05, my, Z + 1.25), (mx - 0.12, my, Z + 1.36), 0.025, 0.02, X['black'], 8); mb.box(mx - 0.1, my - 0.1, mx + 0.04, my + 0.1, Z + 1.08, Z + 1.1, X['black'])
monitor(mb, 3.1, 7.2, Z + 0.9, -math.pi / 2, 0.5); office_chair(mb, 2.35, 5.9, Z, -math.pi / 2, X['navy'])
for (x_, y_) in ((-1.0, 5.7), (0.6, 5.7)): med_stool(mb, x_, y_, Z, X['navy'])
# wall units on the west: fridge + biosafety cabinet
bx = Lf(7.6) + 0.15
mb.box(bx, 6.95, bx + 0.75, 8.25, Z, Z + 0.80, X['eq']); mb.box(bx, 6.95, bx + 0.75, 8.25, Z + 0.80, Z + 1.55, X['eq'])
mb.box(bx + 0.749, 7.05, bx + 0.752, 8.15, Z + 0.95, Z + 1.45, X['glassI']); mb.box(bx + 0.05, 7.05, bx + 0.7, 8.15, Z + 1.53, Z + 1.54, X['ledc'])
mb.box(bx, 6.95, bx + 0.75, 8.25, Z + 1.55, Z + 2.05, X['eq'])
fx = Lf(5.3) + 0.12
mb.box(fx, 4.75, fx + 0.70, 5.45, Z, Z + 1.95, X['steel']); mb.box(fx + 0.70, 4.8, fx + 0.705, 5.4, Z + 0.1, Z + 1.85, X['glassI'])
for lv in (0.4, 0.8, 1.2, 1.6): mb.box(fx + 0.05, 4.8, fx + 0.65, 5.4, Z + lv, Z + lv + 0.01, X['glassI']); products(mb, fx + 0.1, fx + 0.6, 4.85, 5.35, Z + lv + 0.01, 0.15, 'y')
mb.box(fx + 0.62, 4.82, fx + 0.66, 5.38, Z + 1.82, Z + 1.84, X['ledc'])
# racks on benches: tubes, pipettes
for k in range(6): mb.box(-2.5 + k * 0.12, 6.75, -2.42 + k * 0.12, 6.88, Z + 0.9, Z + 0.98, X['prod'][9 + k % 5])
for k in range(4): tube(mb, (1.2 + k * 0.06, 6.8, Z + 0.9), (1.2 + k * 0.06, 6.82, Z + 1.15), 0.01, 0.006, X['eqgrey'], 6)
for (a, b) in ((-2.4, 5.2), (-0.3, 5.2), (1.8, 5.2), (-2.4, 7.8), (-0.3, 7.8), (1.8, 7.8)): light_panel(mb, a - 0.3, b - 0.3, a + 0.3, b + 0.3, ZC, 34, (0.96, 0.97, 1.0))
for (a, b) in ((-2.4, 11.0), (0.0, 11.0), (2.0, 11.0), (-2.4, 2.4), (0.0, 2.4), (2.0, 2.4)): light_panel(mb, a - 0.3, b - 0.3, a + 0.3, b + 0.3, ZC, 30, (0.96, 0.97, 1.0))
bench(-2.6, 12.25, 3.3, 12.85); analyzer(-1.0, 12.55, 1.0, 0.5, 0.6); analyzer(1.3, 12.55, 0.8, 0.5, 0.5)
bench(2.75, 9.4, 3.35, 11.2, along='y')
for y in np.arange(3.6, 15.2, 1.6): downlight(mbl, 4.12, y, ZC, 16)
for (a, b) in ((7.6, 7.5), (7.6, 9.5), (9.0, 6.2), (12.3, 8.0)): light_panel(mb, a - 0.3, b - 0.3, a + 0.3, b + 0.3, ZC, 26, (0.96, 0.97, 1.0))
bench(7.3, 7.3, 10.0, 8.0); analyzer(8.0, 7.65, 0.9, 0.5, 0.55); bench(9.4, 8.4, 10.3, 10.8, along='y')
finish(mb, 'i_lab')
mbl.obj('i_downlights', C)
VIEWS = {"B1_1_reception": ((14.85, 5.55, Z + 1.55), (18.4, 10.6, Z + 1.05), 17, 0.6),
         "B1_2_laboratory": ((-2.85, 5.05, Z + 1.55), (3.0, 8.4, Z + 0.95), 17, 0.6)}
render(VIEWS, "")
