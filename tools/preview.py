"""离线渲染几帧，用来检查形象（不启动窗口）。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QImage, QPainter, QPixmap, QGuiApplication

import config as C
from catrig import CatRig

app = QGuiApplication(sys.argv)
deck = QPixmap(C.TABLE_IMG)
W, H = int(C.WIN_W), int(C.WIN_H)

def _pad(name):
    if name == "JOGL":
        x, y = C.JOG_L
    elif name == "JOGR":
        x, y = C.JOG_R
    else:
        x, y = C.PADS[name]
    return (x * C.TABLE_W, C.DECK_TOP + y * C.TABLE_H)


states = [
    ("待机", dict(lean=0.0, sway=0.0, tilt=0.0, breath=0.3, arm=None, tail=None)),
    ("左手", dict(lean=-0.25, sway=0.3, tilt=-0.06, breath=-0.4, arm=("L", "L5"), tail=None)),
    ("右手", dict(lean=0.25, sway=-0.3, tilt=0.07, breath=0.2, arm=("R", "R2"), tail=None)),
    ("尾巴", dict(lean=0.0, sway=0.2, tilt=0.02, breath=0.5, arm=None, tail=("R", "R7", 1.0))),
]

strip = QImage(W * len(states), H, QImage.Format_ARGB32_Premultiplied)
strip.fill(QColor(52, 58, 68))
sp = QPainter(strip)
sp.setRenderHint(QPainter.Antialiasing, True)

for i, (name, st) in enumerate(states):
    rig = CatRig()
    rig.breath = st["breath"]
    rig.lean = st["lean"]
    rig.sway = st["sway"]
    rig.tilt = st["tilt"]
    rig.energy = 0.4
    rig.gaze = (0.25 * st["lean"], 0.1)

    sp.save()
    sp.translate(i * W, 0)
    sp.setClipRect(0, 0, W, H)

    rig.draw_body(sp)
    sp.drawPixmap(QRectF(0, C.DECK_TOP, C.TABLE_W, C.TABLE_H), deck, QRectF(deck.rect()))
    tgt = st["tail"]
    if tgt:
        rig.draw_tail(sp, target=_pad(tgt[1]), k=tgt[2], press=1.0)
    else:
        rig.draw_tail(sp)
    for sgn, side in ((-1.0, "L"), (1.0, "R")):
        arm = st["arm"]
        if arm and arm[0] == side:
            rig.draw_arm(sp, sgn, _pad(arm[1]), press=1.0)
        else:
            rig.draw_arm(sp, sgn, _pad(("JOGL" if side == "L" else "JOGR")), press=0.0)
    sp.restore()

sp.end()
out = os.path.join(C.ASSETS, "_preview.png")
strip.save(out)
print("saved", out, strip.width(), strip.height())