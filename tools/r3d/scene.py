"""Build the Pardis Physicians Building (phase 2) as a Blender/Cycles scene from scene.json."""
import bpy, json, math, random, sys
import numpy as np
import mapbox_earcut as earcut
from mathutils import Vector

DATA = "/tmp/claude-0/s/453254569960/scratchpad/r3d/data/scene.json"
D = json.load(open(DATA))
PL = {p["key"]: p for p in D["plans"]}
ORDER = ["B4", "B3", "B2", "B1", "G", "F1", "F2", "F3", "F4", "R"]
SLAB = 0.35
random.seed(7)

# ------------------------------------------------------------------ scene / materials
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.use_denoising = True
    try: sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception: pass
    sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 4; sc.cycles.transparent_max_bounces = 24
    sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
    sc.cycles.use_adaptive_sampling = True
    sc.render.film_transparent = False
    try:
        sc.view_settings.view_transform = 'AgX'
        sc.view_settings.look = 'AgX - Medium High Contrast'
    except Exception: pass
    sc.render.image_settings.file_format = 'PNG'
    return sc

MATS = {}
def pbsdf(m):
    return next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
def setin(node, names, val):
    for nm in names if isinstance(names, (list, tuple)) else [names]:
        if nm in node.inputs:
            node.inputs[nm].default_value = val; return
def mat(name, color, rough=0.7, metal=0.0, alpha=1.0, emit=None, spec=0.5):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = pbsdf(m)
    setin(b, 'Base Color', (*color, 1)); setin(b, 'Roughness', rough); setin(b, 'Metallic', metal)
    setin(b, ['Specular IOR Level', 'Specular'], spec)
    if alpha < 1:
        setin(b, 'Alpha', alpha)
        try: m.blend_method = 'BLEND'
        except Exception: pass
    if emit:
        setin(b, ['Emission Color', 'Emission'], (*emit[0], 1)); setin(b, 'Emission Strength', emit[1])
    MATS[name] = m; return m
def tex_mat(name, path, rough=0.65, backface_clear=False, tint=None):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = pbsdf(m)
    im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(path)
    im.interpolation = 'Cubic'
    if tint:
        mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'
        mix.inputs['Factor'].default_value = 1.0; mix.inputs[7].default_value = (*tint, 1)
        nt.links.new(im.outputs['Color'], mix.inputs[6]); nt.links.new(mix.outputs[2], b.inputs['Base Color'])
    else:
        nt.links.new(im.outputs['Color'], b.inputs['Base Color'])
    setin(b, 'Roughness', rough); setin(b, ['Specular IOR Level', 'Specular'], 0.3)
    if backface_clear:
        out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
        geo = nt.nodes.new('ShaderNodeNewGeometry'); tr = nt.nodes.new('ShaderNodeBsdfTransparent')
        mx = nt.nodes.new('ShaderNodeMixShader')
        nt.links.new(geo.outputs['Backfacing'], mx.inputs[0]); nt.links.new(b.outputs[0], mx.inputs[1])
        nt.links.new(tr.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs['Surface'])
    MATS[name] = m; return m

def materials():
    M = {}
    M['wall'] = mat('wall', (0.90, 0.89, 0.86), 0.85)
    M['cut'] = mat('cut', (0.16, 0.16, 0.18), 0.9)
    M['dark'] = mat('dark', (0.33, 0.34, 0.36), 0.8)
    M['shield'] = mat('shield', (0.42, 0.47, 0.55), 0.75)
    M['col'] = mat('col', (0.62, 0.61, 0.58), 0.9)
    M['slab'] = mat('slab', (0.72, 0.71, 0.68), 0.9)
    M['glass'] = mat('glass', (0.80, 0.93, 0.98), 0.02, alpha=0.16, spec=0.9)
    M['frost'] = mat('frost', (0.93, 0.96, 0.98), 0.35, alpha=0.62, spec=0.6)
    M['fire'] = mat('fireglass', (1.0, 0.86, 0.80), 0.04, alpha=0.24, spec=0.9)
    M['fglass'] = mat('facadeglass', (0.55, 0.70, 0.78), 0.03, alpha=0.30, spec=0.9)
    M['frame'] = mat('frame', (0.16, 0.16, 0.18), 0.35, metal=0.9)
    M['redframe'] = mat('redframe', (0.70, 0.12, 0.08), 0.4, metal=0.5)
    M['white'] = mat('white', (0.95, 0.95, 0.94), 0.45)
    M['wood'] = mat('wood', (0.55, 0.36, 0.20), 0.55)
    M['lwood'] = mat('lwood', (0.78, 0.62, 0.42), 0.6)
    M['fabric'] = mat('fabric', (0.30, 0.42, 0.55), 0.95)
    M['fabric2'] = mat('fabric2', (0.62, 0.44, 0.38), 0.95)
    M['sheet'] = mat('sheet', (0.72, 0.86, 0.92), 0.8)
    M['equip'] = mat('equip', (0.86, 0.88, 0.91), 0.35, metal=0.1)
    M['steel'] = mat('steel', (0.70, 0.71, 0.73), 0.25, metal=1.0)
    M['blk'] = mat('blk', (0.04, 0.04, 0.05), 0.4)
    M['void'] = mat('void', (0.02, 0.02, 0.02), 1.0)
    M['plant'] = mat('plant', (0.16, 0.42, 0.14), 0.8)
    M['pot'] = mat('pot', (0.25, 0.22, 0.20), 0.6)
    M['red'] = mat('redeq', (0.72, 0.10, 0.08), 0.4)
    M['blue'] = mat('blueeq', (0.12, 0.33, 0.62), 0.4)
    M['o2'] = mat('o2', (0.92, 0.94, 0.92), 0.35)
    M['o2top'] = mat('o2top', (0.95, 0.95, 0.95), 0.35)
    M['stone'] = mat('stone', (0.86, 0.80, 0.70), 0.35)
    M['tyre'] = mat('tyre', (0.03, 0.03, 0.03), 0.8)
    M['cglass'] = mat('carglass', (0.05, 0.07, 0.09), 0.05)
    M['ground'] = mat('ground', (0.80, 0.80, 0.79), 0.95)
    M['asphalt'] = mat('asphalt', (0.18, 0.18, 0.19), 0.9)
    M['walk'] = mat('walk', (0.66, 0.64, 0.60), 0.9)
    M['nbr'] = mat('nbr', (0.88, 0.86, 0.82), 0.85)
    M['nbrwin'] = mat('nbrwin', (0.20, 0.26, 0.32), 0.15, spec=0.8)
    M['lawn'] = mat('lawn', (0.24, 0.50, 0.14), 0.9)
    M['deck'] = mat('deck', (0.60, 0.42, 0.26), 0.6)
    M['soil'] = mat('soil', (0.22, 0.16, 0.11), 0.95)
    M['pbox'] = mat('pbox', (0.36, 0.37, 0.39), 0.7)
    M['umb'] = mat('umb', (0.95, 0.92, 0.86), 0.8)
    M['solar'] = mat('solar', (0.08, 0.14, 0.30), 0.15, metal=0.3, spec=0.8)
    M['cafefloor'] = mat('cafefloor', (0.80, 0.76, 0.70), 0.4)
    for i, c in enumerate([(0.93, 0.40, 0.62), (0.98, 0.80, 0.18), (0.60, 0.40, 0.82), (0.97, 0.97, 0.97), (0.90, 0.26, 0.24), (0.98, 0.58, 0.20)]):
        M['fl%d' % i] = mat('flower%d' % i, c, 0.7)
    for i, c in enumerate([(0.85, 0.85, 0.86), (0.08, 0.09, 0.10), (0.55, 0.57, 0.60), (0.12, 0.20, 0.42), (0.55, 0.08, 0.07), (0.93, 0.93, 0.92)]):
        M['car%d' % i] = mat('car%d' % i, c, 0.25, metal=0.6, spec=0.8)
    M['front'] = tex_mat('facade_front', D['facade']['front']['tex'], 0.55, backface_clear=True)
    M['rear'] = tex_mat('facade_rear', D['facade']['rear']['tex'], 0.55, backface_clear=True)
    for k in ORDER:
        M['plan_' + k] = tex_mat('plan_' + k, PL[k]['tex'], 0.6)
    return M

