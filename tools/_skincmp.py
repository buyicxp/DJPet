"""皮肤预览：黑猫 / 赤柴 / 黑柴 同尺寸并排，方便肉眼比对"""
import sys, os
sys.path.insert(0, r"D:\DJPet\src")
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QImage, QPainter, QColor
from PySide6.QtCore import Qt
import config as C

app = QApplication(sys.argv)
OUT = r"D:\DJPet\tools\_out"
os.makedirs(OUT, exist_ok=True)

from catrig import CatRig
from dogrig import ShibaRig


class KuroShibaRig(ShibaRig):
    """黑柴：黑毛 + 奶油面罩，和黑猫一个色系"""
    FUR = (36, 34, 36)
    FUR_DARK_C = (25, 24, 26)
    NOSE_C = (16, 15, 16)


C.apply_scale(820.0)
W, H = 470, 620


def render(rig_cls, glasses, mood, bg=(38, 38, 44)):
    rig = rig_cls()
    rig.u = C.U
    rig.glasses = glasses
    rig.breath = 0.6
    rig.sway = 0.25
    rig.lean = 0.0
    rig.tilt = 0.02
    rig.energy = 0.55
    rig.eye_open, rig.pupil, rig.ear_droop, rig.ear_perk = mood
    rig.gaze = (0.22, -0.08)
    rig.eye_arc = 0.0
    rig.blink = 0.0
    rig.wink = 0.0
    rig.ear_l, rig.ear_r = 0.35, 0.12
    img = QImage(W, H, QImage.Format_ARGB32_Premultiplied)
    img.fill(QColor(*bg))
    pr = QPainter(img)
    pr.setRenderHint(QPainter.Antialiasing, True)
    pr.setRenderHint(QPainter.SmoothPixmapTransform, True)
    pr.translate(W * 0.5 - C.CX, 30)
    rig.draw_body(pr)
    rig.draw_tail(pr)
    for sgn in (-1.0, 1.0):
        rig.draw_arm(pr, sgn, (C.CX + sgn * 120.0, 500.0), 0.0)
    pr.end()
    return img


def side(imgs, name, gap=8):
    w = sum(i.width() for i in imgs) + gap * (len(imgs) - 1)
    h = max(i.height() for i in imgs)
    out = QImage(w, h, QImage.Format_ARGB32_Premultiplied)
    out.fill(QColor(24, 24, 28))
    pr = QPainter(out)
    x = 0
    for i in imgs:
        pr.drawImage(x, 0, i)
        x += i.width() + gap
    pr.end()
    out.save(os.path.join(OUT, name))


GROOVE = (1.02, 1.00, 0.10, 0.00)
HYPE = (1.14, 0.82, 0.00, 0.50)

side([render(CatRig, True, GROOVE), render(ShibaRig, True, GROOVE), render(KuroShibaRig, True, GROOVE)],
     "cmp_glasses.png")
side([render(CatRig, False, GROOVE), render(ShibaRig, False, GROOVE), render(KuroShibaRig, False, GROOVE)],
     "cmp_plain.png")
side([render(ShibaRig, False, HYPE), render(KuroShibaRig, False, HYPE)], "shiba_hype.png")
print("ok")