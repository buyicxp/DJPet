import ctypes, ctypes.wintypes as w
from PIL import Image
h = 11996342
r = w.RECT(); ctypes.windll.user32.GetWindowRect(h, ctypes.byref(r))
print(r.left, r.top, r.right, r.bottom)
im = Image.open("assets/_shot.png")
x0, y0, x1, y1 = r.left, r.top, r.right, r.bottom
crop = im.crop((x0, y0, x1, y1))
crop.save("assets/_win.png")
crop.resize((crop.width*2, crop.height*2), Image.LANCZOS).save("assets/_win2x.png")
print(crop.size)
