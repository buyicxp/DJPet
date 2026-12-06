"""赤柴：独立骨架。和黑猫只共用"动作状态机 + 画布接口"，几何全部自己一套。

所有形状来自 src/shibadata.py —— 那是用 tools/_trace.py 从参考图逐点描出来的，
坐标就是原图像素（原点 = 身体底部中心，y 向下）。所以比例、线条、色块都是原图的。

猫那边一行没动：CatRig 的 body_path / SLICES / spine 完全不参与这只狗的绘制。
"""
import math

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import (QColor, QPainter, QPainterPath, QPainterPathStroker,
                           QPen, QTransform)

import config as C
import shibadata as D
from catrig import CatRig

Qt_no_pen = Qt.PenStyle.NoPen
Qt_no_brush = Qt.BrushStyle.NoBrush
Qt_round_cap = Qt.PenCapStyle.RoundCap
Qt_round_join = Qt.PenJoinStyle.RoundJoin
Qt_flat_cap = Qt.PenCapStyle.FlatCap
QPainterHint = QPainter.RenderHint.SmoothPixmapTransform

FUR = (245, 168, 82)
CREAM = (252, 244, 228)
NOSE_C = (46, 36, 34)
OUTLINE = (58, 38, 26)
EYE_GREEN = (186, 226, 62)

K_PER_U = 0.2925            # 原图 1 px = 0.3289 * u
LINE = 10.0                 # 原图勾线宽度（px）
HEAD_C = (-16.0, -505.0)    # 头心（原图局部坐标）
BODY_CUT_Y = -72.0          # 身体底边横切位置（局部坐标，落在台面线下面，看不见）
DOG_G_DY = 0.0              # 墨镜上下微调（原图像素）


def _path(pts, close=True):
    p = QPainterPath(QPointF(*pts[0]))
    for q in pts[1:]:
        p.lineTo(QPointF(*q))
    if close:
        p.closeSubpath()
    return p


def _ellipse(cx, cy, rx, ry):
    p = QPainterPath()
    p.addEllipse(QPointF(cx, cy), rx, ry)
    return p