# ------------------------------------------------------------------ mesh builder
class MB:
    def __init__(s): s.v = []; s.f = []; s.m = []; s.uv = []; s.mats = []
    def mi(s, m):
        if m not in s.mats: s.mats.append(m)
        return s.mats.index(m)
    def face(s, pts, m, uvs=None):
        i0 = len(s.v); s.v += [tuple(p) for p in pts]
        s.f.append(list(range(i0, i0 + len(pts)))); s.m.append(s.mi(m))
        s.uv.append(uvs if uvs else [(0, 0)] * len(pts))
    def quad_side(s, a, b, z0, z1, m):
        s.face([(a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), (a[0], a[1], z1)], m)
    def cap(s, ext, holes, z, m, up=True, uvf=None):
        rings = [ext] + holes
        verts = np.array([p for r in rings for p in r], dtype=np.float64)
        ends = np.cumsum([len(r) for r in rings]).astype(np.uint32)
        tri = earcut.triangulate_float64(verts, ends)
        for t in range(0, len(tri), 3):
            idx = [tri[t], tri[t + 1], tri[t + 2]]
            if not up: idx = idx[::-1]
            pts = [(verts[i][0], verts[i][1], z) for i in idx]
            # make the triangle CCW when seen from above for 'up'
            (x0, y0, _), (x1, y1, _), (x2, y2, _) = pts
            cr = (x1 - x0) * (y2 - y0) - (y1 - y0) * (x2 - x0)
            if (cr < 0) == up: pts = pts[::-1]
            s.face(pts, m, [uvf(p[0], p[1]) for p in pts] if uvf else None)
    def prism(s, ext, holes, z0, z1, mside, mtop=None, mbot=None, uvf=None):
        for r in [ext] + holes:
            for i in range(len(r)):
                s.quad_side(r[i], r[(i + 1) % len(r)], z0, z1, mside)
        s.cap(ext, holes, z1, mtop or mside, True, uvf)
        if mbot is not False: s.cap(ext, holes, z0, mbot or mside, False)
    def box(s, x0, y0, x1, y1, z0, z1, m, mtop=None):
        s.prism([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], [], z0, z1, m, mtop)
    def cyl(s, cx, cy, r, z0, z1, m, n=16, mtop=None):
        ring = [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
        s.prism(ring, [], z0, z1, m, mtop)
    def sphere(s, cx, cy, cz, r, m, n=10):
        for i in range(n):
            t0 = math.pi * i / n; t1 = math.pi * (i + 1) / n
            for j in range(2 * n):
                p0 = 2 * math.pi * j / (2 * n); p1 = 2 * math.pi * (j + 1) / (2 * n)
                P = lambda t, p: (cx + r * math.sin(t) * math.cos(p), cy + r * math.sin(t) * math.sin(p), cz + r * math.cos(t))
                s.face([P(t0, p0), P(t1, p0), P(t1, p1), P(t0, p1)], m)
    def obj(s, name, coll, parent=None):
        if not s.f: return None
        me = bpy.data.meshes.new(name)
        me.from_pydata(s.v, [], s.f)
        uvl = me.uv_layers.new(name="UV")
        li = 0
        for fi, poly in enumerate(me.polygons):
            for k, l in enumerate(poly.loop_indices):
                uvl.data[l].uv = s.uv[fi][k]
        for m in s.mats: me.materials.append(m)
        me.polygons.foreach_set("material_index", s.m)
        me.update()
        ob = bpy.data.objects.new(name, me); coll.objects.link(ob)
        if parent: ob.parent = parent
        return ob

# ------------------------------------------------------------------ helpers
def poly_area(pts):
    return abs(sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))) / 2
def bbox(pts):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; return min(xs), min(ys), max(xs), max(ys)
def plant(mb, M, x, y, z, r=0.25, h=1.3):
    mb.cyl(x, y, r, z, z + 0.45, M['pot'])
    mb.sphere(x, y, z + 0.45 + h * 0.45, h * 0.42, M['plant'], n=7)
