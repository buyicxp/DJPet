"""macOS 音频后端：靠虚拟声卡（BlackHole 等）把系统声音当成"输入设备"采集。

macOS 没有 WASAPI loopback 那种系统级回环，普通程序抓不到别的 App 正在放什么。
通行的做法是让用户装一个虚拟声卡（BlackHole / Soundflower / Loopback），
系统声音的输出同时被它"接收"，我们再从它的输入端点录音。

所以这里的"可用音源"= 名字里带虚拟声卡关键字的输入设备，没装就返回空。
"""
import re

try:
    import pyaudio
except Exception:      # 没装也不该让程序起不来
    pyaudio = None

# 常见虚拟声卡的设备名关键字（小写）
VIRTUAL_KEYS = (
    "blackhole",
    "soundflower",
    "existential audio",
    "loopback audio",
    "vb-cable",
    "virtual audio",
    "virtual device",
)

# BlackHole 常见变体：BlackHole 2ch / 16ch / 64ch，取通道最少的那台当默认
_CH_RE = re.compile(r"blackhole\s*(\d+)\s*ch")


def is_virtual(name):
    n = (name or "").strip().lower()
    if not n:
        return False
    return any(k in n for k in VIRTUAL_KEYS)


def _new_pa():
    if pyaudio is None:
        return None
    try:
        return pyaudio.PyAudio()
    except Exception:
        return None


def _iter_inputs(pa):
    out = []
    try:
        n = pa.get_device_count()
    except Exception:
        return out
    for i in range(n):
        try:
            d = pa.get_device_info_by_index(i)
        except Exception:
            continue
        try:
            ch = int(d.get("maxInputChannels", 0) or 0)
        except Exception:
            ch = 0
        if ch > 0:
            out.append(d)
    return out


def list_playback_devices():
    """可采集的"音源"列表：装了几个虚拟声卡就有几项。没有就返回 []。"""
    pa = _new_pa()
    if pa is None:
        return []
    try:
        names = []
        for d in _iter_inputs(pa):
            nm = str(d.get("name", "")).strip()
            if is_virtual(nm) and nm not in names:
                names.append(nm)
        return names
    finally:
        try:
            pa.terminate()
        except Exception:
            pass


def default_playback_name():
    """macOS 上不做"跟随系统默认"：默认输出是扬声器，抓不到。
    统一交给 pick_capture_device 去挑虚拟声卡，这里返回 None。"""
    return None


def pick_capture_device(pa, want=""):
    """挑一个采集端点。want 为空=自动（优先通道最少的虚拟声卡）。挑不到返回 None。"""
    devs = _iter_inputs(pa)
    w = (want or "").strip().lower()
    if w:
        for d in devs:
            if str(d.get("name", "")).strip().lower() == w:
                return d
        return None
    cands = [d for d in devs if is_virtual(d.get("name", ""))]
    if not cands:
        return None

    def _rank(d):
        m = _CH_RE.search(str(d.get("name", "")).lower())
        ch = int(m.group(1)) if m else int(d.get("maxInputChannels", 2) or 2)
        return ch                       # 2ch 优先，别去开 64ch 的

    cands.sort(key=_rank)
    return cands[0]


def microphone(pa):
    """没有虚拟声卡时的兜底：用系统默认麦克风，至少能跟着环境声动。"""
    try:
        return pa.get_default_input_device_info()
    except Exception:
        return None


if __name__ == "__main__":
    pa = _new_pa()
    if pa is None:
        print("pyaudio 没装上")
    else:
        print("虚拟声卡:", list_playback_devices())
        d = pick_capture_device(pa)
        print("挑中:", d["name"] if d else None)
        pa.terminate()