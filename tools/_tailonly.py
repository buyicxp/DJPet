"""单看尾巴：3 倍放大，检查有几层线"""
import os
import sys

sys.path.insert(0, r"D:\DJPet\src")
from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QGuiApplication, QImage, QPainter, QPainterPath, QPen

import dogrig
import shibadata as D

app = QGuiApplication(sys.argv)

W, H = 460, 420
img = QImage(W, H, QImage.Format.Format_ARGB32_Premultiplied)
img.fill(QColor(40, 40, 44))
pr = QPainter(img)
pr.setRenderHint(QPainter.RenderHint.Antialiasing, True)
pr.translate(-451.8, 762.6)
pr.scale(2.2, 2.2)

rig = dogrig.ShibaRig()
rig._build()
pr.setPen(Qt.PenStyle.NoPen)
pr.setBrush(QColor(*dogrig.FUR))
pr.drawPath(rig._tail)
pr.save()
pr.setClipPath(rig._tail)
pr.setBrush(QColor(*dogrig.CREAM))
tp = QPainterPath(); tp.addEllipse(QPointF(342.0, -252.0), 78.0, 78.0); pr.drawPath(tp)
pr.restore()
pen = QPen(QColor(*dogrig.OUTLINE))
pen.setWidthF(dogrig.LINE * 2.0)
pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
pr.setPen(pen)
pr.setBrush(Qt.BrushStyle.NoBrush)
pr.drawPath(rig._tail)
pr.end()

out = r"D:\DJPet\tools\_out\tail_only.png"
img.save(out)
print("ok", out)


