import io
p = r'src\dogrig.py'
s = io.open(p, encoding='utf-8').read()

old = '''        mask = QPainterPath()
        mask.addEllipse(QPointF(-10.0 * u, 22.2 * u), 12.4 * u, 9.6 * u)
        mask = mask.united(_ellipse(10.0 * u, 22.2 * u, 12.4 * u, 9.6 * u))
        mask = mask.united(_ellipse(0.0, 27.0 * u, 13.4 * u, 8.4 * u))
        mask = mask.united(_ellipse(-23.0 * u, 25.4 * u, 8.6 * u, 6.4 * u))
        mask = mask.united(_ellipse(23.0 * u, 25.4 * u, 8.6 * u, 6.4 * u))'''
new = '''        mask = QPainterPath()
        mask.addEllipse(QPointF(-9.6 * u, 22.0 * u), 11.8 * u, 9.2 * u)
        mask = mask.united(_ellipse(9.6 * u, 22.0 * u, 11.8 * u, 9.2 * u))
        mask = mask.united(_ellipse(0.0, 26.8 * u, 12.8 * u, 8.0 * u))
        mask = mask.united(_ellipse(-19.5 * u, 26.4 * u, 8.0 * u, 6.6 * u))
        mask = mask.united(_ellipse(19.5 * u, 26.4 * u, 8.0 * u, 6.6 * u))'''
assert old in s
s = s.replace(old, new)

io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('patched')