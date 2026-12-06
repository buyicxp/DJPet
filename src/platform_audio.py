"""按平台分发音频后端。

Windows：WASAPI loopback（PyAudioWPatch）+ COM 枚举播放设备 —— 逻辑原样保留在 winaudio.py
macOS ：虚拟声卡当输入设备采集 —— 实现在 macaudio.py

其它平台一律按 Windows 走（PyAudioWPatch 装不上时 engine 会自动降级成 demo 模式）。
"""
import sys

IS_MAC = sys.platform == "darwin"
IS_WIN = sys.platform.startswith("win")

if IS_MAC:
    import macaudio as _impl
else:
    import winaudio as _impl


def backend_name():
    return "coreaudio" if IS_MAC else "wasapi"


def default_playback_name():
    """Windows：当前默认播放设备名（用来判断用户换没换设备，也用来绑 loopback）。
    macOS：返回 None —— 那边不做"跟随默认"，固定用虚拟声卡。"""
    try:
        return _impl.default_playback_name()
    except Exception:
        return None


def list_playback_devices():
    """设置面板"音源"下拉里的候选。
    Windows 是全部播放设备；macOS 是装了的虚拟声卡（没装就是空）。"""
    try:
        return _impl.list_playback_devices()
    except Exception:
        return []


def pick_capture_device(pa, want=""):
    """macOS 专用：挑采集端点（want 为空就自动挑虚拟声卡）。"""
    fn = getattr(_impl, "pick_capture_device", None)
    if fn is None:
        return None
    try:
        return fn(pa, want)
    except Exception:
        return None


def microphone(pa):
    fn = getattr(_impl, "microphone", None)
    if fn is None:
        return None
    try:
        return fn(pa)
    except Exception:
        return None


def hint():
    """设置面板里那行小字，按平台给不同说法。"""
    if IS_MAC:
        return "macOS 要抓系统声音，得先装 BlackHole（装完重开一次）"
    return "播放器单独指定了输出设备时，在这里选它"