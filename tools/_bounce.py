import io
p = r'src\petwindow.py'
s = io.open(p, encoding='utf-8').read()
s = s.replace('"bounce": (1.04, 0.95, 0.00, 0.24),',
              '"bounce": (0.92, 1.02, 0.00, 0.22),')
s = s.replace('self._arc_cool = now + 0.85', 'self._arc_cool = now + (0.55 if self.mood == "bounce" else 0.85)')
io.open(p, 'w', encoding='utf-8').write(s)
print('ok')