def car(mb, M, x0, y0, x1, y1, z, mcol):
    """car centred in a stall; long axis = longer stall side"""
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; along_x = (x1 - x0) > (y1 - y0)
    L, W = 4.45, 1.78
    def B(a0, b0, a1, b1, z0, z1, m):   # a along the car, b across
        if along_x: mb.box(cx + a0, cy + b0, cx + a1, cy + b1, z0, z1, m)
        else: mb.box(cx + b0, cy + a0, cx + b1, cy + a1, z0, z1, m)
    B(-L / 2, -W / 2, L / 2, W / 2, z + 0.28, z + 0.85, mcol)
    B(-1.05, -W / 2 + 0.1, 1.05, W / 2 - 0.1, z + 0.85, z + 1.36, M['cglass'])
    B(-0.95, -W / 2 + 0.14, 0.95, W / 2 - 0.14, z + 1.36, z + 1.42, mcol)
    for a in (-1.4, 1.4):
        for b in (-W / 2 + 0.05, W / 2 - 0.25):
            B(a - 0.33, b, a + 0.33, b + 0.2, z, z + 0.62, M['tyre'])

def rings(p): return [tuple(q) for q in p['ext']], [[tuple(q) for q in h] for h in p['holes']]
def pip(x, y, ring):
    c = False; n = len(ring)
    for i in range(n):
        (x1, y1), (x2, y2) = ring[i], ring[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1 + 1e-12) + x1: c = not c
    return c
def inside(x, y, p):
    e, hs = rings(p); return pip(x, y, e) and not any(pip(x, y, h) for h in hs)
def flowers(mb, M, polys, z, step=0.26, r=0.085):
    for p in polys:
        x0, y0, x1, y1 = bbox(p['ext'])
        y = y0 + step / 2
        while y < y1:
            x = x0 + step / 2
            while x < x1:
                jx, jy = random.uniform(-0.07, 0.07), random.uniform(-0.07, 0.07)
                if inside(x + jx, y + jy, p):
                    if random.random() < 0.55: mb.sphere(x + jx, y + jy, z + 0.05, r, M['fl%d' % random.randrange(6)], n=4)
                    else: mb.sphere(x + jx, y + jy, z + 0.03, r * 1.25, M['plant'], n=4)
                x += step
            y += step
def planters(mb, M, polys, z, h=0.5):
    for p in polys:
        e, hs = rings(p); mb.prism(e, hs, z, z + h, M['pbox'], M['lawn'], mbot=False)
    flowers(mb, M, polys, z + h)
def decks(mb, M, polys, z, t=0.04, m=None):
    for p in polys:
        e, hs = rings(p); mb.prism(e, hs, z, z + t, m or M['deck'], mbot=False)
def chair4(mb, M, x, y, z, d=0.55, m=None):
    for dx, dy in ((d, 0), (-d, 0), (0, d), (0, -d)):
        mb.box(x + dx - 0.2, y + dy - 0.2, x + dx + 0.2, y + dy + 0.2, z, z + 0.45, m or M['fabric2'])
def table(mb, M, x, y, z, r=0.32, umb=None):
    mb.cyl(x, y, 0.05, z, z + 0.72, M['steel'], n=8); mb.cyl(x, y, r, z + 0.72, z + 0.76, M['white'], n=16)
    chair4(mb, M, x, y, z)
    if umb:
        mb.cyl(x, y, 0.03, z + 0.76, z + 2.35, M['steel'], n=6)
        mb.cyl(x, y, umb, z + 2.25, z + 2.32, M['umb'], n=20); mb.cyl(x, y, umb * 0.55, z + 2.32, z + 2.45, M['umb'], n=16)
def tree(mb, M, x, y, z, r=1.0):
    mb.cyl(x, y, 0.12, z, z + 2.2, M['wood'], n=8)
    for dx, dy, dz, rr in ((0, 0, 2.7, r), (0.45 * r, 0.2 * r, 2.4, 0.7 * r), (-0.4 * r, -0.3 * r, 2.5, 0.7 * r), (0.1 * r, -0.45 * r, 3.0, 0.6 * r)):
        mb.sphere(x + dx, y + dy, z + dz, rr, M['plant'], n=8)

