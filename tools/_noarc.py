import io
p = r'src\petwindow.py'
s = io.open(p, encoding='utf-8').read()

old = '''        FACE = {
            "sleep":  (0.08, 1.25, 0.90, 0.00),   # 睁眼 瞳孔 耷拉 前竖
            "chill":  (0.55, 1.20, 0.55, 0.00),
            "groove": (1.00, 1.00, 0.10, 0.00),
            "bounce": (0.92, 1.02, 0.00, 0.22),
            "hype":   (1.12, 0.82, 0.00, 0.50),
            "drop":   (1.24, 0.62, 0.00, 0.72),
        }
        t_open, t_pupil, t_droop, t_perk = FACE[self.mood]

        # 眯眼笑：踩重拍闪一下（有冷却，不会一直闪）
        if self.mood in ("bounce", "hype", "drop") and beat_age < 0.19 and now > self._arc_cool:
            self._arc_until = now + 0.24
            self._arc_cool = now + (0.55 if self.mood == "bounce" else 0.85)
        t_arc = 1.0 if now < self._arc_until else 0.0
'''
new = '''        # 眼睛永远圆睁，只靠瞳孔大小 / 耳朵角度 / 歪头区分情绪
        FACE = {
            "sleep":  (1.00, 1.30, 0.95, 0.00),   # 睁眼 瞳孔 耷拉 前竖
            "chill":  (1.02, 1.15, 0.50, 0.00),
            "groove": (1.02, 1.00, 0.10, 0.00),
            "bounce": (1.06, 0.94, 0.00, 0.22),
            "hype":   (1.14, 0.82, 0.00, 0.50),
            "drop":   (1.26, 0.62, 0.00, 0.72),
        }
        t_open, t_pupil, t_droop, t_perk = FACE[self.mood]
        t_arc = 0.0
'''
assert old in s
s = s.replace(old, new, 1)

# 歪头角度：打盹更明显
s = s.replace('TILT = {"sleep": 0.06, "chill": 0.032,',
              'TILT = {"sleep": 0.085, "chill": 0.032,')
io.open(p, 'w', encoding='utf-8').write(s)
print('ok')