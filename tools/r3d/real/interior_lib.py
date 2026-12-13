"""Shared interior toolkit for the per-floor eye-level renders: scene setup, finish materials,
furniture/equipment helpers, ceilings + downlights, signage textures and the render loop."""
import sys, os, math, random, time
import bpy, numpy as np
from mathutils import Vector
from PIL import Image, ImageFilter
R3 = "/tmp/claude-0/s/453254569960/scratchpad/r3d"
sys.path.insert(0, R3 + "/real"); sys.path.insert(0, R3)
import scene_real as SR, scene as S
from scene_real import N, L, new_mat, pbr, setin, tile_mat, wood_mat, coord, noise, ramp, bump, link_coll, tube, ellipsoid
sys.path.insert(0, "/tmp/claude-0/s/453254569960/scratchpad/b")
import pymupdf as fitz
from plan import Plan
OUT = R3 + "/real/interior"; SG = OUT + "/tex"; os.makedirs(SG, exist_ok=True)
WARM = (1.0, 0.80, 0.60); NEUT = (1.0, 0.90, 0.80)
GOLDT = (0.55, 0.40, 0.22); INK = (0.20, 0.17, 0.14)
rnd = random.Random(3)
X = {}; G = {}

# ------------------------------------------------------------------ materials
def marble(name, base=(0.86, 0.83, 0.77), vein=(0.66, 0.61, 0.54), tile=0.8, rough=0.07):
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
    setin(b, 'Roughness', rough); setin(b, 'Coat Weight', 0.3); setin(b, 'Coat Roughness', 0.03)
    return m
