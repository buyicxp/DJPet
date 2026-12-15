"""截设置面板 + 奶龙窗口，验证第三套皮肤的按钮排版和实际渲染。"""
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
w.set_skin("nailong")
app.processEvents()

# 窗口本体：连着抓几帧，看呼吸/动作
for i in range(3):
    time.sleep(0.5)
    app.processEvents()
    print("frame", i, "skin", w.skin, "glasses", w.glasses_on)
    w.grab().save(os.path.join(OUT, "win_nailong_%d.png" % i))

d = SettingsDialog(w)
d.move(80, 80)
d.show()
app.processEvents()
time.sleep(0.4)
app.processEvents()
print("panel size", d.size().width(), d.size().height(), "buttons", list(d.skin_btns))
d.grab().save(os.path.join(OUT, "panel_three.png"))

d.close()
w.close()
print("done")
