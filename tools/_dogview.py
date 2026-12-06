"""赤柴单只离屏预览：只看身体/脸/前腿/尾巴，不带台面，方便挑毛病。"""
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


def render(path, W=620, H=700, k=0.0, target=None):
    rig = make_rig("shiba")
    rig.u = C.U
    rig.glasses = False
    rig.breath = 0.4
    rig.sway = 0.0
    rig.lean = 0.0
    rig.tilt = 0.0
    rig.energy = 0.5
    rig.eye_open, rig.pupil, rig.ear_droop, rig.ear_perk = 1.05, 1.0, 0.0, 0.0
    rig.gaze = (0.0, 0.0)
    rig.eye_arc = 0.0
    rig.blink = 0.0
    rig.wink = 0.0
    rig.ear_l, rig.ear_r = 0.0, 0.0
    img = QImage(W, H, QImage.Format_ARGB32_Premultiplied)
    img.fill(QColor(30, 30, 36))
    pr = QPainter(img)
    pr.setRenderHint(QPainter.Antialiasing, True)
    pr.setRenderHint(QPainter.SmoothPixmapTransform, True)
    pr.translate(W * 0.5 - C.CX, H - 60 - C.BASE_Y)
    rig.draw_body(pr)
    if k > 0:
        rig.draw_tail(pr, target, k, press=1.0 if k > 0.9 else 0.0)
    else:
        rig.draw_tail(pr)
    for sgn in (-1.0, 1.0):
        rig.draw_arm(pr, sgn, (C.JOG_C["L" if sgn < 0 else "R"][0] * C.TABLE_W,
                               C.DECK_TOP + C.JOG_C["L" if sgn < 0 else "R"][1] * C.TABLE_H), 0.0)
    pr.end()
    img.save(path)
    return path


def pad_pos(name):
    from config import PADS
    nx, ny = PADS[name]
    return (nx * C.TABLE_W, C.DECK_TOP + ny * C.TABLE_H)


render(os.path.join(OUT, "dog_rest.png"))
render(os.path.join(OUT, "dog_hit.png"), k=1.0, target=pad_pos("R6"))
print("ok", OUT)