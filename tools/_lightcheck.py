import sys, time
sys.path.insert(0, r"D:\DJPet\src")
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QImage, QPainter, QColor

import config as C
from petwindow import DJPet

app = QApplication(sys.argv)
w = DJPet()
w.show()
try:
    w.audio.stop()
except Exception:
    pass
w.level = 0.7
w.energy = 0.8
w.mood = "drop"

# 人工构造：左手按 L2、右手按 R6、尾巴压 C3，全部满余辉
w.hands["L"].update(target="L2", w=1.0, press=1.0, t=0.2)
w.hands["R"].update(target="R6", w=1.0, press=1.0, t=0.2)
w.tail.update(target="C3", k=1.0)
w.flash = {"L2": 1.0, "R6": 0.75, "C3": 0.45}
w.halo = 1.0
w.pulse = 1.0
w.spin = 0.9

w.repaint()
app.processEvents()

for i in range(3):
    img = w.grab().toImage()
    bg = QImage(img.size(), QImage.Format_ARGB32)
    bg.fill(QColor(58, 62, 66))
    p = QPainter(bg)
    p.drawImage(0, 0, img)
    p.end()
    name = r"D:\DJPet\assets\_light%d.png" % i
    bg.save(name)
    print(name, img.size())
    w.spin += 0.6
    w.repaint()
    app.processEvents()