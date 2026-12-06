import io
p = r'D:\DJPet\src\catrig.py'
s = io.open(p, encoding='utf-8').read()
old = '''            pupil_rx = max(1.6 * u, pupil_rx)
            pupil_ry = max(2.0 * u, pupil_ry)
'''
new = '''            pupil_rx = max(1.6 * u, pupil_rx)
            pupil_ry = max(2.0 * u, pupil_ry)
            if self.glasses:      # 瞳孔跟着缩，整只眼才落在镜片里
                pupil_rx *= 0.74
                pupil_ry *= 0.78
'''
assert old in s
s = s.replace(old, new)
io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('pupil scaled')