# ------------------------------------------------------------------ floor furniture
def room_furniture(mb, M, pts, kind, z, unit_hint=None):
    x0, y0, x1, y1 = bbox(pts); w, h = x1 - x0, y1 - y0; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    area = poly_area(pts)
    alongx = w >= h
    if kind in ('med', 'beau'):
        n = max(1, min(3, int(area / 9.5)))
        for i in range(n):
            if alongx:
                px = x0 + w * (i + 0.5) / n; mb.box(px - 0.37, cy - 0.95, px + 0.37, cy + 0.95, z, z + 0.62, M['white'])
                mb.box(px - 0.33, cy + 0.15, px + 0.33, cy + 0.9, z + 0.62, z + 0.7, M['sheet'])
                mb.cyl(px + 0.65, cy - 0.3, 0.2, z, z + 0.5, M['fabric']); mb.box(px - 0.25, y1 - 0.55, px + 0.35, y1 - 0.1, z, z + 0.9, M['equip'])
            else:
                py = y0 + h * (i + 0.5) / n; mb.box(cx - 0.95, py - 0.37, cx + 0.95, py + 0.37, z, z + 0.62, M['white'])
                mb.box(cx + 0.15, py - 0.33, cx + 0.9, py + 0.33, z + 0.62, z + 0.7, M['sheet'])
                mb.cyl(cx - 0.3, py + 0.65, 0.2, z, z + 0.5, M['fabric']); mb.box(x1 - 0.55, py - 0.25, x1 - 0.1, py + 0.35, z, z + 0.9, M['equip'])
    elif kind == 'surg':
        mb.box(cx - 0.32, cy - 1.0, cx + 0.32, cy + 1.0, z, z + 0.9, M['equip']); mb.box(cx - 0.3, cy - 0.95, cx + 0.3, cy + 0.95, z + 0.9, z + 0.98, M['sheet'])
        mb.cyl(cx, cy, 0.05, z + 2.2, z + 2.9, M['steel']); mb.cyl(cx, cy, 0.45, z + 2.1, z + 2.2, M['white'])
        mb.box(x0 + 0.3, y1 - 0.8, x0 + 0.9, y1 - 0.25, z, z + 1.4, M['equip']); mb.box(x1 - 0.9, y0 + 0.25, x1 - 0.3, y0 + 0.8, z, z + 1.0, M['steel'])
    elif kind == 'cons':
        mb.box(cx - 0.75, y1 - 1.25, cx + 0.75, y1 - 0.5, z + 0.72, z + 0.76, M['wood']); mb.box(cx - 0.7, y1 - 1.2, cx + 0.7, y1 - 0.55, z, z + 0.72, M['lwood'])
        mb.box(cx - 0.22, y1 - 0.45, cx + 0.22, y1 - 0.05, z, z + 0.48, M['blk'])
        for dx in (-0.4, 0.4): mb.box(cx + dx - 0.22, y1 - 1.75, cx + dx + 0.22, y1 - 1.35, z, z + 0.46, M['fabric2'])
        mb.box(x0 + 0.15, y0 + 0.3, x0 + 0.85, y0 + 2.2, z, z + 0.65, M['white'])
    elif kind == 'img':
        mb.box(cx - 0.6, cy - 0.6, cx + 0.6, cy + 0.6, z, z + 2.0, M['equip']); mb.box(cx - 0.2, cy - 0.9, cx + 0.2, cy - 0.6, z, z + 1.2, M['steel'])
    elif kind == 'sup':
        if alongx: mb.box(x0 + 0.1, y1 - 0.5, x1 - 0.1, y1 - 0.05, z, z + 2.0, M['lwood'])
        else: mb.box(x1 - 0.5, y0 + 0.1, x1 - 0.05, y1 - 0.1, z, z + 2.0, M['lwood'])
    elif kind == 'wc':
        mb.box(cx - 0.2, y1 - 0.65, cx + 0.2, y1 - 0.05, z, z + 0.42, M['white']); mb.box(x0 + 0.1, cy - 0.25, x0 + 0.5, cy + 0.25, z + 0.75, z + 0.9, M['white'])
    elif kind == 'pub':
        core = (9.5, 4.0)
        # reception desk on the side nearest to the lift lobby
        sides = [((x0, cy), 'L'), ((x1, cy), 'R'), ((cx, y0), 'B'), ((cx, y1), 'T')]
        (sx, sy), sd = min(sides, key=lambda s: math.dist(s[0], core))
        if sd in 'LR':
            dx = x0 + 1.2 if sd == 'L' else x1 - 1.2
            mb.box(dx - 0.35, cy - 1.1, dx + 0.35, cy + 1.1, z, z + 1.05, M['wood']); mb.box(dx - 0.4, cy - 1.15, dx + 0.4, cy + 1.15, z + 1.05, z + 1.1, M['white'])
            rows = [x0 + 0.9, x0 + 1.6] if sd == 'R' else [x1 - 1.6, x1 - 0.9]
            for rx in rows:
                for k in range(5):
                    yy = y0 + 0.9 + k * 0.62
                    if yy < y1 - 0.6: mb.box(rx - 0.24, yy - 0.24, rx + 0.24, yy + 0.24, z, z + 0.46, M['fabric'])
        else:
            dy = y0 + 1.2 if sd == 'B' else y1 - 1.2
            mb.box(cx - 1.1, dy - 0.35, cx + 1.1, dy + 0.35, z, z + 1.05, M['wood']); mb.box(cx - 1.15, dy - 0.4, cx + 1.15, dy + 0.4, z + 1.05, z + 1.1, M['white'])
            rows = [y1 - 1.6, y1 - 0.9] if sd == 'B' else [y0 + 0.9, y0 + 1.6]
            for ry in rows:
                for k in range(6):
                    xx = x0 + 1.0 + k * 0.62
                    if xx < x1 - 0.6: mb.box(xx - 0.24, ry - 0.24, xx + 0.24, ry + 0.24, z, z + 0.46, M['fabric'])
        plant(mb, M, x0 + 0.5, y0 + 0.5, z, 0.22, 1.1)

def rec_furniture(mb, M, recs, z):
    for t, x0, y0, x1, y1 in recs:
        x0, x1 = min(x0, x1), max(x0, x1); y0, y1 = min(y0, y1), max(y0, y1)
        if t == 'bed':
            mb.box(x0, y0, x1, y1, z, z + 0.55, M['white']); mb.box(x0 + 0.05, y0 + 0.05, x1 - 0.05, y1 - 0.05, z + 0.55, z + 0.63, M['sheet'])
        elif t == 'chair': mb.box(x0 + 0.03, y0 + 0.03, x1 - 0.03, y1 - 0.03, z, z + 0.47, M['fabric'])
        elif t == 'wc': mb.box(x0 + 0.05, y0 + 0.05, x1 - 0.05, y1 - 0.05, z, z + 0.42, M['white'])
        elif t == 'bench': mb.box(x0, y0, x1, y1, z, z + 0.86, M['equip'], mtop=M['white'])
        elif t == 'desk':
            mb.box(x0, y0, x1, y1, z + 0.71, z + 0.76, M['lwood']); mb.box(x0 + 0.05, y0 + 0.05, x1 - 0.05, y1 - 0.05, z, z + 0.71, M['lwood'])
        elif t == 'mon': mb.box(x0, y0, x1, y1, z + 0.78, z + 1.15, M['blk'])
        elif t == 'box':
            hh = 1.75 if (x1 - x0) * (y1 - y0) > 0.45 else 1.1
            mb.box(x0, y0, x1, y1, z, z + hh, M['equip'])
        elif t == 'shelf': mb.box(x0, y0, x1, y1, z, z + 2.0, M['lwood'])

