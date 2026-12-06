"""量一下采集线程有没有落后：已处理样本对应的时间 vs 墙钟。"""
import os
import sys
import time
import winsound

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import audio_engine as AE

PATH = os.path.join(os.path.dirname(__file__), "..", "assets", "_click.wav")


def main():
    eng = AE.AudioEngine()
    cnt = [0]
    orig = eng._process

    def wrapped(x, now=None):
        cnt[0] += x.size
        return orig(x, now)

    eng._process = wrapped
    eng.start()
    for _ in range(30):
        if eng.mode in ("loopback", "mic"):
            break
        time.sleep(0.1)
    print("mode", eng.mode, "rate", eng._rate, "N", AE.N)
    time.sleep(1.0)
    winsound.PlaySound(PATH, winsound.SND_FILENAME | winsound.SND_ASYNC)
    t = time.time()
    c0 = cnt[0]
    for i in range(10):
        time.sleep(1.0)
        el = time.time() - t
        got = (cnt[0] - c0) / eng._rate
        print("elapsed %.2f  captured %.2f  lag %+.3f s" % (el, got, el - got))
    winsound.PlaySound(None, 0)
    eng.stop()


if __name__ == "__main__":
    main()