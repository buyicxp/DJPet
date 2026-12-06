"""在没有 Mac 的机器上跑一遍 macOS 分支的代码路径（语言/流程层面），
把 platform_audio 换成假实现，确认选设备、开流、兜底麦克风都不会抛异常。"""
import sys
import time

sys.path.insert(0, r"D:\DJPet\src")
import audio_engine as AE  # noqa: E402


class FakeMac:
    IS_MAC = True
    IS_WIN = False

    @staticmethod
    def backend_name():
        return "coreaudio"

    @staticmethod
    def default_playback_name():
        return None

    @staticmethod
    def list_playback_devices():
        return []

    @staticmethod
    def pick_capture_device(pa, want=""):
        return None          # 模拟"没装 BlackHole"

    @staticmethod
    def microphone(pa):
        try:
            return pa.get_default_input_device_info()
        except Exception:
            return None

    @staticmethod
    def hint():
        return "mac hint"


AE.PA = FakeMac
e = AE.AudioEngine()
e.start()
time.sleep(2.5)
print("mode =", e.mode, "| bound =", e.bound_name)
e.pause()
time.sleep(0.3)
e.resume()
time.sleep(0.3)
e.stop()
time.sleep(0.3)
print("ok, 没崩")