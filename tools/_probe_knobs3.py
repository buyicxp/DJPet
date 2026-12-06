"""用模板相关精确定位 10 个旋钮中心"""
import numpy as np
from PIL import Image
from scipy.signal import correlate2d

im = Image.open(r"D:\DJPet\assets\dj_table.png").convert("L")
a = np.asarray(im).astype(np.float32)
H, W = a.shape

# 以左列最上面的旋钮做模板
cx, cy = int(0.4365 * W), int(0.079 * H)
r = 34
tpl = a[cy - r:cy + r, cx - r:cx + r]
print("template", tpl.shape)

def find(x0, x1, y0, y1, label, thr=0.55):
    band = a[y0:y1, x0:x1]
    # 归一化互相关
    t = tpl - tpl.mean()
    tn = np.sqrt((t ** 2).sum())
    b = band - band.mean()
    num = correlate2d(b, t, mode="same")
    den = np.sqrt(correlate2d(b ** 2, np.ones_like(t), mode="same")) * tn + 1e-6
    score = num / den
    peaks = []
    s = score.copy()
    for _ in range(12):
        i = int(np.argmax(s))
        y, x = divmod(i, s.shape[1])
        v = s[y, x]
        if v < thr:
            break
        peaks.append((round((x + x0) / W, 4), round((y + y0) / H, 4), round(float(v), 3)))
        s[max(0, y - 30):y + 30, max(0, x - 30):x + 30] = -1
    print(label, len(peaks))
    for p in sorted(peaks, key=lambda t: t[1]):
        print("   ", p)

find(int(0.400 * W), int(0.470 * W), int(0.03 * H), int(0.47 * H), "KNOB_L", 0.50)
find(int(0.540 * W), int(0.610 * W), int(0.03 * H), int(0.47 * H), "KNOB_R", 0.50)
