"""Floors 1-4 (clinic floors, shared layout): unit A reception/waiting, unit B reception, lift lobby,
plus the specialty room of each floor (dental / laser / operating room / hair transplant).
usage: python3 interior_F.py F1 [view names...]"""
import sys; sys.path.insert(0, "/tmp/claude-0/s/453254569960/scratchpad/r3d/real")
KEY = sys.argv.pop(1)
from interior_lib import *
sc, M, cam, C, Z = init(KEY, context=True)
ZC = Z + 3.0
PAL = {'F1': dict(sofa='sage', chair='cognac', slat='walnut', vin=(0.74, 0.73, 0.70)),
       'F2': dict(sofa='blush', chair='cream', slat='oak', vin=(0.80, 0.76, 0.72)),
       'F3': dict(sofa='navy', chair='cream', slat='walnut', vin=(0.70, 0.74, 0.73)),
       'F4': dict(sofa='cream', chair='sage', slat='oak', vin=(0.76, 0.73, 0.69))}[KEY]
SIGNS = {'F1': (("کلینیک دندانپزشکی تخصصی", "SPECIALIST DENTAL CLINIC"), ("کلینیک دندانپزشکی تخصصی", "SPECIALIST DENTAL CLINIC")),
         'F2': (("کلینیک زیبایی پوست و لیزر", "SKIN & LASER CLINIC"), ("کاشت مژه و ابرو", "LASH & BROW STUDIO")),
         'F3': (("کلینیک جراحی محدود", "DAY-SURGERY CLINIC"), ("کلینیک لاغری و تناسب اندام", "SLIMMING & BODY CONTOURING")),
         'F4': (("کلینیک کاشت مو", "HAIR TRANSPLANT CLINIC"), ("کلینیک پوست", "DERMATOLOGY CLINIC"))}[KEY]
for i, (fa, en) in enumerate(SIGNS):
    sign('sg%d' % i, 460, 120, [(230, 58, fa, 32, 'c', GOLDT)], en=[(230, 96, en, 14, (0.45, 0.40, 0.34))])
SOFA, CHAIR, SLAT = X[PAL['sofa']], X[PAL['chair']], X[PAL['slat']]
X['vin'] = vinyl('i_vinyl', PAL['vin'])

# ---------------- floors
mb = S.MB()
floor_cap(mb, [(5.7, 2.62, 14.1, 5.08), (4.5, 5.08, 12.8, 11.3)], Z, X['floor'])
floor_cap(mb, [(0.45, 5.13, 4.5, 10.25)], Z, X['oakfloor'])
floor_cap(mb, [(-0.45, 0.1, 5.7, 5.13), (0.45, 10.25, 5.7, 15.4), (5.7, 11.3, 12.8, 15.4)], Z, X['vin'])
floor_cap(mb, [(12.8, 5.08, 14.1, 15.4), (14.1, 0.1, 19.8, 15.4)], Z, X['porc'])
finish(mb, 'i_floor', 0)
# ---------------- ceiling
mb = S.MB(); mbl = S.MB()
COF = [(1.0, 5.6, 4.15, 9.9), (14.9, 3.25, 19.3, 6.6)]
if KEY == 'F2': COF.append((0.5, 0.8, 3.9, 4.5))
outline = [(-0.42, 0.15), (19.70, 0.15), (19.70, 15.32), (0.48, 15.32), (0.48, 5.12), (-0.42, 5.12)]
ZK = ceiling(mb, outline, ZC, COF)
finish(mb, 'i_ceiling', 0)
for c_ in COF: grid_lights(mbl, *c_, ZK, 1.6, 26)
for x in np.arange(6.2, 14.0, 1.5): downlight(mbl, x, 3.6, ZC, 22)
for y in np.arange(5.8, 11.0, 1.5): downlight(mbl, 6.3, y, ZC, 20)
for x in (13.4,):
    for y in np.arange(6.0, 10.0, 1.6): downlight(mbl, x, y, ZC, 18)

