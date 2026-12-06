"""验证采集暂停/恢复：暂停时收不到声音，恢复后立刻能收。"""
import sys
import time

import numpy as np
import pyaudiowpatch as pyaudio

sys.path.insert(0, r"D:\DJPet\src")
from audio_engine import AudioEngine  # noqa: E402


def play(dev, secs, eng):
    pa = pyaudio.PyAudio()
    s = pa.open(format=pyaudio.paFloat32, channels=2, rate=48000, output=True,
                output_device_index=dev, frames_per_buffer=1024)
    n = int(48000 * 0.3)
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


e = AudioEngine()
e.start()
time.sleep(2.0)
print("正常  ->", "%.3f" % play(15, 1.2, e))

e.pause()
time.sleep(1.0)
print("暂停中->", "%.3f" % play(15, 1.2, e))

e.resume()
time.sleep(1.2)
print("恢复  ->", "%.3f" % play(15, 1.2, e))

e.stop()
time.sleep(0.4)