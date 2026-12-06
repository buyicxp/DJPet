import io

# ---------- 1) catrig: 支持单眼眨眼（wink） ----------
p = r'src\catrig.py'
s = io.open(p, encoding='utf-8').read()
if "self.wink" not in s:
    s = s.replace("        self.ear_perk = 0.0     # 耳朵前竖（嗨）",
                  "        self.ear_perk = 0.0     # 耳朵前竖（嗨）\n"
                  "        self.wink = 0.0         # 单眼眨眼（0..1，作用在右眼）")
    s = s.replace("        for ex in (-23.0 * u, 23.0 * u):",
                  "        for _i, ex in enumerate((-23.0 * u, 23.0 * u)):")
    s = s.replace("            lid_cover = max((1.0 - eye_open) * 1.35, 0.0) + self.blink * 1.0",
                  "            lid_cover = max((1.0 - eye_open) * 1.35, 0.0) + self.blink * 1.0\n"
                  "            if _i == 1:\n"
                  "                lid_cover += self.wink * 1.1")
    io.open(p, 'w', encoding='utf-8').write(s)

# ---------- 2) petwindow: 情绪状态机重写 ----------
p = r'src\petwindow.py'
s = io.open(p, encoding='utf-8').read()

# 2a) 初始化字段
s = s.replace("""        self._blink_at = time.time() + 3.0
        self._blink_ph = 9.9""",
"""        self._blink_at = time.time() + 3.0
        self._blink_ph = 9.9
        self._drop_cool = 0.0
        self._arc_cool = 0.0
        self._arc_until = 0.0
        self._wink_at = time.time() + 8.0
        self._wink_ph = 9.9
        self.mood_tilt = 0.0""")

start = s.index("        # ---------- 情绪判定 ----------")
end = s.index("        # 眨眼：随机间隔")
new = '''        # ---------- 情绪判定 ----------
        # 声音突然变响 -> 一小段"爆发"表情（有冷却，不会来回抽）
        if lvl - self._last_lvl > 0.15 and lvl > 0.34 and now > self._drop_cool:
            self.drop_until = now + 2.4
            self._drop_cool = now + 7.0
        self._last_lvl = lvl

        if lvl > 0.05:
            self._quiet_since = now
        quiet = now - self._quiet_since

        self._beat_times = [t for t in self._beat_times if now - t < 2.0]
        density = len(self._beat_times) / 2.0          # 每秒瞬态数
        beat_age = (now - self._beat_times[-1]) if self._beat_times else 9.0

        # 想要的情绪（进/出用不同阈值，避免在边界上抖）
        if quiet > 22.0:
            want = "sleep"
        elif quiet > 5.0:
            want = "chill"
        elif self.energy > 0.60 and density > 1.5:
            want = "hype"
        elif self.energy > 0.44 and density > 1.0:
            want = "bounce"
        elif self.energy < 0.26:
            want = "chill"
        else:
            want = "groove"
        if now < self.drop_until:
            want = "drop"

        # 换脸限速：普通情绪至少停 3.2 秒；爆发可以抢，但 7 秒才允许一次
        hold = 1.2 if want == "drop" else 3.2
        if want != self.mood and (now - self.mood_t) > hold:
            self.mood = want
            self.mood_t = now

        FACE = {
            "sleep":  (0.08, 1.25, 0.90, 0.00),   # 睁眼 瞳孔 耷拉 前竖
            "chill":  (0.55, 1.20, 0.55, 0.00),
            "groove": (1.00, 1.00, 0.10, 0.00),
            "bounce": (1.04, 0.95, 0.00, 0.24),
            "hype":   (1.12, 0.82, 0.00, 0.50),
            "drop":   (1.24, 0.62, 0.00, 0.72),
        }
        t_open, t_pupil, t_droop, t_perk = FACE[self.mood]

        # 眯眼笑：踩重拍闪一下（有冷却，不会一直闪）
        if self.mood in ("bounce", "hype", "drop") and beat_age < 0.19 and now > self._arc_cool:
            self._arc_until = now + 0.24
            self._arc_cool = now + 0.85
        t_arc = 1.0 if now < self._arc_until else 0.0

        # 慢慢过渡，别抽搐
        k = min(1.0, dt * 2.4)
        self.eye_open += (t_open - self.eye_open) * k
        self.pupil += (t_pupil - self.pupil) * k
        self.ear_droop += (t_droop - self.ear_droop) * min(1.0, dt * 1.8)
        self.ear_perk += (t_perk - self.ear_perk) * min(1.0, dt * 1.8)
        self.eye_arc += (t_arc - self.eye_arc) * min(1.0, dt * (14.0 if t_arc else 6.0))

        TILT = {"sleep": 0.06, "chill": 0.032, "groove": 0.0,
                "bounce": 0.0, "hype": -0.012, "drop": -0.022}
        self.mood_tilt += (TILT[self.mood] - self.mood_tilt) * min(1.0, dt * 1.6)

        # 单眼眨（偶尔卖个萌）：安静时不太来，嗨的时候多
        if now >= self._wink_at:
            if self.mood in ("groove", "bounce", "hype") and random.random() < 0.62:
                self._wink_ph = 0.0
            self._wink_at = now + random.uniform(7.0, 16.0)

'''
s = s[:start] + new + s[end:]

# 2b) 眨眼节奏 + tick 里的 wink / mood_tilt
s = s.replace("""        # 眨眼：随机间隔
        if now >= self._blink_at:
            self._blink_ph = 0.0
            self._blink_at = now + random.uniform(2.4, 6.2)""",
"""        # 眨眼：安静时慢、嗨的时候快
        if now >= self._blink_at:
            self._blink_ph = 0.0
            if self.mood in ("sleep", "chill"):
                self._blink_at = now + random.uniform(4.5, 9.5)
            else:
                self._blink_at = now + random.uniform(2.6, 6.0)""")

s = s.replace("""        rig.tilt = -self.lean * 0.05 + math.sin(self.sway_ph * 2 * math.pi) * 0.02 * self.energy

        if self._blink_ph < 0.22:
            self._blink_ph += dt
            rig.blink = math.sin(math.pi * min(1.0, self._blink_ph / 0.22))
        else:
            rig.blink = 0.0""",
"""        rig.tilt = (-self.lean * 0.05
                    + math.sin(self.sway_ph * 2 * math.pi) * 0.02 * self.energy
                    + self.mood_tilt)

        blink_dur = 0.40 if self.mood in ("sleep", "chill") else 0.24
        if self._blink_ph < blink_dur:
            self._blink_ph += dt
            rig.blink = math.sin(math.pi * min(1.0, self._blink_ph / blink_dur))
        else:
            rig.blink = 0.0

        if self._wink_ph < 0.34:
            self._wink_ph += dt
            rig.wink = math.sin(math.pi * min(1.0, self._wink_ph / 0.34))
        else:
            rig.wink = 0.0""")

io.open(p, 'w', encoding='utf-8').write(s)
print("patched")