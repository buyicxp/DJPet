"""柴犬戴墨镜单张预览。"""
import sys, os
sys.path.insert(0, r"D:\DJPet\src")
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QImage, QPainter, QColor
import config as C

app = QApplication(sys.argv)
OUT = sys.argv[1] if len(sys.argv) > 1 else r"D:\DJPet\tools\_out"
os.makedirs(OUT, exist_ok=True)

from skins import make_rig
C.apply_scale(820.0)

W, H = 700, 640
rig = make_rig("shiba")
rig.u = C.U
rig.glasses = True
rig.breath, rig.sway, rig.lean, rig.tilt, rig.energy = 0.5, 0.0, 0.0, 0.0, 0.5
rig.eye_open, rig.pupil, rig.ear_droop, rig.ear_perk = 1.0, 1.0, 0.0, 0.0
rig.gaze = (0.0, 0.0)
rig.eye_arc = rig.blink = rig.wink = 0.0
rig.ear_l = rig.ear_r = 0.0
img = QImage(W, H, QImage.Format_ARGB32_Premultiplied)
img.fill(QColor(255, 255, 255))
pr = QPainter(img)
pr.setRenderHint(QPainter.Antialiasing, True)
pr.setRenderHint(QPainter.SmoothPixmapTransform, True)
pr.translate(W * 0.5 - C.CX, H - 30 - C.BASE_Y)
rig.draw_body(pr)
pr.end()
img.save(os.path.join(OUT, "dog_glasses.png"))
print("ok")