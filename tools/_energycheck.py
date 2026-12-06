"""对比低能量/高能量下缝隙光的亮度与跳跃幅度"""
import sys, math
sys.path.insert(0, r"D:\DJPet\src")
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QImage, QPainter, QColor
from PySide6.QtCore import QPointF, QRectF, Qt
from petwindow import DJPet
import config as C

app = QApplication(sys.argv)
w = DJPet()
w.show()
try:
    w.audio.stop()
except Exception:
    pass
w.timer.stop()

cases = [("chill", 0.30, 0.12, 0.0, 0.0, 3.1), ("drop", 0.92, 1.0, 1.0, 1.0, 7.4)]
tiles = []
for name, lvl, en, halo, pulse, ph in cases:
    for s in ("L", "R"):
        w.hands[s].update({"target": None, "press": 0.0, "w": 0.0})
    w.tail.update({"target": None, "k": 0.0})
    w.flash = {}
    w.level, w.energy, w.halo, w.pulse = lvl, en, halo, pulse
    w.spin = 0.9
    w.light_ph = ph
    w.repaint()
    app.processEvents()
    img = w.grab().toImage()
    box = QRectF(0, C.DECK_TOP - 10, C.TABLE_W, C.TABLE_H * 0.72)
    box = box.intersected(QRectF(0, 0, img.width(), img.height()))
    tiles.append(img.copy(box.toRect()))

tw = sum(t.width() for t in tiles) + 12
th = max(t.height() for t in tiles)
out = QImage(tw, th, QImage.Format_ARGB32)
out.fill(QColor(30, 31, 36))
pr = QPainter(out)
x = 0
for t in tiles:
    pr.drawImage(x, 0, t)
    x += t.width() + 12
pr.end()
out.save(r"D:\DJPet\assets\_energy.png")
print("ok", out.width(), out.height())