mb = S.MB()
# ---------------- lift lobby (shared): marble portals, bronze frames, steel doors
sign('lift1', 200, 50, [(100, 34, "آسانسور ۱", 26, 'c', GOLDT)]); sign('lift2', 200, 50, [(100, 34, "آسانسور ۲", 26, 'c', GOLDT)])
for (sx0, sx1, lab) in ((5.84, 7.61, 'lift2'), (7.69, 9.21, 'lift1')):
    mx = (sx0 + sx1) / 2
    panel_x(mb, 2.622, sx0 - 0.02, sx1 + 0.02, Z, ZC, X['wallm'], +1)
    mb.box(mx - 0.55, 2.62, mx + 0.55, 2.66, Z, Z + 2.25, X['bronze'])
    mb.box(mx - 0.48, 2.655, mx - 0.005, 2.672, Z, Z + 2.18, X['steel']); mb.box(mx + 0.005, 2.655, mx + 0.48, 2.672, Z, Z + 2.18, X['steel'])
    panel_x(mb, 2.674, mx - 0.42, mx + 0.42, Z + 2.42, Z + 2.63, X[lab], +1)
    mb.box(sx1 - 0.16, 2.66, sx1 - 0.08, 2.68, Z + 1.0, Z + 1.25, X['bronze'])
mb.box(9.21, 2.62, 9.50, 2.70, Z, ZC, X['wallm'])

# ---------------- unit A reception + waiting (x 0.5-4.5, y 5.13-10.25)
counter(mb, 1.5, 3.9, 5.95, 6.55, Z, 'x', front=+1)
mb.box(1.5, 5.45, 3.9, 5.95, Z + 0.72, Z + 0.75, X['walnut'])
for xm in (2.15, 3.25): monitor(mb, xm, 5.75, Z + 0.75, 0.0); office_chair(mb, xm, 5.40, Z, 0.0)
slats(mb, 'x', 5.17, 1.05, 4.45, Z, ZC, SLAT, face=+1)
mb.box(1.85, 5.22, 3.55, 5.26, Z + 1.30, Z + 2.45, X['wallm'])
panel_x(mb, 5.265, 1.95, 3.45, Z + 1.55, Z + 2.07, X['sg0'], +1)
mb.box(1.85, 5.26, 3.55, 5.30, Z + 2.455, Z + 2.47, X['led'])
rug(mb, 1.45, 7.0, 3.95, 9.65, Z)
armchair(mb, 1.12, 8.32, Z, frot(1, 0), SOFA, w=2.3)
for y in (7.62, 9.02): armchair(mb, 3.45, y, Z, frot(-1, 0), CHAIR, w=0.76)
coffee_table(mb, 2.3, 8.32, Z, 0.42)
for k in range(3): mb.box(2.15 + k * 0.04, 8.15, 2.42 + k * 0.04, 8.36, Z + 0.40 + k * 0.012, Z + 0.412 + k * 0.012, X['book'][k + 1])
mb.box(1.05, 10.10, 4.40, 10.20, Z, ZC, X['wallm'])                                  # marble cladding on the north frost wall
painting('artA', 30 + int(KEY[1]), [[0.62, 0.50, 0.36], [0.78, 0.68, 0.52], [0.40, 0.44, 0.36], [0.85, 0.80, 0.70]])
panel_x(mb, 10.088, 1.7, 3.7, Z + 1.20, Z + 2.25, X['artA'], -1); mb.box(1.67, 10.095, 3.73, 10.10, Z + 1.17, Z + 2.28, X['bronze'])
for (px, py) in ((2.3, 7.85), (2.3, 8.8)): pendant(mb, px, py, ZK, Z + 2.15, 0.16, 18)
# ---------------- unit B reception (x 14.6-19.6, y 2.94-6.92)
counter(mb, 14.8, 16.4, 6.20, 6.75, Z, 'x', front=-1)
mb.box(14.8, 6.75, 16.4, 7.25, Z + 0.72, Z + 0.75, X['walnut'])
monitor(mb, 15.6, 6.95, Z + 0.75, math.pi); office_chair(mb, 15.6, 7.45, Z, math.pi)
slats(mb, 'x', 6.90, 16.45, 19.58, Z, ZC, SLAT, face=-1)
mb.box(17.15, 6.82, 18.85, 6.86, Z + 1.30, Z + 2.45, X['wallm'])
panel_x(mb, 6.815, 17.25, 18.75, Z + 1.55, Z + 2.07, X['sg1'], -1)
mb.box(17.15, 6.78, 18.85, 6.82, Z + 2.455, Z + 2.47, X['led'])
rug(mb, 16.7, 3.25, 19.45, 5.75, Z)
armchair(mb, 19.22, 4.5, Z, frot(-1, 0), SOFA, w=2.2)
for y in (3.85, 5.15): armchair(mb, 17.05, y, Z, frot(1, 0), CHAIR, w=0.76)
coffee_table(mb, 18.1, 4.5, Z, 0.40)
mb.box(14.65, 2.98, 16.2, 3.06, Z, ZC, X['wallm'])
painting('artB', 40 + int(KEY[1]), [[0.55, 0.60, 0.58], [0.78, 0.72, 0.60], [0.35, 0.40, 0.38], [0.88, 0.84, 0.76]])
panel_x(mb, 3.065, 14.85, 16.0, Z + 1.25, Z + 2.05, X['artB'], +1)
for (px, py) in ((18.1, 4.1), (18.1, 4.9)): pendant(mb, px, py, ZK, Z + 2.15, 0.15, 16)
finish(mb, 'i_furniture')
potted('ip1', 0.95, 9.80, Z, 1.6); potted('ip2', 4.15, 6.95, Z, 1.3, 0.24); potted('ip4', 19.25, 6.55, Z, 1.5, 0.25)
potted('ip5', 6.2, 4.6, Z, 1.4, 0.24); potted('ip6', 13.5, 4.6, Z, 1.4, 0.24)

