import os, sys, time, random, math
os.environ["QT_QPA_PLATFORM"] = "offscreen"
os.environ.pop("DJPET_FORCE_MOOD", None)
sys.path.insert(0, r"D:\DJPet\src")
from PySide6.QtWidgets import QApplication
import config as C
C.apply_scale(360)

app = QApplication(sys.argv)
import petwindow

random.seed(7)

class FakeAudio:
    """模拟一段起伏比较大的歌：音量在 0.05~0.8 之间来回，偶有爆发"""
    mode = "demo"
    def __init__(self):
        self.t0 = time.time()
    def start(self):
        pass
    def _lvl(self):
        t = time.time() - self.t0
        base = 0.30 + 0.22 * math.sin(t * 0.55) + 0.16 * math.sin(t * 1.7)
        return max(0.0, min(0.95, base + 0.05 * random.random()))
    def snapshot(self):
        v = self._lvl()
        return v, v, v, v * 0.6
    def drain(self):
        v = self._lvl()
        if v > 0.45 and random.random() < 0.10:
            return ["kick"]
        return []

w = petwindow.DJPet()
w.audio = FakeAudio()
last = w.mood
log = []
t0 = time.time()
while time.time() - t0 < 40:
    w.tick()
    if w.mood != last:
        log.append((time.time() - t0, last, w.mood))
        last = w.mood
    time.sleep(0.016)
print("换脸次数:", len(log))
for a, b, c in log:
    print(f"  {a:5.1f}s  {b} -> {c}")