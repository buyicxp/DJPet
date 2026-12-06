"""用真实注册表状态渲染一次设置面板，确认柴犬回到锁定态。"""
import sys

sys.path.insert(0, r"D:\DJPet\src")
from PySide6.QtCore import QPoint  # noqa: E402
from PySide6.QtGui import QColor, QImage, QPainter  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

app = QApplication([])
import petwindow  # noqa: E402

w = petwindow.DJPet()
print("skin=%s locked_shiba=%s game_mode=%s" % (w.skin, w.skin_locked("shiba"), w.game_mode))
w.open_settings()
d = w.dlg
print("面板复选框 =", d.chk_game.isChecked())
for _ in range(6):
    app.processEvents()
img = QImage(d.size(), QImage.Format_ARGB32_Premultiplied)
img.fill(QColor(20, 20, 20))
pr = QPainter(img)
d.render(pr, QPoint(0, 0))
pr.end()
img.save(r"D:\DJPet\tools\_out\panel_locked_real.png")
print("saved", img.width(), "x", img.height())
try:
    w.audio.stop()
except Exception:
    pass
app.quit()
