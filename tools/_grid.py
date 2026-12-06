"""给台面某块区域叠归一化网格，方便肉眼读坐标
用法: python tools/_grid.py x0 y0 x1 y1 scale out.png   (归一化坐标)
"""
import sys
from PIL import Image, ImageDraw

x0, y0, x1, y1 = [float(v) for v in sys.argv[1:5]]
scale = float(sys.argv[5])
out = sys.argv[6]

im = Image.open(r"D:\DJPet\assets\dj_table.png").convert("RGB")
W, H = im.size
box = (int(x0 * W), int(y0 * H), int(x1 * W), int(y1 * H))
crop = im.crop(box).resize((int((box[2] - box[0]) * scale), int((box[3] - box[1]) * scale)), Image.LANCZOS)
d = ImageDraw.Draw(crop)
cw, ch = crop.size

step = 0.01
i = 0
while True:
    vx = round(x0 + i * step, 3)
    if vx > x1 + 1e-9:
        break
    px = (vx - x0) / (x1 - x0) * cw
    major = abs((vx * 100) % 5) < 1e-6
    d.line([(px, 0), (px, ch)], fill=(255, 60, 60) if major else (90, 90, 90), width=1)
    if major:
        d.text((px + 2, 2), f"{vx:.2f}", fill=(255, 210, 60))
    i += 1

i = 0
while True:
    vy = round(y0 + i * step, 3)
    if vy > y1 + 1e-9:
        break
    py = (vy - y0) / (y1 - y0) * ch
    major = abs((vy * 100) % 5) < 1e-6
    d.line([(0, py), (cw, py)], fill=(60, 200, 255) if major else (90, 90, 90), width=1)
    if major:
        d.text((2, py + 1), f"{vy:.2f}", fill=(120, 255, 120))
    i += 1

crop.save(out)
print("ok", crop.size)