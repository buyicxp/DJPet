"""尾巴动作检查：整窗 + 台面，尾巴在不同 k 下的样子（看会不会断/穿模）"""
import sys
sys.path.insert(0, r"D:\DJPet\src")
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QSettings
import config as C

app = QApplication(sys.argv)
qs = QSettings("DJPet", "DJPet")
BACKUP = {k: qs.value(k) for k in ("size", "beat_lat", "glasses", "skin")}

C.apply_scale(820.0)
from petwindow import DJPet
from config import PADS

w = DJPet()
C.apply_scale(820.0)
w.resize(int(round(C.WIN_W)), int(round(C.WIN_H)))
w.show()
try:
    w.audio.stop()
except Exception:
    pass
w.timer.stop()
w.level = 0.7
w.energy = 0.6
w.mood = "groove"
w.halo = 0.4
w.pulse = 0.6
w.led = [0.9, 0.75, 0.6, 0.45, 0.32, 0.2, 0.12, 0.06]
w.spin = 0.7
w.light_ph = 2.0
w.flash = {}
w.decor = {}
w.set_skin("shiba")

for key in ("R7", "R8"):
    for i, k in enumerate((0.35, 0.7, 1.0)):
        for s in ("L", "R"):
            w.hands[s].update({"target": None, "press": 0.0, "w": 0.0})
        w.tail.update({"target": key, "k": k, "_lit": False})
        w.flash = {key: 0.6}
        w.repaint()
        app.processEvents()
        w.grab().toImage().save(r"D:\DJPet\tools\_out\tail_%s_%02d.png" % (key, int(k * 100)))
print("ok")

for k, v in BACKUP.items():
    if v is None:
        qs.remove(k)
    else:
        qs.setValue(k, v)
qs.sync()
print("restored", {k: qs.value(k) for k in ("size", "beat_lat", "glasses", "skin")})