import io
p = r'D:\DJPet\src\catrig.py'
s = io.open(p, encoding='utf-8').read()

pairs = [
    ('''        fg.setColorAt(0.00, QColor(112, 109, 128))
        fg.setColorAt(0.26, QColor(66, 63, 78))
        fg.setColorAt(0.66, QColor(48, 45, 57))
        fg.setColorAt(0.88, QColor(74, 70, 86))
        fg.setColorAt(1.00, QColor(104, 100, 118))''',
     '''        fg.setColorAt(0.00, QColor(94, 91, 108))
        fg.setColorAt(0.26, QColor(46, 43, 55))
        fg.setColorAt(0.66, QColor(32, 30, 38))
        fg.setColorAt(0.88, QColor(58, 55, 68))
        fg.setColorAt(1.00, QColor(88, 84, 100))'''),
    ('''            pen = QPen(QColor(96, 93, 110, 245))
            pen.setWidthF(2.2 * U)''',
     '''            pen = QPen(QColor(70, 67, 82, 250))
            pen.setWidthF(2.0 * U)'''),
]
for a, b in pairs:
    assert a in s, a[:40]
    s = s.replace(a, b)
io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('toned down')