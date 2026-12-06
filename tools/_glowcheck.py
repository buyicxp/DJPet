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
w.level = 0.85
w.energy = 0.9
w.mood = "drop"
w.spin = 0.35
for k, v in (("halo", 1.0), ("pulse", 1.0)):
    setattr(w, k, v)
for s in ("L", "R"):
    w.hands[s].update(target=None, press=0.0, w=0.0)
w.tail.update(target=None, k=0.0)
w.flash = {}

for i, (halo, pulse) in enumerate(((1.0, 1.0), (1.0, 0.25), (0.45, 1.0))):
    w.halo, w.pulse = halo, pulse
    w.repaint()
    app.processEvents()
    img = w.grab().toImage()
    bg = QImage(img.size(), QImage.Format_ARGB32)
    bg.fill(QColor(44, 46, 52))
    p = QPainter(bg)
    p.drawImage(0, 0, img)
    p.end()
    bg.save(r"D:\DJPet\assets\_gl%02d.png" % i)
print("ok")