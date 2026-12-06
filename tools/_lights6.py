import io
p = r'src\petwindow.py'
s = io.open(p, encoding='utf-8').read()

start = s.index("            rr = r * 0.68")
end = s.index("            pr.restore()", start)
old = s[start:end]
new = '''            rr = r * 0.93          # 主标记画在转盘外圈的银环上，爪子挡不住
            # 外圈参考环
            pen = QPen(QColor(212, 240, 68, 55))
            pen.setWidthF(max(0.8, r * 0.012))
            pr.setPen(pen)
            pr.setBrush(Qt.NoBrush)
            pr.drawEllipse(QPointF(0, 0), rr, rr)
            # 旋转光弧
            pen2 = QPen(QColor(228, 252, 138, 200))
            pen2.setWidthF(max(1.8, r * 0.055))
            pen2.setCapStyle(Qt.RoundCap)
            pr.setPen(pen2)
            pr.drawArc(QRectF(-rr, -rr, rr * 2, rr * 2), 40 * 16, 58 * 16)
            # 副弧（内侧，增加转速感）
            pen3 = QPen(QColor(228, 252, 138, 90))
            pen3.setWidthF(max(1.2, r * 0.032))
            pen3.setCapStyle(Qt.RoundCap)
            pr.setPen(pen3)
            pr.drawArc(QRectF(-rr * 0.66, -rr * 0.66, rr * 1.32, rr * 1.32), 215 * 16, 44 * 16)
            # 转速标记点
            pr.setPen(Qt.NoPen)
            pr.setBrush(QColor(244, 255, 180, 225))
            pr.drawEllipse(QPointF(0, -rr), r * 0.032, r * 0.032)
'''
s = s[:start] + new + s[end:]
io.open(p, 'w', encoding='utf-8').write(s)
print('ok')