def emit(name, col=WARM, s=12.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    o = N(nt, 'ShaderNodeOutputMaterial'); e = N(nt, 'ShaderNodeEmission'); e.inputs[0].default_value = (*col, 1); e.inputs[1].default_value = s
    L(nt, e.outputs[0], o.inputs['Surface']); return m
def imgmat(name, path, emit_s=0.0, rough=0.4, metal=0.0):
    m, nt, b, out = new_mat(name)
    im = N(nt, 'ShaderNodeTexImage'); im.image = bpy.data.images.load(path)
    L(nt, im.outputs['Color'], b.inputs['Base Color']); L(nt, im.outputs['Alpha'], b.inputs['Alpha']); setin(b, 'Roughness', rough); setin(b, 'Metallic', metal)
    if emit_s: L(nt, im.outputs['Color'], b.inputs['Emission Color']); setin(b, 'Emission Strength', emit_s)
    return m
def vinyl(name, col, var=0.025):
    return pbr(name, col, 0.32, var=var, vscale=1.5, coat=0.25)

def materials():
    X['floor'] = marble('i_marble_floor')
    X['wallm'] = marble('i_marble_wall', (0.84, 0.81, 0.75), (0.62, 0.57, 0.50), 1.2)
    X['plaster'] = pbr('i_plaster', (0.80, 0.76, 0.69), 0.8, var=0.02)
    X['white'] = pbr('i_whitewall', (0.84, 0.83, 0.80), 0.7, var=0.01)
    X['ceil'] = pbr('i_ceiling', (0.86, 0.85, 0.83), 0.85)
    X['walnut'] = wood_mat('i_walnut', (0.20, 0.11, 0.05), (0.30, 0.17, 0.08), 16.0, 0.35, 0.25)
    X['oak'] = wood_mat('i_oak', (0.50, 0.35, 0.20), (0.62, 0.46, 0.29), 14.0, 0.4, 0.2)
    X['oakfloor'] = wood_mat('i_oakfloor', (0.46, 0.32, 0.19), (0.58, 0.42, 0.26), 12.0, 0.35, 0.3, planks=(0.19, 1.6))
    X['bronze'] = pbr('i_bronze', (0.62, 0.42, 0.24), 0.28, metal=1.0)
    X['steel'] = pbr('i_brushed', (0.68, 0.68, 0.67), 0.22, metal=1.0)
    X['chrome'] = pbr('i_chrome', (0.85, 0.85, 0.85), 0.05, metal=1.0)
    X['mirror'] = pbr('i_mirror', (0.92, 0.92, 0.92), 0.01, metal=1.0)
    X['lacq'] = pbr('i_lacquer', (0.86, 0.85, 0.82), 0.18, coat=0.5)
    X['solid'] = pbr('i_solid', (0.91, 0.90, 0.87), 0.15, coat=0.4)
    X['eq'] = pbr('i_equip', (0.90, 0.90, 0.89), 0.22, coat=0.6)
    X['eqgrey'] = pbr('i_equipgrey', (0.55, 0.57, 0.60), 0.3, coat=0.3)
    X['fabric'] = pbr('i_fabric', (0.55, 0.47, 0.38), 0.9, sheen=0.8, bumps=0.15, bscale=400)
    X['cream'] = pbr('i_cream', (0.80, 0.75, 0.66), 0.9, sheen=0.8, bumps=0.15, bscale=400)
    X['sage'] = pbr('i_sage', (0.42, 0.48, 0.40), 0.9, sheen=0.8, bumps=0.15, bscale=400)
    X['blush'] = pbr('i_blush', (0.78, 0.58, 0.54), 0.9, sheen=0.8, bumps=0.15, bscale=400)
    X['navy'] = pbr('i_navy', (0.10, 0.15, 0.24), 0.9, sheen=0.8, bumps=0.15, bscale=400)
    X['teal'] = pbr('i_tealleather', (0.18, 0.42, 0.44), 0.38, coat=0.2, bumps=0.05, bscale=200)
    X['leather'] = pbr('i_leather', (0.82, 0.77, 0.68), 0.38, coat=0.2, bumps=0.05, bscale=200)
    X['cognac'] = pbr('i_cognac', (0.42, 0.20, 0.09), 0.40, coat=0.2, bumps=0.05, bscale=200)
    X['mattress'] = pbr('i_mattress', (0.30, 0.42, 0.52), 0.5, coat=0.1)
    X['sheet'] = pbr('i_sheet', (0.92, 0.93, 0.93), 0.85, sheen=0.4)
    X['rug'] = pbr('i_rug', (0.62, 0.56, 0.48), 0.95, sheen=0.5, var=0.04, vscale=8, bumps=0.2, bscale=600)
    X['black'] = pbr('i_black', (0.02, 0.02, 0.022), 0.3)
    X['rubber'] = pbr('i_rubber', (0.05, 0.05, 0.055), 0.6)
    X['epoxy'] = pbr('i_epoxy', (0.10, 0.11, 0.12), 0.25, coat=0.4)
    X['screen'] = pbr('i_screen', (0.01, 0.012, 0.015), 0.05, spec=0.8)
    X['led'] = emit('i_led', WARM, 14.0); X['ledw'] = emit('i_ledw', (1.0, 0.92, 0.82), 9.0); X['dl'] = emit('i_downlight', (1.0, 0.86, 0.70), 40.0)
    X['ledc'] = emit('i_ledcool', (0.92, 0.96, 1.0), 10.0); X['panel'] = emit('i_panel', (1.0, 0.97, 0.92), 3.5)
    X['shelfled'] = emit('i_shelfled', (1.0, 0.95, 0.88), 5.0)
    X['scrn'] = emit('i_screenon', (0.35, 0.55, 0.75), 1.2)
    X['glassI'] = SR.glass_mat('i_glass', (0.92, 0.95, 0.95), 0.08)
    X['pot'] = pbr('i_pot', (0.80, 0.77, 0.71), 0.5, var=0.05)
    X['potd'] = pbr('i_potdark', (0.18, 0.17, 0.16), 0.5, var=0.05)
    X['bottle'] = SR.glass_mat('i_bottle', (0.55, 0.40, 0.25), 0.1)
    X['porc'] = tile_mat('i_porcelain', (0.80, 0.78, 0.74), (0.77, 0.75, 0.71), (0.6, 0.58, 0.55), 1.2, 0.18, 0.0015, row=0.6, var=0.02)
    pc = [(0.92, 0.92, 0.90)] * 6 + [(0.86, 0.88, 0.90)] * 3 + [(0.30, 0.48, 0.70), (0.62, 0.22, 0.24), (0.28, 0.56, 0.45), (0.86, 0.66, 0.36), (0.60, 0.48, 0.66)]
    X['prod'] = [pbr('i_prod%d' % i, c, 0.35, coat=0.2) for i, c in enumerate(pc)]
    X['book'] = [pbr('i_book%d' % i, c, 0.6) for i, c in enumerate([(0.75, 0.70, 0.60), (0.35, 0.30, 0.25), (0.55, 0.45, 0.35), (0.85, 0.83, 0.78), (0.25, 0.33, 0.30)])]
    return X

def init(key, context=True, hide_furn=True, wall=(0.84, 0.82, 0.78), hide_ext=False):
    sc, M, roots, colls, ctx, movers, studio, cam = SR.build_all(context)
    for o in bpy.data.objects:
        if '_cut_' in o.name or (hide_furn and o.name == 'furn_' + key): o.hide_render = True
        if hide_ext and o.name.startswith(('facade_', 'fshrub_', 'eshrub_', 'cypress_', 'cypot_', 'ledge_')): o.hide_render = True
    studio.hide_render = True
    C = link_coll("INTERIOR_" + key, colls[key])
    for key_, col_ in (('col', wall), ('wall', wall)):
        for n_ in M[key_].node_tree.nodes:
            if n_.type == 'VALTORGB':
                n_.color_ramp.elements[0].color = (*[c * 0.98 for c in col_], 1); n_.color_ramp.elements[-1].color = (*[min(1, c * 1.02) for c in col_], 1)
    materials()
    wo = bpy.data.objects.get('walls_' + key)
    if wo:
        for sl in wo.material_slots:
            if sl.material in (M.get('shield'), M.get('dark')): sl.material = M['wall']
    # the block-model interior pot plants live in 'shrubs_<key>' together with terrace planters: regrow only the outdoor ones
    keep = {'B4': lambda x, y: False, 'B1': lambda x, y: x > 19.7, 'R': lambda x, y: True}.get(key, lambda x, y: x < 0.45 or x > 19.65)
    o = bpy.data.objects.get('shrubs_' + key)
    if o and key != 'R':
        bpy.data.objects.remove(o, do_unlink=True)
        blobs = [(it[1], it[2], it[3], it[4], it[4], it[5] * 0.55) for it in SR.REC[key] if it[0] == 'shrub' and keep(it[1], it[2])]
        SR.make_shrubs('shrubs_out_' + key, colls[key], blobs, 2000, seed=7, parent=roots[key], M=M)
    G.update(sc=sc, M=M, cam=cam, C=C, Z=SR.LEV[key], key=key, colls=colls)
    return sc, M, cam, C, SR.LEV[key]

# ------------------------------------------------------------------ textures
def sign_png(path, w, h, lines, bg=None, fg=INK, en=()):
    d = fitz.open(); pg = d.new_page(width=w, height=h); P = Plan(pg, 0, 0, 1, lambda y: 0)
    if bg: P.sh.draw_rect(fitz.Rect(0, 0, w, h)); P.sh.finish(fill=bg, color=None)
    for (x, y, t, sz, al, col) in lines: P.fapt(x, y, t, size=sz, align=al, color=col or fg)
    for (x, y, t, sz, col) in en: P.enpt(x, y, t, size=sz, bold=True, color=col or fg, align='c')
    P.commit(); pg.get_pixmap(dpi=300, alpha=bg is None).save(path); return path
def sign(name, w, h, lines, bg=None, en=(), emit_s=0.0):
    p = sign_png(SG + "/%s.png" % name, w, h, lines, bg, en=en); X[name] = imgmat('i_' + name, p, emit_s, 0.3); return X[name]
def painting(name, seed, pal=None, base=(0.90, 0.87, 0.80)):
    r = np.random.default_rng(seed); W_, H_ = 1200, 800; im = np.ones((H_, W_, 3)) * np.array(base)
    yy, xx = np.mgrid[0:H_, 0:W_]
    pal = pal or [[0.36, 0.45, 0.30], [0.55, 0.58, 0.40], [0.25, 0.33, 0.25], [0.70, 0.62, 0.45], [0.48, 0.52, 0.50]]
    for k in range(26):
        cx, cy = r.uniform(0, W_), r.uniform(H_ * 0.25, H_ * 0.85); rx, ry = r.uniform(60, 260), r.uniform(30, 140)
        col = np.array(pal[r.integers(len(pal))])
        a = np.exp(-(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2)) * r.uniform(0.3, 0.8)
        im = im * (1 - a[..., None]) + col * a[..., None]
    path = SG + "/%s.png" % name
    Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3)).save(path)
    X[name] = imgmat('i_' + name, path, 0.0, 0.6); return X[name]
