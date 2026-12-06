import io
p = r'D:\DJPet\src\catrig.py'
s = io.open(p, encoding='utf-8').read()
old = '''        pr.setRenderHints(QPainter.SmoothPixmapTransform, True)'''
new = '''        pr.setRenderHint(QPainter_SmoothPixmap())'''
assert old in s
s = s.replace(old, new)
# 加一个 helper
s = s.replace('''def Qt_no_pen():''', '''def QPainter_SmoothPixmap():
    from PySide6.QtGui import QPainter
    return QPainter.RenderHint.SmoothPixmapTransform


def Qt_no_pen():''')
io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('hint fixed')