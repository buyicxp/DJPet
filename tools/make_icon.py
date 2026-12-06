"""把方案图裁成标准圆角图标，输出 ico / icns / png。"""
import os
import struct

from PIL import Image, ImageDraw

SRC = r"D:\DJPet\tools\_out\icon_src_A.png"
OUT = r"D:\DJPet\assets"
CANVAS = 1024
CROP = (100, 100, 1436, 1436)      # 去掉模型留的外圈
RADIUS_RATIO = 0.225               # 圆角半径 / 边长


def rounded(img, size=CANVAS, radius_ratio=RADIUS_RATIO, ss=4):
    """裁切 + 超采样圆角蒙版（4x 抗锯齿）"""
    src = img.crop(CROP).resize((size * ss, size * ss), Image.LANCZOS).convert("RGBA")
    mask = Image.new("L", (size * ss, size * ss), 0)
    d = ImageDraw.Draw(mask)
    r = int(size * ss * radius_ratio)
    d.rounded_rectangle([0, 0, size * ss - 1, size * ss - 1], radius=r, fill=255)
    mask = mask.resize((size, size), Image.LANCZOS)
    src = src.resize((size, size), Image.LANCZOS)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.paste(src, (0, 0), mask)
    return out


def make_icns(base, path):
    """手写 ICNS：直接塞 PNG 块，macOS 10.7+ 认。"""
    blocks = []
    for typ, size in (("icp4", 16), ("icp5", 32), ("icp6", 64),
                      ("ic07", 128), ("ic08", 256), ("ic09", 512), ("ic10", 1024)):
        tmp = base.resize((size, size), Image.LANCZOS)
        tmp.save(os.path.join(OUT, "_tmp_%d.png" % size), "PNG")
        with open(os.path.join(OUT, "_tmp_%d.png" % size), "rb") as f:
            data = f.read()
        os.remove(os.path.join(OUT, "_tmp_%d.png" % size))
        blocks.append((typ, data))
    body = b""
    for typ, data in blocks:
        body += typ.encode("ascii") + struct.pack(">I", len(data) + 8) + data
    with open(path, "wb") as f:
        f.write(b"icns" + struct.pack(">I", len(body) + 8) + body)


def main():
    src = Image.open(SRC).convert("RGBA")
    base = rounded(src)

    png = os.path.join(OUT, "icon.png")
    base.save(png, "PNG")
    print("png ->", png)

    ico = os.path.join(OUT, "icon.ico")
    base.save(ico, "ICO", sizes=[(16, 16), (24, 24), (32, 32), (48, 48),
                                 (64, 64), (128, 128), (256, 256)])
    print("ico ->", ico)

    icns = os.path.join(OUT, "icon.icns")
    try:
        make_icns(base, icns)
        print("icns ->", icns)
    except Exception as e:
        print("icns 失败:", e)

    # 多尺寸预览：看小图标还认不认得出
    sizes = [16, 24, 32, 48, 64, 128, 256]
    prev = Image.new("RGBA", (sum(sizes) + 8 * (len(sizes) + 1), 280), (28, 28, 32, 255))
    x = 8
    for s in sizes:
        t = base.resize((s, s), Image.LANCZOS)
        prev.paste(t, (x, 8 + (256 - s) // 2), t)
        x += s + 8
    prev.save(os.path.join(OUT, "_icon_preview.png"))
    print("preview -> _icon_preview.png")


if __name__ == "__main__":
    main()
