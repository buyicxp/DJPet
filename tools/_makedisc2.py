from PIL import Image, ImageDraw, ImageFilter
import numpy as np

SRC = r"D:\DJPet\assets\dj_table.png"
src = Image.open(SRC).convert("RGBA")
W, H = src.size
AX, AY = 182.0, 120.0
S = AY / AX            # 0.659
centers = {"L": (0.2346, 0.3534), "R": (0.7725, 0.3577)}
files = {"L": r"D:\DJPet\assets\jog_l.png", "R": r"D:\DJPet\assets\jog_r.png"}

for side, (nx, ny) in centers.items():
    cx, cy = nx * W, ny * H
    box = (cx - AX, cy - AY, cx + AX, cy + AY)
    crop = src.crop([int(round(v)) for v in box]).resize((int(AX * 2), int(AX * 2)), Image.LANCZOS)
    n = crop.width
    mask = Image.new("L", (n, n), 0)
    ImageDraw.Draw(mask).ellipse([2, 2, n - 3, n - 3], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(2.2))
    crop.putalpha(mask)
    crop.save(files[side])

# --- 回贴验证 ---
test = Image.open(SRC).convert("RGBA")
for ang in (0, 37):
    for side, (nx, ny) in centers.items():
        d = Image.open(files[side])
        rot = d.rotate(ang, resample=Image.BICUBIC, expand=False)
        w = int(round(AX * 2))
        h = int(round(AY * 2))
        r2 = rot.resize((w, h), Image.LANCZOS)
        cx, cy = nx * W, ny * H
        test.alpha_composite(r2, (int(round(cx - w / 2)), int(round(cy - h / 2))))
    test.convert("RGB").save(r"D:\DJPet\assets\_paste%d.png" % ang)

# 差异检查：0 度回贴后与原图的差异应只落在盘内且很小
a = np.asarray(Image.open(SRC).convert("RGB")).astype(np.float32)
b = np.asarray(Image.open(r"D:\DJPet\assets\_paste0.png").convert("RGB")).astype(np.float32)
diff = np.abs(a - b).mean(axis=2)
print("max diff", diff.max(), "mean", round(float(diff.mean()), 3),
      "big pixels(>18)", int((diff > 18).sum()))