def skypanel(name, seed=5):
    """back-lit 'sky ceiling' image: soft blue sky with clouds and a few leafy branches at the edge"""
    r = np.random.default_rng(seed); W_, H_ = 1400, 900; yy, xx = np.mgrid[0:H_, 0:W_] / np.array([H_, W_])[:, None, None]
    im = np.stack([0.55 + 0.25 * yy, 0.72 + 0.18 * yy, 0.95 + 0.03 * yy], -1)
    for k in range(40):
        cx, cy, rx, ry = r.uniform(0, 1), r.uniform(0, 1), r.uniform(0.04, 0.16), r.uniform(0.03, 0.08)
        a = np.exp(-(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2)) * r.uniform(0.3, 0.7); im = im * (1 - a[..., None]) + a[..., None]
    for k in range(900):
        cx = r.choice([r.uniform(0, 0.12), r.uniform(0.88, 1)]); cy = r.uniform(0, 1); rr = r.uniform(0.006, 0.02)
        a = np.exp(-(((xx - cx) / rr) ** 2 + ((yy - cy) / rr / 1.6) ** 2)) * 0.9
        col = np.array([0.22, 0.42, 0.16]) * r.uniform(0.7, 1.3); im = im * (1 - a[..., None]) + col * a[..., None]
    path = SG + "/%s.png" % name
    Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2)).save(path)
    m = imgmat('i_' + name, path, 3.0, 0.5); X[name] = m; return m

