"""端到端：把合成音轨的识别结果喂给窗口，检查手/尾巴/音高联动"""
import os, sys, time
os.environ["QT_QPA_PLATFORM"] = "offscreen"
sys.path.insert(0, r"D:\DJPet\src")
import numpy as np
from PySide6.QtWidgets import QApplication
import config as C
C.apply_scale(360)
app = QApplication(sys.argv)
import audio_engine, petwindow

# 先离线跑一遍引擎，拿到事件时间线
exec(open(r"D:\DJPet\tools\_audiotest.py").read().split("ae = audio_engine.AudioEngine()")[0])
eng = audio_engine.AudioEngine()
timeline = []
for i in range(0, n - audio_engine.N, audio_engine.N):
    eng._process(mix[i:i + audio_engine.N], now=i / SR)
    for ev in eng.drain():
        timeline.append((i / SR, ev[0], ev[1]))
print("识别事件数：", len(timeline))


class Replay:
    mode = "loopback"
    def __init__(self, tl):
        self.tl = tl
        self.t0 = time.time()
    def start(self):
        pass
    def snapshot(self):
        return 0.45, 0.3, 0.3, 0.2
    def tempo(self):
        return 128.0
    def drain(self):
        el = time.time() - self.t0
        out = []
        while self.tl and self.tl[0][0] <= el:
            _, k, info = self.tl.pop(0)
            out.append((k, info))
        return out


w = petwindow.DJPet()
w.audio = Replay(list(timeline))
strikes = {"L": 0, "R": 0, "T": 0}
last = {"L": None, "R": None, "T": None}
keys = set()
t0 = time.time()
while time.time() - t0 < 10.5:
    w.tick()
    for lane, h in (("L", w.hands["L"]), ("R", w.hands["R"])):
        tgt = h["target"]
        if tgt and tgt != last[lane]:
            strikes[lane] += 1
            keys.add(tgt)
            last[lane] = tgt
        if not tgt:
            last[lane] = None
    tt = w.tail["target"]
    if tt and tt != last["T"]:
        strikes["T"] += 1
        keys.add(tt)
        last["T"] = tt
    if not tt:
        last["T"] = None
    time.sleep(0.016)

print("10 秒内敲击次数：", strikes)
print("用到的键：", sorted(keys))
print("当前旋律音级：", w.melody_pc, " 情绪：", w.mood)