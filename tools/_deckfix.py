"""台面素材整理：把"1bit 硬 alpha + 抠图留下的浅色白边"重做成干净的深色抗锯齿边。

1) 蒙版取 alpha>128；2) 往里收 ERODE 像素，吃掉那圈浅色白边；
3) 全图颜色改用"最近的核心区颜色"；4) core 做轻微高斯得到抗锯齿 alpha；
5) 预乘 alpha 的 LANCZOS 缩到 1640 宽（约默认窗口 820 的 2 倍）。
"""
import os, shutil
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

SRC = r"D:\DJPet\assets\dj_table.png"
ORIG = r"D:\DJPet\assets\dj_table_orig.png"
TARGET_W = 1640
ERODE = 2

if not os.path.exists(ORIG):
    raise SystemExit("先恢复 dj_table_orig.png")

im = Image.open(ORIG).convert("RGBA")
a = np.asarray(im).astype(np.float32)
rgb, al = a[..., :3], a[..., 3]

mask = al > 128.0
core = ndi.binary_erosion(mask, iterations=ERODE)
core = ndi.binary_fill_holes(core)

_, idx = ndi.distance_transform_edt(~core, return_indices=True)
rgb = rgb[tuple(idx)]

alpha = np.clip(ndi.gaussian_filter(core.astype(np.float32), 0.7) * 255.0, 0, 255)
out = np.dstack([rgb.clip(0, 255), alpha]).astype(np.uint8)

img = Image.fromarray(out, "RGBA")
pm = img.convert("RGBa")
w, h = pm.size
nh = int(round(h * TARGET_W / float(w)))
pm = pm.resize((TARGET_W, nh), Image.LANCZOS)
pm.convert("RGBA").save(SRC)
print("deck ->", TARGET_W, nh)