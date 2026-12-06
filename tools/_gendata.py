"""把 _out/shiba_trace.json 转成 src/shibadata.py（参考图像素坐标，原点 = 身体底部中心）"""
import json
import os

JSON = r"D:\DJPet\tools\_out\shiba_trace.json"
OUT = r"D:\DJPet\src\shibadata.py"

with open(JSON, encoding="utf-8") as f:
    d = json.load(f)

OX, OY = 752.0, 1023.0          # 原点：身体底部中心


def norm(pts):
    return [(round(x - OX, 1), round(y - OY, 1)) for x, y in pts]


def smooth(pts, passes=2):
    """环状滑动平均：把描出来的锯齿磨平一点（只用在尾巴上）。"""
    n = len(pts)
    for _ in range(passes):
        pts = [((pts[i - 1][0] + pts[i][0] * 2 + pts[(i + 1) % n][0]) / 4.0,
                (pts[i - 1][1] + pts[i][1] * 2 + pts[(i + 1) % n][1]) / 4.0)
               for i in range(n)]
    return pts


def pick_regions(regions, bbox_match, tol=12):
    out = []
    for r in regions:
        b = r["bbox"]
        if all(abs(b[i] - bbox_match[i]) <= tol for i in range(4)):
            out.append(r)
    return out


body = norm(d["outer"])
tail = []
for r in d["regions"]:
    b = r["bbox"]
    if b[0] > 955 and b[2] > 1050 and b[1] > 660:
        tail = norm(r["pts"])
        break

# 身体轮廓上"尾巴那一段"要剪掉：尾巴改用黑猫那套骨架，身体这边留一道平口
tb = (209.0, -345.0, 355.0, -158.0)      # 尾巴在局部坐标里的范围（稍微放大）
keep, cut = [], []
for p in body:
    if tb[0] <= p[0] <= tb[2] and tb[1] <= p[1] <= tb[3]:
        cut.append(p)
    else:
        keep.append(p)
print("cut tail points:", len(cut), "of", len(body))
body = keep if len(cut) > 4 else body

cream = d["creams"]
main = next(c for c in cream if c["area"] > 50000)
tail_tip = next(c for c in cream if c["bbox"][0] > 1000 and c["bbox"][1] > 660)
ears = [norm(c["pts"]) for c in cream if 560 <= c["bbox"][0] <= 900 and c["bbox"][1] < 460]
brows = [norm(c["pts"]) for c in cream if 1000 < c["area"] < 1200 and 460 < c["bbox"][1] < 510]
paws = [norm(c["pts"]) for c in cream if c["bbox"][1] > 820 and c["area"] < 6000
        and not (c["bbox"][0] > 1000 and c["bbox"][1] > 660)]

darks = d["darks"]
nose_mouth = next(k for k in darks if k["bbox"][0] < 700 and k["bbox"][2] > 790 and k["bbox"][1] < 600)
smile = next(k for k in darks if k["bbox"][1] > 650 and k["area"] < 600)
pupils = [k for k in darks if 900 <= k["area"] <= 1000 and k["bbox"][2] - k["bbox"][0] < 30]
rings = [k for k in darks if 1400 <= k["area"] <= 1800]

lines = ['"""赤柴参考图的几何数据：全部由原图逐点描出，1 单位 = 原图 1 像素。',
         '原点 (0,0) = 身体底部中心，y 向下为正。这个文件由 tools/_trace.py 生成，不用手改。',
         '"""', ""]


def emit(name, pts):
    lines.append("%s = [" % name)
    row = []
    for i, (x, y) in enumerate(pts):
        row.append("(%g,%g)" % (x, y))
        if len(row) == 6:
            lines.append("    " + ", ".join(row) + ",")
            row = []
    if row:
        lines.append("    " + ", ".join(row) + ",")
    lines.append("]")
    lines.append("")


emit("BODY", body)
emit("TAIL", smooth(tail, 3))
emit("TAIL_TIP", norm(tail_tip["pts"]))
emit("CREAM", norm(main["pts"]))
emit("SMILE", norm(smile["pts"]))
emit("NOSE_MOUTH", norm(nose_mouth["pts"]))
for i, e in enumerate(ears):
    emit("EAR_IN%d" % i, e)
for i, b in enumerate(brows):
    emit("BROW%d" % i, b)
for i, p in enumerate(paws):
    emit("HIND%d" % i, p)

eyes = sorted(d["eyes"], key=lambda e: e["cx"])
rings = sorted(rings, key=lambda r: r["bbox"][0])
pupils = sorted(pupils, key=lambda p: p["bbox"][0])
lines.append("EYES = [%s]" % ", ".join(
    "(%.1f,%.1f,%.1f,%.1f)" % (e["cx"] - OX, e["cy"] - OY, e["rx"], e["ry"]) for e in eyes))
lines.append("")
lines.append("EYE_RINGS = [%s]" % ", ".join(
    "(%.1f,%.1f,%.1f,%.1f)" % ((r["bbox"][0] + r["bbox"][2]) / 2 - OX,
                               (r["bbox"][1] + r["bbox"][3]) / 2 - OY,
                               (r["bbox"][2] - r["bbox"][0]) / 2,
                               (r["bbox"][3] - r["bbox"][1]) / 2) for r in rings))
lines.append("")
lines.append("PUPILS = [%s]" % ", ".join(
    "(%.1f,%.1f,%.1f,%.1f)" % ((p["bbox"][0] + p["bbox"][2]) / 2 - OX,
                               (p["bbox"][1] + p["bbox"][3]) / 2 - OY,
                               (p["bbox"][2] - p["bbox"][0]) / 2,
                               (p["bbox"][3] - p["bbox"][1]) / 2) for p in pupils))
lines.append("")
lines.append("BBOX = (%.0f,%.0f,%.0f,%.0f)" % (d["bbox"][0] - OX, d["bbox"][1] - OY,
                                              d["bbox"][2] - OX, d["bbox"][3] - OY))

with open(OUT, "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(lines) + "\n")

print("body", len(body), "tail", len(tail), "cream", len(main["pts"]))
print("ears", len(ears), "brows", len(brows), "hind", len(paws), "rings", len(rings), "pupils", len(pupils))
print("wrote", OUT)

