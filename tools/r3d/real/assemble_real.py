"""Assemble the photoreal film: per-shot clips (minterpolate if only every 2nd frame exists), captions, cards, cross-fades."""
import os, sys, subprocess, shutil, json
R = "/tmp/claude-0/s/453254569960/scratchpad/r3d"
src = open(R + "/film.py").read()
head = src[:src.index("# ------------------------------------------------------------------ frames")]
tail = src[src.index("def encode("):src.index("segs = []")]
head = head.replace("معرفی سه‌بعدی طبقات – از پایین به بالا", "فیلم معرفی رئال – نما، بام و طبقات")
head = head.replace("3D FLOOR-BY-FLOOR TOUR - BASEMENT -4 TO ROOF GARDEN", "PHOTOREAL FILM - STREET, FACADE, ROOF GARDEN & FLOORS")
head = head.replace("ویرایش F", "ویرایش G").replace("REV F", "REV G")
head = head.replace('RD, OD = sys.argv[1], sys.argv[2]\nos.makedirs(OD, exist_ok=True); TMP = os.path.join(OD, "_seg"); os.makedirs(TMP, exist_ok=True)\n', '')
G = {}; exec(head + tail, G)
from PIL import Image
FR = R + "/real/frames"; TMP = R + "/real/tmp"; OUT = "/home/user/Ali/renders"
os.makedirs(TMP, exist_ok=True); os.makedirs(OUT, exist_ok=True)
sys.argv = [sys.argv[0]]
SECS = {"A_street": 6.0, "B_crane": 5.0, "C_roof": 4.5, "E_orbit": 5.5}
for k in G['KEYS']: SECS["D_" + k] = 2.2
EXT = {"A_street": ("نمای خیابان – ورودی داروخانه و فروشگاه", "STREET VIEW - MAIN FACADE"),
       "B_crane": ("نمای اصلی – فلاورباکس‌ها و درختان سرو", "MAIN FACADE - PLANTERS & CYPRESSES"),
       "C_roof": ("روف گاردن و کافه بام", "ROOF GARDEN + ROOF CAFE"),
       "E_orbit": ("نمای هوایی – ساختمان در بافت شهری", "AERIAL VIEW - BUILDING IN ITS CONTEXT")}
ORDER = ["A_street", "B_crane", "C_roof"] + ["D_" + k for k in G['KEYS']] + ["E_orbit"]
segs = []
def clip(name, ov):
    n = int(round(SECS[name] * 25)); have = [i for i in range(n) if os.path.exists("%s/%s/%04d.png" % (FR, name, i))]
    full = len(have) == n
    use = have if full else [i for i in range(0, n, 2) if i in have]
    d = TMP + "/seq_" + name; shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    for j, i in enumerate(use): os.symlink("%s/%s/%04d.png" % (FR, name, i), "%s/%04d.png" % (d, j))
    ovp = TMP + "/ov_" + name + ".png"; ov.save(ovp)
    rate = 25 if full else 12.5
    if not full: n = min(n, 2 * len(use) - 1)
    vf = "[0:v]" + ("" if full else "minterpolate=fps=25:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,") + \
         "scale=1920:1080:flags=lanczos,eq=contrast=1.04:saturation=1.06[b];[b][1:v]overlay=0:0,format=yuv420p[v]"
    path = TMP + "/" + name + ".mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(rate), "-i", d + "/%04d.png", "-i", ovp, "-filter_complex", vf, "-map", "[v]",
                    "-frames:v", str(n), "-r", "25", "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", path], check=True)
    segs.append((path, n / 25.0, 0.5)); print("clip", name, "full" if full else "interp(%d)" % len(use), flush=True)
def card_seg(name, img, n, fin, fout):
    path = TMP + "/" + name + ".mp4"; dur = G['encode'](path, G['fade'](G['still'](img, n), fin, fout, n)); segs.append((path, dur, 0.8))
card_seg("00_title", G['TITLE'], 100, 20, 0)
for name in ORDER:
    if not os.path.isdir(FR + "/" + name): continue
    ov = G['ov_floor'](name[2:]) if name.startswith("D_") else G['ov_ext'](*EXT[name])
    clip(name, ov)
card_seg("99_end", G['ENDC'], 100, 0, 25); segs[-2] = (segs[-2][0], segs[-2][1], 0.8)
args = ["ffmpeg", "-y", "-loglevel", "error"]
for p, _, _ in segs: args += ["-i", p]
fc = []; prev = "[0:v]"; acc = segs[0][1]
for i in range(1, len(segs)):
    tr = segs[i - 1][2]; off = acc - tr; out = f"[v{i}]" if i < len(segs) - 1 else "[vout]"
    fc.append(f"{prev}[{i}:v]xfade=transition=fade:duration={tr}:offset={off:.3f}{out}"); prev = out; acc = off + segs[i][1]
dst = OUT + "/Pardis_Faz2_Film_Realistic.mp4"
args += ["-filter_complex", ";".join(fc), "-map", "[vout]", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-movflags", "+faststart", dst]
subprocess.run(args, check=True); print("film", round(acc, 1), "s ->", dst, round(os.path.getsize(dst) / 1e6, 1), "MB")
