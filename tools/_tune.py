"""网格搜索频段阈值：用带真值的合成音轨评估精确率/召回率"""
import sys
import numpy as np
sys.path.insert(0, r"D:\DJPet\src")
import audio_engine

exec(open(r"D:\DJPet\tools\_audiotest.py").read().split("ae = audio_engine.AudioEngine()")[0])

SR_ = SR
N = audio_engine.N
CAND = {
    "kick": [(28., 145.), (30., 120.)],
    "snare": [(160., 950.), (300., 3000.), (400., 2500.)],
    "hat": [(3800., 11000.), (5000., 12000.)],
}
GT = {"kick": kicks, "snare": snare_times, "hat": hat_times}


def flux_series(lo, hi):
    win = np.hanning(N)
    freqs = np.fft.rfftfreq(N, 1.0 / SR_)
    m = (freqs >= lo) & (freqs < hi)
    hist = []
    prev = 0.0
    out = []
    for i in range(0, n - N, N):
        spec = np.abs(np.fft.rfft(mix[i:i + N] * win)) / 256.0
        hist.append(spec)
        S = np.maximum(spec, 1e-9)
        H = np.median(np.asarray(hist[-17:]), axis=0) if len(hist) >= 5 else S
        P = np.maximum(S - H, 0.0)
        e = float(P[m].sum())
        out.append(max(0.0, e - prev))
        prev = e
    return np.array(out)


def evaluate(fl, gt_times, factor, cool, floor):
    last = -99
    # 逐帧判断
    det = []
    for i, v in enumerate(fl):
        arr = fl[max(0, i - 44):i + 1]
        med = float(np.median(arr))
        mad = float(np.median(np.abs(arr - med))) + 1e-9
        thr = max(med + 4 * mad, factor * float(np.percentile(arr, 90)), floor)
        if v > thr and i - last >= cool:
            last = i
            det.append(i)
    gt_frames = [int(round(t * SR_ / N)) for t in gt_times]
    tp = 0
    used = set()
    for g in gt_frames:
        for d in det:
            if abs(d - g) <= 2 and d not in used:
                used.add(d)
                tp += 1
                break
    fp = len(det) - tp
    fn = len(gt_frames) - tp
    prec = tp / max(1, len(det))
    rec = tp / max(1, len(gt_frames))
    f1 = 2 * prec * rec / max(1e-9, prec + rec)
    return f1, prec, rec, len(det)


for k, bands in CAND.items():
    best = None
    for lo, hi in bands:
        fl = flux_series(lo, hi)
        for factor in (0.35, 0.45, 0.55, 0.65, 0.75):
            for cool in (4, 6, 8, 10):
                for floor in (0.004, 0.008, 0.015):
                    f1, prec, rec, nd = evaluate(fl, GT[k], factor, cool, floor)
                    if best is None or f1 > best[0]:
                        best = (f1, prec, rec, nd, (lo, hi), factor, cool, floor)
    print("%-6s 最佳 F1=%.2f 精确=%.2f 召回=%.2f 检出=%d  频段=%s 阈值系数=%.2f 冷却=%d帧 地板=%.3f"
          % (k, best[0], best[1], best[2], best[3], best[4], best[5], best[6], best[7]))