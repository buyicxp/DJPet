"""检查托盘菜单项，并验证"重新加载音频"能换掉采集实例。"""
import sys
import time

sys.path.insert(0, r"D:\DJPet\src")
from PySide6.QtWidgets import QApplication, QSystemTrayIcon  # noqa: E402

app = QApplication([])
import petwindow  # noqa: E402

w = petwindow.DJPet()
old_gm = w.game_mode
w._ensure_tray()
if w.tray is None:
    print("托盘不可用，跳过菜单检查")
else:
    print("托盘菜单:", [a.text() for a in w._tray_menu.actions() if a.text()])

time.sleep(2.0)
a0 = w.audio
print("重建前 心跳=%.1fs" % (time.time() - a0.last_tick))
w._reload_audio()
a1 = w.audio
print("已换实例:", a1 is not a0)
time.sleep(3.0)
print("重建后 心跳=%.1fs alive=%s mode=%s" % (time.time() - a1.last_tick,
                                              a1.is_alive(), a1.mode))
w.set_game_mode(old_gm, save=False)
a1.stop()
app.quit()