from PIL import Image, ImageDraw, ImageFont

frames = [Image.open(r"D:\DJPet\assets\_live%d.png" % i).convert("RGB") for i in range(3)]
w, h = frames[0].size

S = 1.9
tw, th = int(w * S), int(h * S)
f_lab = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 26)
f_cap = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 23)

pad = 20
cap_h = 74

# 第二行：台面局部（左转盘 + 键位）
zbox = (int(w * 0.02), int(h * 0.60), int(w * 0.48), int(h * 0.97))
zw, zh = zbox[2] - zbox[0], zbox[3] - zbox[1]
zs = tw / zw
zw2, zh2 = tw, int(zh * zs)

W = pad * 3 + tw * 3
H = pad + th + cap_h + zh2 + cap_h + pad
out = Image.new("RGB", (W, H), (24, 25, 28))
d = ImageDraw.Draw(out)

caps1 = ["① 手落下击键：键位爆白 + 荧光绿余辉",
         "② 另一拍：转盘光弧已转到新角度",
         "③ 连续击打：光弧、余辉同时在工作"]
caps2 = ["转盘细节 · 光弧在 10 点钟", "转盘细节 · 光弧转到 2 点钟", "转盘细节 · 光弧转到 7 点钟"]

for i, f in enumerate(frames):
    x = pad + i * (tw + pad)
    out.paste(f.resize((tw, th), Image.LANCZOS), (x, pad))
    d.text((x + 4, pad + th + 10), caps1[i], font=f_cap, fill=(214, 242, 70))

    z = f.crop(zbox).resize((zw2, zh2), Image.LANCZOS)
    y = pad + th + cap_h
    out.paste(z, (x, y))
    d.text((x + 4, y + zh2 + 10), caps2[i], font=f_cap, fill=(214, 242, 70))

out.save(r"D:\DJPet\assets\_lights_deliver.png")
print(out.size)