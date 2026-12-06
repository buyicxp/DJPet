"""精确定位 10 个旋钮（靠白色高光刻线）与推子可动范围"""
import numpy as np
from PIL import Image
from scipy import ndimage

im = Image.open(r"D:\DJPet\assets\dj_table.png").convert("RGB")
a = np.asarray(im).astype(np.int16)
H, W, _ = a.shape
v = a.min(axis=2)

def knobs(x0, x1, y0, y1, label):
    sub = v[y0:y1, x0:x1]
    m = sub > 150
    lab, n = ndimage.label(m)
    out = []
    for i in range(1, n + 1):
        ys, xs = np.nonzero(lab == i)
        if len(xs) < 18:
            continue
        h = ys.max() - ys.min() + 1
        w = xs.max() - xs.min() + 1
        if h < 8 or h > 40 or w > 14:
            continue
        cx = (xs.min() + xs.max()) / 2 + x0
        cy = (ys.min() + ys.max()) / 2 + y0
        out.append((round(cx / W, 4), round(cy / H, 4), h, w, len(xs)))
    print(label, len(out))
    for o in sorted(out, key=lambda t: t[1]):
        print("   ", o)

knobs(int(0.395 * W), int(0.475 * W), int(0.02 * H), int(0.47 * H), "KNOB_L")
knobs(int(0.545 * W), int(0.615 * W), int(0.02 * H), int(0.47 * H), "KNOB_R")

# 推子：找槽（比面板更暗的竖条）
for label, x0, x1 in (("FADER_L", 0.405, 0.455), ("FADER_R", 0.548, 0.598)):
    xs0, xs1 = int(x0 * W), int(x1 * W)
    sub = v[int(0.45 * H):int(0.75 * H), xs0:xs1]
    dark = (sub < 40).sum(axis=1)
    rows = np.nonzero(dark > (xs1 - xs0) * 0.25)[0]
    if len(rows):
        print(label, "slot y", round((rows.min() + 0.45 * H) / H, 4), round((rows.max() + 0.45 * H) / H, 4))
    # 白色横刻线（左右两侧刻度）
    white = (sub > 120)
    prof = white.sum(axis=1)
    seg, s = [], None
    for i, val in enumerate(prof):
        if val > 20 and s is None:
            s = i
        elif val <= 20 and s is not None:
            seg.append(round((s + 0.45 * H) / H, 3)); s = None
    print(label, "tick ys", seg[:12], "...", seg[-4:] if len(seg) > 12 else "")

# 横推子
sub = v[int(0.70 * H):int(0.83 * H), int(0.44 * W):int(0.57 * W)]
white = (sub > 120)
prof = white.sum(axis=0)
seg, s = [], None
for i, val in enumerate(prof):
    if val > 12 and s is None:
        s = i
    elif val <= 12 and s is not None:
        seg.append(round((s + 0.44 * W) / W, 4)); s = None
print("CROSS tick xs", seg[:6], "...", seg[-3:] if len(seg) > 6 else "")