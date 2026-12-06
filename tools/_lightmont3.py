from PIL import Image, ImageDraw, ImageFont

srcs = [(r"D:\DJPet\assets\_live0.png", "① 爪子落键：键位爆白 + 荧光绿余辉"),
        (r"D:\DJPet\assets\_live1.png", "② 下一拍：转盘光弧转到新角度"),
        (r"D:\DJPet\assets\_live2.png", "③ 连打：光弧 + 余辉同时在工作"),
        (r"D:\DJPet\assets\_droplive0.png", "④ 高潮段：转盘外圈随拍泛微光")]

S = 2.2
cap = 58
pad = 18
ims = []
for p, c in srcs:
    im = Image.open(p).convert("RGB")
    ims.append((im.resize((int(im.width * S), int(im.height * S)), Image.LANCZOS), c))

tw, th = ims[0][0].size
W = pad * 3 + tw * 2
H = pad * 3 + (th + cap) * 2
out = Image.new("RGB", (W, H), (23, 24, 27))
d = ImageDraw.Draw(out)
f = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 27)

for i, (im, c) in enumerate(ims):
    x = pad + (i % 2) * (tw + pad)
    y = pad + (i // 2) * (th + cap + pad)
    out.paste(im, (x, y))
    d.text((x + 4, y + th + 12), c, font=f, fill=(214, 242, 70))

out.save(r"D:\DJPet\assets\_lights_deliver.png")
print(out.size)