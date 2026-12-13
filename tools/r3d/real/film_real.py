"""Photoreal film: camera shots rendered frame by frame (resumable), Cycles CPU."""
import sys, os, time, math, bpy
R = "/tmp/claude-0/s/453254569960/scratchpad/r3d"
sys.path.insert(0, R + "/real"); sys.path.insert(0, R)
import scene_real as SR, scene as S
from mathutils import Vector
FPS = 25; OUTF = R + "/real/frames"
RES = (1280, 720); SPP = 8
sc, M, roots, colls, ctx, movers, studio, cam = SR.build_all()
SR.render_setup(sc, RES[0], RES[1], SPP, -1.25)
OB = bpy.data.objects
CTX_NAMES = [o.name for o in ctx.all_objects]
def ease(t): return t * t * (3 - 2 * t)
def lerp(a, b, t): return tuple(x + (y - x) * t for x, y in zip(a, b))
def vis(cut=None, nbr=True, ctx_on=True):
    i = S.ORDER.index(cut) if cut else len(S.ORDER) - 1
    for k, c in colls.items(): c.hide_render = S.ORDER.index(k) > i
    for o in OB:
        n = o.name
        for pre in ('walls_', 'glass_'):
            if n.startswith(pre) and not n.startswith(pre + 'cut_'): o.hide_render = (n[len(pre):] == cut)
        for pre in ('walls_cut_', 'glass_cut_'):
            if n.startswith(pre): o.hide_render = (n[len(pre):] != cut)
        if cut and n.startswith(('facade_', 'fshrub_', 'eshrub_', 'cypress_', 'cypot_', 'ledge_')):
            o.hide_render = (o.users_collection[0] is colls[cut])
        elif n.startswith(('facade_', 'fshrub_', 'eshrub_', 'cypress_', 'cypot_', 'ledge_')): o.hide_render = False
        if n == 'caferoof_R': o.hide_render = (cut == 'R')
    for n in CTX_NAMES: OB[n].hide_render = not ctx_on
    if ctx_on: OB['context_nbr'].hide_render = not nbr
    for c in ctx.children_recursive: c.hide_render = not (ctx_on and nbr)
    studio.hide_render = ctx_on
    for o in OB:
        if o.name.startswith('city_'): o.hide_render = not ctx_on
def movers_at(sec):
    for ob, (x, y0, v, hd) in zip(movers, ((-12.5, -60, 9.0, 1), (-21.5, 60, -8.0, -1), (-9.6, -95, 7.0, 1))):
        ob.location = (x, y0 + v * sec, -0.15); ob.rotation_euler = (0, 0, math.pi / 2 * hd)
# ---------------------------------------------------------------- shots: (name, seconds, setup, cam(t) -> pos, tgt, lens)
def sh_street(t):
    e = ease(t); return lerp((-22.5, -30.0, 1.65), (-16.0, -12.0, 1.75), e), lerp((-2.0, 2.0, 7.0), (-1.0, 7.5, 10.5), e), 24
def sh_crane(t):
    e = ease(t); return lerp((-13.0, 1.5, 1.8), (-12.0, 4.0, 25.5), e), lerp((-1.0, 7.5, 5.0), (-1.0, 7.5, 22.5), e), 26
def sh_roof(t):
    e = ease(t); return lerp((-9.0, -6.0, 31.0), (4.0, -9.0, 32.0), e), lerp((7.0, 8.0, 23.5), (11.0, 8.5, 23.2), e), 24
def sh_orbit(t):
    a = math.radians(-160 + 95 * ease(t)); r = 46.0
    return (9.0 + r * math.cos(a), 7.5 + r * math.sin(a), 34.0 - 6 * t), (9.0, 7.5, 11.0), 30
LEV = SR.LEV
def sh_cut(key):
    base = key.startswith('B'); tz = LEV[key] + (0.3 if key != 'R' else 0.8); cx = 10.0 if base else 9.8
    def f(t):
        e = ease(t); a = math.radians(-139 + 22 * e); d = 1.0 - 0.08 * e
        return (cx + 22.7 * d * math.cos(a), 7.7 + 22.7 * d * math.sin(a), tz + 26 * d), (cx, 7.4 if base else 7.7, tz), (22 if base else 30)
    return f
SHOTS = [("A_street", 6.0, lambda: vis(), sh_street), ("B_crane", 5.0, lambda: vis(), sh_crane), ("C_roof", 4.5, lambda: vis(), sh_roof)]
for k in S.ORDER: SHOTS.append(("D_" + k, 2.2, (lambda k=k: vis(cut=k, nbr=False, ctx_on=not k.startswith('B'))), sh_cut(k)))
SHOTS.append(("E_orbit", 5.5, lambda: vis(), sh_orbit))
SHOT = {s[0]: s for s in SHOTS}
T0 = {}; acc = 0.0
for s in SHOTS: T0[s[0]] = acc; acc += s[1]
def frame(name, i, path):
    _, secs, setup, f = SHOT[name]; n = int(round(secs * FPS)); t = i / max(1, n - 1)
    pos, tgt, lens = f(t); cam.data.lens = lens; S.look(cam, pos, tgt); movers_at(T0[name] + i / FPS)
    sc.render.filepath = path; t0 = time.time(); bpy.ops.render.render(write_still=True)
    print("frame", name, i, round(time.time() - t0, 1), "s", flush=True)
if __name__ == "__main__":
    mode = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else 'render'
    args = sys.argv[sys.argv.index('--') + 2:] if '--' in sys.argv else []
    if mode == 'still':        # -- still name t name t ...
        for name, t in zip(args[::2], args[1::2]):
            SHOT[name][2](); n = int(round(SHOT[name][1] * FPS)); frame(name, int(float(t) * (n - 1)), R + "/real/test/still_%s_%s.png" % (name, t))
    else:                      # -- render [stride] [shots...]: evens first, then odds
        stride = int(args[0]) if args else 2; names = args[1:] or [s[0] for s in SHOTS]
        for phase in range(stride):
            for name in names:
                n = int(round(SHOT[name][1] * FPS)); d = OUTF + "/" + name; os.makedirs(d, exist_ok=True)
                todo = [i for i in range(phase, n, stride) if not os.path.exists("%s/%04d.png" % (d, i))]
                if not todo: continue
                SHOT[name][2]()
                for i in todo: frame(name, i, "%s/%04d.png" % (d, i))
