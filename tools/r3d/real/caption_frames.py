import os
R = "/tmp/claude-0/s/453254569960/scratchpad/r3d"
src = open(R + "/real/assemble_real.py").read(); src = src[:src.index("\nsegs = []")]
G = {}; exec(src, G); H = G['G']
from PIL import Image, ImageEnhance
OUTD = "/home/user/Ali/renders/realistic"; os.makedirs(OUTD, exist_ok=True)
PICK = [("ext_1_street", "A_street", 148), ("ext_2_facade", "B_crane", 30), ("ext_3_roof_garden", "C_roof", 40), ("ext_4_aerial", "E_orbit", 80)] + \
       [("floor_%02d_%s" % (i + 1, k), "D_" + k, 30) for i, k in enumerate(H['KEYS'])]
for out, shot, i in PICK:
    im = Image.open("%s/real/frames/%s/%04d.png" % (R, shot, i)).convert("RGB").resize((1920, 1080), Image.LANCZOS)
    im = ImageEnhance.Contrast(im).enhance(1.04); im = ImageEnhance.Color(im).enhance(1.06).convert("RGBA")
    ov = H['ov_floor'](shot[2:]) if shot.startswith("D_") else H['ov_ext'](*G['EXT'][shot])
    im.alpha_composite(ov); im.convert("RGB").save(OUTD + "/" + out + ".jpg", quality=90); print(out)
