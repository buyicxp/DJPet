import ctypes, subprocess, time, sys
from PIL import ImageGrab, Image

# 1) 启动桌宠
subprocess.run(['powershell', '-NoProfile', '-Command',
                "Get-Process DJPet -ErrorAction SilentlyContinue | Stop-Process -Force"], shell=True)
time.sleep(1.5)
subprocess.run(['powershell', '-NoProfile', '-Command',
                "Start-Process 'D:\\DJPet\\dist\\DJPet\\DJPet.exe'"], shell=True)
time.sleep(9)

rect = subprocess.run(['powershell', '-NoProfile', '-Command',
    "$p=Get-Process DJPet; $h=$p.MainWindowHandle; "
    "Add-Type -Namespace W -Name U -MemberDefinition '[DllImport(\"user32.dll\")] public static extern bool GetWindowRect(System.IntPtr h, out RECT r); public struct RECT {public int Left, Top, Right, Bottom;}'; "
    "$r=New-Object W.U+RECT; [void][W.U]::GetWindowRect($h,[ref]$r); "
    "Write-Output \"$($r.Left),$($r.Top),$($r.Right),$($r.Bottom)\""],
    capture_output=True, text=True, shell=True).stdout.strip()
x0, y0, x1, y1 = [int(v) for v in rect.split(',')]
print('rect', x0, y0, x1, y1)

# 2) 播放合成节拍（走扬声器 -> WASAPI loopback 能被桌宠听到）
play = subprocess.Popen(['powershell', '-NoProfile', '-Command',
    "$a=New-Object System.Media.SoundPlayer 'D:\\DJPet\\assets\\_beat2.wav'; $a.PlaySync()"])

time.sleep(2.5)
frames = []
for i in range(16):
    frames.append(ImageGrab.grab(bbox=(x0, y0, x1, y1), all_screens=True))
    time.sleep(0.11)

play.wait(timeout=20)

# 3) 挑最亮的一帧（余辉最强）
import numpy as np
best = []
for i, f in enumerate(frames):
    a = np.asarray(f.convert('RGB')).astype(np.float32)
    key = float((a[..., 1] - a[..., 2]).clip(0).sum())   # 绿色增量
    best.append((key, i))
best.sort(reverse=True)
print('top frames', best[:4])

idx = [best[0][1], best[1][1], best[2][1]]
for j, i in enumerate(idx):
    frames[i].save(r"D:\DJPet\assets\_live%d.png" % j)

# 4) 三帧拼成一张
w, h = frames[0].size
canvas = Image.new('RGB', (w * 3 + 16, h), (60, 64, 68))
for j, i in enumerate(idx):
    canvas.paste(frames[i].convert('RGB'), (j * (w + 8), 0))
canvas = canvas.resize((int(canvas.width * 1.6), int(canvas.height * 1.6)), Image.LANCZOS)
canvas.save(r"D:\DJPet\assets\_live3.png")
print('saved', canvas.size)