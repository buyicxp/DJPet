import io
p = r'D:\DJPet\src\catrig.py'
s = io.open(p, encoding='utf-8').read()
old = '''from PySide6.QtGui import (QBrush, QColor, QLinearGradient, QPainterPath, QPen,
                           QRadialGradient, QTransform)'''
new = '''from PySide6.QtGui import (QBrush, QColor, QLinearGradient, QPainterPath, QPen,
                           QPixmap, QRadialGradient, QTransform)'''
assert old in s
s = s.replace(old, new)
io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('QPixmap imported')