"""对比原图与重绘的推子/旋钮细节"""
import sys
sys.path.insert(0, r"D:\DJPet\src")
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QImage, QPainter, QColor
from PySide6.QtCore import QRectF, Qt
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
w.level = 0.6
w.energy = 0.7
w.led = [0.9, 0.7, 0.5, 0.35, 0.25, 0.18, 0.1, 0.05]
w.fader_v = 0.62
w.bpm = 126
w.mood = "hype"
w.knob_lum = 0.9
w.knob_ang = 0.9
w.flash = {}
w.decor = {}
for s in ("L", "R"):
    w.hands[s].update({"target": None, "press": 0.0, "w": 0.0})
w.tail.update({"target": None, "k": 0.0})
w.repaint()
app.processEvents()
img = w.grab().toImage()

def crop_and_scale(src, box):
    b = box.intersected(QRectF(0, 0, src.width(), src.height()))
    return src.copy(b.toRect()).scaled(int(b.width() * 6), int(b.height() * 6),
                                        Qt.KeepAspectRatio, Qt.SmoothTransformation)

# 左推子
box = QRectF(C.TABLE_W * 0.398, C.DECK_TOP + C.TABLE_H * 0.51,
             C.TABLE_W * 0.072, C.TABLE_H * 0.20)
a = crop_and_scale(w._deck_img, box) if False else None
# 原图整张即底图，先按同样比例换算
orig = w.deck.toImage()
k = orig.width() / float(C.TABLE_W)
obox = QRectF((box.x()) * k, (box.y() - C.DECK_TOP) * k, box.width() * k, box.height() * k)
sa = crop_and_scale(orig, obox)
sb = crop_and_scale(img, box)

out = QImage(sa.width() * 2 + 12, sa.height(), QImage.Format_ARGB32)
out.fill(QColor(26, 27, 32))
pr = QPainter(out)
pr.drawImage(0, 0, sa)
pr.drawImage(sa.width() + 12, 0, sb)
pr.end()
out.save(r"D:\DJPet\assets\_fadercmp.png")
print("ok", out.width(), out.height())