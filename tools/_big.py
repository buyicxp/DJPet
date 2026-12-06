import sys
sys.path.insert(0, r"D:\DJPet\src")
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QImage, QPainter
from PySide6.QtCore import QPointF
import config as C
app = QApplication(sys.argv)
C.apply_scale(760)
img = QImage(int(C.WIN_W), int(C.WIN_H) + 40, QImage.Format_ARGB32)
img.fill(0)
pr = QPainter(img)
import catrig
rig = catrig.CatRig()
rig.draw_body(pr)
for sgn, x in ((-1.0, C.JOG_L[0]), (1.0, C.JOG_R[0])):
    rig.draw_arm(pr, sgn, QPointF(x * C.TABLE_W, C.DECK_TOP + C.JOG_L[1] * C.TABLE_H), 0.0)
rig.draw_tail(pr)
pr.end()
img.save(r"D:\DJPet\assets\_big.png")
print("ok")
