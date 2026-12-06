"""离屏渲染设置面板：缩略图 / 锁定态 / 解锁彩蛋的每一步。"""
import sys
sys.path.insert(0, r"D:\DJPet\src")
from PySide6.QtCore import QPoint
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QImage, QPainter, QColor

app = QApplication(sys.argv)
import config as C
C.apply_scale(820.0)
import settings as S

OUT = r"D:\DJPet\tools\_out"


class FakePet:
    def __init__(self, skin="cat", locked=True):
        self.skin = skin
        self.locked = {"shiba": locked}
        self.beat_lat = 0.085
        self.glasses_on = True
        self.glasses_map = {"cat": False, "shiba": True}
        self.audio_src = ""
        self.audio = None
        self.game_mode = True

    def set_game_mode(self, on):
        self.game_mode = bool(on)

    def set_audio_source(self, name):
        self.audio_src = name

    class rig:
        glasses = True

    class cfg:
        @staticmethod
        def value(_k, d=None):
            return d

        @staticmethod
        def setValue(*_a, **_k):
            pass

    def skin_locked(self, key):
        return bool(self.locked.get(key, False))

    def unlock_skin(self, key):
        self.locked[key] = False

    def apply_size(self, *_a):
        pass

    def set_glasses(self, *_a):
        pass

    def set_skin(self, key):
        self.skin = key


def shot(dlg, name):
    for _ in range(4):
        app.processEvents()
    img = QImage(dlg.size(), QImage.Format_ARGB32_Premultiplied)
    img.fill(QColor(20, 20, 20))
    pr = QPainter(img)
    dlg.render(pr, QPoint(0, 0))
    pr.end()
    p = OUT + "\\" + name
    img.save(p)
    print("saved", name)


# 1) 常规态（都解锁）
p = FakePet(skin="shiba", locked=False)
d = S.SettingsDialog(p)
d.show()
shot(d, "settings_thumb.png")

# 2) 锁定态
p2 = FakePet(skin="cat", locked=True)
d2 = S.SettingsDialog(p2)
d2.show()
shot(d2, "settings_locked.png")

# 3) 点锁 -> 第一问
d2._on_skin("shiba")
shot(d2, "settings_ask1.png")

# 4) 可以 -> 第二问
d2._unlock_yes()
shot(d2, "settings_ask2.png")

# 5) 骗你的 -> 555 那句
d2._unlock_lie()
shot(d2, "settings_ask3.png")

# 6) 解锁完成
d2._finish_unlock()
shot(d2, "settings_unlocked.png")
print("state", p2.skin, p2.locked, d2.skin_btns["shiba"].isChecked())