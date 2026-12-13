"""Ground floor interior renders (eye level): pharmacy, lift lobby, rear shop. Warm cove lighting, marble, walnut, bronze."""
import sys, os, math, random, time
import bpy, numpy as np
from PIL import Image, ImageFilter
R3 = "/tmp/claude-0/s/453254569960/scratchpad/r3d"
sys.path.insert(0, R3 + "/real"); sys.path.insert(0, R3)
import scene_real as SR, scene as S
from scene_real import N, L, new_mat, pbr, setin, tile_mat, wood_mat, coord, noise, ramp, bump, link_coll
OUT = R3 + "/real/interior"; os.makedirs(OUT, exist_ok=True)
sc, M, roots, colls, ctx, movers, studio, cam = SR.build_all()
Z = SR.LEV['G']; rnd = random.Random(3)
for o in bpy.data.objects:
    if '_cut_' in o.name or o.name in ('furn_G',): o.hide_render = True
studio.hide_render = True
C = link_coll("INTERIOR_G", colls['G'])
for key_, col_ in (('col', (0.80, 0.77, 0.71)), ('wall', (0.82, 0.78, 0.71))):
    for n_ in M[key_].node_tree.nodes:
        if n_.type == 'VALTORGB':
            n_.color_ramp.elements[0].color = (*[c * 0.98 for c in col_], 1); n_.color_ramp.elements[-1].color = (*[min(1, c * 1.02) for c in col_], 1)
WARM = (1.0, 0.80, 0.60)

