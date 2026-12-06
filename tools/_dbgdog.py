"""柴犬形象：复用 CatRig 的骨架、表情与手套动画，只替换"狗"的部分。

和黑猫共用：
- spine / body_path 的柔性脊椎、坐姿、后脚
- 六档情绪（瞳孔、耳朵角度、歪头、摆身）
- 眼睛系统（圆睁、荧光绿、竖瞳、眼皮盖下来、镜片裁边）
- 手臂落点 / 尾巴够键 / 墨镜贴图

只覆盖四件事：
- 耳朵：更高的圆角三角 + 奶油色内耳
- 脸：奶油色两瓣口鼻 + 黑鼻头 + 眉点（画在眼睛之前）
- 胡子：去掉
- 尾巴：加粗 + 尾尖卷毛

坐标全部沿用 CatRig 的 226 单位体系，t=0 耳尖、t=1 坐底。
"""
import math

from PySide6.QtCore import QPointF, QRectF
from PySide6.QtGui import QColor, QPainterPath, QPen

from catrig import CatRig, Qt_no_pen, Qt_no_brush, Qt_round_cap, Qt_round_join

# 柴犬的毛色 / 奶油色 / 鼻头
SHIBA_FUR = (226, 162, 100)      # 赤柴
SHIBA_FUR_DARK = (212, 146, 86)  # 耳背略深一档，给耳朵分界
SHIBA_CREAM = (248, 236, 216)    # 口鼻 / 眉点 / 内耳 / 脸颊
SHIBA_NOSE = (44, 34, 32)
SHIBA_MOUTH = (150, 108, 82, 190)


