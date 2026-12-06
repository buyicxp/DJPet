import sys, traceback
sys.path.insert(0, r"D:\DJPet\src")
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QImage, QPainter
from PySide6.QtCore import QPointF
import config as C, catrig
app = QApplication(sys.argv)
img = QImage(int(C.WIN_W), int(C.WIN_H), QImage.Format_ARGB32)
img.fill(0)
pr = QPainter(img)
C.apply_scale(700)
rig = catrig.CatRig()
print("WIN", C.WIN_W, C.WIN_H, "DECK_TOP", C.DECK_TOP, "BASE_Y", C.BASE_Y)
try:
    rig.draw_body(pr)
    print("body ok")
except Exception:
    traceback.print_exc()
for sgn, x in ((-1.0, 0.235), (1.0, 0.762)):
    try:
        pos = QPointF(x * C.TABLE_W, C.DECK_TOP + 0.318 * C.TABLE_H)
        rig.draw_arm(pr, sgn, pos, 0.0)
        print("arm ok", sgn, pos)
    except Exception:
        traceback.print_exc()
try:
    rig.draw_tail(pr)
    print("tail ok")
except Exception:
    traceback.print_exc()
pr.end()
img.save(r"D:\DJPet\assets\_rigtest.png")
print("saved")
