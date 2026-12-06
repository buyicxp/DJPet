import io

p = r'D:\DJPet\src\catrig.py'
s = io.open(p, encoding='utf-8').read()
new = io.open(r'D:\DJPet\tools\_glasses_draw.txt', encoding='utf-8').read().rstrip('\n')
i = s.index('    def _lens_shape(self):')
j = s.index('    def _draw_idle_legs(self, pr):')
s = s[:i] + new + '\n\n' + s[j:]

# 眼睛：不再缩得太小，恢复接近原尺寸（由镜片椭圆裁边）
s = s.replace('rx *= 0.74          # 收一点，别让镜片边缘把眼圈切掉', 'rx *= 0.92          # 略收，正好落在镜片里')
s = s.replace('ry *= 0.76', 'ry *= 0.92')
s = s.replace('''            if self.glasses:      # 瞳孔跟着缩，整只眼才落在镜片里
                pupil_rx *= 0.74
                pupil_ry *= 0.78''', '''            if self.glasses:      # 瞳孔跟着缩，整只眼才落在镜片里
                pupil_rx *= 0.92
                pupil_ry *= 0.94''')

io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('glasses -> pixmap')