# ------------------------------------------------------------------ materials
def marble(name, base=(0.86, 0.83, 0.77), vein=(0.66, 0.61, 0.54), tile=0.8):
    m, nt, b, out = new_mat(name)
    v = coord(nt, 'Object')
    nz = N(nt, 'ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.7; nz.inputs['Detail'].default_value = 10; nz.inputs['Distortion'].default_value = 1.5
    L(nt, v, nz.inputs['Vector'])
    wv = N(nt, 'ShaderNodeTexWave', wave_type='BANDS'); wv.inputs['Scale'].default_value = 0.9; wv.inputs['Distortion'].default_value = 5.0; wv.inputs['Detail'].default_value = 6
    L(nt, nz.outputs['Color'], wv.inputs['Vector'])
    vr = ramp(nt, wv.outputs['Fac'], [(0.0, vein), (0.02, base), (0.5, tuple(c * 0.985 for c in base)), (0.98, base), (1.0, vein)])
    br = N(nt, 'ShaderNodeTexBrick'); L(nt, v, br.inputs['Vector']); br.inputs['Brick Width'].default_value = tile; br.inputs['Row Height'].default_value = tile
    br.inputs['Mortar Size'].default_value = 0.0025; br.inputs['Color1'].default_value = (1, 1, 1, 1); br.inputs['Color2'].default_value = (0.96, 0.96, 0.96, 1)
    br.inputs['Mortar'].default_value = (0.55, 0.52, 0.48, 1); br.offset = 0.0
    mm = N(nt, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); mm.inputs[0].default_value = 1.0
    L(nt, vr, mm.inputs[6]); L(nt, br.outputs['Color'], mm.inputs[7]); L(nt, mm.outputs[2], b.inputs['Base Color'])
    setin(b, 'Roughness', 0.07); setin(b, 'Coat Weight', 0.3); setin(b, 'Coat Roughness', 0.03)
    return m
def emit(name, col=WARM, s=12.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    o = N(nt, 'ShaderNodeOutputMaterial'); e = N(nt, 'ShaderNodeEmission'); e.inputs[0].default_value = (*col, 1); e.inputs[1].default_value = s
    L(nt, e.outputs[0], o.inputs['Surface']); return m
def imgmat(name, path, emit_s=0.0, rough=0.4):
    m, nt, b, out = new_mat(name)
    im = N(nt, 'ShaderNodeTexImage'); im.image = bpy.data.images.load(path)
    L(nt, im.outputs['Color'], b.inputs['Base Color']); L(nt, im.outputs['Alpha'], b.inputs['Alpha']); setin(b, 'Roughness', rough)
    if emit_s: L(nt, im.outputs['Color'], b.inputs['Emission Color']); setin(b, 'Emission Strength', emit_s)
    return m
X = {}
X['floor'] = marble('i_marble_floor')
X['wallm'] = marble('i_marble_wall', (0.84, 0.81, 0.75), (0.62, 0.57, 0.50), 1.2)
X['plaster'] = pbr('i_plaster', (0.80, 0.76, 0.69), 0.8, var=0.02)
X['ceil'] = pbr('i_ceiling', (0.86, 0.85, 0.83), 0.85)
X['walnut'] = wood_mat('i_walnut', (0.20, 0.11, 0.05), (0.30, 0.17, 0.08), 16.0, 0.35, 0.25)
X['oak'] = wood_mat('i_oak', (0.50, 0.35, 0.20), (0.62, 0.46, 0.29), 14.0, 0.4, 0.2)
X['bronze'] = pbr('i_bronze', (0.62, 0.42, 0.24), 0.28, metal=1.0)
X['steel'] = pbr('i_brushed', (0.68, 0.68, 0.67), 0.22, metal=1.0)
X['lacq'] = pbr('i_lacquer', (0.86, 0.85, 0.82), 0.18, coat=0.5)
X['solid'] = pbr('i_solid', (0.91, 0.90, 0.87), 0.15, coat=0.4)
X['fabric'] = pbr('i_fabric', (0.55, 0.47, 0.38), 0.9, sheen=0.8, bumps=0.15, bscale=400)
X['black'] = pbr('i_black', (0.02, 0.02, 0.022), 0.3)
X['screen'] = pbr('i_screen', (0.01, 0.012, 0.015), 0.05, spec=0.8)
X['led'] = emit('i_led', WARM, 14.0); X['ledw'] = emit('i_ledw', (1.0, 0.92, 0.82), 9.0); X['dl'] = emit('i_downlight', (1.0, 0.86, 0.70), 40.0)
X['shelfled'] = emit('i_shelfled', (1.0, 0.95, 0.88), 5.0)
X['cross'] = emit('i_cross', (0.1, 0.95, 0.25), 8.0)
X['glassI'] = SR.glass_mat('i_glass', (0.92, 0.95, 0.95), 0.08)
X['pot'] = pbr('i_pot', (0.80, 0.77, 0.71), 0.5, var=0.05)
PCOL = [(0.92, 0.92, 0.90)] * 6 + [(0.86, 0.88, 0.90)] * 3 + [(0.30, 0.48, 0.70), (0.62, 0.22, 0.24), (0.28, 0.56, 0.45), (0.86, 0.66, 0.36), (0.60, 0.48, 0.66), (0.88, 0.70, 0.72), (0.45, 0.66, 0.78)]
PROD = [pbr('i_prod%d' % i, c, 0.35, coat=0.2) for i, c in enumerate(PCOL)]
# --- signage & art textures (Persian text via the plan text engine)
sys.path.insert(0, "/tmp/claude-0/s/453254569960/scratchpad/b")
import pymupdf as fitz
from plan import Plan
def sign_png(path, w, h, lines, bg=None, fg=(0.24, 0.20, 0.16), en=()):
    d = fitz.open(); pg = d.new_page(width=w, height=h); P = Plan(pg, 0, 0, 1, lambda y: 0)
    if bg: P.sh.draw_rect(fitz.Rect(0, 0, w, h)); P.sh.finish(fill=bg, color=None)
    for (x, y, t, sz, al, col) in lines: P.fapt(x, y, t, size=sz, align=al, color=col or fg)
    for (x, y, t, sz, col) in en: P.enpt(x, y, t, size=sz, bold=True, color=col or fg, align='c')
    P.commit(); pg.get_pixmap(dpi=300, alpha=bg is None).save(path); return path
SG = OUT + "/tex"; os.makedirs(SG, exist_ok=True)
GOLDT = (0.55, 0.40, 0.22)
sign_png(SG + "/lift1.png", 200, 50, [(100, 34, "آسانسور ۱", 26, 'c', GOLDT)])
sign_png(SG + "/lift2.png", 200, 50, [(100, 34, "آسانسور ۲", 26, 'c', GOLDT)])
FLOORS = [("بام", "روف گاردن و کافه بام"), ("طبقه چهارم", "کلینیک کاشت مو و پوست"), ("طبقه سوم", "کلینیک جراحی محدود و لاغری"), ("طبقه دوم", "کلینیک زیبایی"),
          ("طبقه اول", "کلینیک دندانپزشکی تخصصی"), ("همکف", "داروخانه و فروشگاه"), ("منفی ۱", "آزمایشگاه تشخیص طبی"), ("منفی ۲ و ۳", "پارکینگ"), ("منفی ۴", "مرکز تصویربرداری پزشکی")]
sign_png(SG + "/directory.png", 300, 520, [(150, 46, "راهنمای طبقات", 26, 'c', GOLDT)] +
         [(280, 100 + i * 46, a, 15, 'r', (0.20, 0.17, 0.14)) for i, (a, b) in enumerate(FLOORS)] +
         [(280, 120 + i * 46, b, 11, 'r', (0.45, 0.40, 0.34)) for i, (a, b) in enumerate(FLOORS)], bg=(0.95, 0.93, 0.89))
sign_png(SG + "/pharmacy.png", 400, 90, [(300, 62, "داروخانه", 46, 'c', (0.20, 0.17, 0.14))], en=[(300, 84, "PHARMACY", 13, (0.45, 0.40, 0.34))])
sign_png(SG + "/welcome.png", 420, 60, [(210, 40, "سلامت شما، اولویت ما", 26, 'c', (0.40, 0.33, 0.25))])
def painting(path, seed):
    r = np.random.default_rng(seed); W_, H_ = 1200, 800; im = np.ones((H_, W_, 3)) * np.array([0.90, 0.87, 0.80])
    yy, xx = np.mgrid[0:H_, 0:W_]
    for k in range(26):
        cx, cy = r.uniform(0, W_), r.uniform(H_ * 0.25, H_ * 0.85); rx, ry = r.uniform(60, 260), r.uniform(30, 140)
        col = np.array([[0.36, 0.45, 0.30], [0.55, 0.58, 0.40], [0.25, 0.33, 0.25], [0.70, 0.62, 0.45], [0.48, 0.52, 0.50]][r.integers(5)])
        a = np.exp(-(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2)) * r.uniform(0.3, 0.8)
        im = im * (1 - a[..., None]) + col * a[..., None]
    img = Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3)); img.save(path); return path