# ------------------------------------------------------------------ geometry helpers
def quad(mb, p, m, uv=((0, 0), (1, 0), (1, 1), (0, 1))): mb.face(p, m, list(uv))
def panel_y(mb, x, y0, y1, z0, z1, m, face=+1):    # plane x=const, image readable from +x (face=+1) or -x
    p = [(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)] if face > 0 else [(x, y1, z0), (x, y0, z0), (x, y0, z1), (x, y1, z1)]
    quad(mb, p, m)
def panel_x(mb, y, x0, x1, z0, z1, m, face=+1):    # plane y=const, readable from +y (face=+1) or -y
    p = [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)] if face < 0 else [(x1, y, z0), (x0, y, z0), (x0, y, z1), (x1, y, z1)]
    quad(mb, p, m)
def hpanel(mb, x0, y0, x1, y1, z, m, down=True):    # horizontal image panel (ceiling: seen from below)
    p = [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]
    quad(mb, p[::-1] if down else p, m, ((0, 0), (0, 1), (1, 1), (1, 0)) if down else ((0, 0), (1, 0), (1, 1), (0, 1)))
def beam(mb, p0, p1, wdir, w, t, m):
    """oriented box from p0 to p1 (axis), width w along wdir, thickness t along axis x wdir"""
    p0, p1 = Vector(p0), Vector(p1); u = (p1 - p0).normalized(); wv = Vector(wdir); wv = (wv - u * wv.dot(u)).normalized() * (w / 2)
    tv = u.cross(wv).normalized() * (t / 2)
    c = [p0 - wv - tv, p0 + wv - tv, p0 + wv + tv, p0 - wv + tv, p1 - wv - tv, p1 + wv - tv, p1 + wv + tv, p1 - wv + tv]
    for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)): mb.face([tuple(c[i]) for i in f], m)
def disc(mb, c, nrm, r, m, n=24, r_in=0.0):
    c = Vector(c); nv = Vector(nrm).normalized(); u = nv.orthogonal().normalized(); v = nv.cross(u)
    P = lambda rr, i: tuple(c + (u * math.cos(2 * math.pi * i / n) + v * math.sin(2 * math.pi * i / n)) * rr)
    for i in range(n):
        if r_in: mb.face([P(r_in, i), P(r, i), P(r, i + 1), P(r_in, i + 1)], m)
        else: mb.face([tuple(c), P(r, i), P(r, i + 1)], m)
def remap(mb, i0, fn): mb.v[i0:] = [fn(*p) for p in mb.v[i0:]]
def rotz(mb, i0, cx, cy, ang):
    c, s = math.cos(ang), math.sin(ang); remap(mb, i0, lambda x, y, z: (cx + (x - cx) * c - (y - cy) * s, cy + (x - cx) * s + (y - cy) * c, z))
def frot(dx, dy): return math.atan2(dx, -dy)      # rotation for seats whose front is local -y
def finish(mb, name, bev=0.006, coll=None):
    ob = mb.obj(name, coll or G['C'])
    if ob and bev:
        b = ob.modifiers.new('bev', 'BEVEL'); b.width = bev; b.segments = 2; b.limit_method = 'ANGLE'
    return ob

def floor_cap(mb, rects, z, m):
    for (a, b, c, d) in rects: mb.cap([(a, b), (c, b), (c, d), (a, d)], [], z + 0.004, m, True, uvf=lambda x, y: (x, y))
def products(mb, x0, x1, y0, y1, z, hmax=0.26, along='x', pal=None):
    pal = pal or X['prod']; a0, a1 = (x0, x1) if along == 'x' else (y0, y1); t = a0 + 0.02
    while t < a1 - 0.06:
        w = rnd.uniform(0.04, 0.09); h = rnd.uniform(0.07, hmax * 0.75); m = rnd.choice(pal); d = rnd.uniform(0.6, 0.95)
        if along == 'x': mb.box(t, y0 + (y1 - y0) * (1 - d) / 2, min(t + w, a1), y1 - (y1 - y0) * (1 - d) / 2, z, z + h, m)
        else: mb.box(x0 + (x1 - x0) * (1 - d) / 2, t, x1 - (x1 - x0) * (1 - d) / 2, min(t + w, a1), z, z + h, m)
        t += w + rnd.uniform(0.004, 0.02)
