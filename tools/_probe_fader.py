"""量推子：滑轨宽度、刻度线、手柄包围盒与圆角"""
import numpy as np
from PIL import Image

im = Image.open(r"D:\DJPet\assets\dj_table.png").convert("RGB")
a = np.asarray(im).astype(np.int16)
H, W, _ = a.shape
g = a.mean(axis=2)

def probe(x0, x1, y0, y1, tag):
    sub = g[y0:y1, x0:x1]
    dark = sub < 45
    cols = dark.sum(axis=0)
    xs = np.nonzero(cols > (y1 - y0) * 0.5)[0]
    print(tag, "stem x", (xs.min() + x0, xs.max() + x0) if len(xs) else None,
          "norm", (round((xs.min() + x0) / W, 4), round((xs.max() + x0) / W, 4)) if len(xs) else None)
    # 手柄：行方向暗块宽度
    rows = dark.sum(axis=1)
    wide = np.nonzero(rows > (x1 - x0) * 0.45)[0]
    if len(wide):
        print(tag, "handle y", (wide.min() + y0, wide.max() + y0),
              "norm", (round((wide.min() + y0) / H, 4), round((wide.max() + y0) / H, 4)))
        yy = (wide.min() + wide.max()) // 2 + y0
        rowdark = np.nonzero(g[yy, x0:x1] < 45)[0]
        print(tag, "handle x", (rowdark.min() + x0, rowdark.max() + x0),
              "norm", (round((rowdark.min() + x0) / W, 4), round((rowdark.max() + x0) / W, 4)))
    # 刻度线：亮线
    light = sub > 95
    lr = light.sum(axis=1)
    seg, s = [], None
    for i, v in enumerate(lr):
        if v > 8 and s is None:
            s = i
        elif v <= 8 and s is not None:
            seg.append(round((s + y0) / H, 4)); s = None
    print(tag, "ticks", seg)

probe(int(0.405 * W), int(0.455 * W), int(0.520 * H), int(0.705 * H), "FADER_L")
probe(int(0.545 * W), int(0.595 * W), int(0.520 * H), int(0.705 * H), "FADER_R")

# 面板底色 & 刻度颜色
print("panel", a[int(0.560 * H), int(0.405 * W)], a[int(0.690 * H), int(0.452 * W)])
print("tick color", a[int(0.5980 * H), int(0.4210 * W)])
print("stripe", a[int(0.6075 * H), int(0.4330 * W)])
print("handle body", a[int(0.6320 * H), int(0.4330 * W)])