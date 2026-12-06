import ctypes, ctypes.wintypes as w, sys
u = ctypes.windll.user32
found = []
def cb(h, l):
    if not u.IsWindowVisible(h): return True
    n = u.GetWindowTextLengthW(h)
    if n:
        b = ctypes.create_unicode_buffer(n+1); u.GetWindowTextW(h, b, n+1)
        cls = ctypes.create_unicode_buffer(256); u.GetClassNameW(h, cls, 256)
        if "DJPet" in b.value or "DJPet" in cls.value:
            r = w.RECT(); u.GetWindowRect(h, ctypes.byref(r))
            found.append((b.value, cls.value, r.left, r.top, r.right, r.bottom))
    return True
u.EnumWindows(ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)(cb), 0)
print(found)
