"""从 dj_table.png 里把两个转盘的唱片面切出来，反挤压成正方形可旋转精灵。"""
from PIL import Image, ImageDraw, ImageFilter
import numpy as np

SRC = r"D:\DJPet\assets\dj_table.png"
out_names = {("L"): r"D:\DJPet\assets\jog_l.png", ("R"): r"D:\DJPet\assets\jog_r.png"}

src = Image.open(SRC).convert("RGBA")
W, H = src.size
SQUASH = 0.672
A = 184.0          # 唱片（黑胶面）半径，源图像素，横向

centers = {"L": (0.2346, 0.3534), "R": (0.7725, 0.3577)}

for side, (nx, ny) in centers.items():
    cx, cy = nx * W, ny * H
    b = A * SQUASH
    box = (cx - A, cy - b, cx + A, cy + b)
    crop = src.crop([int(round(v)) for v in box])
    size = int(A * 2)
    disc = crop.resize((size, size), Image.LANCZOS)     # 反挤压 -> 正圆

    # 圆形 alpha，边缘 2px 羽化，避免旋转时和底图出现硬缝
    mask = Image.new("L", (size, size), 0)
    d = ImageDraw.Draw(mask)
    d.ellipse([1, 1, size - 2, size - 2], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(1.6))
    disc.putalpha(mask)
    disc.save(out_names[side])
    print(out_names[side], disc.size, "center", round(nx, 4), round(ny, 4))