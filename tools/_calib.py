"""用录下来的真实声音校准：看检测点是否落在真实音头上"""
import sys, wave
import numpy as np
sys.path.insert(0, r"D:\DJPet\src")
import audio_engine

with wave.open(r"D:\DJPet\assets\_rec.wav", "rb") as f:
    rate = f.getframerate()
    raw = np.frombuffer(f.readframes(f.getnframes()), dtype=np.int16).astype(np.float64) / 32768.0

N = audio_engine.N
win = np.hanning(N)
freqs = np.fft.rfftfreq(N, 1.0 / rate)
BANDS = {"kick": (30., 120.), "snare": (160., 950.), "hat": (3800., 11000.)}

hist, prev = [], {k: 0.0 for k in BANDS}
flux = {k: [] for k in BANDS}
energy = {k: [] for k in BANDS}
for i in range(0, len(raw) - N, N):
    spec = np.abs(np.fft.rfft(raw[i:i + N] * win)) / 256.0
    hist.append(spec)
    S = np.maximum(spec, 1e-9)
    H = np.median(np.asarray(hist[-17:]), axis=0) if len(hist) >= 5 else S
    P = np.maximum(S - H, 0.0)
    for k, (lo, hi) in BANDS.items():
        m = (freqs >= lo) & (freqs < hi)
        e = float(P[m].sum())
        flux[k].append(max(0.0, e - prev[k]))
        prev[k] = e
        energy[k].append(e)

for k in BANDS:
    fl = np.array(flux[k])
    print("%-6s 帧数=%d flux 中位 %.4f 90分位 %.4f 最大 %.4f" %
          (k, fl.size, np.median(fl), np.percentile(fl, 90), fl.max()))

# 用当前参数统计事件率
CFG = {"kick": (0.65, 0.17, 0.004), "snare": (0.65, 0.15, 0.012), "hat": (0.35, 0.09, 0.008)}
fs = rate / N
for k in BANDS:
    fl = np.array(flux[k])
    factor, cool, floor = CFG[k]
    last = -99.0
    det = []
    for i, v in enumerate(fl):
        arr = fl[max(0, i - 44):i + 1]
        med = float(np.median(arr))
        mad = float(np.median(np.abs(arr - med))) + 1e-9
        thr = max(med + 4 * mad, factor * float(np.percentile(arr, 90)), floor)
        if v > thr and i / fs - last > cool:
            last = i / fs
            det.append(i)
    print("%-6s 检测 %3d 次 -> %.1f 次/秒" % (k, len(det), len(det) / (len(raw) / rate)))

# 画时间线：三行 novelty + 检测竖线
from PIL import Image, ImageDraw
W, H = 1400, 480
img = Image.new("RGB", (W, H), (255, 255, 255))
dr = ImageDraw.Draw(img)
dur = len(raw) / rate
colors = {"kick": (220, 40, 40), "snare": (40, 120, 220), "hat": (30, 160, 80)}
for row, k in enumerate(["kick", "snare", "hat"]):
    fl = np.array(flux[k])
    y0 = row * 160 + 20
    mx = np.percentile(fl, 99) + 1e-9
    pts = []
    for i, v in enumerate(fl):
        x = int(i / fl.size * (W - 40)) + 20
        y = y0 + 120 - int(min(1.0, v / mx) * 110)
        pts.append((x, y))
    dr.line(pts, fill=colors[k], width=1)
    factor, cool, floor = CFG[k]
    last = -99.0
    for i, v in enumerate(fl):
        arr = fl[max(0, i - 44):i + 1]
        med = float(np.median(arr))
        mad = float(np.median(np.abs(arr - med))) + 1e-9
        thr = max(med + 4 * mad, factor * float(np.percentile(arr, 90)), floor)
        if v > thr and i / fs - last > cool:
            last = i / fs
            x = int(i / fl.size * (W - 40)) + 20
            dr.line([(x, y0), (x, y0 + 130)], fill=(0, 0, 0), width=1)
    dr.text((24, y0 - 16), k, fill=colors[k])
img.save(r"D:\DJPet\assets\_novelty.png")
print("saved timeline")