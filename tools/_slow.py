import io
p = r'src\petwindow.py'
s = io.open(p, encoding='utf-8').read()

old = '''        # 换脸限速：普通情绪至少停 3.2 秒；爆发可以抢，但 7 秒才允许一次
        hold = 1.2 if want == "drop" else 3.2
        if want != self.mood and (now - self.mood_t) > hold:
            self.mood = want
            self.mood_t = now
'''
new = '''        # 换脸限速：新情绪要"持续想要"一会儿才换，且一张脸至少待 8 秒
        if want != self.mood:
            if want != self._want_prev:
                self._want_since = now
                self._want_prev = want
            need = {"drop": 0.05, "hype": 1.4, "bounce": 2.4,
                    "groove": 2.8, "chill": 3.2, "sleep": 4.5}[want]
            min_age = 1.0 if want == "drop" else 8.0
            if now - self._want_since >= need and now - self.mood_t >= min_age:
                self.mood = want
                self.mood_t = now
        else:
            self._want_prev = want
'''
assert old in s
s = s.replace(old, new, 1)

s = s.replace('''        self._drop_cool = 0.0''',
'''        self._drop_cool = 0.0
        self._want_since = time.time()
        self._want_prev = "groove"''')

io.open(p, 'w', encoding='utf-8').write(s)
print("ok")