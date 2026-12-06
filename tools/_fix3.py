import io
p = r'D:\DJPet\src\catrig.py'
s = io.open(p, encoding='utf-8').read()
old = '''        self.glasses = True     # 猫耳墨镜'''
new = '''        self.glasses = True     # 猫耳墨镜
        self.g_scale = 1.0      # 墨镜贴图缩放微调
        self.g_dy = 0.0         # 墨镜上下微调（单位 u）'''
assert old in s
s = s.replace(old, new)
s = s.replace('''        pr.drawPixmap(QRectF(-596.9 * s, -461.6 * s, pm.width() * s, pm.height() * s),''',
              '''        pr.drawPixmap(QRectF(-596.9 * s, -461.6 * s + self.g_dy * u,
                             pm.width() * s, pm.height() * s),''')
io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('attrs added')