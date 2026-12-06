import io

p = r'D:\DJPet\src\catrig.py'
s = io.open(p, encoding='utf-8').read()

# ---------- 1) _draw_eyes：取消缩眼，改为整只眼睛被镜片开口裁切 ----------
old = '''        if self.glasses:          # 戴上墨镜后眼睛收小，整颗都藏在镜片后面
            rx *= 0.76
            ry *= 0.78
'''
new = '''        _clip_saved = False
        if self.glasses:          # 半透明镜片：眼睛照常画，只用镜片开口裁一下边
            _lens0 = self._lens_shape()
            _clip = QPainterPath()
            for _sg in (-1.0, 1.0):
                _tr = QTransform()
                _tr.translate(_sg * 23.0 * u, -1.0 * u)
                _tr.scale(_sg, 1.0)
                _clip = _clip.united(_tr.map(_lens0))
            pr.save()
            pr.setClipPath(_clip)
            _clip_saved = True
'''
assert old in s
s = s.replace(old, new)

# 循环结束后恢复裁切（_draw_eyes 末尾）
old_tail = '''            pr.restore()

    def _draw_glasses(self, pr):'''
new_tail = '''            pr.restore()

        if _clip_saved:
            pr.restore()

    def _lens_shape(self):
        """镜片形状（单侧，以眼睛中心为原点），供墨镜与眼睛裁切共用"""
        u = self.u
        lens = QPainterPath(QPointF(-9.4 * u, 4.6 * u))
        lens.quadTo(QPointF(-11.4 * u, -2.0 * u), QPointF(-7.4 * u, -7.6 * u))
        lens.quadTo(QPointF(-3.0 * u, -10.8 * u), QPointF(5.2 * u, -10.2 * u))
        lens.quadTo(QPointF(11.6 * u, -9.8 * u), QPointF(16.6 * u, -5.4 * u))
        lens.quadTo(QPointF(13.0 * u, 1.6 * u), QPointF(6.2 * u, 6.0 * u))
        lens.quadTo(QPointF(0.0 * u, 10.2 * u), QPointF(-9.4 * u, 4.6 * u))
        lens.closeSubpath()
        return lens

    def _draw_glasses(self, pr):'''
assert old_tail in s
s = s.replace(old_tail, new_tail)

# ---------- 2) _draw_glasses 内部：镜片改为复用 _lens_shape ----------
old_lens = '''        # ---- 猫眼镜片（上外角挑高） ----
        lens = QPainterPath(QPointF(-9.4 * U, 4.6 * U))
        lens.quadTo(QPointF(-11.4 * U, -2.0 * U), QPointF(-7.4 * U, -7.6 * U))
        lens.quadTo(QPointF(-3.0 * U, -10.8 * U), QPointF(5.2 * U, -10.2 * U))
        lens.quadTo(QPointF(11.6 * U, -9.8 * U), QPointF(16.6 * U, -5.4 * U))
        lens.quadTo(QPointF(13.0 * U, 1.6 * U), QPointF(6.2 * U, 6.0 * U))
        lens.quadTo(QPointF(0.0 * U, 10.2 * U), QPointF(-9.4 * U, 4.6 * U))
        lens.closeSubpath()
'''
assert old_lens in s
s = s.replace(old_lens, '''        # ---- 猫眼镜片（上外角挑高） ----
        lens = self._lens_shape()
''')

# ---------- 3) 镜片改为半透明琥珀 ----------
old_paint = '''            # 2) 镜片
            pr.save()
            pr.setClipPath(lens)
            lg = QLinearGradient(QPointF(-10.0 * U, -11.0 * U), QPointF(11.0 * U, 11.0 * U))
            lg.setColorAt(0.00, QColor(255, 232, 198, 250))
            lg.setColorAt(0.32, QColor(252, 182, 116, 248))
            lg.setColorAt(1.00, QColor(208, 78, 22, 246))
            pr.setBrush(QBrush(lg))
            pr.drawPath(lens)
            pr.setBrush(QColor(255, 255, 255, 96))
            pr.save()
            pr.rotate(-30.0)
            pr.drawEllipse(QPointF(-2.4 * U, -5.0 * U), 6.6 * U, 2.0 * U)
            pr.restore()
            pr.setBrush(QColor(255, 246, 232, 34))
            pr.drawEllipse(QPointF(4.4 * U, 4.6 * U), 7.0 * U, 3.4 * U)
            pr.restore()
'''
new_paint = '''            # 2) 镜片：半透明琥珀，透出里面的荧光绿眼睛
            pr.save()
            pr.setClipPath(lens)
            lg = QLinearGradient(QPointF(-10.0 * U, -11.0 * U), QPointF(11.0 * U, 11.0 * U))
            lg.setColorAt(0.00, QColor(255, 234, 202, 72))
            lg.setColorAt(0.38, QColor(250, 176, 104, 96))
            lg.setColorAt(1.00, QColor(206, 76, 22, 118))
            pr.setBrush(QBrush(lg))
            pr.drawPath(lens)
            # 镜面反光：两道斜高光
            pr.setBrush(QColor(255, 255, 255, 105))
            pr.save()
            pr.rotate(-30.0)
            pr.drawEllipse(QPointF(-2.4 * U, -5.0 * U), 6.6 * U, 2.0 * U)
            pr.restore()
            pr.setBrush(QColor(255, 250, 240, 34))
            pr.drawEllipse(QPointF(4.6 * U, 4.8 * U), 7.0 * U, 3.2 * U)
            pr.restore()
'''
assert old_paint in s
s = s.replace(old_paint, new_paint)

io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('semi-transparent lens ok')