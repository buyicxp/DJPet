import sys, math
sys.path.insert(0, r"D:\DJPet\src")
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QImage, QPainter, QColor
from PIL import Image
from petwindow import DJPet

app = QApplication(sys.argv)
w = DJPet()
w.show()
try:
    w.audio.stop()
except Exception:
    pass
w.level = 0.0
w.energy = 0.7
w.mood = "groove"
w.halo = 0.0
for s in ("L", "R"):
    w.hands[s].update(target=None, press=0.0, w=0.0)
w.tail.update(target=None, k=0.0)

N = 24
frames = []
W0 = H0 = None
for i in range(N):
    w.spin = 2 * math.pi * i / N
    w.repaint()
    app.processEvents()
    img = w.grab().toImage()
    bg = QImage(img.size(), QImage.Format_ARGB32)
    bg.fill(QColor(46, 50, 54))
    p = QPainter(bg)
    p.drawImage(0, 0, img)
    p.end()
    bg.save(r"D:\DJPet\assets\_f%02d.png" % i)
    im = Image.open(r"D:\DJPet\assets\_f%02d.png" % i).convert("RGB")
    if W0 is None:
        W0, H0 = im.size
    # 只取台面部分，放大 2.6 倍
    box = (int(W0 * 0.01), int(W0 * 0.0) + int(H0 * 0.60), int(W0 * 0.99), int(H0 * 0.97))
    frames.append(im.crop(box).resize((int((box[2] - box[0]) * 2.6), int((box[3] - box[1]) * 2.6)), Image.LANCZOS))

frames[0].save(r"D:\DJPet\assets\_spin.gif", save_all=True, append_images=frames[1:],
               duration=58, loop=0, optimize=True)
print("gif", frames[0].size, len(frames))

# 四格静态图
import itertools
grid = Image.new("RGB", (frames[0].width * 2 + 24, frames[0].height * 2 + 24), (24, 25, 28))
for k, idx in enumerate((0, 6, 12, 18)):
    x = 8 + (k % 2) * (frames[0].width + 8)
    y = 8 + (k // 2) * (frames[0].height + 8)
    grid.paste(frames[idx], (x, y))
grid.save(r"D:\DJPet\assets\_spin4.png")
print("grid", grid.size)