painting(SG + "/art1.png", 7); painting(SG + "/art2.png", 21)
X['lift1'] = imgmat('i_lift1', SG + "/lift1.png"); X['lift2'] = imgmat('i_lift2', SG + "/lift2.png")
X['dir'] = imgmat('i_dir', SG + "/directory.png", 0.12, 0.3); X['phs'] = imgmat('i_phs', SG + "/pharmacy.png", 0.0, 0.3)
X['welcome'] = imgmat('i_welcome', SG + "/welcome.png"); X['art1'] = imgmat('i_art1', SG + "/art1.png", 0.0, 0.6); X['art2'] = imgmat('i_art2', SG + "/art2.png", 0.0, 0.6)

# ------------------------------------------------------------------ geometry helpers
def quad(mb, p, m, uv=((0, 0), (1, 0), (1, 1), (0, 1))): mb.face(p, m, list(uv))
def panel_y(mb, x, y0, y1, z0, z1, m, face=+1):    # vertical image/panel in a plane x=const facing +x/-x
    p = [(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)] if face > 0 else [(x, y1, z0), (x, y0, z0), (x, y0, z1), (x, y1, z1)]
    quad(mb, p, m)
def panel_x(mb, y, x0, x1, z0, z1, m, face=+1):    # plane y=const facing +y/-y
    p = [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)] if face < 0 else [(x1, y, z0), (x0, y, z0), (x0, y, z1), (x1, y, z1)]
    quad(mb, p, m)
def products(mb, x0, x1, y0, y1, z, hmax=0.26, along='x'):
    a0, a1 = (x0, x1) if along == 'x' else (y0, y1); t = a0 + 0.02
    while t < a1 - 0.06:
        w = rnd.uniform(0.04, 0.09); h = rnd.uniform(0.07, hmax * 0.75); m = rnd.choice(PROD)
        d = rnd.uniform(0.6, 0.95)
        if along == 'x': mb.box(t, y0 + (y1 - y0) * (1 - d) / 2, min(t + w, a1), y1 - (y1 - y0) * (1 - d) / 2, z, z + h, m)
        else: mb.box(x0 + (x1 - x0) * (1 - d) / 2, t, x1 - (x1 - x0) * (1 - d) / 2, min(t + w, a1), z, z + h, m)
        t += w + rnd.uniform(0.004, 0.02)
