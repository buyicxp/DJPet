"""定位台面上的小元件：屏幕、LED 电平柱、推子、旋钮刻线"""
import numpy as np
from PIL import Image

im = Image.open(r"D:\DJPet\assets\dj_table.png").convert("RGB")
a = np.asarray(im).astype(np.float32)
H, W, _ = a.shape
print("size", W, H)

def norm(px, py):
    return round(px / W, 4), round(py / H, 4)

def bbox_of(x0, x1, y0, y1, cond, label):
    sub = a[y0:y1, x0:x1]
    m = cond(sub)
    ys, xs = np.nonzero(m)
    if len(xs) == 0:
        print(label, "none")
        return
    bx0, bx1 = xs.min() + x0, xs.max() + x0
    by0, by1 = ys.min() + y0, ys.max() + y0
    print(label, "px", (bx0, by0, bx1, by1), "norm", norm(bx0, by0), norm(bx1, by1))

# 屏幕：取中部上方区域，找彩色（饱和）像素
sat = lambda s: (s.max(axis=2) - s.min(axis=2)) > 40
bright = lambda s: s.mean(axis=2) > 60
bbox_of(880, 1045, 10, 130, lambda s: sat(s) & bright(s), "SCREEN")

# LED 柱：中部，找高饱和亮像素
bbox_of(900, 1030, 380, 580, lambda s: sat(s) & (s.mean(axis=2) > 80), "LED_ALL")

# 逐行统计 LED 段（按亮行聚类）
sub = a[380:580, 900:1030]
m = (sat(sub) & (sub.mean(axis=2) > 80))
rows = m.sum(axis=1)
runs = []
inrun = False
for i, v in enumerate(rows):
    if v > 3 and not inrun:
        s0 = i; inrun = True
    elif v <= 3 and inrun:
        runs.append((s0 + 380, i - 1 + 380)); inrun = False
if inrun:
    runs.append((s0 + 380, len(rows) - 1 + 380))
print("LED 行段数", len(runs))
for r in runs:
    print("  y", r, "norm", round(r[0] / H, 4), round(r[1] / H, 4))

cols = m.sum(axis=0)
cruns = []
inrun = False
for i, v in enumerate(cols):
    if v > 3 and not inrun:
        c0 = i; inrun = True
    elif v <= 3 and inrun:
        cruns.append((c0 + 900, i - 1 + 900)); inrun = False
if inrun:
    cruns.append((c0 + 900, len(cols) - 1 + 900))
print("LED 列段", [(c, norm(c[0], 0), norm(c[1], 0)) for c in cruns])

# 推子柄：白亮条
def white(s):
    return (s.min(axis=2) > 150)
bbox_of(770, 900, 380, 600, white, "FADER_L_handle")
bbox_of(1040, 1180, 380, 600, white, "FADER_R_handle")
# 横推子
bbox_of(860, 1075, 560, 660, white, "CROSS_handle")