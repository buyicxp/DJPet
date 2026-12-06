import io
p = "src/catrig.py"
s = io.open(p, encoding="utf-8").read()

# 1) 增加表情参数字段
s = s.replace("""        self.ear_l = 0.0
        self.ear_r = 0.0
        self.happy = 0.0""",
"""        self.ear_l = 0.0
        self.ear_r = 0.0
        self.happy = 0.0
        # --- 表情 ---
        self.eye_open = 1.0     # 睁眼程度（<1=半眯，>1=瞪大）
        self.eye_arc = 0.0      # 0..1 眯眼笑（画成向上的弧，不画眼球）
        self.pupil = 1.0        # 瞳孔缩放
        self.ear_droop = 0.0    # 耳朵耷拉（chill）
        self.ear_perk = 0.0     # 耳朵前竖（嗨）""")

# 2) 耳朵：加耷拉 / 前竖
s = s.replace("""            pr.translate(sgn * 33.0, -28.0)
            pr.rotate(math.degrees(sgn * (0.08 + tw * 0.10)))""",
"""            pr.translate(sgn * 33.0, -28.0 + self.ear_droop * 7.0)
            pr.rotate(math.degrees(sgn * (0.08 + tw * 0.10 + self.ear_droop * 0.16 - self.ear_perk * 0.14)))""")

# 3) 眼睛：重写
old_start = s.index("    def _draw_eyes(self, pr):")
old_end = s.index("    def _draw_idle_legs(self, pr):")
new_eyes = '''    def _draw_eyes(self, pr):
        """drawEyes() 的骨架 + 表情：半眯 / 瞪大 / 眯眼笑 / 眨眼"""
        u = self.u
        rx = 14.8 * u
        base_ry = 13.4 * u * self.eye_open
        blink = self.blink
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

            open_ry = max(1.2 * u, base_ry * (1.0 - blink))

            # 睁不开（很困/半眯到一条缝）：画一道懒懒的横线
            if open_ry < 4.0 * u:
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

            pr.setPen(Qt_no_pen())
            pr.setBrush(QColor(*EYE_LIME))
            pr.drawEllipse(QPointF(0, 0), rx, open_ry)

            # 竖瞳：随表情膨胀 / 收缩
            pupil_rx = min(rx - 2.4 * u, (6.2 + self.energy * 1.4) * self.pupil * u)
            pupil_ry = min(open_ry - 1.4 * u, (8.8 + self.energy * 0.8) * self.pupil * u)
            pupil_rx = max(1.6 * u, pupil_rx)
            pupil_ry = max(2.0 * u, pupil_ry)
            max_tx = max(1.4 * u, rx - pupil_rx - 1.0 * u)
            max_ty = max(1.2 * u, open_ry - pupil_ry - 0.6 * u)
            px = max(-max_tx, min(max_tx, self.gaze[0] * max_tx))
            py = max(-max_ty, min(max_ty, self.gaze[1] * max_ty))

            pr.setBrush(QColor(*PUPIL))
            pr.drawEllipse(QPointF(px, py), pupil_rx, pupil_ry)
            pr.restore()

'''
s = s[:old_start] + new_eyes + s[old_end:]
io.open(p, "w", encoding="utf-8").write(s)
print("ok")
