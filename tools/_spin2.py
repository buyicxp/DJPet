import io
p = r'src\petwindow.py'
s = io.open(p, encoding='utf-8').read()

old = '''            pr.save()
            pr.translate(c)
            pr.scale(1.0, sq)
            pr.rotate(math.degrees(self.spin))
            pr.drawPixmap(QRectF(-a, -a, 2 * a, 2 * a), px,
                          QRectF(0, 0, px.width(), px.height()))
            pr.restore()'''
new = '''            # 1) 盘面本身在转
            pr.save()
            pr.translate(c)
            pr.scale(1.0, sq)
            pr.rotate(math.degrees(self.spin))
            pr.drawPixmap(QRectF(-a, -a, 2 * a, 2 * a), px,
                          QRectF(0, 0, px.width(), px.height()))
            pr.restore()

            # 2) 场景顶光固定在盘上（盘转但光不转）
            pr.save()
            pr.translate(c)
            disc = QPainterPath()
            disc.addEllipse(QPointF(0, 0), a * 0.995, a * 0.995 * sq)
            pr.setClipPath(disc)
            grad2 = QRadialGradient(QPointF(-a * 0.20, -a * 0.75 * sq), a * 1.55)
            grad2.setColorAt(0.00, QColor(255, 255, 255, 30))
            grad2.setColorAt(0.55, QColor(255, 255, 255, 12))
            grad2.setColorAt(1.00, QColor(255, 255, 255, 0))
            pr.fillPath(disc, QBrush(grad2))
            pr.restore()'''
assert old in s
s = s.replace(old, new)
io.open(p, 'w', encoding='utf-8').write(s)
print('ok')