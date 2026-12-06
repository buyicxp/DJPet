import io
p = r'src\petwindow.py'
s = io.open(p, encoding='utf-8').read()
if 'FORCE_MOOD' not in s:
    old = "        if mood != self.mood:"
    new = ("        forced = os.environ.get(\"DJPET_FORCE_MOOD\")\n"
           "        if forced in (\"chill\", \"groove\", \"hype\", \"drop\"):\n"
           "            mood = forced\n"
           "        if mood != self.mood:")
    assert old in s
    s = s.replace(old, new, 1)
    io.open(p, 'w', encoding='utf-8').write(s)
print('ok')