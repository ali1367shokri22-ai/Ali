"""Classify the CAD elevation images into material classes (numpy only)."""
import numpy as np
from PIL import Image
STONE, DARK, GLASS, FRAME, PLANTER, GREEN, SIGN, CROSS, DOOR = range(9)
def boxsum(m, r):
    """count of True in (2r+1)^2 window"""
    c = np.pad(m.astype(np.int32), ((r + 1, r), (r + 1, r))).cumsum(0).cumsum(1)
    n = 2 * r + 1
    return c[n:, n:] - c[:-n, n:] - c[n:, :-n] + c[:-n, :-n]
def erode(m, r): return boxsum(m, r) == (2 * r + 1) ** 2
def dilate(m, r): return boxsum(m, r) > 0
def opening(m, r): return dilate(erode(m, r), r)
def closing(m, r): return erode(dilate(m, r), r)
def near(a, c, t=3): return (np.abs(a - np.array(c)).max(2) <= t)
def classify(path):
    a = np.asarray(Image.open(path).convert('RGB')).astype(int)
    R, G, B = a[..., 0], a[..., 1], a[..., 2]; lum = a.mean(2)
    cls = np.full(lum.shape, STONE, np.uint8)
    dk = (lum >= 50) & (lum < 125)
    dko = opening(dk, 3)
    cls[dko] = DARK
    glass = ((R > 226) & (R - B > 42)) | near(a, (155, 143, 121), 4)
    door = (np.abs(R - 152) < 22) & (B > R + 5) & (B - R < 25)
    green = (G > R + 12) & (G > B + 12)
    cross = green & (G > 140) & (R < 40)
    brown = (R - B > 28) & (lum < 120) & ~green
    planter = closing(near(a, (44, 44, 46), 3), 4)
    planter = opening(planter, 6)
    vd = lum < 50
    frame = opening(vd & ~planter, 2)          # thick dark lines survive, thin annotation lines vanish
    anno = ((vd & ~frame & ~planter) | (dk & ~dko)) & ~cross & ~brown
    cls[glass] = GLASS; cls[door] = DOOR; cls[frame] = FRAME; cls[planter] = PLANTER
    cls[brown] = SIGN; cls[green] = GREEN; cls[cross] = CROSS
    # thin annotation lines / circles and green shapes -> fill from horizontal neighbours
    fill = anno | (green & ~cross)
    col = a.copy()
    for y in np.nonzero(fill.any(1))[0]:
        row = fill[y]; idx = np.nonzero(~row)[0]
        if len(idx) == 0: continue
        j = np.searchsorted(idx, np.arange(len(row))).clip(1, len(idx) - 1)
        left, right = idx[j - 1], idx[j]
        x = np.arange(len(row)); pick = np.where(np.abs(x - left) <= np.abs(right - x), left, right)
        cls[y, row] = cls[y, pick[row]]; col[y, row] = col[y, pick[row]]
    return a, cls, col, green & ~cross
if __name__ == "__main__":
    import sys
    pal = np.array([(220, 205, 180), (70, 72, 76), (120, 170, 220), (10, 10, 10), (150, 60, 40), (40, 160, 40), (140, 90, 30), (0, 255, 0), (90, 120, 200)], np.uint8)
    for f in ('front', 'rear'):
        a, cls, col, gr = classify('/tmp/claude-0/s/453254569960/scratchpad/r3d/data/facade_%s.png' % f)
        im = Image.fromarray(pal[cls]); im.resize((im.width // 3, im.height // 3), Image.NEAREST).save('/tmp/claude-0/s/453254569960/scratchpad/r3d/test/cls_%s.png' % f)
        print(f, np.bincount(cls.ravel(), minlength=9))
