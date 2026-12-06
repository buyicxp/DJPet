"""画坐标网格 + 标记识别到的按键，用于人工核对。"""
import json
import os

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open(os.path.join(ROOT, "assets", "pads.json")))
im = Image.open(os.path.join(ROOT, "assets", "dj_table.png")).convert("RGBA")
bg = Image.new("RGBA", im.size, (40, 44, 52, 255))
bg.alpha_composite(im)
dr = ImageDraw.Draw(bg)
W, H = im.size
try:
    font = ImageFont.truetype("C:/Windows/Fonts/msyh.ttc", 18)
except Exception:
    font = None

for i in range(1, 20):
    x = W * i / 20.0
    dr.line([(x, 0), (x, H)], fill=(0, 255, 200, 90), width=1)
    dr.text((x + 2, 2), f"{i/20:.2f}", fill=(0, 255, 200, 255), font=font)
for j in range(1, 20):
    y = H * j / 20.0
    dr.line([(0, y), (W, y)], fill=(255, 200, 0, 90), width=1)
    dr.text((2, y + 1), f"{j/20:.2f}", fill=(255, 200, 0, 255), font=font)

for k, p in enumerate(d["pads"]):
    x, y = p["x"] * W, p["y"] * H
    dr.rectangle([x - 16, y - 10, x + 16, y + 10], outline=(0, 255, 60, 255), width=2)
    dr.text((x - 12, y - 26), f"{k}", fill=(0, 255, 60, 255), font=font)

bg.save(os.path.join(ROOT, "assets", "_grid.png"))
print("ok")