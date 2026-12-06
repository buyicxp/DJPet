"""验证运行中改"音源"不用重启：边跑边 set_source，看是否切过去。"""
import sys
import time

import numpy as np
import pyaudiowpatch as pyaudio

sys.path.insert(0, r"D:\DJPet\src")
from audio_engine import AudioEngine  # noqa: E402


def wait_quiet(eng, timeout=4.0):
    """等电平（EMA 平滑值）掉下来，免得上一段的余温被当成本段的结果。"""
    end = time.time() + timeout
    while time.time() < end:
        if eng.snapshot()[0] < 0.05:
            return True
        time.sleep(0.1)
    return False


def play(dev, secs, eng):
    pa = pyaudio.PyAudio()
    s = pa.open(format=pyaudio.paFloat32, channels=2, rate=48000, output=True,
                output_device_index=dev, frames_per_buffer=1024)
    n = int(48000 * 0.4)
    t = np.arange(n) / 48000.0
    tone = (0.32 * np.sin(2 * np.pi * 110 * t)).astype(np.float32)
    chunk = np.repeat(tone.reshape(-1, 1), 2, axis=1).ravel().tobytes()
    peak = 0.0
    end = time.time() + secs
    while time.time() < end:
        s.write(chunk)
        peak = max(peak, eng.snapshot()[0])
    s.stop_stream()
    s.close()
    pa.terminate()
    return peak


e = AudioEngine(source="")
e.start()
time.sleep(2.0)
wait_quiet(e); print("A 默认(音箱) 播15   ->", "%.3f" % play(15, 1.4, e), "bound", e.bound_name)

e.set_source("扬声器 (HECATE G3无线版)")
time.sleep(2.5)
wait_quiet(e); print("B 改钉耳机 播15     ->", "%.3f" % play(15, 1.4, e), "bound", e.bound_name)
wait_quiet(e); print("C 钉耳机 播16       ->", "%.3f" % play(16, 1.4, e), "bound", e.bound_name)

e.set_source("")
time.sleep(2.5)
wait_quiet(e); print("D 改回跟随 播15     ->", "%.3f" % play(15, 1.4, e), "bound", e.bound_name)

e.stop()
time.sleep(0.4)
