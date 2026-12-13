"""Photoreal version of the Pardis Phase-2 scene: physical sky, PBR materials, facade relief from the
elevation drawings, particle trees / shrubs / grass, real street context and cars."""
import bpy, math, random, sys, os, collections
import numpy as np
from PIL import Image
from mathutils import Vector
R3D = "/tmp/claude-0/s/453254569960/scratchpad/r3d"
sys.path.insert(0, R3D); sys.path.insert(0, R3D + "/real")
import scene as S
import facmask as FM
OUT = R3D + "/real/data"; os.makedirs(OUT, exist_ok=True)
rnd = random.Random(11)
D = S.D; PL = S.PL; LEV = {k: PL[k]['level'] for k in S.ORDER}

# ================================================================= node helpers
def new_mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); b = nt.nodes.new('ShaderNodeBsdfPrincipled')
    nt.links.new(b.outputs[0], out.inputs['Surface'])
    return m, nt, b, out
def N(nt, t, **kw):
    n = nt.nodes.new(t)
    for k, v in kw.items():
        if k in n.inputs: n.inputs[k].default_value = v
        else: setattr(n, k, v)
    return n
def L(nt, a, b): nt.links.new(a, b)
def setin(b, k, v):
    if k in b.inputs: b.inputs[k].default_value = v
def coord(nt, kind='Object', scale=None):
    tc = N(nt, 'ShaderNodeTexCoord')
    if scale is None: return tc.outputs[kind]
    mp = N(nt, 'ShaderNodeMapping'); mp.inputs['Scale'].default_value = scale
    L(nt, tc.outputs[kind], mp.inputs['Vector']); return mp.outputs['Vector']
def mixrgb(nt, fac, a, b):
    mx = N(nt, 'ShaderNodeMix', data_type='RGBA')
    if isinstance(fac, float): mx.inputs[0].default_value = fac
    else: L(nt, fac, mx.inputs[0])
    for i, c in ((6, a), (7, b)):
        if isinstance(c, tuple): mx.inputs[i].default_value = (*c, 1) if len(c) == 3 else c
        else: L(nt, c, mx.inputs[i])
    return mx.outputs[2]
