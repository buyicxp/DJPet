import io
p = r'D:\DJPet\src\catrig.py'
s = io.open(p, encoding='utf-8').read()

old = '''            lg = QLinearGradient(QPointF(-10.0 * U, -11.0 * U), QPointF(11.0 * U, 11.0 * U))
            lg.setColorAt(0.00, QColor(255, 238, 210, 24))
            lg.setColorAt(0.42, QColor(250, 166, 88, 42))
            lg.setColorAt(1.00, QColor(196, 62, 14, 66))'''
new = '''            lg = QRadialGradient(QPointF(2.0 * U, 0.0), 17.0 * U)
            lg.setColorAt(0.00, QColor(255, 226, 176, 10))
            lg.setColorAt(0.55, QColor(250, 170, 92, 30))
            lg.setColorAt(1.00, QColor(206, 82, 24, 92))'''
assert old in s
s = s.replace(old, new)
io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('radial tint ok')