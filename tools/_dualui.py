"""截设置面板，验证「再来一只」这一行的显示与点击。"""
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.argv[0] = os.path.join(ROOT, "src", "main.py")
os.environ["DJPET_SLOT"] = "1"

from PySide6.QtWidgets import QApplication  # noqa: E402

from petwindow import DJPet  # noqa: E402
from settings import SettingsDialog  # noqa: E402

OUT = os.path.join(ROOT, "tools", "_out")
os.makedirs(OUT, exist_ok=True)

app = QApplication(sys.argv)
w = DJPet(slot=1)
w.boot()
app.processEvents()

d = SettingsDialog(w)
d.move(80, 80)
d.show()
app.processEvents()
time.sleep(0.3)
app.processEvents()
print("初始:", d.chk_dual.isChecked(), d.lbl_dual.text(), "size", d.size().width(), d.size().height())
d.grab().save(os.path.join(OUT, "panel_dual_off.png"))

d.chk_dual.setChecked(True)          # 相当于用户点了一下
for _ in range(60):
    app.processEvents()
    time.sleep(0.1)
    if w.slot_alive(2):
        break
time.sleep(1.2)
app.processEvents()
d._sync_dual()
app.processEvents()
print("勾选后:", d.chk_dual.isChecked(), d.lbl_dual.text(), "第二只在跑:", w.slot_alive(2))
d.grab().save(os.path.join(OUT, "panel_dual_on.png"))

d.chk_dual.setChecked(False)
for _ in range(60):
    app.processEvents()
    time.sleep(0.1)
    if not w.slot_alive(2):
        break
app.processEvents()
print("取消后:", d.chk_dual.isChecked(), d.lbl_dual.text(), "第二只在跑:", w.slot_alive(2))

d.close()
w.set_dual(False, save=True)
w.close()
print("done")