"""模拟用户操作：反复开关游戏模式 + 切换音源，然后放音检查采集是否还活着。"""
import sys
import threading
import time

import numpy as np
import pyaudiowpatch as pyaudio

sys.path.insert(0, r"D:\DJPet\src")
from PySide6.QtWidgets import QApplication  # noqa: E402

app = QApplication([])
import petwindow  # noqa: E402

DEVS = ["", "Q27G4 (NVIDIA High Definition Audio)",
        "扬声器 (Realtek High Definition Audio)",
        "扬声器 (HECATE G3无线版)"]

play_dev = int(sys.argv[1]) if len(sys.argv) > 1 else 16
rounds = int(sys.argv[2]) if len(sys.argv) > 2 else 8


def tone(dev, secs):
    try:
        pa = pyaudio.PyAudio()
        st = pa.open(format=pyaudio.paFloat32, channels=2, rate=48000, output=True,
                     frames_per_buffer=1024, output_device_index=dev)
        block = int(48000 * 0.5)
        for n in range(int(secs / 0.5)):
            t = (np.arange(block) + n * block) / 48000.0
            amp = 0.32 * (0.5 + 0.5 * np.sin(2 * np.pi * 2.0 * t))
            x = (amp * np.sin(2 * np.pi * 110 * t)).astype(np.float32)
            st.write(np.repeat(x.reshape(-1, 1), 2, axis=1).tobytes())
        st.stop_stream()
        st.close()
        pa.terminate()
    except Exception as e:
        print("tone err", e)


w = petwindow.DJPet()
old_gm = w.game_mode
old_src = w.audio_src
print("原状态 game_mode=%s src=%r" % (old_gm, old_src))
w.show()
time.sleep(1.0)

for i in range(rounds):
    name = DEVS[i % len(DEVS)]
    w.set_game_mode(True, save=False)
    time.sleep(0.35)
    w.set_game_mode(False, save=False)
    time.sleep(0.45)
    w.set_audio_source(name)
    time.sleep(0.5)
    a = w.audio
    print("轮%02d src=%-14s alive=%s 心跳=%.1fs"
          % (i, (name or "跟随默认")[:14], a.is_alive(), time.time() - a.last_tick))

# 恢复用户设置
w.set_audio_source(old_src)
w.set_game_mode(old_gm, save=False)
time.sleep(1.5)

th = threading.Thread(target=tone, args=(play_dev, 12.0), daemon=True)
th.start()
time.sleep(7.0)
lvl = w.audio.snapshot()[0]
print("放音后 level=%.3f 心跳=%.1fs mode=%s" % (lvl, time.time() - w.audio.last_tick, w.audio.mode))
time.sleep(3.0)
try:
    a = w.audio
    moved = abs(float(a.last_tick) - 0) > 0
    print("结束 level=%.3f 心跳=%.1fs alive=%s need_relaunch=%s"
          % (a.snapshot()[0], time.time() - a.last_tick, a.is_alive(), a.need_relaunch))
finally:
    w.audio.stop()
    app.quit()
print("done")