"""给军鼓加"噪声性"判据（谱平坦度），再搜一次"""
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
    hist, prev, flux, flat = [], 0.0, [], []
    for i in range(0, n - N, N):
        spec = np.abs(np.fft.rfft(mix[i:i + N] * win)) / 256.0
        hist.append(spec)
        S = np.maximum(spec, 1e-9)
        H = np.median(np.asarray(hist[-17:]), axis=0) if len(hist) >= 5 else S
        P = np.maximum(S - H, 0.0)
        seg = P[m] + 1e-9
        e = float(seg.sum())
        flux.append(max(0.0, e - prev))
        prev = e
        flat.append(float(np.exp(np.mean(np.log(seg))) / (np.mean(seg) + 1e-12)))
    return np.array(flux), np.array(flat)


GT_SNARE = [int(round(t * SR_ / N)) for t in snare_times]


def evaluate(fl, ft, factor, cool, floor, fmin):
    det, last = [], -99
    for i, v in enumerate(fl):
        arr = fl[max(0, i - 44):i + 1]
        med = float(np.median(arr))
        mad = float(np.median(np.abs(arr - med))) + 1e-9
        thr = max(med + 4 * mad, factor * float(np.percentile(arr, 90)), floor)
        if v > thr and ft[i] >= fmin and i - last >= cool:
            last = i
            det.append(i)
    tp, used = 0, set()
    for g in GT_SNARE:
        for d in det:
            if abs(d - g) <= 2 and d not in used:
                used.add(d)
                tp += 1
                break
    prec = tp / max(1, len(det))
    rec = tp / max(1, len(GT_SNARE))
    f1 = 2 * prec * rec / max(1e-9, prec + rec)
    return f1, prec, rec, len(det)


best = None
for lo, hi in [(300., 3000.), (400., 2500.), (500., 4000.), (700., 5000.)]:
    fl, ft = series(lo, hi)
    for factor in (0.35, 0.45, 0.55, 0.65):
        for cool in (4, 6, 8):
            for floor in (0.004, 0.008, 0.015):
                for fmin in (0.05, 0.10, 0.15, 0.20, 0.25):
                    r = evaluate(fl, ft, factor, cool, floor, fmin)
                    if best is None or r[0] > best[0]:
                        best = (r[0], r[1], r[2], r[3], (lo, hi), factor, cool, floor, fmin)
print("snare 最佳 F1=%.2f 精确=%.2f 召回=%.2f 检出=%d 频段=%s 系数=%.2f 冷却=%d 地板=%.3f 平坦度>=%.2f"
      % best)
print("该频段平坦度: 中位 %.3f 均值 %.3f 95分位 %.3f" %
      (np.median(series(400., 2500.)[1]), series(400., 2500.)[1].mean(),
       np.percentile(series(400., 2500.)[1], 95)))