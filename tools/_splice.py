import io
import sys

p = r'D:\DJPet\src\catrig.py'
s = io.open(p, encoding='utf-8').read()
new = io.open(r'D:\DJPet\tools\_glasses_src.txt', encoding='utf-8').read().rstrip('\n')
if not new.startswith(' '):
    new = '    ' + new
i = s.index('    def _draw_glasses(self, pr):')
j = s.index('    def _draw_idle_legs(self, pr):')
out = s[:i] + new + '\n\n' + s[j:]
io.open(p, 'w', encoding='utf-8', newline='\n').write(out)
print('spliced ok')