"""把参考图拆成色块并取轮廓，输出 JSON 供新骨架使用。只做几何提取，不进打包。"""
import json
import math
import os

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

REF = r"C:\Users\Administrator\AppData\Local\Doubao\User Data\ClipboardTemp\4b7cf0d2-2297-47eb-a19c-2fc49e3709bf.png"
OUT = r"D:\DJPet\tools\_out"

DIRS = [(0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1), (-1, 0), (-1, 1)]


def trace(mask):
    """Moore 邻域跟踪，返回一圈边界点（y,x）"""
    m = mask.astype(np.uint8)
    ys, xs = np.nonzero(m)
    if len(ys) == 0:
        return []
    y0 = ys.min()
    x0 = xs[ys == y0].min()
    start = (int(y0), int(x0))
    cur = start
    d = 6                      # 从北边进来
    pts = [cur]
    for _ in range(300000):
        nxt = None
        for k in range(8):
            dd = (d + 6 + k) % 8
            ny, nx = cur[0] + DIRS[dd][0], cur[1] + DIRS[dd][1]
            if 0 <= ny < m.shape[0] and 0 <= nx < m.shape[1] and m[ny, nx]:
                nxt = (ny, nx)
                d = dd
                break
        if nxt is None:
            break
        cur = nxt
        if cur == start:
            break
        pts.append(cur)
    return pts


def dp(pts, eps):
    if len(pts) < 4:
        return pts
    ax, ay = pts[0]
    bx, by = pts[-1]
    dx, dy = bx - ax, by - ay
    ln = math.hypot(dx, dy) or 1e-9
    best, idx = 0.0, 0
    for i in range(1, len(pts) - 1):
        px, py = pts[i]
        t = abs(dy * (px - ax) - dx * (py - ay)) / ln
        if t > best:
            best, idx = t, i
    if best <= eps:
        return [pts[0], pts[-1]]
    return dp(pts[:idx + 1], eps)[:-1] + dp(pts[idx:], eps)


def simplify(pts, eps=1.4):
    if len(pts) < 8:
        return pts
    half = len(pts) // 2
    a = dp(pts[:half + 1], eps)
    b = dp(pts[half:], eps)
    return a[:-1] + b


