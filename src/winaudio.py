"""读 Windows 当前"默认播放设备"的名字。

为什么要自己走 COM：PortAudio / PyAudio 在进程内只初始化一次音频子系统，
设备列表和"默认设备"会被缓存住，运行中换了扬声器/耳机它也还是老样子。
所以判断"用户换没换设备"必须绕开它，直接问系统。
"""
import ctypes
import uuid
from ctypes import (POINTER, Structure, byref, c_int, c_ubyte, c_ulong, c_ushort,
                    c_void_p)

ole32 = ctypes.WinDLL("ole32")


class GUID(Structure):
    _fields_ = [("d1", c_ulong), ("d2", c_ushort), ("d3", c_ushort), ("d4", c_ubyte * 8)]


class PROPERTYKEY(Structure):
    _fields_ = [("fmtid", GUID), ("pid", c_ulong)]


class PROPVARIANT(Structure):
    _fields_ = [("vt", c_ushort), ("w1", c_ushort), ("w2", c_ushort), ("w3", c_ushort),
                ("p", c_void_p)]


def _guid(s):
    g = GUID()
    ctypes.memmove(byref(g), uuid.UUID(s).bytes_le, 16)
    return g


CLSID_MMDeviceEnumerator = _guid("BCDE0395-E52F-467C-8E3D-C4579291692E")
IID_IMMDeviceEnumerator = _guid("A95664D2-9614-4F35-A746-DE8DB63617E6")
PKEY_FriendlyName = PROPERTYKEY(_guid("a45c254e-df1c-4efd-8020-67d146a850e0"), 14)


def _fn(ptr, index, restype, *argtypes):
    vtbl = ctypes.cast(ptr, POINTER(POINTER(c_void_p)))[0]
    return ctypes.WINFUNCTYPE(restype, c_void_p, *argtypes)(vtbl[index])


def _release(ptr):
    try:
        _fn(ptr, 2, c_ulong)(ptr)
    except Exception:
        pass


def default_playback_name():
    """默认播放设备的友好名，例如 '扬声器 (Realtek High Definition Audio)'；失败返回 None。"""
    inited = False
    try:
        ole32.CoInitializeEx(None, 2)      # 每个线程都要初始化一次
        inited = True
    except Exception:
        pass
    p_enum = c_void_p()
    p_dev = c_void_p()
    p_ps = c_void_p()
    try:
        hr = ole32.CoCreateInstance(byref(CLSID_MMDeviceEnumerator), None, 1,
                                    byref(IID_IMMDeviceEnumerator), byref(p_enum))
        if hr != 0 or not p_enum:
            return None
        # IMMDeviceEnumerator::GetDefaultAudioEndpoint(eRender=0, eMultimedia=1)
        hr = _fn(p_enum, 4, c_int, c_int, c_int, POINTER(c_void_p))(
            p_enum, 0, 1, byref(p_dev))
        if hr != 0 or not p_dev:
            return None
        # IMMDevice::OpenPropertyStore(STGM_READ=0)
        hr = _fn(p_dev, 4, c_int, c_int, POINTER(c_void_p))(p_dev, 0, byref(p_ps))
        if hr != 0 or not p_ps:
            return None
        pv = PROPVARIANT()
        # IPropertyStore::GetValue
        hr = _fn(p_ps, 5, c_int, POINTER(PROPERTYKEY), POINTER(PROPVARIANT))(
            p_ps, byref(PKEY_FriendlyName), byref(pv))
        if hr != 0 or not pv.p:
            return None
        try:
            return ctypes.wstring_at(pv.p)
        finally:
            try:
                ole32.PropVariantClear(byref(pv))
            except Exception:
                pass
    except Exception:
        return None
    finally:
        for p in (p_ps, p_dev, p_enum):
            if p:
                _release(p)
        if inited:
            try:
                ole32.CoUninitialize()
            except Exception:
                pass


def _prop_name(p_dev):
    """IMMDevice -> 友好名（失败返回 None）"""
    p_ps = c_void_p()
    try:
        hr = _fn(p_dev, 4, c_int, c_int, POINTER(c_void_p))(p_dev, 0, byref(p_ps))
        if hr != 0 or not p_ps:
            return None
        pv = PROPVARIANT()
        hr = _fn(p_ps, 5, c_int, POINTER(PROPERTYKEY), POINTER(PROPVARIANT))(
            p_ps, byref(PKEY_FriendlyName), byref(pv))
        if hr != 0 or not pv.p:
            return None
        try:
            return ctypes.wstring_at(pv.p)
        finally:
            try:
                ole32.PropVariantClear(byref(pv))
            except Exception:
                pass
    finally:
        if p_ps:
            _release(p_ps)


def list_playback_devices():
    """所有"已启用"的播放设备友好名（按系统枚举顺序，去重）。失败返回 []。"""
    inited = False
    try:
        ole32.CoInitializeEx(None, 2)
        inited = True
    except Exception:
        pass
    p_enum = c_void_p()
    p_coll = c_void_p()
    out = []
    try:
        hr = ole32.CoCreateInstance(byref(CLSID_MMDeviceEnumerator), None, 1,
                                    byref(IID_IMMDeviceEnumerator), byref(p_enum))
        if hr != 0 or not p_enum:
            return []
        # IMMDeviceEnumerator::EnumAudioEndpoints(eRender=0, DEVICE_STATE_ACTIVE=1, &coll)
        hr = _fn(p_enum, 3, c_int, c_int, c_ulong, POINTER(c_void_p))(
            p_enum, 0, 1, byref(p_coll))
        if hr != 0 or not p_coll:
            return []
        n = ctypes.c_uint()
        hr = _fn(p_coll, 3, c_int, POINTER(ctypes.c_uint))(p_coll, byref(n))
        if hr != 0:
            return []
        for i in range(int(n.value)):
            p_dev = c_void_p()
            hr = _fn(p_coll, 4, c_int, ctypes.c_uint, POINTER(c_void_p))(p_coll, i, byref(p_dev))
            if hr != 0 or not p_dev:
                continue
            try:
                nm = _prop_name(p_dev)
                if nm and nm not in out:
                    out.append(nm)
            finally:
                _release(p_dev)
        return out
    except Exception:
        return []
    finally:
        for p in (p_coll, p_enum):
            if p:
                _release(p)
        if inited:
            try:
                ole32.CoUninitialize()
            except Exception:
                pass


if __name__ == "__main__":
    print(default_playback_name())
    for _i, _n in enumerate(list_playback_devices()):
        print("  [%d] %s" % (_i, _n))