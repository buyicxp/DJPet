from PIL import Image

im = Image.open(r"C:\Users\Administrator\AppData\Local\Doubao\User Data\ClipboardTemp\290b0acf-99c8-411e-8c49-92bbbb042433.png").convert("RGB")
px = im.load()


def is_body(r, g, b):
    return (r > 225 and g > 175 and b < 165) or (r > 235 and g > 222 and 185 < b < 240 and (g - b) > 12)


def is_cream(r, g, b):
    return r > 235 and g > 222 and 185 < b < 240 and (g - b) > 12


def is_dark(r, g, b):
    return r < 90 and g < 90 and b < 90


print("y   x0   x1   half(px) half(u)")
for y in range(276, 1000, 20):
    xs = [x for x in range(320, 1230) if is_body(*px[x, y])]
    if len(xs) > 5:
        # 去掉描边造成的零星点
        print("%4d %4d %4d  %5.0f  %5.1f" % (y, min(xs), max(xs), (max(xs) - min(xs)) / 2, (max(xs) - min(xs)) / 2 / 3.89))

# 奶油肚皮
bx0, by0, bx1, by1 = 10 ** 9, 10 ** 9, -1, -1
for y in range(600, 1000, 2):
    xs = [x for x in range(400, 1150, 2) if is_cream(*px[x, y])]
    if len(xs) > 20:
        bx0 = min(bx0, min(xs)); bx1 = max(bx1, max(xs))
        by0 = min(by0, y); by1 = max(by1, y)
print("奶油肚皮 px", bx0, by0, bx1, by1, " -> u", [round(v / 3.89, 1) for v in (bx0, by0, bx1, by1)])
print("肚皮中心x", (bx0 + bx1) / 2)
