$ErrorActionPreference = 'Stop'
Set-Location D:\DJPet
foreach ($m in @('sleep','chill','groove','bounce','hype','drop')) {
    Get-Process DJPet -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
    Start-Sleep -Seconds 3
    $env:DJPET_FORCE_MOOD = $m
    Start-Process dist\DJPet\DJPet.exe
    Start-Sleep -Seconds 8
    python tools\_shot.py | Out-Null
    python -c "import subprocess,ctypes;from ctypes import wintypes;hwnd=int(subprocess.check_output(['powershell','-NoProfile','-Command','(Get-Process DJPet).MainWindowHandle']).decode().strip());r=wintypes.RECT();ctypes.windll.user32.GetWindowRect(hwnd,ctypes.byref(r));from PIL import Image;im=Image.open(r'assets\_shot.png');im.crop((r.left,r.top,r.right,r.bottom)).save(rf'assets\_w_$m.png');print('$m',r.right-r.left,r.bottom-r.top)"
    Get-Process DJPet -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
}
Remove-Item Env:\DJPET_FORCE_MOOD -ErrorAction SilentlyContinue