def shelving(mb, x0, x1, y0, y1, z, levels, hgt, along='x', back=True, led=True):
    mb.box(x0, y0, x1, y1, z, z + 0.12, X['lacq'])                               # plinth
    for i, lv in enumerate(levels):
        if along == 'x': mb.box(x0, y0, x1, y1, z + lv, z + lv + 0.025, X['lacq'])
        else: mb.box(x0, y0, x1, y1, z + lv, z + lv + 0.025, X['lacq'])
        if led and i > 0:
            if along == 'x': mb.box(x0 + 0.02, (y0 + y1) / 2 - 0.006, x1 - 0.02, (y0 + y1) / 2 + 0.006, z + lv - 0.006, z + lv, X['shelfled'])
            else: mb.box((x0 + x1) / 2 - 0.006, y0 + 0.02, (x0 + x1) / 2 + 0.006, y1 - 0.02, z + lv - 0.006, z + lv, X['shelfled'])
        if lv + 0.3 < hgt: products(mb, x0, x1, y0, y1, z + lv + 0.025, min(0.28, (levels[i + 1] - lv - 0.06) if i + 1 < len(levels) else 0.26), along)
    mb.box(x0, y0, x1, y1, z + hgt - 0.03, z + hgt, X['lacq'])
    for s_ in ((x0, x0 + 0.025), (x1 - 0.025, x1)) if along == 'x' else ((y0, y0 + 0.025), (y1 - 0.025, y1)):
        if along == 'x': mb.box(s_[0], y0, s_[1], y1, z, z + hgt, X['lacq'])
        else: mb.box(x0, s_[0], x1, s_[1], z, z + hgt, X['lacq'])
def armchair(mb, x, y, z, rot=0.0, m=None):
    m = m or X['fabric']; c, s = math.cos(rot), math.sin(rot)
    T = lambda a, b: (x + a * c - b * s, y + a * s + b * c)
    def B(a0, b0, a1, b1, z0, z1, mm):
        pts = [T(a0, b0), T(a1, b0), T(a1, b1), T(a0, b1)]; mb.prism(pts, [], z0, z1, mm)
    B(-0.36, -0.34, 0.36, 0.34, z + 0.16, z + 0.44, m); B(-0.36, 0.20, 0.36, 0.36, z + 0.44, z + 0.82, m)
    B(-0.40, -0.34, -0.30, 0.36, z + 0.16, z + 0.62, m); B(0.30, -0.34, 0.40, 0.36, z + 0.16, z + 0.62, m)
    for a, b in ((-0.33, -0.30), (0.33, -0.30), (-0.33, 0.30), (0.33, 0.30)): mb.cyl(*T(a, b), 0.018, z, z + 0.16, X['bronze'], n=8)
def potted(name, x, y, z, h=1.6, r=0.28):
    mb = S.MB(); mb.cyl(x, y, r, z, z + 0.55, X['pot'], n=28); mb.cyl(x, y, r * 0.92, z + 0.54, z + 0.545, M['lawn'], n=28); mb.obj(name + '_pot', C)
    blobs = [(x + rnd.uniform(-0.12, 0.12), y + rnd.uniform(-0.12, 0.12), z + 0.55 + h * t, r * (1.4 - 0.6 * t), r * (1.4 - 0.6 * t), h * 0.22) for t in (0.25, 0.5, 0.75)]
    SR.make_shrubs(name, C, blobs, 2600, size=0.06, seed=len(name), M=M)

