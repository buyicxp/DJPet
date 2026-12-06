import io
p = r'src\petwindow.py'
s = io.open(p, encoding='utf-8').read()
old = '''        elif kind == "bass":
            # 低音换音：尾巴跟着走
            self._tail_strike(self._pick(C.TAIL_TARGETS, info.get("pc", -1), "T"))'''
new = '''        elif kind == "bass":
            # 低音换音：尾巴跟着走（尾巴正忙就不抢）
            if not self.tail["target"]:
                self._tail_strike(self._pick(C.TAIL_TARGETS, info.get("pc", -1), "T"))'''
assert old in s
s = s.replace(old, new, 1)
io.open(p, 'w', encoding='utf-8').write(s)
print('ok')