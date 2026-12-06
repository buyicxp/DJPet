"""看一眼误报帧的频谱到底有哪些频率"""
import sys
import numpy as np
sys.path.insert(0, r"D:\DJPet\src")
import audio_engine

exec(open(r"D:\DJPet\tools\_audiotest.py").read().split("ae = audio_engine.AudioEngine()")[0])

N = audio_engine.N
SR_ = SR
win = np.hanning(N)
freqs = np.fft.rfftfreq(N, 1.0 / SR_)

for frame in (22, 44, 340, 351):
    x = mix[frame * N:(frame + 1) * N]
    spec = np.abs(np.fft.rfft(x * win)) / 256.0
    # 找前 6 个峰
    idx = np.argsort(spec)[::-1][:6]
    peaks = ", ".join("%.0fHz(%.3f)" % (freqs[i], spec[i]) for i in sorted(idx))
    band = spec[(freqs >= 300) & (freqs < 3000)]
    print("帧%3d t=%.2fs 前六峰: %s | 300-3000 总能量 %.3f" %
          (frame, frame * N / SR_, peaks, band.sum()))