# ---------------- specialty rooms
def T_(x, y, z, ang):
    c, s = math.cos(ang), math.sin(ang); return (lambda a, b, h: (x + a * c - b * s, y + a * s + b * c, z + h)), (-s, c, 0.0), (c, s, 0.0)
def recliner(mb, x, y, z, ang, up, shell=None, L=1.0):
    """dental / procedure chair: pedestal, seat, reclined back, headrest, leg rest (head toward +a)"""
    T, W, A = T_(x, y, z, ang); shell = shell or X['eq']
    beam(mb, T(-0.35, 0, 0.03), T(0.60, 0, 0.03), W, 0.52, 0.06, shell)
    beam(mb, T(0.12, 0, 0.06), T(0.12, 0, 0.46), A, 0.48, 0.34, shell)
    beam(mb, T(-0.25, 0, 0.47), T(0.32, 0, 0.47), W, 0.50, 0.06, shell)
    beam(mb, T(-0.25, 0, 0.54), T(0.32, 0, 0.52), W, 0.56, 0.11, up)
    beam(mb, T(0.34, 0, 0.57), T(0.34 + 0.66 * L, 0, 0.84), W, 0.54, 0.11, up)
    beam(mb, T(0.40 + 0.66 * L, 0, 0.88), T(0.66 + 0.66 * L, 0, 0.93), W, 0.28, 0.08, up)
    beam(mb, T(-0.27, 0, 0.53), T(-0.27 - 0.62 * L, 0, 0.43), W, 0.48, 0.10, up)
    beam(mb, T(-0.27 - 0.62 * L, 0, 0.43), T(-0.33 - 0.62 * L, 0, 0.30), W, 0.40, 0.04, shell)
    for sb in (0.33, -0.33):
        beam(mb, T(0.0, sb, 0.67), T(0.42, sb, 0.69), W, 0.08, 0.05, shell); tube(mb, T(0.2, sb, 0.5), T(0.2, sb, 0.67), 0.02, 0.02, X['chrome'], 8)
    return T, W, A
def med_stool(mb, x, y, z, m):
    for k in range(5):
        ang = k * 2 * math.pi / 5; tube(mb, (x, y, z + 0.07), (x + 0.26 * math.cos(ang), y + 0.26 * math.sin(ang), z + 0.04), 0.016, 0.012, X['chrome'], 6)
        mb.cyl(x + 0.26 * math.cos(ang), y + 0.26 * math.sin(ang), 0.025, z, z + 0.04, X['black'], n=8)
    mb.cyl(x, y, 0.022, z + 0.07, z + 0.50, X['chrome'], n=10); mb.cyl(x, y, 0.20, z + 0.50, z + 0.58, m, n=24)