def shelving(mb, x0, x1, y0, y1, z, levels, hgt, along='x', led=True, fill=True, m=None, pal=None):
    m = m or X['lacq']; mb.box(x0, y0, x1, y1, z, z + 0.12, m)
    for i, lv in enumerate(levels):
        mb.box(x0, y0, x1, y1, z + lv, z + lv + 0.025, m)
        if led and i > 0:
            if along == 'x': mb.box(x0 + 0.02, (y0 + y1) / 2 - 0.006, x1 - 0.02, (y0 + y1) / 2 + 0.006, z + lv - 0.006, z + lv, X['shelfled'])
            else: mb.box((x0 + x1) / 2 - 0.006, y0 + 0.02, (x0 + x1) / 2 + 0.006, y1 - 0.02, z + lv - 0.006, z + lv, X['shelfled'])
        if fill and lv + 0.3 < hgt: products(mb, x0, x1, y0, y1, z + lv + 0.025, min(0.28, (levels[i + 1] - lv - 0.06) if i + 1 < len(levels) else 0.26), along, pal)
    mb.box(x0, y0, x1, y1, z + hgt - 0.03, z + hgt, m)
    for s_ in ((x0, x0 + 0.025), (x1 - 0.025, x1)) if along == 'x' else ((y0, y0 + 0.025), (y1 - 0.025, y1)):
        if along == 'x': mb.box(s_[0], y0, s_[1], y1, z, z + hgt, m)
        else: mb.box(x0, s_[0], x1, s_[1], z, z + hgt, m)
def armchair(mb, x, y, z, rot=0.0, m=None, w=0.72, legs=None):
    m = m or X['fabric']; c, s = math.cos(rot), math.sin(rot); hw = w / 2
    T = lambda a, b: (x + a * c - b * s, y + a * s + b * c)
    def B(a0, b0, a1, b1, z0, z1, mm): mb.prism([T(a0, b0), T(a1, b0), T(a1, b1), T(a0, b1)], [], z0, z1, mm)
    B(-hw, -0.34, hw, 0.34, z + 0.16, z + 0.44, m); B(-hw, 0.20, hw, 0.36, z + 0.44, z + 0.82, m)
    B(-hw - 0.04, -0.34, -hw + 0.06, 0.36, z + 0.16, z + 0.62, m); B(hw - 0.06, -0.34, hw + 0.04, 0.36, z + 0.16, z + 0.62, m)
    if w > 1.0:      # seat cushion seams
        n = int(round(w / 0.62))
        for k in range(1, n): a = -hw + w * k / n; B(a - 0.004, -0.34, a + 0.004, 0.20, z + 0.44, z + 0.445, X['black'])
    for a, b in ((-hw + 0.03, -0.30), (hw - 0.03, -0.30), (-hw + 0.03, 0.30), (hw - 0.03, 0.30)): mb.cyl(*T(a, b), 0.018, z, z + 0.16, legs or X['bronze'], n=8)
def side_chair(mb, x, y, z, rot=0.0, m=None, frame=None):
    """cafe chair: upholstered seat, timber frame, curved bentwood back band (front = local -y)"""
    m = m or X['cream']; frame = frame or X['walnut']; c, s = math.cos(rot), math.sin(rot)
    T = lambda a, b: (x + a * c - b * s, y + a * s + b * c)
    seat = [(-0.21, -0.22), (0.21, -0.22), (0.23, -0.20), (0.23, 0.15), (0.20, 0.19), (-0.20, 0.19), (-0.23, 0.15), (-0.23, -0.20)]
    mb.prism([T(a, b) for a, b in seat], [], z + 0.42, z + 0.47, m)
    mb.prism([T(a * 0.95, b * 0.95) for a, b in seat], [], z + 0.395, z + 0.42, frame)
    for a, b in ((-0.19, -0.18), (0.19, -0.18)): mb.cyl(*T(a, b), 0.016, z, z + 0.40, frame, n=10)
    for a, b in ((-0.19, 0.155), (0.19, 0.155)): mb.cyl(*T(a, b), 0.016, z, z + 0.84, frame, n=10)
    R0, c0, t = 0.28, -0.05, 0.028
    th = [math.radians(55 - 11 * i) for i in range(11)]
    outer = [((R0 + t / 2) * math.sin(q), c0 + (R0 + t / 2) * math.cos(q)) for q in th]
    inner = [((R0 - t / 2) * math.sin(q), c0 + (R0 - t / 2) * math.cos(q)) for q in th[::-1]]
    mb.prism([T(a, b) for a, b in outer + inner], [], z + 0.67, z + 0.86, frame)
