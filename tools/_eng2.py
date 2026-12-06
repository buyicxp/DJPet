import sys, time
sys.path.insert(0, r"D:\DJPet\src")
import audio_engine as AE
import pyaudiowpatch as pyaudio

eng = AE.AudioEngine()
orig_open = AE.AudioEngine._open_stream
first = [True]
calls = []
def patched(self, pa):
    if first[0]:
        first[0] = False
        self._rate = 48000; self._channels = 2; self._init_dsp()
        st = pa.open(format=pyaudio.paFloat32, channels=2, rate=48000,
                     frames_per_buffer=1024, input=True, input_device_index=21)   # 假装启动时默认是 HECATE
        calls.append(("forced", 16))
        return st, "loopback", ("out", 16)
    r = orig_open(self, pa)
    calls.append(("auto", r[2]))
    return r
AE.AudioEngine._open_stream = patched

eng.start()
time.sleep(2.0)
print("t=2  mode=%s calls=%s level=%.3f" % (eng.mode, calls, eng.level))
time.sleep(3.0)
print("t=5  calls=%s level=%.3f" % (calls, eng.level))
eng.stop(); time.sleep(0.4)
print("alive", eng.is_alive())