def dental_unit(mb, x, y, z, ang):
    T, W, A = recliner(mb, x, y, z, ang, X['teal'])
    tube(mb, T(0.78, -0.56, 0.0), T(0.78, -0.56, 0.86), 0.075, 0.075, X['eq'], 16)
    tube(mb, T(0.78, -0.50, 0.86), T(0.78, -0.50, 0.94), 0.12, 0.14, X['solid'], 20)
    tube(mb, T(0.10, 0.36, 0.46), T(0.10, 0.62, 0.80), 0.03, 0.03, X['eq'], 8)
    beam(mb, T(0.0, 0.64, 0.83), T(0.52, 0.64, 0.83), W, 0.40, 0.05, X['eq'])
    for k in range(4): tube(mb, T(0.06 + k * 0.1, 0.84, 0.86), T(0.06 + k * 0.1, 0.84, 1.02), 0.012, 0.010, X['eqgrey'], 6)
    tube(mb, T(0.78, -0.56, 0.94), T(0.78, -0.56, 2.08), 0.035, 0.035, X['eq'], 10)
    tube(mb, T(0.78, -0.56, 2.08), T(1.08, -0.05, 2.08), 0.03, 0.03, X['eq'], 10)
    tube(mb, T(1.08, -0.05, 2.08), T(1.08, -0.02, 1.98), 0.025, 0.025, X['eq'], 8)
    hc = T(1.08, 0.0, 1.93); ellipsoid(mb, hc, 0.22, 0.22, 0.06, X['eq'], 10)
    disc(mb, (hc[0], hc[1], hc[2] - 0.062), (0, 0, -1), 0.13, X['ledw'], 20)
    ld = bpy.data.lights.new("dent", 'SPOT'); ld.energy = 35; ld.spot_size = math.radians(40); ld.spot_blend = 0.5; ld.shadow_soft_size = 0.08; ld.color = (1.0, 0.96, 0.90)
    ob = bpy.data.objects.new("dent", ld); C.objects.link(ob); ob.location = (hc[0], hc[1], hc[2] - 0.08)
    beam(mb, T(0.78, -0.70, 1.45), T(0.78, -0.70, 1.80), A, 0.46, 0.03, X['black']); beam(mb, T(0.795, -0.70, 1.47), T(0.795, -0.70, 1.78), A, 0.42, 0.005, X['scrn'])
    tube(mb, T(0.78, -0.56, 1.6), T(0.78, -0.68, 1.6), 0.015, 0.015, X['eq'], 6)
    med_stool(mb, *T(1.55, 0.45, 0)[:2], z, X['teal']); med_stool(mb, *T(1.25, -0.85, 0)[:2], z, X['teal'])

mb = S.MB()
if KEY == 'F1':          # ROOM 2 unit A: orthodontics, two dental units facing the street glazing
    for yy in (11.55, 13.75): dental_unit(mb, 2.6, yy, Z, math.pi)
    mb.box(1.6, 12.58, 3.6, 12.72, Z, Z + 1.05, X['walnut']); mb.box(1.6, 12.62, 3.6, 12.68, Z + 1.05, Z + 1.75, M['frost']); mb.box(1.6, 12.6, 3.6, 12.7, Z + 1.75, Z + 1.77, X['bronze'])
    mb.box(3.7, 14.72, 5.58, 15.25, Z, Z + 0.10, X['black']); mb.box(3.7, 14.72, 5.58, 15.24, Z + 0.10, Z + 0.88, X['lacq'])
    mb.box(3.68, 14.68, 5.6, 15.25, Z + 0.88, Z + 0.92, X['solid']); mb.box(3.7, 14.9, 5.58, 15.25, Z + 1.55, Z + 2.35, X['lacq'])
    mb.box(4.4, 14.8, 4.85, 15.1, Z + 0.86, Z + 0.921, X['steel']); tube(mb, (4.62, 15.15, Z + 0.92), (4.62, 15.0, Z + 1.18), 0.012, 0.012, X['chrome'])
    slats(mb, 'y', 5.62, 10.4, 15.2, Z, ZC, X['oak'], face=-1)
    light_panel(mb, 1.6, 11.2, 3.0, 11.9, ZC, 45); light_panel(mb, 1.6, 13.4, 3.0, 14.1, ZC, 45)
    for (x_, y_) in ((4.6, 11.0), (4.6, 12.8), (1.0, 15.0)): downlight(mbl, x_, y_, ZC, 18)
    potted('ip7', 1.0, 10.75, Z, 1.2, 0.22)
