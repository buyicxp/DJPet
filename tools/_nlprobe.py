import sys
from PIL import Image

im = Image.open(r"C:\Users\Administrator\AppData\Local\Doubao\User Data\ClipboardTemp\290b0acf-99c8-411e-8c49-92bbbb042433.png").convert("RGB")
W, H = im.size
px = im.load()


def bbox(pred, x0, y0, x1, y1):
    bx0, by0, bx1, by1 = 10 ** 9, 10 ** 9, -1, -1
    n = 0
    for y in range(y0, y1):
        for x in range(x0, x1):
            r, g, b = px[x, y]
            if pred(r, g, b):
                n += 1
                bx0 = min(bx0, x); bx1 = max(bx1, x)
                by0 = min(by0, y); by1 = max(by1, y)
    return (bx0, by0, bx1, by1, n) if n else None


green = lambda r, g, b: g > 120 and r < 150 and b < 120 and g - r > 40
dark = lambda r, g, b: r < 60 and g < 60 and b < 60
orange = lambda r, g, b: r > 200 and 90 < g < 170 and b < 90
cream = lambda r, g, b: r > 240 and g > 225 and b > 180
yellow = lambda r, g, b: r > 230 and g > 190 and b < 140

print("左眼绿", bbox(green, 560, 350, 760, 480))
print("右眼绿", bbox(green, 780, 350, 980, 480))
print("瞳孔L", bbox(dark, 620, 380, 720, 460))
print("嘴橙", bbox(orange, 660, 460, 900, 560))
print("肚皮奶油", bbox(cream, 400, 600, 1150, 1000))
print("身体黄", bbox(yellow, 200, 200, 1300, 1000))
# 身体在各高度的左右边界
for y in range(280, 980, 40):
    xs = [x for x in range(300, 1250) if yellow(*px[x, y]) or cream(*px[x, y])]
    if xs:
        print("y=%4d  x=%4d..%4d  half=%.0f" % (y, min(xs), max(xs), (max(xs) - min(xs)) / 2))
