import os, sys
from PIL import Image, ImageChops
a_dir = r"D:\DJPet\tools\_out\before"
b_dir = r"D:\DJPet\tools\_out\after"
if not os.path.isdir(a_dir):
    print("没有 before 基准，跳过")
    sys.exit()
names = sorted(os.listdir(a_dir))
diff_total = 0
for n in names:
    pa = os.path.join(a_dir, n)
    pb = os.path.join(b_dir, n)
    if not os.path.exists(pb):
        print("缺:", n); diff_total += 1; continue
    a = Image.open(pa).convert("RGBA")
    b = Image.open(pb).convert("RGBA")
    if a.size != b.size:
        print("尺寸不同:", n, a.size, b.size); diff_total += 1; continue
    d = ImageChops.difference(a, b)
    s = sum(d.convert("L").point(lambda v: 255 if v > 6 else 0).getdata()) // 255
    if s:
        print("差异:", n, s, "px"); diff_total += 1
print("检查", len(names), "张，差异项", diff_total)
