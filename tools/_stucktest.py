"""验证 open 超时 + 请求重启的信号。"""
import sys
import time

sys.path.insert(0, r"D:\DJPet\src")
import audio_engine as AE  # noqa: E402


class Hang(AE.AudioEngine):
    def _open_stream(self, pa):
        time.sleep(999)          # 模拟 PortAudio 死锁


e = Hang()
t0 = time.time()
e.start()
while time.time() - t0 < 25:
    if e.need_relaunch:
        break
    time.sleep(0.5)
print("need_relaunch=%s 耗时=%.1fs mode=%s alive=%s"
      % (e.need_relaunch, time.time() - t0, e.mode, e.is_alive()))
e.stop()
print("log 尾部:")
try:
    import tempfile
    p = tempfile.gettempdir() + r"\djpet_audio.log"
    for line in open(p, encoding="utf-8", errors="replace").read().splitlines()[-6:]:
        print(" ", line)
except Exception as ex:
    print(" ", ex)