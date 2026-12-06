import ctypes
import subprocess
from ctypes import wintypes

from PIL import ImageGrab

u32 = ctypes.WinDLL("user32")
EnumWindows = u32.EnumWindows
EnumWindowsProc = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
GetWindowTextW = u32.GetWindowTextW
GetWindowTextLengthW = u32.GetWindowTextLengthW
IsWindowVisible = u32.IsWindowVisible
GetWindowRect = u32.GetWindowRect
GetWindowThreadProcessId = u32.GetWindowThreadProcessId

pids = {int(line) for line in subprocess.run(
    ["powershell", "-NoProfile", "-Command", "(Get-Process DJPet).Id"],
    capture_output=True, text=True).stdout.split()}


def cb(hwnd, _):
    pid = wintypes.DWORD()
    GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    if pid.value not in pids:
        return True
    n = GetWindowTextLengthW(hwnd)
    buf = ctypes.create_unicode_buffer(n + 1)
    GetWindowTextW(hwnd, buf, n + 1)
    r = wintypes.RECT()
    GetWindowRect(hwnd, ctypes.byref(r))
    print("hwnd=%s visible=%s title=%r rect=(%d,%d,%d,%d)"
          % (hwnd, bool(IsWindowVisible(hwnd)), buf.value, r.left, r.top, r.right, r.bottom))
    return True


EnumWindows(EnumWindowsProc(cb), 0)

img = ImageGrab.grab()
img.save(r"D:\DJPet\tools\_out\desk_now.png")
print("desktop", img.size)