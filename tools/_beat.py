import time, subprocess, sys
from PIL import ImageGrab, Image
p = subprocess.Popen(["powershell","-c","$a=New-Object System.Media.SoundPlayer 'C:\\Windows\\Media\\Alarm03.wav'; for($i=0;$i -lt 8;$i++){$a.PlaySync()}"])
shots = []
for i in range(6):
    time.sleep(0.45)
    im = ImageGrab.grab()
    w, h = im.size
    box = (w-700, h-460, w-20, h-40)
    shots.append(im.crop(box))
p.kill()
W = shots[0].width
canvas = ImageGrab.grab().crop((0,0,W,shots[0].height*len(shots)))
out = Image.new("RGB", (W, shots[0].height*len(shots)))
for i, s in enumerate(shots):
    out.paste(s.convert("RGB"), (0, i*s.height))
out.save(r"D:\DJPet\assets\_beat.png")
print("saved", out.size)
