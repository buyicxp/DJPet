"""离屏渲染左转盘的缝隙光动画帧（放大截取），用于判断"往上散发"的观感"""
import sys, math
sys.path.insert(0, r"D:\DJPet\src")
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QImage, QPainter, QColor
from PySide6.QtCore import QPointF, QRectF, Qt
from petwindow import DJPet, pad_pos
import config as C

app = QApplication(sys.argv)
w = DJPet()
w.show()
try:
    w.audio.stop()
except Exception:
    pass
w.mood = "drop"
w.level = 0.85
w.halo, w.pulse = 1.0, 1.0
w.energy = 1.0
w.flash = {}
for s in ("L", "R"):
    w.hands[s].update({"target": None, "press": 0.0, "w": 0.0})
w.tail.update({"target": None, "k": 0.0})

cx, cy = C.JOG_C["L"]
a = C.JOG_RAD * C.TABLE_W
c = QPointF(cx * C.TABLE_W, C.DECK_TOP + cy * C.TABLE_H)
box = QRectF(c.x() - a * 1.55, c.y() - a * 1.55 - a * 0.75, a * 3.1, a * 3.1)

N = 20
w.timer.stop()
for f in range(N):
    t = f / float(N)
    w.energy, w.level, w.halo, w.pulse = 1.0, 0.85, 1.0, 1.0
    w.flash = {}
    w.spin = t * 2 * math.pi
    w.light_ph = t * 9.0
    w.repaint()
    app.processEvents()
    img = w.grab().toImage()
    b = box.intersected(QRectF(0, 0, img.width(), img.height()))
    crop = img.copy(b.toRect())
    out = QImage(crop.width() * 3, crop.height() * 3, QImage.Format_ARGB32)
    out.fill(QColor(44, 46, 52))
    pr = QPainter(out)
    pr.setRenderHint(QPainter.SmoothPixmapTransform, True)
    pr.drawImage(QRectF(0, 0, out.width(), out.height()), crop, QRectF(crop.rect()))
    pr.end()
    out.save(r"D:\DJPet\assets\_seam%02d.png" % f)
print("ok", int(box.width()), int(box.height()))