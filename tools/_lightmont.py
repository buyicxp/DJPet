from PIL import Image, ImageDraw, ImageFont
import numpy as np, glob

paths = [r"D:\DJPet\assets\_live%d.png" % i for i in range(3)]
frames = [Image.open(p).convert("RGB") for p in paths]
w, h = frames[0].size

S = 2.0
tw, th = int(w * S), int(h * S)
font = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 30)
font_s = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 24)

tiles = []
labels = ["击打瞬间：键下发白光 + 荧光绿余辉", "转盘光弧转过去了（角度变了）", "高潮：转盘外圈随拍闪微光"]
for f, lb in zip(frames, labels):
    im = f.resize((tw, th), Image.LANCZOS)
    tiles.append((im, lb))

# 局部放大：转盘 + 键
zoom = frames[0].crop((int(w * 0.02), int(h * 0.60), int(w * 0.50), int(h * 0.96)))
zoom = zoom.resize((int(zoom.width * S * 1.6), int(zoom.height * S * 1.6)), Image.LANCZOS)

pad = 22
row_w = tw * 2 + pad * 3
H = pad + (th + 46) * 2 + pad + zoom.height + 46 + pad
out = Image.new("RGB", (row_w, H), (26, 27, 30))
d = ImageDraw.Draw(out)

for i, (im, lb) in enumerate(tiles):
    cx = pad + (i % 2) * (tw + pad)
    cy = pad + (i // 2) * (th + 46)
    out.paste(im, (cx, cy))
    d.text((cx + 4, cy + th + 6), lb, font=font_s, fill=(212, 240, 68))

# 放大图（第 4 格位置留给它，跨两列）
cy = pad + (th + 46) * 2
out.paste(zoom, (pad, cy))
d.text((pad + 4, cy + zoom.height + 6), "细节：外圈旋转光弧 + 键位闪光 + 盘面边缘光环",
       font=font_s, fill=(212, 240, 68))

out.save(r"D:\DJPet\assets\_lights_deliver.png")
print(out.size)