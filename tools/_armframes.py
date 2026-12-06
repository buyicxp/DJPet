"""腿根动态检查：同一只柴犬在不同 lean/breath 状态下的肚子特写，拼成一张看腿根有没有滑开。"""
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

STATES = [("lean -1", -1.0, 0.0), ("lean 0", 0.0, 0.5),
          ("breath hi", 0.0, 1.0), ("lean +1", 1.0, 0.0)]

W, H = 620, 700
tiles = []
for name, lean, breath in STATES:
    rig = make_rig("shiba")
    rig.u = C.U
    rig.glasses = False
    rig.breath = breath
    rig.sway = 0.0
    rig.lean = lean
    rig.tilt = 0.0
    rig.energy = 1.0
    rig.eye_open, rig.pupil, rig.ear_droop, rig.ear_perk = 1.05, 1.0, 0.0, 0.0
    rig.gaze = (0.0, 0.0)
    rig.eye_arc = 0.0
    rig.blink = 0.0
    rig.wink = 0.0
    rig.ear_l, rig.ear_r = 0.0, 0.0
    img = QImage(W, H, QImage.Format_ARGB32_Premultiplied)
    img.fill(QColor(255, 255, 255))
    pr = QPainter(img)
    pr.setRenderHint(QPainter.Antialiasing, True)
    pr.setRenderHint(QPainter.SmoothPixmapTransform, True)
    pr.translate(W * 0.5 - C.CX, H - 60 - C.BASE_Y)
    rig.draw_body(pr)
    rig.draw_tail(pr)
    for sgn in (-1.0, 1.0):
        rig.draw_arm(pr, sgn, (C.JOG_C["L" if sgn < 0 else "R"][0] * C.TABLE_W,
                               C.DECK_TOP + C.JOG_C["L" if sgn < 0 else "R"][1] * C.TABLE_H), 0.0)
    pr.end()
    tiles.append((name, img.copy(140, 300, 340, 360)))

tw, th = 340, 360
out = QImage(tw * len(tiles), th + 26, QImage.Format_ARGB32_Premultiplied)
out.fill(QColor(245, 245, 245))
p = QPainter(out)
for i, (name, im) in enumerate(tiles):
    p.drawImage(i * tw, 26, im)
    p.setPen(QColor(20, 20, 20))
    p.drawText(i * tw + 8, 18, name)
p.end()
out = out.scaled(int(out.width() * 1.6), int(out.height() * 1.6))
out.save(os.path.join(OUT, "arm_frames.png"))
print("ok", OUT)