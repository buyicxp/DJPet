"""验证「再来一只」开关：勾上拉起第 2 只、取消把它收掉。"""
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.argv[0] = os.path.join(ROOT, "src", "main.py")   # 让 _spawn_slot 起对文件
os.environ["DJPET_SLOT"] = "1"

from PySide6.QtWidgets import QApplication  # noqa: E402

from petwindow import DJPet  # noqa: E402

app = QApplication(sys.argv)
w = DJPet(slot=1)
w.boot()
app.processEvents()

print("before:", w.slot_alive(2), w.dual_state())

w.set_dual(True)
for _ in range(60):
    app.processEvents()
    time.sleep(0.1)
    if w.slot_alive(2):
        break
print("after on:", w.slot_alive(2), w.dual_state())

time.sleep(1.0)
app.processEvents()

w.set_dual(False)
for _ in range(60):
    app.processEvents()
    time.sleep(0.1)
    if not w.slot_alive(2):
        break
print("after off:", w.slot_alive(2), w.dual_state())

w.close()
print("done")