# ------------------------------------------------------------------ build
def build(M):
    sc = bpy.context.scene
    roots = {}; colls = {}
    for key in ORDER:
        p = PL[key]; lev = p['level']; h = p['h']
        coll = bpy.data.collections.new("FL_" + key); sc.collection.children.link(coll); colls[key] = coll
        root = bpy.data.objects.new("ROOT_" + key, None); coll.objects.link(root); roots[key] = root
        cx0, cy0, cx1, cy1 = p['clip']
        uvf = lambda x, y, c=p['clip']: ((x - c[0]) / (c[2] - c[0]), (y - c[1]) / (c[3] - c[1]))
        # slab
        if key in ('B4', 'B3', 'B2', 'B1'):
            outline = [(-4.85, -0.25), (24.8, -0.25), (24.8, 15.65), (-3.0, 15.65)]
        elif key == 'G':
            outline = [(-0.70, -0.25), (19.85, -0.25), (19.85, 15.6), (-0.70, 15.6)]
        else:
            outline = [tuple(q) for q in D['facade_front_line']] + [tuple(q) for q in reversed(D['facade_rear_line'])]
        mb = MB(); mb.prism(outline, [], lev - SLAB, lev, M['slab'], M['plan_' + key], uvf=uvf); mb.obj("slab_" + key, coll, root)
        for suf, cap in (('', None), ('_cut', 1.30)):
            zt = (lambda v, c=cap, l=lev: min(v, l + c)) if cap else (lambda v: v)
            # walls
            hw = h if key != 'R' else 2.8
            mb = MB()
            for w in p['walls']:
                hh = hw
                if key == 'R':
                    bx = bbox(w['ext'])
                    if bx[0] > 4.5 and bx[2] < 14.4 and bx[3] < 10.0: hh = 2.8          # headhouse + cafe / WC
                    elif bx[0] > 14.0 and bx[1] > 7.5 and bx[3] < 8.2: hh = 1.9         # MEP yard screen wall
                    else: hh = 1.1
                mb.prism([tuple(q) for q in w['ext']], [[tuple(q) for q in hl] for hl in w['holes']], lev, zt(lev + hh), M['wall'], M['cut'], mbot=False)
            above = key in ('G', 'F1', 'F2', 'F3', 'F4', 'R')
            if not above or key == 'G':
                for w in p['dark']:
                    bx = bbox(w['ext'])
                    if key == 'G' and bx[0] > 20.0:      # rear terrace parapet (+1.10)
                        mb.prism([tuple(q) for q in w['ext']], [[tuple(q) for q in hl] for hl in w['holes']], lev - 0.10, zt(lev + 1.0), M['dark'], M['cut'], mbot=False)
                        continue
                    if above and (bx[0] < 1.2 or bx[2] > 19.3): continue
                    mm = M['shield'] if key == 'B4' else M['dark']
                    mb.prism([tuple(q) for q in w['ext']], [[tuple(q) for q in hl] for hl in w['holes']], lev, zt(lev + h), mm, M['cut'], mbot=False)
            for c in p['cols']:
                mb.prism([tuple(q) for q in c['ext']], [], lev, zt(lev + (hw if key != 'R' else 1.1)), M['col'], M['cut'], mbot=False)
            mb.obj("walls" + suf + "_" + key, coll, root)
            # glass panes
            mb = MB()
            for kind, ax, ay, bx_, by in p['panes']:
                L = math.dist((ax, ay), (bx_, by)); ux, uy = (bx_ - ax) / L, (by - ay) / L; nx, ny = -uy, ux
                t = 0.012
                ring = [(ax + nx * t, ay + ny * t), (bx_ + nx * t, by + ny * t), (bx_ - nx * t, by - ny * t), (ax - nx * t, ay - ny * t)]
                gm = {'glass': M['glass'], 'frost': M['frost'], 'fire': M['fire'], 'facade': M['fglass'], 'win': M['glass']}[kind]
                z0 = lev if kind != 'win' else lev + 0.9
                top = zt(lev + (h if kind in ('facade', 'glass', 'frost', 'fire') else 2.1))
                if top - z0 < 0.2: continue
                mb.prism(ring, [], z0 + 0.04, top - 0.04, gm, mbot=False)
                fr = M['redframe'] if kind == 'fire' else M['frame']; t2 = 0.03
                ring2 = [(ax + nx * t2, ay + ny * t2), (bx_ + nx * t2, by + ny * t2), (bx_ - nx * t2, by - ny * t2), (ax - nx * t2, ay - ny * t2)]
                mb.prism(ring2, [], z0, z0 + 0.04, fr); mb.prism(ring2, [], top - 0.04, top, fr)
            mb.obj("glass" + suf + "_" + key, coll, root)
        # stair, lift voids, lift doors (not on roof)
        mb = MB()
        if key != 'R':
            H = h + SLAB; n = 11; sh = H / 2 / n
            for i in range(n):
                xa = 10.6 + i * (2.4 / n); mb.box(xa, 0.35, xa + 2.4 / n, 1.5, lev, lev + sh * (i + 1), M['stone'])
            mb.box(13.0, 0.35, 13.9, 2.75, lev, lev + H / 2, M['stone'])
            for i in range(n):
                xa = 13.0 - (i + 1) * (2.4 / n); mb.box(xa, 1.62, xa + 2.4 / n, 2.75, lev, lev + H / 2 + sh * (i + 1), M['stone'])
            for (sx0, sx1) in ((5.84, 7.61), (7.69, 9.21)):
                mb.box(sx0, 0.33, sx1, 2.54, lev + 0.005, lev + 0.02, M['void'])
                mx = (sx0 + sx1) / 2; mb.box(mx - 0.5, 2.56, mx + 0.5, 2.62, lev, lev + 2.2, M['steel'])
        else:
            mb.obj("core_" + key, coll, root); mb = MB()
            mb.box(5.12, 5.30, 14.07, 9.90, lev + 2.8, lev + 3.02, M['white'], M['slab'])      # cafe roof
            mb.box(4.8, -0.05, 14.25, 5.3, lev + 2.8, lev + 3.1, M['slab'], M['cut'])
            mb.obj("caferoof_" + key, coll, root); mb = MB()
        mb.obj("core_" + key, coll, root)
        # furniture
        mb = MB()
        if key in ('B4', 'B1'): rec_furniture(mb, M, D['furn'][key], lev)
        if key == 'B4':
            Lf = lambda y: -4.544 + 0.11475 * y
            mb.box(-1.3, 11.75, 0.9, 13.95, lev, lev + 2.05, M['equip']); mb.cyl(-0.2, 12.85, 0.42, lev + 0.6, lev + 2.06, M['blk'], n=20)
            mb.box(0.9, 12.5, 3.5, 13.2, lev, lev + 0.85, M['white'])
            mb.box(-1.9, 7.15, -1.0, 9.35, lev, lev + 1.9, M['equip']); mb.cyl(-1.45, 8.25, 0.36, lev + 0.7, lev + 1.91, M['blk'], n=20)
            mb.box(-1.0, 7.9, 1.5, 8.6, lev, lev + 0.85, M['white'])
            mb.box(-2.2, 1.3, 0.0, 2.1, lev, lev + 0.78, M['white']); mb.box(Lf(3.0) + 0.12, 2.6, Lf(3.0) + 0.32, 3.4, lev, lev + 2.0, M['equip'])
            mb.box(1.9, 0.3, 2.7, 0.85, lev, lev + 1.8, M['equip']); mb.box(-1.25, 1.55, -0.95, 1.85, lev + 1.6, lev + 2.6, M['steel'])
        if key == 'B1':
            for i, (y0, y1) in enumerate(((4.83, 7.33), (2.33, 4.83), (-0.17, 2.33))): car(mb, M, 19.75, y0, 24.55, y1, lev, M['car%d' % (i % 6)])
            plant(mb, M, 21.0, 10.9, lev, 0.3, 1.6); plant(mb, M, 20.3, 8.0, lev, 0.25, 1.3)
        if key in ('B2', 'B3'):
            st = [(2.12, 0.10, 4.62, 5.11), (-2.88, 5.02, 2.12, 7.52), (-2.89, 7.52, 2.11, 10.02), (-2.68, 10.02, 2.32, 12.52),
                  (-2.40, 12.52, 2.60, 15.02), (19.55, 5.10, 24.55, 7.43), (19.55, 2.76, 24.55, 5.10), (19.55, 0.43, 24.55, 2.76)]
            skip = {1, 6} if key == 'B3' else {3}
            for i, s in enumerate(st):
                if i in skip: continue
                car(mb, M, *s, lev, M['car%d' % ((i * 5 + (key == 'B3') * 3) % 6)])
            # ramp slopes
            if key == 'B2':
                mb.prism([(7.6, 11.5), (24.7, 11.5), (24.7, 15.0), (7.6, 15.0)], [], lev, lev + 0.03, M['slab'])
            if key == 'B2':   # pump room
                mb.box(-3.55, 0.55, -1.95, 1.25, lev, lev + 0.75, M['red']); mb.box(-1.7, 0.55, -1.05, 1.05, lev, lev + 0.6, M['red'])
                mb.box(-0.7, 0.55, 0.85, 1.3, lev, lev + 0.25, M['steel'])
                for cxp in (-0.4, 0.1, 0.6): mb.cyl(cxp, 0.92, 0.17, lev + 0.25, lev + 0.95, M['blue'])
                mb.cyl(0.45, 2.0, 0.3, lev, lev + 1.4, M['blue']); mb.box(-3.2, 4.05, -1.1, 4.42, lev, lev + 2.0, M['equip'])
                mb.box(-3.4, 1.5, -1.0, 1.6, lev + 0.9, lev + 1.0, M['red']); mb.box(-0.6, 1.63, 0.9, 1.73, lev + 1.1, lev + 1.2, M['blue'])
            if key == 'B3':   # O2 manifold + store
                for cxp in (-4.05, -3.73, -3.41, -3.09, -1.86, -1.54, -1.22, -0.90):
                    mb.cyl(cxp, 0.45, 0.12, lev, lev + 1.45, M['o2']); mb.cyl(cxp, 0.45, 0.07, lev + 1.45, lev + 1.6, M['o2top'])
                mb.box(-2.8, 0.15, -2.15, 0.55, lev + 0.9, lev + 1.6, M['steel'])
                mb.box(-3.55, 3.95, -0.45, 4.42, lev, lev + 2.0, M['lwood']); mb.box(-3.25, 2.5, -2.8, 3.7, lev, lev + 2.0, M['lwood'])
        if key == 'G':
            z = lev
            mb.box(9.55, 5.60, 10.15, 12.20, z, z + 1.05, M['wood'], mtop=M['white'])            # dispensing counter
            mb.box(10.20, 5.60, 10.60, 12.20, z, z + 2.2, M['white'])                             # drug shelving
            for y0 in (9.20, 11.20, 13.10): mb.box(1.6, y0, 7.6, y0 + 0.55, z, z + 1.5, M['white'])   # gondolas
            for a_, b_ in ((0.6, 5.25), (5.9, 9.0), (9.65, 10.4), (11.2, 14.0), (14.55, 19.0)): mb.box(a_, 14.80, b_, 15.22, z, z + 2.2, M['white'])
            mb.box(14.7, 0.35, 19.0, 0.75, z, z + 2.0, M['white'])
            for (x0_, x1_, y0_, y1_) in [(1.6, 7.6, 9.20, 9.75), (1.6, 7.6, 11.20, 11.75), (1.6, 7.6, 13.10, 13.65), (10.20, 10.60, 5.60, 12.20)]:
                xx = x0_ + 0.05
                while xx < x1_ - 0.2:
                    for lvl in (0.45, 0.95):
                        w_ = random.uniform(0.12, 0.3)
                        if x1_ - x0_ > 1: mb.box(xx, y0_ + 0.05, min(xx + w_, x1_ - 0.05), y1_ - 0.05, z + lvl, z + lvl + random.uniform(0.15, 0.3), M['fl%d' % random.randrange(6)])
                    xx += 0.33
            mb.box(1.0, 5.15, 3.2, 5.75, z, z + 1.05, M['wood'], mtop=M['white']); mb.box(2.0, 5.30, 2.45, 5.60, z + 1.05, z + 1.35, M['blk'])
            mb.box(12.0, 12.5, 14.4, 13.1, z, z + 1.05, M['wood'], mtop=M['white'])
            for (x0_, y0_) in ((15.4, 9.3), (15.4, 5.6), (12.0, 8.6)):
                mb.box(x0_, y0_, x0_ + 2.2, y0_ + 1.1, z, z + 0.85, M['lwood'], mtop=M['white'])
                for k_ in range(4): mb.box(x0_ + 0.2 + k_ * 0.5, y0_ + 0.3, x0_ + 0.5 + k_ * 0.5, y0_ + 0.8, z + 0.85, z + 1.05, M['fl%d' % ((k_ + int(y0_)) % 6)])
            for yy in (6.4, 8.7, 10.0, 11.3): mb.box(8.79, yy - 0.21, 9.21, yy + 0.21, z, z + 0.46, M['fabric'])
            for (px, py) in ((0.9, 14.2), (11.2, 4.1), (18.9, 13.9)): plant(mb, M, px, py, z, 0.24, 1.3)
            # rear terrace +1.10: slab, deck, planters, shrubs
            mb.box(19.80, -0.25, 21.72, 15.62, z - 0.10 - SLAB, z - 0.10, M['slab'])
            for it in D['green']['G']:
                decks(mb, M, it['terr'], z - 0.10); planters(mb, M, it['band'], z - 0.10, 0.45)
                for x, y, r in it['shrubs']: plant(mb, M, x, y, z - 0.10, r, 1.2)
        if key in ('F1', 'F2', 'F3', 'F4'):
            pn = {'F1': '3', 'F2': '4', 'F3': '5', 'F4': '6'}[key]
            for pts, kind in D['rooms'][pn]:
                room_furniture(mb, M, pts, kind, lev)
            for px, py in ((6.2, 4.6), (13.5, 4.6)): plant(mb, M, px, py, lev, 0.22, 1.2)
            for it in D['green'][key]:
                decks(mb, M, it['terr'], lev); planters(mb, M, it['band'], lev + 0.04, 0.45)
                for x, y, r in it['shrubs']: plant(mb, M, x, y, lev + 0.04, r, 1.25)
        if key == 'R':
            z = lev; g = D['green']['R']
            decks(mb, M, g['deck'], z, 0.12)
            for p in g['garden']:
                e, hs = rings(p); mb.prism(e, hs, z, z + 0.30, M['pbox'], M['lawn'], mbot=False)
            planters(mb, M, g['plant'], z, 0.55)
            for x, y in g['shrubs']: mb.sphere(x, y, z + 0.95, 0.42, M['plant'], n=7)
            tree(mb, M, 1.55, 2.75, z + 0.30, 1.05)
            for (x, y) in ((4.55, 5.55), (4.05, 4.85), (3.55, 4.15), (3.20, 3.40), (3.05, 2.55), (3.10, 1.70)):
                mb.box(x - 0.24, y - 0.17, x + 0.24, y + 0.17, z + 0.30, z + 0.33, M['stone'])
            mb.box(3.80, 0.55, 4.55, 2.45, z + 0.30, z + 0.75, M['lwood']); mb.box(0.60, 4.30, 2.60, 4.85, z + 0.30, z + 0.75, M['lwood'])
            # cafe interior
            mb.box(5.22, 5.18, 13.92, 9.80, z, z + 0.12, M['cafefloor'])
            zc = z + 0.12
            mb.box(9.10, 5.20, 12.20, 5.78, zc, zc + 0.9, M['white'], mtop=M['stone']); mb.box(10.55, 5.30, 11.05, 5.68, zc + 0.9, zc + 1.35, M['blk'])
            mb.box(9.10, 6.70, 11.65, 7.25, zc, zc + 1.05, M['wood'], mtop=M['white'])
            for x in (9.45, 10.05, 10.65, 11.25): mb.cyl(x, 7.62, 0.18, zc, zc + 0.75, M['fabric2'], n=10)
            for x in (6.05, 7.45, 10.35, 13.10):
                mb.cyl(x, 8.80, 0.05, zc, zc + 0.72, M['steel'], n=8); mb.cyl(x, 8.80, 0.30, zc + 0.72, zc + 0.76, M['white'], n=16)
                for yy in (8.32, 9.28): mb.box(x - 0.2, yy - 0.2, x + 0.2, yy + 0.2, zc, zc + 0.45, M['fabric2'])
            for x in (6.20, 7.90):
                mb.cyl(x, 7.25, 0.05, zc, zc + 0.72, M['steel'], n=8); mb.cyl(x, 7.25, 0.30, zc + 0.72, zc + 0.76, M['white'], n=16)
                for dx in (-0.55, 0.55): mb.box(x + dx - 0.2, 7.05, x + dx + 0.2, 7.45, zc, zc + 0.45, M['fabric2'])
            plant(mb, M, 5.55, 9.45, zc, 0.22, 1.2); plant(mb, M, 13.55, 9.45, zc, 0.22, 1.2)
            # pergola
            zp = z + 0.12
            for (px, py) in ((5.22, 9.90), (13.92, 9.90), (5.22, 12.85), (13.92, 12.85), (9.57, 12.85)):
                mb.box(px - 0.1, py - 0.1, px + 0.1, py + 0.1, zp, zp + 2.7, M['wood'])
            for py in (9.90, 12.85): mb.box(5.12, py - 0.08, 14.02, py + 0.08, zp + 2.45, zp + 2.75, M['wood'])
            x = 5.42
            while x < 13.9: mb.box(x - 0.03, 9.75, x + 0.03, 13.0, zp + 2.75, zp + 2.95, M['lwood']); x += 0.40
            for xx in (6.6, 9.57, 12.5): table(mb, M, xx, 11.35, zp)
            for (xx, yy) in ((2.4, 11.6), (16.4, 10.2), (16.6, 12.9)): table(mb, M, xx, yy, z + 0.12, umb=1.15)
            # lounge
            mb.box(0.90, 6.10, 1.55, 8.90, z + 0.12, z + 0.55, M['fabric']); mb.box(1.55, 8.30, 3.60, 8.90, z + 0.12, z + 0.55, M['fabric'])
            mb.box(0.90, 6.10, 1.10, 8.90, z + 0.55, z + 0.85, M['fabric']); mb.box(1.55, 8.70, 3.60, 8.90, z + 0.55, z + 0.85, M['fabric'])
            mb.box(2.20, 6.80, 3.10, 7.70, z + 0.12, z + 0.50, M['wood'])
            # MEP yard
            mb.box(14.23, 0.37, 19.45, 7.67, z, z + 0.05, M['walk'])
            for x0 in (14.8, 16.1, 17.4): mb.box(x0, 0.75, x0 + 1.0, 1.75, z, z + 1.0, M['equip']); mb.cyl(x0 + 0.5, 1.25, 0.38, z + 1.0, z + 1.04, M['blk'], n=16)
            for cx in (15.4, 16.9, 18.4): mb.cyl(cx, 5.85, 0.55, z, z + 1.8, M['white'], n=20)
            for i in range(6):
                zz = z + 0.6 + i * 0.12; mb.box(14.6, 2.6 + i * 0.217, 18.9, 2.6 + (i + 1) * 0.217, zz, zz + 0.05, M['solar'])
        mb.obj("furn_" + key, coll, root)
        # facades (single-sided, outward normals, invisible from inside)
        mb = MB()
        F = D['facade']
        bands = {'G': (0.0, 6.80), 'F1': (6.80, 10.80), 'F2': (10.80, 14.80), 'F3': (14.80, 18.80), 'F4': (18.80, 22.80), 'R': (22.80, 24.75)}
        if key in bands:
            z0, z1 = bands[key]
            fl = D['facade_front_line']; ff = F['front']
            for (xa, ya), (xb, yb) in zip(fl, fl[1:]):
                u = lambda y: (ff['y_left'] - y) / (ff['y_left'] - ff['y_right']); v = lambda z: (z - ff['z0']) / (ff['z1'] - ff['z0'])
                mb.face([(xa, ya, z0), (xa, ya, z1), (xb, yb, z1), (xb, yb, z0)], M['front'], [(u(ya), v(z0)), (u(ya), v(z1)), (u(yb), v(z1)), (u(yb), v(z0))])
            rl = D['facade_rear_line'] if key != 'G' else []; fr = F['rear']
            zr0 = z0
            for (xa, ya), (xb, yb) in zip(rl, rl[1:]):
                u = lambda y: (y - fr['y_left']) / (fr['y_right'] - fr['y_left']); v = lambda z: (z - fr['z0']) / (fr['z1'] - fr['z0'])
                mb.face([(xa, ya, zr0), (xb, yb, zr0), (xb, yb, z1), (xa, ya, z1)], M['rear'], [(u(ya), v(zr0)), (u(yb), v(zr0)), (u(yb), v(z1)), (u(ya), v(z1))])
        if key == 'B1':   # B-1 rear wall facing the rear yard
            fr = F['rear']; xr = 19.78; z0, z1 = -1.80, 1.20
            u = lambda y: (y - fr['y_left']) / (fr['y_right'] - fr['y_left']); v = lambda z: (z - fr['z0']) / (fr['z1'] - fr['z0'])
            mb.face([(xr, -0.15, z0), (xr, 15.5, z0), (xr, 15.5, z1), (xr, -0.15, z1)], M['rear'], [(u(-0.15), v(z0)), (u(15.5), v(z0)), (u(15.5), v(z1)), (u(-0.15), v(z1))])
        mb.obj("facade_" + key, coll, root)
    return roots, colls

