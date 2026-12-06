"""离线验证拍点时钟：用假音频源放出精确 128BPM 的 kick，看爪子是不是踩在拍子上。"""
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from PySide6.QtWidgets import QApplication

import config as C
import petwindow as PW

PER = 60.0 / 128.0
LAT = 0.060          # 假装引擎比真实发声晚 60ms 才判定到


class FakeAudio:
    def __init__(self):
        self.t0 = time.time() + 0.5
        self.kicks = []
        self.last_det = 0.0
        self.i = 0

    def start(self):
        pass

    def stop(self):
        pass

    def snapshot(self):
        return 0.5, 0.5, 0.3, 0.2

    def tempo(self):
        return 128.0

    def beat_state(self):
        return self.last_det, 128.0

    def spectrum(self):
        return [0.6] * 8

    def drain(self):
        out = []
        now = time.time()
        while True:
            t = self.t0 + self.i * PER + LAT      # 检测时刻 = 真实拍点 + 延迟
            if t > now:
                break
            out.append(("kick", None))
            self.last_det = t
            self.i += 1
        return out


def main():
    app = QApplication(sys.argv)
    w = PW.DJPet()
    w.audio.stop()
    fake = FakeAudio()
    w.audio = fake
    w.timer.stop()
    try:
        w.hide()
    except Exception:
        pass

    hits = []
    orig = w._strike

    def spy(side, name, dur=0.30, **kw):
        ok = orig(side, name, dur)
        if ok:
            hits.append((time.time(), side))
        return ok

    w._strike = spy
    w.level = 0.5

    end = fake.t0 + 9.0
    while time.time() < end:
        w.tick()
        time.sleep(0.012)

    errs = []
    for t, side in hits:
        touch = t + 0.15 * 0.30          # 爪子接触键的时刻
        k = round((touch - fake.t0) / PER)
        errs.append((touch - (fake.t0 + k * PER)) * 1000)
    import statistics as st
    print("beats fired:", fake.i, "strikes:", len(hits))
    if errs:
        print("touch vs beat: mean %+.1f ms  median %+.1f ms  max|e| %.1f ms" % (
            st.mean(errs), st.median(errs), max(abs(e) for e in errs)))
        print("first 12:", [round(e) for e in errs[:12]])
    print("L/R:", "".join(s for _, s in hits[:20]))


if __name__ == "__main__":
    main()