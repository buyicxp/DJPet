import io
p = r'src\petwindow.py'
s = io.open(p, encoding='utf-8').read()

old = '''            pr.save()
            pr.translate(c)
            pr.rotate(math.degrees(self.spin) + i * 120.0)
            # 细环
            pen = QPen(QColor(212, 240, 68, 78))
            pen.setWidthF(max(1.0, r * 0.018))
            pr.setPen(pen)
            pr.setBrush(Qt.NoBrush)
            pr.drawEllipse(QPointF(0, 0), r * 0.84, r * 0.84)
            # 高亮弧
            pen2 = QPen(QColor(222, 250, 130, 165))
            pen2.setWidthF(max(1.4, r * 0.045))
            pen2.setCapStyle(Qt.RoundCap)
            pr.setPen(pen2)
            pr.drawArc(QRectF(-r * 0.84, -r * 0.84, r * 1.68, r * 1.68), 30 * 16, 54 * 16)
            # 转速标记点
            pr.setPen(Qt.NoPen)
            pr.setBrush(QColor(236, 252, 150, 190))
            pr.drawEllipse(QPointF(0, -r * 0.84), r * 0.038, r * 0.038)
            pr.restore()'''

new = '''            pr.save()
            pr.translate(c)
            pr.rotate(math.degrees(self.spin) + i * 120.0)
            rr = r * 0.68          # 标记画在唱片黑胶上，转动才看得出来
            # 细环
            pen = QPen(QColor(212, 240, 68, 70))
            pen.setWidthF(max(0.8, r * 0.014))
            pr.setPen(pen)
            pr.setBrush(Qt.NoBrush)
            pr.drawEllipse(QPointF(0, 0), rr, rr)
            # 高亮弧（像唱片边缘的反光带）
            pen2 = QPen(QColor(226, 252, 140, 175))
            pen2.setWidthF(max(1.6, r * 0.05))
            pen2.setCapStyle(Qt.RoundCap)
            pr.setPen(pen2)
            pr.drawArc(QRectF(-rr, -rr, rr * 2, rr * 2), 42 * 16, 52 * 16)
            # 半径刻度线
            pen3 = QPen(QColor(226, 252, 140, 110))
            pen3.setWidthF(max(1.2, r * 0.032))
            pen3.setCapStyle(Qt.RoundCap)
            pr.setPen(pen3)
            pr.drawLine(QPointF(0, -rr * 0.52), QPointF(0, -rr * 0.96))
            # 转速标记点
            pr.setPen(Qt.NoPen)
            pr.setBrush(QColor(240, 255, 165, 215))
            pr.drawEllipse(QPointF(0, -rr), r * 0.036, r * 0.036)
            pr.restore()'''
assert old in s
s = s.replace(old, new)

# 高潮光晕稍微加一点，让轮廓能看出来
s = s.replace('grad.setColorAt(0.80, QColor(226, 248, 120, int(130 * a)))',
              'grad.setColorAt(0.78, QColor(228, 250, 126, int(165 * a)))')
io.open(p, 'w', encoding='utf-8').write(s)
print('ok')