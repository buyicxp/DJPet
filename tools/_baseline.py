"""形象基线：离屏渲染一只猫（不经过 DJPet，避免 QSettings 干扰），用于改动前后逐像素比对。"""
import sys, os
sys.path.insert(0, r"D:\DJPet\src")
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QImage, QPainter, QColor
from PySide6.QtCore import Qt
import config as C

app = QApplication(sys.argv)

OUT = sys.argv[1] if len(sys.argv) > 1 else r"D:\DJPet\tools\_out"
os.makedirs(OUT, exist_ok=True)

from catrig import CatRig

C.apply_scale(820.0)
W, H = 520, 560


def render(rig, glasses, mood_set, path):
    rig.u = C.U
    rig.glasses = glasses
    # 固定一套姿态，保证可复现
    rig.breath = 0.6
    rig.sway = 0.35
    rig.lean = 0.15
    rig.tilt = 0.03
    rig.energy = 0.62
    rig.eye_open, rig.pupil, rig.ear_droop, rig.ear_perk = mood_set
    rig.gaze = (0.25, -0.1)
    rig.eye_arc = 0.0
    rig.blink = 0.0
    rig.wink = 0.0
    rig.ear_l, rig.ear_r = 0.4, 0.15
    img = QImage(W, H, QImage.Format_ARGB32_Premultiplied)
    img.fill(QColor(38, 38, 44))
    pr = QPainter(img)
    pr.setRenderHint(QPainter.Antialiasing, True)
    pr.setRenderHint(QPainter.SmoothPixmapTransform, True)
    # 把 820 窗口坐标平移到画布中心
    pr.translate(W * 0.5 - C.CX, 40 - (C.DECK_TOP if C.DECK_TOP < 0 else 0))
    rig.draw_body(pr)
    rig.draw_tail(pr)
    for sgn, side in ((-1.0, "L"), (1.0, "R")):
        rig.draw_arm(pr, sgn, (C.CX + sgn * 118.0, 470.0), 0.0)
    pr.end()
    img.save(path)
    return path


MOODS = {
    "groove": (1.02, 1.00, 0.10, 0.00),
    "drop": (1.26, 0.62, 0.00, 0.72),
    "sleep": (1.00, 1.30, 0.95, 0.00),
}

for name, ms in MOODS.items():
    render(CatRig(), True, ms, os.path.join(OUT, "cat_%s_g.png" % name))
    render(CatRig(), False, ms, os.path.join(OUT, "cat_%s_n.png" % name))

# 大图方便肉眼看
C.apply_scale(820.0)
print("ok", OUT)