import io
p = r'src\petwindow.py'
s = io.open(p, encoding='utf-8').read()

old = '''            if self.halo > 0.03:
                a = (0.35 + 0.55 * self.pulse) * self.halo
                grad = QRadialGradient(c, r * 1.45)
                grad.setColorAt(0.0, QColor(212, 240, 68, int(120 * a)))
                grad.setColorAt(0.45, QColor(180, 240, 120, int(60 * a)))
                grad.setColorAt(1.0, QColor(212, 240, 68, 0))
                pr.setPen(Qt.NoPen)
                pr.setBrush(QBrush(grad))
                pr.drawEllipse(c, r * 1.45, r * 1.45)'''
new = '''            if self.halo > 0.03:
                a = (0.45 + 0.55 * self.pulse) * self.halo
                grad = QRadialGradient(c, r * 1.20)
                grad.setColorAt(0.00, QColor(212, 240, 68, 0))
                grad.setColorAt(0.55, QColor(212, 240, 68, 0))
                grad.setColorAt(0.80, QColor(226, 248, 120, int(130 * a)))
                grad.setColorAt(1.00, QColor(212, 240, 68, 0))
                pr.setPen(Qt.NoPen)
                pr.setBrush(QBrush(grad))
                pr.drawEllipse(c, r * 1.20, r * 1.20)'''
assert old in s
s = s.replace(old, new)

s = s.replace('pen = QPen(QColor(212, 240, 68, 46))', 'pen = QPen(QColor(212, 240, 68, 78))')
s = s.replace('pen2 = QPen(QColor(214, 245, 120, 120))', 'pen2 = QPen(QColor(222, 250, 130, 165))')
s = s.replace('self.flash[tl["target"]] = 1.0', 'self.flash[tl["target"]] = 1.0')

old2 = '''        rad = max(w, h) * (0.72 + 0.6 * k)
        grad = QRadialGradient(p, rad)
        grad.setColorAt(0.0, QColor(255, 255, 225, int(150 * k)))
        grad.setColorAt(0.45, QColor(212, 240, 68, int(85 * k)))
        grad.setColorAt(1.0, QColor(212, 240, 68, 0))'''
new2 = '''        rad = max(w, h) * (1.05 + 1.15 * k)
        grad = QRadialGradient(p, rad)
        grad.setColorAt(0.0, QColor(255, 255, 230, int(170 * k)))
        grad.setColorAt(0.35, QColor(224, 250, 120, int(110 * k)))
        grad.setColorAt(1.0, QColor(212, 240, 68, 0))'''
assert old2 in s
s = s.replace(old2, new2)
s = s.replace('pr.setBrush(QColor(255, 255, 240, int(215 * k)))', 'pr.setBrush(QColor(255, 255, 245, int(235 * k)))')
io.open(p, 'w', encoding='utf-8').write(s)
print('ok')