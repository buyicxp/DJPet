import io
p = r'D:\DJPet\src\catrig.py'
s = io.open(p, encoding='utf-8').read()
if '\ndef _lens_shape(self):' in s:
    s = s.replace('\ndef _lens_shape(self):', '\n    def _lens_shape(self):')
io.open(p, 'w', encoding='utf-8', newline='\n').write(s)

p2 = r'D:\DJPet\src\config.py'
c = io.open(p2, encoding='utf-8').read()
if 'GLASSES_IMG' not in c:
    c = c.replace('PADS_JSON = os.path.join(ASSETS, "pads.json")',
                  'PADS_JSON = os.path.join(ASSETS, "pads.json")\nGLASSES_IMG = os.path.join(ASSETS, "glasses.png")')
    io.open(p2, 'w', encoding='utf-8', newline='\n').write(c)
print('fixed')