import io

# ---------- config: 转盘几何 ----------
p = r'src\config.py'
s = io.open(p, encoding='utf-8').read()
s = s.replace("JOG_L = (0.235, 0.318)\nJOG_R = (0.762, 0.318)",
              "JOG_L = (0.2346, 0.3534)\nJOG_R = (0.7725, 0.3577)\n"
              "JOG_RAD = 0.09455           # 唱片面半径（相对台面宽）\n"
              "JOG_SQUASH = 0.659          # 俯视透视的纵向压缩比\n"
              "JOG_IMG = {\"L\": os.path.join(ASSETS, \"jog_l.png\"),\n"
              "           \"R\": os.path.join(ASSETS, \"jog_r.png\")}")
io.open(p, 'w', encoding='utf-8').write(s)

# ---------- petwindow ----------
p = r'src\petwindow.py'
s = io.open(p, encoding='utf-8').read()

s = s.replace("        self.deck = QPixmap(C.TABLE_IMG)",
              "        self.deck = QPixmap(C.TABLE_IMG)\n"
              "        self.jog = {k: QPixmap(v) for k, v in C.JOG_IMG.items()}")

start = s.index("    def _draw_platters(self, pr):")
end = s.index("    def _draw_flash(self, pr, name, k):")
new = '''    def _draw_platters(self, pr):
        """真正的唱片面在转：把盘面像素按自身平面旋转，再按透视压扁"""
        a = C.JOG_RAD * C.TABLE_W
        sq = C.JOG_SQUASH
        for i, name in enumerate(("JOGL", "JOGR")):
            c = pad_pos(name)
            px = self.jog["L" if name == "JOGL" else "R"]
            if self.halo > 0.03:
                aa = (0.26 + 0.42 * self.pulse) * self.halo
                grad = QRadialGradient(c, a * 1.45)
                grad.setColorAt(0.00, QColor(212, 240, 68, 0))
                grad.setColorAt(0.62, QColor(212, 240, 68, 0))
                grad.setColorAt(0.84, QColor(228, 250, 126, int(120 * aa)))
                grad.setColorAt(1.00, QColor(212, 240, 68, 0))
                pr.setPen(Qt.NoPen)
                pr.setBrush(QBrush(grad))
                pr.drawEllipse(c, a * 1.45, a * 1.45)

            pr.save()
            pr.translate(c)
            pr.scale(1.0, sq)
            pr.rotate(math.degrees(self.spin) * (1.0 if name == "JOGL" else 1.0))
            pr.scale(1.0, 1.0 / sq)
            pr.drawPixmap(QRectF(-a, -a, 2 * a, 2 * a), px,
                          QRectF(0, 0, px.width(), px.height()))
            pr.restore()

'''
s = s[:start] + new + s[end:]
io.open(p, 'w', encoding='utf-8').write(s)
print('ok')