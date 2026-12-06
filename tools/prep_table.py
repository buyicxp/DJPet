"""裁切打碟机、去白底、自动识别彩色按键坐标。输出 assets/dj_table.png + assets/pads.json"""
import json
import os

import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "assets", "dj_table_raw.png")
DST = os.path.join(ROOT, "assets", "dj_table.png")
PADS = os.path.join(ROOT, "assets", "pads.json")

im = Image.open(SRC).convert("RGB")
a = np.asarray(im).astype(np.float32)

# --- 去白底 ---
rgb = a / 255.0
mx = rgb.max(axis=2)
mn = rgb.min(axis=2)
sat = np.where(mx > 1e-6, (mx - mn) / np.maximum(mx, 1e-6), 0.0)
# 饱和度低且很亮 => 背景
bg = (sat < 0.06) & (mx > 0.93)
alpha = np.where(bg, 0.0, 1.0).astype(np.float32)

# --- 裁到机器本体 ---
ys, xs = np.nonzero(alpha > 0.5)
y0, y1 = ys.min(), ys.max() + 1
x0, x1 = xs.min(), xs.max() + 1
pad = 6
y0, x0 = max(0, y0 - pad), max(0, x0 - pad)
y1, x1 = min(a.shape[0], y1 + pad), min(a.shape[1], x1 + pad)

rgb = rgb[y0:y1, x0:x1]
alpha = alpha[y0:y1, x0:x1]
sat = sat[y0:y1, x0:x1]
H, W = alpha.shape
print("crop", W, H)

# --- 识别彩色按键 ---
colored = (sat > 0.30) & (alpha > 0.5)
lab, n = ndimage.label(colored)
objs = ndimage.find_objects(lab)
items = []
for i, sl in enumerate(objs, start=1):
    if sl is None:
        continue
    h = sl[0].stop - sl[0].start
    w = sl[1].stop - sl[1].start
    area = int((lab[sl] == i).sum())
    if area < 500 or w < 18 or h < 12:
        continue
    if not (1.0 < w / h < 3.2):
        continue
    if w > 260 or h > 160:
        continue
    cy, cx = ndimage.center_of_mass(lab[sl] == i)
    cy += sl[0].start
    cx += sl[1].start
    m = lab[sl] == i
    mean = rgb[sl][m].mean(axis=0)
    items.append(
        {
            "x": round(float(cx / W), 4),
            "y": round(float(cy / H), 4),
            "w": round(float(w / W), 4),
            "h": round(float(h / H), 4),
            "rgb": [int(v * 255) for v in mean],
        }
    )

# 单独找两个转盘：粉色环（饱和、紫粉、面积大、环状 => bbox 大但填充率低）
rings = []
for k in range(1, n + 1):
    sl = objs[k - 1]
    if sl is None:
        continue
    h = sl[0].stop - sl[0].start
    w = sl[1].stop - sl[1].start
    m = lab[sl] == k
    area = int(m.sum())
    if w < 60 or h < 60 or abs(w - h) > 0.25 * max(w, h):
        continue
    fill = area / float(w * h)
    if fill > 0.30:
        continue
    cy, cx = ndimage.center_of_mass(m)
    cy += sl[0].start
    cx += sl[1].start
    rings.append(
        {"x": round(float(cx / W), 4), "y": round(float(cy / H), 4),
         "r": round(float((w + h) / 4.0 / W), 4), "fill": round(float(fill), 3)}
    )

rings.sort(key=lambda d: d["x"])
print("rings", rings[:4])
print("pads", len(items))
items.sort(key=lambda d: (round(d["y"], 1), d["x"]))

out = Image.fromarray(np.dstack([(rgb * 255).astype(np.uint8), (alpha * 255).astype(np.uint8)]), "RGBA")
out.save(DST)
json.dump({"size": [W, H], "pads": items, "jog": rings[:2]}, open(PADS, "w"), indent=1)
print("saved", DST, W, H)