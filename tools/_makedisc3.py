from PIL import Image, ImageDraw, ImageFilter
import math

SRC = r"D:\DJPet\assets\dj_table.png"
src = Image.open(SRC).convert("RGBA")
W, H = src.size
AX, AY = 182.0, 120.0
centers = {"L": (0.2346, 0.3534), "R": (0.7725, 0.3577)}
files = {"L": r"D:\DJPet\assets\jog_l.png", "R": r"D:\DJPet\assets\jog_r.png"}

for side, (nx, ny) in centers.items():
    cx, cy = nx * W, ny * H
    box = (cx - AX, cy - AY, cx + AX, cy + AY)
    crop = src.crop([int(round(v)) for v in box]).resize((int(AX * 2), int(AX * 2)), Image.LANCZOS)

    # ---- 在唱片面本身上画「定位点 + 一道细划痕」，让它转起来真的看得出来 ----
    mark = Image.new("RGBA", crop.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(mark)
    n = crop.width
    C0 = n / 2.0
    R = n / 2.0
    ang = math.radians(-64)
    ux, uy = math.cos(ang), math.sin(ang)
    px, py = C0 + ux * R * 0.80, C0 + uy * R * 0.80
    r_dot = 8
    d.ellipse([px - r_dot, py - r_dot, px + r_dot, py + r_dot], fill=(244, 248, 252, 120))
    d.line([C0 + ux * R * 0.42, C0 + uy * R * 0.42, C0 + ux * R * 0.74, C0 + uy * R * 0.74],
           fill=(236, 240, 246, 55), width=5)
    mark = mark.filter(ImageFilter.GaussianBlur(1.4))
    crop.alpha_composite(mark)

    mask = Image.new("L", crop.size, 0)
    ImageDraw.Draw(mask).ellipse([2, 2, n - 3, n - 3], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(2.2))
    crop.putalpha(mask)
    crop.save(files[side])
    print(files[side], crop.size)