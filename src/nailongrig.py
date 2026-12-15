"""奶龙：第三套独立骨架。

和黑猫、赤柴一样只共用「动作状态机 + 画布接口」，几何全是自己的：
- 身体是一条从参考图逐档量出来的剖面（SLICES：距台面线 h -> 半宽 w，单位 u）
- 没有脖子、没有耳朵、没有腿：一颗大胖豆子直接墩在台面后面
- 米白肚皮、绿虹膜 + 黑瞳、橙色笑嘴，细黑描边
- 手从身体两侧垂下来按在转盘上，三根手指画在台面边上
- 尾巴：平时藏在身体后面（看不见），打拍子时才甩出来点右边的键

动画接口（draw_body / draw_arm / draw_tail）和另外两套完全一致，
petwindow 一行都不用为它改。
"""
import math

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import (QBrush, QColor, QLinearGradient, QPainter,
                           QPainterPath, QPen, QTransform)
import config as C
from catrig import CatRig

# --- 配色（从用户给的参考图取色） ---
FUR = (251, 219, 72)          # #FBDB48 身体黄
CREAM = (252, 242, 217)       # #FCF2D9 肚皮奶油
EYE_GREEN = (92, 186, 76)     # #5CBA4C 虹膜
EYE_RIM = (44, 96, 42)        # 眼睛外圈（比虹膜深一点的绿）
PUPIL = (18, 20, 16)
OUTLINE = (26, 22, 18)        # 勾线（近黑）
MOUTH_FILL = (247, 133, 32)   # #F7851F 嘴里的橙
MOUTH_LIP = (104, 42, 10)     # 上唇那道深线

# --- 身体剖面：距台面线的高度 h（u），半宽 w（u），按 h 从下往上 ---
# h<75 那段外轮廓其实就是两条胳膊的外沿，所以躯干直接取整条剖面，
# 胳膊画在身子里面（靠肚皮上那道折线分出胳膊），手再垂到台面以下。
TORSO = [
    (-30.0, 82.0), (-14.0, 87.0), (0.0, 90.0),
    (6.0, 92.0), (11.0, 93.5), (16.0, 94.8), (21.0, 95.8),
    (27.0, 96.4), (32.0, 96.3), (37.0, 95.6), (42.0, 94.3), (47.0, 92.7),
    (52.0, 90.6), (58.0, 88.5), (63.0, 85.7), (68.0, 82.8), (73.0, 79.5),
    (78.0, 75.8), (83.0, 72.1), (88.0, 67.6), (94.0, 62.9), (99.0, 58.1),
    (104.0, 54.4), (109.0, 51.5), (114.0, 49.4), (119.0, 47.7), (124.0, 46.5),
    (130.0, 45.5), (135.0, 44.7), (140.0, 43.7), (145.0, 42.4), (150.0, 40.5),
    (155.0, 38.2), (160.0, 35.1), (166.0, 30.3), (171.0, 23.4), (175.0, 14.0),
]
TOP_H = 177.0                 # 头顶

EYE_Y = 140.4                 # 眼睛中心离台面线的高度
EYE_SEP = 26.4                # 单侧眼心到中线的距离
EYE_RX, EYE_RY = 10.6, 11.8
PUPIL_RX, PUPIL_RY = 5.8, 6.2
PUPIL_DY = 0.6                # 瞳仁比眼心略低一点

MOUTH_Y = 117.0
MOUTH_HW = 20.0

LINE = 1.5                    # 身体勾线宽（u）

# 胳膊：肩点（离中线/离台面线）和粗细，手搭在转盘上
SH_X, SH_H = 58.0, 62.0
SH_R, WR_R = 24.0, 16.8
HAND_IN = 0.74                # 手落在转盘上的横向位置（相对中线到转盘心的比例）


