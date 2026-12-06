import sys, math
sys.path.insert(0, r"D:\DJPet\src")
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QImage, QPainter, QColor
from petwindow import DJPet

app = QApplication(sys.argv)
w = DJPet()
w.show()
try:
    w.audio.stop()
except Exception:
    pass
w.level = 0.80
w.energy = 0.7
w.mood = "groove"
w.pulse = 0.55
w.halo = 0.75
for s in ("L", "R"):
    w.hands[s].update(target=None, press=0.0, w=0.0)
w.tail.update(target=None, k=0.0)

N = 24
for i in range(N):
    w.spin = 2 * math.pi * i / N
    w.level, w.halo, w.pulse = 0.80, 0.75, 0.55
    for sc in ("L", "R"):
        w.hands[sc].update(target=None, press=0.0, w=0.0)
    w.repaint()
    app.processEvents()
    img = w.grab().toImage()
    bg = QImage(img.size(), QImage.Format_ARGB32)
    bg.fill(QColor(46, 50, 54))
    p = QPainter(bg)
    p.drawImage(0, 0, img)
    p.end()
    bg.save(r"D:\DJPet\assets\_f%02d.png" % i)
print("rendered", N)