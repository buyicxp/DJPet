import sys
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
w.level = 0.0
w.energy = 0.5
w.mood = "groove"
w.halo = 0.0
w.pulse = 0.0
w.flash = {}
for s in ("L", "R"):
    w.hands[s].update(target=None, press=0.0, w=0.0)
w.tail.update(target=None, k=0.0)

imgs = []
for spin in (0.0, 0.9, 1.8, 2.7):
    w.spin = spin
    w.repaint()
    app.processEvents()
    img = w.grab().toImage()
    bg = QImage(img.size(), QImage.Format_ARGB32)
    bg.fill(QColor(52, 56, 60))
    p = QPainter(bg)
    p.drawImage(0, 0, img)
    p.end()
    bg.save(r"D:\DJPet\assets\_sp%02d.png" % int(spin * 100))
    imgs.append(bg)
print("ok", imgs[0].size())