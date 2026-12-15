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
from PySide6.QtGui import QColor, QPainter, QPainterPath, QPen, QTransform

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
    (-30.0, 78.0),
    (0.0, 85.6), (6.0, 89.6), (11.0, 92.7), (16.0, 94.9), (21.0, 95.9),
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
SH_R, WR_R = 22.5, 16.5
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


def _poly_path(pts):
    p = QPainterPath(QPointF(*pts[0]))
    for q in pts[1:]:
        p.lineTo(QPointF(*q))
    p.closeSubpath()
    return p


class NailongRig(CatRig):
    # 尾巴只够得到右边最外侧那几个键（太靠中间会被胳膊挡掉）
    TAIL_TARGETS = ["R3", "R7"]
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
        left = [(-w, -h) for h, w in TORSO]
        left.append((0.0, -TOP_H))
        poly = _cr(left, 7)
        right = [(-x, y) for x, y in reversed(poly)]
        self._body = _poly_path(poly + right)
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

        # 2) 米白肚皮（裁在身体里）
        pr.save()
        pr.setClipPath(body)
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
        paw_rx = 18.0 * k * (1.0 + press * 0.07)
        paw_ry = 15.0 * k * (1.0 - press * 0.05)

        wrist = max(2.0, ln - 9.0 * k)
        wx, wy = sx + ux * wrist, sy + uy * wrist

        # 中段往外鼓出去一点：参考图里胳膊肘是往外顶的
        bow = min(11.0 * k, ln * 0.13)
        mx = (sx + wx) * 0.5 + sgn * bow
        my = (sy + wy) * 0.5 + ny * bow * 0.2

        arm = QPainterPath(QPointF(sx + nx * r_sh, sy + ny * r_sh))
        arm.quadTo(QPointF(mx + nx * r_sh * 0.94, my + ny * r_sh * 0.94),
                   QPointF(wx + nx * r_wr, wy + ny * r_wr))
        arm.lineTo(QPointF(wx - nx * r_wr, wy - ny * r_wr))
        arm.quadTo(QPointF(mx - nx * r_sh * 0.94, my - ny * r_sh * 0.94),
                   QPointF(sx - nx * r_sh, sy - ny * r_sh))
        arm.closeSubpath()

        paw = QPainterPath()
        paw.addEllipse(QPointF(tx, ty), paw_rx, paw_ry)
        shoulder = QPainterPath()
        shoulder.addEllipse(QPointF(sx, sy), r_sh * 1.06, r_sh * 1.06)

        leg = arm.united(paw).united(shoulder)
        leg.setFillRule(Qt.FillRule.WindingFill)

        pen = QPen(QColor(*OUTLINE))
        pen.setWidthF(max(1.0, 1.5 * k))
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)

        xf = self.xf()
        body_w = xf.map(self.body_path())
        deck = QRectF(-8.0, C.DECK_TOP, C.TABLE_W + 16.0, C.TABLE_H + 8.0)

        # 1) 身子里那截：只铺黄，盖住肚皮，不勾边（外轮廓交给 draw_body 那一圈）
        pr.save()
        pr.setClipPath(body_w)
        pr.setPen(Qt.PenStyle.NoPen)
        pr.setBrush(QColor(*FUR))
        pr.drawPath(leg)
        pr.restore()

        # 2) 肚皮上那道折线
        pr.save()
        pr.setClipPath(xf.map(self._cream_clip()))
        pr.setPen(pen)
        pr.setBrush(Qt.BrushStyle.NoBrush)
        pr.drawPath(leg)
        pr.restore()

        # 3) 台面线以下：手压在转盘上，这一段自己带勾线
        pr.save()
        pr.setClipRect(deck)
        pr.setPen(Qt.PenStyle.NoPen)
        pr.setBrush(QColor(*FUR))
        pr.drawPath(leg)
        pr.setPen(pen)
        pr.setBrush(Qt.BrushStyle.NoBrush)
        pr.drawPath(leg)
        pr.restore()

        # 4) 三根手指
        toe = QPen(QColor(*OUTLINE))
        toe.setWidthF(max(0.9, 1.4 * k))
        toe.setCapStyle(Qt.PenCapStyle.RoundCap)
        pr.setPen(toe)
        for i in (-1.0, 0.0, 1.0):
            px = tx + i * paw_rx * 0.40
            pr.drawLine(QPointF(px, ty + paw_ry * 0.20),
                        QPointF(px + i * paw_rx * 0.06, ty + paw_ry * 0.94))

    # ---------- 尾巴：平时藏在身子后面，打拍子才甩出来 ----------
    def _tail_pts(self, target, k):
        root = self.xf().map(QPointF(88.0, -46.0))
        kk = k * k * (3.0 - 2.0 * k)
        if target is None or kk <= 0.02:
            return None
        tx = target.x() if hasattr(target, "x") else target[0]
        ty = target.y() if hasattr(target, "y") else target[1]
        # 先往外甩再点到键上：两个控制点让尾巴画成一条外弧
        c1 = QPointF(root.x() + (tx - root.x()) * 0.30 + 14.0 * self.k(),
                     root.y() + (ty - root.y()) * 0.28)
        c2 = QPointF(tx + 18.0 * self.k() * (1.0 - kk),
                     ty - 30.0 * self.k() * (1.0 - kk))
        end = QPointF(root.x() + (tx - root.x()) * kk,
                      root.y() + (ty - root.y()) * kk)
        return root, c1, c2, end

    def draw_tail(self, pr, target=None, k=0.0, press=0.0):
        pts = self._tail_pts(target, k)
        if pts is None:
            return
        root, c1, c2, end = pts
        k = max(0.0, min(1.0, k))

        path = QPainterPath(root)
        path.cubicTo(c1, c2, end)

        # 一头粗一头细的短尾巴（不是一根等粗的管子）
        w_root = 13.0 * self.k()
        w_tip = 5.2 * self.k()
        n = 8
        left, right = [], []
        for i in range(n + 1):
            t = i / float(n)
            p = path.pointAtPercent(t)
            ang = math.radians(path.angleAtPercent(t))
            nx, ny = -math.sin(ang), math.cos(ang)
            hw = w_root + (w_tip - w_root) * t
            left.append((p.x() + nx * hw, p.y() + ny * hw))
            right.append((p.x() - nx * hw, p.y() - ny * hw))
        shape = _poly_path(left + list(reversed(right)))

        # 从身体后面伸出来：把身体轮廓挖掉
        clip = QPainterPath()
        clip.addRect(QRectF(-2000.0, -2000.0, 6000.0, 6000.0))
        clip = clip.subtracted(self.xf().map(self.body_path()))

        pr.save()
        pr.setOpacity(min(1.0, 0.25 + k * 1.6))
        pr.setClipPath(clip)
        pr.setBrush(QColor(*FUR))
        pen = QPen(QColor(*OUTLINE))
        pen.setWidthF(max(1.0, 1.5 * self.k()))
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        pr.setPen(pen)
        pr.drawPath(shape)
        pr.restore()

    # ---------- 兼容 ----------
    def crown_point(self):
        p = self.xf().map(QPointF(0.0, -TOP_H))
        return (p.x(), p.y())

    def merged_body_path(self):
        return self.body_path()

    def _draw_whiskers(self, pr):
        pass
