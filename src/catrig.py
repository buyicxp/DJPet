"""猫的矢量渲染：KuroCat 2D 引擎 1:1 移植。

对应 D:\\KuroCat-ref\\src\\catEngine.ts：
- drawCatBody()  6122-6527   身体剖面 / 头顶收口 / 耳朵 / 胡须 / 眼睛
- drawPaw()      8542-8663   坐姿前腿 4 条线
- drawPlumpCatArm() 8240-8469 手臂
- drawTail()     5776-6120   尾巴
- drawEyes()     6868-7076   眼睛

坐标沿用 CatRig.spine(t)：t=0 是耳尖高度，t=1 是坐底，全身高 226 单位。
"""
import math

from PySide6.QtCore import QPointF, QRectF
from PySide6.QtGui import (QBrush, QColor, QLinearGradient, QPainterPath, QPen,
                           QPixmap, QRadialGradient, QTransform)

import config as C

# KuroCat 实测半宽剖面（BODY_SLICES，226px 高的猫）
SLICES = [
    (0.12, 49.0),   # 额头/耳根
    (0.21, 56.0),   # 眼线
    (0.30, 60.0),   # 胖脸颊最宽
    (0.38, 52.0),   # 脖子收进
    (0.47, 54.0),   # 上胸
    (0.57, 62.0),   # 中胸
    (0.68, 70.0),   # 肚子
    (0.79, 73.0),   # 大腿最宽
    (0.90, 69.0),
    (0.97, 58.0),
    (1.00, 46.0),
]

HEAD_T = 0.24          # 头部中心所在的脊椎参数
NECK_T = 0.40

CAT_BLACK = (20, 19, 20)      # #141314
EYE_LIME = (212, 240, 68)     # #d4f044
PUPIL = (14, 14, 16)          # #0e0e10
WHISKER = (205, 208, 214, 138)  # rgba(205,208,214,0.54)
LEG_LINE = (210, 212, 216)
CREASE = (216, 218, 222)


def _ss(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3.0 - 2.0 * u)


def _xy(t):
    return (t.x(), t.y()) if hasattr(t, "x") else (t[0], t[1])


