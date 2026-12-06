import io
p = r'src\petwindow.py'
s = io.open(p, encoding='utf-8').read()
anchor = '        FACE = {'
ins = ('        forced = os.environ.get("DJPET_FORCE_MOOD")\n'
       '        if forced in ("sleep", "chill", "groove", "bounce", "hype", "drop"):\n'
       '            self.mood = forced\n'
       '\n')
if 'DJPET_FORCE_MOOD' not in s:
    assert anchor in s
    s = s.replace(anchor, ins + anchor, 1)
    io.open(p, 'w', encoding='utf-8').write(s)
print('ok')