def context(M):
    """street, sidewalk, neighbours, rear alley (exterior shots only)"""
    coll = bpy.data.collections.new("CONTEXT"); bpy.context.scene.collection.children.link(coll)
    mb = MB()
    mb.box(-40, -60, -1.1, 80, -0.3, 0.0, M['walk'])               # sidewalk band in front
    mb.box(-40, -60, -6.0, 80, -0.32, -0.12, M['asphalt'])           # street
    mb.box(-40, -60, -28, 80, -0.3, 0.15, M['walk'])                 # far sidewalk
    mb.box(-1.1, -60, 26.0, -0.30, -0.3, 0.0, M['ground']); mb.box(-1.1, 15.75, 26.0, 80, -0.3, 0.0, M['ground'])
    mb.box(26.0, -60, 40, 80, -2.2, -1.80, M['asphalt'])             # rear alley (at B-1 level)
    mb.box(19.85, -0.3, 26.0, 15.75, -2.2, -1.82, M['ground'])       # rear yard floor under cars (approx.)
    mb.obj("context_ground", coll); mb = MB()
    # neighbours
    for (y0, y1, hgt) in ((-14.0, -0.32, 14.5), (15.77, 28.0, 17.5)):
        mb.box(-1.0, y0, 25.5, y1, 0.0, hgt, M['nbr'])
        for fz in range(1, int(hgt // 3.6)):
            z = fz * 3.6 + 0.8
            for k in range(4):
                ya = y0 + 1.0 + k * (y1 - y0 - 2) / 4
                mb.box(-1.06, ya, -0.98, ya + (y1 - y0 - 2) / 4 - 0.9, z, z + 1.7, M['nbrwin'])
    for (y0, y1, hgt) in ((-60, -14.5, 12.0), (28.5, 80, 15.0)):
        mb.box(-1.0, y0, 25.5, y1, 0.0, hgt, M['nbr'])
    for (y0, y1, hgt) in ((-60, -20, 14.0), (-18, 2, 22.0), (4, 30, 18.0), (32, 80, 12.0)):
        mb.box(-60, y0, -30, y1, 0.0, hgt, M['nbr'])
    # street trees
    for yy in (-12, -4, 4, 12, 20, 28):
        mb.cyl(-3.0, yy, 0.12, 0.0, 2.4, M['wood']); mb.sphere(-3.0, yy, 3.6, 1.6, M['plant'], n=8)
    mb.obj("context_nbr", coll)
    return coll

def world(strength=1.0, color=(0.78, 0.84, 0.92)):
    w = bpy.data.worlds.new("W"); bpy.context.scene.world = w; w.use_nodes = True
    bg = w.node_tree.nodes.get('Background'); bg.inputs[0].default_value = (*color, 1); bg.inputs[1].default_value = strength
def sun(rot=(math.radians(48), 0, math.radians(-125)), energy=3.6):
    ld = bpy.data.lights.new("SUN", 'SUN'); ld.energy = energy; ld.angle = math.radians(2.0)
    ob = bpy.data.objects.new("SUN", ld); bpy.context.scene.collection.objects.link(ob); ob.rotation_euler = rot
    return ob
def camera(lens=32):
    cd = bpy.data.cameras.new("CAM"); cd.lens = lens; cd.clip_start = 0.1; cd.clip_end = 600
    ob = bpy.data.objects.new("CAM", cd); bpy.context.scene.collection.objects.link(ob); bpy.context.scene.camera = ob
    return ob
def look(cam, pos, tgt):
    cam.location = Vector(pos); d = Vector(tgt) - Vector(pos)
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
def backdrop(M):
    coll = bpy.data.collections.new("STUDIO"); bpy.context.scene.collection.children.link(coll)
    mb = MB(); mb.box(-200, -200, 220, 220, -13.6, -13.35, M['ground']); mb.obj("studio_floor", coll)
    return coll

if __name__ == "__main__":
    sc = reset(); M = materials(); roots, colls = build(M)
    bpy.ops.wm.save_as_mainfile(filepath="/tmp/claude-0/s/453254569960/scratchpad/r3d/building.blend")
    print("built", len(bpy.data.objects), "objects")
