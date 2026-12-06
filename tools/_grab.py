import ctypes, subprocess, sys
from ctypes import wintypes
from PIL import ImageGrab
u32 = ctypes.WinDLL("user32")
h = int(subprocess.run(["powershell","-NoProfile","-Command","(Get-Process DJPet).MainWindowHandle"],capture_output=True,text=True).stdout.strip().splitlines()[-1])
r = wintypes.RECT(); u32.GetWindowRect(h, ctypes.byref(r))
ImageGrab.grab(bbox=(r.left,r.top,r.right,r.bottom)).save(r"D:\DJPet\tools\_out\%s.png" % sys.argv[1])
