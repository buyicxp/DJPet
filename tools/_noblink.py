import io
p = r'src\petwindow.py'
s = io.open(p, encoding='utf-8').read()

# 1) 去掉单眼眨与眨眼调度
old_sel = '''        # 单眼眨（偶尔卖个萌）：安静时不太来，嗨的时候多
        if now >= self._wink_at:
            if self.mood in ("groove", "bounce", "hype") and random.random() < 0.62:
                self._wink_ph = 0.0
            self._wink_at = now + random.uniform(7.0, 16.0)

        # 眨眼：安静时慢、嗨的时候快
        if now >= self._blink_at:
            self._blink_ph = 0.0
            if self.mood in ("sleep", "chill"):
                self._blink_at = now + random.uniform(4.5, 9.5)
            else:
                self._blink_at = now + random.uniform(2.6, 6.0)

'''
assert old_sel in s
s = s.replace(old_sel, '', 1)

# 2) 去掉驱动，永远不眨眼
old_drive = '''        blink_dur = 0.40 if self.mood in ("sleep", "chill") else 0.24
        if self._blink_ph < blink_dur:
            self._blink_ph += dt
            rig.blink = math.sin(math.pi * min(1.0, self._blink_ph / blink_dur))
        else:
            rig.blink = 0.0

        if self._wink_ph < 0.34:
            self._wink_ph += dt
            rig.wink = math.sin(math.pi * min(1.0, self._wink_ph / 0.34))
        else:
            rig.wink = 0.0'''
assert old_drive in s
s = s.replace(old_drive, '''        rig.blink = 0.0
        rig.wink = 0.0''', 1)

io.open(p, 'w', encoding='utf-8').write(s)
print('ok')