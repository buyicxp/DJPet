"""复现：反复暂停/恢复 + 切音源，看采集线程会不会卡死。"""
import sys
import time

import numpy as np
import pyaudiowpatch as pyaudio

sys.path.insert(0, r"D:\DJPet\src")
from audio_engine import AudioEngine  # noqa: E402

DEVS = ["", "Q27G4 (NVIDIA High Definition Audio)",
        "扬声器 (Realtek High Definition Audio)", ""]


def probe(dev, eng, secs=1.0):
    pa = pyaudio.PyAudio()
    try:
        s = pa.open(format=pyaudio.paFloat32, channels=2, rate=48000, output=True,
                    output_device_index=dev, frames_per_buffer=1024)
    except Exception as e:
        pa.terminate()
        return -1.0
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
print("起始", "%.3f" % probe(15, e), "tick=%.1f" % (time.time() - e.last_tick))

for i in range(int(sys.argv[1]) if len(sys.argv) > 1 else 12):
    e.set_source(DEVS[i % len(DEVS)])
    time.sleep(0.5)
    e.pause()
    time.sleep(0.4)
    e.resume()
    time.sleep(0.6)
    pk = probe(15, e, 0.8)
    print("轮%02d src=%-12s peak=%.3f tick=%.1f alive=%s"
          % (i, (DEVS[i % len(DEVS)] or "默认")[:12], pk,
             time.time() - e.last_tick, e.is_alive()))
    if not e.is_alive() or time.time() - e.last_tick > 8:
        print(">>> 卡住了")
        break

e.stop()
print("done")