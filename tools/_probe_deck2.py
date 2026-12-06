"""细化：推子柄、LED 单段、旋钮位置"""
import numpy as np
from PIL import Image

im = Image.open(r"D:\DJPet\assets\dj_table.png").convert("RGB")
a = np.asarray(im).astype(np.float32)
H, W, _ = a.shape

def runs_of(counts, thr, base, off):
    out, s = [], None
    for i, v in enumerate(counts):
        if v > thr and s is None:
            s = i
        elif v <= thr and s is not None:
            out.append((s + base, i - 1 + base)); s = None
    if s is not None:
        out.append((s + base, len(counts) - 1 + base))
    return out

# --- 竖推子柄：白色像素每行计数 ---
for label, x0, x1 in (("FADER_L", 770, 900), ("FADER_R", 1040, 1180)):
    sub = a[380:620, x0:x1]
    white = (sub.min(axis=2) > 150)
    rows = white.sum(axis=1)
    seg = runs_of(rows, 25, 380, x0)
    print(label, "handle rows", seg, "norm y", [(round(s / H, 4), round(e / H, 4)) for s, e in seg])
    for s, e in seg:
        cols = white[s - 380:e - 380 + 1].sum(axis=0)
        cs = np.nonzero(cols > (e - s) * 0.3)[0]
        if len(cs):
            print("   x", cs.min() + x0, cs.max() + x0, "norm",
                  round((cs.min() + x0) / W, 4), round((cs.max() + x0) / W, 4))

# --- 横推子 ---
sub = a[560:670, 850:1090]
white = (sub.min(axis=2) > 150)
cols = white.sum(axis=0)
print("CROSS cols", runs_of(cols, 20, 850, 0))
rows = white.sum(axis=1)
print("CROSS rows", runs_of(rows, 20, 560, 0))

# --- LED 单段 ---
sub = a[430:560, 930:1015]
m = ((sub.max(axis=2) - sub.min(axis=2)) > 40) & (sub.mean(axis=2) > 70)
rows = m.sum(axis=1)
seg = runs_of(rows, 8, 430, 0)
print("LED segs", len(seg))
for s, e in seg:
    print("  y", s, e, "norm", round(s / H, 4), round((e + 1) / H, 4))

# --- 旋钮：找白色刻线小亮块 ---
for label, x0, x1, y0, y1 in (("KNOB_L", 780, 900, 20, 400), ("KNOB_R", 1030, 1160, 20, 400)):
    sub = a[y0:y1, x0:x1]
    white = (sub.min(axis=2) > 135)
    rows = white.sum(axis=1)
    seg = runs_of(rows, 2, y0, 0)
    print(label, "notch rows", seg)
    for s, e in seg:
        cols = white[s - y0:e - y0 + 1].sum(axis=0)
        cs = np.nonzero(cols > 0)[0]
        if len(cs):
            print("   x", cs.min() + x0, cs.max() + x0, "norm cx",
                  round((cs.min() + cs.max()) / 2 / W, 4), "cy", round((s + e) / 2 / H, 4))