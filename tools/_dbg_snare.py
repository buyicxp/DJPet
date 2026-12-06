"""打印军鼓检测的每一帧属性，看误报长什么样"""
import sys
import numpy as np
sys.path.insert(0, r"D:\DJPet\src")
import audio_engine

exec(open(r"D:\DJPet\tools\_audiotest.py").read().split("ae = audio_engine.AudioEngine()")[0])

SR_ = SR
N = audio_engine.N
lo, hi = 400., 2500.
win = np.hanning(N)
freqs = np.fft.rfftfreq(N, 1.0 / SR_)
m = (freqs >= lo) & (freqs < hi)
hist, prev = [], 0.0
rows = []
for i in range(0, n - N, N):
    spec = np.abs(np.fft.rfft(mix[i:i + N] * win)) / 256.0
    hist.append(spec)
    S = np.maximum(spec, 1e-9)
    H = np.median(np.asarray(hist[-17:]), axis=0) if len(hist) >= 5 else S
    P = np.maximum(S - H, 0.0)
    seg = P[m] + 1e-9
    e = float(seg.sum())
    fl = max(0.0, e - prev)
    prev = e
    flat = float(np.exp(np.mean(np.log(seg))) / (np.mean(seg) + 1e-12))
    rows.append((fl, flat, e))

fl = np.array([r[0] for r in rows])
ft = np.array([r[1] for r in rows])
gt = set(int(round(t * SR_ / N)) for t in snare_times)
last = -99
for i, v in enumerate(fl):
    arr = fl[max(0, i - 44):i + 1]
    med = float(np.median(arr))
    mad = float(np.median(np.abs(arr - med))) + 1e-9
    thr = max(med + 4 * mad, 0.35 * float(np.percentile(arr, 90)), 0.008)
    if v > thr and i - last >= 4:
        last = i
        near = min((abs(i - g) for g in gt), default=99)
        print("帧%4d t=%.2fs flux=%.4f 平坦度=%.3f 能量=%.3f %s" %
              (i, i * N / SR_, v, ft[i], rows[i][2], "命中" if near <= 2 else "误报"))