elif KEY == 'F2':        # ROOM 1 unit A: laser hair removal
    T, W, A = recliner(mb, 1.55, 1.55, Z, 0.0, X['leather'], L=1.25)
    beam(mb, T(-0.25, 0, 0.60), T(1.2, 0, 0.88), W, 0.50, 0.012, X['sheet'])
    lx, ly = 3.55, 0.88
    mb.box(lx - 0.25, ly - 0.30, lx + 0.25, ly + 0.30, Z + 0.05, Z + 0.30, X['eq'])
    for (a, b) in ((-0.2, -0.25), (0.2, -0.25), (-0.2, 0.25), (0.2, 0.25)): mb.cyl(lx + a, ly + b, 0.035, Z, Z + 0.05, X['black'], n=8)
    mb.box(lx - 0.22, ly - 0.26, lx + 0.22, ly + 0.26, Z + 0.30, Z + 1.10, X['eq']); mb.box(lx - 0.225, ly - 0.10, lx + 0.225, ly + 0.10, Z + 0.55, Z + 0.95, X['blush'])
    beam(mb, (lx, ly - 0.2, Z + 1.12), (lx, ly + 0.05, Z + 1.40), (1, 0, 0), 0.40, 0.03, X['black']); beam(mb, (lx - 0.016, ly - 0.2, Z + 1.13), (lx - 0.016, ly + 0.05, Z + 1.39), (1, 0, 0), 0.36, 0.005, X['scrn'])
    tube(mb, (lx + 0.1, ly + 0.2, Z + 1.10), (lx + 0.1, ly + 0.25, Z + 1.55), 0.025, 0.025, X['eq'], 8)
    tube(mb, (lx + 0.1, ly + 0.25, Z + 1.55), (lx - 0.55, ly + 0.45, Z + 1.35), 0.02, 0.02, X['eq'], 8)
    tube(mb, (lx - 0.55, ly + 0.45, Z + 1.35), (lx - 0.85, ly + 0.6, Z + 1.05), 0.03, 0.022, X['eq'], 8)
    stool(mb, 2.3, 2.5, Z, 0.58, X['blush'])
    slats(mb, 'x', 0.30, -0.30, 4.40, Z, ZC, X['blush'], pitch=0.05, w=0.035, d=0.025, face=+1)
    mb.box(-0.32, 3.7, -0.05, 4.75, Z + 0.0, Z + 0.80, X['lacq']); mb.box(-0.34, 3.68, 0.0, 4.77, Z + 0.80, Z + 0.84, X['solid'])
    panel_y(mb, -0.04, 3.85, 4.6, Z + 1.15, Z + 2.05, X['mirror'], +1); mb.box(-0.06, 3.82, -0.04, 4.63, Z + 1.12, Z + 2.08, X['ledw'])
    potted('ip7', 4.1, 0.7, Z, 1.3, 0.22)
