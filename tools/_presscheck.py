"""检查爪子/尾巴按下键时的前后遮挡：键的亮块必须被爪子压住"""
import sys
sys.path.insert(0, r"D:\DJPet\src")
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QImage, QPainter, QColor
from PySide6.QtCore import QPointF, QRectF, Qt
from petwindow import DJPet, pad_pos

app = QApplication(sys.argv)
w = DJPet()
w.show()
try:
    w.audio.stop()
except Exception:
    pass
w.level = 0.85
w.energy = 0.9
w.mood = "drop"
w.halo, w.pulse = 1.0, 1.0
w.spin = 0.4

w.flash = {"L2": 1.0, "R7": 1.0, "C4": 0.9}
w.hands["L"].update({"target": "L2", "t": 0.2, "dur": 0.34, "press": 1.0, "w": 1.0})
w.hands["R"].update({"target": "R7", "t": 0.2, "dur": 0.34, "press": 1.0, "w": 1.0})
w.tail.update({"target": "C4", "t": 0.3, "dur": 0.62, "k": 1.0})

w.repaint()
app.processEvents()
img = w.grab().toImage()

tiles = []
for name in ("L2", "R7", "C4"):
    p = pad_pos(name)
    box = QRectF(p.x() - 42, p.y() - 46, 84, 92)
    box = box.intersected(QRectF(0, 0, img.width(), img.height()))
    tiles.append(img.copy(box.toRect()).scaled(int(box.width() * 4), int(box.height() * 4),
                                              Qt.KeepAspectRatio, Qt.SmoothTransformation))

tw = sum(t.width() for t in tiles) + 16 * (len(tiles) - 1)
th = max(t.height() for t in tiles)
out = QImage(tw, th, QImage.Format_ARGB32)
out.fill(QColor(44, 46, 52))
pr = QPainter(out)
x = 0
for t in tiles:
    pr.drawImage(x, 0, t)
    x += t.width() + 16
pr.end()
out.save(r"D:\DJPet\assets\_press.png")
print("ok", img.width(), img.height())