"""奶龙状态图：眯眼笑 / 眨眼 / 墨镜 / 打拍子抬手，检查各动作都没画崩。"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))

from PySide6.QtCore import QPointF, QRectF, Qt  # noqa: E402
from PySide6.QtGui import QColor, QImage, QPainter, QPixmap  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

import config as C  # noqa: E402
from skins import make_rig  # noqa: E402

OUT = os.path.join(ROOT, "tools", "_out")
app = QApplication(sys.argv)
C.apply_scale(372.0)
deck = QPixmap(C.TABLE_IMG)


def pad(name):
    return QPointF(C.PADS[name][0] * C.TABLE_W, C.DECK_TOP + C.PADS[name][1] * C.TABLE_H)


def jog(side):
    x = C.JOG_L[0] if side == "L" else C.JOG_R[0]
    return QPointF(x * C.TABLE_W, C.DECK_TOP + C.JOG_L[1] * C.TABLE_H)


STATES = [
    ("happy", dict(eye_arc=1.0, energy=0.7)),
    ("blink", dict(blink=1.0)),
    ("wink", dict(wink=1.0)),
    ("glasses", dict(glasses=True)),
    ("hit", dict(lefthit="L5", righthit="R5")),
]


def render(name, st):
    W, H = int(C.WIN_W * 2), int(C.WIN_H * 2)
    img = QImage(W, H, QImage.Format_ARGB32_Premultiplied)
    img.fill(QColor(250, 249, 244))
    pr = QPainter(img)
    pr.setRenderHints(QPainter.RenderHint.Antialiasing
                      | QPainter.RenderHint.SmoothPixmapTransform, True)
    pr.scale(2, 2)
    rig = make_rig("nailong")
    rig.u = C.U
    rig.breath, rig.energy = 0.4, 0.5
    rig.eye_open = 1.0
    rig.glasses = bool(st.get("glasses"))
    rig.eye_arc = st.get("eye_arc", 0.0)
    rig.blink = st.get("blink", 0.0)
    rig.wink = st.get("wink", 0.0)

    rig.draw_body(pr)
    pr.drawPixmap(QRectF(0, C.DECK_TOP, C.TABLE_W, C.TABLE_H), deck, QRectF(deck.rect()))
    rig.draw_tail(pr)
    for sgn, side in ((-1.0, "L"), (1.0, "R")):
        key = "lefthit" if side == "L" else "righthit"
        pos = pad(st[key]) if key in st else jog(side)
        rig.draw_arm(pr, sgn, pos, 0.8 if key in st else 0.0)
    pr.end()
    img.save(os.path.join(OUT, "st_%s.png" % name))
    print(name)


for n, s in STATES:
    render(n, s)