elif KEY == 'F3':        # ROOM 3 unit A: outpatient operating room
    X['orw'] = pbr('i_orwall', (0.40, 0.58, 0.56), 0.35, coat=0.3)
    for (a, b, c, d) in ((5.82, 11.45, 5.86, 15.22), (12.70, 11.45, 12.74, 15.22)): mb.box(a, b, c, d, Z, ZC, X['orw'])
    mb.box(5.86, 15.18, 12.70, 15.22, Z, ZC, X['orw']); mb.box(6.75, 11.42, 12.70, 11.46, Z, ZC, X['orw'])
    tx, ty = 9.25, 13.35
    mb.box(tx - 0.35, ty - 0.25, tx + 0.45, ty + 0.25, Z, Z + 0.06, X['eqgrey']); mb.box(tx - 0.12, ty - 0.14, tx + 0.22, ty + 0.14, Z + 0.06, Z + 0.80, X['eq'])
    mb.box(tx - 1.0, ty - 0.27, tx + 1.05, ty + 0.27, Z + 0.80, Z + 0.86, X['steel']); mb.box(tx - 0.98, ty - 0.26, tx + 1.03, ty + 0.26, Z + 0.86, Z + 0.95, X['navy'])
    mb.box(tx + 0.1, ty + 0.27, tx + 0.35, ty + 0.85, Z + 0.86, Z + 0.90, X['navy'])
    mb.box(tx - 0.98, ty - 0.26, tx - 0.3, ty + 0.26, Z + 0.95, Z + 0.96, X['sheet'])
    hx, hy = tx, ty; tube(mb, (hx, hy, ZC), (hx, hy, ZC - 0.55), 0.06, 0.06, X['eq'], 16)
    for (ex, ey, ez) in ((tx - 0.55, ty - 0.45, Z + 2.05), (tx + 0.55, ty + 0.40, Z + 1.95)):
        tube(mb, (hx, hy, ZC - 0.5), (ex, ey, ZC - 0.45), 0.03, 0.03, X['eq'], 10); tube(mb, (ex, ey, ZC - 0.45), (ex, ey, ez + 0.08), 0.025, 0.025, X['eq'], 8)
        ellipsoid(mb, (ex, ey, ez), 0.36, 0.36, 0.08, X['eq'], 14); disc(mb, (ex, ey, ez - 0.082), (0, 0, -1), 0.28, X['ledw'], 28, 0.08)
        ld = bpy.data.lights.new("or", 'SPOT'); ld.energy = 160; ld.spot_size = math.radians(45); ld.spot_blend = 0.6; ld.shadow_soft_size = 0.25; ld.color = (1.0, 0.98, 0.95)
        ob = bpy.data.objects.new("or", ld); C.objects.link(ob); ob.location = (ex, ey, ez - 0.1)
    ax_, ay_ = 10.9, 14.55
    mb.box(ax_ - 0.35, ay_ - 0.30, ax_ + 0.35, ay_ + 0.30, Z + 0.05, Z + 1.25, X['eqgrey']); mb.box(ax_ - 0.36, ay_ - 0.31, ax_ + 0.36, ay_ + 0.31, Z + 0.80, Z + 0.84, X['eq'])
    mb.box(ax_ - 0.25, ay_ - 0.32, ax_ + 0.25, ay_ - 0.30, Z + 1.30, Z + 1.62, X['black']); mb.box(ax_ - 0.23, ay_ - 0.325, ax_ + 0.23, ay_ - 0.32, Z + 1.32, Z + 1.60, X['scrn'])
    mb.box(ax_ - 0.04, ay_ - 0.04, ax_ + 0.04, ay_ + 0.04, Z + 1.25, Z + 1.30, X['eq'])
    tube(mb, (11.6, 12.4, ZC), (11.6, 12.4, Z + 2.3), 0.05, 0.05, X['eq'], 12); mb.box(11.3, 12.38, 11.9, 12.42, Z + 1.85, Z + 2.25, X['black']); mb.box(11.32, 12.375, 11.88, 12.38, Z + 1.87, Z + 2.23, X['scrn'])
    for (a, b) in ((11.75, 12.05), (7.2, 14.4)):
        mb.box(a - 0.5, b - 0.28, a + 0.5, b + 0.28, Z + 0.86, Z + 0.88, X['steel']); mb.box(a - 0.5, b - 0.28, a + 0.5, b + 0.28, Z + 0.25, Z + 0.27, X['steel'])
        for (dx, dy) in ((-0.47, -0.25), (0.47, -0.25), (-0.47, 0.25), (0.47, 0.25)): mb.cyl(a + dx, b + dy, 0.012, Z + 0.04, Z + 0.86, X['steel'], n=6); mb.cyl(a + dx, b + dy, 0.03, Z, Z + 0.04, X['black'], n=8)
        products(mb, a - 0.4, a + 0.4, b - 0.1, b + 0.1, Z + 0.88, 0.12, 'x', [X['steel'], X['eq'], X['chrome']])
    mb.box(7.9, 14.75, 10.2, 15.18, Z, Z + 2.2, X['steel']); mb.box(7.95, 14.74, 10.15, 14.75, Z + 0.9, Z + 2.15, X['glassI'])
    for lv in (1.25, 1.65, 2.0): mb.box(7.95, 14.8, 10.15, 15.15, Z + lv, Z + lv + 0.02, X['glassI']); products(mb, 8.0, 10.1, 14.85, 15.1, Z + lv + 0.02, 0.2)
    mb.box(12.66, 12.2, 12.70, 14.2, Z + 1.30, Z + 2.25, X['black']); panel_y(mb, 12.655, 12.25, 14.15, Z + 1.35, Z + 2.2, X['scrn'], -1)
    mb.box(7.95, 12.35, 10.55, 14.35, ZC - 0.002, ZC, X['steel'])
    for (a, b, c, d) in ((8.0, 12.4, 9.25, 13.32), (9.3, 12.4, 10.5, 13.32), (8.0, 13.38, 9.25, 14.3), (9.3, 13.38, 10.5, 14.3)): hpanel(mb, a, b, c, d, ZC - 0.003, X['panel'])
    ld = bpy.data.lights.new("lam", 'AREA'); ld.shape = 'RECTANGLE'; ld.size = 2.5; ld.size_y = 1.9; ld.energy = 200; ld.color = (0.97, 0.98, 1.0)
    ob = bpy.data.objects.new("lam", ld); C.objects.link(ob); ob.location = (9.25, 13.35, ZC - 0.01)
    for (x_, y_) in ((6.6, 12.2), (6.6, 14.5), (12.0, 14.6), (12.0, 12.1)): light_panel(mb, x_ - 0.3, y_ - 0.3, x_ + 0.3, y_ + 0.3, ZC, 30, (0.97, 0.98, 1.0))