def main():
    img = Image.open(REF).convert("RGB")
    a = np.asarray(img).astype(np.int16)
    mx, mn = a.max(2), a.min(2)
    sat = mx - mn

    bg = (mn > 222) & (sat < 16)
    lab, n = ndi.label(bg)
    edge = set(lab[0, :].tolist()) | set(lab[-1, :].tolist())
    edge |= set(lab[:, 0].tolist()) | set(lab[:, -1].tolist())
    edge.discard(0)
    dog = ~np.isin(lab, list(edge))
    dog = ndi.binary_fill_holes(dog)
    dog = ndi.binary_closing(ndi.binary_opening(dog, np.ones((5, 5))), np.ones((5, 5)))
    l2, n2 = ndi.label(dog)
    if n2 > 1:
        sz = ndi.sum(dog, l2, range(1, n2 + 1))
        dog = l2 == (int(np.argmax(sz)) + 1)

    ys, xs = np.nonzero(dog)
    bbox = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
    print("bbox", bbox, "w", bbox[2] - bbox[0], "h", bbox[3] - bbox[1])

    ink = dog & (mx < 135)
    green = dog & (a[..., 1] > a[..., 0] + 25) & (a[..., 1] > 140)
    # 裏白：(250,244,225) 这种"亮而不黄"的米白；橘毛是 (243,192,109)
    cream = dog & ~ink & ~green & (a[..., 0] > 232) & (a[..., 1] > 212) & (a[..., 2] > 190)

    outer = simplify(trace(dog), 0.55)
    print("outer", len(outer))

    # 眼睛
    gl, gn = ndi.label(ndi.binary_opening(green, np.ones((5, 5))))
    eyes = []
    for i in range(1, gn + 1):
        m = gl == i
        if m.sum() < 500:
            continue
        yy, xx = np.nonzero(m)
        eyes.append({"cx": float(xx.mean()), "cy": float(yy.mean()),
                     "rx": float((xx.max() - xx.min()) / 2.0),
                     "ry": float((yy.max() - yy.min()) / 2.0),
                     "area": int(m.sum())})
    eyes.sort(key=lambda e: e["cx"])
    print("eyes", eyes)

    # 裏白（几个连通块）
    # 先做一次闭运算：参考图里两条前腿的分界线只有 2~3px，不闭合的话
    # 描出来会在胸口留下两道细缝（等于把腿"切开"）。
    cream = ndi.binary_closing(cream, np.ones((9, 9)))
    cl, cn = ndi.label(ndi.binary_opening(cream, np.ones((5, 5))))
    creams = []
    for i in range(1, cn + 1):
        m = cl == i
        if m.sum() < 800:
            continue
        yy, xx = np.nonzero(m)
        creams.append({"area": int(m.sum()),
                       "bbox": [int(xx.min()), int(yy.min()), int(xx.max()), int(yy.max())],
                       "pts": [[int(p[1]), int(p[0])] for p in simplify(trace(m), 1.6)]})
    creams.sort(key=lambda r: -r["area"])
    print("cream blocks", [(c["area"], c["bbox"]) for c in creams])

    # 深色小块（鼻头、嘴、眉、脚趾、瞳孔）
    il, inn = ndi.label(ink)
    darks = []
    for i in range(1, inn + 1):
        m = il == i
        ar = int(m.sum())
        if ar < 60 or ar > 9000:
            continue
        yy, xx = np.nonzero(m)
        darks.append({"area": ar,
                      "bbox": [int(xx.min()), int(yy.min()), int(xx.max()), int(yy.max())],
                      "pts": [[int(p[1]), int(p[0])] for p in simplify(trace(m), 1.0)]})
    darks.sort(key=lambda r: -r["area"])
    print("dark blobs", [(d["area"], d["bbox"]) for d in darks[:10]])

    # 被勾线围起来的平坦色块（尾巴就是单独一块）
    inner = dog & ~ink
    rl, rn = ndi.label(inner)
    regions = []
    for i in range(1, rn + 1):
        m = rl == i
        if m.sum() < 1500:
            continue
        yy, xx = np.nonzero(m)
        regions.append({"area": int(m.sum()),
                        "color": [int(v) for v in a[m].mean(0)],
                        "bbox": [int(xx.min()), int(yy.min()), int(xx.max()), int(yy.max())],
                        "pts": [[int(p[1]), int(p[0])] for p in simplify(trace(m), 1.3)]})
    regions.sort(key=lambda r: -r["area"])
    print("ink regions", [(r["area"], r["bbox"]) for r in regions[:6]])

    data = {"bbox": bbox, "outer": [[int(p[1]), int(p[0])] for p in outer],
            "eyes": eyes, "creams": creams, "darks": darks,
            "regions": regions}
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "shiba_trace.json"), "w", encoding="utf-8") as f:
        json.dump(data, f)

    vis = Image.new("RGB", img.size, (255, 255, 255))
    d = ImageDraw.Draw(vis)
    d.polygon([tuple(p) for p in data["outer"]], fill=(245, 168, 82), outline=(60, 40, 28))
    for c in creams:
        d.polygon([tuple(p) for p in c["pts"]], fill=(252, 244, 228))
    for e in eyes:
        d.ellipse([e["cx"] - e["rx"], e["cy"] - e["ry"], e["cx"] + e["rx"], e["cy"] + e["ry"]],
                  fill=(186, 226, 62))
    for k in darks:
        d.polygon([tuple(p) for p in k["pts"]], fill=(46, 36, 34))
    vis.save(os.path.join(OUT, "trace_check.png"))
    print("ok")


if __name__ == "__main__":
    main()
