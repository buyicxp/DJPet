"""验证设置面板：形象按钮 + 每个形象各记一份墨镜开关"""
import sys
sys.path.insert(0, r"D:\DJPet\src")
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QSettings
import config as C

app = QApplication(sys.argv)
qs = QSettings("DJPet", "DJPet")
BACKUP = {k: qs.value(k) for k in ("size", "beat_lat", "glasses", "skin",
                                    "glasses_shiba", "glasses_kuroshiba")}

C.apply_scale(820.0)
from petwindow import DJPet
from settings import SettingsDialog

w = DJPet()
w.timer.stop()
try:
    w.audio.stop()
except Exception:
    pass
dlg = SettingsDialog(w)
w.dlg = dlg          # 模拟“面板已打开”的真实路径
dlg.show()
app.processEvents()


def report(tag):
    print("%-22s skin=%-10s rig=%-12s glasses=%-5s checkbox=%-5s label=%s"
          % (tag, w.skin, type(w.rig).__name__, w.rig.glasses,
             dlg.chk_glasses.isChecked(), dlg.lbl_glasses.text()))


report("start")
for key in ("shiba", "kuroshiba", "cat"):
    dlg.skin_btns[key].click()
    app.processEvents()
    report("click " + key)

# 手动给赤柴开墨镜，然后切走再切回
dlg.skin_btns["shiba"].click()
dlg.chk_glasses.setChecked(True)
app.processEvents()
report("shiba + glasses on")
dlg.skin_btns["cat"].click()
report("back to cat")
dlg.skin_btns["shiba"].click()
report("back to shiba")

for k, v in BACKUP.items():
    if v is None:
        qs.remove(k)
    else:
        qs.setValue(k, v)
qs.sync()
print("restored", {k: qs.value(k) for k in ("size", "beat_lat", "glasses", "skin",
                                           "glasses_shiba", "glasses_kuroshiba")})