def _cr(pts, n=7):
    """Catmull-Rom 采样：把稀疏的量点插成顺滑的一串点。"""
    out = []
    for i in range(len(pts) - 1):
        p0 = pts[max(0, i - 1)]
        p1 = pts[i]
        p2 = pts[i + 1]
        p3 = pts[min(len(pts) - 1, i + 2)]
        for j in range(n):
            t = j / float(n)
            t2, t3 = t * t, t * t * t
            x = 0.5 * (2 * p1[0] + (-p0[0] + p2[0]) * t
                       + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2
                       + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
            y = 0.5 * (2 * p1[1] + (-p0[1] + p2[1]) * t
                       + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2
                       + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
            out.append((x, y))
    out.append(pts[-1])
    return out


def _smooth_pts(pts, passes=2):
    """量点是从图上量的，带着手抖的噪声；先做几遍 [1,2,1] 平滑再描线。"""
    cur = [(float(a), float(b)) for a, b in pts]
    for _ in range(passes):
        nxt = [cur[0]]
        for i in range(1, len(cur) - 1):
            nxt.append(((cur[i - 1][0] + 2.0 * cur[i][0] + cur[i + 1][0]) * 0.25,
                        (cur[i - 1][1] + 2.0 * cur[i][1] + cur[i + 1][1]) * 0.25))
        nxt.append(cur[-1])
        cur = nxt
    return cur


def _poly_path(pts):
    p = QPainterPath(QPointF(*pts[0]))
    for q in pts[1:]:
        p.lineTo(QPointF(*q))
    p.closeSubpath()
    return p


def _round_path(pts):
    """点列 -> 二次贝塞尔穿中点的闭合曲线：一阶导连续，放大也看不到折角。"""
    n = len(pts)

    def mid(a, b):
        return QPointF((a[0] + b[0]) * 0.5, (a[1] + b[1]) * 0.5)

    start = mid(pts[-1], pts[0])
    p = QPainterPath(start)
    for i in range(n):
        cur = pts[i]
        nxt = pts[(i + 1) % n]
        p.quadTo(QPointF(*cur), mid(cur, nxt))
    p.closeSubpath()
    return p


def _cr_closed_path(pts):
    """闭合 Catmull-Rom（转成三次贝塞尔）：过每个点且处处 C1 连续，没有接缝折角。"""
    n = len(pts)
    p = QPainterPath(QPointF(*pts[0]))
    for i in range(n):
        p0 = pts[(i - 1) % n]
        p1 = pts[i]
        p2 = pts[(i + 1) % n]
        p3 = pts[(i + 2) % n]
        c1 = QPointF(p1[0] + (p2[0] - p0[0]) / 6.0, p1[1] + (p2[1] - p0[1]) / 6.0)
        c2 = QPointF(p2[0] - (p3[0] - p1[0]) / 6.0, p2[1] - (p3[1] - p1[1]) / 6.0)
        p.cubicTo(c1, c2, QPointF(*p2))
    p.closeSubpath()
    return p


class NailongRig(CatRig):
    # 奶龙没尾巴：打拍子不甩尾巴，改成两只手自己伸过去按
    TAIL_AS_HAND = True
    TAIL_TARGETS = C.LEFT_TARGETS + C.RIGHT_TARGETS
    TAIL_OVER_ARMS = False
    DEF_GLASSES = False       # 奶龙默认不戴墨镜（参考图本来就没有）
    EYE_X = EYE_SEP           # 给墨镜贴图对齐用

    def __init__(self):
        super().__init__()
        self.glasses = False
        self._body = None
        self._cream = None
        self._cream_clip_path = None
        self._mouth = None
        self._mouth_in = None
        self._outside_body_w = None
        self._outside_key = None

    # ---------- 变换 ----------
    def k(self):
        return self.u * (1.0 + self.breath * 0.008 + self.energy * 0.006)

    def xf(self):
        """身体这套变换：原点 = 台面线上沿的中点，呼吸时从这里往上长。"""
        t = QTransform()
        t.translate(C.CX, C.DECK_TOP)
        t.scale(self.k(), self.k())
        t.rotate(self.lean * 1.6 + self.sway * 1.1)
        return t

    def body_xf(self, pr):
        pr.setTransform(self.xf(), True)

    # ---------- 形状 ----------
    def body_path(self):
        """局部坐标：原点 = 台面线上沿的中点，y 向上为负，单位 u。"""
        if self._body is not None:
            return self._body
        left = [(-w, -h) for h, w in _smooth_pts(TORSO, 2)]
        left.append((0.0, -TOP_H))
        poly = _cr(left, 10)
        right = [(-x, y) for x, y in reversed(poly)]
        self._body = _round_path(poly + right)
        return self._body

    def cream_path(self):
        if self._cream is None:
            p = QPainterPath()
            p.addEllipse(QPointF(0.0, 8.0), 64.0, 80.0)
            self._cream = p
        return self._cream

    def mouth_path(self):
        """橙色薄月牙：上唇那道深线压在它顶上，两头翘起来。"""
        if self._mouth is None:
            hw = MOUTH_HW
            y0 = -MOUTH_Y
            top_l = QPointF(-hw, y0 - 3.2)
            top_r = QPointF(hw, y0 - 2.8)
            p = QPainterPath(top_l)
            p.quadTo(QPointF(-hw * 0.5, y0 - 0.6), QPointF(0.0, y0 - 1.4))
            p.quadTo(QPointF(hw * 0.5, y0 - 0.4), top_r)
            p.quadTo(QPointF(hw * 0.55, y0 + 4.4), QPointF(0.0, y0 + 3.4))
            p.quadTo(QPointF(-hw * 0.55, y0 + 4.6), top_l)
            p.closeSubpath()
            self._mouth = p
        return self._mouth

    # ---------- 身体 ----------
    def draw_body(self, pr):
        pr.save()
        self.body_xf(pr)

        body = self.body_path()

        # 1) 黄底
        pr.setPen(Qt.PenStyle.NoPen)
        pr.setBrush(QColor(*FUR))
        pr.drawPath(body)

        # 2) 米白肚皮（裁在身体里，下沿收到台面线以下一点就停：
        #    再往下会被台面挡住，而台面四角是透明的，漏出来就成了怪三角）
        pr.save()
        pr.setClipPath(body)
        pr.setClipRect(QRectF(-140.0, -300.0, 280.0, 310.0))
        pr.setBrush(QColor(*CREAM))
        pr.drawPath(self.cream_path())
        pr.restore()

        # 3) 勾线
        pen = QPen(QColor(*OUTLINE))
        pen.setWidthF(LINE)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        pr.setPen(pen)
        pr.setBrush(Qt.BrushStyle.NoBrush)
        pr.drawPath(body)

        # 4) 脸
        self._draw_face(pr)
        pr.restore()

    # ---------- 脸 ----------
    def _draw_face(self, pr):
        open_k = max(0.08, min(1.25, self.eye_open))
        if self.blink > 0.94 or self.wink > 0.94:
            open_k *= 0.10

        for i, ex in enumerate((-EYE_SEP, EYE_SEP)):
            pr.save()
            pr.translate(ex, -EYE_Y)

            # 眯眼笑：一道向上的弧
            if self.eye_arc > 0.5:
                pen = QPen(QColor(*EYE_RIM))
                pen.setWidthF(2.2)
                pen.setCapStyle(Qt.PenCapStyle.RoundCap)
                pr.setPen(pen)
                pr.setBrush(Qt.BrushStyle.NoBrush)
                arc = QPainterPath(QPointF(-8.6, 1.8))
                arc.quadTo(QPointF(0.0, -4.2), QPointF(8.6, 1.8))
                pr.drawPath(arc)
                pr.restore()
                continue

            # 快闭上了：一条横线
            if open_k < 0.22:
                pen = QPen(QColor(*PUPIL))
                pen.setWidthF(2.2)
                pen.setCapStyle(Qt.PenCapStyle.RoundCap)
                pr.setPen(pen)
                pr.setBrush(Qt.BrushStyle.NoBrush)
                pr.drawLine(QPointF(-8.4, 0.0), QPointF(8.4, 0.2))
                pr.restore()
                continue

            # 绿虹膜 + 深色细圈
            pr.setBrush(QColor(*EYE_GREEN))
            pr.setPen(QPen(QColor(*EYE_RIM), 1.25))
            pr.drawEllipse(QPointF(0.0, 0.0), EYE_RX, EYE_RY * open_k)

            # 黑瞳（跟着注视方向偏一点）
            if open_k > 0.30:
                max_tx = max(0.6, EYE_RX - PUPIL_RX - 0.9)
                max_ty = max(0.5, EYE_RY * open_k - PUPIL_RY - 0.7)
                px = max(-max_tx, min(max_tx, self.gaze[0] * max_tx))
                py = max(-max_ty, min(max_ty, self.gaze[1] * max_ty)) + PUPIL_DY
                pr.setPen(Qt.PenStyle.NoPen)
                pr.setBrush(QColor(*PUPIL))
                pr.drawEllipse(QPointF(px, py), PUPIL_RX, PUPIL_RY * max(0.3, open_k))

            # 眼皮：半眯时从上往下盖
            lid = max(0.0, 1.0 - open_k) * 1.15 + self.blink * 1.0
            if i == 1:
                lid += self.wink * 1.05
            if lid > 0.03:
                pr.setPen(Qt.PenStyle.NoPen)
                pr.setBrush(QColor(*FUR))
                pr.drawRect(QRectF(-EYE_RX - 3.0, -EYE_RY - 3.0,
                                   2 * EYE_RX + 6.0, lid * 2.0 * EYE_RY))
            pr.restore()

        # 嘴：橙色月牙 + 上唇一道深线
        mouth = self.mouth_path()
        pr.setPen(Qt.PenStyle.NoPen)
        pr.setBrush(QColor(*MOUTH_FILL))
        pr.drawPath(mouth)
        pen = QPen(QColor(*MOUTH_LIP))
        pen.setWidthF(2.1)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        pr.setPen(pen)
        pr.setBrush(Qt.BrushStyle.NoBrush)
        lip = QPainterPath(QPointF(-MOUTH_HW, -MOUTH_Y - 4.0))
        lip.quadTo(QPointF(-MOUTH_HW * 0.5, -MOUTH_Y - 2.0), QPointF(0.0, -MOUTH_Y - 1.6))
        lip.quadTo(QPointF(MOUTH_HW * 0.5, -MOUTH_Y - 1.8), QPointF(MOUTH_HW, -MOUTH_Y - 3.4))
        pr.drawPath(lip)

        if getattr(self, "glasses", False):
            self._draw_glasses(pr)

    def _draw_glasses(self, pr):
        """奶龙自己的墨镜：两片圆镜 + 鼻梁（猫耳那套贴图套它脸上太怪了）。"""
        cy = -EYE_Y + self.g_dy
        rx, ry = EYE_RX + 3.2, EYE_RY + 2.0
        pr.save()
        pen = QPen(QColor(*OUTLINE))
        pen.setWidthF(1.6)
        pr.setPen(pen)
        pr.setBrush(QColor(24, 26, 32, 212))
        for ex in (-EYE_SEP, EYE_SEP):
            pr.drawEllipse(QPointF(ex, cy), rx, ry)
        pen.setWidthF(2.0)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        pr.setPen(pen)
        pr.drawLine(QPointF(-EYE_SEP + rx, cy), QPointF(EYE_SEP - rx, cy))
        # 一道高光，别是两块死黑
        pr.setPen(QPen(QColor(255, 255, 255, 120), 1.9))
        pr.setBrush(Qt.BrushStyle.NoBrush)
        for ex, s in ((-EYE_SEP, -1.0), (EYE_SEP, 1.0)):
            arc = QPainterPath(QPointF(ex + s * rx * 0.62, cy - ry * 0.54))
            arc.quadTo(QPointF(ex + s * rx * 0.30, cy - ry * 0.86),
                       QPointF(ex - s * rx * 0.06, cy - ry * 0.80))
            pr.drawPath(arc)
        pr.restore()

    # ---------- 手 ----------
    def _cream_clip(self):
        """肚皮范围（裁在身体里），胳膊只在肚皮上露出折线。"""
        if self._cream_clip_path is None:
            self._cream_clip_path = self.cream_path().intersected(self.body_path())
        return self._cream_clip_path

    def _outside_sig(self):
        """身子轮廓每帧都在动（呼吸/摇摆），这个签名变了才重算裁剪区。"""
        return (round(self.k(), 2), round(self.lean * 1.6 + self.sway * 1.1, 1))

    def draw_arm(self, pr, sgn, target, press=0.0):
        k = self.k()
        sp = self.xf().map(QPointF(sgn * SH_X, -SH_H))     # 肩点：身子侧面
        sx, sy = sp.x(), sp.y()
        tx = target.x() if hasattr(target, "x") else target[0]
        ty = target.y() if hasattr(target, "y") else target[1]
        # 手往中间收一点、往上提一点：看着像"搭在"转盘上，不是插进台面里
        tx = C.CX + (tx - C.CX) * HAND_IN
        ty -= 11.0 * k

        dx, dy = tx - sx, ty - sy
        ln = max(1.0, math.hypot(dx, dy))
        ux, uy = dx / ln, dy / ln
        nx, ny = -uy, ux

        r_sh = SH_R * k
        r_wr = WR_R * k
        paw_rx = 21.0 * k * (1.0 + press * 0.07)
        paw_ry = 17.0 * k * (1.0 - press * 0.05)

        wrist = max(2.0, ln - 8.0 * k)
        wx, wy = sx + ux * wrist, sy + uy * wrist

        # 中段往外鼓出去一点：参考图里胳膊肘是往外顶的
        bow = min(8.0 * k, ln * 0.10)
        mx = (sx + wx) * 0.5 + sgn * bow
        my = (sy + wy) * 0.5 + ny * bow * 0.2

        # 内沿 / 外沿：法线方向随左右翻，+1 那只取 +n、左边那只取 -n 才是朝身体内侧
        s_in = 1.0 if sgn > 0 else -1.0
        inx, iny = nx * s_in, ny * s_in
        ox, oy = -inx, -iny                    # 朝身体外侧
        inner_sh = QPointF(sx + inx * r_sh, sy + iny * r_sh)
        inner_wr = QPointF(wx + inx * r_wr, wy + iny * r_wr)
        inner_ctl = QPointF(mx + inx * r_sh * 0.94, my + iny * r_sh * 0.94)

        # 一整条闭合曲线把「肩帽 - 外沿 - 肘 - 腕 - 爪子」串起来，
        # 不再用 圆+胶囊+椭圆 拼（拼出来的接缝都是折角，放大就是手画感）
        sxo = -1.0 if sgn < 0 else 1.0
        ring = [
            (sx - ux * r_sh * 0.98, sy - uy * r_sh * 0.98),          # 肩帽顶
            (sx + ox * r_sh, sy + oy * r_sh),                        # 肩外
            (mx + ox * (r_sh * 0.95 + bow), my + oy * (r_sh * 0.95 + bow)),   # 肘外（鼓）
            (wx + ox * r_wr, wy + oy * r_wr),                        # 腕外
            (tx + sxo * paw_rx * 0.88, ty + paw_ry * 0.42),          # 爪外
            (tx + sxo * paw_rx * 0.60, ty + paw_ry * 0.86),
            (tx, ty + paw_ry),                                       # 爪底
            (tx - sxo * paw_rx * 0.60, ty + paw_ry * 0.86),
            (tx - sxo * paw_rx * 0.88, ty + paw_ry * 0.42),          # 爪内
            (wx + inx * r_wr, wy + iny * r_wr),                      # 腕内
            (mx + inx * (r_sh * 0.95 + bow * 0.5), my + iny * (r_sh * 0.95 + bow * 0.5)),
            (sx + inx * r_sh, sy + iny * r_sh),                      # 肩内
        ]
        leg = _cr_closed_path(ring)
        leg.setFillRule(Qt.FillRule.WindingFill)

        # 肚皮上那道折线：单独的开口曲线，两头交给裁剪去切，不会在肩上绕出小钩子
        crease = QPainterPath(inner_sh)
        crease.quadTo(inner_ctl, inner_wr)

        pen = QPen(QColor(*OUTLINE))
        pen.setWidthF(max(1.0, 1.45 * k))
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)

        xf = self.xf()
        body_w = xf.map(self.body_path())
        deck = QRectF(-8.0, C.DECK_TOP, C.TABLE_W + 16.0, C.TABLE_H + 8.0)

        # 1) 整条胳膊直接铺黄：身子是同一个黄，落在身子里看不出接缝；
        #    胳膊甩到身前、露到身子外面那一段也是黄的，勾线交给第 3 步
        pr.save()
        pr.setPen(Qt.PenStyle.NoPen)
        pr.setBrush(QColor(*FUR))
        pr.drawPath(leg)
        pr.restore()

        # 1.2) 掌心靠下那点阴影：参考图里手掌下半是压深的暖橙，微微发黑才像按在台面上
        pr.save()
        pr.setClipPath(leg)
        grad = QLinearGradient(QPointF(tx, ty - paw_ry * 0.58),
                               QPointF(tx, ty + paw_ry * 1.04))
        grad.setColorAt(0.0, QColor(150, 96, 14, 0))
        grad.setColorAt(0.40, QColor(150, 96, 14, 58))
        grad.setColorAt(0.74, QColor(158, 92, 10, 118))
        grad.setColorAt(1.0, QColor(104, 54, 2, 176))
        pr.setPen(Qt.PenStyle.NoPen)
        pr.setBrush(QBrush(grad))
        pr.drawEllipse(QPointF(tx, ty), paw_rx * 1.10, paw_ry * 1.14)
        pr.restore()

        # 2) 肚皮上那道折线（裁在肚皮里，上端自然收在肚皮边缘）
        pr.save()
        pr.setClipPath(xf.map(self._cream_clip()))
        pr.setPen(pen)
        pr.setBrush(Qt.BrushStyle.NoBrush)
        pr.drawPath(crease)
        pr.restore()

        # 3) 勾线拆两段，保证整条外沿是一条连续的线：
        #    3a 台面以下，整圈都描（手压在转盘上要有边）
        pr.save()
        pr.setClipRect(deck)
        pr.setPen(pen)
        pr.setBrush(Qt.BrushStyle.NoBrush)
        pr.drawPath(leg)
        pr.restore()

        #    3b 台面以上，只描露在身子外面的那一段（身子里面那截由身体轮廓负责）
        if self._outside_body_w is None or self._outside_key != self._outside_sig():
            clip = QPainterPath()
            clip.addRect(QRectF(-4.0, -4.0, C.WIN_W + 8.0, C.DECK_TOP + 4.0))
            self._outside_body_w = clip.subtracted(body_w)
            self._outside_key = self._outside_sig()
        pr.save()
        pr.setClipPath(self._outside_body_w)
        pr.setPen(pen)
        pr.setBrush(Qt.BrushStyle.NoBrush)
        pr.drawPath(leg)
        pr.restore()

        # 4) 三根手指：短一点、收在爪子边沿上，别像三道划痕
        toe = QPen(QColor(58, 34, 6))
        toe.setWidthF(max(0.85, 1.1 * k))
        toe.setCapStyle(Qt.PenCapStyle.RoundCap)
        pr.setPen(toe)
        pr.setBrush(Qt.BrushStyle.NoBrush)
        for i in (-1.0, 0.0, 1.0):
            px = tx + i * paw_rx * 0.40
            top = ty + paw_ry * (0.50 + 0.05 * abs(i))
            bot = ty + paw_ry * (0.96 - 0.02 * abs(i))
            g = QPainterPath(QPointF(px, top))
            g.quadTo(QPointF(px + i * paw_rx * 0.09, (top + bot) * 0.5),
                     QPointF(px + i * paw_rx * 0.05, bot))
            pr.drawPath(g)

    # ---------- 尾巴：奶龙没有，拍子全靠两只手 ----------
    def draw_tail(self, pr, target=None, k=0.0, press=0.0):
        return

    # ---------- 兼容 ----------
    def crown_point(self):
        p = self.xf().map(QPointF(0.0, -TOP_H))
        return (p.x(), p.y())

    def merged_body_path(self):
        return self.body_path()

    def _draw_whiskers(self, pr):
        pass


