"""验证面板里"音源"按钮：点选 -> 回调 -> 文案更新。"""
import sys

sys.path.insert(0, r"D:\DJPet\src")
from PySide6.QtCore import QPoint
from PySide6.QtGui import QColor, QImage, QPainter
from PySide6.QtWidgets import QApplication

app = QApplication(sys.argv)
import config as C  # noqa: E402

C.apply_scale(820.0)
import settings as S  # noqa: E402


class FakePet:
    skin = "cat"
    beat_lat = 0.085
    glasses_on = True
    glasses_map = {"cat": True, "shiba": True}
    audio_src = ""
    audio = None

    class rig:
        glasses = True

    class cfg:
        @staticmethod
        def value(_k, d=None):
            return d

        @staticmethod
        def setValue(*_a, **_k):
            pass

    def skin_locked(self, _k):
        return False

    def unlock_skin(self, _k):
        pass

    def apply_size(self, *_a):
        pass

    def set_glasses(self, *_a):
        pass

    def set_skin(self, k):
        self.skin = k

    def set_audio_source(self, n):
        self.audio_src = n


p = FakePet()
d = S.SettingsDialog(p)
d.show()
app.processEvents()
print("初始:", repr(d.btn_src.text()), "| 设备:", d._src_names)

d._on_source("扬声器 (HECATE G3无线版)")
app.processEvents()
print("选耳机:", repr(d.btn_src.text()), "| pet:", repr(p.audio_src))

img = QImage(d.size(), QImage.Format_ARGB32_Premultiplied)
img.fill(QColor(20, 20, 20))
pr = QPainter(img)
d.render(pr, QPoint(0, 0))
pr.end()
img.save(r"D:\DJPet\tools\_out\settings_src_pin.png")
print("saved settings_src_pin.png")

d._on_source("")
app.processEvents()
print("回默认:", repr(d.btn_src.text()), "| pet:", repr(p.audio_src))