class CatRig:
    # --- 可被子类（皮肤）覆盖的配色，默认值即黑猫 ---
    FUR = CAT_BLACK          # 主体毛色
    EYE_IRIS = EYE_LIME      # 眼白（荧光绿）
    PUPIL_C = PUPIL          # 瞳孔
    WHISKER_C = WHISKER      # 胡须
    LEG_C = LEG_LINE         # 腿线
    EYE_X = 23.0             # 单侧眼心到中线的距离（单位 u）
    EYE_RX = 14.8            # 眼白半径
    EYE_RY = 13.4
    CREASE_C = CREASE        # 手臂分离线

    def __init__(self):
        self.u = C.U
        self.breath = 0.0
        self.lean = 0.0
        self.sway = 0.0
        self.tilt = 0.0
        self.gaze = (0.0, 0.0)
        self.energy = 0.0
        self.blink = 0.0
        self.ear_l = 0.0
        self.ear_r = 0.0
        self.happy = 0.0
        # --- 表情 ---
        self.eye_open = 1.0     # 睁眼程度（<1=半眯，>1=瞪大）
        self.eye_arc = 0.0      # 0..1 眯眼笑（画成向上的弧，不画眼球）
        self.pupil = 1.0        # 瞳孔缩放
        self.ear_droop = 0.0    # 耳朵耷拉（chill）
        self.ear_perk = 0.0     # 耳朵前竖（嗨）
        self.wink = 0.0         # 单眼眨眼（0..1，作用在右眼）
        self.glasses = True     # 猫耳墨镜
        self.g_scale = 1.0      # 墨镜贴图缩放微调
        self.g_dy = 0.0         # 墨镜上下微调（单位 u）

    # ---------- 几何 ----------
    def spine(self, t):
        u = self.u
        ss = _ss(1.0 - t)
        x = C.CX + (self.lean * 26.0 + self.sway * 22.0) * u * ss
        hunch = (self.breath * 1.6 + self.energy * 3.2) * ss
        y = C.BASE_Y - 226.0 * u * (1.0 - t) - hunch * u
        return x, y

    def head_center(self):
        return self.spine(HEAD_T)

    def half_width(self, t):
        xs = [a for a, b in SLICES]
        if t <= xs[0]:
            return SLICES[0][1]
        for i in range(len(xs) - 1):
            if xs[i] <= t <= xs[i + 1]:
                k = (t - xs[i]) / max(1e-6, xs[i + 1] - xs[i])
                return SLICES[i][1] * (1 - k) + SLICES[i + 1][1] * k
        return SLICES[-1][1]

    def crown_point(self):
        hcx, hcy = self.head_center()
        rel = self.spine(0.11)[1] - hcy
        return (hcx - rel * math.sin(self.tilt), hcy + rel * math.cos(self.tilt))

    def _slices_points(self):
        """KuroCat 的柔性脊椎：t<=0.38 的部分绕头心按 headTilt 旋转"""
        u = self.u
        hcx, hcy = self.head_center()
        belly = 1.0 + self.energy * 0.006 + self.breath * 0.004
        left, right = [], []
        for t, hw in SLICES:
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

    def body_path(self):
        """traceBodyPath()：过中点二次曲线 + 头顶圆弧收口，1:1 对应源码 6207-6237"""
        left, right = self._slices_points()
        ca, sa = math.cos(self.tilt), math.sin(self.tilt)
        cx_, cy_ = self.crown_point()
        bx, by = self.spine(1.0)

        p = QPainterPath()
        p.moveTo(left[0][0] + 14 * ca + 6 * sa, left[0][1] + 14 * sa - 6 * ca)
        p.quadTo(cx_, cy_ - 2, right[0][0] - 14 * ca + 6 * sa, right[0][1] - 14 * sa - 6 * ca)
        p.lineTo(right[0][0], right[0][1])
        for i in range(len(right) - 1):
            x0, y0 = right[i]
            x1, y1 = right[i + 1]
            p.quadTo(x0, y0, (x0 + x1) * 0.5, (y0 + y1) * 0.5)
        p.lineTo(right[-1][0], right[-1][1])
        p.quadTo(bx, by + 6 * self.u, left[-1][0], left[-1][1])
        for i in range(len(left) - 1, 0, -1):
            x0, y0 = left[i]
            x1, y1 = left[i - 1]
            p.quadTo(x0, y0, (x0 + x1) * 0.5, (y0 + y1) * 0.5)
        p.lineTo(left[0][0], left[0][1])
        p.closeSubpath()
        return p

    def merged_body_path(self):
        return self.body_path()

    # ---------- 绘制 ----------
    def draw_body(self, pr):
        u = self.u
        pr.setPen(Qt_no_pen())
        pr.setBrush(QColor(*self.FUR))

        # 1) 坐底的两只后脚（先画，同色，被身体盖住一半）
        bx, by = self.spine(1.0)
        for dx, dy, w, h in ((-42.0, -3.0, 14.5, 11.5), (32.0, -1.0, 15.0, 11.5)):
            pr.drawEllipse(QPointF(bx + dx * u, by + dy * u), w * u, h * u)

        # 2) 整只猫 = 一条填充路径
        pr.drawPath(self.body_path())

        # 3) 耳朵（画在身体之后，同一黑色，耳根自然消失）
        self._draw_ears(pr)

        # 4) 头部零件
        hcx, hcy = self.head_center()
        pr.save()
        pr.translate(hcx, hcy)
        pr.rotate(math.degrees(self.tilt))
        self._draw_face_extras(pr)
        self._draw_whiskers(pr)
        self._draw_eyes(pr)
        if self.glasses:
            self._draw_glasses(pr)
        pr.restore()

        # 5) 肚子上的前腿白线：按要求去掉

    def _draw_face_extras(self, pr):
        """画在眼睛之前的脸部零件（猫没有；柴犬在这里画口鼻和眉点）"""
        pass

    def _draw_ears(self, pr):
        """drawOneEar()：translate(±33,-28) rotate(±0.08)，纯黑无内耳"""
        u = self.u
        hcx, hcy = self.head_center()
        pr.save()
        pr.translate(hcx, hcy)
        pr.rotate(math.degrees(self.tilt))
        pr.scale(u, u)
        pr.setPen(Qt_no_pen())
        pr.setBrush(QColor(*self.FUR))
        for sgn, tw in ((-1.0, self.ear_l), (1.0, self.ear_r)):
            pr.save()
            pr.translate(sgn * 33.0, -28.0 + self.ear_droop * 13.0)
            pr.rotate(math.degrees(sgn * (0.08 + tw * 0.10 + self.ear_droop * 0.34 - self.ear_perk * 0.30)))
            s_ = sgn
            ear = QPainterPath(QPointF(s_ * 19, 20))
            ear.cubicTo(QPointF(s_ * 19, -8), QPointF(s_ * 12, -23), QPointF(s_ * 3, -21))
            ear.cubicTo(QPointF(s_ * -8, -18), QPointF(s_ * -16, -6), QPointF(s_ * -21, 8))
            ear.closeSubpath()
            pr.drawPath(ear)
            pr.restore()
        pr.restore()

    def _draw_whiskers(self, pr):
        """源码 6500-6518：每侧 3 根，±34 -> ±46"""
        u = self.u
        pen = QPen(QColor(*self.WHISKER_C))
        pen.setWidthF(max(0.8, 1.05 * u))
        pen.setCapStyle(Qt_round_cap())
        pr.setPen(pen)
        pr.setBrush(Qt_no_brush())
        for i in range(3):
            y = (16.0 + i * 5.0) * u
            slant = (2.0 + i * 1.1) * u
            pr.drawLine(QPointF(-34 * u, y), QPointF(-46 * u, y + slant))
            pr.drawLine(QPointF(34 * u, y), QPointF(46 * u, y + slant))

    def _draw_eyes(self, pr):
        """drawEyes() 骨架 + 表情：眯眼笑 / 半眯（盖眼皮）/ 瞪大 / 眨眼"""
        u = self.u
        rx = self.EYE_RX * u
        eye_open = self.eye_open
        ry = self.EYE_RY * u * (1.0 if eye_open <= 1.0 else 1.0 + (eye_open - 1.0) * 0.95)
        _clip_saved = False
        if self.glasses:          # 半透明镜片：眼睛照常画，只用镜片开口裁一下边
            _lens0 = self._lens_shape()
            _clip = QPainterPath()
            for _sg in (-1.0, 1.0):
                _tr = QTransform()
                _tr.translate(_sg * self.EYE_X * u, -1.0 * u)
                _tr.scale(_sg, 1.0)
                _clip = _clip.united(_tr.map(_lens0))
            pr.save()
            pr.setClipPath(_clip)
            rx *= 0.86          # 略收，正好落在镜片里
            ry *= 0.86
            _clip_saved = True

        for _i, ex in enumerate((-self.EYE_X * u, self.EYE_X * u)):
            pr.save()
            pr.translate(ex, 0)

            # 眯眼笑：直接画一道向上的荧光绿弧
            if self.eye_arc > 0.5:
                pen = QPen(QColor(*self.EYE_IRIS))
                pen.setWidthF(2.9 * u)
                pen.setCapStyle(Qt_round_cap())
                pr.setPen(pen)
                pr.setBrush(Qt_no_brush())
                arc = QPainterPath(QPointF(-13.0 * u, 2.6 * u))
                arc.quadTo(QPointF(0, -4.4 * u), QPointF(13.0 * u, 2.6 * u))
                pr.drawPath(arc)
                pr.restore()
                continue

            # 几乎闭上：画一道懒懒的横线
            if eye_open < 0.18 or self.blink > 0.94:
                pen = QPen(QColor(*self.EYE_IRIS))
                pen.setWidthF(2.9 * u)
                pen.setCapStyle(Qt_round_cap())
                pr.setPen(pen)
                pr.setBrush(Qt_no_brush())
                arc = QPainterPath(QPointF(-13.5 * u, -0.5 * u))
                arc.quadTo(QPointF(0, 1.6 * u), QPointF(13.5 * u, 1.2 * u))
                pr.drawPath(arc)
                pr.restore()
                continue

            # 眼白（荧光绿）
            self._draw_eye_ball(pr, rx, ry)

            # 竖瞳
            pupil_rx = min(rx - 2.4 * u, (6.2 + self.energy * 1.4) * self.pupil * u)
            pupil_ry = min(ry - 1.4 * u, (8.8 + self.energy * 0.8) * self.pupil * u)
            pupil_rx = max(1.6 * u, pupil_rx)
            pupil_ry = max(2.0 * u, pupil_ry)
            if self.glasses:      # 瞳孔跟着缩，整只眼才落在镜片里
                pupil_rx *= 0.92
                pupil_ry *= 0.94
            max_tx = max(1.4 * u, rx - pupil_rx - 1.0 * u)
            max_ty = max(1.2 * u, ry - pupil_ry - 0.6 * u)
            px = max(-max_tx, min(max_tx, self.gaze[0] * max_tx))
            py = max(-max_ty, min(max_ty, self.gaze[1] * max_ty))
            pr.setBrush(QColor(*self.PUPIL_C))
            self._draw_pupil(pr, px, py, pupil_rx, pupil_ry)

            # 眼皮：从上方盖下来（半眯 / 眨眼），把眼睛按成一条上平下圆的弧
            lid_cover = max((1.0 - eye_open) * 1.35, 0.0) + self.blink * 1.0
            if _i == 1:
                lid_cover += self.wink * 1.1
            if lid_cover > 0.02:
                cover_h = lid_cover * 2.0 * ry
                pr.setBrush(QColor(*self.FUR))
                pr.drawRect(QRectF(-rx - 3.0 * u, -ry - 3.0 * u, 2.0 * rx + 6.0 * u, cover_h))
            pr.restore()

        if _clip_saved:
            pr.restore()

    # ---------- 眼睛的可重写零件（默认即黑猫画法） ----------
    def _draw_eye_ball(self, pr, rx, ry):
        pr.setPen(Qt_no_pen())
        pr.setBrush(QColor(*self.EYE_IRIS))
        pr.drawEllipse(QPointF(0, 0), rx, ry)

    def _draw_pupil(self, pr, px, py, rx, ry):
        pr.setBrush(QColor(*self.PUPIL_C))
        pr.drawEllipse(QPointF(px, py), rx, ry)

    def _lens_shape(self):
        """镜片开口（单侧，以眼睛中心为原点）：给眼睛裁边用"""
        u = self.u
        p = QPainterPath()
        p.addEllipse(QPointF(0, 0), 15.2 * u, 12.3 * u)
        return p

    def _draw_glasses(self, pr):
        """直接用实拍猫耳墨镜贴图盖在脸上（镜片半透明，能透出眼睛）"""
        u = self.u
        pm = self._glasses_pm()
        if pm is None or pm.isNull():
            return
        pw, ph = float(pm.width()), float(pm.height())
        cx, cy, dist = pw * 0.50237, ph * 0.70059, pw * 0.37727
        s = (2.0 * self.EYE_X * u / dist) * self.g_scale   # 两边镜片中心距 = 眼距
        pr.save()
        pr.setRenderHint(QPainter_SmoothPixmap())
        pr.drawPixmap(QRectF(-cx * s, -cy * s + self.g_dy * u,
                             pw * s, ph * s),
                      pm, QRectF(pm.rect()))
        pr.restore()

    def _glasses_pm(self):
        if getattr(self, "_gpm", None) is None:
            pm = QPixmap(C.GLASSES_IMG)
            if pm.isNull():
                try:
                    pm = QPixmap(C.GLASSES_IMG.encode("utf-8").decode("utf-8"))
                except Exception:
                    pm = QPixmap()
            self._gpm = pm
        return self._gpm

    def _draw_idle_legs(self, pr):
        """drawPaw/idle：外侧腿弧 + 内侧腿缝，共 4 条线（比例与渐变照抄源码 8552-8609）"""
        u = self.u
        top = self.spine(0.66)
        mid = self.spine(0.84)
        bot = self.spine(1.0)
        grad = QLinearGradient(QPointF(top[0], top[1]), QPointF(bot[0], bot[1]))
        grad.setColorAt(0.0, QColor(*self.LEG_C, 0))
        grad.setColorAt(0.18, QColor(*self.LEG_C, 163))
        grad.setColorAt(0.92, QColor(*self.LEG_C, 158))
        grad.setColorAt(1.0, QColor(*self.LEG_C, 64))
        pen = QPen(grad, max(0.8, 1.4 * u))
        pen.setCapStyle(Qt_round_cap())
        pr.setPen(pen)
        pr.setBrush(Qt_no_brush())
        for sgn in (-1.0, 1.0):
            outer_top = top[0] + sgn * 41 * u
            outer_bot = bot[0] + sgn * 35 * u
            inner_top = top[0] + sgn * 6.5 * u
            inner_bot = bot[0] + sgn * 9.5 * u

            p = QPainterPath(QPointF(outer_top, top[1]))
            p.quadTo(QPointF(mid[0] + sgn * 41 * u, mid[1]), QPointF(outer_bot, bot[1] - 1 * u))
            pr.drawPath(p)

            pr.drawLine(QPointF(inner_top, top[1] + 10 * u), QPointF(inner_bot, bot[1] - 1 * u))

    # ---------- 手臂：drawPlumpCatArm ----------
    def draw_arm(self, pr, sgn, target, press=0.0):
        u = self.u
        sx, sy = self.spine(0.68)
        sx += sgn * self.half_width(0.68) * 0.72 * u
        tx, ty = _xy(target)

        dx, dy = tx - sx, ty - sy
        ln = max(1.0, math.hypot(dx, dy))
        ux, uy = dx / ln, dy / ln
        nx, ny = -uy, ux

        wrist = max(6 * u, ln - 8 * u)
        wx, wy = sx + ux * wrist, sy + uy * wrist

        # 手臂越长，稍微加粗一点，保持"胖手"的感觉（KuroCat 的手很短）
        kfat = max(1.0, min(1.32, ln / (58.0 * u)))
        r_sh = 15.0 * u * kfat
        r_wr = 10.6 * u * kfat
        paw_rx = 14.8 * u * (1 + press * 0.14)
        paw_ry = 12.0 * u * (1 - press * 0.12)

        bow_side = -1.0 if sgn < 0 else 1.0
        bow = min(7.5 * u, ln * 0.052)
        mx = (sx + wx) * 0.5 + bow_side * bow * abs(uy)
        my = (sy + wy) * 0.5 + bow * 0.45 * abs(ux)

        pr.setPen(Qt_no_pen())
        pr.setBrush(QColor(*self.FUR))

        arm = QPainterPath(QPointF(sx + nx * r_sh, sy + ny * r_sh))
        arm.quadTo(QPointF(mx + nx * r_sh * 0.86, my + ny * r_sh * 0.86),
                   QPointF(wx + nx * r_wr, wy + ny * r_wr))
        arm.lineTo(wx - nx * r_wr, wy - ny * r_wr)
        arm.quadTo(QPointF(mx - nx * r_sh * 0.86, my - ny * r_sh * 0.86),
                   QPointF(sx - nx * r_sh, sy - ny * r_sh))
        arm.closeSubpath()
        pr.drawPath(arm)
        pr.drawEllipse(QPointF(sx, sy), r_sh, r_sh)

        pr.drawEllipse(QPointF(tx, ty), paw_rx, paw_ry)

        # 手臂压过黑色身体处的两道浅灰分离线（KuroCat 的 withCrease，保留）
        if ln > 28 * u:
            for s2 in (-1.0, 1.0):
                csx = sx + ux * (ln * 0.18) + nx * s2 * r_sh * 0.86
                csy = sy + uy * (ln * 0.18) + ny * s2 * r_sh * 0.86
                cex = sx + ux * (ln * 0.72) + nx * s2 * r_wr * 1.02
                cey = sy + uy * (ln * 0.72) + ny * s2 * r_wr * 1.02
                g = QLinearGradient(QPointF(csx, csy), QPointF(cex, cey))
                g.setColorAt(0.0, QColor(*self.CREASE_C, 0))
                g.setColorAt(0.22, QColor(*self.CREASE_C, 166))
                g.setColorAt(0.84, QColor(*self.CREASE_C, 143))
                g.setColorAt(1.0, QColor(*self.CREASE_C, 0))
                pen = QPen(g, max(0.8, 1.3 * u))
                pen.setCapStyle(Qt_round_cap())
                pr.setPen(pen)
                pr.setBrush(Qt_no_brush())
                pr.drawLine(QPointF(csx, csy), QPointF(cex, cey))

    # ---------- 尾巴：drawTail ----------
    def tail_curve(self, target, k):
        """静止一支 S 钩（源码 5792-5801），k=1 末端落到按键"""
        u = self.u
        hx, hy = self.spine(0.84)
        drift = math.sin(self.sway * math.pi) * 2.0 * u
        sx = hx + 56 * u
        sy = hy - 2 * u
        rest = ((sx + 34 * u, sy + 4 * u + drift * 0.25),
                (sx + 38 * u, sy - 34 * u + drift * 0.45),
                (sx + 70 * u, sy - 35 * u + drift))
        if target is None or k <= 0.001:
            return (sx, sy), rest[0], rest[1], rest[2], 0.0

        tx, ty = _xy(target)
        reach = ((sx + (tx - sx) * 0.30, sy + (ty - sy) * 0.10),
                 (sx + (tx - sx) * 0.62, min(ty, sy) - 38 * u),
                 (tx, ty))
        kk = _ss(k)
        cp1 = (rest[0][0] + (reach[0][0] - rest[0][0]) * kk, rest[0][1] + (reach[0][1] - rest[0][1]) * kk)
        cp2 = (rest[1][0] + (reach[1][0] - rest[1][0]) * kk, rest[1][1] + (reach[1][1] - rest[1][1]) * kk)
        end = (rest[2][0] + (reach[2][0] - rest[2][0]) * kk, rest[2][1] + (reach[2][1] - rest[2][1]) * kk)
        return (sx, sy), cp1, cp2, end, kk

    def draw_tail(self, pr, target=None, k=0.0, press=0.0):
        """16 宽的纯黑圆头描边，无白尾尖"""
        u = self.u
        s, c1, c2, e, kk = self.tail_curve(target, k)
        pen = QPen(QColor(*self.FUR), 16.0 * u * (1.0 - 0.06 * press))
        pen.setCapStyle(Qt_round_cap())
        pen.setJoinStyle(Qt_round_join())
        pr.setPen(pen)
        pr.setBrush(Qt_no_brush())
        path = QPainterPath(QPointF(*s))
        path.cubicTo(QPointF(*c1), QPointF(*c2), QPointF(*e))
        pr.drawPath(path)
        # 压下去时尾尖压扁（源码 6103-6116）
        if kk > 0.02 and press > 0.05:
            pr.setPen(Qt_no_pen())
            pr.setBrush(QColor(*self.FUR))
            pr.drawEllipse(QPointF(*e), 8.8 * u * (1 + press * 0.16), 8.0 * u * (1 - press * 0.12))


# --- Qt 常量小包装 ---
def QPainter_SmoothPixmap():
    from PySide6.QtGui import QPainter
    return QPainter.RenderHint.SmoothPixmapTransform


def Qt_no_pen():
    from PySide6.QtCore import Qt
    return Qt.PenStyle.NoPen


def Qt_no_brush():
    from PySide6.QtCore import Qt
    return Qt.BrushStyle.NoBrush


def Qt_round_cap():
    from PySide6.QtCore import Qt
    return Qt.PenCapStyle.RoundCap


def Qt_round_join():
    from PySide6.QtCore import Qt
    return Qt.PenJoinStyle.RoundJoin