elif KEY == 'F4':        # ROOM 3 unit A: hair transplant procedure room
    slats(mb, 'x', 15.22, 5.9, 12.7, Z, ZC, X['oak'], face=-1)
    T, W, A = recliner(mb, 8.7, 13.3, Z, 0.0, X['cognac'], X['eq'], L=1.3)
    for (sx, sy) in ((10.15, 12.7), (10.25, 13.95), (8.2, 12.45)): med_stool(mb, sx, sy, Z, X['cognac'])
    for (bx, by, ex, ey) in ((10.9, 12.2, 9.95, 13.0), (10.9, 14.5, 9.95, 13.6)):
        mb.cyl(bx, by, 0.25, Z, Z + 0.03, X['eq'], n=20); tube(mb, (bx, by, Z + 0.03), (bx, by, Z + 1.6), 0.02, 0.02, X['chrome'], 8)
        tube(mb, (bx, by, Z + 1.6), (ex, ey, Z + 1.75), 0.015, 0.015, X['chrome'], 8); tube(mb, (ex, ey, Z + 1.75), (ex, ey, Z + 1.55), 0.015, 0.015, X['chrome'], 8)
        ellipsoid(mb, (ex, ey, Z + 1.52), 0.14, 0.14, 0.04, X['eq'], 10); disc(mb, (ex, ey, Z + 1.478), (0, 0, -1), 0.1, X['ledw'], 20, 0.04)
        point(ex, ey, Z + 1.4, 12, (1.0, 0.96, 0.9), 0.05)
    mb.box(6.2, 14.55, 8.2, 15.15, Z + 0.72, Z + 0.75, X['solid'])
    for (a, b) in ((6.25, 14.6), (8.1, 14.6), (6.25, 15.05), (8.1, 15.05)): mb.box(a - 0.02, b - 0.02, a + 0.02, b + 0.02, Z, Z + 0.72, X['steel'])
    for mx_ in (6.7, 7.6):
        mb.box(mx_ - 0.1, 14.8, mx_ + 0.1, 15.0, Z + 0.75, Z + 0.77, X['black']); tube(mb, (mx_, 14.95, Z + 0.77), (mx_, 14.95, Z + 1.15), 0.02, 0.02, X['black'], 8)
        tube(mb, (mx_, 14.95, Z + 1.12), (mx_, 14.78, Z + 1.05), 0.035, 0.03, X['eq'], 10); tube(mb, (mx_, 14.78, Z + 1.05), (mx_, 14.78, Z + 0.88), 0.02, 0.015, X['black'], 8)
        office_chair(mb, mx_, 14.2, Z, math.pi)
    mb.box(10.8, 11.6, 11.8, 12.0, Z + 0.85, Z + 0.87, X['steel']); mb.box(10.8, 11.6, 11.8, 12.0, Z + 0.25, Z + 0.27, X['steel'])
    for (dx, dy) in ((10.83, 11.63), (11.77, 11.63), (10.83, 11.97), (11.77, 11.97)): mb.cyl(dx, dy, 0.012, Z, Z + 0.86, X['steel'], n=6)
    products(mb, 10.9, 11.7, 11.7, 11.9, Z + 0.87, 0.12, 'x', [X['steel'], X['eq'], X['chrome']])
    mb.box(12.66, 12.6, 12.70, 13.9, Z + 1.25, Z + 1.98, X['black']); panel_y(mb, 12.655, 12.65, 13.85, Z + 1.29, Z + 1.94, X['scrn'], -1)
    for (x_, y_) in ((8.0, 12.6), (8.0, 14.0), (9.6, 12.6), (9.6, 14.0)): light_panel(mb, x_ - 0.3, y_ - 0.3, x_ + 0.3, y_ + 0.3, ZC, 40)
    for (x_, y_) in ((6.5, 12.0), (12.0, 12.0), (12.0, 14.6), (6.6, 14.0)): downlight(mbl, x_, y_, ZC, 18)
    potted('ip7', 12.25, 14.8, Z, 1.3, 0.22)
    painting('artH', 55, [[0.60, 0.48, 0.34], [0.80, 0.72, 0.58], [0.42, 0.46, 0.40]])
    panel_y(mb, 12.69, 14.2, 15.0, Z + 1.1, Z + 2.1, X['artH'], -1)