def med_stool(mb, x, y, z, m=None):
    m = m or X['black']
    for k in range(5):
        ang = k * 2 * math.pi / 5; tube(mb, (x, y, z + 0.07), (x + 0.26 * math.cos(ang), y + 0.26 * math.sin(ang), z + 0.04), 0.016, 0.012, X['chrome'], 6)
        mb.cyl(x + 0.26 * math.cos(ang), y + 0.26 * math.sin(ang), 0.025, z, z + 0.04, X['black'], n=8)
    mb.cyl(x, y, 0.022, z + 0.07, z + 0.50, X['chrome'], n=10); mb.cyl(x, y, 0.20, z + 0.50, z + 0.58, m, n=24)
def stool(mb, x, y, z, h=0.75, m=None):
    mb.cyl(x, y, 0.19, z + h - 0.06, z + h, m or X['leather'], n=20); mb.cyl(x, y, 0.025, z, z + h - 0.06, X['bronze'], n=10)
    mb.cyl(x, y, 0.20, z, z + 0.015, X['bronze'], n=20); mb.cyl(x, y, 0.16, z + 0.28, z + 0.30, X['bronze'], n=20)
def office_chair(mb, x, y, z, rot=0.0, m=None):
    m = m or X['black']; c, s = math.cos(rot), math.sin(rot); T = lambda a, b: (x + a * c - b * s, y + a * s + b * c)
    for k in range(5):
        ang = k * 2 * math.pi / 5; tube(mb, (x, y, z + 0.08), (x + 0.3 * math.cos(ang), y + 0.3 * math.sin(ang), z + 0.04), 0.018, 0.014, X['chrome'], 6)
        mb.cyl(x + 0.3 * math.cos(ang), y + 0.3 * math.sin(ang), 0.03, z, z + 0.04, X['black'], n=8)
    mb.cyl(x, y, 0.025, z + 0.08, z + 0.42, X['chrome'], n=10)
    mb.prism([T(-0.25, -0.24), T(0.25, -0.24), T(0.25, 0.22), T(-0.25, 0.22)], [], z + 0.42, z + 0.50, m)
    mb.prism([T(-0.23, 0.20), T(0.23, 0.20), T(0.23, 0.26), T(-0.23, 0.26)], [], z + 0.56, z + 1.05, m)
def table_round(mb, x, y, z, r=0.35, h=0.72, top=None, base=None):
    mb.cyl(x, y, r, z + h - 0.03, z + h, top or X['wallm'], n=32); mb.cyl(x, y, 0.035, z, z + h - 0.03, base or X['bronze'], n=12)
    mb.cyl(x, y, 0.22, z, z + 0.02, base or X['bronze'], n=24)
def coffee_table(mb, x, y, z, r=0.42, h=0.40, top=None):
    mb.cyl(x, y, r, z + h - 0.04, z + h, top or X['wallm'], n=40); mb.cyl(x, y, r * 0.55, z, z + h - 0.04, X['bronze'], n=24)
def rug(mb, x0, y0, x1, y1, z, m=None): mb.box(x0, y0, x1, y1, z + 0.004, z + 0.016, m or X['rug'])
def counter(mb, x0, x1, y0, y1, z, along='x', body=None, top=None, h=1.04, front=-1):
    """reception desk: bronze plinth, timber body, solid-surface top, LED line on the visitor side"""
    mb.box(x0, y0, x1, y1, z, z + 0.10, X['bronze'])
    mb.box(x0 + 0.03, y0 + 0.03, x1 - 0.03, y1 - 0.03, z + 0.10, z + h - 0.06, body or X['walnut'])
    mb.box(x0 - 0.04, y0 - 0.04, x1 + 0.04, y1 + 0.04, z + h - 0.06, z + h, top or X['solid'])
    if along == 'x':
        yy = y0 if front < 0 else y1; mb.box(x0 + 0.05, yy - 0.01, x1 - 0.05, yy + 0.01, z + 0.10, z + 0.115, X['led'])
    else:
        xx = x0 if front < 0 else x1; mb.box(xx - 0.01, y0 + 0.05, xx + 0.01, y1 - 0.05, z + 0.10, z + 0.115, X['led'])
def monitor(mb, x, y, z, rot=0.0, w=0.54, on=True):
    c, s = math.cos(rot), math.sin(rot); T = lambda a, b: (x + a * c - b * s, y + a * s + b * c)
    mb.prism([T(-w / 2, -0.015), T(w / 2, -0.015), T(w / 2, 0.015), T(-w / 2, 0.015)], [], z + 0.10, z + 0.10 + w * 0.6, X['black'])
    mb.prism([T(-w / 2 + 0.01, -0.017), T(w / 2 - 0.01, -0.017), T(w / 2 - 0.01, -0.0155), T(-w / 2 + 0.01, -0.0155)], [], z + 0.11, z + 0.09 + w * 0.6, X['scrn'] if on else X['screen'])
    mb.cyl(x, y, 0.02, z, z + 0.12, X['steel'], n=8); mb.prism([T(-0.1, -0.08), T(0.1, -0.08), T(0.1, 0.08), T(-0.1, 0.08)], [], z, z + 0.01, X['steel'])
