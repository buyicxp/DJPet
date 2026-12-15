"""奶龙不甩尾巴：确认打拍子的那一下改成手去按。"""
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.argv[0] = os.path.join(ROOT, "src", "main.py")
os.environ["DJPET_SLOT"] = "1"

from PySide6.QtWidgets import QApplication  # noqa: E402

from petwindow import DJPet  # noqa: E402

OUT = os.path.join(ROOT, "tools", "_out")
app = QApplication(sys.argv)
w = DJPet(slot=1)
w.boot()
w.set_skin("nailong")
app.processEvents()

w._tail_strike("R4")
print("tail target:", repr(w.tail["target"]), "| right hand:", repr(w.hands["R"]["target"]))
for i in range(8):
    app.processEvents()
    time.sleep(0.035)
w.grab().save(os.path.join(OUT, "hand_strike.png"))

w._tail_strike("L3")
print("tail target:", repr(w.tail["target"]), "| left hand:", repr(w.hands["L"]["target"]))
for i in range(8):
    app.processEvents()
    time.sleep(0.035)
w.grab().save(os.path.join(OUT, "hand_strike2.png"))
w.close()
print("done")
