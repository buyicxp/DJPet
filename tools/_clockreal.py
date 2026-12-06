"""实机：播 128BPM 的 click，看爪子实际按下的时刻是不是锁在拍网格上。"""
import os
import sys
import time
import winsound

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import numpy as np
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication

import petwindow as PW

PER = 60.0 / 128.0
WAV = os.path.join(os.path.dirname(__file__), "..", "assets", "_click.wav")


def main():
    app = QApplication(sys.argv)
    w = PW.DJPet()
    try:
        w.hide()
    except Exception:
        pass
    hits = []
    orig = w._strike

    def spy(side, name, dur=0.30, **kw):
        ok = orig(side, name, dur)
        if ok:
            hits.append(time.time())
        return ok

    w._strike = spy

    time.sleep(1.2)
    t0 = time.time()
    winsound.PlaySound(WAV, winsound.SND_FILENAME | winsound.SND_ASYNC)

    QTimer.singleShot(13000, app.quit)
    app.exec()
    winsound.PlaySound(None, 0)

    arr = np.asarray(hits)
    arr = arr[arr > t0 + 4.0]          # 跳过开头 BPM 还没锁上的几拍
    if arr.size < 4:
        print("hits", arr.size)
        return
    off = (arr - t0) % PER
    ang = off / PER * 2 * np.pi
    mean = (np.arctan2(np.sin(ang).mean(), np.cos(ang).mean()) / (2 * np.pi) * PER) % PER
    dev = ((off - mean + PER / 2) % PER) - PER / 2
    print("hits", arr.size, "rate %.2f/s" % (arr.size / 9.0))
    print("phase %.0f ms   jitter std %.1f ms   p90 %.1f ms" % (
        mean * 1000, dev.std() * 1000, np.percentile(np.abs(dev), 90) * 1000))
    ivs = np.diff(arr)
    print("interval median %.0f ms (period %.0f)" % (np.median(ivs) * 1000, PER * 1000))


if __name__ == "__main__":
    main()