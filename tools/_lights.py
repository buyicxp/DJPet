import io
p = r'src\petwindow.py'
s = io.open(p, encoding='utf-8').read()

# 1) 导入
s = s.replace(
    "from PySide6.QtGui import QColor, QFont, QIcon, QPainter, QPainterPath, QPixmap",
    "from PySide6.QtGui import (QBrush, QColor, QFont, QIcon, QPainter, QPainterPath,\n"
    "                           QPen, QPixmap, QRadialGradient)")

# 2) 状态
s = s.replace('''        self.melody_pc = -1''',
'''        self.melody_pc = -1
        self.flash = {}        # 键名 -> 余辉 0..1
        self.spin = 0.0        # 转盘角度（弧度）
        self.halo = 0.0        # 高潮光晕强度
        self.pulse = 0.0       # 重拍脉冲''')

# 3) 击打时不必额外处理，靠 press 上升沿触发闪光（下面 tick 里做）
s = s.replace('''        self.update()

    # ---------- 绘制 ----------''',
'''        # ---------- 灯光 ----------
        for k in list(self.flash.keys()):
            self.flash[k] -= dt * 3.6
            if self.flash[k] <= 0.01:
                del self.flash[k]

        playing = self.level > 0.06
        if playing:
            rpm = 1.1 + self.energy * 2.4          # 转/秒
        else:
            rpm = 0.0
        self.spin = (self.spin + rpm * 2.0 * math.pi * dt) % (2.0 * math.pi)

        want_halo = 1.0 if self.mood in ("hype", "drop") else 0.0
        self.halo += (want_halo - self.halo) * min(1.0, dt * 2.2)
        self.pulse = max(0.0, self.pulse - dt * 3.2)

        # 手按下 / 尾巴压到键的那一帧点火
        for side in ("L", "R"):
            h = self.hands[side]
            if h.get("press") and h["target"]:
                if not h.get("_lit"):
                    h["_lit"] = True
                    self.flash[h["target"]] = 1.0
                    self.pulse = 1.0
            else:
                h["_lit"] = False
        tl = self.tail
        if tl["target"] and tl["k"] > 0.88:
            if not tl.get("_lit"):
                tl["_lit"] = True
                self.flash[tl["target"]] = 1.0
                self.pulse = 1.0
        elif not tl["target"]:
            tl["_lit"] = False

        self.update()

    # ---------- 绘制 ----------''')

# 4) 绘制：转盘旋转 + 光晕 + 按键闪光
s = s.replace('''        pr.drawPixmap(QRectF(0, C.DECK_TOP, C.TABLE_W, C.TABLE_H), self.deck, QRectF(self.deck.rect()))
        # 3) 按下的键发亮''',
'''        pr.drawPixmap(QRectF(0, C.DECK_TOP, C.TABLE_W, C.TABLE_H), self.deck, QRectF(self.deck.rect()))
        # 2.5) 转盘旋转 + 高潮光晕
        self._draw_platters(pr)
        # 3) 按下的键发亮''')

s = s.replace('''        # 4) 尾巴（压在台面上）''',
'''        # 3.5) 击打余辉
        for name, k in list(self.flash.items()):
            self._draw_flash(pr, name, k)
        # 4) 尾巴（压在台面上）''')

# 5) 新方法
s = s.replace('''    def _glow(self, pr, name, k):''',
'''    def _draw_platters(self, pr):
        """转盘：跟着音乐转，高潮时打出呼吸光"""
        r = 0.145 * C.TABLE_W
        for i, name in enumerate(("JOGL", "JOGR")):
            c = pad_pos(name)
            if self.halo > 0.03:
                a = (0.35 + 0.55 * self.pulse) * self.halo
                grad = QRadialGradient(c, r * 1.45)
                grad.setColorAt(0.0, QColor(212, 240, 68, int(120 * a)))
                grad.setColorAt(0.45, QColor(180, 240, 120, int(60 * a)))
                grad.setColorAt(1.0, QColor(212, 240, 68, 0))
                pr.setPen(Qt.NoPen)
                pr.setBrush(QBrush(grad))
                pr.drawEllipse(c, r * 1.45, r * 1.45)

            pr.save()
            pr.translate(c)
            pr.rotate(math.degrees(self.spin) + i * 120.0)
            # 细环
            pen = QPen(QColor(212, 240, 68, 46))
            pen.setWidthF(max(1.0, r * 0.018))
            pr.setPen(pen)
            pr.setBrush(Qt.NoBrush)
            pr.drawEllipse(QPointF(0, 0), r * 0.84, r * 0.84)
            # 高亮弧
            pen2 = QPen(QColor(214, 245, 120, 120))
            pen2.setWidthF(max(1.4, r * 0.045))
            pen2.setCapStyle(Qt.RoundCap)
            pr.setPen(pen2)
            pr.drawArc(QRectF(-r * 0.84, -r * 0.84, r * 1.68, r * 1.68), 30 * 16, 54 * 16)
            # 转速标记点
            pr.setPen(Qt.NoPen)
            pr.setBrush(QColor(236, 252, 150, 190))
            pr.drawEllipse(QPointF(0, -r * 0.84), r * 0.038, r * 0.038)
            pr.restore()

    def _draw_flash(self, pr, name, k):
        if name.startswith("JOG"):
            return
        p = pad_pos(name)
        w = C.PAD_SIZE[0] * C.TABLE_W
        h = C.PAD_SIZE[1] * C.TABLE_H
        rad = max(w, h) * (0.72 + 0.6 * k)
        grad = QRadialGradient(p, rad)
        grad.setColorAt(0.0, QColor(255, 255, 225, int(150 * k)))
        grad.setColorAt(0.45, QColor(212, 240, 68, int(85 * k)))
        grad.setColorAt(1.0, QColor(212, 240, 68, 0))
        pr.setPen(Qt.NoPen)
        pr.setBrush(QBrush(grad))
        pr.drawEllipse(p, rad, rad)
        pr.setBrush(QColor(255, 255, 240, int(215 * k)))
        pr.drawRoundedRect(QRectF(p.x() - w / 2, p.y() - h / 2, w, h), 3, 3)

    def _glow(self, pr, name, k):''')

io.open(p, 'w', encoding='utf-8').write(s)
print('ok')