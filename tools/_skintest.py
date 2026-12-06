"""验证形象切换：整窗截图 + 设置面板截图（结束前把 QSettings 还原）"""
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
from settings import SettingsDialog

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
w.energy = 0.75
w.mood = "groove"
w.halo = 0.6
w.pulse = 0.8
w.led = [0.9, 0.75, 0.6, 0.45, 0.32, 0.2, 0.12, 0.06]
w.spin = 0.7
w.light_ph = 2.0
w.flash = {}
w.decor = {}


def shot(name):
    w.repaint()
    app.processEvents()
    img = w.grab().toImage()
    img.save(r"D:\DJPet\tools\_out\%s.png" % name)
    return img


for key in ("cat", "shiba"):
    w.set_skin(key)
    for s in ("L", "R"):
        w.hands[s].update({"target": None, "press": 0.0, "w": 0.0})
    w.tail.update({"target": None, "k": 0.0})
    img = shot("skin_" + key)
    print(key, img.width(), img.height(), "rig=", type(w.rig).__name__, "glasses=", w.rig.glasses)

# 设置面板（黑猫选中态）
w.set_skin("cat")
dlg = SettingsDialog(w)
dlg.move(40, 40)
dlg.show()
app.processEvents()
dlg.grab().save(r"D:\DJPet\tools\_out\skin_settings.png")
print("panel", dlg.width(), dlg.height())

# 还原用户设置
for k, v in BACKUP.items():
    if v is None:
        qs.remove(k)
    else:
        qs.setValue(k, v)
qs.sync()
print("restored", {k: qs.value(k) for k in ("size", "beat_lat", "glasses", "skin")})