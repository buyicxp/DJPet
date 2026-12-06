"""验证看门狗：线程假死时能否自动重建，游戏模式下不打扰。"""
import sys
import time

sys.path.insert(0, r"D:\DJPet\src")
from PySide6.QtWidgets import QApplication  # noqa: E402

app = QApplication([])
import petwindow  # noqa: E402


class Dead:
    _paused = False

    def __init__(self):
        self.last_tick = time.time() - 99.0
        self.age = 0
        self.stopped = False

    def is_alive(self):
        return True

    def _log(self, m):
        print("  log:", m)

    def stop(self):
        self.stopped = True


w = petwindow.DJPet()
try:
    old = w.audio
    try:
        old.stop()
    except Exception:
        pass
    d = Dead()
    w.audio = d
    w._watch_audio()
    print("卡死重建:", d.stopped, "->", type(w.audio).__name__)
    newone = w.audio

    # 冷却期内不再重建
    w.audio = d2 = Dead()
    w._watch_audio()
    print("冷却期内保持:", w.audio is d2)

    # 游戏模式不重建
    w._audio_restart_at = 0.0
    w.game_mode = True
    w.audio = d3 = Dead()
    w._watch_audio()
    print("游戏模式保持:", w.audio is d3)

    # 暂停态不重建
    w.game_mode = False
    w._audio_restart_at = 0.0
    d4 = Dead()
    d4.last_tick = time.time()
    d4._paused = True
    w.audio = d4
    w._watch_audio()
    print("暂停态保持:", w.audio is d4)

    try:
        newone.stop()
    except Exception:
        pass
finally:
    try:
        w.audio.stop()
    except Exception:
        pass
print("done")
