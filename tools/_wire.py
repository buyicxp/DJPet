import io
p = r'src\audio_engine.py'
s = io.open(p, encoding='utf-8').read()
s = s.replace('"snare": (0.55, 0.17, 0.010),', '"snare": (0.65, 0.15, 0.012),')
io.open(p, 'w', encoding='utf-8').write(s)

p = r'src\petwindow.py'
s = io.open(p, encoding='utf-8').read()

# 1) 初始化：旋律音级 / 上次按键
s = s.replace('''        self.mood = "groove"''',
'''        self.melody_pc = -1
        self._last_pick = {"L": None, "R": None, "T": None}
        self.mood = "groove"''')

# 2) 事件循环改成 (kind, info)
s = s.replace('''        for ev in self.audio.drain():
            self._on_event(ev)
            self._beat_times.append(now)''',
'''        for kind, info in self.audio.drain():
            self._on_event(kind, info)
            self._beat_times.append(now)''')

# 3) 事件分发：鼓->手，低音->尾巴，音高->决定按哪个键
old = '''    def _on_event(self, name):
        if name == "kick":
            self._strike("L", random.choice(C.LEFT_TARGETS))
        elif name == "snare":
            self._strike("R", random.choice(C.RIGHT_TARGETS))
        elif name == "hat":
            self._tail_strike(random.choice(C.TAIL_TARGETS))'''
new = '''    def _pick(self, targets, pc, lane):
        """按音级选键：同一个音永远落在同一个键上，听起来才像在演奏"""
        if pc is None or pc < 0:
            key = random.choice(targets)
        else:
            i = min(len(targets) - 1, int(pc * len(targets) / 12.0))
            key = targets[i]
            if key == self._last_pick.get(lane):
                key = targets[(i + 1) % len(targets)]
        self._last_pick[lane] = key
        return key

    def _on_event(self, kind, info=None):
        info = info or {}
        if kind == "kick":
            self._strike("L", self._pick(C.LEFT_TARGETS, self.melody_pc, "L"))
        elif kind == "snare":
            self._strike("R", self._pick(C.RIGHT_TARGETS, self.melody_pc, "R"))
        elif kind == "hat":
            self._tail_strike(self._pick(C.TAIL_TARGETS, self.melody_pc, "T"))
        elif kind == "bass":
            # 低音换音：尾巴跟着走
            self._tail_strike(self._pick(C.TAIL_TARGETS, info.get("pc", -1), "T"))
        elif kind == "note":
            self.melody_pc = int(info.get("pc", self.melody_pc))
        elif kind == "chord":
            # 和弦变：整只猫歪一下
            pc = int(info.get("pc", 6))
            self.lean_t = (pc - 6) * 0.018'''
assert old in s
s = s.replace(old, new, 1)

# 4) 摆动速度跟真实 BPM
old2 = '''        beat_hz = 1.9 + self.energy * 2.2'''
new2 = '''        bpm = self.audio.tempo() if hasattr(self.audio, "tempo") else 0.0
        if bpm and 55.0 < bpm < 190.0:
            beat_hz = min(8.0, max(0.8, bpm / 60.0)) * (0.9 + self.energy * 0.5)
        else:
            beat_hz = 1.9 + self.energy * 2.2'''
assert old2 in s
s = s.replace(old2, new2, 1)

io.open(p, 'w', encoding='utf-8').write(s)
print('ok')