def desk(mb, x0, y0, x1, y1, z, top=None, leg=None):
    mb.box(x0, y0, x1, y1, z + 0.72, z + 0.75, top or X['oak'])
    for (a, b) in ((x0 + 0.04, y0 + 0.04), (x1 - 0.08, y0 + 0.04), (x0 + 0.04, y1 - 0.08), (x1 - 0.08, y1 - 0.08)): mb.box(a, b, a + 0.04, b + 0.04, z, z + 0.72, leg or X['black'])
def tv(mb, axis, c, u0, u1, z0, z1, face, m=None):
    (panel_x if axis == 'x' else panel_y)(mb, c, u0, u1, z0, z1, m or X['scrn'], face)
    d = -0.03 * face
    if axis == 'x': mb.box(u0 - 0.015, min(c, c + d), u1 + 0.015, max(c, c + d), z0 - 0.015, z1 + 0.015, X['black'])
    else: mb.box(min(c, c + d), u0 - 0.015, max(c, c + d), u1 + 0.015, z0 - 0.015, z1 + 0.015, X['black'])
def slats(mb, axis, c, u0, u1, z0, z1, m=None, pitch=0.06, w=0.03, d=0.03, face=+1):
    """vertical timber slat cladding on a wall plane (axis 'x': plane y=c, 'y': plane x=c), projecting toward `face`"""
    m = m or X['walnut']; u = u0
    if axis == 'x': mb.box(u0, min(c, c + 0.012 * face), u1, max(c, c + 0.012 * face), z0, z1, X['black'])
    else: mb.box(min(c, c + 0.012 * face), u0, max(c, c + 0.012 * face), u1, z0, z1, X['black'])
    while u + w <= u1 + 1e-6:
        if axis == 'x': mb.box(u, min(c, c + (0.012 + d) * face), u + w, max(c, c + (0.012 + d) * face), z0, z1, m)
        else: mb.box(min(c, c + (0.012 + d) * face), u, max(c, c + (0.012 + d) * face), u + w, z0, z1, m)
        u += pitch
def potted(name, x, y, z, h=1.6, r=0.28, pot=None):
    M = G['M']; mb = S.MB(); mb.cyl(x, y, r, z, z + 0.55, pot or X['pot'], n=28); mb.cyl(x, y, r * 0.92, z + 0.54, z + 0.545, M['lawn'], n=28); mb.obj(name + '_pot', G['C'])
    blobs = [(x + rnd.uniform(-0.12, 0.12), y + rnd.uniform(-0.12, 0.12), z + 0.55 + h * t, r * (1.4 - 0.6 * t), r * (1.4 - 0.6 * t), h * 0.22) for t in (0.25, 0.5, 0.75)]
    SR.make_shrubs(name, G['C'], blobs, 2600, size=0.06, seed=len(name), M=M)
def books(mb, x0, x1, y0, y1, z, along='x'):
    t = x0 if along == 'x' else y0; e = x1 if along == 'x' else y1
    while t < e - 0.05:
        w = rnd.uniform(0.02, 0.05); h = rnd.uniform(0.18, 0.27); m = rnd.choice(X['book'])
        if along == 'x': mb.box(t, y0, t + w, y1, z, z + h, m)
        else: mb.box(x0, t, x1, t + w, z, z + h, m)
        t += w + 0.003
        if rnd.random() < 0.12: t += rnd.uniform(0.1, 0.25)

# ------------------------------------------------------------------ ceilings and lights
def ceiling(mb, outline, zc, coffers=(), dk=0.30, holes=()):
    """flat ceiling at zc over `outline` with raised coffers (cove LED) of depth dk"""
    mb.cap(outline, [[(a, b), (c, b), (c, d), (a, d)] for a, b, c, d in coffers] + list(holes), zc, X['ceil'], False)
    zk = zc + dk
    for a, b, c, d in coffers:
        mb.cap([(a - 0.3, b - 0.3), (c + 0.3, b - 0.3), (c + 0.3, d + 0.3), (a - 0.3, d + 0.3)], [], zk, X['ceil'], False)
        for (p0, p1) in (((a, b), (c, b)), ((c, b), (c, d)), ((c, d), (a, d)), ((a, d), (a, b))):
            mb.quad_side(p0, p1, zc, zc + 0.10, X['ceil'])
            ox, oy = (p1[1] - p0[1]), -(p1[0] - p0[0]); ln = math.hypot(ox, oy); ox, oy = ox / ln * 0.12, oy / ln * 0.12
            mb.quad_side((p0[0] - ox, p0[1] - oy), (p1[0] - ox, p1[1] - oy), zc + 0.04, zk, X['ceil'])
            mb.box(min(p0[0], p1[0]) - 0.02, min(p0[1], p1[1]) - 0.02, max(p0[0], p1[0]) + 0.02, max(p0[1], p1[1]) + 0.02, zc + 0.10, zc + 0.115, X['led'])
    return zk
