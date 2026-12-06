import ctypes, io, time
from ctypes import wintypes
from PIL import ImageGrab
import subprocess, json

out = subprocess.run(['powershell', '-NoProfile', '-Command',
    "$p=Get-Process DJPet; $h=$p.MainWindowHandle; "
    "Add-Type -Namespace W -Name U -MemberDefinition '[DllImport(\"user32.dll\")] public static extern bool GetWindowRect(System.IntPtr h, out RECT r); public struct RECT {public int Left, Top, Right, Bottom;}'; "
    "$r=New-Object W.U+RECT; [void][W.U]::GetWindowRect($h,[ref]$r); "
    "Write-Output \"$($r.Left),$($r.Top),$($r.Right),$($r.Bottom)\""],
    capture_output=True, text=True, shell=True).stdout.strip()
x0, y0, x1, y1 = [int(v) for v in out.split(',')]
print('rect', x0, y0, x1, y1)

n = 10
for i in range(n):
    im = ImageGrab.grab(bbox=(x0, y0, x1, y1), all_screens=True)
    im.save('assets\\_b%d.png' % i)
    time.sleep(0.09)
print('done', im.size)