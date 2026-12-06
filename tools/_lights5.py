import io
p = r'src\petwindow.py'
s = io.open(p, encoding='utf-8').read()

s = s.replace('a = (0.45 + 0.55 * self.pulse) * self.halo',
              'a = (0.26 + 0.42 * self.pulse) * self.halo')
s = s.replace('''                grad.setColorAt(0.55, QColor(212, 240, 68, 0))
                grad.setColorAt(0.78, QColor(228, 250, 126, int(165 * a)))''',
'''                grad.setColorAt(0.58, QColor(212, 240, 68, 0))
                grad.setColorAt(0.80, QColor(228, 250, 126, int(120 * a)))''')

s = s.replace('rad = max(w, h) * (1.05 + 1.15 * k)', 'rad = max(w, h) * (0.85 + 0.85 * k)')
s = s.replace('grad.setColorAt(0.0, QColor(255, 255, 230, int(170 * k)))',
              'grad.setColorAt(0.0, QColor(255, 255, 230, int(135 * k)))')
s = s.replace('grad.setColorAt(0.35, QColor(224, 250, 120, int(110 * k)))',
              'grad.setColorAt(0.35, QColor(224, 250, 120, int(78 * k)))')
io.open(p, 'w', encoding='utf-8').write(s)
print('ok')