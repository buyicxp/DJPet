"""检查台面装饰件重绘：电平柱 / 屏幕 / 推子 / 旋钮 / 装饰亮键"""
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

cases = [("quiet", 0.05, 0.0, [0.02] * 8, 0.10),
         ("mid", 0.55, 118.0, [0.85, 0.55, 0.30, 0.20, 0.15, 0.10, 0.06, 0.03], 0.55),
         ("drop", 0.95, 140.0, [1.0, 0.95, 0.8, 0.65, 0.55, 0.45, 0.35, 0.25], 0.95)]
tiles = []
for name, lvl, bpm, led, fv in cases:
    w.level, w.energy, w.bpm = lvl, min(1.0, lvl * 1.15), bpm
    w.led = list(led)
    w.fader_v = fv
    w.knob_lum = lvl
    w.knob_ang = 1.05
    w.mood = "drop" if name == "drop" else ("groove" if name == "mid" else "chill")
    w.halo = 1.0 if name == "drop" else 0.0
    w.pulse = 1.0 if name == "drop" else 0.3
    w.spin = 0.7
    w.light_ph = 3.3
    w.flash = {}
    w.decor = {}
    if name != "quiet":
        for it in w._decor_items()[:8]:
            w.decor[it[0]] = 0.85
        w.decor["bar_a"] = w.decor["bar_b"] = 1.0
    for s in ("L", "R"):
        w.hands[s].update({"target": None, "press": 0.0, "w": 0.0})
    w.tail.update({"target": None, "k": 0.0})
    w.repaint()
    app.processEvents()
    img = w.grab().toImage()
    box = QRectF(C.TABLE_W * 0.38, C.DECK_TOP - 2, C.TABLE_W * 0.26, C.TABLE_H * 0.72)
    box = box.intersected(QRectF(0, 0, img.width(), img.height()))
    tiles.append(img.copy(box.toRect()).scaled(int(box.width() * 4), int(box.height() * 4),
                                               Qt.KeepAspectRatio, Qt.SmoothTransformation))

tw = sum(t.width() for t in tiles) + 24
th = max(t.height() for t in tiles)
out = QImage(tw, th, QImage.Format_ARGB32)
out.fill(QColor(26, 27, 32))
pr = QPainter(out)
x = 0
for t in tiles:
    pr.drawImage(x, 0, t)
    x += t.width() + 12
pr.end()
out.save(r"D:\DJPet\assets\_ui.png")
print("ok", out.width(), out.height())