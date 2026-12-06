"""实测解锁彩蛋：真实 PetWindow + 真实 SettingsDialog，逐步点按钮并截图（结束还原 QSettings）"""
import sys
sys.path.insert(0, r"D:\DJPet\src")
from PySide6.QtWidgets import QApplication, QPushButton
from PySide6.QtCore import QSettings
import config as C

app = QApplication(sys.argv)
qs = QSettings("DJPet", "DJPet")
KEYS = ("size", "beat_lat", "glasses", "skin", "unlock_shiba", "glasses_shiba")
BACKUP = {k: qs.value(k) for k in KEYS}

C.apply_scale(820.0)
from petwindow import DJPet
from settings import SettingsDialog

w = DJPet()
try:
    w.audio.stop()
except Exception:
    pass
w.timer.stop()

# 造一个"刚装好"的状态：黑猫 + 赤柴锁着
w.unlocked["shiba"] = False
w.skin = "cat"
w.rig = w._rig_for("cat")

dlg = SettingsDialog(w)
dlg.move(40, 40)
dlg.show()
app.processEvents()


def shot(name):
    for _ in range(3):
        app.processEvents()
    dlg.grab().save(r"D:\DJPet\tools\_out\%s.png" % name)
    print("shot", name)


def press(text):
    for b in dlg._ov.findChildren(QPushButton):
        if b.text() == text:
            b.click()
            return True
    print("!! button not found:", text)
    return False


shot("u1_locked")
print("locked?", w.skin_locked("shiba"), "btn texts", [b.text() for b in dlg._ov.findChildren(QPushButton)])

dlg.skin_btns["shiba"].click()          # 点锁
shot("u2_ask1")
print("btns", [b.text() for b in dlg._ov.findChildren(QPushButton)])

press("可以的")
shot("u3_ask2")
print("btns", [b.text() for b in dlg._ov.findChildren(QPushButton)])

press("骗你的")
shot("u4_555")

# 等那句 555 自己消失
import time
t0 = time.time()
while time.time() - t0 < 1.4:
    app.processEvents()
    time.sleep(0.02)
shot("u5_unlocked")
print("after: skin=", w.skin, "locked=", w.skin_locked("shiba"),
      "reg unlock=", qs.value("unlock_shiba"), "checked=", dlg.skin_btns["shiba"].isChecked(),
      "overlay=", dlg._ov.isVisible())

for k, v in BACKUP.items():
    if v is None or v == "":
        qs.remove(k)
    else:
        qs.setValue(k, v)
qs.sync()
print("restored", {k: qs.value(k) for k in KEYS})