# ------------------------------------------------------------------ build
mb = S.MB()
# floor (marble) over the whole ground-floor interior, core excluded by being covered by the core walls
mb.cap([(-0.85, -0.2), (19.62, -0.2), (19.62, 15.27), (-0.85, 15.27)], [], Z + 0.004, X['floor'], True)
# ceiling: flat band at +3.6 with two raised coffers (cove LED) over pharmacy and shop
ZC = Z + 3.6; ZK = ZC + 0.32
cof = [(0.9, 4.4, 9.2, 14.2), (11.2, 3.8, 18.9, 14.2)]
mb.cap([(-0.85, 2.99), (19.62, 2.99), (19.62, 15.27), (-0.85, 15.27)], [[(a, b), (c, b), (c, d), (a, d)] for a, b, c, d in cof], ZC, X['ceil'], False)
mb.cap([(-0.85, -0.2), (4.88, -0.2), (4.88, 2.99), (-0.85, 2.99)], [], ZC, X['ceil'], False)
mb.cap([(14.13, -0.2), (19.62, -0.2), (19.62, 2.99), (14.13, 2.99)], [], ZC, X['ceil'], False)
mb.cap([(4.88, 2.62), (14.13, 2.62), (14.13, 2.99), (4.88, 2.99)], [], ZC, X['ceil'], False)
for a, b, c, d in cof:
    mb.cap([(a - 0.3, b - 0.3), (c + 0.3, b - 0.3), (c + 0.3, d + 0.3), (a - 0.3, d + 0.3)], [], ZK, X['ceil'], False)
    for (p0, p1) in (((a, b), (c, b)), ((c, b), (c, d)), ((c, d), (a, d)), ((a, d), (a, b))):
        mb.quad_side(p0, p1, ZC, ZC + 0.10, X['ceil'])                          # lip
        ox, oy = (p1[1] - p0[1]), -(p1[0] - p0[0]); ln = math.hypot(ox, oy); ox, oy = ox / ln * 0.12, oy / ln * 0.12
        mb.quad_side((p0[0] - ox, p0[1] - oy), (p1[0] - ox, p1[1] - oy), ZC + 0.04, ZK, X['ceil'])
        mb.box(min(p0[0], p1[0]) - 0.02, min(p0[1], p1[1]) - 0.02, max(p0[0], p1[0]) + 0.02, max(p0[1], p1[1]) + 0.02, ZC + 0.10, ZC + 0.115, X['led'])
mb.obj('i_ceiling', C)
# downlights + spot lamps
def downlight(x, y, z, power=28):
    power *= 1.35
    mbl.cyl(x, y, 0.06, z - 0.004, z, X['black'], n=16); mbl.cyl(x, y, 0.045, z - 0.006, z - 0.004, X['dl'], n=16)
    ld = bpy.data.lights.new("dl", 'SPOT'); ld.energy = power; ld.spot_size = math.radians(115); ld.spot_blend = 0.7; ld.shadow_soft_size = 0.04
    ld.color = (1.0, 0.82, 0.62); ob = bpy.data.objects.new("dl", ld); C.objects.link(ob); ob.location = (x, y, z - 0.01)
mbl = S.MB()
for a, b, c, d in cof:
    nx, ny = max(2, int((c - a) / 1.9)), max(2, int((d - b) / 1.9))
    for i in range(nx):
        for j in range(ny): downlight(a + (i + 0.5) * (c - a) / nx, b + (j + 0.5) * (d - b) / ny, ZK, 32)
for x in np.arange(0.2, 19.4, 1.6):
    downlight(x, 3.5 if 4.6 < x < 14.4 else 3.3, ZC)
for y in np.arange(5.0, 14.5, 1.8): downlight(-0.30, y, ZC, 20); downlight(10.45, y, ZC, 18)
for x in np.arange(0.6, 10.0, 1.8): downlight(x, 14.75, ZC, 18)
for x in np.arange(11.6, 19.0, 1.8): downlight(x, 14.75, ZC, 18)
for x in np.arange(15.0, 19.4, 1.4): downlight(x, 1.1, ZC, 20)
mbl.obj('i_downlights', C)
mb = S.MB()
# --- lift lobby: marble cladding, bronze frames, steel doors, signage, directory, bench, art
for (sx0, sx1, lab) in ((5.84, 7.61, 'lift2'), (7.69, 9.21, 'lift1')):
    mx = (sx0 + sx1) / 2
    panel_x(mb, 2.622, sx0 + 0.05, sx1 - 0.05, Z, ZC, X['wallm'], +1)
    mb.box(mx - 0.55, 2.62, mx + 0.55, 2.66, Z, Z + 2.25, X['bronze'])
    mb.box(mx - 0.48, 2.655, mx - 0.005, 2.672, Z, Z + 2.18, X['steel']); mb.box(mx + 0.005, 2.655, mx + 0.48, 2.672, Z, Z + 2.18, X['steel'])
    panel_x(mb, 2.674, mx - 0.42, mx + 0.42, Z + 2.42, Z + 2.63, X[lab], +1)
    mb.box(sx1 - 0.16, 2.66, sx1 - 0.08, 2.68, Z + 1.0, Z + 1.25, X['bronze']); mb.cyl(sx1 - 0.12, 2.685, 0.012, Z + 1.12, Z + 1.12, X['ledw'])