def downlight(mbl, x, y, z, power=28, col=(1.0, 0.82, 0.62), ang=115):
    power *= 1.35
    mbl.cyl(x, y, 0.06, z - 0.004, z, X['black'], n=16); mbl.cyl(x, y, 0.045, z - 0.006, z - 0.004, X['dl'], n=16)
    ld = bpy.data.lights.new("dl", 'SPOT'); ld.energy = power; ld.spot_size = math.radians(ang); ld.spot_blend = 0.7; ld.shadow_soft_size = 0.04
    ld.color = col; ob = bpy.data.objects.new("dl", ld); G['C'].objects.link(ob); ob.location = (x, y, z - 0.01)
def grid_lights(mbl, x0, y0, x1, y1, z, step=1.8, power=24, col=(1.0, 0.82, 0.62)):
    nx, ny = max(1, int(round((x1 - x0) / step))), max(1, int(round((y1 - y0) / step)))
    for i in range(nx):
        for j in range(ny): downlight(mbl, x0 + (i + 0.5) * (x1 - x0) / nx, y0 + (j + 0.5) * (y1 - y0) / ny, z, power, col)
def light_panel(mb, x0, y0, x1, y1, z, power=60, col=(1.0, 0.95, 0.88), m=None):
    """recessed LED panel: emissive face + an area light so it actually lights the room"""
    mb.box(x0 - 0.02, y0 - 0.02, x1 + 0.02, y1 + 0.02, z - 0.012, z, X['steel'] if m is None else m)
    hpanel(mb, x0, y0, x1, y1, z - 0.013, X['panel'])
    ld = bpy.data.lights.new("pnl", 'AREA'); ld.shape = 'RECTANGLE'; ld.size = x1 - x0; ld.size_y = y1 - y0; ld.energy = power; ld.color = col
    ob = bpy.data.objects.new("pnl", ld); G['C'].objects.link(ob); ob.location = ((x0 + x1) / 2, (y0 + y1) / 2, z - 0.02)
def pendant(mb, x, y, ztop, zb, r=0.17, power=22, m=None, col=WARM):
    mb.cyl(x, y, 0.004, zb + 0.15, ztop, X['black'], n=6); mb.cyl(x, y, r, zb, zb + 0.15, m or X['bronze'], n=24); mb.cyl(x, y, r - 0.02, zb - 0.005, zb, X['ledw'], n=24)
    ld = bpy.data.lights.new("pend", 'POINT'); ld.energy = power; ld.shadow_soft_size = 0.1; ld.color = col
    ob = bpy.data.objects.new("pend", ld); G['C'].objects.link(ob); ob.location = (x, y, zb - 0.05)
def point(x, y, z, power, col=WARM, r=0.1):
    ld = bpy.data.lights.new("pt", 'POINT'); ld.energy = power; ld.shadow_soft_size = r; ld.color = col
    ob = bpy.data.objects.new("pt", ld); G['C'].objects.link(ob); ob.location = (x, y, z)

# ------------------------------------------------------------------ render
def render(views, prefix, exp=0.6):
    sc, cam = G['sc'], G['cam']; c = sc.cycles
    RW = int(os.environ.get('RW', 1440))
    SR.render_setup(sc, RW, RW * 3 // 4, int(os.environ.get('SPP', 56)), float(os.environ.get('EXP', exp)))
    c.use_fast_gi = False; c.max_bounces = 8; c.diffuse_bounces = 4; c.glossy_bounces = 4; c.transmission_bounces = 8; c.transparent_max_bounces = 16
    c.adaptive_threshold = 0.015; c.sample_clamp_indirect = 8.0
    try: sc.view_settings.look = 'AgX - Medium High Contrast'
    except Exception: pass
    only = [a for a in sys.argv[1:] if a in views] or list(views)
    for nm in only:
        pos, tgt, lens = views[nm][:3]
        if len(views[nm]) > 3: sc.view_settings.exposure = float(os.environ.get('EXP', views[nm][3]))
        cam.data.lens = lens; cam.data.sensor_width = 36; S.look(cam, pos, tgt)
        sc.render.filepath = "%s/%s%s.png" % (OUT, prefix, nm); t = time.time(); bpy.ops.render.render(write_still=True)
        print("rendered", nm, round(time.time() - t), "s", flush=True)