finish(mb, 'i_special')
RM = {'R1A': (-0.3, 0.3, 4.4, 5.0), 'R2A': (0.7, 10.35, 5.55, 15.2), 'R3A': (5.9, 11.45, 12.65, 15.2), 'R4A': (8.3, 7.35, 12.6, 11.2),
      'R1B': (14.2, 0.35, 19.6, 2.85), 'R2B': (16.0, 7.05, 19.6, 9.9), 'R3B': (12.9, 10.1, 19.6, 15.2)}
SPEC = {'F1': 'R2A', 'F2': 'R1A', 'F3': 'R3A', 'F4': 'R3A'}[KEY]
for k_, r_ in RM.items():
    if k_ != SPEC: grid_lights(mbl, *r_, ZC, 2.0, 18)
mbl.obj('i_downlights', C)

VIEWS = {'F1': {"F1_1_reception": ((7.85, 8.75, Z + 1.58), (0.8, 7.3, Z + 1.30), 18, 0.5),
                "F1_2_dental_suite": ((5.25, 10.62, Z + 1.62), (1.1, 13.5, Z + 0.95), 17, 0.5)},
         'F2': {"F2_1_reception": ((7.85, 8.75, Z + 1.58), (0.8, 7.3, Z + 1.30), 18, 0.5),
                "F2_2_laser_room": ((4.2, 4.72, Z + 1.62), (0.4, 1.3, Z + 0.9), 17, 0.5)},
         'F3': {"F3_1_reception_B": ((14.75, 3.30, Z + 1.58), (19.2, 6.4, Z + 1.30), 17, 0.5),
                "F3_2_operating_room": ((6.25, 11.75, Z + 1.65), (11.4, 14.5, Z + 1.0), 17, -0.7)},
         'F4': {"F4_1_reception": ((7.85, 8.75, Z + 1.58), (0.8, 7.3, Z + 1.30), 18, 0.5),
                "F4_2_hair_transplant": ((6.25, 11.75, Z + 1.65), (11.4, 14.4, Z + 1.0), 17, 0.0)}}[KEY]
render(VIEWS, "")
