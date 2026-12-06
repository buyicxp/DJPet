import io, re
p = r'src\dogrig.py'
s = io.open(p, encoding='utf-8').read()

# 类属性化，方便出第二套配色（黑柴）
s = s.replace('''class ShibaRig(CatRig):
    FUR = SHIBA_FUR''', '''class ShibaRig(CatRig):
    FUR = SHIBA_FUR
    FUR_DARK_C = SHIBA_FUR_DARK
    CREAM_C = SHIBA_CREAM
    NOSE_C = SHIBA_NOSE
    MOUTH_C = SHIBA_MOUTH''')

body_start = s.index('    def _draw_ears(self, pr):')
head, body = s[:body_start], s[body_start:]
for a, b in (('SHIBA_CREAM', 'self.CREAM_C'), ('SHIBA_NOSE', 'self.NOSE_C'),
             ('SHIBA_MOUTH', 'self.MOUTH_C'), ('SHIBA_FUR_DARK', 'self.FUR_DARK_C'),
             ('SHIBA_FUR', 'self.FUR')):
    body = body.replace('QColor(*' + a + ')', 'QColor(*' + b + ')')
s = head + body

io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('SHIBA_ refs left in body:', len(re.findall(r'SHIBA_', body)))