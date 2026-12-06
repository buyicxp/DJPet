"""军鼓：加"衰减确认"（鼓会掉、持续音不会掉）后评估"""
import sys
import numpy as np
sys.path.insert(0, r"D:\DJPet\src")
import audio_engine

exec(open(r"D:\DJPet\tools\_audiotest.py").read().split("ae = audio_engine.AudioEngine()")[0])

SR_ = SR
N = audio_engine.N
win = np.hanning(N)
freqs = np.fft.rfftfreq(N, 1.0 / SR_)


def series(lo, hi):
    m = (freqs >= lo) & (freqs < hi)
    hist, prev, flux, en = [], 0.0, [], []
    for i in range(0, n - N, N):
        spec = np.abs(np.fft.rfft(mix[i:i + N] * win)) / 256.0
        hist.append(spec)
        S = np.maximum(spec, 1e-9)
        H = np.median(np.asarray(hist[-17:]), axis=0) if len(hist) >= 5 else S
        P = np.maximum(S - H, 0.0)
        e = float(P[m].sum())
        flux.append(max(0.0, e - prev))
        prev = e
        en.append(e)
    return np.array(flux), np.array(en)


GT = [int(round(t * SR_ / N)) for t in snare_times]


def evaluate(fl, en, factor, cool, floor, decay, gap):
    det, last, pend = [], -99, None
    for i, v in enumerate(fl):
        arr = fl[max(0, i - 44):i + 1]
        med = float(np.median(arr))
        mad = float(np.median(np.abs(arr - med))) + 1e-9
        thr = max(med + 4 * mad, factor * float(np.percentile(arr, 90)), floor)
        if pend is not None and i - pend >= gap:
            if en[i] < decay * en[pend] and i - last >= cool:
                last = i
                det.append(pend)
            pend = None
        if pend is None and v > thr:
            pend = i
    tp, used = 0, set()
    for g in GT:
        for d in det:
            if abs(d - g) <= 3 and d not in used:
                used.add(d)
                tp += 1
                break
    p = tp / max(1, len(det))
    r = tp / max(1, len(GT))
    return 2 * p * r / max(1e-9, p + r), p, r, len(det)


best = None
for lo, hi in [(160., 950.), (250., 1400.), (300., 2000.)]:
    fl, en = series(lo, hi)
    for factor in (0.45, 0.55, 0.65, 0.75):
        for cool in (6, 8, 10):
            for floor in (0.006, 0.010, 0.016):
                for decay in (0.6, 0.75, 0.9):
                    for gap in (2, 3):
                        r = evaluate(fl, en, factor, cool, floor, decay, gap)
                        if best is None or r[0] > best[0]:
                            best = (r[0], r[1], r[2], r[3], (lo, hi), factor, cool, floor, decay, gap)
print("snare 最佳 F1=%.2f 精确=%.2f 召回=%.2f 检出=%d 频段=%s 系数=%.2f 冷却=%d 地板=%.3f 衰减=%.2f 间隔=%d"
      % best)