import io
p = r'src\catrig.py'
s = io.open(p, encoding='utf-8').read()
start = s.index("    def _draw_eyes(self, pr):")
end = s.index("    def _draw_idle_legs(self, pr):")
new = '''    def _draw_eyes(self, pr):
        """drawEyes() 骨架 + 表情：眯眼笑 / 半眯（盖眼皮）/ 瞪大 / 眨眼"""
        u = self.u
        rx = 14.8 * u
        eye_open = self.eye_open
        ry = 13.4 * u * (1.0 if eye_open <= 1.0 else 1.0 + (eye_open - 1.0) * 0.95)

        for ex in (-23.0 * u, 23.0 * u):
            pr.save()
            pr.translate(ex, 0)

            # 眯眼笑：直接画一道向上的荧光绿弧
            if self.eye_arc > 0.5:
                pen = QPen(QColor(*EYE_LIME))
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
                pen = QPen(QColor(*EYE_LIME))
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
            pr.setPen(Qt_no_pen())
            pr.setBrush(QColor(*EYE_LIME))
            pr.drawEllipse(QPointF(0, 0), rx, ry)

            # 竖瞳
            pupil_rx = min(rx - 2.4 * u, (6.2 + self.energy * 1.4) * self.pupil * u)
            pupil_ry = min(ry - 1.4 * u, (8.8 + self.energy * 0.8) * self.pupil * u)
            pupil_rx = max(1.6 * u, pupil_rx)
            pupil_ry = max(2.0 * u, pupil_ry)
            max_tx = max(1.4 * u, rx - pupil_rx - 1.0 * u)
            max_ty = max(1.2 * u, ry - pupil_ry - 0.6 * u)
            px = max(-max_tx, min(max_tx, self.gaze[0] * max_tx))
            py = max(-max_ty, min(max_ty, self.gaze[1] * max_ty))
            pr.setBrush(QColor(*PUPIL))
            pr.drawEllipse(QPointF(px, py), pupil_rx, pupil_ry)

            # 眼皮：从上方盖下来（半眯 / 眨眼），把眼睛按成一条上平下圆的弧
            lid_cover = max((1.0 - eye_open) * 1.35, 0.0) + self.blink * 1.0
            if lid_cover > 0.02:
                cover_h = lid_cover * 2.0 * ry
                pr.setBrush(QColor(*CAT_BLACK))
                pr.drawRect(QRectF(-rx - 3.0 * u, -ry - 3.0 * u, 2.0 * rx + 6.0 * u, cover_h))
            pr.restore()

'''
s = s[:start] + new + s[end:]
if "from PySide6.QtCore import QRectF" not in s and "QRectF" not in s.split("class CatRig")[0]:
    s = s.replace("from PySide6.QtCore import ", "from PySide6.QtCore import QRectF, ", 1)
io.open(p, 'w', encoding='utf-8').write(s)
print("ok")