def noise(nt, scale, detail=4.0, vec=None, rough=0.55):
    n = N(nt, 'ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail
    n.inputs['Roughness'].default_value = rough
    if vec is not None: L(nt, vec, n.inputs['Vector'])
    return n.outputs['Fac']
def ramp(nt, fac, stops):
    r = N(nt, 'ShaderNodeValToRGB'); cr = r.color_ramp
    while len(cr.elements) > 1: cr.elements.remove(cr.elements[-1])
    cr.elements[0].position = stops[0][0]; cr.elements[0].color = (*stops[0][1], 1)
    for p, c in stops[1:]:
        e = cr.elements.new(p); e.color = (*c, 1)
    L(nt, fac, r.inputs['Fac']); return r.outputs['Color']
def bump(nt, b, height, strength=0.3, dist=0.01, normal=None):
    bp = N(nt, 'ShaderNodeBump'); bp.inputs['Strength'].default_value = strength; bp.inputs['Distance'].default_value = dist
    L(nt, height, bp.inputs['Height'])
    if normal is not None: L(nt, normal, bp.inputs['Normal'])
    L(nt, bp.outputs['Normal'], b.inputs['Normal']); return bp.outputs['Normal']
def pbr(name, col, rough=0.5, metal=0.0, var=0.0, vscale=3.0, bumps=0.0, bscale=40.0, spec=0.5, coat=0.0, sheen=0.0):
    m, nt, b, out = new_mat(name)
    if var > 0:
        f = noise(nt, vscale, 3.0, coord(nt))
        c0 = tuple(max(0, c * (1 - var)) for c in col); c1 = tuple(min(1, c * (1 + var)) for c in col)
        L(nt, ramp(nt, f, [(0.3, c0), (0.7, c1)]), b.inputs['Base Color'])
    else: setin(b, 'Base Color', (*col, 1))
    setin(b, 'Roughness', rough); setin(b, 'Metallic', metal); setin(b, 'Specular IOR Level', spec)
    if coat: setin(b, 'Coat Weight', coat); setin(b, 'Coat Roughness', 0.05)
    if sheen: setin(b, 'Sheen Weight', sheen)
    if bumps > 0: bump(nt, b, noise(nt, bscale, 6.0, coord(nt)), bumps, 0.004)
    return m
def glass_mat(name, tint=(0.75, 0.82, 0.82), refl=0.10, rough=0.01):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = N(nt, 'ShaderNodeOutputMaterial'); tr = N(nt, 'ShaderNodeBsdfTransparent'); tr.inputs['Color'].default_value = (*tint, 1)
    gl = N(nt, 'ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = rough
    fr = N(nt, 'ShaderNodeFresnel'); fr.inputs['IOR'].default_value = 1.52
    ad = N(nt, 'ShaderNodeMath', operation='ADD', use_clamp=True); ad.inputs[1].default_value = refl
    L(nt, fr.outputs[0], ad.inputs[0])
    mx = N(nt, 'ShaderNodeMixShader'); L(nt, ad.outputs[0], mx.inputs[0]); L(nt, tr.outputs[0], mx.inputs[1]); L(nt, gl.outputs[0], mx.inputs[2])
    L(nt, mx.outputs[0], out.inputs['Surface'])
    return m
def frost_mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = N(nt, 'ShaderNodeOutputMaterial'); tl = N(nt, 'ShaderNodeBsdfTranslucent'); tl.inputs['Color'].default_value = (0.9, 0.93, 0.95, 1)
    tr = N(nt, 'ShaderNodeBsdfTransparent'); gl = N(nt, 'ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = 0.15
    m1 = N(nt, 'ShaderNodeMixShader'); m1.inputs[0].default_value = 0.45; L(nt, tl.outputs[0], m1.inputs[1]); L(nt, tr.outputs[0], m1.inputs[2])
    m2 = N(nt, 'ShaderNodeMixShader'); m2.inputs[0].default_value = 0.08; L(nt, m1.outputs[0], m2.inputs[1]); L(nt, gl.outputs[0], m2.inputs[2])
    L(nt, m2.outputs[0], out.inputs['Surface']); return m
def tile_mat(name, c1, c2, mortar, size, rough=0.3, grout=0.004, row=None, offset=0.0, bump_s=0.25, var=0.0):
    m, nt, b, out = new_mat(name)
    br = N(nt, 'ShaderNodeTexBrick'); L(nt, coord(nt), br.inputs['Vector'])
    br.offset = offset; br.inputs['Scale'].default_value = 1.0
    br.inputs['Brick Width'].default_value = size; br.inputs['Row Height'].default_value = row or size
    br.inputs['Mortar Size'].default_value = grout; br.inputs['Mortar Smooth'].default_value = 0.2
    br.inputs['Color1'].default_value = (*c1, 1); br.inputs['Color2'].default_value = (*c2, 1); br.inputs['Mortar'].default_value = (*mortar, 1)
    br.inputs['Bias'].default_value = 0.0
    col = br.outputs['Color']
    if var > 0:
        col = mixrgb(nt, 0.5, col, ramp(nt, noise(nt, 2.5, 3.0, coord(nt)), [(0.3, tuple(c * (1 - var) for c in c1)), (0.7, tuple(min(1, c * (1 + var)) for c in c1))]))
    L(nt, col, b.inputs['Base Color'])
    rr = N(nt, 'ShaderNodeMapRange'); L(nt, br.outputs['Fac'], rr.inputs['Value']); rr.inputs['To Min'].default_value = rough; rr.inputs['To Max'].default_value = 0.85
    L(nt, rr.outputs['Result'], b.inputs['Roughness'])
    inv = N(nt, 'ShaderNodeMath', operation='SUBTRACT'); inv.inputs[0].default_value = 1.0; L(nt, br.outputs['Fac'], inv.inputs[1])
    bump(nt, b, inv.outputs[0], bump_s, 0.003)
    return m
def wood_mat(name, c0, c1, scale=6.0, rough=0.45, coat=0.15, planks=None):
    m, nt, b, out = new_mat(name)
    v = coord(nt, 'Object', (1.0, 9.0, 1.0))
    w = N(nt, 'ShaderNodeTexWave', wave_type='BANDS', bands_direction='X'); w.inputs['Scale'].default_value = scale
    w.inputs['Distortion'].default_value = 6.0; w.inputs['Detail'].default_value = 3.0; L(nt, v, w.inputs['Vector'])
    f = N(nt, 'ShaderNodeMath', operation='MULTIPLY'); L(nt, w.outputs['Fac'], f.inputs[0]); L(nt, noise(nt, 12.0, 4.0, v), f.inputs[1])
    col = ramp(nt, f.outputs[0], [(0.05, c0), (0.55, c1)])
    if planks:
        br = N(nt, 'ShaderNodeTexBrick'); L(nt, coord(nt), br.inputs['Vector']); br.offset = 0.37
        br.inputs['Brick Width'].default_value = planks[0]; br.inputs['Row Height'].default_value = planks[1]
        br.inputs['Mortar Size'].default_value = 0.003; br.inputs['Color1'].default_value = (1, 1, 1, 1); br.inputs['Color2'].default_value = (0.82, 0.82, 0.82, 1)
        br.inputs['Mortar'].default_value = (0.25, 0.25, 0.25, 1)
        mm = N(nt, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); mm.inputs[0].default_value = 1.0
        L(nt, col, mm.inputs[6]); L(nt, br.outputs['Color'], mm.inputs[7]); col = mm.outputs[2]
        inv = N(nt, 'ShaderNodeMath', operation='SUBTRACT'); inv.inputs[0].default_value = 1.0; L(nt, br.outputs['Fac'], inv.inputs[1])
        bump(nt, b, inv.outputs[0], 0.3, 0.002)
    L(nt, col, b.inputs['Base Color']); setin(b, 'Roughness', rough)
    if coat: setin(b, 'Coat Weight', coat)
    return m
def leaf_mat(name, cols, trans=0.25, rough=0.45):
    m, nt, b, out = new_mat(name)
    oi = N(nt, 'ShaderNodeObjectInfo')
    col = ramp(nt, oi.outputs['Random'], [(i / max(1, len(cols) - 1), c) for i, c in enumerate(cols)])
    L(nt, col, b.inputs['Base Color']); setin(b, 'Roughness', rough); setin(b, 'Specular IOR Level', 0.35)
    tl = N(nt, 'ShaderNodeBsdfTranslucent'); L(nt, col, tl.inputs['Color'])
    mx = N(nt, 'ShaderNodeMixShader'); mx.inputs[0].default_value = trans
    L(nt, b.outputs[0], mx.inputs[1]); L(nt, tl.outputs[0], mx.inputs[2]); L(nt, mx.outputs[0], out.inputs['Surface'])
    return m
def img_mat(name, path, rough=0.6, metal=0.0, bump_s=0.35, var=0.06, mult=None, emit=None):
    m, nt, b, out = new_mat(name)
    im = N(nt, 'ShaderNodeTexImage'); im.image = bpy.data.images.load(path); im.interpolation = 'Cubic'
    col = im.outputs['Color']
    if mult: col = mixrgb(nt, 1.0, col, mult); col.node.blend_type = 'MULTIPLY'
    if var:
        mm = N(nt, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); mm.inputs[0].default_value = 1.0
        L(nt, col, mm.inputs[6]); L(nt, ramp(nt, noise(nt, 1.6, 4.0, coord(nt)), [(0.3, (1 - var,) * 3), (0.7, (1 + var * 0.5,) * 3)]), mm.inputs[7]); col = mm.outputs[2]
    L(nt, col, b.inputs['Base Color']); setin(b, 'Roughness', rough); setin(b, 'Metallic', metal)
    bw = N(nt, 'ShaderNodeRGBToBW'); L(nt, im.outputs['Color'], bw.inputs[0])
    n2 = bump(nt, b, bw.outputs[0], bump_s, 0.004)
    bump(nt, b, noise(nt, 90.0, 6.0, coord(nt)), 0.06, 0.002, normal=n2)
    if emit:
        setin(b, 'Emission Color', (*emit[0], 1)); setin(b, 'Emission Strength', emit[1])
    return m

# ================================================================= materials
def materials():
    M = S.materials()        # same keys; replaced below
    R = {}
    R['wall'] = pbr('r_wall', (0.70, 0.69, 0.66), 0.85, var=0.03, vscale=2.0, bumps=0.08, bscale=60)
    R['cut'] = pbr('r_cut', (0.10, 0.10, 0.11), 0.9)
    R['dark'] = pbr('r_dark', (0.09, 0.095, 0.10), 0.45, metal=0.5)
    R['shield'] = pbr('r_shield', (0.30, 0.34, 0.40), 0.6, metal=0.3)
    R['col'] = pbr('r_col', (0.62, 0.61, 0.58), 0.8, var=0.05, bumps=0.1)
    R['slab'] = pbr('r_slab', (0.50, 0.49, 0.47), 0.85, var=0.08, vscale=1.5, bumps=0.15, bscale=25)
    R['glass'] = glass_mat('r_glass', (0.86, 0.92, 0.92), 0.05)
    R['frost'] = frost_mat('r_frost')
    R['fire'] = glass_mat('r_fireglass', (0.92, 0.88, 0.85), 0.06)
    R['fglass'] = glass_mat('r_fglass', (0.62, 0.70, 0.72), 0.10)
    R['frame'] = pbr('r_alu', (0.025, 0.026, 0.028), 0.32, metal=0.85)
    R['redframe'] = pbr('r_redframe', (0.45, 0.04, 0.03), 0.35, metal=0.3)
    R['white'] = pbr('r_white', (0.70, 0.66, 0.60), 0.30, spec=0.5)
    R['wood'] = wood_mat('r_walnut', (0.10, 0.05, 0.025), (0.28, 0.15, 0.07), 7.0, 0.4)
    R['lwood'] = wood_mat('r_oak', (0.36, 0.24, 0.13), (0.62, 0.46, 0.28), 6.0, 0.45)
    R['fabric'] = pbr('r_fabric', (0.12, 0.17, 0.22), 0.9, sheen=0.6, bumps=0.15, bscale=300)
    R['fabric2'] = pbr('r_fabric2', (0.42, 0.22, 0.15), 0.9, sheen=0.6, bumps=0.15, bscale=300)
    R['sheet'] = pbr('r_sheet', (0.62, 0.74, 0.80), 0.9, sheen=0.4)
    R['equip'] = pbr('r_equip', (0.66, 0.70, 0.74), 0.28, spec=0.6)
    R['steel'] = pbr('r_steel', (0.72, 0.73, 0.75), 0.28, metal=1.0)
    R['blk'] = pbr('r_blk', (0.012, 0.012, 0.014), 0.15, spec=0.8)
    R['void'] = pbr('r_void', (0.01, 0.01, 0.01), 1.0)
    R['pot'] = pbr('r_pot', (0.06, 0.06, 0.065), 0.5, var=0.1, bumps=0.1)
    R['red'] = pbr('r_redeq', (0.55, 0.05, 0.04), 0.3, coat=0.4)
    R['blue'] = pbr('r_blueeq', (0.05, 0.16, 0.40), 0.3, coat=0.4)
    R['stone'] = pbr('r_stairstone', (0.74, 0.71, 0.66), 0.35, var=0.08, vscale=8, bumps=0.05)
    R['tyre'] = pbr('r_tyre', (0.02, 0.02, 0.02), 0.75)
    R['cglass'] = glass_mat('r_carglass', (0.15, 0.17, 0.18), 0.12)
    R['ground'] = pbr('r_studio', (0.30, 0.295, 0.29), 0.8, var=0.03)
    R['walk'] = tile_mat('r_paver', (0.50, 0.47, 0.43), (0.46, 0.44, 0.41), (0.22, 0.21, 0.20), 0.30, 0.7, 0.008, 0.15, 0.5, 0.5, 0.08)
    R['lawn'] = pbr('r_soil', (0.06, 0.045, 0.03), 0.95, var=0.2, bumps=0.4, bscale=30)
    R['deck'] = wood_mat('r_deck', (0.20, 0.10, 0.05), (0.46, 0.28, 0.15), 5.0, 0.6, 0.0, planks=(1.2, 0.145))
    R['soil'] = R['lawn']
    R['pbox'] = pbr('r_planter', (0.07, 0.07, 0.075), 0.55, var=0.1, bumps=0.1)
    R['umb'] = pbr('r_canvas', (0.85, 0.82, 0.75), 0.85, sheen=0.3)
    R['solar'] = pbr('r_solar', (0.01, 0.02, 0.06), 0.08, metal=0.3, spec=0.9)
    R['cafefloor'] = tile_mat('r_cafefloor', (0.52, 0.48, 0.44), (0.47, 0.44, 0.40), (0.3, 0.29, 0.28), 0.6, 0.25, 0.003, var=0.05)
    R['asphalt'] = pbr('r_asphalt', (0.055, 0.055, 0.058), 0.85, var=0.25, vscale=4, bumps=0.25, bscale=200)
    R['nbr'] = R['wall']
    R['nbrwin'] = R['fglass']
    R['plant'] = leaf_mat('r_leafsph', [(0.05, 0.14, 0.03), (0.10, 0.22, 0.05)])
    for i, c in enumerate([(0.75, 0.75, 0.76), (0.02, 0.02, 0.025), (0.30, 0.31, 0.33), (0.03, 0.06, 0.18), (0.35, 0.03, 0.03), (0.85, 0.85, 0.84)]):
        R['car%d' % i] = pbr('r_car%d' % i, c, 0.25, metal=0.6, coat=1.0)
    fl = [(0.80, 0.12, 0.35), (0.95, 0.70, 0.05), (0.45, 0.20, 0.70), (0.92, 0.92, 0.90), (0.85, 0.10, 0.08), (0.95, 0.42, 0.08)]
    for i, c in enumerate(fl): R['fl%d' % i] = pbr('r_goods%d' % i, c, 0.45)
    # floor finishes per level (replace the CAD plan textures)
    por = tile_mat('r_porcelain', (0.50, 0.47, 0.43), (0.47, 0.45, 0.41), (0.32, 0.31, 0.29), 0.6, 0.18, 0.0025, var=0.04)
    porG = tile_mat('r_porcelainG', (0.58, 0.53, 0.46), (0.55, 0.51, 0.45), (0.36, 0.34, 0.31), 0.8, 0.12, 0.002, var=0.04)
    epoxy = pbr('r_epoxy', (0.28, 0.29, 0.30), 0.35, var=0.12, vscale=1.2, bumps=0.05)
    pav = tile_mat('r_roofpaver', (0.45, 0.44, 0.42), (0.42, 0.41, 0.40), (0.25, 0.25, 0.25), 0.5, 0.7, 0.006)
    for k in S.ORDER:
        R['plan_' + k] = {'B2': epoxy, 'B3': epoxy, 'G': porG, 'R': pav}.get(k, por)
    R['parquet'] = wood_mat('r_parquet', (0.30, 0.18, 0.09), (0.55, 0.38, 0.22), 6.0, 0.35, 0.2, planks=(0.9, 0.12))
    R['vinyl'] = pbr('r_vinyl', (0.70, 0.69, 0.66), 0.4, var=0.03, bumps=0.02)
    R['wctile'] = tile_mat('r_wctile', (0.78, 0.78, 0.77), (0.75, 0.75, 0.74), (0.5, 0.5, 0.5), 0.3, 0.2, 0.004)
    R['line'] = pbr('r_paint', (0.78, 0.78, 0.72), 0.5)
    R['yline'] = pbr('r_ypaint', (0.80, 0.60, 0.05), 0.5)
    R['bark'] = pbr('r_bark', (0.09, 0.075, 0.06), 0.9, var=0.3, vscale=8, bumps=0.6, bscale=18)
    R['curb'] = pbr('r_curb', (0.52, 0.51, 0.49), 0.75, var=0.08, bumps=0.2)
    R['light'] = pbr('r_lamp', (0.9, 0.9, 0.85), 0.3)
    R['taillight'] = pbr('r_tail', (0.5, 0.02, 0.02), 0.2)
    R['headlight'] = pbr('r_head', (0.9, 0.9, 0.9), 0.05, metal=0.8)
    R['rim'] = pbr('r_rim', (0.55, 0.56, 0.58), 0.25, metal=1.0)
    R['curtain'] = pbr('r_curtain', (0.75, 0.72, 0.65), 0.9, sheen=0.3)
    R['interior'] = pbr('r_interior', (0.20, 0.19, 0.17), 0.9)
    for i, c in enumerate([(0.62, 0.55, 0.45), (0.72, 0.70, 0.66), (0.55, 0.50, 0.46), (0.68, 0.62, 0.52), (0.45, 0.40, 0.36)]):
        R['nbr%d' % i] = pbr('r_nbr%d' % i, c, 0.7, var=0.06, vscale=2.0, bumps=0.15, bscale=30)
    # facade relief materials (image-driven)
    for side in ('front', 'rear'):
        cp = OUT + '/fac_%s_col.png' % side
        R['fstone_' + side] = img_mat('r_fstone_' + side, cp, 0.55, 0.0, 0.5, 0.07, mult=(0.92, 0.90, 0.88))
        R['fdark_' + side] = img_mat('r_fdark_' + side, cp, 0.38, 0.55, 0.25, 0.04, mult=(0.55, 0.56, 0.58))
        R['fsign_' + side] = img_mat('r_fsign_' + side, cp, 0.3, 0.7, 0.1, 0.0)
    R['fglass'] = R['fglass']; R['falu'] = R['frame']
    R['fplanter'] = pbr('r_fplanter', (0.05, 0.05, 0.055), 0.6, var=0.12, bumps=0.25, bscale=50)
    R['fcross'] = pbr('r_cross', (0.05, 0.9, 0.1), 0.3); setin(pbsdf(R['fcross']), 'Emission Color', (0.1, 1.0, 0.15, 1)); setin(pbsdf(R['fcross']), 'Emission Strength', 6.0)
    R['fdoor'] = glass_mat('r_doorglass', (0.55, 0.60, 0.62), 0.12)
    R['leaf'] = leaf_mat('r_leaf', [(0.035, 0.09, 0.02), (0.07, 0.16, 0.03), (0.12, 0.22, 0.04), (0.10, 0.16, 0.03)], 0.3)
    R['needle'] = leaf_mat('r_needle', [(0.02, 0.05, 0.015), (0.04, 0.085, 0.025), (0.03, 0.07, 0.02)], 0.15, 0.55)
    R['shrubleaf'] = leaf_mat('r_shrubleaf', [(0.03, 0.10, 0.02), (0.08, 0.20, 0.03), (0.16, 0.26, 0.05)], 0.3)
    R['flower'] = leaf_mat('r_flower', fl, 0.2, 0.5)
    R['grass'] = leaf_mat('r_grass', [(0.04, 0.13, 0.02), (0.10, 0.22, 0.03), (0.16, 0.24, 0.05)], 0.25, 0.6)
    M.update(R)
    return M
def pbsdf(m): return next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')

# ================================================================= recording patches (vegetation is built later)
REC = collections.defaultdict(list)     # key -> list of ('shrub', x, y, z, r, h) / ('tree', ...) / ('bed', poly, z)
CARS = collections.defaultdict(list)
PLANT_SPH = []
def floor_of(z):
    best = 'B4'
    for k in S.ORDER:
        if LEV[k] <= z + 0.5: best = k
    return best
def p_plant(mb, M, x, y, z, r=0.25, h=1.3):
    mb.cyl(x, y, r * 0.95, z, z + 0.42, M['pot'], n=20); mb.cyl(x, y, r * 0.85, z + 0.40, z + 0.41, M['lawn'], n=20)
    REC[floor_of(z)].append(('shrub', x, y, z + 0.42 + h * 0.36, h * 0.40, h * 0.62))
def p_tree(mb, M, x, y, z, r=1.0):
    REC[floor_of(z)].append(('tree', x, y, z, r))
def p_flowers(mb, M, polys, z, step=0.26, r=0.085):
    for p in polys: REC[floor_of(z)].append(('bed', p, z))
def p_car(mb, M, x0, y0, x1, y1, z, mcol):
    CARS[floor_of(z)].append((x0, y0, x1, y1, z, mcol))
_sphere = S.MB.sphere
def p_sphere(self, cx, cy, cz, r, m, n=10):
    if m is PLANT_SPH[0]: REC[floor_of(cz - 1.0)].append(('shrub', cx, cy, cz, r * 1.05, r * 1.0)); return
    _sphere(self, cx, cy, cz, r, m, n)

# ================================================================= generic mesh helpers
def tube(mb, p0, p1, r0, r1, m, n=8):
    p0 = Vector(p0); p1 = Vector(p1); ax = (p1 - p0).normalized()
    u = ax.orthogonal().normalized(); v = ax.cross(u)
    ring = lambda c, r: [c + (u * math.cos(2 * math.pi * i / n) + v * math.sin(2 * math.pi * i / n)) * r for i in range(n)]
    a, b = ring(p0, r0), ring(p1, r1)
    for i in range(n):
        j = (i + 1) % n; mb.face([a[i], a[j], b[j], b[i]], m)
    mb.face(list(reversed(a)), m); mb.face(b, m)
def ellipsoid(mb, c, rx, ry, rz, m, n=8):
    for i in range(n):
        t0 = math.pi * i / n; t1 = math.pi * (i + 1) / n
        for j in range(2 * n):
            p0 = 2 * math.pi * j / (2 * n); p1 = 2 * math.pi * (j + 1) / (2 * n)
            P = lambda t, p: (c[0] + rx * math.sin(t) * math.cos(p), c[1] + ry * math.sin(t) * math.sin(p), c[2] + rz * math.cos(t))
            mb.face([P(t0, p0), P(t0, p1), P(t1, p1), P(t1, p0)], m)
def link_coll(name, parent=None):
    c = bpy.data.collections.new(name); (parent or bpy.context.scene.collection).children.link(c); return c

# ================================================================= foliage (particle instanced leaves)
LIB = {}
def leaf_objects(M):
    lib = link_coll("LIB")
    def mk(name, pts, m):
        me = bpy.data.meshes.new(name); me.from_pydata([(x, y, z) for x, y, z in pts], [], [list(range(len(pts)))])
        me.materials.append(m); ob = bpy.data.objects.new(name, me); lib.objects.link(ob); ob.location = (0, 0, -500)
        LIB[name] = ob; return ob
    el = [(0.5 * math.sin(2 * math.pi * i / 10) * (1 - 0.35 * abs(math.cos(2 * math.pi * i / 10))), 1.0 * (0.5 - 0.5 * math.cos(2 * math.pi * i / 10)), 0.06 * math.sin(math.pi * i / 10)) for i in range(10)]
    mk('leaf', el, M['leaf']); mk('shrubleaf', el, M['shrubleaf'])
    mk('needle', [(0, 0, 0), (0.18, 0.5, 0.02), (0, 1.0, 0), (-0.18, 0.5, 0.02)], M['needle'])
    star = [((0.5 if i % 2 == 0 else 0.2) * math.cos(math.pi * i / 5), (0.5 if i % 2 == 0 else 0.2) * math.sin(math.pi * i / 5), 0) for i in range(10)]
    mk('flower', star, M['flower'])
    lib.hide_render = False
    return lib
def scatter(em, inst, count, size, rand=0.45, seed=0, name='leaves'):
    mod = em.modifiers.new(name, 'PARTICLE_SYSTEM'); ps = em.particle_systems[-1]; st = ps.settings
    st.type = 'HAIR'; st.use_advanced_hair = True; st.count = int(count); st.hair_length = 0.02
    st.emit_from = 'FACE'; st.use_emit_random = True; st.use_even_distribution = True
    st.render_type = 'OBJECT'; st.instance_object = LIB[inst]; st.particle_size = size / st.hair_length;  # hair: scale = size*length
    st.size_random = rand
    st.use_rotations = True; st.rotation_mode = 'NOR'; st.rotation_factor_random = 1.0; st.phase_factor_random = 2.0
    ps.seed = seed
    em.show_instancer_for_render = False; em.show_instancer_for_viewport = False
    return ps
def emitter(name, coll, build, parent=None):
    mb = S.MB(); build(mb); ob = mb.obj(name, coll, parent); return ob
def make_tree(name, coll, M, x, y, z, h=8.0, cr=2.8, nleaf=26000, seed=0, parent=None):
    r = random.Random(seed)
    def wood(mb):
        top = (x, y, z + h * 0.42); tube(mb, (x, y, z - 0.2), top, 0.20 * h / 8, 0.14 * h / 8, M['bark'], 10)
        for k in range(5):
            a = 2 * math.pi * k / 5 + r.uniform(-0.4, 0.4); d = cr * r.uniform(0.45, 0.7)
            end = (x + d * math.cos(a), y + d * math.sin(a), z + h * r.uniform(0.62, 0.78))
            tube(mb, top, end, 0.09 * h / 8, 0.035, M['bark'], 7)
            mid = ((top[0] + end[0]) / 2, (top[1] + end[1]) / 2, (top[2] + end[2]) / 2 + 0.3)
            tube(mb, mid, (end[0] + r.uniform(-0.8, 0.8), end[1] + r.uniform(-0.8, 0.8), end[2] + r.uniform(0.6, 1.4)), 0.04, 0.015, M['bark'], 5)
    emitter(name + '_wood', coll, wood, parent)
    def crown(mb):
        cz = z + h * 0.68; area = 0.0
        for k in range(16):
            a = r.uniform(0, 2 * math.pi); d = cr * r.uniform(0.25, 0.85); rr = cr * r.uniform(0.26, 0.42)
            ellipsoid(mb, (x + d * math.cos(a), y + d * math.sin(a), cz + r.uniform(-0.45, 0.6) * cr), rr, rr * r.uniform(0.8, 1.1), rr * 0.75, M['leaf'], 6)
    em = emitter(name + '_crown', coll, crown, parent)
    scatter(em, 'leaf', nleaf * 0.55, 0.16 * cr / 2.8, 0.55, seed)
def make_cypress(name, coll, x, y, z0, z1, rad, seed=0, parent=None, M=None):
    h = z1 - z0; r = random.Random(seed)
    def body(mb):
        n = max(3, int(h / 0.55))
        for k in range(n):
            t = (k + 0.5) / n; zc = z0 + t * h
            rr = rad * (0.55 + 0.45 * math.sin(math.pi * min(1.0, t * 1.15))) * (1 - 0.75 * t ** 2.2)
            ellipsoid(mb, (x + r.uniform(-0.03, 0.03), y + r.uniform(-0.03, 0.03), zc), rr, rr, h / n * 0.9, M['needle'], 6)
    em = emitter(name, coll, body, parent)
    area = 2 * math.pi * rad * h * 0.8
    scatter(em, 'needle', min(16000, area * 1500), 0.10, 0.4, seed)
def make_shrubs(name, coll, blobs, density=1500, leaf='shrubleaf', size=0.055, flowers=0.0, seed=0, parent=None, M=None):
    """blobs: list of (x, y, z, rx, ry, rz)"""
    if not blobs: return
    def body(mb):
        for (x, y, z, rx, ry, rz) in blobs: ellipsoid(mb, (x, y, z), rx, ry, rz, M['shrubleaf'], 6)
    em = emitter(name, coll, body, parent)
    area = sum(4 * math.pi * (((rx * ry) ** 1.6 + (rx * rz) ** 1.6 + (ry * rz) ** 1.6) / 3) ** (1 / 1.6) for _, _, _, rx, ry, rz in blobs)
    scatter(em, leaf, area * density * 0.5, size * 1.35, 0.5, seed)
    if flowers > 0: scatter(em, 'flower', area * density * flowers * 0.6, size * 1.1, 0.4, seed + 1, 'flowers')
def make_grass(name, coll, polys, z, M, seed=0, parent=None, dens=2500):
    def body(mb):
        for p in polys:
            e, hs = S.rings(p); mb.cap(e, hs, z, M['lawn'], True)
    em = emitter(name, coll, body, parent)
    area = sum(S.poly_area(p['ext']) for p in polys)
    mod = em.modifiers.new('grass', 'PARTICLE_SYSTEM'); ps = em.particle_systems[-1]; st = ps.settings
    st.type = 'HAIR'; st.count = int(area * dens); st.hair_length = 0.09; st.emit_from = 'FACE'; st.use_even_distribution = True
    st.render_type = 'PATH'
    st.child_type = 'INTERPOLATED'; st.child_percent = 4; st.rendered_child_count = 6; st.child_radius = 0.03
    st.root_radius = 0.0025; st.tip_radius = 0.0; st.radius_scale = 1.0; st.use_close_tip = True
    st.factor_random = 0.04; st.brownian_factor = 0.01
    em.data.materials.clear(); em.data.materials.append(M['grass'])
    st.material = 1
    ps.seed = seed; em.show_instancer_for_render = True
    return em

# ================================================================= facade relief
CELL = 4
DEPTH = {FM.STONE: 0.0, FM.DARK: -0.10, FM.GLASS: -0.20, FM.FRAME: -0.15, FM.PLANTER: 0.32, FM.GREEN: 0.0,
         FM.SIGN: 0.05, FM.CROSS: 0.06, FM.DOOR: -0.18}
BANDS = {'G': (0.0, 6.80), 'F1': (6.80, 10.80), 'F2': (10.80, 14.80), 'F3': (14.80, 18.80), 'F4': (18.80, 22.80), 'R': (22.80, 24.75)}
def components(mask):
    """4-connected components of a small boolean grid -> list of (i0, j0, i1, j1, count)"""
    h, w = mask.shape; seen = np.zeros_like(mask, bool); out = []
    for i0, j0 in zip(*np.nonzero(mask)):
        if seen[i0, j0]: continue
        q = collections.deque([(i0, j0)]); seen[i0, j0] = True; bb = [i0, j0, i0, j0]; n = 0
        while q:
            i, j = q.popleft(); n += 1
            bb[0] = min(bb[0], i); bb[1] = min(bb[1], j); bb[2] = max(bb[2], i); bb[3] = max(bb[3], j)
            for a, b in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                if 0 <= a < h and 0 <= b < w and mask[a, b] and not seen[a, b]: seen[a, b] = True; q.append((a, b))
        out.append((*bb, n))
    return out
class Facade:
    def __init__(s, side):
        s.side = side; F = D['facade'][side]; s.F = F
        a, cls, col, green = FM.classify(F['tex'])
        s.H, s.W = cls.shape; s.h, s.w = s.H // CELL, s.W // CELL
        s.green = green; s.out = -1.0 if side == 'front' else 1.0
        s.line = D['facade_%s_line' % side]
        s.blobs = s.greens()
        cls = cls.copy(); col = col.copy()
        for kind, u0, u1, v0, v1 in s.blobs:      # wipe the drawn pot + plant: copy the column just left of it
            x0 = max(2, int(u0 * s.W) - 6); x1 = min(s.W, int(u1 * s.W) + 6)
            y0 = max(0, int(v0 * s.H) - 4); y1 = min(s.H, int(v1 * s.H) + (60 if kind == 'cypress' else 12))
            cls[y0:y1, x0:x1] = cls[y0:y1, x0 - 2:x0 - 1]; col[y0:y1, x0:x1] = col[y0:y1, x0 - 2:x0 - 1]
        Image.fromarray(np.clip(col, 0, 255).astype(np.uint8)).save(OUT + '/fac_%s_col.png' % side)
        s.g = cls[CELL // 2::CELL, CELL // 2::CELL][:s.h, :s.w]
    def y_of(s, u):
        F = s.F
        return F['y_left'] - u * (F['y_left'] - F['y_right']) if s.side == 'front' else F['y_left'] + u * (F['y_right'] - F['y_left'])
    def z_of(s, v): return s.F['z1'] - v * (s.F['z1'] - s.F['z0'])
    def row_of(s, z): return int(round((s.F['z1'] - z) / (s.F['z1'] - s.F['z0']) * s.h))
    def segs(s, line):
        out = []
        for (xa, ya), (xb, yb) in zip(line, line[1:]):
            if abs(yb - ya) > 1e-3:
                if ya > yb: xa, ya, xb, yb = xb, yb, xa, ya
                out.append((ya, xa, yb, xb))
        return out
    def build(s, mb, M, i0, i1, line, mats):
        """emit relief for grid rows [i0, i1) on polyline `line`"""
        g = s.g[i0:i1]; h, w = g.shape
        dep = np.vectorize(DEPTH.get)(g).astype(float)
        segs = s.segs(line); out = s.out; off = 0.015 * out
        def pieces(ja, jb):
            ya, yb = sorted((s.y_of(ja / s.w), s.y_of(jb / s.w)))
            for (sa, xa, sb, xb) in segs:
                lo, hi = max(ya, sa), min(yb, sb)
                if hi - lo > 1e-4:
                    xl = xa + (lo - sa) / (sb - sa) * (xb - xa); xh = xa + (hi - sa) / (sb - sa) * (xb - xa)
                    yield lo, xl, hi, xh
        def uv(y, z):
            F = s.F; u = (F['y_left'] - y) / (F['y_left'] - F['y_right']) if s.side == 'front' else (y - F['y_left']) / (F['y_right'] - F['y_left'])
            return (u, (z - F['z0']) / (F['z1'] - F['z0']))
        def quad(pts, m, want):
            (a, b, c) = [Vector(p) for p in pts[:3]]; n = (b - a).cross(c - a)
            if n.dot(Vector(want)) < 0: pts = pts[::-1]
            mb.face(pts, m, [uv(p[1], p[2]) for p in pts])
        # front faces: merge runs per row, then vertically
        rects = []
        active = {}
        for i in range(h + 1):
            runs = {}
            if i < h:
                row = g[i]; j = 0
                while j < w:
                    k = j
                    while k < w and row[k] == row[j]: k += 1
                    runs[(j, k, int(row[j]))] = True; j = k
            new_active = {}
            for key in runs:
                new_active[key] = active.pop(key, i)
            for (j, k, c), st in active.items(): rects.append((st, i, j, k, c))
            active = new_active
        for (ia, ib, ja, jb, c) in rects:
            d = DEPTH[c]; m = mats[c]; za, zb = s.z_of((i0 + ib) / s.h), s.z_of((i0 + ia) / s.h)
            for lo, xl, hi, xh in pieces(ja, jb):
                xl2 = xl + out * d + off; xh2 = xh + out * d + off
                quad([(xl2, lo, za), (xh2, hi, za), (xh2, hi, zb), (xl2, lo, zb)], m, (out, 0, 0))
        # horizontal steps (between rows, incl. band edges against depth 0)
        pad = np.zeros((h + 2, w)); pad[1:-1] = dep; cpad = np.full((h + 2, w), FM.STONE); cpad[1:-1] = g
        for i in range(h + 1):
            up, dn = pad[i], pad[i + 1]; diff = up != dn
            if not diff.any(): continue
            z = s.z_of((i0 + i) / s.h); j = 0
            while j < w:
                if not diff[j]: j += 1; continue
                k = j
                while k < w and diff[k] and up[k] == up[j] and dn[k] == dn[j]: k += 1
                du, dd = up[j], dn[j]; hi_c = cpad[i, j] if du > dd else cpad[i + 1, j]
                want = (0, 0, -1) if du > dd else (0, 0, 1)
                for lo, xl, hi, xh in pieces(j, k):
                    a0 = out * min(du, dd) + off; a1 = out * max(du, dd) + off
                    quad([(xl + a0, lo, z), (xh + a0, hi, z), (xh + a1, hi, z), (xl + a1, lo, z)], mats[int(hi_c)], want)
                j = k
        # vertical steps (between columns incl. facade ends)
        padc = np.zeros((h, w + 2)); padc[:, 1:-1] = dep; cc = np.full((h, w + 2), FM.STONE); cc[:, 1:-1] = g
        for j in range(w + 1):
            lf, rt = padc[:, j], padc[:, j + 1]; diff = lf != rt
            if not diff.any(): continue
            jj = min(max(j, 0), s.w); yv = s.y_of(jj / s.w)
            pcs = list(pieces(max(0, jj - 1), jj)) or list(pieces(jj, min(s.w, jj + 1)))
            if not pcs: continue
            lo, xl, hi, xh = pcs[-1] if jj > 0 else pcs[0]
            seg_x = xh if abs(hi - yv) < abs(lo - yv) else xl
            sgn = -1.0 if s.side == 'front' else 1.0          # +u direction in world y
            i = 0
            while i < h:
                if not diff[i]: i += 1; continue
                k = i
                while k < h and diff[k] and lf[k] == lf[i] and rt[k] == rt[i]: k += 1
                dl, dr = lf[i], rt[i]; hi_c = cc[i, j] if dl > dr else cc[i, j + 1]
                want = (0, sgn, 0) if dl > dr else (0, -sgn, 0)
                za, zb = s.z_of((i0 + k) / s.h), s.z_of((i0 + i) / s.h)
                a0 = seg_x + out * min(dl, dr) + off; a1 = seg_x + out * max(dl, dr) + off
                quad([(a0, yv, za), (a1, yv, za), (a1, yv, zb), (a0, yv, zb)], mats[int(hi_c)], want)
                i = k
        # jogs of the polyline (pure x steps): stone returns
        for (xa, ya), (xb, yb) in zip(line, line[1:]):
            if abs(yb - ya) <= 1e-3 and abs(xb - xa) > 1e-3:
                za, zb = s.z_of((i0 + h) / s.h), s.z_of(i0 / s.h)
                quad([(xa + off, ya, za), (xb + off, yb, za), (xb + off, yb, zb), (xa + off, ya, zb)], mats[FM.STONE], (0, 1, 0))
    def planters(s, i0, i1):
        g = s.g[i0:i1] == FM.PLANTER
        return [(i0 + a, b, i0 + c + 1, d + 1) for a, b, c, d, n in components(g) if n > 20]
    def greens(s):
        gm = s.green[2::4, 2::4]
        out = []
        for a, b, c, d, n in components(gm):
            if n < 30: continue
            y0, y1 = a * 4, (c + 1) * 4; x0, x1 = b * 4, (d + 1) * 4
            px = s.green[y0:y1, x0:x1]; cnt = px.sum()
            img = np.asarray(Image.open(s.F['tex']).convert('RGB'))[y0:y1, x0:x1][px]
            kind = 'cypress' if img[:, 1].mean() < 100 and (y1 - y0) > 1.4 * (x1 - x0) else 'shrub'
            out.append((kind, x0 / s.W, x1 / s.W, y0 / s.H, y1 / s.H))
        return out

FAC = {}
def facades(M, roots, colls):
    res = FAC
    for side, fc in res.items():
        mats = {FM.STONE: M['fstone_' + side], FM.DARK: M['fdark_' + side], FM.GLASS: M['fglass'], FM.FRAME: M['falu'],
                FM.PLANTER: M['fplanter'], FM.GREEN: M['fstone_' + side], FM.SIGN: M['fsign_' + side], FM.CROSS: M['fcross'], FM.DOOR: M['fdoor']}
        bands = dict(BANDS)
        lines = {k: fc.line for k in bands}
        if side == 'rear':
            bands.pop('G'); bands['G'] = (1.10, 6.80); bands['B1'] = (-1.80, 1.10)
            lines['G'] = [(19.87, -0.25), (19.87, 15.62)]; lines['B1'] = [(19.80, -0.25), (19.80, 15.62)]
        for key, (z0, z1) in bands.items():
            i0, i1 = fc.row_of(z1), fc.row_of(z0)
            mb = S.MB(); fc.build(mb, M, i0, i1, lines[key], mats)
            ob = mb.obj('facade_%s_%s' % (side, key), colls[key], roots[key])
            # planter shrubs on top of the relief planters
            blobs = []
            for (ia, ja, ib, jb) in fc.planters(i0, i1):
                ztop = fc.z_of(ia / fc.h); y_a, y_b = sorted((fc.y_of(ja / fc.w), fc.y_of(jb / fc.w)))
                xline = np.interp((y_a + y_b) / 2, [p[1] for p in lines[key]], [p[0] for p in lines[key]])
                xc = xline + fc.out * 0.16; n = max(1, int((y_b - y_a) / 0.45))
                for t in range(n):
                    yy = y_a + (t + 0.5) * (y_b - y_a) / n
                    blobs.append((xc + rnd.uniform(-0.04, 0.04), yy, ztop + 0.12, 0.20, 0.30, 0.22 + rnd.uniform(0, 0.12)))
            make_shrubs('fshrub_%s_%s' % (side, key), colls[key], blobs, 2400, flowers=0.10, seed=sum(map(ord, side + key)), parent=roots[key], M=M)
        # cypresses / shrubs drawn on the elevation
        for n_, (kind, u0, u1, v0, v1) in enumerate(fc.blobs):
            ya, yb = sorted((fc.y_of(u0), fc.y_of(u1))); yc = (ya + yb) / 2
            ztop, zbot = fc.z_of(v0), fc.z_of(v1)
            key = 'G'
            for k, (b0, b1) in BANDS.items():
                if b0 - 0.3 <= zbot < b1: key = k
            line = fc.line if not (side == 'rear' and key == 'G') else [(19.87, -0.25), (19.87, 15.62)]
            xl = float(np.interp(yc, [p[1] for p in line], [p[0] for p in line]))
            if kind == 'cypress':
                rad = max(0.22, (yb - ya) * 0.42); xc = xl + fc.out * (0.34 + rad * 0.5)
                zp = zbot - 0.50
                mb = S.MB(); mb.cyl(xc, yc, 0.27, zp, zp + 0.52, M['pot'], n=24); mb.cyl(xc, yc, 0.24, zp + 0.48, zp + 0.49, M['lawn'], n=24)
                mb.obj('cypot_%s_%d' % (side, n_), colls[key], roots[key])
                make_cypress('cypress_%s_%d' % (side, n_), colls[key], xc, yc, zp + 0.45, ztop, rad, n_, roots[key], M)
            else:
                xc = xl + fc.out * 0.25; n = max(1, int((yb - ya) / 0.5)); blobs = []
                mb = S.MB(); mb.box(min(xl, xc + fc.out * 0.25), ya, max(xl, xc + fc.out * 0.25), yb, zbot - 0.35, zbot + 0.05, M['fplanter'])
                mb.obj('ledge_%s_%d' % (side, n_), colls[key], roots[key])
                for t in range(n):
                    yy = ya + (t + 0.5) * (yb - ya) / n
                    blobs.append((xc, yy, (zbot + ztop) / 2, 0.25, 0.32, max(0.2, (ztop - zbot) / 2)))
                make_shrubs('eshrub_%s_%d' % (side, n_), colls[key], blobs, 2200, flowers=0.06, seed=n_, parent=roots[key], M=M)
def materials_relief(M): return M

# ================================================================= cars
CAR_ST = [(-2.28, 0.36, 0.70, 0.78, 0.84, 0.70), (-2.12, 0.30, 0.86, 0.95, 0.88, 0.76), (-1.55, 0.30, 0.90, 0.99, 0.90, 0.78),
          (-0.92, 0.30, 0.92, 1.42, 0.90, 0.64), (0.30, 0.30, 0.92, 1.45, 0.90, 0.64), (0.98, 0.30, 0.90, 0.99, 0.90, 0.79),
          (1.90, 0.30, 0.80, 0.87, 0.88, 0.76), (2.26, 0.36, 0.62, 0.72, 0.82, 0.66)]
def car_mesh(mb, M, cx, cy, z, heading, mcol, L=4.45, W=1.80):
    """lofted sedan body (8 stations x 6-point sections), glasshouse, wheels, lights"""
    ca, sa = math.cos(heading), math.sin(heading); k = L / 4.55; kw = W / 1.80
    T = lambda a, b, h: (cx + a * k * ca - b * kw * sa, cy + a * k * sa + b * kw * ca, z + h)
    secs = [[T(a, -hw, zb), T(a, -hw, zbl), T(a, -hwt, zt), T(a, hwt, zt), T(a, hw, zbl), T(a, hw, zb)] for a, zb, zbl, zt, hw, hwt in CAR_ST]
    for i in range(len(CAR_ST) - 1):
        cab = CAR_ST[i][3] - CAR_ST[i][2] > 0.2 or CAR_ST[i + 1][3] - CAR_ST[i + 1][2] > 0.2
        roof = CAR_ST[i][3] > 1.3 and CAR_ST[i + 1][3] > 1.3
        for e in range(6):
            a0, a1 = secs[i][e], secs[i][(e + 1) % 6]; b0, b1 = secs[i + 1][e], secs[i + 1][(e + 1) % 6]
            m = mcol
            if e in (1, 3) and cab: m = M['cglass']
            if e == 2 and cab and not roof: m = M['cglass']
            if e == 5: m = M['tyre']
            mb.face([a0, b0, b1, a1], m)
    mb.face(secs[0], mcol); mb.face(secs[-1][::-1], mcol)
    for a in (-1.40, 1.42):
        for b in (-0.80, 0.80):
            n = 20; r = 0.33
            r0 = [T(a + r / k * math.cos(2 * math.pi * q / n), b - 0.11, 0.33 + r * math.sin(2 * math.pi * q / n)) for q in range(n)]
            r1 = [T(a + r / k * math.cos(2 * math.pi * q / n), b + 0.11, 0.33 + r * math.sin(2 * math.pi * q / n)) for q in range(n)]
            for q in range(n): mb.face([r0[q], r0[(q + 1) % n], r1[(q + 1) % n], r1[q]], M['tyre'])
            outer = r1 if b > 0 else r0; mb.face(outer, M['tyre'])
            rim = [T(a + 0.21 / k * math.cos(2 * math.pi * q / n), b + (0.113 if b > 0 else -0.113), 0.33 + 0.21 * math.sin(2 * math.pi * q / n)) for q in range(n)]
            mb.face(rim, M['rim'])
    for b in (-0.62, 0.62):
        mb.face([T(2.265, b - 0.17, 0.60), T(2.265, b + 0.17, 0.60), T(2.21, b + 0.15, 0.71), T(2.21, b - 0.15, 0.71)], M['headlight'])
        mb.face([T(-2.29, b + 0.19, 0.66), T(-2.29, b - 0.19, 0.66), T(-2.25, b - 0.17, 0.76), T(-2.25, b + 0.17, 0.76)], M['taillight'])
import bmesh
def weld(ob, smooth=True):
    if ob is None: return
    bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.002); bm.to_mesh(ob.data); bm.free()
    if smooth:
        for p in ob.data.polygons: p.use_smooth = True
        try: ob.data.set_sharp_from_angle(angle=math.radians(32))
        except Exception: pass
def build_cars(M, roots, colls):
    for key, lst in CARS.items():
        mb = S.MB()
        for (x0, y0, x1, y1, z, mcol) in lst:
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; hd = 0.0 if (x1 - x0) > (y1 - y0) else math.pi / 2
            car_mesh(mb, M, cx, cy, z, hd + (math.pi if rnd.random() < 0.5 else 0), M['car%d' % rnd.randrange(6)])
        ob = mb.obj('cars_' + key, colls[key], roots[key]); weld(ob)
        if ob:
            bv = ob.modifiers.new('bev', 'BEVEL'); bv.width = 0.06; bv.segments = 3; bv.limit_method = 'ANGLE'; bv.angle_limit = math.radians(20)
            ob.modifiers.new('ws', 'WEIGHTED_NORMAL')

# ================================================================= vegetation from recorded plants
def build_vegetation(M, roots, colls):
    for key, items in REC.items():
        blobs = []; beds = []
        for it in items:
            if it[0] == 'shrub':
                _, x, y, z, r, h = it; blobs.append((x, y, z, r, r, h * 0.55))
            elif it[0] == 'tree':
                _, x, y, z, r = it; make_tree('rtree_%s_%d' % (key, len(blobs)), colls[key], M, x, y, z, 4.2 * r, 1.6 * r, 16000, 3, roots[key])
            elif it[0] == 'bed':
                _, p, z = it; x0, y0, x1, y1 = S.bbox(p['ext'])
                # cushion of shrubs/flowers following the bed (blobs on a grid inside polygon)
                step = 0.42; yy = y0 + step / 2
                while yy < y1:
                    xx = x0 + step / 2
                    while xx < x1:
                        if S.inside(xx, yy, p): beds.append((xx + rnd.uniform(-0.06, 0.06), yy + rnd.uniform(-0.06, 0.06), z + 0.10, 0.24, 0.24, 0.16 + rnd.uniform(0, 0.12)))
                        xx += step
                    yy += step
        make_shrubs('shrubs_' + key, colls[key], blobs, 2000, seed=7, parent=roots[key], M=M)
        make_shrubs('beds_' + key, colls[key], beds, 1900, flowers=0.22, seed=9, parent=roots[key], M=M)
    g = D['green']['R']
    make_grass('lawn_R', colls['R'], g['garden'], LEV['R'] + 0.301, M, 5, roots['R'])

# ================================================================= floor finishes / parking lines
_STALLS_UNUSED = [(2.12, 0.10, 4.62, 5.11), (-2.88, 5.02, 2.12, 7.52), (-2.89, 7.52, 2.11, 10.02), (-2.68, 10.02, 2.32, 12.52),
          (-2.40, 12.52, 2.60, 15.02), (19.55, 5.10, 24.55, 7.43), (19.55, 2.76, 24.55, 5.10), (19.55, 0.43, 24.55, 2.76)]
def finishes(M, roots, colls):
    for key in ('F1', 'F2', 'F3', 'F4'):
        pn = {'F1': '3', 'F2': '4', 'F3': '5', 'F4': '6'}[key]; z = LEV[key]
        mb = S.MB()
        for pts, kind in D['rooms'][pn]:
            m = {'pub': M['parquet'], 'wc': M['wctile']}.get(kind, M['vinyl'] if kind in ('med', 'beau', 'cons', 'surg', 'img', 'sup') else None)
            if m is None: continue
            mb.prism([tuple(q) for q in pts], [], z + 0.002, z + 0.006, m, mbot=False)
        mb.obj('finish_' + key, colls[key], roots[key])
    for key in ('B2', 'B3', 'B4', 'B1'):
        z = LEV[key]; mb = S.MB()
        for (x0, y0, x1, y1, zc, _) in CARS.get(key, []):
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            if (x1 - x0) > (y1 - y0):
                for yy in (cy - 1.25, cy + 1.25): mb.box(cx - 2.6, yy - 0.05, cx + 2.6, yy + 0.05, z + 0.001, z + 0.004, M['line'])
            else:
                for xx in (cx - 1.25, cx + 1.25): mb.box(xx - 0.05, cy - 2.6, xx + 0.05, cy + 2.6, z + 0.001, z + 0.004, M['line'])
        mb.obj('lines_' + key, colls[key], roots[key])

# ================================================================= street context
def oface(mb, pts, m, want):
    a, b, c = Vector(pts[0]), Vector(pts[1]), Vector(pts[2])
    if (b - a).cross(c - a).dot(Vector(want)) < 0: pts = list(pts)[::-1]
    mb.face(list(pts), m)
def window_wall(mb, M, x, y0, y1, z0, z1, floors, mwall, out=-1.0, seed=0, shop=True):
    """street facade at plane x (facing out), with recessed windows, frames, glass, curtains/interiors, balconies."""
    r = random.Random(seed); W = y1 - y0
    rows = []
    zb = z0
    if shop:
        rows.append((z0 + 0.35, z0 + 3.3, 'shop')); zb = z0 + 4.0
    fh = 3.25
    while zb + fh <= z1 - 0.6:
        rows.append((zb + 0.95, zb + 2.55, 'win')); zb += fh
    nwin = max(2, int(W / 3.1)); pitch = W / nwin
    # wall pieces: build as full face then windows in front? -> build pieces around openings
    holes = []
    for (za, zb_, kind) in rows:
        for k in range(nwin if kind == 'win' else max(1, nwin // 2)):
            if kind == 'win':
                ya = y0 + k * pitch + pitch * 0.22; yb = y0 + (k + 1) * pitch - pitch * 0.22
            else:
                pw = W / max(1, nwin // 2); ya = y0 + k * pw + 0.5; yb = y0 + (k + 1) * pw - 0.5
            holes.append((ya, yb, za, zb_, kind))
    # wall as grid pieces
    zs = sorted({z0, z1} | {h[2] for h in holes} | {h[3] for h in holes})
    for za, zb_ in zip(zs, zs[1:]):
        band = [h for h in holes if h[2] <= za and h[3] >= zb_]
        ys = [y0] + sorted([v for h in band for v in (h[0], h[1])]) + [y1]
        for k in range(0, len(ys) - 1, 2):
            if ys[k + 1] - ys[k] > 1e-4:
                pts = [(x, ys[k], za), (x, ys[k + 1], za), (x, ys[k + 1], zb_), (x, ys[k], zb_)]
                oface(mb, pts, mwall, (out, 0, 0))
    dep = 0.22
    for (ya, yb, za, zb_, kind) in holes:
        xi = x - out * dep
        for pts, wn in ((((x, ya, za), (xi, ya, za), (xi, ya, zb_), (x, ya, zb_)), (0, 1, 0)), (((xi, yb, za), (x, yb, za), (x, yb, zb_), (xi, yb, zb_)), (0, -1, 0)),
                        (((x, ya, za), (x, yb, za), (xi, yb, za), (xi, ya, za)), (0, 0, 1)), (((xi, ya, zb_), (xi, yb, zb_), (x, yb, zb_), (x, ya, zb_)), (0, 0, -1))):
            oface(mb, pts, mwall, wn)
        # frame + mullion
        f = 0.05
        for (a0, a1, b0, b1) in ((ya, yb, za, za + f), (ya, yb, zb_ - f, zb_), (ya, ya + f, za, zb_), (yb - f, yb, za, zb_), ((ya + yb) / 2 - f / 2, (ya + yb) / 2 + f / 2, za, zb_)):
            mb.box(min(xi, xi + out * 0.04), a0, max(xi, xi + out * 0.04), a1, b0, b1, M['frame'])
        gp = [(xi + out * 0.02, ya, za), (xi + out * 0.02, yb, za), (xi + out * 0.02, yb, zb_), (xi + out * 0.02, ya, zb_)]
        oface(mb, gp, M['fglass'], (out, 0, 0))
        # what is behind: curtain or dim interior
        back = xi - out * (0.12 if r.random() < 0.55 else 2.5)
        bm = M['curtain'] if abs(back - xi) < 0.5 else M['interior']
        bp = [(back, ya - 0.3, za - 0.3), (back, yb + 0.3, za - 0.3), (back, yb + 0.3, zb_ + 0.3), (back, ya - 0.3, zb_ + 0.3)]
        oface(mb, bp, bm, (out, 0, 0))
        if kind == 'win' and r.random() < 0.35:   # balcony
            mb.box(min(x, x + out * 1.1), ya - 0.4, max(x, x + out * 1.1), yb + 0.4, za - 0.95, za - 0.8, M['curb'])
            mb.box(min(x + out * 1.05, x + out * 1.1), ya - 0.4, max(x + out * 1.05, x + out * 1.1), yb + 0.4, za - 0.8, za + 0.2, M['fglass'])
            mb.box(min(x + out * 1.03, x + out * 1.12), ya - 0.4, max(x + out * 1.03, x + out * 1.12), yb + 0.4, za + 0.2, za + 0.25, M['steel'])
    # parapet + rooftop clutter
def street_context(M):
    coll = link_coll("CONTEXT")
    mb = S.MB()
    mb.box(-6.0, -80, -1.1, 95, -0.30, 0.0, M['walk']); mb.box(-28.0, -80, -6.0, 95, -0.35, -0.15, M['asphalt'])
    mb.box(-34.0, -80, -28.0, 95, -0.30, 0.0, M['walk'])
    for xx in (-6.15, -28.0): mb.box(xx, -80, xx + 0.15, 95, -0.30, 0.0, M['curb'])
    y = -80.0
    while y < 95:
        mb.box(-17.06, y, -16.94, y + 3.0, -0.149, -0.145, M['line']); y += 9.0
    for xx in (-6.6, -27.4): mb.box(xx - 0.06, -80, xx + 0.06, 95, -0.149, -0.145, M['line'])
    mb.box(-1.1, -80, 26.0, -0.30, -0.3, 0.0, M['walk']); mb.box(-1.1, 15.75, 26.0, 95, -0.3, 0.0, M['walk'])
    mb.box(26.0, -80, 40, 95, -2.2, -1.80, M['asphalt']); mb.box(19.85, -0.3, 26.0, 15.75, -2.2, -1.82, M['walk'])
    mb.obj("context_ground", coll); mb = S.MB()
    # neighbours along the street (x = -1.0 face) and across (x = -34 face)
    nb = [(-14.0, -0.32, 14.5, 0), (15.77, 28.0, 17.5, 1), (-30.0, -14.5, 12.0, 2), (28.5, 44.0, 15.0, 3), (-55.0, -30.5, 18.5, 4), (44.5, 70.0, 11.0, 0)]
    for k, (y0, y1, hgt, c) in enumerate(nb):
        mw = M['nbr%d' % c]
        mb.box(1.9, y0, 25.5, y1, 0.0, hgt, mw); mb.box(-1.0, y0, 1.9, y0 + 0.25, 0.0, hgt, mw); mb.box(-1.0, y1 - 0.25, 1.9, y1, 0.0, hgt, mw)
        mb.box(-1.0, y0, 1.9, y1, hgt - 0.3, hgt, mw)
        window_wall(mb, M, -1.0, y0 + 0.4, y1 - 0.4, 0.0, hgt, 0, mw, -1.0, k, True)
        mb.box(-1.05, y0, 25.5, y1, hgt, hgt + 0.9, mw)
        mb.box(-1.12, y0, -0.98, y1, hgt + 0.9, hgt + 1.0, M['curb'])
        for t in range(2):   # rooftop tanks / AC
            ty = y0 + (t + 1) * (y1 - y0) / 3; mb.cyl(6 + 5 * t, ty, 0.6, hgt, hgt + 1.6, M['equip'], n=18); mb.box(3, ty - 0.5, 4, ty + 0.5, hgt, hgt + 0.9, M['equip'])
    across = [(-80, -48, 14.0, 1), (-48, -22, 19.0, 3), (-22, -2, 22.0, 0), (-2, 18, 16.0, 2), (18, 40, 21.0, 4), (40, 62, 13.0, 1), (62, 95, 17.0, 3)]
    for k, (y0, y1, hgt, c) in enumerate(across):
        mw = M['nbr%d' % c]
        mb.box(-70, y0, -36.9, y1, 0.0, hgt, mw); mb.box(-36.9, y0, -34.0, y0 + 0.25, 0.0, hgt, mw); mb.box(-36.9, y1 - 0.25, -34.0, y1, 0.0, hgt, mw)
        mb.box(-36.9, y0, -34.0, y1, hgt - 0.3, hgt, mw)
        window_wall(mb, M, -34.0, y0 + 0.3, y1 - 0.3, 0.0, hgt, 0, mw, 1.0, 40 + k, True)
        mb.box(-34.1, y0, -33.9, y1, hgt, hgt + 1.0, mw)
    # street lights
    for yy in (-30, -6, 18, 42, 66):
        tube(mb, (-5.6, yy, 0), (-5.6, yy, 8.0), 0.09, 0.06, M['steel'], 10); tube(mb, (-5.6, yy, 8.0), (-7.4, yy, 8.4), 0.05, 0.04, M['steel'], 8)
        mb.box(-8.1, yy - 0.2, -7.2, yy + 0.2, 8.25, 8.45, M['steel']); mb.box(-8.05, yy - 0.16, -7.25, yy + 0.16, 8.24, 8.25, M['light'])
    for yy in (-18, 30, 54):
        tube(mb, (-28.5, yy, 0), (-28.5, yy, 8.0), 0.09, 0.06, M['steel'], 10); tube(mb, (-28.5, yy, 8.0), (-26.7, yy, 8.4), 0.05, 0.04, M['steel'], 8)
        mb.box(-26.9, yy - 0.2, -26.0, yy + 0.2, 8.25, 8.45, M['steel'])
    mb.obj("context_nbr", coll)
    # street trees (plane trees) on both sidewalks + tree pits
    trees = link_coll("TREES", coll); mb = S.MB()
    k = 0
    for yy in (-26, -17, -8.5, 24.5, 33, 42, 51):
        mb.box(-4.6, yy - 0.6, -3.4, yy + 0.6, -0.31, -0.02, M['lawn'])
        make_tree('stree_%d' % k, trees, M, -4.0, yy + rnd.uniform(-0.5, 0.5), -0.05, rnd.uniform(8.5, 10.5), rnd.uniform(2.6, 3.2), 30000, 100 + k); k += 1
    for yy in (-30, -20, -10, 0, 10, 20, 30, 40, 50):
        make_tree('stree_%d' % k, trees, M, -30.8, yy + rnd.uniform(-1, 1), 0.0, rnd.uniform(8, 11), rnd.uniform(2.6, 3.4), 26000, 100 + k); k += 1
    mb.obj("treepits", coll)
    # parked cars along the curbs
    mb = S.MB()
    for yy in (-24, -19, -3.5, 22, 27.5, 36):
        car_mesh(mb, M, -7.25, yy, -0.15, math.pi / 2 if rnd.random() < 0.5 else -math.pi / 2, M['car%d' % rnd.randrange(6)])
    for yy in (-28, -14, -8.5, 4, 9.5, 21, 34, 46):
        car_mesh(mb, M, -26.75, yy, -0.15, math.pi / 2, M['car%d' % rnd.randrange(6)])
    ob = mb.obj("cars_street", coll); weld(ob)
    bv = ob.modifiers.new('bev', 'BEVEL'); bv.width = 0.06; bv.segments = 3; bv.limit_method = 'ANGLE'; bv.angle_limit = math.radians(20)
    # moving cars (separate objects, animated by the film script)
    movers = []
    for k, (xx, col) in enumerate(((-12.5, 0), (-21.5, 3), (-11.0, 5))):
        mb = S.MB(); car_mesh(mb, M, 0, 0, 0, 0, M['car%d' % col]); ob = mb.obj('mover_%d' % k, coll); weld(ob)
        bv = ob.modifiers.new('bev', 'BEVEL'); bv.width = 0.06; bv.segments = 3; bv.limit_method = 'ANGLE'; bv.angle_limit = math.radians(20)
        ob.location = (xx, 0, -0.15); movers.append(ob)
    return coll, movers

# ================================================================= world / sky
def city(M):
    coll = link_coll("CITY")
    m, nt, b, out = new_mat('r_city')
    im = N(nt, 'ShaderNodeTexImage'); im.image = bpy.data.images.load(R3D + '/real/data/citytile.png'); im.projection = 'BOX'; im.projection_blend = 0.05
    L(nt, coord(nt, 'Object', (0.25, 0.25, 1 / 3.4)), im.inputs['Vector'])
    oi = N(nt, 'ShaderNodeObjectInfo'); tint = ramp(nt, oi.outputs['Random'], [(0.0, (0.78, 0.74, 0.68)), (0.5, (1.0, 0.97, 0.92)), (1.0, (0.86, 0.86, 0.86))])
    mm = N(nt, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); mm.inputs[0].default_value = 1.0
    L(nt, im.outputs['Color'], mm.inputs[6]); L(nt, tint, mm.inputs[7]); L(nt, mm.outputs[2], b.inputs['Base Color']); setin(b, 'Roughness', 0.7)
    roof = pbr('r_cityroof', (0.42, 0.40, 0.38), 0.9, var=0.15, vscale=0.05)
    gnd = pbr('r_cityground', (0.33, 0.31, 0.29), 0.95, var=0.2, vscale=0.02)
    mb = S.MB(); mb.box(-3000, -3000, 3000, 3000, -0.60, -0.36, gnd)
    mb.box(-28.0, 95, -6.0, 900, -0.35, -0.15, M['asphalt']); mb.box(-28.0, -900, -6.0, -80, -0.35, -0.15, M['asphalt'])
    for y0, y1 in ((95, 900), (-900, -80)):
        mb.box(-34.0, y0, -28.0, y1, -0.30, 0.0, M['walk']); mb.box(-6.0, y0, -1.1, y1, -0.30, 0.0, M['walk'])
    mb.obj('city_ground', coll)
    r = random.Random(5); mb = S.MB(); n = 0
    for gx in range(-700, 700, 32):
        for gy in range(-700, 700, 30):
            x0, y0 = gx + r.uniform(0, 3), gy + r.uniform(0, 3); x1, y1 = x0 + r.uniform(20, 27), y0 + r.uniform(18, 25)
            if x1 > -36 and x0 < 30 and y1 > -82 and y0 < 97: continue
            if x1 > -36 and x0 < 2: continue                      # keep the main street corridor open
            h = r.choice((7.0, 10.5, 10.5, 14.0, 14.0, 17.5, 21.0, 24.5)) * (1.0 if abs(gx) + abs(gy) > 150 else 0.85)
            mb.box(x0, y0, x1, y1, -0.4, h, m, roof); n += 1
    mb.obj('city_blocks', coll)
    for yy in list(range(100, 700, 34)) + list(range(-700, -85, 34)):
        x = -1.6 if yy > 0 else -1.6
        h = r.choice((10.5, 14.0, 17.5, 21.0))
        mb2 = S.MB(); mb2.box(-1.0, yy, 24.0, yy + 32, -0.3, h, m, roof); mb2.box(-62.0, yy, -34.0, yy + 32, -0.3, h * r.uniform(0.8, 1.2), m, roof)
        mb2.obj('city_row_%d' % yy, coll)
    return coll
def sky(elev=34.0, rot=-120.0, strength=0.22):
    w = bpy.data.worlds.new("SKY"); bpy.context.scene.world = w; w.use_nodes = True
    nt = w.node_tree; bg = nt.nodes.get('Background')
    sk = nt.nodes.new('ShaderNodeTexSky')
    for t in ('MULTIPLE_SCATTERING', 'NISHITA'):
        try: sk.sky_type = t; break
        except Exception: pass
    sk.sun_disc = True; sk.sun_elevation = math.radians(elev); sk.sun_rotation = math.radians(rot)
    try: sk.sun_intensity = 1.0; sk.sun_size = math.radians(0.8); sk.air_density = 1.0; sk.aerosol_density = 1.6; sk.ozone_density = 1.0
    except Exception: pass
    nt.links.new(sk.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = strength
    return w

def build_all(context=True):
    sc = S.reset()
    sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3; sc.cycles.transparent_max_bounces = 32
    try: sc.view_settings.look = 'AgX - Medium High Contrast'
    except Exception: pass
    for side in ('front', 'rear'): FAC[side] = Facade(side)
    M = materials(); PLANT_SPH.append(M['plant'])
    S.plant = p_plant; S.tree = p_tree; S.flowers = p_flowers; S.car = p_car; S.MB.sphere = p_sphere
    leaf_objects(M)
    roots, colls = S.build(M)
    S.MB.sphere = _sphere
    for o in list(bpy.data.objects):     # the flat facade ribbons are replaced by relief geometry
        if o.name.startswith('facade_'): bpy.data.objects.remove(o, do_unlink=True)
    facades(M, roots, colls)
    build_cars(M, roots, colls); build_vegetation(M, roots, colls); finishes(M, roots, colls)
    for o in bpy.data.objects:
        if o.name.startswith('furn_'):
            bv = o.modifiers.new('bev', 'BEVEL'); bv.width = 0.008; bv.segments = 2; bv.limit_method = 'ANGLE'
    ctx = movers = None
    if context: ctx, movers = street_context(M); city(M)
    studio = S.backdrop(M)
    sky()
    cam = S.camera(30)
    return sc, M, roots, colls, ctx, movers, studio, cam

def render_setup(sc, w=1280, h=720, spp=12, exposure=-1.0):
    sc.render.resolution_x, sc.render.resolution_y = w, h; sc.render.resolution_percentage = 100
    c = sc.cycles; c.device = 'CPU'; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.04
    c.use_denoising = True
    try: c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.denoising_prefilter = 'ACCURATE'
    except Exception: pass
    c.max_bounces = 4; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transmission_bounces = 3; c.transparent_max_bounces = 8
    c.caustics_reflective = False; c.caustics_refractive = False; c.sample_clamp_indirect = 6.0
    try: c.use_fast_gi = True; c.fast_gi_method = 'REPLACE'; c.ao_bounces_render = 1
    except Exception: pass
    sc.render.use_persistent_data = True
    sc.view_settings.exposure = exposure
