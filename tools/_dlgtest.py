import sys
sys.path.insert(0, r"D:\DJPet\src")
from PySide6.QtWidgets import QApplication
import config as C
app = QApplication(sys.argv)

class Dummy:
    def apply_size(self, v):
        print("apply_size", v)

import settings
d = settings.SettingsDialog(Dummy())
d.show()
d.grab().save(r"D:\DJPet\assets\_dlg.png")
print("ok", C.TABLE_W, round(C.WIN_W), round(C.WIN_H))
