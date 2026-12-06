from PIL import Image
im = Image.open(r"D:\DJPet\assets\_iconA.png").convert("RGBA")
print("size", im.size)
w, h = im.size
# 采样四角与中心
for name, xy in [("左上", (2,2)), ("中心", (w//2, h//2)), ("(300,300)", (300,300)), ("(120,760)", (120,760))]:
    print(name, im.getpixel(xy))
# 沿水平中线找颜色跳变
row = [im.getpixel((x, h//2)) for x in range(w)]
prev = row[0]
changes = []
for x in range(1, w):
    c = row[x]
    if abs(c[0]-prev[0]) + abs(c[1]-prev[1]) + abs(c[2]-prev[2]) > 24:
        changes.append((x, prev, c))
    prev = c
print("水平跳变点:", changes[:6], "...", changes[-3:] if len(changes) > 6 else "")
col = [im.getpixel((w//2, y)) for y in range(h)]
prev = col[0]
vc = []
for y in range(1, h):
    c = col[y]
    if abs(c[0]-prev[0]) + abs(c[1]-prev[1]) + abs(c[2]-prev[2]) > 24:
        vc.append((y, prev, c))
    prev = c
print("垂直跳变点:", vc[:4], "...", vc[-2:] if len(vc) > 4 else "")
