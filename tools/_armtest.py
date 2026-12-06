import sys
sys.path.insert(0, r"D:\DJPet\src")
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QImage, QPainter, QPixmap
from PySide6.QtCore import QPointF, QRectF
import config as C, catrig

app = QApplication(sys.argv)
C.apply_scale(560)
W, H = int(C.WIN_W), int(C.WIN_H)
img = QImage(W, H, QImage.Format_ARGB32)
img.fill(0)
pr = QPainter(img)
pr.setRenderHints(QPainter.Antialiasing | QPainter.SmoothPixmapTransform, True)
rig = catrig.CatRig()
rig.u = C.U
rig.draw_body(pr)
deck = QPixmap(C.TABLE_IMG)
pr.drawPixmap(QRectF(0, C.DECK_TOP, C.TABLE_W, C.TABLE_H), deck, QRectF(deck.rect()))
# 两只手分别按在左/右转盘上
for sgn, x in ((-1.0, 0.235), (1.0, 0.762)):
    pos = QPointF(x * C.TABLE_W, C.DECK_TOP + 0.318 * C.TABLE_H)
    rig.draw_arm(pr, sgn, pos, 0.6)
rig.draw_tail(pr, QPointF(0.79 * C.TABLE_W, C.DECK_TOP + 0.744 * C.TABLE_H), 1.0, 1.0)
pr.end()
img.save(r"D:\DJPet\assets\_armtest.png")
print("saved", W, H)