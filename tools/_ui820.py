"""820 宽度下看台面件（推子/电平柱/屏幕）实际观感"""
import sys
sys.path.insert(0, r"D:\DJPet\src")
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QImage, QPainter, QColor
from PySide6.QtCore import QRectF, Qt
import config as C
C.apply_scale(820.0)
from petwindow import DJPet

app = QApplication(sys.argv)
w = DJPet()
C.apply_scale(820.0)
w.resize(int(round(C.WIN_W)), int(round(C.WIN_H)))
w.show()
try:
    w.audio.stop()
except Exception:
    pass
w.timer.stop()
w.level = 0.72
w.energy = 0.8
w.bpm = 126
w.mood = "hype"
w.halo = 0.8
w.pulse = 0.9
w.led = [0.95, 0.8, 0.62, 0.45, 0.33, 0.22, 0.14, 0.08]
w.fader_v = 0.68
w.knob_lum = 0.95
w.knob_ang = 0.85
w.spin = 0.6
w.light_ph = 2.2
w.flash = {}
w.decor = {}
for s in ("L", "R"):
    w.hands[s].update({"target": None, "press": 0.0, "w": 0.0})
w.tail.update({"target": None, "k": 0.0})
w.repaint()
app.processEvents()
img = w.grab().toImage()

def cut(box, out, scale=2.0, src=None):
    s = img if src is None else src
    b = box.intersected(QRectF(0, 0, s.width(), s.height()))
    crop = s.copy(b.toRect()).scaled(int(b.width() * scale), int(b.height() * scale),
                                     Qt.KeepAspectRatio, Qt.SmoothTransformation)
    crop.save(out)

W, H = C.TABLE_W, C.TABLE_H
cut(QRectF(W * 0.395, C.DECK_TOP + H * 0.50, W * 0.215, H * 0.24), r"D:\DJPet\assets\_ui_fader.png", 3.0)
cut(QRectF(W * 0.455, C.DECK_TOP + H * 0.02, W * 0.095, H * 0.13), r"D:\DJPet\assets\_ui_screen.png", 6.0)
cut(QRectF(W * 0.395, C.DECK_TOP + H * 0.20, W * 0.22, H * 0.30), r"D:\DJPet\assets\_ui_knobs.png", 3.0)
print("ok", img.width(), img.height())