class ShibaRig(CatRig):
    # 尾巴甩动时只打右边的键
    TAIL_TARGETS = ["R7", "R8"]
    TAIL_OVER_ARMS = False
    IS_SHIRA = True

    def __init__(self):
        super().__init__()
        self.g_scale = 1.0
        self._body = None
        self._cream = None
        self._tail = None

    # ---------- 坐标 ----------
    def k(self):
        return self.u * K_PER_U

    def anchor(self):
        return (C.CX, C.BASE_Y)

    def _local_to_screen(self, x, y):
        k = self.k()
        ax, ay = self.anchor()
        return (ax + x * k, ay + y * k)

    # ---------- 形状（懒构建）----------
    def _build(self):
        if self._body is not None:
            return
        body = _path(D.BODY)
        tail = _path(D.TAIL)
        self._tail = tail
        # 参考图两条前腿中间那道深 V 缝会把身体底边顶出一个缺口，
        # 整体下移之后这个缺口正好露在台面上沿——直接在台面线下面横切掉
        cut = QPainterPath()
        cut.addRect(QRectF(-4000.0, -4000.0, 8000.0, 4000.0 - BODY_CUT_Y))
        self._body = body.intersected(cut)      # 不挖洞：挖了会多出一圈线（两层尾巴）
        self._cream = _path(D.CREAM)
        self._ears = [_path(p) for p in (D.EAR_IN0, D.EAR_IN1)]
        self._brows = [_path(p) for p in (D.BROW0, D.BROW1)]
        self._paws = []
        for i in range(8):
            pts = getattr(D, "HIND%d" % i, None)
            if pts:
                self._paws.append(_path(pts))
        self._nose = _path(D.NOSE_MOUTH)
        self._smile = _path(D.SMILE)
        self._tail_tip = _path(D.TAIL_TIP)

    def _chest(self):
        """胸口那块奶油：只负责把参考图自带的两条前腿（还有腿缝）糊成一片，
        画在手臂之前，不会盖到手上。圆角是为了不像一块方布。"""
        p = QPainterPath()
        p.addRoundedRect(QRectF(-176.0, -306.0, 344.0, 318.0), 86.0, 86.0)
        return p

    def _cream_clip(self):
        """只给"手臂要不要画线"用的奶油区：比胸口那块上探到肩头以上，
        边界是一条干净的圆弧/直线，线头就收在奶油边上，不会卡在描图锯齿里。"""
        p = QPainterPath()
        p.addRoundedRect(QRectF(-176.0, -420.0, 344.0, 432.0), 86.0, 86.0)
        return p

    # ---------- 身体 ----------
    def k_eff(self):
        return self.k() * (1.0 + self.breath * 0.006 + self.energy * 0.004)

    def body_rot(self):
        return math.degrees(self.lean * 0.09 + self.sway * 0.06)

    def body_xf(self, pr):
        """身体这套变换。"""
        ax, ay = self.anchor()
        pr.translate(ax, ay)
        pr.scale(self.k_eff(), self.k_eff())
        pr.rotate(self.body_rot())

    def xf(self):
        """和 body_xf 完全一样的 QTransform。手臂的肩点、裁剪区都靠它对齐身体。"""
        t = QTransform()
        t.translate(*self.anchor())
        t.scale(self.k_eff(), self.k_eff())
        t.rotate(self.body_rot())
        return t

    def paint_chest(self, pr):
        """把胸口那块奶油重新画一遍（裁在身体里），用来盖住前腿根部，
        让腿看起来是从毛里长出来的，而不是两根贴上去的管子。"""
        pr.save()
        self.body_xf(pr)
        pr.setClipPath(self._body)
        # 只补台面以上那半截：台面是后画的，补到台面上会漏出两块奶油
        kk = self.k() * (1.0 + self.breath * 0.006 + self.energy * 0.004)
        ymax = (C.DECK_TOP - self.anchor()[1]) / max(1e-6, kk)
        pr.setClipRect(QRectF(-4000.0, -4000.0, 8000.0, 4000.0 + ymax))
        pr.setPen(Qt_no_pen)
        pr.setBrush(QColor(*CREAM))
        pr.drawPath(self._chest())
        pr.restore()

    def draw_body(self, pr):
        self._build()

        pr.save()
        self.body_xf(pr)

        # 1) 毛色底
        pr.setPen(Qt_no_pen)
        pr.setBrush(QColor(*FUR))
        pr.drawPath(self._body)

        # 2) 裏白 + 内耳 + 眉点 + 后脚（裁在身体里）
        pr.save()
        pr.setClipPath(self._body)
        pr.setBrush(QColor(*CREAM))
        pr.drawPath(self._cream)
        pr.drawPath(self._chest())
        for e in self._ears:
            pr.drawPath(e)
        for b in self._brows:
            pr.drawPath(b)
        for p in self._paws:
            pr.drawPath(p)
        pr.restore()

        # 3) 勾线
        pen = QPen(QColor(*OUTLINE))
        pen.setWidthF(LINE)
        pen.setJoinStyle(Qt_round_join)
        pr.setPen(pen)
        pr.setBrush(Qt_no_brush)
        pr.drawPath(self._body)

        # 4) 五官
        self._draw_face(pr)
        pr.restore()

    # ---------- 尾巴：直接用黑猫那一套骨架，只换成柴犬的毛色 ----------
    def draw_tail(self, pr, target=None, k=0.0, press=0.0):
        # 先垫一条更粗的深棕描边，再让猫那套画法把橘色盖上去：
        # 骨架/曲线/甩动全用猫的，只是多了一圈柴犬的勾线。
        u = self.u
        s, c1, c2, e, kk = self.tail_curve(target, k)

        # 尾巴根要"从身体后面"出来：把身体轮廓映射到画布坐标，再从裁剪区里减掉
        kk2 = self.k() * (1.0 + self.breath * 0.006 + self.energy * 0.004)
        t = QTransform()
        t.translate(*self.anchor())
        t.scale(kk2, kk2)
        t.rotate(math.degrees(self.lean * 0.09 + self.sway * 0.06))
        clip = QPainterPath()
        clip.addRect(QRectF(-2000.0, -2000.0, 6000.0, 6000.0))
        clip = clip.subtracted(t.map(self._body))

        pr.save()
        pr.setClipPath(clip)
        pen = QPen(QColor(*OUTLINE), (16.0 + 5.6) * u * (1.0 - 0.06 * press))
        pen.setCapStyle(Qt_round_cap)
        pen.setJoinStyle(Qt_round_join)
        pr.setPen(pen)
        pr.setBrush(Qt_no_brush)
        path = QPainterPath(QPointF(*s))
        path.cubicTo(QPointF(*c1), QPointF(*c2), QPointF(*e))
        pr.drawPath(path)
        CatRig.draw_tail(self, pr, target, k, press)
        pr.restore()

    # ---------- 脸 ----------
    def _draw_face(self, pr):
        open_k = max(0.06, min(1.35, self.eye_open))
        if self.blink > 0.94 or self.wink > 0.94:
            open_k *= 0.12

        for (cx, cy, rx, ry), (rcx, rcy, rrx, rry), (px, py, prx, pry) in zip(
                D.EYES, D.EYE_RINGS, D.PUPILS):
            # 深色眼圈（比描出来的细一点）
            pr.setPen(Qt_no_pen)
            pr.setBrush(QColor(*OUTLINE))
            pr.drawPath(_ellipse(cx, cy, rx + 5.0, ry + 4.6))
            # 荧光绿眼白
            pr.setBrush(QColor(*EYE_GREEN))
            pr.drawPath(_ellipse(cx, cy, rx, ry * open_k))
            if open_k > 0.25:
                pr.setBrush(QColor(*NOSE_C))
                pr.drawPath(_ellipse(px, py, prx, pry * open_k))
                pr.setBrush(QColor(255, 255, 255, 210))
                pr.drawPath(_ellipse(cx - rx * 0.34, cy - ry * 0.36,
                                     rx * 0.20, ry * 0.16 * open_k))

        pr.setPen(Qt_no_pen)
        pr.setBrush(QColor(*NOSE_C))
        pr.drawPath(self._nose)
        pr.drawPath(self._smile)

        if getattr(self, "glasses", False):
            self._draw_glasses(pr)

    def _draw_glasses(self, pr):
        """猫耳墨镜贴图套到柴犬脸上：按柴犬两只眼睛的眼距缩放，镜片正对眼睛。
        贴图尺寸比例照抄 CatRig._draw_glasses，只是把"眼睛位置"换成柴犬自己的。"""
        pm = self._glasses_pm()
        if pm is None or pm.isNull():
            return
        pw, ph = float(pm.width()), float(pm.height())
        cxr, cyr, dist = pw * 0.50237, ph * 0.70059, pw * 0.37727
        (x0, y0, _rx0, _ry0), (x1, y1, _rx1, _ry1) = D.EYES[0], D.EYES[1]
        ex, ey = (x0 + x1) * 0.5, (y0 + y1) * 0.5
        s = abs(x1 - x0) / dist * self.g_scale
        pr.save()
        pr.setRenderHint(QPainterHint, True)
        pr.drawPixmap(QRectF(ex - cxr * s, ey - cyr * s + DOG_G_DY,
                             pw * s, ph * s), pm, QRectF(pm.rect()))
        pr.restore()

    # ---------- 前腿：从肩到转盘的一条奶油色腿 ----------
    def _restroke_body(self, pr):
        """把身体轮廓线重描一遍（只到台面线为止），盖住手臂把线啃掉的地方。"""
        pr.save()
        pr.setWorldTransform(self.xf(), True)
        pr.setClipRect(QRectF(-4000.0, -4000.0, 8000.0, 4000.0 + BODY_CUT_Y - 12.0))
        pen = QPen(QColor(*OUTLINE))
        pen.setWidthF(LINE)
        pen.setJoinStyle(Qt_round_join)
        pr.setPen(pen)
        pr.setBrush(Qt_no_brush)
        pr.drawPath(self._body)
        pr.restore()

    def draw_arm(self, pr, sgn, target, press=0.0):
        k = self.k_eff()
        # 肩点跟着身体一起转/一起呼吸，不然身子一晃，腿根就从身体上滑开了
        sp = self.xf().map(QPointF(sgn * 100.0, -262.0))
        sx, sy = sp.x(), sp.y()
        tx, ty = (target.x(), target.y()) if hasattr(target, "x") else target

        dx, dy = tx - sx, ty - sy
        ln = max(1.0, math.hypot(dx, dy))
        ux, uy = dx / ln, dy / ln
        nx, ny = -uy, ux

        r_sh = 52.0 * k
        r_wr = 45.0 * k
        paw_rx = 62.0 * k * (1 + press * 0.06)
        paw_ry = 47.0 * k * (1 - press * 0.06)

        wx, wy = sx + ux * max(1.0, ln - 12 * k), sy + uy * max(1.0, ln - 12 * k)

        arm = QPainterPath(QPointF(sx + nx * r_sh, sy + ny * r_sh))
        arm.quadTo(QPointF((sx + wx) * 0.5 + nx * r_sh, (sy + wy) * 0.5 + ny * r_sh),
                   QPointF(wx + nx * r_wr, wy + ny * r_wr))
        arm.lineTo(QPointF(wx - nx * r_wr, wy - ny * r_wr))
        arm.quadTo(QPointF((sx + wx) * 0.5 - nx * r_sh, (sy + wy) * 0.5 - ny * r_sh),
                   QPointF(sx - nx * r_sh, sy - ny * r_sh))
        bx_, by_ = -ux * r_sh * 0.9, -uy * r_sh * 0.9
        arm.cubicTo(QPointF(sx - nx * r_sh + bx_, sy - ny * r_sh + by_),
                    QPointF(sx + nx * r_sh + bx_, sy + ny * r_sh + by_),
                    QPointF(sx + nx * r_sh, sy + ny * r_sh))
        arm.closeSubpath()

        paw = QPainterPath()
        paw.addEllipse(QPointF(tx, ty), paw_rx, paw_ry)
        paw.setFillRule(Qt.WindingFill)
        # 肩部带一团圆润的肩头，腿根不是一刀切的管口
        shoulder = _ellipse(sx, sy, r_sh * 1.18, r_sh * 1.18)
        leg = arm.united(paw).united(shoulder)

        pen = QPen(QColor(*OUTLINE))
        # 参考图里前腿的勾线比身体细一点，走到奶油边上也更容易收干净
        pen.setWidthF(max(1.6, 8.0 * k))
        pen.setJoinStyle(Qt_round_join)
        pen.setCapStyle(Qt_flat_cap)

        # 整条先铺奶油（不带线）：整条铺满，肚皮那里奶油接奶油，看不出接缝
        xfb = self.xf()
        pr.setPen(Qt_no_pen)
        pr.setBrush(QColor(*CREAM))
        pr.drawPath(leg)

        # 描边只画在"奶油以外"：奶油肚皮上不画线（腿和肚子长成一体），
        # 压在橘色侧腹上的那一段要画线（否则像从橘毛里被挖掉一块）
        cream = self._cream_clip().intersected(self._body)
        clip = QPainterPath()
        clip.addRect(QRectF(-2000.0, -2000.0, 6000.0, 6000.0))
        clip = clip.subtracted(xfb.map(cream))

        pr.save()
        pr.setClipPath(clip)
        pr.setPen(pen)
        pr.setBrush(Qt_no_brush)
        pr.drawPath(leg)
        pr.restore()

        # 注意：不要再把身体轮廓线重描一遍——重描会在腋下多出一个钩子

        toe = QPen(QColor(*OUTLINE, 200))
        toe.setWidthF(max(1.0, 4.2 * k))
        toe.setCapStyle(Qt_round_cap)
        pr.setPen(toe)
        for i in (-1.0, 0.0, 1.0):
            px = tx + i * paw_rx * 0.34
            py = ty + paw_ry * 0.04
            pr.drawLine(QPointF(px, py), QPointF(px + i * paw_rx * 0.04, py + paw_ry * 0.50))

    # ---------- 兼容接口 ----------
    def crown_point(self):
        return self._local_to_screen(0.0, -690.0)

    def _draw_whiskers(self, pr):
        pass















