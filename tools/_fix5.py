import io
p = r'D:\DJPet\src\catrig.py'
s = io.open(p, encoding='utf-8').read()
old = '''        s = (46.0 * u / 446.6) * self.g_scale      # 两边镜片中心距 = 眼距 46u
        pr.save()
        pr.setRenderHint(QPainter_SmoothPixmap())
        pr.drawPixmap(QRectF(-596.9 * s, -461.6 * s + self.g_dy * u,
                             pm.width() * s, pm.height() * s),
                      pm, QRectF(pm.rect()))'''
new = '''        pw, ph = float(pm.width()), float(pm.height())
        cx, cy, dist = pw * 0.50498, ph * 0.70387, pw * 0.37784
        s = (46.0 * u / dist) * self.g_scale       # 两边镜片中心距 = 眼距 46u
        pr.save()
        pr.setRenderHint(QPainter_SmoothPixmap())
        pr.drawPixmap(QRectF(-cx * s, -cy * s + self.g_dy * u,
                             pw * s, ph * s),
                      pm, QRectF(pm.rect()))'''
assert old in s
s = s.replace(old, new)
io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('geometry uses ratios')