mb.box(5.20, 2.62, 5.82, 2.70, Z, ZC, X['walnut'])                                 # duct face: walnut
for k in range(10): mb.box(5.22 + k * 0.06, 2.70, 5.25 + k * 0.06, 2.73, Z, ZC, X['walnut'])
# directory board on the duct face and bench
panel_x(mb, 2.735, 5.26, 5.80, Z + 1.0, Z + 1.95, X['dir'], +1)
# stair door frame + fire glass
mb.box(10.4, 2.95, 12.0, 3.05, Z, Z + 2.25, X['bronze']); panel_x(mb, 3.06, 10.5, 11.9, Z + 0.05, Z + 2.18, X['glassI'], +1)
# --- pharmacy: cashier counter, dispensing counter, back-lit sign, shelving, gondolas
def counter(x0, x1, y0, y1, along='x'):
    mb.box(x0, y0, x1, y1, Z, Z + 0.10, X['bronze'])
    mb.box(x0 + 0.03, y0 + 0.03, x1 - 0.03, y1 - 0.03, Z + 0.10, Z + 0.98, X['walnut'])
    mb.box(x0 - 0.04, y0 - 0.04, x1 + 0.04, y1 + 0.04, Z + 0.98, Z + 1.04, X['solid'])
    if along == 'x': mb.box(x0 + 0.05, y0 - 0.01, x1 - 0.05, y0 + 0.01, Z + 0.10, Z + 0.115, X['led'])
    else: mb.box(x0 - 0.01, y0 + 0.05, x0 + 0.01, y1 - 0.05, Z + 0.10, Z + 0.115, X['led'])
counter(1.0, 3.4, 5.15, 5.80)
for xm in (1.6, 2.8):
    mb.box(xm - 0.24, 5.55, xm + 0.24, 5.58, Z + 1.10, Z + 1.42, X['screen']); mb.box(xm - 0.03, 5.56, xm + 0.03, 5.62, Z + 1.04, Z + 1.12, X['black'])
counter(9.50, 10.12, 5.6, 12.2, 'y')
shelving(mb, 10.20, 10.62, 5.6, 12.2, Z, [0.12, 0.55, 0.95, 1.35, 1.75], 2.3, 'y')
mb.box(10.20, 5.6, 10.62, 12.2, Z + 2.3, ZC, X['walnut'])
panel_y(mb, 10.195, 7.4, 10.4, Z + 2.55, Z + 3.22, X['phs'], -1)
mb.box(10.17, 6.55, 10.19, 7.15, Z + 2.62, Z + 2.78, X['cross']); mb.box(10.17, 6.77, 10.19, 6.93, Z + 2.40, Z + 3.00, X['cross'])
for i in range(5): mb.cyl(9.05, 6.4 + i * 1.35, 0.20, Z + 0.68, Z + 0.74, X['fabric'], n=20); mb.cyl(9.05, 6.4 + i * 1.35, 0.025, Z, Z + 0.68, X['bronze'], n=10); mb.cyl(9.05, 6.4 + i * 1.35, 0.2, Z, Z + 0.015, X['bronze'], n=20)
for (a, b) in ((0.6, 5.25), (5.9, 9.0), (9.65, 10.4), (11.2, 14.0), (14.55, 19.0)):
    shelving(mb, a, b, 14.80, 15.22, Z, [0.12, 0.5, 0.88, 1.26, 1.64, 2.02], 2.4)
    mb.box(a, 14.80, b, 15.22, Z + 2.4, ZC, X['walnut'])
for y0 in (9.20, 11.20, 13.10):
    mb.box(1.6, y0 + 0.26, 7.6, y0 + 0.29, Z + 0.12, Z + 1.45, X['lacq'])
    shelving(mb, 1.6, 7.6, y0, y0 + 0.26, Z, [0.12, 0.45, 0.80, 1.15], 1.48, led=False)
    shelving(mb, 1.6, 7.6, y0 + 0.29, y0 + 0.55, Z, [0.12, 0.45, 0.80, 1.15], 1.48, led=False)
    mb.box(1.45, y0, 1.6, y0 + 0.55, Z, Z + 1.55, X['walnut']); mb.box(7.6, y0, 7.75, y0 + 0.55, Z, Z + 1.55, X['walnut'])
