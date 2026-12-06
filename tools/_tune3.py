"""军鼓：加"持续性确认"（单帧咔哒声不算鼓）后再评估"""
import sys
import numpy as np
sys.path.insert(0, r"D:\DJPet\src")
import audio_engine

exec(open(r"D:\DJPet\tools\_audiotest.py").read().split("ae = audio_engine.AudioEngine()")[0])

SR_ = SR
N = audio_engine.N


def series(lo, hi):
    win = np.hanning(N)
    freqs = np.fft.rfftfreq(N, 1.0 / SR_)
    m = (freqs >= lo) & (freqs < hi)
    hist, prev, flux, energy = [], 0.0, [], []
    for i in range(0, n - N, N):
        spec = np.abs(np.fft.rfft(mix[i:i + N] * win)) / 256.0
        hist.append(spec)
        S = np.maximum(spec, 1e-9)
        H = np.median(np.asarray(hist[-17:]), axis=0) if len(hist) >= 5 else S
        P = np.maximum(S - H, 0.0)
        e = float(P[m].sum())
        flux.append(max(0.0, e - prev))
        prev = e
        energy.append(e)
    return np.array(flux), np.array(energy)


GT = [int(round(t * SR_ / N)) for t in snare_times]


def evaluate(fl, en, factor, cool, floor, keep):
    det, last = [], -99
    pending = None
    for i, v in enumerate(fl):
        arr = fl[max(0, i - 44):i + 1]
        med = float(np.median(arr))
        mad = float(np.median(np.abs(arr - med))) + 1e-9
        thr = max(med + 4 * mad, factor * float(np.percentile(arr, 90)), floor)
        if pending is not None:
            if en[i] > keep * en[i - 1] or en[i] > keep * en[i - 2]:
                if i - last >= cool:
                    last = i
                    det.append(i)
            pending = None
            continue
        if v > thr:
            pending = i
    tp, used = 0, set()
    for g in GT:
        for d in det:
            if abs(d - g) <= 3 and d not in used:
                used.add(d)
                tp += 1
                break
    prec = tp / max(1, len(det))
    rec = tp / max(1, len(GT))
    return 2 * prec * rec / max(1e-9, prec + rec), prec, rec, len(det)


best = None
for lo, hi in [(300., 3000.), (400., 2500.), (500., 4000.)]:
    fl, en = series(lo, hi)
    for factor in (0.35, 0.45, 0.55, 0.7):
        for cool in (4, 6, 8):
            for floor in (0.004, 0.008, 0.015):
                for keep in (0.35, 0.5, 0.65, 0.8):
                    f1, p, r, nd = evaluate(fl, en, factor, cool, floor, keep)
                    if best is None or f1 > best[0]:
                        best = (f1, p, r, nd, (lo, hi), factor, cool, floor, keep)
print("snare 最佳 F1=%.2f 精确=%.2f 召回=%.2f 检出=%d 频段=%s 系数=%.2f 冷却=%d 地板=%.3f 保持=%.2f" % best)