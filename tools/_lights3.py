import io
p = r'src\petwindow.py'
s = io.open(p, encoding='utf-8').read()

old = '''        # 3.5) 击打余辉
        for name, k in list(self.flash.items()):
            self._draw_flash(pr, name, k)
        # 4) 尾巴（压在台面上）'''
new = '''        # 4) 尾巴（压在台面上）'''
assert old in s
s = s.replace(old, new)

old2 = '''            rig.draw_arm(pr, sgn, pos, press)

        pr.end()'''
new2 = '''            rig.draw_arm(pr, sgn, pos, press)

        # 6) 击打余辉（压在爪子上，像灯从键里透出来）
        for name, k in list(self.flash.items()):
            self._draw_flash(pr, name, k)

        pr.end()'''
assert old2 in s
s = s.replace(old2, new2)

# 余辉里加一层很淡的白芯，避免整块糊成一片
old3 = '''        pr.setBrush(QColor(255, 255, 245, int(235 * k)))
        pr.drawRoundedRect(QRectF(p.x() - w / 2, p.y() - h / 2, w, h), 3, 3)'''
new3 = '''        pr.setBrush(QColor(255, 255, 245, int(235 * k)))
        pr.drawRoundedRect(QRectF(p.x() - w / 2, p.y() - h / 2, w, h), 3, 3)
        # 细亮边
        pen = QPen(QColor(255, 255, 255, int(200 * k)))
        pen.setWidthF(1.0)
        pr.setPen(pen)
        pr.setBrush(Qt.NoBrush)
        pr.drawRoundedRect(QRectF(p.x() - w / 2, p.y() - h / 2, w, h), 3, 3)'''
assert old3 in s
s = s.replace(old3, new3)
io.open(p, 'w', encoding='utf-8').write(s)
print('ok')