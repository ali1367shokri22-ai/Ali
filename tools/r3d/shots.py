"""Render stills: per-floor cutaways (bottom -> top), exterior views. usage: python3 shots.py OUTDIR W H SAMPLES [names...]"""
import sys, os, math, time
sys.path.insert(0, "/tmp/claude-0/s/453254569960/scratchpad/r3d")
import bpy
import scene as S
OUT, W, H, SPP = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); ONLY = sys.argv[5:]
os.makedirs(OUT, exist_ok=True)
sc = S.reset(); M = S.materials(); roots, colls = S.build(M); ctx = S.context(M); studio = S.backdrop(M)
S.world(0.9); sunob = S.sun(); cam = S.camera(32)
sc.render.resolution_x = W; sc.render.resolution_y = H; sc.cycles.samples = SPP
try: sc.cycles.adaptive_threshold = 0.03
except Exception: pass
sc.render.threads_mode = 'AUTO'
OBJ = {o.name: o for o in bpy.data.objects}
def setvis(upto, hide_fac=(), ctx_ground=True, nbr=False, studio_on=False, cut=None, roof_off=False):
    i = S.ORDER.index(upto)
    for k, c in colls.items(): c.hide_render = S.ORDER.index(k) > i
    for o in bpy.data.objects:
        if o.name.startswith('facade_'): o.hide_render = o.name[7:] in hide_fac
        for pre in ('walls_', 'glass_'):
            if o.name.startswith(pre): o.hide_render = (o.name[len(pre):] == cut)
        for pre in ('walls_cut_', 'glass_cut_'):
            if o.name.startswith(pre): o.hide_render = (o.name[len(pre):] != cut)
        if o.name == 'caferoof_R': o.hide_render = roof_off
    OBJ['context_ground'].hide_render = not ctx_ground; OBJ['context_nbr'].hide_render = not nbr
    OBJ['studio_floor'].hide_render = not studio_on
LEV = {p['key']: p['level'] for p in S.D['plans']}
def floor_shot(key, lens=33, dist=1.0):
    lev = LEV[key]; base = key.startswith('B')
    setvis(key, hide_fac=(key,), ctx_ground=not base, nbr=False, studio_on=base, cut=key, roof_off=(key == 'R'))
    cam.data.lens = lens if not base else lens - 3
    tz = lev + (0.3 if key != 'R' else 0.8)
    cx = 9.8 if not base else 10.0
    S.look(cam, (cx - 17 * dist, 7.4 - 15 * dist, tz + 26 * dist), (cx, 7.7, tz))
def render(name):
    if ONLY and name not in ONLY: return
    sc.render.filepath = f"{OUT}/{name}.png"; t = time.time()
    bpy.ops.render.render(write_still=True); print("rendered", name, round(time.time() - t, 1), "s", flush=True)
SHOTS = {}
for k in S.ORDER: SHOTS['floor_' + k] = (lambda k=k: floor_shot(k))
def ext_hero():
    setvis('R', hide_fac=(), ctx_ground=True, nbr=True); cam.data.lens = 20
    S.look(cam, (-27.0, -5.0, 2.2), (0.0, 7.0, 12.4))
SHOTS['ext_hero'] = ext_hero
def ext_aerial():
    setvis('R', hide_fac=(), ctx_ground=True, nbr=True); cam.data.lens = 30
    S.look(cam, (-24.0, -13.0, 40.0), (9.0, 7.5, 18.5))
SHOTS['ext_aerial'] = ext_aerial
def stack(key):   # whole building up to `key` (growth sequence), no context
    setvis(key, hide_fac=(), ctx_ground=False, nbr=False, studio_on=True); cam.data.lens = 24
    S.look(cam, (-40.0, -38.0, 18.0), (9.5, 7.5, 6.0))
for k in S.ORDER: SHOTS['stack_' + k] = (lambda k=k: stack(k))
for name, f in SHOTS.items():
    if ONLY and name not in ONLY: continue
    f(); render(name)
