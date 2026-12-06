import io
p = r'D:\DJPet\tools\_glasses_prep.py'
s = io.open(p, encoding='utf-8').read()

s = s.replace('obj = ndimage.binary_erosion(obj, iterations=5)     # 切掉外面那圈过曝白边',
              'obj = ndimage.binary_erosion(obj, iterations=3)     # 只切掉最外面的抗锯齿毛边')

old = '''base = a * 0.62                                      # 整体压暗，变成黑漆
sheen = (70.0 + 86.0 * lum_n)[..., None]             # 边缘反光 70~156
rgb = base * (1 - rim[..., None]) + sheen * rim[..., None]
rgb = np.clip(rgb, 0, 215)                           # 兜底，别出现死白'''
new = '''# 保留原图的漆面明暗，但把过曝的白边压成灰（不再出现死白/白锯齿）
rgb = a * 0.80
knee = 152.0
rgb = np.where(rgb > knee, knee + (rgb - knee) * 0.18, rgb)
rgb = np.clip(rgb, 0, knee + 8)'''
assert old in s
s = s.replace(old, new)
io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('tone compression')