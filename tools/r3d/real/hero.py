"""High-resolution exterior stills for the sales album cover and architecture page (same cameras as the film)."""
import sys; sys.argv = [sys.argv[0]]
sys.path.insert(0, "/tmp/claude-0/s/453254569960/scratchpad/r3d/real")
import film_real as F
F.sc.render.resolution_x, F.sc.render.resolution_y = 2560, 1440; F.sc.cycles.samples = 28
for name, i in (("A_street", 148), ("B_crane", 30)):
    F.SHOT[name][2](); F.frame(name, i, F.R + "/real/hero_%s.png" % name)
