"""验证游戏模式：默认勾选 -> 启动即隐藏、停动画、停采集；切回来要能恢复。"""
import sys
import time

sys.path.insert(0, r"D:\DJPet\src")
from PySide6.QtWidgets import QApplication

app = QApplication(sys.argv)
import config as C  # noqa: E402

C.apply_scale(418.0)
from petwindow import DJPet  # noqa: E402

w = DJPet()
app.processEvents()
print("配置里的 game_mode =", w.game_mode)

w.boot()
app.processEvents()
print("boot 后   visible=%s timer=%s audio_alive=%s tray=%s"
      % (w.isVisible(), w.timer.isActive(), w.audio.is_alive(), w.tray is not None))

w.set_game_mode(False, save=False)
app.processEvents()
time.sleep(0.6)
print("退出游戏模式 visible=%s timer=%s audio_alive=%s tray_shown=%s"
      % (w.isVisible(), w.timer.isActive(), w.audio.is_alive(),
         bool(w.tray and w.tray.isVisible())))

w.set_game_mode(True, save=False)
app.processEvents()
time.sleep(0.3)
print("再进游戏模式 visible=%s timer=%s audio_alive=%s tray_shown=%s"
      % (w.isVisible(), w.timer.isActive(), w.audio.is_alive(),
         bool(w.tray and w.tray.isVisible())))

w.set_game_mode(False, save=False)
app.processEvents()
time.sleep(0.6)
print("再退出       visible=%s timer=%s audio_alive=%s"
      % (w.isVisible(), w.timer.isActive(), w.audio.is_alive()))

try:
    w.close()
except Exception:
    pass
app.processEvents()
print("done")