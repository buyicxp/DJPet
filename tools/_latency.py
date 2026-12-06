"""实测「声音真正响」到「引擎判定 kick」的延迟。"""
import os
import sys
import time
import wave
import winsound

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import audio_engine as AE

RATE = 48000
BPM = 128.0
PER = 60.0 / BPM
DUR = 16.0
PATH = os.path.join(os.path.dirname(__file__), "..", "assets", "_click.wav")


def make_click():
    n = int(RATE * DUR)
    y = np.zeros(n, dtype=np.float32)
    t = 0.0
    k = 0
    while t < DUR - 0.2:
        i0 = int(t * RATE)
        m = int(RATE * 0.09)
        tt = np.arange(m) / RATE
        # 低频 kick：60Hz 衰减正弦 + 一点点点击
        env = np.exp(-tt * 26.0)
        body = np.sin(2 * np.pi * (52.0 + 40.0 * np.exp(-tt * 40.0)) * tt) * env
        y[i0:i0 + m] += (body * 0.85).astype(np.float32)[:max(0, min(m, n - i0))]
        k += 1
        t = k * PER
    y = np.clip(y, -1, 1)
    with wave.open(PATH, "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(RATE)
        f.writeframes((y * 32000).astype(np.int16).tobytes())


def main():
    make_click()
    eng = AE.AudioEngine()
    eng.start()
    for _ in range(30):
        if eng.mode in ("loopback", "mic"):
            break
        time.sleep(0.1)
    print("mode", eng.mode, "rate", eng._rate)
    time.sleep(0.6)
    eng.drain()

    t0 = time.time()
    winsound.PlaySound(PATH, winsound.SND_FILENAME | winsound.SND_ASYNC)
    hits = []
    end = t0 + DUR - 1.0
    while time.time() < end:
        for kind, _info in eng.drain():
            if kind == "kick":
                hits.append(time.time())
        time.sleep(0.005)
    winsound.PlaySound(None, 0)
    eng.stop()

    offs = []
    deltas = []
    for h in hits:
        d = (h - t0) % PER
        offs.append(d)
        k = round((h - t0) / PER)
        deltas.append((h - t0) - k * PER)
    offs = np.asarray(offs)
    deltas = np.asarray(deltas)
    if offs.size:
        # 圆均值
        ang = offs / PER * 2 * np.pi
        mean = np.arctan2(np.sin(ang).mean(), np.cos(ang).mean()) / (2 * np.pi) * PER
        mean = mean % PER
        print("hits", len(hits), "period", round(PER, 4))
        print("offset mean %.1f ms  median %.1f ms  std %.1f ms" % (
            mean * 1000, np.median(offs) * 1000, offs.std() * 1000))
        print("nearest-grid delta median %.1f ms  std %.1f ms" % (
            np.median(deltas) * 1000, deltas.std() * 1000))
        print("offsets(ms)", np.round(np.sort(offs) * 1000).astype(int).tolist())


if __name__ == "__main__":
    main()