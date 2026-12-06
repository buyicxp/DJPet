"""把我们的猫单独渲染出来，和 KuroCat 原版截图按同一高度并排放，用来逐像素比对。"""
import sys, math
sys.path.insert(0, r"D:\DJPet\src")
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QImage, QPainter
from PySide6.QtCore import QPointF
import config as C, catrig

app = QApplication(sys.argv)

U = 1.0
C.U = U
C.CH = 226.0
C.CX = 130.0
C.BASE_Y = 240.0          # 猫底
C.DECK_TOP = 240.0
W, H = 300, 260
img = QImage(W, H, QImage.Format_ARGB32)
img.fill(0)
pr = QPainter(img)
pr.setRenderHint(QPainter.Antialiasing, True)
rig = catrig.CatRig()
rig.u = U
rig.draw_body(pr)
rig.draw_tail(pr)
pr.end()
img.save(r"D:\DJPet\assets\_solo.png")
print("solo saved")