# entrance area: welcome sign + art + chairs near the window, plants
panel_x(mb, 0.36, 0.6, 4.6, Z + 2.9, Z + 3.3, X['welcome'], +1)
mb.box(0.5, 0.30, 4.8, 0.36, Z, ZC, X['wallm'])
for i, xx in enumerate((1.0, 2.0)): armchair(mb, xx, 1.25, Z, math.pi)
mb.cyl(1.5, 2.1, 0.32, Z + 0.40, Z + 0.43, X['wallm'], n=28); mb.cyl(1.5, 2.1, 0.05, Z, Z + 0.40, X['bronze'], n=12)
# --- rear shop: display tables, counter, wall shelving, pendant lamps, art
for (a, b, c, d) in ((15.3, 9.3, 17.5, 10.3), (11.9, 8.6, 14.0, 9.5), (15.3, 5.7, 17.5, 6.7)):
    mb.box(a, b, c, d, Z + 0.80, Z + 0.86, X['oak'])
    for (px, py) in ((a + 0.1, b + 0.1), (c - 0.1, b + 0.1), (a + 0.1, d - 0.1), (c - 0.1, d - 0.1)): mb.box(px - 0.03, py - 0.03, px + 0.03, py + 0.03, Z, Z + 0.80, X['bronze'])
    mb.box(a + 0.15, b + 0.15, c - 0.15, d - 0.15, Z + 0.86, Z + 0.88, X['solid'])
    products(mb, a + 0.25, c - 0.25, (b + d) / 2 - 0.12, (b + d) / 2 + 0.12, Z + 0.88, 0.22)
    for t in (0.33, 0.66):
        px = a + (c - a) * t; py = (b + d) / 2
        mb.cyl(px, py, 0.004, Z + 1.95, ZK, X['black'], n=6); mb.cyl(px, py, 0.17, Z + 1.80, Z + 1.95, X['bronze'], n=24); mb.cyl(px, py, 0.15, Z + 1.795, Z + 1.80, X['ledw'], n=24)
        ld = bpy.data.lights.new("pend", 'POINT'); ld.energy = 25; ld.shadow_soft_size = 0.1; ld.color = WARM
        ob = bpy.data.objects.new("pend", ld); C.objects.link(ob); ob.location = (px, py, Z + 1.75)
counter(11.9, 14.3, 12.5, 13.1)
shelving(mb, 14.7, 19.0, 0.35, 0.75, Z, [0.12, 0.5, 0.88, 1.26, 1.64], 2.0)
panel_x(mb, 0.76, 15.6, 18.0, Z + 2.25, Z + 3.25, X['art1'], +1)
panel_y(mb, 10.63, 7.0, 9.6, Z + 1.0, Z + 2.6, X['art2'], +1)
ob = mb.obj('i_furniture', C)
bv = ob.modifiers.new('bev', 'BEVEL'); bv.width = 0.006; bv.segments = 2; bv.limit_method = 'ANGLE'
potted('ip1', 4.55, 3.35, Z, 1.5); potted('ip2', 0.1, 4.3, Z, 1.7); potted('ip3', 19.1, 13.9, Z, 1.6); potted('ip4', 10.2, 3.5, Z, 1.2, 0.22)
# ------------------------------------------------------------------ render
c = sc.cycles; SR.render_setup(sc, int(os.environ.get('RW', 1600)), int(os.environ.get('RW', 1600)) * 3 // 4, int(os.environ.get('SPP', 160)), float(os.environ.get('EXP', 0.6)))
c.use_fast_gi = False; c.max_bounces = 8; c.diffuse_bounces = 4; c.glossy_bounces = 4; c.transmission_bounces = 8; c.transparent_max_bounces = 16
c.adaptive_threshold = 0.015; c.sample_clamp_indirect = 8.0
try: sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception: pass
VIEWS = {"G1_pharmacy": ((1.4, 3.7, Z + 1.6), (8.0, 12.5, Z + 1.3), 17),
         "G2_lift_lobby": ((5.6, 7.2, Z + 1.6), (8.0, 2.6, Z + 1.5), 18),
         "G3_shop": ((11.3, 14.2, Z + 1.6), (18.5, 4.5, Z + 1.3), 17),
         "G4_to_street": ((8.6, 10.6, Z + 1.6), (-0.6, 2.4, Z + 1.4), 17)}
only = sys.argv[1:] or list(VIEWS)
for nm in only:
    pos, tgt, lens = VIEWS[nm]; cam.data.lens = lens; cam.data.sensor_width = 36; S.look(cam, pos, tgt)
    sc.render.filepath = "%s/%s.png" % (OUT, nm); t = time.time(); bpy.ops.render.render(write_still=True)
    print("rendered", nm, round(time.time() - t), "s", flush=True)
