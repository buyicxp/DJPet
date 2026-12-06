import sys
sys.path.insert(0, r"D:\DJPet\src")
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QImage, QPainter
import config as C, catrig

app = QApplication(sys.argv)
U = 1.6
C.U = U
C.CH = 226.0 * U
C.CX = 130.0 * U
C.BASE_Y = 240.0 * U
C.DECK_TOP = 240.0 * U

MOODS = [
    ("chill", dict(eye_open=0.58, pupil=1.18, ear_droop=0.55, ear_perk=0.0, eye_arc=0.0, blink=0.0)),
    ("groove", dict(eye_open=1.0, pupil=1.0, ear_droop=0.12, ear_perk=0.0, eye_arc=0.0, blink=0.0)),
    ("hype", dict(eye_open=1.10, pupil=0.86, ear_droop=0.0, ear_perk=0.45, eye_arc=0.0, blink=0.0)),
    ("hype+笑", dict(eye_open=1.10, pupil=0.86, ear_droop=0.0, ear_perk=0.45, eye_arc=1.0, blink=0.0)),
    ("drop", dict(eye_open=1.20, pupil=0.70, ear_droop=0.0, ear_perk=0.62, eye_arc=0.0, blink=0.0)),
    ("眨眼", dict(eye_open=1.0, pupil=1.0, ear_droop=0.12, ear_perk=0.0, eye_arc=0.0, blink=0.9)),
]

W, H = int(300 * U), int(260 * U)
tiles = []
for name, p in MOODS:
    img = QImage(W, H, QImage.Format_ARGB32)
    img.fill(0)
    pr = QPainter(img)
    pr.setRenderHint(QPainter.Antialiasing, True)
    rig = catrig.CatRig()
    rig.u = U
    rig.energy = 0.6
    for k2, v2 in p.items():
        setattr(rig, k2, v2)
    rig.draw_body(pr)
    pr.end()
    img.save(rf"D:\DJPet\assets\_mood_{name}.png")
    tiles.append((name, img))
print("saved", len(tiles))