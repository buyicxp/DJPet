"""验证"音源"钉死/跟随：播放到某台设备，看引擎能不能收到。
用法: python tools\_pintest.py "<音源名,空=跟随默认>" <播放到的设备索引> [秒]
"""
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


def main():
    src = sys.argv[1] if len(sys.argv) > 1 else ""
    dev = int(sys.argv[2]) if len(sys.argv) > 2 else 15
    secs = float(sys.argv[3]) if len(sys.argv) > 3 else 1.6
    e = AudioEngine(source=src)
    e.start()
    time.sleep(1.8)
    pk = play(dev, secs, e)
    time.sleep(0.2)
    print("source=%r out_dev=%d bound=%r mode=%s peak_level=%.3f"
          % (src, dev, e.bound_name, e.mode, pk))
    e.stop()
    time.sleep(0.5)


if __name__ == "__main__":
    main()