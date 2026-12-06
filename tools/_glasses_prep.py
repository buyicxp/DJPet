import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

SRC = r'C:\Users\Administrator\Downloads\图片处理需求.png'
OUT = r'D:\DJPet\assets\glasses.png'
TARGET_W = 620

im = Image.open(SRC).convert('RGB')
a = np.asarray(im).astype(np.float32)
lum = a.max(axis=2)

# ---- 1) 背景 ----
black = lum <= 2
lab, _ = ndimage.label(black)
edge = set(lab[0, :]) | set(lab[-1, :]) | set(lab[:, 0]) | set(lab[:, -1])
edge.discard(0)
bg = np.isin(lab, list(edge))
obj = ndimage.binary_fill_holes(~bg)

lab2, n2 = ndimage.label(obj)
sizes = ndimage.sum(obj, lab2, range(1, n2 + 1))
keep = np.zeros(n2 + 1, bool)
keep[1:] = sizes > 400
obj = keep[lab2]
obj = ndimage.binary_erosion(obj, iterations=3)     # 只切掉最外面的抗锯齿毛边

# ---- 2) 重建轮廓处的漆面反光：不用原图的死白，改成柔和的灰 ----
dist = ndimage.distance_transform_edt(obj)
rim = np.clip(1.0 - dist / 9.0, 0, 1) ** 1.5        # 0=边缘 1=内部
lum_n = np.clip(lum / 255.0, 0, 1)

# 保留原图的漆面明暗，但把过曝的白边压成灰（不再出现死白/白锯齿）
rgb = a * 0.95
knee = 152.0
rgb = np.where(rgb > knee, knee + (rgb - knee) * 0.18, rgb)
rgb = np.clip(rgb, 0, knee + 8)

alpha0 = (obj * 255).astype(np.float32)

# ---- 3) 镜片：压透明度，让眼睛透出来 ----
r, g, b = a[:, :, 0], a[:, :, 1], a[:, :, 2]
lens = (r > 110) & (r - b > 40) & (g > 40)
lens = ndimage.binary_closing(lens, iterations=3)
lens = ndimage.binary_fill_holes(lens)
lens_f = ndimage.gaussian_filter(lens.astype(np.float32), 1.8)
alpha = alpha0 * (1.0 - 0.70 * lens_f)

hl = lens & (lum > 185) & (np.abs(r - g) < 55) & (np.abs(g - b) < 55)
hl = ndimage.binary_dilation(hl, iterations=2)
hl_f = ndimage.gaussian_filter(hl.astype(np.float32), 1.2)
alpha = np.maximum(alpha, alpha0 * 0.78 * hl_f)
alpha = ndimage.gaussian_filter(alpha, 1.2)

# ---- 4) 裁切 + 缩放 ----
ys, xs = np.nonzero(obj)
pad = 10
x0, x1 = xs.min() - pad, xs.max() + pad + 1
y0, y1 = ys.min() - pad, ys.max() + pad + 1

out = Image.fromarray(np.dstack([rgb[y0:y1, x0:x1], alpha[y0:y1, x0:x1]])
                      .clip(0, 255).astype(np.uint8), 'RGBA')
w, h = out.size
out = out.resize((TARGET_W, int(round(h * TARGET_W / w))), Image.LANCZOS)
out.save(OUT)
print('size', out.size)