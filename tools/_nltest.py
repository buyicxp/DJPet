"""奶龙皮肤离屏预览：身体 + 台面 + 两只手（可选尾巴甩到按键）。"""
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
os.makedirs(OUT, exist_ok=True)
app = QApplication(sys.argv)
C.apply_scale(372.0)

deck = QPixmap(C.TABLE_IMG)


def jog(side):
    x = 0.235 if side == "L" else 0.762
    return QPointF(x * C.TABLE_W, C.DECK_TOP + 0.318 * C.TABLE_H)


def rug(name):
    return QPointF(C.PADS[name][0] * C.TABLE_W, C.DECK_TOP + C.PADS[name][1] * C.TABLE_H)


def render(path, beat=False, tail_pad=None, scale=2, bg=(250, 249, 244),
           lpad=None, rpad=None):
    W, H = int(C.WIN_W * scale), int(C.WIN_H * scale)
    img = QImage(W, H, QImage.Format_ARGB32_Premultiplied)
    img.fill(QColor(*bg))
    pr = QPainter(img)
    pr.setRenderHints(QPainter.RenderHint.Antialiasing
                      | QPainter.RenderHint.SmoothPixmapTransform, True)
    pr.scale(scale, scale)

    rig = make_rig("nailong")
    rig.u = C.U
    rig.breath = 0.4
    rig.energy = 0.55 if beat else 0.2
    rig.eye_open = 1.0
    rig.glasses = False

    rig.draw_body(pr)
    pr.drawPixmap(QRectF(0, C.DECK_TOP, C.TABLE_W, C.TABLE_H), deck, QRectF(deck.rect()))

    if tail_pad:
        rig.draw_tail(pr, rug(tail_pad), 0.9, press=1.0)

    for sgn, side, pad in ((-1.0, "L", lpad), (1.0, "R", rpad)):
        target = rug(pad) if pad else jog(side)
        rig.draw_arm(pr, sgn, target, 0.0)
    pr.end()
    img.save(path)
    print(path)


render(os.path.join(OUT, "nl_rest.png"))
render(os.path.join(OUT, "nl_press.png"), beat=True, lpad="L1", rpad="R8")
render(os.path.join(OUT, "nl_press2.png"), beat=True, lpad="C5", rpad="C6")