class ShibaRig(CatRig):
    FUR = SHIBA_FUR
    FUR_DARK_C = SHIBA_FUR_DARK
    CREAM_C = SHIBA_CREAM
    NOSE_C = SHIBA_NOSE
    MOUTH_C = SHIBA_MOUTH
    EYE_IRIS = CatRig.EYE_IRIS       # 保持同一套荧光绿，和黑猫是一个系列
    PUPIL_C = CatRig.PUPIL_C

    EYE_X = 25.0                     # 头更宽，眼距稍拉开（墨镜按这个自动对齐）
    EYE_RX = 13.6                    # 柴犬眼睛比猫略小，比例才像狗
    EYE_RY = 12.2

    # 柴犬的头更圆、脸颊更宽
    SLICES = [
        (0.12, 44.0),
        (0.21, 57.0),
        (0.30, 63.0),
        (0.38, 54.0),
        (0.47, 55.0),
        (0.57, 63.0),
        (0.68, 71.0),
        (0.79, 74.0),
        (0.90, 70.0),
        (0.97, 59.0),
        (1.00, 47.0),
    ]

    def half_width(self, t):
        xs = [a for a, b in self.SLICES]
        if t <= xs[0]:
            return self.SLICES[0][1]
        for i in range(len(xs) - 1):
            if xs[i] <= t <= xs[i + 1]:
                k = (t - xs[i]) / max(1e-6, xs[i + 1] - xs[i])
                return self.SLICES[i][1] * (1 - k) + self.SLICES[i + 1][1] * k
        return self.SLICES[-1][1]

    def crown_point(self):
        """柴犬头顶是圆的：把收口控制点抬高，四边形曲线才有穹顶"""
        hcx, hcy = self.head_center()
        rel = -47.0 * self.u
        return (hcx - rel * math.sin(self.tilt), hcy + rel * math.cos(self.tilt))

    def _slices_points(self):
        """与 CatRig 同一条柔性脊椎，只是剖面换成柴犬的"""
        u = self.u
        hcx, hcy = self.head_center()
        belly = 1.0 + self.energy * 0.006 + self.breath * 0.004
        left, right = [], []
        for t, hw in self.SLICES:
            sx, sy = self.spine(t)
            w = hw * u * (belly if t > 0.45 else 1.0)
            if t <= 0.38:
                k = 1.0 if t <= 0.30 else (0.42 - t) / 0.12
                ang = self.tilt * k
                c2, s2 = math.cos(ang), math.sin(ang)
                rel = sy - hcy
                for arr, sgn in ((left, -1.0), (right, 1.0)):
                    dx = sgn * w
                    arr.append((hcx + dx * c2 - rel * s2, hcy + dx * s2 + rel * c2))
            else:
                left.append((sx - w, sy))
                right.append((sx + w, sy))
        return left, right

    # ---------- 耳朵 ----------
    def _draw_ears(self, pr):
        """直立圆角三角耳，内耳奶油色；角度仍吃 ear_l / ear_r / droop / perk"""
        u = self.u
        hcx, hcy = self.head_center()
        pr.save()
        pr.translate(hcx, hcy)
        pr.rotate(math.degrees(self.tilt))
        pr.scale(u, u)

        for sgn, tw in ((-1.0, self.ear_l), (1.0, self.ear_r)):
            pr.save()
            pr.translate(sgn * 29.0, -34.0 + self.ear_droop * 12.0)
            pr.rotate(math.degrees(sgn * (0.14 + tw * 0.09
                                          + self.ear_droop * 0.34 - self.ear_perk * 0.24)))
            s_ = sgn

            pr.setPen(Qt_no_pen())
            pr.setBrush(QColor(*self.FUR))
            ear = QPainterPath(QPointF(s_ * 17.6, 14.0))
            ear.cubicTo(QPointF(s_ * 17.8, -7.0), QPointF(s_ * 14.6, -22.0), QPointF(s_ * 6.4, -26.0))
            ear.cubicTo(QPointF(s_ * 0.0, -27.6), QPointF(s_ * -10.0, -17.0), QPointF(s_ * -14.6, -3.0))
            ear.cubicTo(QPointF(s_ * -16.2, 1.5), QPointF(s_ * -17.0, 8.0), QPointF(s_ * -17.0, 14.0))
            outline = QPainterPath(ear)
            ear.closeSubpath()
            pr.drawPath(ear)

            # 内耳：一小块奶油，别垂到眼睛
            pr.setPen(Qt_no_pen())
            pr.setBrush(QColor(248, 234, 214))
            inner = QPainterPath(QPointF(s_ * 8.8, 6.0))
            inner.cubicTo(QPointF(s_ * 9.0, -4.0), QPointF(s_ * 7.2, -12.4), QPointF(s_ * 3.6, -15.2))
            inner.cubicTo(QPointF(s_ * 0.4, -16.4), QPointF(s_ * -4.6, -8.8), QPointF(s_ * -7.2, 0.6))
            inner.cubicTo(QPointF(s_ * -7.6, 2.0), QPointF(s_ * -8.0, 4.0), QPointF(s_ * -8.0, 6.0))
            inner.closeSubpath()
            pr.drawPath(inner)
            pr.restore()
        pr.restore()

    # ---------- 脸：裏白面罩 / 鼻头 / 嘴 ----------
    def _draw_face_extras(self, pr):
        """画在眼睛之前：柴犬的奶油面罩 + 黑鼻头 + 嘴"""
        u = self.u
        pr.setPen(Qt_no_pen())

        # 奶油面罩：口鼻 + 下巴 + 两侧脸颊，合成一整块（柴犬的"裏白"）
        pr.setBrush(QColor(*self.CREAM_C))
        mask = QPainterPath()
        mask.addEllipse(QPointF(-10.0 * u, 22.2 * u), 12.4 * u, 9.6 * u)
        mask = mask.united(_ellipse(10.0 * u, 22.2 * u, 12.4 * u, 9.6 * u))
        mask = mask.united(_ellipse(0.0, 27.0 * u, 13.4 * u, 8.4 * u))
        mask = mask.united(_ellipse(-23.0 * u, 25.4 * u, 8.6 * u, 6.4 * u))
        mask = mask.united(_ellipse(23.0 * u, 25.4 * u, 8.6 * u, 6.4 * u))
        pr.drawPath(mask)

        # 眉点：柴犬最有辨识度的两点奶油
        for sgn in (-1.0, 1.0):
            pr.save()
            pr.translate(sgn * 24.0 * u, -19.6 * u)
            pr.rotate(math.degrees(sgn * 8.0))
            pr.drawEllipse(QPointF(0, 0), 6.2 * u, 2.8 * u)
            pr.restore()

        # 鼻头：上圆下尖的软三角
        pr.setBrush(QColor(*self.NOSE_C))
        nose = QPainterPath(QPointF(-4.8 * u, 15.4 * u))
        nose.quadTo(QPointF(0.0, 13.0 * u), QPointF(4.8 * u, 15.4 * u))
        nose.quadTo(QPointF(4.0 * u, 19.4 * u), QPointF(0.0, 20.8 * u))
        nose.quadTo(QPointF(-4.0 * u, 19.4 * u), QPointF(-4.8 * u, 15.4 * u))
        pr.drawPath(nose)

        # 嘴：鼻下一小段竖线 + 两边各一道短弧
        pen = QPen(QColor(*self.MOUTH_C))
        pen.setWidthF(max(0.7, 1.4 * u))
        pen.setCapStyle(Qt_round_cap())
        pr.setPen(pen)
        pr.setBrush(Qt_no_brush())
        pr.drawLine(QPointF(0.0, 20.8 * u), QPointF(0.0, 24.0 * u))
        for sgn in (-1.0, 1.0):
            m = QPainterPath(QPointF(0.0, 24.0 * u))
            m.quadTo(QPointF(sgn * 3.9 * u, 26.2 * u), QPointF(sgn * 8.0 * u, 24.2 * u))
            pr.drawPath(m)


    def _draw_whiskers(self, pr):
        """柴犬没有胡子"""
        pass

    # ---------- 尾巴：加粗 + 尾尖卷毛 ----------
    def draw_tail(self, pr, target=None, k=0.0, press=0.0):
        u = self.u
        s, c1, c2, e, kk = self.tail_curve(target, k)
        w = 21.5 * u * (1.0 - 0.05 * press)
        pen = QPen(QColor(*self.FUR), w)
        pen.setCapStyle(Qt_round_cap())
        pen.setJoinStyle(Qt_round_join())
        pr.setPen(pen)
        pr.setBrush(Qt_no_brush())
        path = QPainterPath(QPointF(*s))
        path.cubicTo(QPointF(*c1), QPointF(*c2), QPointF(*e))
        pr.drawPath(path)

        # 尾尖的卷毛：静止时卷一圈，够键时随 k 收回
        a = 1.0 - kk
        if a > 0.06:
            curl = QPainterPath(QPointF(*e))
            curl.cubicTo(QPointF(e[0] + 13.0 * u * a, e[1] - 15.0 * u * a),
                         QPointF(e[0] - 1.0 * u * a, e[1] - 27.0 * u * a),
                         QPointF(e[0] - 14.0 * u * a, e[1] - 15.0 * u * a))
            pr.drawPath(curl)

        if kk > 0.02 and press > 0.05:
            pr.setPen(Qt_no_pen())
            pr.setBrush(QColor(*self.FUR))
            pr.drawEllipse(QPointF(*e), 11.0 * u * (1 + press * 0.16), 10.0 * u * (1 - press * 0.12))


def _ellipse(cx, cy, rx, ry):
    p = QPainterPath()
    p.addEllipse(QPointF(cx, cy), rx, ry)
    return p