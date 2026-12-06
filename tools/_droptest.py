import subprocess, time, os, sys
import numpy as np
from PIL import ImageGrab, Image

subprocess.run(['powershell', '-NoProfile', '-Command',
                "Get-Process DJPet -ErrorAction SilentlyContinue | Stop-Process -Force"], shell=True)
time.sleep(1.5)
os.environ['DJPET_FORCE_MOOD'] = 'drop'
subprocess.run(['powershell', '-NoProfile', '-Command',
                "$env:DJPET_FORCE_MOOD='drop'; Start-Process 'D:\\DJPet\\dist\\DJPet\\DJPet.exe'"], shell=True)
time.sleep(9)

rect = subprocess.run(['powershell', '-NoProfile', '-Command',
    "$p=Get-Process DJPet; $h=$p.MainWindowHandle; "
    "Add-Type -Namespace W -Name U -MemberDefinition '[DllImport(\"user32.dll\")] public static extern bool GetWindowRect(System.IntPtr h, out RECT r); public struct RECT {public int Left, Top, Right, Bottom;}'; "
    "$r=New-Object W.U+RECT; [void][W.U]::GetWindowRect($h,[ref]$r); "
    "Write-Output \"$($r.Left),$($r.Top),$($r.Right),$($r.Bottom)\""],
    capture_output=True, text=True, shell=True).stdout.strip()
x0, y0, x1, y1 = [int(v) for v in rect.split(',')]
print('rect', x0, y0, x1, y1)

play = subprocess.Popen(['powershell', '-NoProfile', '-Command',
    "$a=New-Object System.Media.SoundPlayer 'D:\\DJPet\\assets\\_beat2.wav'; $a.PlaySync()"])
time.sleep(3.0)
frames = []
for i in range(14):
    frames.append(ImageGrab.grab(bbox=(x0, y0, x1, y1), all_screens=True))
    time.sleep(0.1)
play.wait(timeout=25)

best = []
for i, f in enumerate(frames):
    a = np.asarray(f.convert('RGB')).astype(np.float32)
    best.append((float((a[..., 1] - a[..., 2]).clip(0).sum()), i))
best.sort(reverse=True)
print('top', best[:4])
for j, i in enumerate([best[0][1], best[1][1]]):
    frames[i].save(r"D:\DJPet\assets\_droplive%d.png" % j)
print('ok')